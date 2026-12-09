"""Grade an ikraw ladder run file (benchmark/ikraw/out/run_<n>.json) by the miss rule of the entry
(benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md, (j)) and write GRADES_run<n>.json / .md beside it.

    uv run python benchmark/ikraw/grade_ladder.py --run 1             # grades out/run_1.json
    uv run python benchmark/ikraw/grade_ladder.py --run 1 --stdout    # prints the markdown, writes nothing

Deterministic: the grades depend on the run file and benchmark/ikraw/ladder.py only (no clock, no verifier call).
Re-grading rewrites the GRADES files (they are derived; the run file is the record).

MISS RULE ((j); the IMEX stage 1 rule extended). Each claim is a HIT or a MISS; a MISS lists every reason, each with
a type:
  verdict         a different verdict; an UNKNOWN where VERIFIED / REFUTED is expected; a verdict where a refusal
                  is expected; a call that raised something other than a refusal (type "crash" detail)
  condition       the expected REFUTED naming a condition outside the listed set
  route           (i) where (ii) is expected or the reverse (graded on a VERIFIED only)
  refusal_reason  a refusal (or an expected UNKNOWN) whose reason lacks what the row names
  witness_order   points_tried, or the witness search record, differs ("diagnose before anything else")
  certificate     a certificate detail the row states differs: the witness point, n, m, the free / fixed split, the
                  certified condition rows, undecided_before, failed_first, a stability condition's status or axis
                  method, the order REFUTED certificate (kind, required = 1/gamma, interval_form, the enclosure
                  containing the row's exact value), the box-wide enclosure signs
  text            a printed text the row (or the test it names) pins exactly differs
  same_as         M2b: verdict, certificate and text differ from P2's order-3 ones (seconds aside)
A refusal is a raised Unsupported / Refused or an UNKNOWN verdict; its reason is the message or the verdict's reason.

WHERE THE GRADER LOOKS (an assumption about rk_box.stable's output, which did not exist when this was written;
check it against the real certificate before run 1 is graded). The verdict dict: "verdict", "reason", "code",
"text", "certificate", "witness_search". The ORDER certificate is the certificate itself or the first nested dict
whose "method" is "exact witness" or "Krawczyk" (rk_box.order's format: box, conditions, free, fixed, witness,
points_tried). The route is that method ((i) / (ii)); without one, a "route" key ("exact" / "witness" -> (i),
"krawczyk" -> (ii)). Stability conditions: the first nested "conditions" dict holding "pole" (irk_box format:
{pole, axis, r_inf: {status, ...}}); failed_first / undecided_before: the first nested keys of those names. A
stability REFUTED names verdict["code"] (POLE / AXIS / R_INF), else the code of failed_first. Missing places are
misses of type certificate (never silently passed).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ladder  # noqa: E402

OUT_DIR = HERE / "out"
REFUSALS = ("Unsupported", "Refused")
STAB_CODES = {"pole": "POLE", "axis": "AXIS", "r_inf": "R_INF"}
ROUTE_WORDS = {"exact witness": "i", "witness": "i", "exact": "i", "i": "i", "(i)": "i",
               "krawczyk": "ii", "ii": "ii", "(ii)": "ii"}


# ---------------------------------------------------------------- search helpers


def _walk(x):
    """Every dict in x, depth first, x itself first."""
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)


def find_key(x, key):
    return next((d[key] for d in _walk(x) if key in d), None)


def order_cert(cert):
    return next((d for d in _walk(cert) if d.get("method") in ("exact witness", "Krawczyk")), None)


def route_of(cert):
    oc = order_cert(cert)
    if oc is not None:
        return "i" if oc["method"] == "exact witness" else "ii"
    r = find_key(cert, "route")
    return ROUTE_WORDS.get(str(r).lower()) if r is not None else None


def stab_conditions(cert):
    return next((d["conditions"] for d in _walk(cert) if isinstance(d.get("conditions"), dict)
                 and "pole" in d["conditions"]), None)


# ---------------------------------------------------------------- exact values


def gamma(label: str) -> int:
    """The density of a tree written t, [u,v], ...: |t| times the product of the children's densities."""
    size, g = _density(label)
    return size * g


