"""EC s4 Julia differential (benchmark/ec_s4/differential/; prereg 20261210T091839Z-prereg-ec-s4-julia-differential.md).

1. Pure parts (run everywhere): the D3 points (seeded, admissible, inputs exact in Float64), exact binary rounding
   of literals, the D6 match rule, the evaluation of a reading (incl. the D5 skip flag), pruning.
2. The D2 replay gives the certificate's trace and readings exactly (reader only, no Julia).
3. Toy level, with Julia (SKIPPED when the Julia binary is absent, as on CI): seed toys agree; a planted change of
   the Julia text is a mismatch; a decimal literal inexact in binary agrees only through literal rounding; a toy
   that throws in Julia is a Julia error.
"""
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath
import pytest

ROOT = Path(__file__).resolve().parents[1]
DIFF = ROOT / "benchmark" / "ec_s4" / "differential"
sys.path.insert(0, str(DIFF))

import diff_core as D  # noqa: E402
import diff_run as R  # noqa: E402
import r2_seeds as S  # noqa: E402
from r2_printer import print_case  # noqa: E402

HAVE_JULIA = shutil.which(R.JULIA) is not None      # JULIA_BIN, or `julia` on PATH


# ------------------------------------------------------------------------------------------------ pure

@pytest.mark.parametrize("system,normal", [("burgers", False), ("burgers", True), ("euler1d", False),
                                           ("euler2d", True), ("euler3d", True), ("swe2d", True)])
def test_points_are_seeded_admissible_and_exact_in_float64(system, normal):
    a = D.points("A", "00042", system, normal)
    assert a == D.points("A", "00042", system, normal)
    assert a != D.points("B", "00042", system, normal) and a != D.points("A", "00043", system, normal)
    assert len(a) == D.K_POINTS == 20
    for pt in a:
        assert pt["gamma"] in (Fraction(5, 4), Fraction(3, 2)) and pt["G"] == pt["gamma"] - 1
        assert pt["g"] in (Fraction(1), Fraction(157, 16))
        for k, v in pt.items():
            if k[:2] in ("rh", "p_", "h_"):
                assert 0 < v <= 4
            if k[0] in "wun" and k not in ("g",):
                assert -2 <= v <= 2
        if normal:
            assert any(D.normal_of(system, pt))
        for v in D.conserved(system, pt, "L") + D.conserved(system, pt, "R") + [pt["gamma"], pt["g"]]:
            m, e = D.mant_exp(v)                      # asserts dyadic and < 2^53
            assert Fraction(m) * Fraction(2) ** e == v == Fraction(float(v))


def test_conserved_euler_energy():
    pt = {"rho_L": Fraction(2), "p_L": Fraction(1), "w1_L": Fraction(1, 2), "w2_L": Fraction(-1), "G": Fraction(1, 2)}
    assert D.conserved("euler2d", pt, "L") == [2, 1, -2, Fraction(1) / Fraction(1, 2) + Fraction(5, 4)]


@pytest.mark.parametrize("q", [Fraction(1, 5), Fraction(1, 3), Fraction(-2, 5), Fraction(7, 10), Fraction(1, 6),
                               Fraction(12345, 7), Fraction(3, 8)])
def test_round_binary_is_the_float64_parse(q):
    assert D.round_binary(q, 53) == Fraction(float(q))


def test_round_binary_float32():
    import struct
    q = Fraction(1, 10)
    f32 = struct.unpack("f", struct.pack("f", 0.1))[0]
    assert D.round_binary(q, 24) == Fraction(f32)


def test_match_rule():
    mpmath.mp.dps = D.DPS
    one = mpmath.mpf(1)
    assert D.matches(one + mpmath.mpf(2) ** -201, Fraction(1), 4, D.TOL_256)
    assert not D.matches(one + mpmath.mpf(2) ** -199, Fraction(1), 4, D.TOL_256)
    # reading value 0: absolute, scaled by M
    assert D.matches(mpmath.mpf(2) ** -199, Fraction(0), 4, D.TOL_256)          # 2^-199 < 2^-200 * 4
    assert not D.matches(mpmath.mpf(2) ** -197, Fraction(0), 4, D.TOL_256)
    assert D.matches(one + mpmath.mpf(2) ** -901, Fraction(1), 1, D.TOL_1024)
    assert not D.matches(one + mpmath.mpf(2) ** -899, Fraction(1), 1, D.TOL_1024)


def test_eval_reading_exact_mp_and_skip_flag():
    mpmath.mp.dps = D.DPS
    nodes = [["atom", "rho_L"], ["atom", "rho_R"], ["const", "1/2"], ["add", 0, 1], ["mul", 2, 3],
             ["ln_mean", 0, 1], ["inv_ln_mean", 0, 1], ["div", 4, 5], ["sqrt", 0], ["ln", 1], ["pow", 0, -2]]
    vals, close = D.eval_reading(nodes, [4, 5, 6, 7, 10], {"rho_L": Fraction(2), "rho_R": Fraction(3)})
    assert vals[0] == Fraction(5, 2) and isinstance(vals[0], Fraction) and not close
    lm = (mpmath.mpf(2) - 3) / (mpmath.log(2) - mpmath.log(3))
    assert abs(vals[1] - lm) < mpmath.mpf(10) ** -290 and abs(vals[2] * lm - 1) < mpmath.mpf(10) ** -290
    assert vals[4] == Fraction(1, 4)
    _, close = D.eval_reading(nodes, [5], {"rho_L": Fraction(1), "rho_R": 1 + Fraction(1, 2 ** 21)})
    assert close
    _, close = D.eval_reading(nodes, [5], {"rho_L": Fraction(1), "rho_R": 1 + Fraction(1, 2 ** 19)})
    assert not close
    with pytest.raises(D.Undefined):
        D.eval_reading(nodes, [8], {"rho_L": Fraction(-1), "rho_R": Fraction(1)})
    # literal rounding map: 1/5 replaced by its Float64 value
    lm2 = D.literal_rounding_map([{"value": "1/5", "kind": "float64", "inexact_binary": True},
                                  {"value": "1/3", "kind": "rational", "inexact_binary": True},
                                  {"value": "1/2", "kind": "float64", "inexact_binary": False}])
    assert lm2 == {"1/5": Fraction(0.2)}
    v, _ = D.eval_reading([["const", "1/5"]], [0], {}, const_map=lm2)
    assert v == [Fraction(0.2)]


