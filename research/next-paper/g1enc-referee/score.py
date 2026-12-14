"""Score referee reviews of the v2 bundles against the answer key.

Usage:
  uv run python research/next-paper/g1enc-referee/score.py --reviews DIR [--second DIR2] [--key mutants/key.json]
                                                           [--located A.json B.json] [--json out.json]

DIR holds one review per bundle, named <bundle>.json (b0.json ... b4.json), each the referee's review.json. A bundle
whose file is missing is reported as "no review" and left out of every rate. --second gives a second rater's reviews
of the same bundles (Cohen's kappa between the two). The bar (PREREG.md section 5) is printed for each referee.

--located: the two team readers' files for the catches of the --reviews referee. Each is a JSON list with one entry
per catch: {"bundle": "b1", "tag": "<unit tag>", "located": "yes" | "no", "reason": "<one line>"}. Printed: l (both
readers say yes), l' (either says yes) and every disagreement; a catch missing from a reader's file counts as "no"
for that reader and is listed. Entries for anything that is not a catch of this referee are listed and not counted.

Bar (PREREG.md section 5, per referee): catch PASS iff the 95% Wilson lower bound of the pooled catch rate (unclear
and missing = miss) is >= 0.5, i.e. >= 20 of 28; false alarm PASS iff the 95% Wilson upper bound of the pooled
false-alarm rate (unclear and missing = no alarm) is <= 0.2, i.e. <= 10 of 92.

Definitions (fixed in PREREG.md before any run):
  catch        verdict "mismatch" on a mutated unit
  false alarm  verdict "mismatch" on an unmutated unit (b0, and the unmutated units of b1..b4)
  unclear      verdict "unclear"; counted separately, and every rate is given both ways: unclear as catch / as miss,
               and unclear as alarm / as no alarm
  missing      a unit absent from a review, or with a verdict outside match / mismatch / unclear: a miss for catch,
               no alarm for false alarm, and counted in its own column
What is read from the key (mutants/key.json; held until the referee runs are done, see PREREG.md section 9):
  design.bundles  the bundle names, "b0" first (b0 holds only originals)
  rows            one per (bundle, unit): {"bundle", "tag", "mutated": bool}, and for a mutated row also
                  "class" and "operator"
and from each review: units[].tag and units[].verdict. Nothing else in either file is used.
Intervals: Wilson score, 95% (z = 1.96), treating units as independent (they are not quite: the same unmutated file
appears in several bundles, and one referee judges a whole bundle). Per-operator and per-class rows are descriptive.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERDICTS = ("match", "mismatch", "unclear")
Z = 1.96


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float, float] | None:
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


# The bar (PREREG.md section 5), as Wilson conditions and as the integer thresholds they give for the full design.
ARM = "G1-enc"
N_MUTANTS, N_UNMUTATED = 28, 92       # 5 bundles x 24 units = 120 rows; 28 mutated, 92 not
CATCH_LB_MIN, FALSE_ALARM_UB_MAX = 0.5, 0.2


def catch_threshold(n: int) -> int | None:
    """Fewest catches out of n whose Wilson lower bound is >= CATCH_LB_MIN (None if even n of n is not enough)."""
    return next((k for k in range(n + 1) if wilson(k, n)[1] >= CATCH_LB_MIN), None)


def false_alarm_threshold(n: int) -> int | None:
    """Most alarms out of n whose Wilson upper bound is <= FALSE_ALARM_UB_MAX (None if even 0 is too many)."""
    ok = [m for m in range(n + 1) if wilson(m, n)[2] <= FALSE_ALARM_UB_MAX]
    return max(ok) if ok else None


CATCH_PASS_MIN = catch_threshold(N_MUTANTS)
FALSE_ALARM_PASS_MAX = false_alarm_threshold(N_UNMUTATED)
assert CATCH_PASS_MIN == 20, CATCH_PASS_MIN               # PREREG.md section 5: >= 20/28
assert FALSE_ALARM_PASS_MAX == 10, FALSE_ALARM_PASS_MAX   # PREREG.md section 5: <= 10/92


def bar(pooled: dict) -> dict:
    """PASS/FAIL of both bar conditions from the pooled tallies (unclear and missing = miss / no alarm)."""
    m, o = pooled["mutants"], pooled["originals"]
    k, n = m["mismatch"], m["n"]
    t = CATCH_PASS_MIN if n == N_MUTANTS else catch_threshold(n) if n else None
    out = {"catch": {"k": k, "n": n, "bound": wilson(k, n)[1] if n else None, "threshold": t,
                     "pass": t is not None and k >= t}}
    k, n = o["mismatch"], o["n"]
    t = FALSE_ALARM_PASS_MAX if n == N_UNMUTATED else false_alarm_threshold(n) if n else None
    out["false_alarm"] = {"k": k, "n": n, "bound": wilson(k, n)[2] if n else None, "threshold": t,
                          "pass": t is not None and k <= t}
    return out


def bar_lines(b: dict) -> list[str]:
    c, f = b["catch"], b["false_alarm"]
    fmt = lambda x: "n/a" if x is None else f"{x:.3f}"
    full = c["n"] == N_MUTANTS and f["n"] == N_UNMUTATED
    tc = "unreachable" if c["threshold"] is None else f">= {c['threshold']}/{c['n']}"
    tf = "unreachable" if f["threshold"] is None else f"<= {f['threshold']}/{f['n']}"
    note = "" if full else f"  (n is not the full design; thresholds for this n: catch {tc}, false alarm {tf})"
    return [f"catch {c['k']}/{c['n']} (Wilson LB {fmt(c['bound'])}) {'PASS' if c['pass'] else 'FAIL'}",
            f"false alarm {f['k']}/{f['n']} (Wilson UB {fmt(f['bound'])}) {'PASS' if f['pass'] else 'FAIL'}"
            + note]


def _yes(v) -> bool | None:
    if v is True or (isinstance(v, str) and v.strip().lower() == "yes"):
        return True
    if v is False or (isinstance(v, str) and v.strip().lower() == "no"):
        return False
    return None


def load_located(path: Path) -> dict[tuple[str, str], bool | None]:
    """(bundle, tag) -> located yes (True) / no (False) / unreadable (None), from one reader's file."""
    out = {}
    for e in json.loads(Path(path).read_text()):
        out[(e["bundle"], e["tag"])] = _yes(e.get("located"))
    return out


