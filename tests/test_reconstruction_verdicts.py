"""Every result of the reconstruction layer on benchmark/reconstruction (order, cell-average, ENO and limiter
specs, every subdirectory) is exactly the one recorded in reconstruction_verdicts.json: the Lean replay of
the order claims (physverify/reconstruction_lean.py) must not move a verdict, a reason or a witness.

Regenerate (only when a change of verdict is intended and reviewed):
  uv run python tests/test_reconstruction_verdicts.py --write"""

import json
import sys
from pathlib import Path

from physverify import reconstruction

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark" / "reconstruction"
RECORD = Path(__file__).resolve().parent / "reconstruction_verdicts.json"


def results() -> dict:
    return {str(p.relative_to(BENCH)): reconstruction.check(json.loads(p.read_text()))["claims"]
            for p in sorted(BENCH.rglob("*.json"))}


def test_every_reconstruction_result_is_as_recorded():
    assert results() == json.loads(RECORD.read_text())


if __name__ == "__main__" and sys.argv[1:] == ["--write"]:
    RECORD.write_text(json.dumps(results(), indent=1, ensure_ascii=False) + "\n")
