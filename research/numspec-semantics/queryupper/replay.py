"""Reuse the discovery replay, replacing its examples with the fourteen-query proofs."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from discover import replay


if __name__ == "__main__":
    replay.EXAMPLES = (
        "fan/Compile", "fan/Represent",
        "reconstruct/Samples", "reconstruct/Normalize", "reconstruct/Tests",
        "queryupper/Query", "queryupper/Examples",
    )
    replay.EVALUATIONS = ["Local | radius=1/3 checked=true", "Left | radius=0 checked=true"]
    replay.main()
