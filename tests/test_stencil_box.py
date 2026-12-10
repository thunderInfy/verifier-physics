"""Kernel tests of physverify/stencil_box.py: a linear 1-D stencil u_i' = sum_k c_k(nu) u_{i+k} read with box
semantics, routed to the kernel checks (truncation_order, positivity, von_neumann, tvd_linear).

Every expected verdict is derived by hand in its comment. Notation: e_j = 0 identically for j <= p is order >= p,
with e_j proportional to (-nu)^j - sum_k c_k k^j; |g|^2 = 1 - G with z = cos theta; TVD (linear) holds iff
sum_k |c_k(nu)| <= 1 on the range (for sum c_k = 1 that is every c_k >= 0; REFUTED by the explicit bump state).
The exact TVD criterion, offsets +-3 and the consistency label are tested in tests/test_stencil_box_tvd.py."""

from __future__ import annotations

import copy
from fractions import Fraction

import pytest

from physverify import stencil_box as B
from physverify import stencil_box_recheck as RC

V, R_, U_ = B.VERIFIED, B.REFUTED, B.UNKNOWN
UPWIND = {-1: [0, 1], 0: [1, -1]}                                          # (1 - nu) u_i + nu u_{i-1}
LW = {-1: [0, "1/2", "1/2"], 0: [1, 0, -1], 1: [0, "-1/2", "1/2"]}       # nu(1+nu)/2, 1-nu^2, -nu(1-nu)/2
FTCS = {-1: [0, "1/2"], 0: [1], 1: [0, "-1/2"]}                           # u_i - nu/2 (u_{i+1} - u_{i-1})
LF = {-1: ["1/2", "1/2"], 1: ["1/2", "-1/2"]}                             # (1+nu)/2 u_{i-1} + (1-nu)/2 u_{i+1}
BW = {-2: [0, "-1/2", "1/2"], -1: [0, 2, -1], 0: [1, "-3/2", "1/2"]}     # nu(nu-1)/2, nu(2-nu), (1-nu)(2-nu)/2

CASES = {
    # upwind on [0, 1]: e_1 ~ -nu + nu = 0, e_2 ~ nu^2 - nu != 0: order 1, not 2. c = nu, 1 - nu >= 0 on [0, 1]:
    # positive and TVD. |g|^2 = 1 - 2 nu (1 - nu)(1 - z) <= 1 on [0, 1]: stable.
    ("upwind", "0", "1"): (UPWIND, {1: V, 2: R_, "positive": V, "von_neumann": V, "tvd": V}),
    # Lax-Wendroff on [0, 1]: e_2 ~ nu^2 - (nu(1+nu)/2 - nu(1-nu)/2) ... = nu^2 - nu^2 = 0, e_3 ~ -nu^3 + nu != 0:
    # order 2, not 3. c_1 = -nu(1-nu)/2 < 0 on (0, 1): not positive, not TVD. |g|^2 = 1 - nu^2 (1 - nu^2)(1 - z)^2
    # <= 1 on [0, 1]: stable.
    ("LW", "0", "1"): (LW, {1: V, 2: V, 3: R_, "positive": R_, "von_neumann": V, "tvd": R_}),
    # Lax-Wendroff on [0, 11/10]: same orders; at nu = 11/10 1 - nu^2 < 0 so |g|^2 > 1 at z = 0: unstable; c_0 =
    # 1 - nu^2 < 0 there too.
    ("LW", "0", "11/10"): (LW, {2: V, 3: R_, "positive": R_, "von_neumann": R_, "tvd": R_}),
    # FTCS on [0, 1]: e_2 ~ nu^2 - (nu/2 - nu/2) = nu^2 != 0: order 1, not 2. c_1 = -nu/2 < 0: not positive, not TVD.
    # |g|^2 = 1 + nu^2 sin^2 theta > 1 for nu > 0: unstable.
    ("FTCS", "0", "1"): (FTCS, {1: V, 2: R_, "positive": R_, "von_neumann": R_, "tvd": R_}),
    # Lax-Friedrichs on [0, 1]: e_1 ~ -nu - ((1+nu)/2 (-1) + (1-nu)/2) = 0; e_2 ~ nu^2 - 1 != 0: order 1, not 2.
    # (1 +- nu)/2 >= 0 on [0, 1]: positive, TVD. |g|^2 = z^2 + nu^2 (1 - z^2) <= 1: stable.
    ("LF", "0", "1"): (LF, {1: V, 2: R_, "positive": V, "von_neumann": V, "tvd": V}),
    # Beam-Warming on [0, 2]: e_1 ~ -nu - (-2 nu(nu-1)/2 - nu(2-nu)) = -nu + nu^2 - nu + 2nu - nu^2 = 0; e_2 ~
    # nu^2 - (4 nu(nu-1)/2 + nu(2-nu)) = nu^2 - nu^2 = 0: order 2; e_3 ~ -nu^3 - (-8 nu(nu-1)/2 - nu(2-nu)) =
    # -nu^3 + 3 nu^2 - 2 nu != 0: not 3. c_{-2} = nu(nu-1)/2 < 0 on (0, 1): not positive, not TVD.
    # |g|^2 = 1 - 4 nu (2-nu) (1-nu)^2 sin^4(theta/2) = 1 - nu (2-nu) (1-nu)^2 (1-z)^2 <= 1 on [0, 2]: stable.
    ("BW", "0", "2"): (BW, {1: V, 2: V, 3: R_, "positive": R_, "von_neumann": V, "tvd": R_}),
}


