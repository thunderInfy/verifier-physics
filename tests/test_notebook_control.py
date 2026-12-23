"""The step control on the notebook's Burgers runs (research/milestone-burgers/notebook_control.py), on the smallest grid.

The excesses are exact and carry no tolerance: `accepted` holds, `first` fails by float rounding, and no step is
lengthened. The full table (12 runs) is the script's.
"""
import importlib.util
import sys
from fractions import Fraction
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "research/milestone-burgers"
DATA = [(2, 1), (1, 2), (-1, 2)]


@pytest.fixture(scope="module")
def control():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(sys, "path", [str(DIR), *sys.path])
        spec = importlib.util.spec_from_file_location("notebook_control", DIR / "notebook_control.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield mod


@pytest.fixture(scope="module")
def runs(control):
    out = {}
    for a, b in DATA:
        p = control.params(a, b, 200)
        out[a, b] = p, control.S.logged_run(p, keep_cells=True)
    return out


@pytest.mark.parametrize("data", DATA)
def test_the_control_up_to_rounding(control, runs, data):
    p, run = runs[data]
    e = control.excesses(p, run)
    assert e["steps"] == 120 and e["accepted"] < 0
    # no step was lengthened, so the whole excess over kappa is PyClaw's rounding of its first attempt
    assert e["longer"] == [] and e["changed off an output"] == [] and e["other speed"] == []
    assert e["first"] == e["rounding"] > 0 and e["above kappa"] > 0
    assert e["first"] < 4 * Fraction(2) ** -53  # the size reported in the note: under four roundings at 1
    assert e["end"] == 0.5


def test_a_lengthened_step_is_seen(control, runs):
    p, run = runs[2, 1]
    steps, _, last, _ = control.replay(p, run)
    free = next(k for k in range(60, 120) if k not in last)
    dt, s = run["log"][free]
    longer = dict(run, log=list(run["log"]))
    longer["log"][free] = dt + Fraction(1, 10**14) * Fraction(steps[free][1]), s
    e = control.excesses(p, longer)
    assert free in e["longer"] and free in e["changed off an output"]
    assert e["first"] > control.excesses(p, run)["first"] and e["from lengthening"] > 0


def test_the_note_has_the_counts_of_these_runs(control, runs):
    note = (DIR / "NOTEBOOK_RUNS_STATEMENT.md").read_text()
    section = note.split("## The step control on the recorded runs (TESTED)")[1].split("\n## ")[0]
    for (a, b), (p, run) in runs.items():
        line = next(ln for ln in section.splitlines() if ln.startswith(f"| ({a}, {b}) |".replace("-", "−")))
        assert f"| {control.excesses(p, run)['above kappa']} / " in line