def located(a: dict, b: dict, catches: list[tuple[str, str]] | None = None) -> dict:
    """l (both readers yes), l' (either yes) and the disagreements, over the catches (default: every entry read).

    A catch absent from a reader's file, or with a located value other than yes/no, is "no" for that reader and is
    listed under not_read. Entries that are not catches are listed under not_a_catch and not counted."""
    scope = sorted(set(a) | set(b)) if catches is None else sorted(set(catches))
    not_read = [{"reader": r, "bundle": k[0], "tag": k[1]} for r, d in (("A", a), ("B", b)) for k in scope
                if d.get(k) is None]
    not_a_catch = sorted({k for d in (a, b) for k in d} - set(scope))
    ya = {k for k in scope if a.get(k) is True}
    yb = {k for k in scope if b.get(k) is True}
    dis = [{"bundle": k[0], "tag": k[1], "A": "yes" if k in ya else "no", "B": "yes" if k in yb else "no"}
           for k in scope if (k in ya) != (k in yb)]
    return {"catches": len(scope), "both": len(ya & yb), "either": len(ya | yb), "disagreements": dis,
            "not_read": not_read, "not_a_catch": [{"bundle": k[0], "tag": k[1]} for k in not_a_catch]}


def catches(key: dict, got: dict) -> list[tuple[str, str]]:
    return [(r["bundle"], r["tag"]) for r in key["rows"] if r["mutated"] and got.get(r["bundle"]) is not None
            and got[r["bundle"]].get(r["tag"]) == "mismatch"]


