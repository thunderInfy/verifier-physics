"""Draw the round-2 re-adjudication chunks (benchmark/ARTIFACT_PREREG.md, section 12, 2026-12-04 PIN round 2).

Population: the chunks whose round-1 record extracted/<chunk>/adjudicated.json has counts.artifacts >= 1 (13).
Draw: random.Random("20261204:readj2").sample(sorted(population), 4), then sorted.
The sha256 of each population chunk's round-1 adjudicated.json is recorded.

Usage: uv run python benchmark/artifact_harvest/readj_draw_v2.py [--write]
Without --write it checks that readj_chunks_v2.json matches.
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTRACTED = HERE / "extracted"
OUT = HERE / "readj_chunks_v2.json"
SEED = "20261204:readj2"
N = 4


def population(extracted: Path = EXTRACTED) -> dict[str, str]:
    """Chunk name -> sha256 of its round-1 adjudicated.json, for chunks with counts.artifacts >= 1."""
    out = {}
    for p in sorted(extracted.glob("*/adjudicated.json")):
        raw = p.read_bytes()
        if json.loads(raw)["counts"]["artifacts"] >= 1:
            out[p.parent.name] = hashlib.sha256(raw).hexdigest()
    return out


def build(pop: dict[str, str]) -> dict:
    names = sorted(pop)
    drawn = sorted(random.Random(SEED).sample(names, N))
    return {
        "what": ("chunks re-done blind with the v2 extractor brief (benchmark/artifact_harvest/briefs/extractor_T_v2.md), "
                 "round 2 (benchmark/ARTIFACT_PREREG.md, section 12, 2026-12-04 PIN round 2); as round 1's "
                 "re-adjudication, a fresh extraction compared against the adjudicated record: "
                 "random.Random(seed).sample(sorted population, n), sorted"),
        "script": "benchmark/artifact_harvest/readj_draw_v2.py",
        "seed": SEED,
        "n": N,
        "population": len(names),
        "population_chunks": names,
        "round1_adjudicated_sha256": {k: pop[k] for k in names},
        "chunks": drawn,
    }


def render(d: dict) -> str:
    return json.dumps(d, indent=1) + "\n"


def main(argv: list[str]) -> int:
    out = render(build(population()))
    if "--write" in argv:
        OUT.write_text(out)
        print(out, end="")
        return 0
    if not OUT.exists() or OUT.read_text() != out:
        print("readj_chunks_v2.json differs from a fresh draw")
        return 1
    print("readj_chunks_v2.json matches")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
