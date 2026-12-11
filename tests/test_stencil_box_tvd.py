"""physverify/stencil_box.py, round-2 widening: the exact TVD criterion sum_k |c_k(nu)| <= 1, offsets -3..3 and the
consistency label on every TVD verdict. Every expected verdict is derived by hand in its comment.

The theorem (stencil_box's docstring): for H u_i = sum_k c_k u_{i+k} on a periodic grid, TV(Hu) <= ||c||_1 TV(u), and
the bump state (u = 1 on cells 1..W+1 of N = 2W + 2, W the width) has TV(Hu) = 2 ||c||_1, TV(u) = 2. So TVD iff
||c||_1 <= 1, consistent or not."""

from __future__ import annotations

import copy
import random
from fractions import Fraction as F

import pytest

from physverify import stencil_box as B
from physverify import stencil_box_recheck as RC
from physverify.schemes import linear

V, R_, U_ = B.VERIFIED, B.REFUTED, B.UNKNOWN
INCONSISTENT = "is TVD (total variation does not grow), but the scheme is not consistent (weights do not sum to 1)"

UPWIND = {-1: [0, 1], 0: [1, -1]}
LW = {-1: [0, "1/2", "1/2"], 0: [1, 0, -1], 1: [0, "-1/2", "1/2"]}
FTCS = {-1: [0, "1/2"], 0: [1], 1: [0, "-1/2"]}
LF = {-1: ["1/2", "1/2"], 1: ["1/2", "-1/2"]}
BW = {-2: [0, "-1/2", "1/2"], -1: [0, 2, -1], 0: [1, "-3/2", "1/2"]}
# 0.99 (1 - nu) u_i + 0.99 nu u_{i-1}: sum |c| = 0.99 on [0, 1]; sum c = 0.99, not 1
DAMPED = {-1: [0, "99/100"], 0: ["99/100", "-99/100"]}
# (1 - nu + 1/1000) u_i + nu u_{i-1}: sum |c| = 1001/1000 on [0, 1]
OVER = {-1: [0, 1], 0: ["1001/1000", -1]}
# nu u_{i-1} + (1 - nu - (nu - 1/2)^2) u_i on [0, 3/4]: both >= 0 there (c_0(3/4) = 3/16), sum |c| = 1 - (nu - 1/2)^2,
# which touches 1 at nu = 1/2 only: equality, not a violation
TOUCH = {-1: [0, 1], 0: ["3/4", 0, -1]}
# 1/2 u_i + (nu^2 - 1/2) u_{i+1} on [0, 1]: c_1 changes sign at the irrational nu = 1/sqrt(2); sum |c| =
# 1/2 + |nu^2 - 1/2| <= 1, with equality at nu = 0 and nu = 1 (the ends)
IRR = {0: ["1/2"], 1: ["-1/2", 0, 1]}
IRR_OVER = {0: ["501/1000"], 1: ["-1/2", 0, 1]}         # sum |c| = 1001/1000 at nu = 0 and 1


def _check(w, lo, hi, p):
    v = B.check({"weights": w, "nu_range": [lo, hi], "property": {"order": p} if isinstance(p, int) else p})
    if v["verdict"] in (V, R_):
        assert RC.recheck(v["certificate"]) == (True, None), v
    return v


def _cs(w, nu):
    return {int(k): sum((F(x) * nu ** j for j, x in enumerate(row)), F(0)) for k, row in w.items()}


def _tv(u):
    n = len(u)
    return sum(abs(u[(i + 1) % n] - u[i]) for i in range(n))


def _step(cs, u):
    n = len(u)
    return [sum(c * u[(i + k) % n] for k, c in cs.items()) for i in range(n)]


# ---------------------------------------------------------------- the theorem, on examples

