"""Revision 9: clusters and in-stratum ranks of the second pilot, and the cluster counts of the full run's unit sets.
Read-only. Usage: uv run python research/next-paper/fresh-writer/tools/pilot2_clusters.py"""

import hashlib
from pathlib import Path

FW = Path(__file__).resolve().parent.parent
SEED2 = "P2 arm S pilot 2, 2026-12-15"


def rows(name):
    return [[c.strip() for c in line.split(" | ")] for line in (FW / name).read_text().splitlines()
            if line.strip() and not line.startswith("#")]


pop = rows("population.txt")
row = {r[0]: r for r in pop}
p1 = [r[0] for r in rows("pilot-units.txt")]
p2 = [r[0] for r in rows("pilot2-units.txt")]
rest = [r for r in pop if r[0] not in p1]
full = [r for r in rest if r[0] not in p2]
p1_clusters = {row[u][-1] for u in p1}
full_clusters = {r[-1] for r in full}


def rank(u):
    return hashlib.sha256(f"{SEED2}\n{u}".encode()).hexdigest()


for u in p2:
    r = row[u]
    order = [x[0] for x in sorted((x for x in rest if x[1] == r[1]), key=lambda x: rank(x[0]))]
    shared = "shares a pilot-1 cluster" if r[-1] in p1_clusters else "-"
    print(f"{r[1]} | rank {order.index(u) + 1} | tag {r[4]} | lam_pole {r[5]} | {r[-1]} | {shared} | {u}")
print(f"pilot 2: {len(p2)} units in {len({row[u][-1] for u in p2})} clusters; "
      f"{len({row[u][-1] for u in p2} & p1_clusters)} shared with pilot 1, "
      f"{len({row[u][-1] for u in p2} & full_clusters)} also holding units of the full run")
print(f"outside pilot 1: {len(rest)} units in {len({r[-1] for r in rest})} clusters")
print(f"in neither pilot: {len(full)} units in {len(full_clusters)} clusters")
print(f"population: {len(pop)} units in {len({r[-1] for r in pop})} clusters")
