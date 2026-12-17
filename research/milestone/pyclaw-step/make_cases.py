"""Regenerate this folder's outputs from PyClaw's vendored classic step (physverify/solvers/pyclaw_step.py).

    uv run python research/milestone/pyclaw-step/make_cases.py            # writes cases.json (exact, five steps)
    uv run python research/milestone/pyclaw-step/make_cases.py --table    # prints the float64 table (EMPIRICAL)

cases.json is checked byte for byte by tests/test_pyclaw_step.py. Before writing it, this script checks that every
step of every case equals the spec's Godunov update, and refuses to write if one does not."""
import json
import sys
from pathlib import Path

from physverify.solvers import pyclaw_step as P

HERE = Path(__file__).resolve().parent


def main(argv):
    if "--table" in argv:
        sys.stdout.write(P.table(P.float_study()))
        return 0
    cases = P.exact_cases()
    bad = P.first_mismatch(cases, json.loads(P.GODUNOV.read_text()))
    if bad:
        print("PyClaw and the spec's Godunov update differ:", bad, file=sys.stderr)
        return 1
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE / "cases.json"
    out.write_text(P.cases_json(cases))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
