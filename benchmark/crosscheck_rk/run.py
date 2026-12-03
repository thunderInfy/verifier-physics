"""Run the cross-check: our box kernel (physverify/rk_box.py) and the second method (secondmethod/secondmethod_rk.py,
as a subprocess) on every item of items.jsonl, both fed the typed form of physverify/typed_entry.py.
DEVELOPMENT, NOT A RESULT.

    uv run python benchmark/crosscheck_rk/run.py [--S 6] [--jobs 2] [--only ID_PREFIX ...]   # results_S<S>.jsonl
    uv run python benchmark/crosscheck_rk/report.py                                         # RESULTS.md

Resumable: items already in results_S<S>.jsonl are skipped. The run STOPS (writes STOP_S<S>.json, exit 3) at the first
item where both checkers decide (VERIFIED or REFUTED) and disagree, or where a checker misses a known truth
(an exact item not decided as its key; a rounded copy decided against its key). Nothing in either checker is fixed here.

TYPED INPUT. Each entry goes through typed_entry(raw, S). An exact entry is given to both kernels as "p/q"; a box is
given as the written decimal itself: for a decimal with d places both kernels read [v - 5*10^-(d+1), v + 5*10^-(d+1)],
which is exactly typed_entry's box (asserted per entry against each kernel's own parser). Neither kernel has another
interval input. So the only thing the typed form changes is which decimals are boxes: short ones become exact points.

PER ITEM (one JSON line): the typed input; for each kernel its verdict, reason (cut), wall seconds; whether each
kernel's own reading of the raw text differs from typed_entry (SEMANTICS), and if so its verdict on the raw text;
for Shu-Osher items whether physverify/schemes/ssp.py shu_osher_K (a point check: row sums exactly 1) refuses the raw
text; the key where one is known; the label of the agreed rule; for a second-method REFUTED by a cover of the box,
our independent re-check of that certificate.

ALL-ZERO DECIMALS (`--zero-boxes`, writes zero_boxes.json): typed_entry reads a decimal whose digits are all zero
("0.000000000000000") as an exact 0 whatever its length (0 significant digits). For every item with such an entry
of at least S written places, the item is run again by both kernels with those entries below the diagonal (or in
alpha/beta) given as their written text, i.e. read as the half-ulp box [-h, h]; structural zeros (Butcher A on or
above the diagonal) stay exact (both kernels decide explicit methods only). Verdicts that change are listed.

OUR VERDICT. Order: rk_box.order on the typed input. SSP coefficient: on an all-exact Shu-Osher input,
ssp.coefficient (exact); on any box, KERNEL-REACH (rk_box decides orders only; ssp.coefficient reads points through
shu_osher_K and must not be used on printed decimals).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from physverify import rk_box as R                       # noqa: E402
from physverify.schemes import ssp                       # noqa: E402
from physverify.typed_entry import typed_entry           # noqa: E402
import make_items as M                                   # noqa: E402

SECOND = ROOT / "secondmethod" / "secondmethod_rk.py"
DECIDED = ("VERIFIED", "REFUTED")
CUT = 300
SECOND_TIMEOUT = 900     # wall seconds per second-method call; past it the verdict is TIMEOUT (its own row)


def _second_module():
    """The second method's own entry parser, loaded read-only from its file (used ONLY to compare readings; its
    verdicts always come from the CLI subprocess)."""
    spec = importlib.util.spec_from_file_location("secondmethod_rk_readonly", SECOND)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod          # dataclasses look the module up by name
    spec.loader.exec_module(mod)
    return mod


SM = _second_module()


# ---------------------------------------------------------------- entries and readings

def frac_text(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def entries(item):
    """[(path, raw text, structural)] of every entry; structural = Butcher A on or above the diagonal."""
    raw = item["raw"]
    out = []
    if item["form"] == "butcher":
        s = len(raw["b"])
        for i in range(s):
            for j in range(s):
                out.append((("A", i, j), raw["A"][i][j], j >= i))
        for i in range(s):
            out.append((("b", i, None), raw["b"][i], False))
    else:
        for key in ("alpha", "beta"):
            for i, row in enumerate(raw[key]):
                for k in range(len(row)):
                    out.append(((key, i, k), row[k], False))
    return out


def typed_reading(txt, S):
    t = typed_entry(txt, S)
    return (t[1], t[1]) if t[0] == "exact" else (t[1], t[2])


def ours_raw_reading(txt, structural):
    v, h = R.entry(txt)
    if structural:
        return (Fraction(0), Fraction(0)) if v == 0 else None
    return (v - h, v + h)


def second_raw_reading(txt, structural, form):
    e = SM.parse_entry(txt, "x")
    if structural and form == "butcher":
        return (Fraction(0), Fraction(0)) if e.value == 0 else None
    return (e.lo, e.hi)


def typed_input(item, S):
    """(typed raw dict, box half-widths list, any decimal literal, every decimal short)."""
    raw = json.loads(json.dumps(item["raw"]))
    halfs, any_dec, all_short = [], False, True
    for (k, i, j), txt, structural in entries(item):
        lo, hi = typed_reading(txt, S)
        is_dec = "." in txt
        any_dec |= is_dec
        if lo == hi:
            new = frac_text(lo)
        else:
            all_short = False
            new = txt.strip()
            # the kernels' box of this text is typed_entry's box
            assert ours_raw_reading(new, False) == (lo, hi), (item["id"], txt)
            e = SM.parse_entry(new, "x")
            assert (e.lo, e.hi) == (lo, hi), (item["id"], txt)
            halfs.append((hi - lo) / 2)
        if structural and lo != 0:
            raise ValueError(f"{item['id']}: nonzero entry on/above the diagonal")
        if k == "A":
            raw["A"][i][j] = new
        elif k == "b":
            raw["b"][i] = new
        else:
            raw[k][i][j] = new
    return raw, halfs, any_dec, all_short


def semantics(item, S):
    """Entries where each kernel's raw-text reading differs from typed_entry's."""
    ours, second = [], []
    for (k, i, j), txt, structural in entries(item):
        t = typed_reading(txt, S)
        o = ours_raw_reading(txt, structural)
        s = second_raw_reading(txt, structural, item["form"])
        name = f"{k}[{i + 1}][{j + (0 if k in ('alpha', 'beta') else 1)}]" if j is not None else f"{k}[{i + 1}]"
        if o != t:
            ours.append(name)
        if s != t:
            second.append(name)
    return ours, second


def zero_rule_touched(item):
    """The raw text has a decimal zero on/above the diagonal (the second method's structural-zero rule applies)."""
    return item["form"] == "butcher" and any(structural and "." in txt for _, txt, structural in entries(item))


# ---------------------------------------------------------------- the two checkers

def run_ours(form, raw, prop):
    t0 = time.monotonic()
    extra = {}
    try:
        if "order" in prop:
            out = R.order({form: raw}, prop["order"])
            v, why = out["verdict"], out.get("reason") or out["text"]
            extra = {"text": out["text"], "witness_search": out.get("witness_search"),
                     "method": (out.get("certificate") or {}).get("method") if v == "VERIFIED" else None}
        else:
            boxes = any("." in x for row in raw["alpha"] + raw["beta"] for x in row)
            if boxes:
                v, why = "KERNEL-REACH", ("SSP coefficient on a box: not decided (rk_box decides orders only; "
                                          "ssp.coefficient reads points; LP-dual certificate planned after the freeze)")
            else:
                c = ssp.coefficient({form: raw})
                claim = Fraction(prop["ssp_coefficient"])
                if c["C"] is not None:
                    v = "VERIFIED" if c["C"] == claim else "REFUTED"
                    why = f"ssp.coefficient: C = {c['C']} exactly"
                elif c["lo"] <= claim <= c["hi"]:
                    v, why = "UNKNOWN", f"C in [{c['lo']}, {c['hi']}]"
                else:
                    v, why = "REFUTED", f"C in [{c['lo']}, {c['hi']}]"
    except (R.Unsupported, ssp.Unsupported) as e:
        v, why = "MALFORMED", str(e)
    return {"verdict": v, "reason": why[:CUT], "seconds": round(time.monotonic() - t0, 3), **extra}, None


def run_second(form, raw, prop):
    obj = dict(raw, c=None) if form == "butcher" else {"shu_osher": raw}
    obj["property"] = prop
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(obj, fh)
        path = fh.name
    t0 = time.monotonic()
    try:
        p = subprocess.run([sys.executable, "-I", str(SECOND), path], capture_output=True, text=True,
                           timeout=SECOND_TIMEOUT)
    except subprocess.TimeoutExpired:
        Path(path).unlink()
        return {"verdict": "TIMEOUT", "reason": f"no answer within {SECOND_TIMEOUT} s (our wall limit on the "
                                                "subprocess; the second method has no time limit of its own)",
                "seconds": round(time.monotonic() - t0, 3)}, None
    dt = time.monotonic() - t0
    Path(path).unlink()
    try:
        o = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {"verdict": "ERROR", "reason": (p.stderr or p.stdout)[-CUT:], "seconds": round(dt, 3)}, None
    return {"verdict": o["verdict"], "reason": o.get("reason", "")[:CUT], "seconds": round(dt, 3)}, o


# ---------------------------------------------------------------- independent re-check of a cover certificate

def _canon_tree(s):
    """Bracket text of a rooted tree -> canonical text (children sorted recursively)."""
    def parse(i):
        if s[i] == "t":
            return (), i + 1
        assert s[i] == "["
        i += 1
        kids = []
        while True:
            k, i = parse(i)
            kids.append(k)
            if s[i] == ",":
                i += 1
                continue
            assert s[i] == "]"
            return tuple(sorted(kids)), i + 1

    def show(t):
        return "t" if t == () else "[" + ",".join(sorted(show(k) for k in t)) + "]"
    t, i = parse(0)
    assert i == len(s)
    return show(t)


def recheck_cover(form, typed_raw, p, cert):
    """Re-check a second-method cover refutation with our own code: (a) the pieces tile B (each inside B, pairwise
    interior-disjoint, total volume = volume of B); (b) on each piece the named condition, rebuilt as rk_box's
    expanded polynomial and enclosed with rk_box's interval code (natural, then mean-value, then up to 2^10
    bisections of the piece), excludes its required value."""
    prob = R.Problem({form: typed_raw}, p)
    names = prob.names
    B = prob.box()
    conds = {}
    for label, g, req in prob.conditions:
        if label.startswith("sum_k alpha"):
            conds["cons" + label.split("[")[1].split("]")[0]] = g
        else:
            conds["tree" + _canon_tree(label)] = g
    pieces = cert["pieces"]
    boxes = []
    for pc in pieces:
        bx = []
        for n in names:
            key = n.replace("][", ",")
            lo, hi = (Fraction(x) for x in pc["box"][key])
            bx.append((lo, hi))
        boxes.append(bx)
    # exact entries of the second method's piece boxes must be the typed exact values (not variables of ours)
    inside = all(B[v][0] <= bx[v][0] <= bx[v][1] <= B[v][1] for bx in boxes for v in range(len(names)))

    def vol(bx):
        out = Fraction(1)
        for lo, hi in bx:
            out *= hi - lo
        return out
    disjoint = all(any(min(a[v][1], b[v][1]) <= max(a[v][0], b[v][0]) for v in range(len(names)))
                   for x, a in enumerate(boxes) for b in boxes[x + 1:])
    tiles = inside and disjoint and sum(vol(b) for b in boxes) == vol(B)
    srch = R._Search(prob, float("inf"))
    bisections, excluded = 0, 0
    for pc, bx in zip(pieces, boxes):
        nm = pc["condition"]
        key = ("cons" + nm.split("row ")[1].split(":")[0]) if nm.startswith("consistency") else \
            "tree" + _canon_tree(nm.split("Phi_i(")[1].split(") = 1/")[0])
        g = conds[key]
        stack, ok, n = [(bx, 0)], True, 0
        while stack and ok:
            X, depth = stack.pop()
            enc = R._pevali(g, X)
            if enc[0] <= 0 <= enc[1]:
                mid = [(lo + hi) / 2 for lo, hi in X]
                v = R._peval(g, mid)
                mv = (v, v)
                for i in R._pvars(g):
                    d = R._pevali(R._pderiv(g, i), X)
                    r = (X[i][1] - X[i][0]) / 2
                    mv = R._iadd(mv, R._imul(d, (-r, r)))
                enc = mv
            if enc[0] <= 0 <= enc[1]:
                if depth >= 10:
                    ok = False
                    break
                w = max(range(len(X)), key=lambda i: X[i][1] - X[i][0])
                lo, hi = X[w]
                m = (lo + hi) / 2
                n += 1
                stack.append((X[:w] + [(lo, m)] + X[w + 1:], depth + 1))
                stack.append((X[:w] + [(m, hi)] + X[w + 1:], depth + 1))
        bisections += n
        excluded += ok
    del srch
    return {"pieces": len(pieces), "tile_B": tiles, "inside_B": inside, "interiors_disjoint": disjoint,
            "excluded_on_pieces": excluded, "our_bisections": bisections,
            "ok": bool(tiles and excluded == len(pieces))}


# ---------------------------------------------------------------- key and label

def key_of(item, S):
    """(truth, basis) where known: exact items from the known order; rounded copies VERIFIED when the exact
    tableau lies in the typed box and p <= known order, REFUTED when p exceeds the stage-count barrier."""
    p = item["property"].get("order")
    k = item["known_order"]
    if p is None or k is None:
        return None, None
    if item["variant"] == "exact":
        return ("VERIFIED" if p <= k else "REFUTED"), "known order of the exact method"
    s = item["stages"]
    if (p <= 4 and p > s) or (p == 5 and s < 6):
        return "REFUTED", f"no explicit {s}-stage method has order {p}"
    if p <= k and item["form"] == "butcher":
        tab = M.TABLEAUX[item["source"]]
        for (kk, i, j), txt, structural in entries(item):
            x = tab["A"][i][j] if kk == "A" else tab["b"][i]
            lo, hi = typed_reading(txt, S)
            if x.cmp(lo) < 0 or x.cmp(hi) > 0:
                return None, None
        return "VERIFIED", "the exact method lies in the typed box"
    return None, None


def label(verdict, halfs, any_dec, all_short, raw_verdict, min_places, ours=None, box_widths=None):
    """The agreed labels (2026-12-02). A VERIFIED from a box is rk_box's own sentence: 'a method in the box has
    order p (witness: ...)', never 'the printed method'; a REFUTED from a box gives the half-width of every box
    entry (width classes, `box_widths` = rk_box._widths of the typed box), never one +-h for all."""
    if verdict == "VERIFIED":
        if not halfs:
            return "VERIFIED (exact as written)"
        return ours["text"]
    if verdict == "REFUTED":
        if not halfs:
            if any_dec and all_short:
                return f"REFUTED as written; box at {min_places} digits: {raw_verdict}"
            return "REFUTED (exact as written)"
        return f"REFUTED for every method in the box (box per entry: {box_widths})"
    return verdict


# ---------------------------------------------------------------- one item

def run_item(item, S, raw_runs=True):
    form, prop = item["form"], item["property"]
    typed, halfs, any_dec, all_short = typed_input(item, S)
    ours, _ = run_ours(form, typed, prop)
    second, sec_full = run_second(form, typed, prop)
    rec = {"id": item["id"], "S": S, "typed": typed, "ours": ours, "second": second}
    sem_o, sem_s = semantics(item, S)
    rec["semantics"] = {"ours": sem_o, "second": sem_s}
    if raw_runs and (sem_o or sem_s):
        rec["ours_raw"] = run_ours(form, item["raw"], prop)[0] if sem_o else None
        rec["second_raw"] = run_second(form, item["raw"], prop)[0] if sem_s else None
    rec["zero_rule"] = zero_rule_touched(item)
    if form == "shu_osher":
        try:
            ssp.shu_osher_K(item["raw"]["alpha"], item["raw"]["beta"])
            rec["shu_osher_K"] = "accepts (reads the decimals as points)" if any_dec else "accepts"
        except ssp.Unsupported as e:
            rec["shu_osher_K"] = f"REFUSES: {e}"
    rec["key"], rec["key_basis"] = key_of(item, S)
    places = [len(txt.split(".")[1]) for _, txt, _ in entries(item) if "." in txt]
    rv = (rec.get("ours_raw") or {}).get("verdict")
    widths = None
    if ours["verdict"] == "REFUTED" and halfs:
        prob = R.Problem({form: typed}, prop["order"])
        widths = R._widths({n: iv for n, iv in zip(prob.names, prob.box())})
    rec["label"] = label(ours["verdict"], halfs, any_dec, all_short, rv, min(places) if places else None,
                         ours, widths)
    rec["max_half_width"] = str(max(halfs)) if halfs else "0"
    if sec_full and second["verdict"] == "REFUTED" and "pieces" in (sec_full.get("certificate") or {}) \
            and sec_full["certificate"].get("method", "").startswith("cover"):
        rec["cover_recheck"] = recheck_cover(form, typed, prop["order"], sec_full["certificate"])
    return rec


def stop_reason(item, rec):
    o, s = rec["ours"]["verdict"], rec["second"]["verdict"]
    if o in DECIDED and s in DECIDED and o != s:
        return f"DISAGREEMENT: ours {o}, second {s}"
    if rec["key"] is not None:
        for who, v in (("ours", o), ("second", s)):
            if item["variant"] == "exact" and v != rec["key"]:
                return f"KEY MISS ({who}): exact item, key {rec['key']}, got {v}"
            if v in DECIDED and v != rec["key"]:
                return f"KEY MISS ({who}): key {rec['key']}, got {v}"
    if rec.get("cover_recheck") and not rec["cover_recheck"]["ok"]:
        return "COVER CERTIFICATE NOT CONFIRMED by our re-check"
    return None


def _work(args):
    item, S, raw_runs, base = args
    if base is not None and typed_input(item, S)[0] == base["typed"]:
        # sensitivity runs: the typed input is the one already run at S = 6, so the kernels see the same input
        rec = {k: base[k] for k in ("id", "typed", "ours", "second")}
        rec.update(S=S, reused_from_S6=True)
        rec["key"], rec["key_basis"] = key_of(item, S)
        return item, rec
    rec = run_item(item, S, raw_runs)
    rec["reused_from_S6"] = False
    return item, rec


def raw_covers():
    """Re-check every cover certificate the second method gave on RAW text (SEMANTICS runs, e.g. the 25-piece
    cover of the SSPRK(3,3) beta-typo case with integers written 1/0): re-run it on the raw text (it is
    deterministic) and check the certificate with `recheck_cover` on the same raw reading (for Shu-Osher input both
    kernels read every decimal as its half-ulp box and integers/fractions as points). Writes covers_raw.json."""
    items = {it["id"]: it for it in load_items()}
    out = {}
    for line in (HERE / "results_S6.jsonl").read_text().splitlines():
        r = json.loads(line)
        sr = r.get("second_raw") or {}
        if sr.get("verdict") == "REFUTED" and "covered by" in sr.get("reason", ""):
            it = items[r["id"]]
            res, full = run_second(it["form"], it["raw"], it["property"])
            assert res["verdict"] == "REFUTED", r["id"]
            out[r["id"]] = recheck_cover(it["form"], it["raw"], it["property"]["order"], full["certificate"])
    (HERE / "covers_raw.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1))
    return 0 if all(c["ok"] for c in out.values()) else 3


def long_zeros(item, S):
    """[(name, raw text, structural)] of the entries whose digits are all zero with at least S written places."""
    out = []
    for (k, i, j), txt, structural in entries(item):
        t = txt.strip()
        if "." in t and set(t.lstrip("+-").replace(".", "")) == {"0"} and len(t.split(".")[1]) >= S:
            name = f"{k}[{i + 1}][{j + (0 if k in ('alpha', 'beta') else 1)}]" if j is not None else f"{k}[{i + 1}]"
            out.append((name, (k, i, j), txt, structural))
    return out


def zero_boxes(S=6):
    """Re-run every item that has a long all-zero entry off the structural zeros, with that entry read as its
    half-ulp box instead of exact 0 (see the module docstring); writes zero_boxes.json."""
    res = {r["id"]: r for r in map(json.loads, (HERE / f"results_S{S}.jsonl").read_text().splitlines())}
    out = {"S": S, "entries": 0, "entries_structural": 0, "entries_boxed": 0, "items_with_any": 0,
           "items_rerun": [], "changed": [], "runs": {}}
    for it in load_items():
        z = long_zeros(it, S)
        if not z:
            continue
        out["items_with_any"] += 1
        out["entries"] += len(z)
        out["entries_structural"] += sum(st for *_, st in z)
        boxed = [(name, kij, txt) for name, kij, txt, st in z if not st]
        if not boxed:
            continue
        out["entries_boxed"] += len(boxed)
        typed = typed_input(it, S)[0]
        for name, (k, i, j), txt in boxed:
            if k == "A":
                typed["A"][i][j] = txt.strip()
            elif k == "b":
                typed["b"][i] = txt.strip()
            else:
                typed[k][i][j] = txt.strip()
        o = run_ours(it["form"], typed, it["property"])[0]
        s2 = run_second(it["form"], typed, it["property"])[0]
        r = res[it["id"]]
        run = {"boxed": [n for n, _, _ in boxed], "ours": o["verdict"], "second": s2["verdict"],
               "ours_typed": r["ours"]["verdict"], "second_typed": r["second"]["verdict"]}
        out["items_rerun"].append(it["id"])
        out["runs"][it["id"]] = run
        for who in ("ours", "second"):
            if run[who] != run[who + "_typed"]:
                out["changed"].append(f"{it['id']} ({who}): typed {run[who + '_typed']} -> zeros boxed {run[who]}")
        print(it["id"], run, flush=True)
    out["items_rerun"].sort()
    (HERE / "zero_boxes.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))
    return 0


def load_items():
    return [json.loads(line) for line in (HERE / "items.jsonl").read_text().splitlines()]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--S", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--covers", action="store_true", help="re-check the second method's raw-text cover certificates")
    ap.add_argument("--zero-boxes", action="store_true", help="re-run items with long all-zero entries read as boxes")
    a = ap.parse_args(argv)
    if a.covers:
        return raw_covers()
    if a.zero_boxes:
        return zero_boxes(a.S)
    out = Path(a.out) if a.out else HERE / f"results_S{a.S}.jsonl"
    stopf = out.with_name(f"STOP_S{a.S}.json")
    done = set()
    if out.exists():
        done = {json.loads(line)["id"] for line in out.read_text().splitlines() if line.strip()}
    items = [it for it in load_items() if it["id"] not in done
             and (not a.only or any(it["id"].startswith(p) for p in a.only))]
    raw_runs = a.S == 6
    base = {}
    if a.S != 6:
        base = {r["id"]: r for r in map(json.loads, (HERE / "results_S6.jsonl").read_text().splitlines())}
    print(f"S={a.S}: {len(items)} items to run ({len(done)} done)", flush=True)
    import multiprocessing as mp
    with mp.Pool(a.jobs) as pool, open(out, "a") as fh:
        work = [(it, a.S, raw_runs, base.get(it["id"])) for it in items]
        for n, (item, rec) in enumerate(pool.imap(_work, work), 1):
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
            fh.flush()
            why = stop_reason(item, rec)
            if n % 50 == 0:
                print(f"  {n}/{len(items)}", flush=True)
            if why:
                stopf.write_text(json.dumps({"id": item["id"], "why": why, "item": item, "record": rec}, indent=1))
                print(f"STOP at {item['id']}: {why}", flush=True)
                pool.terminate()
                return 3
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