def _prop(p):
    return {"order": p} if isinstance(p, int) else p


def _check(w, lo, hi, p):
    v = B.check({"weights": w, "nu_range": [lo, hi], "property": _prop(p)})
    if v["verdict"] in (V, R_):
        assert RC.recheck(v["certificate"]) == (True, None), v
    return v


@pytest.mark.parametrize("case, p", [(c, p) for c in CASES for p in CASES[c][1]])
def test_textbook_stencil_verdicts(case, p):
    w, want = CASES[case][0], CASES[case][1][p]
    v = _check(w, case[1], case[2], p)
    assert v["verdict"] == want, v["text"]
    assert v["exact"] and v["text"].startswith(f"{want}: this stencil ")


def test_lax_wendroff_order_3_refutation_names_its_condition():
    v = _check(LW, "0", "1", 3)
    c = v["certificate"]
    # (-nu)^3 - sum_k c_k k^3 = -nu^3 + nu(1+nu)/2 + nu(1-nu)/2 ... = -nu^3 + nu: the coefficient of nu^1 is 1
    assert (c["j"], c["i"], c["enclosure"]) == (3, 1, ["1", "1"])


def test_tvd_refutation_is_explicit_data_whose_tv_grows():
    v = _check(LW, "0", "1", "tvd")
    c = v["certificate"]
    nu = Fraction(c["nu"])
    u = [Fraction(x) for x in c["data"]]
    n = len(u)
    cs = {k: sum(Fraction(x) * nu ** j for j, x in enumerate(row)) for k, row in LW.items()}
    new = [sum(cs[k] * u[(i + k) % n] for k in cs) for i in range(n)]
    tv = lambda a: sum(abs(a[(i + 1) % n] - a[i]) for i in range(n))           # noqa: E731
    assert tv(u) == 2 and tv(new) > 2 and Fraction(c["TV(u^{n+1}) at least"]) == tv(new)
    # the identity of the module docstring: on the bump state (N = 2W + 2) TV(u') = 2 sum_k |c_k|
    assert tv(new) == 2 * sum(abs(x) for x in cs.values())


@pytest.mark.parametrize("w", [UPWIND, LW, FTCS, LF, BW])
@pytest.mark.parametrize("nu", [Fraction(1, 3), Fraction(3, 4), Fraction(3, 2)])
def test_box_data_tv_is_twice_the_l1_norm_of_the_weights(w, nu):
    w = {k: [Fraction(x) for x in row] for k, row in w.items()}
    u = B.box_data(w)
    diffs, low = B.tv_enclosure(w, nu, {})
    cs = {k: sum(Fraction(x) * nu ** j for j, x in enumerate(row)) for k, row in w.items()}
    assert sum(u) * 2 == len(u) and low == 2 * sum(abs(x) for x in cs.values())


# ---------------------------------------------------------------- box semantics

LW6 = {-1: [0, "0.500000", "0.500000"], 0: [1, 0, -1], 1: [0, "-0.500000", "0.500000"]}


@pytest.mark.parametrize("p, want", [(2, V), (3, R_), ("positive", R_), ("von_neumann", V), ("tvd", R_)])
def test_lax_wendroff_printed_to_six_digits(p, want):
    # every 0.500000 is the box [0.4999995, 0.5000005] with simplest rational 1/2: the exact LW is a witness for
    # the properties LW has; the others are excluded over the whole box (the c_1(nu) < 0, e_3 != 0 margins are far
    # larger than 5e-7)
    v = _check(LW6, "0", "1", p)
    assert v["verdict"] == want, v["text"]
    assert not v["exact"]
    if want == V:
        assert set(v["certificate"]["witness"].values()) == {"1/2", "-1/2"}
        assert v["text"].startswith("VERIFIED: a stencil in the box ")
    else:
        assert v["text"].startswith("REFUTED: no stencil in the box ") and "+-5e-7 on c_-1[1]" in v["text"]