@pytest.mark.parametrize("seed", range(20))
def test_tv_bound_and_bump_equality(seed):
    rnd = random.Random(seed)
    ks = sorted(rnd.sample(range(-3, 4), rnd.randint(1, 5)))
    cs = {k: F(rnd.randint(-9, 9), rnd.randint(1, 9)) for k in ks}
    l1 = sum(abs(c) for c in cs.values())
    for n in (5, 8, 13):
        u = [F(rnd.randint(-5, 5)) for _ in range(n)]
        assert _tv(_step(cs, u)) <= l1 * _tv(u)
    W = max(ks) - min(ks) + 1
    u = B.bump_state(W)
    assert len(u) == 2 * W + 2 and _tv(u) == 2 and _tv(_step(cs, u)) == 2 * l1


# ---------------------------------------------------------------- the new cases

def test_damped_upwind_is_tvd_but_inconsistent():
    v = _check(DAMPED, "0", "1", "tvd")
    assert v["verdict"] == V and v["consistent"] is False and v["certificate"]["consistent"] is False
    assert v["text"] == f"VERIFIED: this stencil {INCONSISTENT}, for nu in [0, 1]"
    assert _check(DAMPED, "0", "1", 1)["verdict"] == R_          # e_0 = 1 - 99/100 != 0: not even order 1


def test_a_scheme_just_over_one_is_refuted_with_the_bump_state():
    v = _check(OVER, "0", "1", "tvd")
    c = v["certificate"]
    assert v["verdict"] == R_ and v["consistent"] is False
    nu = F(c["nu"])
    u = [F(x) for x in c["data"]]
    assert len(u) == 2 * 2 + 2 and u == B.bump_state(2)             # W = 2 (offsets -1, 0)
    new = _step(_cs(OVER, nu), u)
    assert _tv(u) == 2 and _tv(new) == 2 * F(1001, 1000) == F(c["TV(u^{n+1}) at least"])


def test_touching_one_at_a_single_point_is_verified():
    v = _check(TOUCH, "0", "3/4", "tvd")
    assert v["verdict"] == V and v["consistent"] is False and INCONSISTENT in v["text"]
    # a hair wider still holds (c_0 >= 0 up to (1 + sqrt(2))/2 - ... ; at 4/5 c_0 = 3/4 - 16/25 > 0)
    assert _check(TOUCH, "0", "4/5", "tvd")["verdict"] == V


def test_sign_change_at_an_irrational_root():
    v = _check(IRR, "0", "1", "tvd")
    assert v["verdict"] == V and v["consistent"] is False
    pcs = v["certificate"]["kernel"]["witness"]["pieces"]
    # one root of prod c_k in (0, 1), so one piece, on which c_1 may take both signs: two patterns decided
    assert pcs == [{"nu": ["0", "1"], "signs": {"0": "+", "1": "+-"}, "patterns": 2}]
    # two roots (1/3 of c_-1, 1/sqrt(2) of c_1): split into pieces with one root each
    two = {-1: ["-1/12", "1/4"], 0: ["1/4"], 1: ["-1/4", 0, "1/2"]}       # sum |c| <= 1/6 + 1/4 + 1/4 < 1
    v2 = _check(two, "0", "1", "tvd")
    p2 = v2["certificate"]["kernel"]["witness"]["pieces"]
    assert v2["verdict"] == V and len(p2) >= 2 and p2[0]["nu"][0] == "0" and p2[-1]["nu"][1] == "1"
    assert all(list(p["signs"].values()).count("+-") <= 1 for p in p2)
    w = _check(IRR_OVER, "0", "1", "tvd")
    assert w["verdict"] == R_
    nu = F(w["certificate"]["nu"])
    assert sum(abs(x) for x in _cs(IRR_OVER, nu).values()) > 1


@pytest.mark.parametrize("w", [UPWIND, LW, FTCS, LF, BW, DAMPED, OVER])
@pytest.mark.parametrize("lo, hi", [("0", "1"), ("0", "2"), ("1/2", "1/2"), ("-1", "0")])
def test_tvd_exact_agrees_with_the_kernel_on_consistent_stencils(w, lo, hi):
    """For sum c_k = 1, sum |c_k| <= 1 iff every c_k >= 0: linear.tvd_linear decides that (independent code)."""
    cw = {k: [F(x) for x in row] for k, row in w.items()}
    lo, hi = F(lo), F(hi)
    mine = B.tvd_exact(cw, lo, hi)["status"]
    if B.consistent(cw):
        assert mine == linear.tvd_linear(B.spec_of(cw, lo, hi, "tvd"))["status"]
    else:
        assert linear.tvd_linear(B.spec_of(cw, lo, hi, "tvd"))["status"] == U_


