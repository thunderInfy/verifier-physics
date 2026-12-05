"""The Julia side of round 3's layer 1 (benchmark/stepmap/julia/, mutants/keys_jl.py, mutate_jl.py).

Static parts (no Julia needed, run on CI): the Julia fixtures' EXPECTED equals the Python fixtures' EXPECTED; the Julia
key reader on a hand-written 2N low-storage step (Williamson's RK3) gives the tableau the Python recogniser reads from
the same method; Julia's literal rules. Parts that need the route (b) Julia (/tmp/w0708) skip when it is absent: the
fixtures through the Julia probe, and the Julia mutant list regenerated from the pinned ClimaTimeSteppers sources."""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
sys.path.insert(0, SM)
sys.path.insert(0, os.path.join(SM, "mutants"))

import fixtures  # noqa: E402
import keys as K  # noqa: E402
import keys_jl as KJ  # noqa: E402

JULIA = "/tmp/w0708/julia/bin/julia"
CTS = "/tmp/w0708/src/CliMA__ClimaTimeSteppers.jl"
HAVE_JULIA = os.path.exists(JULIA)

# Williamson's 3-stage 2N method in the base copy's shape (hand-written here, not third-party code)
SRC = '''
function step_u!(int, cache::LowStorageRungeKutta2NIncCache)
    (; C, A, B) = cache.tableau
    du = cache.du
    (; u, p, t, dt) = int

    for stage in 1:n_stages(cache)
        # comment
        stage_time = t + C[stage] * dt
        int.sol.prob.f(du, u, p, stage_time, 1, A[stage])
        u .+= (dt * B[stage]) .* du
    end
end
function tableau(::LSRK54CarpenterKennedy, RT)
    RKA = (
        RT(0),
        RT(-5 // 9),
        RT(-153 // 128),
    )

    RKB = (
        RT(1 // 3),
        RT(15 // 16),
        RT(8 // 15),
    )

    RKC = (
        RT(0),
        RT(1 // 3),
        RT(3 // 4),
    )

    return LowStorageRungeKutta2NTableau(RKA, RKB, RKC)
end
tableau(::LSRKEulerMethod, RT) = LowStorageRungeKutta2NTableau((RT(0),), (RT(1),), (RT(0),))
'''


def test_expected_json_is_the_python_expected():
    exp = fixtures.expected_jl()
    for sub in ("false_accept", "equivalent"):
        for p in fixtures.files(sub):
            name = os.path.splitext(os.path.basename(p))[0]
            e = dict(exp[f"{sub}/{name}.jl"])
            assert e.pop("python_fixture") == os.path.relpath(p, ROOT)
            assert e == fixtures.load(p).EXPECTED
    assert len(exp) == 12 and sorted(exp) == sorted(
        f"{sub}/{os.path.basename(p)}" for sub in ("false_accept", "equivalent") for p in fixtures.jl_files(sub))


def test_key_reader_williamson_2n():
    from physverify.stepmap.recognise import recognise
    k = KJ.key_lsrk(SRC, "LSRK54CarpenterKennedy")
    WA = [F(float(F(0))), F(float(F(-5, 9))), F(float(F(-153, 128)))]
    WB = [F(float(F(1, 3))), F(float(F(15, 16))), F(float(F(8, 15)))]
    WC = [F(0), F(float(F(1, 3))), F(3, 4)]

    def step(t, y, h, f):              # the same recurrence, on the doubles the key reads
        q = 0
        u = y
        for i in range(3):
            q = f(t + WC[i] * h, u) + WA[i] * q
            u = u + (h * WB[i]) * q
        return u
    r = recognise(step, verdicts=False)
    assert (k["verdict"], k["A"], k["b"], k["c"], k["gamma"], k["gamma_out"]) == \
        (r["verdict"], r["A"], r["b"], r["c"], r["gamma"], r["gamma_out"])
    e = KJ.key_lsrk(SRC, "LSRKEulerMethod")
    assert (e["A"], e["b"], e["c"]) == ([["0"]], ["1"], ["0"])


def test_key_reader_edits():
    swapped = SRC.replace("        stage_time = t + C[stage] * dt\n        int.sol.prob.f(du, u, p, stage_time, 1, A[stage])",
                          "        int.sol.prob.f(du, u, p, stage_time, 1, A[stage])\n        stage_time = t + C[stage] * dt")
    with pytest.raises(K.Invalid):
        KJ.key_lsrk(swapped, "LSRKEulerMethod")
    no_u = SRC.replace("u .+= (dt * B[stage]) .* du", "u .= (dt * B[stage]) .* du")
    k = KJ.key_lsrk(no_u, "LSRKEulerMethod")
    assert k["verdict"] == "AFFINE-BUT-INCONSISTENT" and k["gamma_out"] == "0"
    alpha = SRC.replace("stage_time, 1, A[stage])", "stage_time, (1 + 1 // 7), A[stage])")
    assert KJ.key_lsrk(alpha, "LSRKEulerMethod")["b"] == ["8/7"]


def test_julia_literal_rules():
    v = KJ.entry_value("-567301805773 // 1357537059087")
    assert isinstance(v, KJ.Rat) and v.v == F(-567301805773, 1357537059087)
    assert KJ.to_float64(v) == F(float(F(-567301805773, 1357537059087)))
    assert KJ.entry_value("(1 + 1 // 7)").v == F(8, 7)
    assert KJ.entry_value("1 / 3") == 1 / 3
    with pytest.raises(K.Invalid):
        KJ.entry_value("4611686018427387904 // 3 + 4611686018427387904 // 3 * 3")


@pytest.mark.skipif(not HAVE_JULIA, reason="route (b) Julia not on this machine")
def test_julia_fixtures(tmp_path):
    out = tmp_path / "traces.jsonl"
    files = fixtures.jl_files("false_accept") + fixtures.jl_files("equivalent")
    env = dict(os.environ, JULIA_DEPOT_PATH=f"{tmp_path}/depot:/tmp/w0708/depot")
    subprocess.run([JULIA, "--startup-file=no", os.path.join(SM, "julia", "run_probe.jl"), str(out), *files],
                   check=True, timeout=1200, env=env, capture_output=True)
    fa, eq = fixtures.run_julia(str(out))
    assert len(fa) == 8 and len(eq) == 4
    assert not any(r["false_accept"] for r in fa)
    assert all(r["pass"] for r in fa + eq), [(r["fixture"], r.get("checks"), r["got"]) for r in fa + eq
                                             if not r["pass"]]


@pytest.mark.skipif(not (HAVE_JULIA and os.path.isdir(CTS)), reason="pinned sources or Julia not on this machine")
def test_julia_mutant_list_regenerates(tmp_path):
    import mutate_jl
    doc = mutate_jl.generate(CTS, str(tmp_path / "m"), str(tmp_path / "mutants_jl.json"))
    assert json.load(open(tmp_path / "mutants_jl.json")) == json.load(open(os.path.join(SM, "mutants",
                                                                                        "mutants_jl.json")))
    assert doc["seed"] == "20261205:mut3jl" and len(doc["mutants"]) == 52