def _density(s):
    """(order of the tree, product of its children's densities)."""
    if s == "t":
        return 1, 1
    kids, depth, cur = [], 0, ""
    for ch in s[1:-1]:
        if ch == "," and depth == 0:
            kids.append(cur)
            cur = ""
            continue
        depth += ch == "["
        depth -= ch == "]"
        cur += ch
    kids.append(cur)
    size, g = 1, 1
    for k in kids:
        ks, kg = _density(k.strip())
        size, g = size + ks, g * ks * kg
    return size, g


def _sign(x):
    return (x > 0) - (x < 0)


def cmp_value(v, c: Fraction) -> int:
    """Sign of (a + b sqrt d) - c, exactly."""
    a, b, d = v
    x, y = a - c, (b if d else Fraction(0))
    if y == 0 or x == 0 or _sign(x) == _sign(y):
        return _sign(x) if x else _sign(y)
    lhs, rhs = x * x, y * y * d
    return _sign(x) if lhs > rhs else (_sign(y) if lhs < rhs else 0)


def contains(enc, value, label) -> tuple[bool, str]:
    lo, hi = Fraction(enc[0]), Fraction(enc[1])
    if value[0] == "decimal":
        r = Fraction(value[1]) + Fraction(1, gamma(label))
        tol = Fraction(5, 10 ** 11)
        ok = lo <= r + tol and r - tol <= hi
        return ok, f"overlaps {value[1]} + 1/{gamma(label)} +- 5e-11"
    ok = cmp_value(value, lo) >= 0 and cmp_value(value, hi) <= 0
    a, b, d = value
    return ok, f"contains {a}" + (f" + ({b}) sqrt {d}" if d else "")


def _sign_ok(enc, want):
    lo, hi = Fraction(enc[0]), Fraction(enc[1])
    return hi < 0 if want == "<0" else lo > 0


# ---------------------------------------------------------------- one claim


def actual_of(rec):
    """(verdict, refused, reason, verdict dict) of a run record."""
    if rec is None:
        return "NOT_RUN", False, None, {}
    if rec.get("raised"):
        t = rec["raised"]["type"]
        if t in REFUSALS:
            return "UNKNOWN", True, rec["raised"]["message"], {}
        return "CRASH", False, f"{t}: {rec['raised']['message']}", {}
    v = rec["verdict"] or {}
    return v.get("verdict"), False, v.get("reason"), v


def _strip_seconds(v):
    return {k: x for k, x in (v or {}).items() if k != "seconds"}


