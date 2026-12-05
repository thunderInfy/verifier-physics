"""s14 R4-(ii-b) (2)/(6): muladd on the Julia probe's form type (LinearForm, StepProbe.jl), run in Julia
(tests/julia/r4_iib_muladd_checks.jl): exactly two muladd methods on forms (scalar x form + form, form x scalar +
form), no method ambiguity in the probe module, and muladd(a, x, y) / muladd(x, a, y) give the same coefficients and
floating-point metadata as the unfused a * x + y for a scalar a that is an ExactNum, Int, Rational or Float64; a
Float64 scalar records float use exactly as the unfused expression does. Skips when the route (b) Julia (/tmp/w0708)
is absent, as tests/test_stepmap_julia.py does. Static part (runs on CI): each added method is a * b + c, with one
comment naming its Trixi call site."""
import os
import re
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.path.join(ROOT, "benchmark", "stepmap", "julia", "StepProbe.jl")
JULIA = "/tmp/w0708/julia/bin/julia"


def test_form_muladd_methods_are_unfused():
    lines = open(PROBE).read().splitlines()
    idx = [i for i, ln in enumerate(lines) if re.match(r"Base\.muladd\(.*LinearForm", ln)]
    assert len(idx) == 2
    assert all(lines[i].endswith("= a * b + c") for i in idx)
    sites = [lines[i - 1] for i in idx]
    assert all(s.startswith("# ") for s in sites)
    assert "methods_SSP.jl:212" in sites[0] and "methods_PERK2.jl:270" in sites[0]
    assert "methods_2N.jl:154" in sites[1]


@pytest.mark.skipif(not os.path.exists(JULIA), reason="route (b) Julia not on this machine")
def test_form_muladd_checks(tmp_path):
    env = dict(os.environ, JULIA_DEPOT_PATH=f"{tmp_path}/depot:/tmp/w0708/depot")
    p = subprocess.run([JULIA, "--startup-file=no", os.path.join(ROOT, "tests", "julia", "r4_iib_muladd_checks.jl")],
                       capture_output=True, text=True, timeout=1200, env=env)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    assert "R4-(ii-b) LinearForm muladd" in p.stdout and "Fail" not in p.stdout and "Error" not in p.stdout