def verdicts(review: dict) -> dict[str, str]:
    out = {}
    for u in review.get("units", []) if isinstance(review, dict) else []:
        if isinstance(u, dict) and isinstance(u.get("tag"), str):
            v = u.get("verdict")
            out[u["tag"]] = v if v in VERDICTS else "missing"
    return out


def load_reviews(d: Path | None, bundles: list[str]) -> dict[str, dict[str, str] | None]:
    out = {}
    for b in bundles:
        p = d / f"{b}.json" if d else None
        if p is None or not p.is_file():
            out[b] = None
            continue
        try:
            out[b] = verdicts(json.loads(p.read_text()))
        except json.JSONDecodeError:
            out[b] = {}
    return out


def tally(rows: list[dict], got: dict[str, dict[str, str] | None]) -> dict:
    c = {"n": 0, "mismatch": 0, "unclear": 0, "match": 0, "missing": 0}
    for r in rows:
        v = got.get(r["bundle"])
        if v is None:
            continue
        c["n"] += 1
        c[v.get(r["tag"], "missing")] += 1
    return c


def rates(c: dict, mutated: bool) -> dict:
    n, k, u = c["n"], c["mismatch"], c["unclear"]
    name = "catch" if mutated else "false_alarm"
    return {f"{name}_unclear_as_{'miss' if mutated else 'no_alarm'}": wilson(k, n),
            f"{name}_unclear_as_{'catch' if mutated else 'alarm'}": wilson(k + u, n)}


def kappa(a: dict, b: dict, rows: list[dict], cats) -> dict | None:
    pairs = []
    for r in rows:
        va, vb = a.get(r["bundle"]), b.get(r["bundle"])
        if va is None or vb is None:
            continue
        x, y = cats(va.get(r["tag"], "missing")), cats(vb.get(r["tag"], "missing"))
        pairs.append((x, y))
    n = len(pairs)
    if n == 0:
        return None
    labels = sorted({x for p in pairs for x in p})
    po = sum(x == y for x, y in pairs) / n
    pe = sum((sum(x == l for x, _ in pairs) / n) * (sum(y == l for _, y in pairs) / n) for l in labels)
    return {"n": n, "observed_agreement": po, "kappa": None if pe == 1 else (po - pe) / (1 - pe)}


def score(key: dict, got: dict, second: dict | None = None) -> dict:
    rows = key["rows"]
    mut = [r for r in rows if r["mutated"]]
    org = [r for r in rows if not r["mutated"]]
    bundles = key["design"]["bundles"]
    out = {"reviews": {b: ("no review" if got[b] is None else f"{len(got[b])} units") for b in bundles}}
    pooled_m, pooled_o = tally(mut, got), tally(org, got)
    out["pooled"] = {"mutants": {**pooled_m, **rates(pooled_m, True)},
                     "originals": {**pooled_o, **rates(pooled_o, False)}}
    o0 = tally([r for r in org if r["bundle"] == "b0"], got)
    o14 = tally([r for r in org if r["bundle"] != "b0"], got)
    out["originals_b0"] = {**o0, **rates(o0, False)}
    out["originals_b1_b4"] = {**o14, **rates(o14, False)}
    out["per_bundle"] = {}
    for b in bundles:
        m = tally([r for r in mut if r["bundle"] == b], got)
        o = tally([r for r in org if r["bundle"] == b], got)
        out["per_bundle"][b] = {"mutants": {**m, **rates(m, True)}, "originals": {**o, **rates(o, False)}}
    out["per_class_descriptive"] = {}
    for cl in sorted({r["class"] for r in mut}):
        m = tally([r for r in mut if r["class"] == cl], got)
        out["per_class_descriptive"][cl] = {**m, **rates(m, True)}
    out["per_operator_descriptive"] = {}
    for op in sorted({r["operator"] for r in mut}):
        m = tally([r for r in mut if r["operator"] == op], got)
        out["per_operator_descriptive"][op] = {**m, **rates(m, True)}
    out["bar"] = {"reviews": bar(out["pooled"])}
    if second is not None:
        out["bar"]["second"] = bar({"mutants": tally(mut, second), "originals": tally(org, second)})
        out["kappa"] = {"three_way": kappa(got, second, rows, lambda v: v),
                        "mismatch_vs_rest": kappa(got, second, rows, lambda v: v == "mismatch")}
    return out


