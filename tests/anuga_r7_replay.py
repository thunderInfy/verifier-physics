"""Result checks for the two local ANUGA coverage replays."""
import re
import subprocess
import warnings
from copy import deepcopy

RECORDED_GCC = "gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"


def live_gcc():
    result = subprocess.run(["gcc", "--version"], check=True, stdout=subprocess.PIPE, text=True)
    return result.stdout.partition("\n")[0]


def assert_replay(recorded, fresh, live, dumps, *, phase_a=False):
    def build(doc):
        return (doc["helper_level_coverage"] if phase_a else doc)["coverage_build"]

    original = build(recorded)["compiler"]
    diagnostic = f"coverage compiler recorded {original!r}, live {live!r}"
    assert original == RECORDED_GCC, diagnostic
    assert re.fullmatch(r"gcc \(Ubuntu 13\.3\.0-6ubuntu2~24\.04\.[0-9]+\) 13\.3\.0", live), diagnostic
    assert build(fresh)["compiler"] == live, f"{diagnostic}, fresh {build(fresh)['compiler']!r}"

    expected = deepcopy(recorded)
    build(expected)["compiler"] = live
    if phase_a:
        fresh = fresh.copy()
        expected.pop("wall_seconds")
        fresh.pop("wall_seconds")
    assert dumps(fresh) == dumps(expected), f"replay results differ ({diagnostic})"
    if live != original:
        warnings.warn(diagnostic, stacklevel=2)
