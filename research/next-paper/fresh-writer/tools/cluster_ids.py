"""PREREG-S sections 4, 8: cluster ids of the C1 range-keyed units and of the pilot units, from population.txt.
Usage: uv run python research/next-paper/fresh-writer/tools/cluster_ids.py ."""
import sys
from pathlib import Path

d = Path(sys.argv[1]) / "research/next-paper/fresh-writer"
rows = [l.split(" | ") for l in (d / "population.txt").read_text().splitlines()[2:]]
cl = {r[0]: r[11] for r in rows}
print("range-keyed units (cluster, 10.ii target, lam_pole, 10.ii nu0-pole, unit id):")
for r in rows:
    if r[1] in ("positivity", "tvd_harten", "lmp_claim") or ":: tv_increase ::" in r[0] \
            or ":: max_principle_violation ::" in r[0]:
        print(" ", r[11], r[4], "pole=" + r[5], r[6], "::", r[0])
print("pilot units (cluster, unit id):")
pilot = [l.split(" | ")[0] for l in (d / "pilot-units.txt").read_text().splitlines()[2:]]
for u in pilot:
    print(" ", cl[u], u)
print("pilot clusters:", len({cl[u] for u in pilot}))
