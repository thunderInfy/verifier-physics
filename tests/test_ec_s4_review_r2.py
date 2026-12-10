"""Stage 4 reader, review round 2: mutation testing against a ground truth the reader cannot share
(benchmark/ec_s4/review_r2/). Toys only: every Julia text here is printed by our generator from its own trees.

1. The ground truth itself: seeds come out EC and consistent; hand-checked mutants come out as computed by hand;
   the surface forms evaluate to the Julia meanings of SEMANTICS.md.
2. The printer writes the Julia text we intend (spot checks).
3. A fixed seeded subset of the generated cases (fast) has 0 false VERIFIED and 0 false REFUTED.
No float is compared exactly: residual magnitudes are compared with thresholds.
"""
import random
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
R2 = ROOT / "benchmark" / "ec_s4" / "review_r2"
sys.path.insert(0, str(R2))

import r2_mutate  # noqa: E402
import r2_run as RUN  # noqa: E402
import r2_seeds as S  # noqa: E402
import r2_surface  # noqa: E402
import r2_truth as T  # noqa: E402
from r2_printer import print_case  # noqa: E402
from r2_tree import C, V, add, div, ev, mean, mul, pw  # noqa: E402


# ------------------------------------------------------------------------------------------------ ground truth

@pytest.mark.parametrize("name", sorted(S.all_seeds()))
def test_seeds_are_ec_and_consistent(name):
    lab = T.label(S.all_seeds()[name])
    assert lab["label"] == "EC" and lab["consistent"] is True and lab["tadmor"] is True


def _burgers(F):
    return {"system": "burgers", "direction": "orientation", "bindings": [],
            "branches": {1: {"bindings": [], "out": [F]}}}


def test_truth_burgers_hand_checked():
    uL, uR = V("ue_ll"), V("ue_rr")
    # central flux (uL^2 + uR^2)/4: consistent, not EC; Tadmor residual = (uR - uL)^3 / 12 by hand
    central = _burgers(mul(C(Fraction(1, 4)), add(pw(uL, 2), pw(uR, 2))))
    lab = T.label(central)
    assert lab["label"] == "not EC" and lab["consistent"] is True and lab["tadmor"] is False
    p = T.points("burgers", "orientation")[0]
    r = [x for x in T.residuals_at(central, p) if x[0] == "tadmor"][0][3]
    assert r == (p["ue_rr"] - p["ue_ll"]) ** 3 / 12
    # 1/5 instead of 1/6: inconsistent
    lab = T.label(_burgers(div(add(add(pw(uL, 2), mul(uL, uR)), pw(uR, 2)), C(5))))
    assert lab["label"] == "not EC" and lab["consistent"] is False


def test_truth_euler_hand_checked():
    seeds = S.all_seeds()
    # ln_mean -> arithmetic mean of rho in Ranocha's flux: not EC (known to break the entropy identity)
    f = seeds["ranocha1d_o"]
    muts = dict((d, m) for d, m in r2_mutate.op_mean_replace(f))
    m = [m for d, m in muts.items() if "log -> arith" in d and "bind', 0" in d][0]
    assert T.label(m)["label"] == "not EC"
    # swapping the arguments of a log mean is an identity
    for d, m in r2_mutate.eq_lnmean_swap(f):
        assert T.label(m)["label"] == "EC", d
    # gamma - 1 -> 0.4: EC only at gamma = 7/5; the truth draws gamma at random
    g = [m for d, m in r2_mutate.op_gamma(f) if "0.4" in d][0]
    assert T.label(g)["label"] == "not EC"
    # (gamma - 7/5)(gamma - 5/3) term: vanishes at both reader witness gammas, not EC
    v = [m for d, m in r2_mutate.op_vanish(f) if "(gamma - 7/5)(gamma - 5/3)" in d][0]
    assert T.label(v)["label"] == "not EC"


def test_truth_lnmean_extension_and_accuracy():
    env = {"a": Fraction(3, 2), "b": Fraction(3, 2)}
    assert ev(mean("log", V("a"), V("b")), env) == Fraction(3, 2)
    env = {"a": Fraction(2), "b": Fraction(1)}
    import mpmath
    with mpmath.workdps(60):
        x = ev(mean("log", V("a"), V("b")), env)
        assert abs(x - 1 / mpmath.log(2)) < mpmath.mpf("1e-55")


@pytest.mark.parametrize("kind,x,want", [
    ("juxt_recip", Fraction(3), Fraction(1, 3)),          # (2 / 2x)
    ("juxt_sq_over", Fraction(3), Fraction(3)),           # (2x^2 / 2x)
    ("negpow", Fraction(-3), Fraction(-9)),               # (-x^2)
    ("negneg_pow", Fraction(-3), Fraction(9)),            # (-(-x^2))
    ("intdiv_trap", Fraction(3), Fraction(1, 6)),         # (1/2x)
])
def test_surface_semantics_hand_checked(kind, x, want):
    assert ev(("surf", kind, V("x")), {"x": x}) == want


def test_surface_float32_literal_is_a_constant():
    # 3f1 - 2f1 = 30.0f0 - 20.0f0 = 10 (SEMANTICS.md J2), whatever f1 is
    assert ev(("surf", "f32_pair", V("f1")), {"f1": Fraction(7)}) == 10
    assert ev(("surf", "abcd_trap", V("p"), V("q"), V("c")),
              {"p": Fraction(2), "q": Fraction(3), "c": Fraction(5)}) == 2 * 3 * 25


# ------------------------------------------------------------------------------------------------ printer

def test_printer_texts():
    seeds = S.all_seeds()
    txt = print_case(seeds["burgers_o"])["files"]["case.jl"]
    assert "return SVector((ue_ll^2 + ue_ll * ue_rr + ue_rr^2) / 6)" in txt
    txt = print_case(seeds["ranocha1d_o"], {"consts": "rational"})["files"]["case.jl"]
    assert "p_avg = 1//2 * (p_ll + p_rr)" in txt
    rng = random.Random(3)
    f, st = r2_surface.v_split_trap(seeds["swe1d_o"], rng)
    txt = print_case(f, st)["files"]["case.jl"]
    assert "\n        + " in txt or "\n        - " in txt


# ------------------------------------------------------------------------------------------------ reader subset

def _subset():
    cases, rng = RUN.build_cases(per_op=2, double=4, equiv_per_op=1, surf_sites=1, quick=True, batch="AB")
    pick = random.Random(20261212)
    keep = [c for c in cases if c["group"] in ("seed", "surface")]
    keep += pick.sample([c for c in cases if c["group"] not in ("seed", "surface")], 60)
    for c in keep:
        c["truth"] = T.label(c["flux"])
    return keep


def test_reader_subset_no_false_verdicts():
    cases = RUN.run_all(_subset())
    bad = [(c["id"], c["desc"], c["truth"]["label"], c["reader"]["verdict"], c["reader"]["reason"])
           for c in cases if c["outcome"] in ("false_verified", "false_refuted", "crash", "recheck_failed")]
    assert bad == []
    assert sum(c["outcome"] == "ok" for c in cases) > len(cases) // 2