def test_prune_keeps_what_the_roots_need():
    nodes = [["atom", "a"], ["atom", "b"], ["const", "2"], ["mul", 0, 2], ["add", 1, 1], ["neg", 3]]
    out, new = D.prune(nodes, [[5]])
    assert out == [["atom", "a"], ["const", "2"], ["mul", 0, 1], ["neg", 2]] and new[5] == 3


# ------------------------------------------------------------------------------------------------ replay

def _case(name, cid="t0"):
    return {"id": cid, "group": "seed", "seed": name, "ops": [], "desc": "seed", "flux": S.all_seeds()[name],
            "style": {}, "truth": {"label": "EC"}}


@pytest.mark.parametrize("name", ["burgers_n", "chandrashekar2d_o", "ranocha2d_n", "swe1d_o"])
def test_replay_equals_certificate(name):
    c = _case(name)
    rec = R.read_toy(c, print_case(c["flux"], {}, header="case t0"))
    assert rec["verdict"] == "VERIFIED" and rec["reading_kind"] == "certificate" and rec["replay_check"] is True
    assert rec["reading"]["dirs"] and all(len(x["outputs"]) for x in rec["reading"]["dirs"])


# ------------------------------------------------------------------------------------------------ with Julia

needs_julia = pytest.mark.skipif(not HAVE_JULIA, reason="Julia binary absent (CI has no Julia)")


def _run(tmp_path, recs, batch="T"):
    R.write_jobs(batch, recs, tmp_path / "jobs.txt")
    subprocess.run([R.JULIA, "--startup-file=no", "--history-file=no", str(R.JULIA_SCRIPT),
                    str(tmp_path / "jobs.txt"), str(tmp_path / "out.txt")], check=True, capture_output=True,
                   timeout=600)
    jl = R.parse_julia(tmp_path / "out.txt")
    mpmath.mp.dps = D.DPS
    out = {}
    for r in recs:
        cmp = R.compare_toy(batch, r, jl.get(r["id"]))
        out[r["id"]] = (R.toy_class(r, cmp, jl.get(r["id"])), cmp, jl.get(r["id"]))
    return out


def _rec(name, cid, edit=None, julia_edit=None):
    c = _case(name, cid)
    pc = print_case(c["flux"], {}, header=f"case {cid}")
    if edit:
        pc["files"]["case.jl"] = edit(pc["files"]["case.jl"])
    rec = R.read_toy(c, pc)
    if julia_edit:
        rec["src"] = julia_edit(rec["src"])
    return rec


@needs_julia
def test_toys_with_julia(tmp_path):
    recs = [
        _rec("chandrashekar2d_o", "s1"),
        _rec("ranocha2d_n", "s2"),
        _rec("swe2d_n", "s3"),
        # planted: Julia evaluates a different text from the one the reader read
        _rec("burgers_o", "m1", julia_edit=lambda s: s.replace("/ 6", "/ 5")),
        # 1/6 written as 0.1 / 0.6: the reader reads 1/6 exactly ([lit:text]); Julia's Float64 literals differ
        _rec("burgers_o", "l1", edit=lambda s: s.replace("/ 6", "* 0.1 / 0.6")),
        # throws in Julia: an undefined function
        _rec("burgers_o", "e1", julia_edit=lambda s: s.replace("/ 6", "/ undefined_fn(6)")),
    ]
    assert "0.1 / 0.6" in recs[4]["src"] and "lit:text" in recs[4]["tags"]
    res = _run(tmp_path, recs)
    for sid in ("s1", "s2", "s3"):
        cls, cmp, j = res[sid]
        assert cls == "agree" and set(cmp["codes"]) <= set("ars"), (sid, cmp["codes"])
        assert cmp["input_check"] == 0 and j["parse"] == "OK"
        assert cmp["f64"] and max(cmp["f64"]) < 1e-10
    cls, cmp, _ = res["m1"]
    assert cls == "mismatch" and set(cmp["codes"]) == {"m"}
    d = cmp["mismatches"][0]
    assert d["reader"] and d["julia_256"] and d["log2_rel_diff_256"] > -10
    cls, cmp, _ = res["l1"]
    assert cls == "agree" and "l" in cmp["codes"] and cmp["lit_evals"] > 0
    cls, cmp, j = res["e1"]
    assert cls == "julia-error" and "UndefVarError" in cmp["julia_errors"][0]["error"]


@needs_julia
def test_parse_check_with_julia(tmp_path):
    rec = _rec("burgers_o", "p1")
    bad = dict(rec, id="p2", src=rec["src"].replace("return", "return (", 1))
    res = _run(tmp_path, [rec, bad])
    assert res["p1"][2]["parse"] == "OK"
    assert res["p2"][2]["parse"].startswith("BAD") and res["p2"][2]["load"].startswith("ERR")
    assert json.dumps(res["p2"][0]) == '"julia-error"'