def test_a_weight_far_off_is_refuted_with_the_enclosure():
    # 0.600000 instead of 1/2 in c_{-1}: sum_k c_k = 1 + 0.1 nu, so e_0 != 0 over the box
    w = copy.deepcopy(LW6)
    w[-1][1] = "0.600000"
    v = _check(w, "0", "1", 2)
    c = v["certificate"]
    assert v["verdict"] == R_ and (c["j"], c["i"]) == (0, 1)
    lo, hi = (Fraction(x) for x in c["enclosure"])
    assert lo <= Fraction(-1, 10) <= hi < 0


def test_short_decimals_are_exact_by_the_s6_rule():
    w = {-1: [0, "0.5", "0.5"], 0: [1, 0, -1], 1: [0, "-0.5", "0.5"]}
    v = _check(w, "0", "1", 2)
    assert v["verdict"] == V and v["exact"]


# ---------------------------------------------------------------- damaged certificates

def test_damaged_certificates_are_rejected():
    c = B.check({"weights": LW6, "nu_range": ["0", "1"], "property": "von_neumann"})["certificate"]
    assert RC.recheck(c) == (True, None)
    d = copy.deepcopy(c)
    d["witness"]["c_-1[1]"] = "1/3"
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["kernel"]["witness"]["certificate"]["boxes"].pop()
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["box"]["c_-1[1]"] = ["1/2", "1/2"]
    assert RC.recheck(d)[0] is False
    c = B.check({"weights": LW6, "nu_range": ["0", "1"], "property": "positive"})["certificate"]
    d = copy.deepcopy(c)
    d["nu"] = "0"
    assert RC.recheck(d)[0] is False
    d = copy.deepcopy(c)
    d["enclosure"] = ["1", "2"]
    assert RC.recheck(d)[0] is False
    c = B.check({"weights": LW6, "nu_range": ["0", "1"], "property": "tvd"})["certificate"]
    d = copy.deepcopy(c)
    d["nu"] = "0"                                   # at nu = 0 the step is the identity: TV does not grow
    assert RC.recheck(d)[0] is False


def test_a_von_neumann_certificate_for_a_wider_range_does_not_transfer():
    # the [0, 1] boxes of LW do not cover [0, 11/10]
    c = B.check({"weights": LW, "nu_range": ["0", "1"], "property": "von_neumann"})["certificate"]
    d = copy.deepcopy(c)
    d["nu_range"] = ["0", "11/10"]
    assert RC.recheck(d)[0] is False


def test_a_failed_recheck_makes_the_verdict_unknown(monkeypatch):
    monkeypatch.setattr(RC, "recheck", lambda c: (False, "forced"))
    v = B.check({"weights": UPWIND, "nu_range": ["0", "1"], "property": "positive"})
    assert v["verdict"] == U_ and v["reason"] == "certificate failed re-check: forced"


@pytest.mark.parametrize("item, why", [
    ({"weights": {4: [1]}, "nu_range": ["0", "1"], "property": "positive"}, "offsets -3..3 (KERNEL-REACH)"),
    ({"weights": {-4: [1], 0: [0]}, "nu_range": ["0", "1"], "property": "tvd"}, "offsets -3..3 (KERNEL-REACH)"),
    ({"weights": {0: [1.0]}, "nu_range": ["0", "1"], "property": "positive"}, "float"),
    ({"weights": UPWIND, "nu_range": ["0", "1.0000000"], "property": "positive"}, "exact"),
    ({"weights": UPWIND, "nu_range": ["1", "0"], "property": "positive"}, "empty"),
    ({"weights": UPWIND, "nu_range": ["0", "1"], "property": {"order": 0}}, "order"),
    ({"weights": UPWIND, "nu_range": ["0", "1"], "property": "monotone"}, "property"),
])
def test_inputs_outside_the_door_are_unknown(item, why):
    v = B.check(item)
    assert v["verdict"] == U_ and why in v["reason"], v["reason"]


def test_the_rechecker_imports_neither_the_door_nor_the_kernel_checks():
    import ast
    tree = ast.parse(open(RC.__file__).read())
    names = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names}
    assert names <= {"annotations", "Fraction", "comb", "Undecided", "q_add", "q_mul", "q_nonneg_on", "q_pow",
                     "q_trim"}, names