def test_tvd_label_is_set_on_every_tvd_verdict():
    for w, want in ((UPWIND, True), (LW, True), (DAMPED, False), (OVER, False)):
        v = _check(w, "0", "1", "tvd")
        assert v["consistent"] is want and v["certificate"]["consistent"] is want
    v = _check(UPWIND, "0", "1", "positive")
    assert "consistent" not in v


def test_inconsistent_box_witness_carries_the_label():
    # 0.990000 is the box [0.9899995, 0.9900005], simplest rational 99/100: the witness is DAMPED
    w = {-1: [0, "0.990000"], 0: ["0.990000", "-0.990000"]}
    v = _check(w, "0", "1", "tvd")
    assert v["verdict"] == V and not v["exact"] and v["consistent"] is False
    assert v["text"].startswith(f"VERIFIED: a stencil in the box {INCONSISTENT}")
    # a box that contains consistent stencils: 0.500000 rows of Lax-Friedrichs; LF is TVD on [0, 1]
    w = {-1: ["0.500000", "0.500000"], 1: ["0.500000", "-0.500000"]}
    v = _check(w, "0", "1", "tvd")
    assert v["verdict"] == V and v["consistent"] is True and "not consistent" not in v["text"]


def test_box_refutation_uses_the_bump_state_over_the_whole_box():
    # LW printed to 6 digits: c_1(nu) = -nu(1 - nu)/2 < 0 margin far above 5e-7
    w = {-1: [0, "0.500000", "0.500000"], 0: [1, 0, -1], 1: [0, "-0.500000", "0.500000"]}
    v = _check(w, "0", "1", "tvd")
    c = v["certificate"]
    assert v["verdict"] == R_ and c["consistent"] is True and len(c["data"]) == 2 * 3 + 2


# ---------------------------------------------------------------- offsets -3..3

# u_i - nu/3 (u_i - u_{i-3}): sum k c_k = -nu, so order 1; e_2 ~ nu^2 - 9 nu/3 != 0
WIDE1 = {-3: [0, "1/3"], 0: [1, "-1/3"]}
AVG7 = {k: ["1/7"] for k in range(-3, 4)}             # the 7-point average: sum k c_k = 0 != -nu
NEG7 = {**AVG7, 3: ["-1/100"]}                        # c_3 < 0, sum |c| = 6/7 + 1/100 < 1: TVD, not positive


@pytest.mark.parametrize("w, lo, hi, p, want", [
    (WIDE1, "0", "1", 1, V), (WIDE1, "0", "1", 2, R_),
    (WIDE1, "0", "3", "positive", V), (WIDE1, "0", "4", "positive", R_),     # c_0 = 1 - nu/3
    (WIDE1, "0", "3", "tvd", V), (WIDE1, "0", "4", "tvd", R_),
    # |g|^2 = 1 - 2 (nu/3)(1 - nu/3)(1 - cos 3 theta): <= 1 iff 0 <= nu <= 3
    (WIDE1, "0", "3", "von_neumann", V), (WIDE1, "0", "4", "von_neumann", R_),
    (AVG7, "0", "1", "positive", V), (AVG7, "0", "1", "tvd", V), (AVG7, "0", "1", "von_neumann", V),
    (AVG7, "0", "1", 1, R_),
    (NEG7, "0", "1", "positive", R_), (NEG7, "0", "1", "tvd", V),
    # FTCS three cells apart: |g|^2 = 1 + (nu/2)^2 sin^2 3 theta > 1
    ({-3: [0, "1/2"], 0: [1], 3: [0, "-1/2"]}, "0", "1", "von_neumann", R_),
])
def test_wide_stencils(w, lo, hi, p, want):
    v = _check(w, lo, hi, p)
    assert v["verdict"] == want, v["text"]


