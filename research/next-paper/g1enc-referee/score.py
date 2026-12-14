"""Score referee reviews of the v2 bundles against the answer key.

Usage:
  uv run python research/next-paper/g1enc-referee/score.py --reviews DIR [--second DIR2] [--key mutants/key.json]
                                                           [--json out.json]

DIR holds one review per bundle, named <bundle>.json (b0.json ... b4.json), each the referee's review.json. A bundle
whose file is missing is reported as "no review" and left out of every rate. --second gives a second rater's reviews
of the same bundles (Cohen's kappa between the two, no bar).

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
    if second is not None:
        out["kappa"] = {"three_way": kappa(got, second, rows, lambda v: v),
                        "mismatch_vs_rest": kappa(got, second, rows, lambda v: v == "mismatch")}
    return out


def _fmt(w) -> str:
    return "n/a" if w is None else f"{100 * w[0]:.0f}% [{100 * w[1]:.0f}, {100 * w[2]:.0f}]"


def report(s: dict) -> str:
    L = ["reviews: " + ", ".join(f"{b} {v}" for b, v in s["reviews"].items()), ""]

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
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    key = json.loads(a.key.read_text())
    bundles = key["design"]["bundles"]
    got = load_reviews(a.reviews, bundles)
    second = load_reviews(a.second, bundles) if a.second else None
    s = score(key, got, second)
    sys.stdout.write(report(s))
    if a.json:
        a.json.write_text(json.dumps(s, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
