"""Draw the chunks for blind re-adjudication (benchmark/ARTIFACT_PREREG.md, section 12, 2026-12-03 PIN extraction).

Chunk name: "<owner>__<name>__c<i>of<k>" for each chunk of collector_chunks.json (repository with "/" -> "__").
Draw: random.Random("20261203:readj").sample(sorted(chunk names), 4), then sorted.

Usage: uv run python benchmark/artifact_harvest/readj_draw.py [--write]
Without --write it checks that readj_chunks.json matches.
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHUNKS = HERE / "collector_chunks.json"
OUT = HERE / "readj_chunks.json"
SEED = "20261203:readj"
N = 4


def chunk_name(c: dict) -> str:
    return f"{c['repository'].replace('/', '__')}__c{c['chunk']}of{c['k']}"


def build(chunks: dict, chunks_sha256: str) -> dict:
    names = sorted(chunk_name(c) for c in chunks["chunks"])
    assert len(set(names)) == len(names)
    drawn = sorted(random.Random(SEED).sample(names, N))
    return {
        "what": ("chunks re-done by a blind re-adjudicator with the extractor brief (benchmark/ARTIFACT_PREREG.md, "
                 "section 12, 2026-12-03): random.Random(seed).sample(sorted chunk names, n), sorted"),
        "script": "benchmark/artifact_harvest/readj_draw.py",
        "collector_chunks_sha256": chunks_sha256,
        "seed": SEED,
        "n": N,
        "population": len(names),
        "chunks": drawn,
    }


def render(d: dict) -> str:
    return json.dumps(d, indent=1) + "\n"


def main(argv: list[str]) -> int:
    raw = CHUNKS.read_bytes()
    out = render(build(json.loads(raw), hashlib.sha256(raw).hexdigest()))
    if "--write" in argv:
        OUT.write_text(out)
        print(out, end="")
        return 0
    if not OUT.exists() or OUT.read_text() != out:
        print("readj_chunks.json differs from a fresh draw")
        return 1
    print("readj_chunks.json matches")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