@pytest.mark.parametrize("w", [UPWIND, LW, FTCS, LF, BW])
@pytest.mark.parametrize("p", ["positive", "von_neumann", "tvd"])
@pytest.mark.parametrize("shift", [-1, 1])
def test_shift_invariant_properties_survive_a_shift_to_offset_3(w, p, shift):
    """positive (each c_k), von Neumann (|g| is unchanged by a factor e^{i s theta}) and TVD (sum |c_k|) do not
    depend on where the stencil sits; a shift that reaches -3 or 3 goes through the wide code path."""
    moved = {k + shift: row for k, row in w.items()}
    assert all(-3 <= k <= 3 for k in moved), "a stencil of the parametrization moved past -3..3: widen the shift test"
    assert _check(moved, "0", "1", p)["verdict"] == _check(w, "0", "1", p)["verdict"]


@pytest.mark.parametrize("w", [UPWIND, LW, FTCS, LF, BW, DAMPED])
@pytest.mark.parametrize("p", [1, 2, 3])
def test_order_wide_agrees_with_the_kernel_on_narrow_stencils(w, p):
    cw = {k: [F(x) for x in row] for k, row in w.items()}
    assert B.order_wide(cw, p)["status"] == linear.truncation_order(B.spec_of(cw, F(0), F(1), {"order": p}))["status"]


def test_wide_von_neumann_agrees_with_the_kernel_on_narrow_stencils():
    for w in (UPWIND, LW, FTCS, LF, BW):
        cw = {k: [F(x) for x in row] for k, row in w.items()}
        for lo, hi in ((F(0), F(1)), (F(0), F(11, 10))):
            assert (B.von_neumann_wide(cw, lo, hi)["status"]
                    == linear.von_neumann(B.spec_of(cw, lo, hi, "von_neumann"))["status"])


# ---------------------------------------------------------------- damaged certificates

def test_damaged_tvd_verified_certificates_are_rejected():
    c = _check(IRR, "0", "1", "tvd")["certificate"]
    pcs = c["kernel"]["witness"]["pieces"]
    d = copy.deepcopy(c)
    d["kernel"]["witness"]["pieces"].pop()                    # no longer reaches nu = 1
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["kernel"]["witness"]["pieces"].pop(0)                   # no longer starts at nu = 0
    assert RC.recheck(d)[0] is False
    i = next(i for i, p in enumerate(pcs) if p["signs"]["1"] == "+-")
    d = copy.deepcopy(c)
    d["kernel"]["witness"]["pieces"][i]["signs"]["1"] = "+"     # c_1 changes sign inside that piece
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["kernel"]["witness"]["pieces"][i]["signs"].pop("1")
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["consistent"] = True
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["nu_range"] = ["0", "11/10"]                            # sum |c| = 1/2 + 121/100 - 1/2 > 1 there
    assert RC.recheck(d)[0] is False
    # the right pieces for a different stencil: OVER's weights with IRR's pieces
    d = copy.deepcopy(c)
    d["weights"] = {0: ["501/1000"], 1: ["-1/2", 0, 1]}
    assert RC.recheck(d)[0] is False
    # a piece certificate whose signs are all '+-' is still sound (more patterns), and passes
    d = copy.deepcopy(c)
    for p in d["kernel"]["witness"]["pieces"]:
        p["signs"] = {k: "+-" for k in p["signs"]}
    assert RC.recheck(d) == (True, None)


def test_damaged_tvd_refuted_certificates_are_rejected():
    c = _check(OVER, "0", "1", "tvd")["certificate"]
    d = copy.deepcopy(c)
    d["data"] = ["0", "1", "1", "0"]                          # the old N = 2W data is not the bump state
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["consistent"] = True
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["weights"] = {-1: [0, 1], 0: [1, -1]}                   # upwind: sum |c| = 1, no growth
    d["box"] = {}
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["nu"] = "2"                                             # outside the range
    assert RC.recheck(d)[0] is False
