"""SEEN rows and the seen report of the limiter / stencil cross-check (development, not a result).

    uv run python benchmark/crosscheck_ls/make_seen.py            # SEEN_append.jsonl + seen_report.json here
    uv run python benchmark/crosscheck_ls/make_seen.py --append   # also append the rows to benchmark/artifacts/SEEN.jsonl

SEEN ROWS (SEEN_append.jsonl): one line per object of the item set that is not a mutant (exact, short, rounded
copies), in the format of the Runge-Kutta rows of benchmark/artifacts/SEEN.jsonl written by
benchmark/crosscheck_rk/make_seen.py: name, family (the limiter or stencil it is a copy of; a slope form is in the
family of its phi twin), source, digits, variant, normalized, sha256 = tools/seen_match.digest(normalized). As there,
mutants are not rows: they are matched through items.jsonl itself. The normalized form reads every constant on the
safe side of tools/seen_match.read: integers and fractions exact, EVERY decimal its half-ulp box (even a short one),
each entry ["p/q", "p/q"]:
  limiter: {"type": "L", "form": "phi" | "slope", "phi": the tree with every {"const": t} -> {"const": [lo, hi]}}
  stencil: {"type": "S", "weights": {k: [[lo, hi], ...]}, "nu_range": [[lo, hi], [lo, hi]]}

THE APPEND. benchmark/artifacts/SEEN.jsonl is pinned by sha256 in benchmark/ARTIFACT_PREREG.md section 9 (checked by
tests/test_artifact_prereg.py); appending changes the file, so the append needs a dated PIN line in the same commit:
since the 2026-12-06 PREREG LAYOUT line that is a new entry file in benchmark/prereg/ (see its README.md), not a line
appended to ARTIFACT_PREREG.md, which is frozen. `--append` appends only rows whose name is not already in the file (append-only, idempotent).

seen_report.json: every object's two digests (the safe reading above, and the typed object of typed_entry at S = 6,
which is what round-2 exclusion of a mutant compares: "typed object equal to a SEEN or cross-check item"); false
matches (objects of different families whose normalized forms have the same shape and intersecting enclosures in
every entry) among the non-mutant copies at each digit count and over the whole list; for each family, whether its
non-mutant copies match each other.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import seen_match as SM                                   # noqa: E402
from physverify.typed_entry import typed_entry            # noqa: E402

OUT = ROOT / "benchmark" / "artifacts" / "SEEN.jsonl"
S = 6


def iv_text(lo, hi):
    return [f"{lo.numerator}/{lo.denominator}", f"{hi.numerator}/{hi.denominator}"]


def read_safe(t):
    return iv_text(*SM.read(t))


def read_typed(t):
    x = typed_entry(t, S)
    return iv_text(x[1], x[1]) if x[0] == "exact" else iv_text(x[1], x[2])


def map_tree(t, fn):
    (k, v), = t.items()
    if k == "const":
        return {"const": fn(v)}
    if k == "var":
        return {"var": v}
    if k in ("neg", "abs"):
        return {k: map_tree(v, fn)}
    return {k: [map_tree(x, fn) for x in v]}


def normalize(item, fn):
    raw = item["raw"]
    if item["type"] == "L":
        return {"type": "L", "form": raw["form"], "phi": map_tree(raw["phi"], fn)}
    return {"type": "S", "weights": {k: [fn(x) for x in row] for k, row in raw["weights"].items()},
            "nu_range": [fn(x) for x in raw["nu_range"]]}


def meets(n1, n2) -> bool:
    """Same shape and every pair of enclosures intersects."""
    def walk(a, b):
        if isinstance(a, list) and len(a) == 2 and all(isinstance(x, str) for x in a):
            if not (isinstance(b, list) and len(b) == 2 and all(isinstance(x, str) for x in b)):
                return False
            return max(Fraction(a[0]), Fraction(b[0])) <= min(Fraction(a[1]), Fraction(b[1]))
        if isinstance(a, dict):
            return isinstance(b, dict) and a.keys() == b.keys() and all(walk(a[k], b[k]) for k in a)
        if isinstance(a, list):
            return isinstance(b, list) and len(a) == len(b) and all(walk(x, y) for x, y in zip(a, b))
        return a == b
    return walk(n1, n2)


def objects():
    """[(object id, item)] one item per object, in items.jsonl order."""
    out, seen = [], set()
    for line in (HERE / "items.jsonl").read_text().splitlines():
        it = json.loads(line)
        oid = it["id"].rsplit("/", 1)[0]
        if oid not in seen:
            seen.add(oid)
            out.append((oid, it))
    return out


def family(it):
    return it.get("twin") or it["source"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--append", action="store_true")
    a = ap.parse_args(argv)
    objs, rows, all_objs = objects(), [], []
    for oid, it in objs:
        norm = normalize(it, read_safe)
        typed = normalize(it, read_typed)
        rec = {"object": oid, "family": family(it), "variant": it["variant"], "digits": it["digits"],
               "operator": it["operator"], "sha256": SM.digest(norm), "typed_sha256": SM.digest(typed)}
        all_objs.append((rec, norm))
        if it["operator"] == "none":
            rows.append({"name": oid, "family": family(it), "source": f"benchmark/crosscheck_ls/items.jsonl "
                         f"({it['variant']})", "digits": it["digits"], "variant": it["variant"],
                         "normalized": norm, "sha256": SM.digest(norm)})
    (HERE / "SEEN_append.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    if a.append:
        have = {json.loads(x)["name"] for x in OUT.read_text().splitlines() if x.strip()}
        new = [r for r in rows if r["name"] not in have]
        with open(OUT, "a") as fh:
            for r in new:
                fh.write(json.dumps(r, sort_keys=True) + "\n")
        print(f"appended {len(new)} rows to {OUT.relative_to(ROOT)}")
    rep = {"n_objects": len(all_objs), "n_seen_rows": len(rows), "objects": [r for r, _ in all_objs],
           "false_matches": {}, "copies_match": {},
           "distinct_typed_digests": len({r["typed_sha256"] for r, _ in all_objs}),
           "mutants_typed_equal_to_a_non_mutant": sorted(
               r["object"] for r, _ in all_objs if r["operator"] != "none"
               and r["typed_sha256"] in {x["typed_sha256"] for x, _ in all_objs if x["operator"] == "none"})}
    base = [(r, n) for r, n in all_objs if r["operator"] == "none"]
    for d in (6, 10, 15, "all"):
        group = base if d == "all" else [(r, n) for r, n in base if r["digits"] == d]
        fm = [(x["object"], y["object"]) for (x, nx), (y, ny) in combinations(group, 2)
              if x["family"] != y["family"] and meets(nx, ny)]
        rep["false_matches"][str(d)] = {"copies": len(group), "false_matches": fm}
    for fam in sorted({r["family"] for r, _ in base}):
        group = [(r, n) for r, n in base if r["family"] == fam]
        # a slope form never meets its phi twin (different trees); compare within each form
        miss = [(x["object"], y["object"]) for (x, nx), (y, ny) in combinations(group, 2)
                if nx.get("form") == ny.get("form") and not meets(nx, ny)]
        rep["copies_match"][fam] = {"copies": len(group), "non_matching_pairs": miss}
    (HERE / "seen_report.json").write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    print(f"{len(rows)} SEEN rows, {len(all_objs)} objects; false matches:",
          {d: len(v["false_matches"]) for d, v in rep["false_matches"].items()},
          "non-matching copies:", {f: len(v["non_matching_pairs"]) for f, v in rep["copies_match"].items()
                                   if v["non_matching_pairs"]})


if __name__ == "__main__":
    main()
