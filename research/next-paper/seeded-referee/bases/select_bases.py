"""Seeded-referee study, PREREG.md section 7 ("Bases"): select the units of the new base writer run and split them into
writer runs. Nothing here stages, spawns or reads a writer output.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/bases/select_bases.py           # print; write the files below
  uv run python research/next-paper/seeded-referee/bases/select_bases.py --check   # exit 1 if a file would differ

Rules:
  1. Covered clusters = the clusters (population.txt's last column) of the arm S writer texts USABLE as bases by the
     first probe's labels (probe/PROBE.md, judgement call 1): every unit of pilot-units.txt and pilot2-units.txt
     except pilot 2's w01 (UNDECIDED), w03 (STRUCTURE_DIFFERS) and w09 (POLE-ONLY); the w ids are mapped to units by
     pilot 2's stage manifest and the population map. Asserted: 18 clusters hold an arm S text, 15 a usable one, so
     73 - 15 = 58 clusters are uncovered.
  2. For each uncovered cluster, the selected unit is the one with the smallest sha256(SEED_W + "\\n" + <unit id>)
     (lowercase hex compared as a string) among the cluster's rows that are not pilot-1 or pilot-2 units. A cluster
     with no such row stays uncovered (uncovered.txt, with the reason).
  3. Writer runs of at most 25 units: r = ceil(N / 25), sizes as equal as possible with earlier runs one larger,
     filled with consecutive units in ascending order of the same hash. Runs k1, k2, ...

Reads, and never writes, research/next-paper/fresh-writer/ (frozen). Writes units.txt, k<i>.txt and uncovered.txt
next to this file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FW = ROOT / "research" / "next-paper" / "fresh-writer"
POP = FW / "population.txt"
PILOT1 = FW / "pilot-units.txt"
PILOT2 = FW / "pilot2-units.txt"
PILOT2_MANIFEST = FW / "runs" / "pilot2" / "writer" / "s2" / "stage-manifest.json"
MAP = FW / "harness" / "controls-v3c" / "population_map.json"
BRIEF = FW / "writer-prompt.md"

SEED_W = "seeded referee bases"
MAX_RUN = 25
DROPPED = {"w01": "UNDECIDED", "w03": "STRUCTURE_DIFFERS", "w09": "POLE-ONLY"}   # pilot 2, PROBE.md judgement call 1
BRIEF_SHA256 = "1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf"
POP_SHA256 = "01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94"

# Counts the brief and CENSUS.md sections 1-2 fix; any other value stops the selection.
N_CLUSTERS = 73
N_TEXT_CLUSTERS = 18
N_USABLE_CLUSTERS = 15
N_USABLE_TEXTS = 17


class Refused(Exception):
    pass


def rows(path: Path) -> list[str]:
    return [line for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def cols(line: str) -> list[str]:
    return line.split(" | ")


def rank(uid: str) -> str:
    return hashlib.sha256((SEED_W + "\n" + uid).encode()).hexdigest()


def sizes(n: int) -> list[int]:
    r = math.ceil(n / MAX_RUN)
    q, extra = divmod(n, r)
    return [q + 1 if i < extra else q for i in range(r)]


def select() -> dict:
    if hashlib.sha256(POP.read_bytes()).hexdigest() != POP_SHA256:
        raise Refused("population.txt sha256 differs from the pinned file")
    if hashlib.sha256(BRIEF.read_bytes()).hexdigest() != BRIEF_SHA256:
        raise Refused("writer-prompt.md sha256 differs from PREREG-S section 15's")
    pop = {cols(r)[0]: r for r in rows(POP)}
    cluster = {uid: cols(r)[-1] for uid, r in pop.items()}
    p1 = [cols(r)[0] for r in rows(PILOT1)]
    p2 = [cols(r)[0] for r in rows(PILOT2)]
    pilots = set(p1) | set(p2)
    if len(p1) != 10 or len(p2) != 10 or len(pilots) != 20 or not pilots <= set(pop):
        raise Refused("the pilot files do not hold 20 distinct population units")

    # Pilot 2's dropped bases: w id -> unit key (stage manifest) -> unit id (population map, key or copy).
    ids = json.loads(PILOT2_MANIFEST.read_text())["ids"]
    by_key = {}
    for uid, u in json.loads(MAP.read_text())["units"].items():
        for k in [u["key"], *u["copies"].values()]:
            by_key[k] = uid
    dropped = {}
    for w, why in DROPPED.items():
        uid = by_key[ids[w]]
        if uid not in p2:
            raise Refused(f"pilot 2 {w} maps to {uid}, which is not a pilot-2 unit")
        dropped[uid] = (w, why)
    usable = [u for u in p1 + p2 if u not in dropped]

    clusters = sorted(set(cluster.values()))
    text_cl = {cluster[u] for u in pilots}
    usable_cl = {cluster[u] for u in usable}
    got = (len(clusters), len(text_cl), len(usable_cl), len(usable))
    want = (N_CLUSTERS, N_TEXT_CLUSTERS, N_USABLE_CLUSTERS, N_USABLE_TEXTS)
    if got != want:
        raise Refused(f"(clusters, clusters with a text, with a usable text, usable texts) = {got}, expected {want}")
    uncovered = [c for c in clusters if c not in usable_cl]
    if len(uncovered) != N_CLUSTERS - N_USABLE_CLUSTERS:
        raise Refused(f"{len(uncovered)} uncovered clusters")

    selected, left = [], []
    for c in uncovered:
        cand = sorted((rank(u), u) for u in pop if cluster[u] == c and u not in pilots)
        if cand:
            selected.append(cand[0][1])
        else:
            members = sorted(u for u in pop if cluster[u] == c)
            why = "; ".join(
                f"pilot 2 {dropped[u][0]} ({dropped[u][1]})" if u in dropped else "pilot unit" for u in members)
            left.append((c, f"no row outside the pilots: its {len(members)} unit(s) are pilot units, the writer text "
                             f"of each dropped as a base ({why})", members))
    n = len(selected)
    if (n != len(uncovered) - len(left) or len({cluster[u] for u in selected}) != n
            or any(u in pilots for u in selected) or any(cluster[u] in usable_cl for u in selected)):
        raise Refused("selection checks failed")

    order = sorted(selected, key=rank)
    runs, i = [], 0
    for s in sizes(n):
        runs.append(order[i:i + s])
        i += s
    return {"pop": pop, "cluster": cluster, "usable": usable, "usable_cl": usable_cl, "dropped": dropped,
            "uncovered": uncovered, "left": left, "runs": runs}


def files(sel: dict) -> dict[str, str]:
    pop, runs = sel["pop"], sel["runs"]
    n = sum(map(len, runs))
    names = [f"k{i + 1}" for i in range(len(runs))]
    head = (f"# seeded-referee bases (PREREG.md section 7); seed {SEED_W!r}; written by select_bases.py, do not edit\n"
            f"# {n} population.txt rows (verbatim), in run order: ascending sha256(seed + newline + unit id); "
            + ", ".join(f"{k} = rows {sum(map(len, runs[:i])) + 1}-{sum(map(len, runs[:i + 1]))}"
                        for i, k in enumerate(names)) + "\n")
    out = {"units.txt": head}
    for k, run in zip(names, runs):
        out["units.txt"] += f"# run {k}: {len(run)} units\n" + "".join(pop[u] + "\n" for u in run)
        out[f"{k}.txt"] = (f"# seeded-referee bases, writer run {k}: {len(run)} population.txt rows (verbatim), "
                           f"seed {SEED_W!r}; written by select_bases.py, do not edit\n"
                           + "".join(pop[u] + "\n" for u in run))
    unc = (f"# seeded-referee bases: draw clusters left with no usable base after the selection "
           f"({len(sel['left'])}); written by select_bases.py, do not edit\n# cluster | reason | its unit ids\n")
    unc += "".join(f"{c} | {why} | {' ; '.join(m)}\n" for c, why, m in sel["left"])
    out["uncovered.txt"] = unc
    return out


def report(sel: dict) -> str:
    pop, cluster, runs = sel["pop"], sel["cluster"], sel["runs"]
    n = sum(map(len, runs))
    lines = [f"clusters {N_CLUSTERS}; with an arm S text {N_TEXT_CLUSTERS}; with a usable text {len(sel['usable_cl'])} "
             f"({len(sel['usable'])} texts); uncovered {len(sel['uncovered'])}; selected {n}; left uncovered "
             f"{len(sel['left'])}; runs " + ", ".join(f"k{i + 1} {len(r)}" for i, r in enumerate(runs))]
    for i, run in enumerate(runs):
        for u in run:
            lines.append(f"k{i + 1} | {cluster[u]} | {cols(pop[u])[1]} | {u}")
    for c, why, _ in sel["left"]:
        lines.append(f"uncovered {c}: {why}")
    strata = sorted({cols(pop[u])[1] for r in runs for u in r})
    lines.append("stratum | units | superbee | entropy claim")
    for s in strata + ["(all)"]:
        us = [u for r in runs for u in r if s == "(all)" or cols(pop[u])[1] == s]
        lines.append(f"{s} | {len(us)} | {sum('superbee' in u for u in us)} | "
                     f"{sum('entropy' in cols(pop[u])[7] for u in us)}")
    lines.append(f"planned bases: 20 arm S texts ({len(sel['usable'])} usable) + {n} = {20 + n} "
                 f"({len(sel['usable']) + n} if every new text is usable)")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        sel = select()
    except Refused as e:
        print(f"REFUSED: {e}")
        return 1
    print(report(sel), end="")
    want = files(sel)
    if a.check:
        bad = [name for name, text in want.items()
               if not (HERE / name).exists() or (HERE / name).read_text() != text]
        extra = sorted(p.name for p in HERE.glob("k*.txt") if p.name not in want)
        if bad or extra:
            print("DIFFERS: " + ", ".join(bad + extra))
            return 1
        print("check: the committed files equal a fresh selection")
        return 0
    for name, text in want.items():
        (HERE / name).write_text(text)
    print("wrote " + ", ".join(want))
    return 0


if __name__ == "__main__":
    sys.exit(main())