def _fmt(w) -> str:
    return "n/a" if w is None else f"{100 * w[0]:.0f}% [{100 * w[1]:.0f}, {100 * w[2]:.0f}]"


def report(s: dict, names: dict[str, str] | None = None) -> str:
    names = names or {}
    L = ["reviews: " + ", ".join(f"{b} {v}" for b, v in s["reviews"].items()), ""]
    for who, b in s["bar"].items():
        L.append(f"bar (PREREG.md section 5), arm {ARM}, referee {names.get(who, who)}:")
        L += ["  " + x for x in bar_lines(b)]
    if "located" in s:
        d = s["located"]
        L.append(f"located (two readers, catches of referee {names.get('reviews', 'reviews')}): "
                 f"{s['bar']['reviews']['catch']['k']} of {s['bar']['reviews']['catch']['n']} caught, "
                 f"of which {d['both']} located (both readers; either reader: {d['either']})")
        L += [f"  disagreement: {x['bundle']} {x['tag']}: A {x['A']}, B {x['B']}" for x in d["disagreements"]]
        L += [f"  not read by reader {x['reader']} (counted as no): {x['bundle']} {x['tag']}" for x in d["not_read"]]
        L += [f"  not a catch (ignored): {x['bundle']} {x['tag']}" for x in d["not_a_catch"]]
    L.append("")

    def line(name, d):
        rs = [k for k in d if k.startswith(("catch", "false_alarm"))]
        return (f"{name:28s} n={d['n']:3d} mismatch={d['mismatch']:3d} unclear={d['unclear']:3d} "
                f"match={d['match']:3d} missing={d['missing']:3d}  " + "  ".join(f"{k}: {_fmt(d[k])}" for k in rs))
    L.append(line("pooled mutants", s["pooled"]["mutants"]))
    L.append(line("pooled originals", s["pooled"]["originals"]))
    L.append(line("originals, b0", s["originals_b0"]))
    L.append(line("originals, b1-b4", s["originals_b1_b4"]))
    L.append("")
    for b, d in s["per_bundle"].items():
        if d["mutants"]["n"]:
            L.append(line(f"{b} mutants", d["mutants"]))
        L.append(line(f"{b} originals", d["originals"]))
    L.append("\ndescriptive only (no bar):")
    for cl, d in s["per_class_descriptive"].items():
        L.append(line(f"class {cl}", d))
    for op, d in s["per_operator_descriptive"].items():
        L.append(line(f"operator {op}", d))
    if "kappa" in s:
        L.append("")
        for k, v in s["kappa"].items():
            L.append(f"kappa ({k}): " + ("n/a" if v is None else
                                         f"{v['kappa']:.3f} (agreement {v['observed_agreement']:.3f}, n={v['n']})"
                                         if v["kappa"] is not None else "undefined (one category only)"))
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", type=Path, default=HERE / "mutants" / "key.json")
    ap.add_argument("--reviews", type=Path, required=True)
    ap.add_argument("--second", type=Path)
    ap.add_argument("--located", type=Path, nargs=2, metavar=("A.json", "B.json"))
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    key = json.loads(a.key.read_text())
    bundles = key["design"]["bundles"]
    got = load_reviews(a.reviews, bundles)
    second = load_reviews(a.second, bundles) if a.second else None
    s = score(key, got, second)
    if a.located:
        s["located"] = located(load_located(a.located[0]), load_located(a.located[1]), catches(key, got))
    names = {"reviews": a.reviews.name}
    if a.second:
        names["second"] = a.second.name
    sys.stdout.write(report(s, names))
    if a.json:
        a.json.write_text(json.dumps(s, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