def grade_claim(c: dict, rec: dict | None, records: dict) -> dict:
    verdict, refused, reason, v = actual_of(rec)
    cert = v.get("certificate") or {}
    d = c["detail"]
    misses, info = [], []

    def miss(kind, text):
        misses.append({"type": kind, "detail": text})

    exp = c["expect"]
    want = "UNKNOWN" if exp == "REFUSED" else exp
    named = None
    if verdict == "REFUTED":
        if c["call"] == "order":
            named = cert.get("condition")
        else:
            named = v.get("code") if v.get("code") in STAB_CODES.values() else STAB_CODES.get(
                find_key(cert, "failed_first"))

    if verdict != want:
        why = {"NOT_RUN": "claim missing from the run file", "CRASH": f"the call raised: {reason}"}.get(
            verdict, f"expected {exp}, got {verdict}" + (f" ({reason})" if verdict == "UNKNOWN" else ""))
        miss("verdict", why)
    else:
        if exp == "REFUTED" and c["conditions"] is not None and named not in c["conditions"]:
            miss("condition", f"named {named!r}, expected one of {c['conditions']}")
        for s in d.get("reason_has", []):
            if s not in (reason or ""):
                miss("refusal_reason", f"reason lacks {s!r}: {reason!r}")
        for rx in d.get("reason_regex", []):
            if not re.search(rx, reason or ""):
                miss("refusal_reason", f"reason does not match {rx!r}: {reason!r}")
        if exp == "REFUSED":
            info.append("refusal by " + ("a raised " + rec["raised"]["type"] if refused else "an UNKNOWN verdict"))
        if exp == "VERIFIED" and c["route"] is not None:
            got = route_of(cert)
            if got != c["route"]:
                miss("route", f"expected route ({c['route']}), got {('(' + got + ')') if got else 'none stated'}")
        _details(c, v, cert, named, miss, info, verdict)
    if "same_as" in d:
        other = records.get(d["same_as"])
        if other is None or _strip_seconds(rec and rec.get("verdict")) != _strip_seconds(other.get("verdict")) \
                or (rec or {}).get("raised") != other.get("raised"):
            miss("same_as", f"verdict, certificate or text differ from {d['same_as']} (seconds aside)")
    return {"id": c["id"], "row": c["row"], "call": c["call"], "input": c["input"], "p": c["p"], "kind": c["kind"],
            "witness": c["witness"], "expected": exp, "expected_conditions": c["conditions"],
            "expected_route": c["route"], "actual": verdict, "named": named, "route": route_of(cert) if v else None,
            "reason": reason, "text": v.get("text"), "seconds": (rec or {}).get("seconds"),
            "result": "MISS" if misses else "HIT", "misses": misses, "info": info}


