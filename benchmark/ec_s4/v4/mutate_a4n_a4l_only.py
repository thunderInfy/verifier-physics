"""Amendment 20261211T201116Z, supplementary to part 6(b) (written after its results, reported as such): the name-bound
round's mutant nb_type_open run on the a4l toys alone. In the four-set round it is still killed by a crash (the a4v toy
W3, `Foo(1.0e-6)`, has no rank in the comparison-type computation and ends the run before Z10 is checked); this run
shows whether Z10's own checks distinguish the mutant without the crash.

    uv run python benchmark/ec_s4/v4/mutate_a4n_a4l_only.py    # out/a4/al/nb_type_open_a4l_only.json
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mutate_a4n as MN  # noqa: E402

OUT = HERE / "out" / "a4" / "al"


def main():
    (pairs,) = [p for i, _, p in MN.MUTANTS if i == "nb_type_open"]
    base, err = MN.run(sets=("a4l",))
    assert base is not None, err
    with tempfile.TemporaryDirectory() as tmp:
        MN.mutate(Path(tmp), pairs)
        got, err = MN.run(tmp, sets=("a4l",))
    if got is None:
        res = {"id": "nb_type_open", "sets": ["a4l"], "killed": True, "by": ["crash"], "crash": err}
    else:
        by = sorted(t for t in base if got[t] != base[t])
        res = {"id": "nb_type_open", "sets": ["a4l"], "killed": bool(by), "by": by,
               "changes": {t: {"verdict": [base[t]["_verdict"], got[t]["_verdict"]],
                               "checks_failed": sorted(k for k, v in got[t].items() if v is False)} for t in by}}
    (OUT / "nb_type_open_a4l_only.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
