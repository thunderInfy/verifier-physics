"""Revision 9 (OPEN.md item 32 (f)): the preregistered sensitivity that drops every unit in a cluster holding a
pilot-1 unit. Lists those clusters with their units outside pilot 1, and the unit and cluster counts of the full
run's two unit sets (the 88 in neither pilot, the 98 outside pilot 1) with and without them, and the zero-error
bounds (exact one-sided 95% Clopper-Pearson 1 - 0.05^(1/n), rule of three 3/n) for those counts.
Read-only. Usage: uv run python research/next-paper/fresh-writer/tools/pilot1_clusters.py"""

from pathlib import Path

FW = Path(__file__).resolve().parent.parent


def rows(name):
    return [[c.strip() for c in line.split(" | ")] for line in (FW / name).read_text().splitlines()
            if line.strip() and not line.startswith("#")]


def bounds(n):
    return f"bound {1 - 0.05 ** (1 / n):.4f}, rule of three {3 / n:.4f}"


pop = rows("population.txt")
cluster = {r[0]: r[-1] for r in pop}
p1 = [r[0] for r in rows("pilot-units.txt")]
p2 = [r[0] for r in rows("pilot2-units.txt")]
p1_clusters = sorted({cluster[u] for u in p1})
rest = [r[0] for r in pop if r[0] not in p1]
full = [u for u in rest if u not in p2]

print(f"pilot 1: {len(p1)} units in {len(p1_clusters)} clusters: {', '.join(p1_clusters)}")
for c in p1_clusters:
    others = [u for u in rest if cluster[u] == c]
    if others:
        print(f"{c}: {len(others)} unit(s) outside pilot 1 ({sum(u in p2 for u in others)} in pilot 2)")
        for u in others:
            print(f"  {'pilot 2' if u in p2 else 'the 88 '} | {u}")
for name, units in (("the 88 (neither pilot)", full), ("the 98 (outside pilot 1)", rest)):
    kept = [u for u in units if cluster[u] not in p1_clusters]
    dropped = [u for u in units if cluster[u] in p1_clusters]
    m, mk = len({cluster[u] for u in units}), len({cluster[u] for u in kept})
    print(f"{name}: {len(units)} units in {m} clusters; drops {len(dropped)} units in "
          f"{len({cluster[u] for u in dropped})} clusters; keeps {len(kept)} units in {mk} clusters")
    print(f"  per unit n = {len(kept)}: {bounds(len(kept))}; per cluster m = {mk}: {bounds(mk)}")
