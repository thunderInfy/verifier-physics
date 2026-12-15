"""Dry runs D1-D4 of the harness (the positive and negative controls; NOTES.md, "Dry runs").

Usage:
  uv run python research/next-paper/seeded-referee/harness/dryrun.py build              # write the D1-D3 inputs
  uv run python research/next-paper/seeded-referee/harness/dryrun.py run D1 [--heartbeats N]
  uv run python research/next-paper/seeded-referee/harness/dryrun.py report             # dryrun/TABLES.md

  D1  store-as-fresh: the statement the store holds for every unit (and the two pre-fix local-maximum-principle
      texts), fed as if a fresh writer wrote it. Expected: MISMATCH exactly where the reference differs from the
      store (references.json `changes`), MATCH elsewhere.
  D2  reference-as-fresh: every reference. Expected: MATCH on every unit.
  D3  planted: mutants.py on the reference of every arm-10.ii unit and of the first unit of each (check, verdict)
      group that arm does not cover. Reported per operator.
  D4  paraphrase: dryrun/d4_paraphrase.json, hand-written statements equal to the reference. Expected: MATCH.
Multi-theorem units (systems with one theorem per component) are left out of every run (listed in TABLES.md).
Each run writes dryrun/<run>_equiv<suffix>.json and <run>_errors<suffix>.json (suffix `_2N` for the heartbeat
check).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import equiv  # noqa: E402
import leanrun  # noqa: E402
import mutants as M  # noqa: E402
import store_units as SU  # noqa: E402

DRY = HERE / "dryrun"
DATA = SU.FW_HARNESS / "data"           # the frozen arm S data, read only; DRY is this tree's own
KEY = SU.ARM / "key.json"


def refs() -> dict:
    return json.loads((DATA / "references.json").read_text())["references"]


def units() -> list[dict]:
    return json.loads(SU.OUT.read_text())["units"]


def dump(o) -> str:
    return json.dumps(o, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def d1() -> dict:
    return {u["key"]: {"statement": u["statement"], "notes": "the store's statement"} for u in units() if not u["multi"]}


def d2() -> dict:
    r = refs()
    return {u["key"]: {"statement": r[u["key"]]["statement"], "notes": "the reference"} for u in units()
            if not u["multi"] and not u.get("variant")}


def d3_units() -> list[dict]:
    us = [u for u in units() if not u["multi"] and not u.get("variant")]
    chosen = [u for u in us if u["tenii_tag"]]
    groups = {(u["lean_check"], u["verdict"]) for u in chosen}
    for u in sorted(us, key=lambda u: u["key"]):
        g = (u["lean_check"], u["verdict"])
        if g not in groups:
            groups.add(g)
            chosen.append(u)
    return sorted(chosen, key=lambda u: u["key"])


def d3() -> tuple[dict, dict]:
    r = refs()
    stm, meta = {}, {}
    for u in d3_units():
        for m in M.mutants(u["key"], r[u["key"]]["statement"]):
            mid = f"{u['key']} ~{m['operator']}-{m['variant']}"
            stm[mid] = {"statement": m["statement"], "notes": m["diff"]}
            meta[mid] = {k: m[k] for k in ("unit", "operator", "variant", "class", "diff")}
    return stm, meta


def build() -> None:
    DRY.mkdir(exist_ok=True)
    (DRY / "d1_statements.json").write_text(dump(d1()))
    (DRY / "d2_statements.json").write_text(dump(d2()))
    stm, meta = d3()
    (DRY / "d3_statements.json").write_text(dump(stm))
    (DRY / "d3_mutants.json").write_text(dump(meta))
    ids = {mid: v["unit"] for mid, v in meta.items()}
    (DRY / "d3_ids.json").write_text(dump(ids))
    print(f"D1 {len(d1())}, D2 {len(d2())}, D3 {len(stm)} mutants of {len(d3_units())} units")


def run(name: str, heartbeats: int) -> int:
    suffix = "" if heartbeats == leanrun.HEARTBEATS else f"_{heartbeats // leanrun.HEARTBEATS}N"
    n = name.lower()
    stm = DRY / ("d4_paraphrase.json" if n == "d4" else f"{n}_statements.json")
    argv = ["--statements", str(stm), "--out", str(DRY / f"{n}_equiv{suffix}.json"),
            "--errors", str(DRY / f"{n}_errors{suffix}.json"), "--heartbeats", str(heartbeats)]
    if n == "d3":
        argv += ["--ids", str(DRY / "d3_ids.json")]
    return equiv.main(argv)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["build", "run", "report"])
    ap.add_argument("run", nargs="?", choices=["D1", "D2", "D3", "D4"])
    ap.add_argument("--heartbeats", type=int, default=leanrun.HEARTBEATS)
    a = ap.parse_args(argv)
    if a.what == "build":
        build()
        return 0
    if a.what == "run":
        return run(a.run, a.heartbeats)
    import report
    return report.main()


if __name__ == "__main__":
    sys.exit(main())
