"""PREREG-S section 4: the stager's --units file for a phase. Each unit row of the given file (pilot-units.txt, or
population.txt rows) -> its column 1 (unit id) -> harness/controls-v3c/population_map.json units[<id>].key plus the keys
of its copies; written as a sorted JSON list to <out> (outside the repository). Read-only on the repository.
Usage: uv run python research/next-paper/fresh-writer/tools/unit_keys.py <units file> <out.json>"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent.parent
MAP = HERE / "harness" / "controls-v3c" / "population_map.json"
POP = HERE / "population.txt"


def rows(path: Path) -> list[list[str]]:
    return [line.split(" | ") for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def main(argv: list[str]) -> int:
    src, out = Path(argv[0]), Path(argv[1]).resolve()
    if out == ROOT or ROOT in out.parents:
        print(f"REFUSED: {out} is inside the repository")
        return 1
    units = json.loads(MAP.read_text())["units"]
    pop = {r[0]: r for r in rows(POP)}
    # The map was written from population.txt before its last column (cluster) was added; every row must still agree.
    bad = [f"{uid}: a population.txt row of {len(r)} columns (12 expected)" for uid, r in pop.items() if len(r) < 11]
    pop = {uid: r for uid, r in pop.items() if len(r) >= 11}
    bad += [f"{uid}: in population.txt, not in the population map" for uid in pop if uid not in units]
    bad += [f"{uid}: in the population map, not in population.txt" for uid in units if uid not in pop]
    bad += [f"{uid}: input sha differs" for uid, r in pop.items()
            if uid in units and units[uid]["input_sha256"] != r[10]]
    keys, want = [], {}
    for r in rows(src):
        uid = r[0]
        if uid not in units:
            bad.append(f"{uid}: not in the population map")
            continue
        if uid not in pop:
            bad.append(f"{uid}: not in population.txt")
            continue
        u = units[uid]
        for k in [u["key"], *u["copies"].values()]:
            keys.append(k)
            want[k] = pop[uid][10]
    if bad or len(set(keys)) != len(keys):
        print("REFUSED:")
        print("\n".join(bad) or "a unit key appears twice")
        return 1
    out.write_text(json.dumps(sorted(keys), indent=1, ensure_ascii=False) + "\n")
    print(f"population.txt sha256 {hashlib.sha256(POP.read_bytes()).hexdigest()}; map rows agree: {len(pop)} of {len(pop)}")
    for k in sorted(keys):
        print(f"{want[k]}  {k}")
    print(f"{len(keys)} unit keys from {len(rows(src))} rows -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
