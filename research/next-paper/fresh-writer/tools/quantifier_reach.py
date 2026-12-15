"""Arm S: which population units can reach the quantifier branch and the BINDER-ORDER guard (PREREG-S.md section 7).

Usage (from the repository root, read-only):
  uv run python research/next-paper/fresh-writer/tools/quantifier_reach.py

It splits every reference statement of `harness/data/references.json` with the harness's own `structure.split` (the
push_neg normal form: one quantifier block over the real parameters, a domain, a literal) and maps the 108 rows of
`population.txt` to their reference through `harness/controls-v3b/population_map.json`. It prints:

- over the reference records: the number of parameters k per record and every record with k >= 2;
- over the population: units by (quantifier of the reference, verdict); the units whose reference is existential
  (the only ones the "F universal, R existential" branch can reach), how many are REFUTED, in how many clusters
  (last column of `population.txt`) and how many are pilot units (`pilot-units.txt`);
- the units whose reference has k >= 2 parameters (the only ones the BINDER-ORDER guard can act on), with their
  clusters and pilot units;
- the parameter binders and their types, over the population units and over all records.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARM = HERE.parent
H = ARM / "harness"
sys.path.insert(0, str(H))
import structure as S  # noqa: E402


def rows(path: Path) -> list[list[str]]:
    return [ln.split(" | ") for ln in path.read_text().splitlines() if ln and not ln.startswith("#")]


def ty(t) -> str:
    if t is None:
        return "untyped (counts as ℝ)"
    return t[1] if isinstance(t, tuple) and len(t) == 2 and t[0] == "id" else str(t)


def main() -> int:
    refs = json.loads((H / "data" / "references.json").read_text())["references"]
    umap = json.loads((H / "controls-v3b" / "population_map.json").read_text())["units"]
    pop = rows(ARM / "population.txt")
    cluster = {r[0]: r[-1] for r in pop}
    pilot = {r[0] for r in rows(ARM / "pilot-units.txt")}
    if set(umap) != set(cluster):
        sys.exit("population_map.json and population.txt list different units")

    info = {}
    for key, r in refs.items():
        s = S.split(r["statement"])
        info[key] = {"quant": s.quant, "params": s.params, "verdict": r["verdict"], "check": r["lean_check"]}

    print("reference records:", len(refs))
    print("  k (parameters) per record:", dict(sorted(collections.Counter(len(v["params"]) for v in info.values()).items())))
    for key, v in sorted(info.items()):
        if len(v["params"]) >= 2:
            print("    k = %d %s %s %s %s | %s" % (len(v["params"]), [n for n, _ in v["params"]], v["quant"],
                                               v["verdict"], v["check"], key))

    def ref(uid):
        return info[umap[uid]["key"]]

    def summary(uids):
        cl = {cluster[u] for u in uids}
        return "%d units, %d clusters, %d pilot units" % (len(uids), len(cl), len(set(uids) & pilot))

    print("population units:", len(umap))
    qv = collections.Counter((str(ref(u)["quant"]), ref(u)["verdict"]) for u in umap)
    print("  (reference quantifier, verdict):", dict(sorted(qv.items())))
    ex = sorted(u for u in umap if ref(u)["quant"] == "exists")
    ex_ref = [u for u in ex if ref(u)["verdict"] == "REFUTED"]
    print("  existential references:", summary(ex), "| of them REFUTED:", len(ex_ref))
    for u in ex:
        print("    %s %s %s %s%s" % (cluster[u], ref(u)["check"], ref(u)["verdict"], u, " [pilot]" if u in pilot else ""))
    kk = sorted(u for u in umap if len(ref(u)["params"]) >= 2)
    print("  references with k >= 2:", summary(kk), "| k:",
          dict(sorted(collections.Counter(len(ref(u)["params"]) for u in kk).items())))
    for u in kk:
        print("    %s k = %d %s %s%s" % (cluster[u], len(ref(u)["params"]), [n for n, _ in ref(u)["params"]], u,
                                      " [pilot]" if u in pilot else ""))

    pop_types = collections.Counter(ty(t) for u in umap for _, t in ref(u)["params"])
    all_types = collections.Counter(ty(t) for v in info.values() for _, t in v["params"])
    print("parameter binders: population units %d %s; all records %d %s" % (
        sum(pop_types.values()), dict(pop_types), sum(all_types.values()), dict(all_types)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