def _details(c, v, cert, named, miss, info, verdict):
    d = c["detail"]
    oc = order_cert(cert)
    if "witness_search" in d:
        ws = v.get("witness_search") or find_key(cert, "witness_search")
        if ws != d["witness_search"]:
            miss("witness_order", f"witness_search {ws}, expected {d['witness_search']}")
    if "points_tried" in d:
        pt = (oc or {}).get("points_tried")
        if pt is None:
            pt = (v.get("witness_search") or find_key(cert, "witness_search") or {}).get("points_tried")
        if pt != d["points_tried"]:
            miss("witness_order", f"points_tried {pt}, expected {d['points_tried']}")
    if "witness_point" in d:
        w = (oc or {}).get("witness")
        if w is None:
            w = next((x for x in (find_key(cert, "witness"),) if isinstance(x, dict)), None)
        if w != d["witness_point"]:
            miss("certificate", f"witness {w}, expected {d['witness_point']}")
    if "n" in d:
        box = (oc or {}).get("box") or find_key(cert, "box")
        n = len(box) if isinstance(box, dict) else None
        if n != d["n"]:
            miss("certificate", f"n = {n} box entries, expected {d['n']}")
    conds = (oc or {}).get("conditions")
    if "m" in d and (len(conds) if isinstance(conds, list) else None) != d["m"]:
        miss("certificate", f"m = {len(conds) if isinstance(conds, list) else None} rows, expected {d['m']}")
    if "condition_count" in d and (len(conds) if isinstance(conds, list) else None) != d["condition_count"]:
        miss("certificate", f"{len(conds) if isinstance(conds, list) else None} certified conditions, expected "
                            f"{d['condition_count']}")
    if "condition_list" in d and conds != d["condition_list"]:
        miss("certificate", f"conditions {conds}, expected {d['condition_list']}")
    for s in d.get("condition_includes", []):
        if not isinstance(conds, list) or s not in conds:
            miss("certificate", f"certified rows {conds} lack {s!r}")
    for key in ("free", "fixed"):
        if key in d:
            got = (oc or {}).get(key)
            k = len(got) if isinstance(got, (list, dict)) else None
            if k != d[key]:
                miss("certificate", f"{k} {key} entries, expected {d[key]}")
    if "info_fixed_contains" in d:
        fx = (oc or {}).get("fixed") or {}
        info.append(f"{d['info_fixed_contains']} {'is' if d['info_fixed_contains'] in fx else 'is NOT'} in the "
                    f"fixed set (fixed: {sorted(fx)})")
    sc = stab_conditions(cert) if c["call"] == "stable" else None
    for name, st in d.get("status", {}).items():
        got = ((sc or {}).get(name) or {}).get("status")
        if got != st:
            miss("certificate", f"{name} status {got}, expected {st}")
    if "axis_method" in d:
        got = ((sc or {}).get("axis") or {}).get("method")
        if got != d["axis_method"]:
            miss("certificate", f"axis method {got}, expected {d['axis_method']}")
    if d.get("axis_why") and not ((sc or {}).get("axis") or {}).get("why"):
        miss("certificate", "the axis PASS does not state why (Q2: nothing kept)")
    for key in ("undecided_before", "failed_first"):
        if key in d:
            got = find_key(cert, key)
            if got != d[key]:
                miss("certificate", f"{key} {got!r}, expected {d[key]!r}")
    for path, want in d.get("signs", {}).items():
        cond, field = path.split(".")
        enc = ((sc or {}).get(cond) or {}).get(field)
        if not (isinstance(enc, list) and len(enc) == 2) or not _sign_ok(enc, want):
            miss("certificate", f"{path} enclosure {enc}, expected {want} over the box")
    if c["call"] == "order" and verdict == "REFUTED" and named is not None:
        if cert.get("kind") != "refuted":
            miss("certificate", f"certificate kind {cert.get('kind')!r}, expected 'refuted'")
        try:
            if Fraction(cert.get("required")) != Fraction(1, gamma(named)):
                miss("certificate", f"required {cert.get('required')}, expected 1/{gamma(named)}")
        except (TypeError, ValueError):
            miss("certificate", f"required {cert.get('required')!r} is not a number")
        form = cert.get("interval_form")
        if form != d.get("interval_form", form) or form not in ("natural", "mean_value"):
            miss("certificate", f"interval_form {form!r}, expected {d.get('interval_form', 'natural or mean_value')}")
        val = d.get("values", {}).get(named)
        if val is None:
            info.append(f"no exact value stated for {named}: enclosure not checked")
        else:
            enc = cert.get("enclosure")
            ok, what = contains(enc, val, named) if isinstance(enc, list) and len(enc) == 2 else (False, "")
            if not ok:
                miss("certificate", f"enclosure {enc} of {named}: expected it {what or 'to be an interval'}")
    if "text" in d and v.get("text") != d["text"]:
        miss("text", f"text {v.get('text')!r}, expected {d['text']!r}")
    if "text_endswith" in d and not (v.get("text") or "").endswith(d["text_endswith"]):
        miss("text", f"text {v.get('text')!r} does not end with {d['text_endswith']!r}")
    if d.get("text_krawczyk"):
        free = (oc or {}).get("free") or []
        want = (f"VERIFIED: a method in the box has order {c['p']} (witness: a unique exact root in the "
                "certificate's Krawczyk sub-box of " + ", ".join(free)
                + ", the other box entries at the certificate's 'fixed' values)")
        if v.get("text") != want:
            miss("text", f"text {v.get('text')!r}, expected {want!r}")


# ---------------------------------------------------------------- a run


