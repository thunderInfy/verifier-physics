"""s14 R4-(ii) (3): negative tests for the Julia probe's exact number type (ExactNum, StepProbe.jl), run in Julia
(tests/julia/r4_exactnum_checks.jl): isapprox is exact equality whatever rtol/atol say (a != b with rtol = 0.1 is
false), isapprox(a, a) is true, sign/isfinite/decompose/</==/iszero are exact, construction and promotion only from
integers and rationals (no float), muladd exact, and a Float64 leaking into a trace is still recorded. Skips when
the route (b) Julia (/tmp/w0708) is absent, as tests/test_stepmap_julia.py does. Static part (runs on CI): the
added block's code names no float type and calls no float conversion."""
import os
import re
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = os.path.join(ROOT, "benchmark", "stepmap", "julia", "StepProbe.jl")
JULIA = "/tmp/w0708/julia/bin/julia"


def _extension_block():
    src = open(PROBE).read()
    i = src.index("# s14 R4-(ii) (1) extension")
    j = src.index("# ---------------------------------------------------------------- LinearForm and Opaque")
    return src[i:j]


def test_extension_has_no_float_conversion():
    code = [ln for ln in _extension_block().splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    assert len(code) > 10
    assert not any(re.search(r"Float64|Float32|float\(|AbstractFloat", ln) for ln in code), code


@pytest.mark.skipif(not os.path.exists(JULIA), reason="route (b) Julia not on this machine")
def test_exactnum_negative_checks(tmp_path):
    env = dict(os.environ, JULIA_DEPOT_PATH=f"{tmp_path}/depot:/tmp/w0708/depot")
    p = subprocess.run([JULIA, "--startup-file=no", os.path.join(ROOT, "tests", "julia", "r4_exactnum_checks.jl")],
                       capture_output=True, text=True, timeout=1200, env=env)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    assert "R4-(ii) ExactNum" in p.stdout and "Fail" not in p.stdout and "Error" not in p.stdout
