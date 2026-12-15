"""Revision 9: draw a second pilot of 10 units from the population minus the 10 units of the first pilot.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/tools/select_pilot2.py --seed "<seed>" [--out FILE]

`select_pilot.py` is pinned by its sha256 (PREREG-S section 15) and stays byte-identical; this file applies ITS pilot
rule (`select_pilot.pilot`, imported, not copied: 10.ii scored targets first in rank order up to MIN_TARGETS, at most
PER_STRATUM per stratum, then each pilot stratum filled up to PER_STRATUM in rank order) to the population rows that
are not pilot-1 rows, with rank = sha256(<seed> + "\\n" + unit id) for the given seed. The seed is an argument with no
default: the team chooses and commits it; nothing here picks one.

Reads, never writes: population.txt (units, strata, the 10.ii target column), pilot-units.txt (the first pilot) and
harness/controls-v3c/population_map.json (each row's unit key and its folded copies). Prints the drawn rows in
pilot-units.txt's format and their unit keys; with --out, also writes the rows there.

Refuses (exit 1, a `REFUSED:` message, nothing written) if a pilot-1 row is not a population row, if any unit key
that could be drawn (a remaining row's key or one of its copies) is a pilot-1 unit key, if the drawn rows' keys meet
the pilot-1 keys (a second check on the output), or if the pilot rule cannot be met (select_pilot's own refusal).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

FW = Path(__file__).resolve().parent.parent
POP = FW / "population.txt"
PILOT1 = FW / "pilot-units.txt"
MAP = FW / "harness" / "controls-v3c" / "population_map.json"


def _select_pilot():
    spec = importlib.util.spec_from_file_location("fw_select_pilot_rule", FW / "select_pilot.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rows(path: Path) -> list[list[str]]:
    return [[c.strip() for c in line.split(" | ")] for line in path.read_text().splitlines()
            if line.strip() and not line.startswith("#")]


def rank(seed: str, unit_id: str) -> str:
    return hashlib.sha256(f"{seed}\n{unit_id}".encode()).hexdigest()


def keys_of(units: dict, uid: str) -> list[str]:
    u = units[uid]
    return [u["key"], *u["copies"].values()]


class Refused(Exception):
    pass


def draw(seed: str, pop: Path | None = None, pilot1: Path | None = None,
         popmap: Path | None = None) -> tuple[list[dict], list[str]]:
    """(the drawn units in pilot order, their unit keys) or Refused."""
    pop, pilot1, popmap = pop or POP, pilot1 or PILOT1, popmap or MAP
    if not seed:
        raise Refused("no seed given")
    SP = _select_pilot()
    units = json.loads(popmap.read_text())["units"]
    prow = {r[0]: r for r in rows(pop)}
    first = [r[0] for r in rows(pilot1)]
    bad = [f"pilot-1 row {uid} is not a population row" for uid in first if uid not in prow]
    bad += [f"pilot-1 row {uid} is not in the population map" for uid in first if uid not in units]
    if bad:
        raise Refused("; ".join(bad))
    p1_keys = {k for uid in first for k in keys_of(units, uid)}
    rest = [uid for uid in prow if uid not in set(first)]
    missing = [uid for uid in rest if uid not in units]
    if missing:
        raise Refused(f"population rows not in the population map: {missing}")
    clash = sorted({k for uid in rest for k in keys_of(units, uid)} & p1_keys)
    if clash:
        raise Refused(f"a pilot-1 unit key could be drawn (it is a key or copy of a remaining row): {clash}")
    cand = [{"id": uid, "stratum": prow[uid][1], "rank": rank(seed, uid),
             "target": None if prow[uid][4] == "no" else prow[uid][4], "lam_pole": prow[uid][5] == "yes"}
            for uid in rest]
    try:
        picked = SP.pilot(cand)
    except SystemExit as ex:
        raise Refused(str(ex)) from None
    keys = [k for u in picked for k in keys_of(units, u["id"])]
    if set(keys) & p1_keys or {u["id"] for u in picked} & set(first):
        raise Refused("the draw contains a pilot-1 unit")
    return picked, keys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", required=True, help="the seed the team chose and committed (no default)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    try:
        picked, keys = draw(a.seed)
    except Refused as ex:
        print(f"REFUSED: {ex}")
        return 1
    head = (f"# arm S second pilot (revision 9): population minus pilot-1; seed {a.seed!r}; written by "
            "tools/select_pilot2.py (select_pilot.py's pilot rule), do not edit\n"
            "# columns: unit id | stratum | sha256 rank key | is_10ii_target (tag) | lam_pole\n")
    body = "\n".join(" | ".join([u["id"], u["stratum"], u["rank"], u["target"] or "no",
                                 "yes" if u["lam_pole"] else "no"]) for u in picked) + "\n"
    print(head + body, end="")
    print(f"# {len(picked)} units, {len(keys)} unit keys; none is a pilot-1 key")
    if a.out:
        a.out.write_text(head + body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