def grade_run(run: dict) -> dict:
    records = {r["id"]: r for r in run.get("claims", [])}
    ids = [r["id"] for r in run.get("claims", [])]
    notes = []
    if ids != [c["id"] for c in ladder.CLAIMS]:
        notes.append("the run file's claims are not the ladder's 41 claims in the registered order "
                     f"({len(ids)} recorded)")
    if run.get("entry") != ladder.ENTRY:
        notes.append(f"the run names entry {run.get('entry')!r}, not {ladder.ENTRY}")
    grades = [grade_claim(c, records.get(c["id"]), records) for c in ladder.CLAIMS]
    by_type: dict[str, int] = {}
    for g in grades:
        for t in sorted({m["type"] for m in g["misses"]}):
            by_type[t] = by_type.get(t, 0) + 1
    totals = {"claims": len(grades), "hits": sum(g["result"] == "HIT" for g in grades),
              "misses": sum(g["result"] == "MISS" for g in grades), "claims_missed_by_type": by_type,
              "rows": len(ladder.ROWS),
              "rows_all_hit": sum(all(g["result"] == "HIT" for g in grades if g["row"] == r) for r in ladder.ROWS)}
    return {"entry": ladder.ENTRY, "run": run.get("run"), "notes": notes, "totals": totals, "claims": grades}


def _cell(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def render_md(g: dict) -> str:
    t = g["totals"]
    lines = [f"# ikraw ladder, run {g['run']}: grades", "",
             f"Entry: {g['entry']}. Miss rule: (j), as implemented in benchmark/ikraw/grade_ladder.py. Generated from "
             f"out/run_{g['run']}.json by grade_ladder.py (deterministic).", "",
             f"**{t['hits']} hits, {t['misses']} miss{'' if t['misses'] == 1 else 'es'} in {t['claims']} claims** "
             f"({t['rows_all_hit']} of "
             f"{t['rows']} rows with every claim a hit).", ""]
    if t["claims_missed_by_type"]:
        lines += ["Claims missed, by miss type (a claim can count under several):", ""]
        lines += [f"- {k}: {n}" for k, n in sorted(t["claims_missed_by_type"].items())]
        lines.append("")
    if g["notes"]:
        lines += ["Notes:", ""] + [f"- {n}" for n in g["notes"]] + [""]
    lines += ["## Every claim (run order)", "", "| # | claim | call | expected | actual | result | why |",
              "|---|---|---|---|---|---|---|"]
    for i, c in enumerate(g["claims"], 1):
        call = (f"order({c['input']}, p={c['p']}" if c["call"] == "order"
                else f"stable({c['input']}, p={c['p']}, {c['kind']}") + ("" if c["witness"] else ", witness=False") + ")"
        exp = c["expected"] + (f" ({' or '.join(c['expected_conditions'])})" if c["expected_conditions"] else "") \
            + (f", route ({c['expected_route']})" if c["expected_route"] else "")
        act = f"{c['actual']}" + (f" ({c['named']})" if c["named"] else "") \
            + (f", route ({c['route']})" if c["route"] and c["actual"] == "VERIFIED" else "")
        why = "; ".join(f"{m['type']}: {m['detail']}" for m in c["misses"])
        lines.append(f"| {i} | {c['id']} | {_cell(call)} | {_cell(exp)} | {_cell(act)} | {c['result']} | "
                     f"{_cell(why)} |")
    infos = [(c["id"], x) for c in g["claims"] for x in c["info"]]
    if infos:
        lines += ["", "## Recorded, not graded", ""] + [f"- {i}: {_cell(x)}" for i, x in infos]
    return "\n".join(lines) + "\n"


def grade_file(n: int, out_dir: Path = OUT_DIR, write: bool = True) -> dict:
    path = Path(out_dir) / f"run_{n}.json"
    g = grade_run(json.loads(path.read_text(encoding="utf-8")))
    if write:
        (Path(out_dir) / f"GRADES_run{n}.json").write_text(json.dumps(g, indent=1) + "\n", encoding="utf-8")
        (Path(out_dir) / f"GRADES_run{n}.md").write_text(render_md(g), encoding="utf-8")
    return g


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args(argv)
    g = grade_file(a.run, a.out, write=not a.stdout)
    if a.stdout:
        print(render_md(g), end="")
    else:
        t = g["totals"]
        print(f"{t['hits']} hits, {t['misses']} misses in {t['claims']} claims")


if __name__ == "__main__":
    main()
