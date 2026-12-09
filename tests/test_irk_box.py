"""physverify/irk_box.py (A-/L-stability over a box of tableaux) and its re-check irk_box_recheck.py.

Own tables only. Expected values are derived by hand in the comments; P = det(I - zA + z 1 b^T), Q = det(I - zA),
E(t) = |Q(iy)|^2 - |P(iy)|^2 with t = y^2, k = floor(p/2) + 1, G(t) = sum_{i>=k} e_i t^(i-k).
"""

import copy
import inspect
from fractions import Fraction as Fr

import pytest

from physverify import irk, irk_box, irk_box_recheck
from physverify.schemes.checks import REFUTED, UNKNOWN, VERIFIED


def exact(M):
    """A degenerate box: every entry the pair (x, x)."""
    if isinstance(M[0], list):
        return [[(Fr(x), Fr(x)) for x in r] for r in M]
    return [(Fr(x), Fr(x)) for x in M]


def around(M, h):
    """Every entry the box [x - h, x + h]."""
    if isinstance(M[0], list):
        return [[(Fr(x) - h, Fr(x) + h) for x in r] for r in M]
    return [(Fr(x) - h, Fr(x) + h) for x in M]


def at_root(A, b, p, kind):
    return irk_box.stable_at_order_root(exact(A), exact(b), p, kind, order_route="exact")


def irk_verdict(A, b, kind):
    return (irk.a_stable if kind == "A" else irk.l_stable)(A, b)


# ---------------------------------------------------------------- the tables

# Backward Euler, order 1. Q = 1 - z, P = 1, E = (1 + t) - 1 = t: k = 1, G = 1 > 0. Q(-z) = 1 + z: Routh column
# 1, 1. p_1 = 0, q_1 = -1: R(inf) = 0. A- and L-stable.
BE = ([["1"]], ["1"], 1)
# Radau IIA, 2 stages, order 3. Q = 1 - 2z/3 + z^2/6, P = 1 + z/3, E = t^2/36: k = 2, G = 1/36. Routh column of
# Q(-z) = 1 + 2z/3 + z^2/6: 1/6, 2/3, 1. p_2 = 0, q_2 = 1/6. A- and L-stable.
R2 = ([["5/12", "-1/12"], ["3/4", "1/4"]], ["3/4", "1/4"], 3)
# Stiffly accurate 2-stage SDIRK A = [[g, 0], [1 - g, g]], b = (1 - g, g), order 1 for every g (order 2 only at
# g = 1 -+ 1/sqrt 2). A - 1 b^T = [[2g - 1, -g], [0, 0]], so P = 1 + (1 - 2g) z, Q = (1 - g z)^2,
# E = (2g^2 - (1 - 2g)^2) t + g^4 t^2, e_1 = -2g^2 + 4g - 1 >= 0 iff g in [1 - 1/sqrt 2, 1 + 1/sqrt 2].
# g = 1/3: e_1 = 1/9, e_2 = 1/81: G = 1/9 + t/81, signs > 0, A- and L-stable.
SD13 = ([["1/3", "0"], ["2/3", "1/3"]], ["2/3", "1/3"], 1)
# g = 1/4: e_1 = -1/8 < 0: irk REFUTED at AXIS. At x* the box decider may not refute (Q3): UNKNOWN (g_0 < 0); the
# box-wide test sees lead e_2 = 1/256 > 0, so no refutation either.
SD14 = ([["1/4", "0"], ["3/4", "1/4"]], ["3/4", "1/4"], 1)
# Implicit midpoint, order 2, s = 1: k = 2 > s, nothing of E kept (E == 0). Q = 1 - z/2: Routh column 1/2, 1.
IM = ([["1/2"]], ["1"], 2)
# Heun's explicit 2-stage method, order 2: Q = 1 exactly (deg 0), P = 1 + z + z^2/2,
# E = 1 - ((1 - t/2)^2 + t) = -t^2/4. irk: pole PASS, axis FAIL. Box-wide: lead e_2 = -1/4 < 0: REFUTED at AXIS.
HEUN = ([["0", "0"], ["1", "0"]], ["1/2", "1/2"], 2)
# A 3-stage DIRK of order 1 found by a search over small rationals: Q = (1 - z/2)(1 - 3z)(1 - 3z/2), poles
# 2, 1/3, 2/3. E = (15/2) t - (95/16) t^2 + (275/64) t^3 (irk.imag_axis_F), so G = 15/2 - 95/16 t + 275/64 t^2:
# mixed signs, discriminant (95/16)^2 - 4 (15/2)(275/64) = 35.25 - 128.9 < 0, so G > 0. Cauchy tail
# 1 + (15/2) / (275/64) = 151/55, T = 3. Bernstein on [0, 3]: (15/2, -45/32, 1815/64), the middle < 0; one
# de Casteljau split: [0, 3/2] minimum 195/64, [3/2, 3] minimum 2115/256.
BERN = ([["1/2", "0", "0"], ["3/4", "3", "0"], ["0", "-2", "3/2"]], ["1/2", "1", "-1/2"], 1)
# Another from the same search, NOT A-stable: G = 13/6 - 137/324 t + 11/729 t^2, roots near t = 6.75 and 21.27,
# lead and g_0 > 0; irk REFUTED at AXIS. The box decider must end UNKNOWN (a Bernstein end value < 0).
NEG = ([["3/4", "0", "0"], ["1", "1/3", "0"], ["-2/3", "1", "1/2"]], ["-1", "4/3", "2/3"], 1)
# The b = (1/2, 1/2) SDIRK family A = [[g, 0], [1 - 2g, g]], order 2 for every g. e_1 = 0 (lemma) and
# e_2 = g^4 - (1/2 - 2g + g^2)^2 = 2 (2g - 1/2)(g - 1/2)^2. At g = 1/4: E == 0 exactly (irk: A-stable).
CR14 = ([["1/4", "0"], ["1/2", "1/4"]], ["1/2", "1/2"], 2)
# Negative diagonal: Q = 1 + z, a pole at z = -1: irk REFUTED at POLE. Order 1 (b = 1).
NEGPOLE = ([["-1"]], ["1"], 1)


# ---------------------------------------------------------------- degenerate boxes against irk.py

@pytest.mark.parametrize("table", [BE, R2, SD13])
@pytest.mark.parametrize("kind", ["A", "L"])
def test_degenerate_box_passes_where_irk_verifies(table, kind):
    A, b, p = table
    assert irk_verdict(A, b, kind)["verdict"] == VERIFIED
    v = at_root(A, b, p, kind)
    assert v["verdict"] == VERIFIED, v["reason"]
    assert v["certificate"]["failed_first"] is None and v["certificate"]["undecided_before"] == []


def test_radau_iia_routh_column_and_e_are_the_exact_values():
    A, b, p = R2
    c = at_root(A, b, p, "L")["certificate"]
    assert c["Q"] == [["1", "1"], ["-2/3", "-2/3"], ["1/6", "1/6"]]
    assert c["P"] == [["1", "1"], ["1/3", "1/3"], ["0", "0"]]
    assert c["conditions"]["pole"]["first_column"] == [["1/6", "1/6"], ["2/3", "2/3"], ["1", "1"]]
    assert c["E"] == [["0", "0"], ["0", "0"], ["1/36", "1/36"]]
    axis = c["conditions"]["axis"]
    assert axis["k"] == 2 and axis["dropped"] == [0, 1] and axis["method"] == "coefficient_signs"
    assert axis["g"] == [["1/36", "1/36"]]


def test_failures_at_one_method_are_unknown_and_box_wide_refutes_only_where_it_can():
    # SDIRK g = 1/4 (order 1): irk REFUTED AXIS; at x*: UNKNOWN (Q3); box-wide: lead e_2 = 1/256 > 0, UNKNOWN.
    A, b, p = SD14
    assert irk.a_stable(A, b)["code"] == "AXIS"
    v = at_root(A, b, p, "A")
    assert v["verdict"] == UNKNOWN and "g_0" in v["reason"]
    assert irk_box.refute_over_box(exact(A), exact(b), "A")["verdict"] == UNKNOWN
    # Heun 2-stage: irk REFUTED AXIS with pole PASS; box-wide the same, Q = 1 exactly so the pole passes.
    A, b, p = HEUN
    ex = irk.a_stable(A, b)
    assert ex["verdict"] == REFUTED and ex["code"] == "AXIS"
    assert at_root(A, b, p, "A")["verdict"] == UNKNOWN
    w = irk_box.refute_over_box(exact(A), exact(b), "A")
    assert w["verdict"] == REFUTED and w["code"] == "AXIS"
    c = w["certificate"]
    assert c["failed_first"] == "axis" and c["undecided_before"] == []
    assert c["conditions"]["pole"]["status"] == "PASS" and c["conditions"]["pole"]["deg_Q"] == 0
    assert c["conditions"]["axis"]["lead"] == ["-1/4", "-1/4"] and c["conditions"]["axis"]["lead_index"] == 2
    # A pole in the left half plane: irk REFUTED POLE; the box decider has no pole refutation: UNKNOWN.
    A, b, p = NEGPOLE
    assert irk.a_stable(A, b)["code"] == "POLE"
    v = at_root(A, b, p, "A")
    assert v["verdict"] == UNKNOWN and v["reason"].startswith("pole")


def test_l_claim_on_a_table_with_nonzero_r_inf():
    # SDIRK b = (1/2, 1/2), g = 1/4: P = 1 + z/2 + z^2/16, Q = (1 - z/4)^2: R(inf) = 1. irk REFUTED R_INF.
    A, b, p = CR14
    assert irk.l_stable(A, b)["code"] == "R_INF"
    v = at_root(A, b, p, "L")
    assert v["verdict"] == UNKNOWN and v["reason"].startswith("r_inf")
    w = irk_box.refute_over_box(exact(A), exact(b), "L")
    assert w["verdict"] == REFUTED and w["code"] == "R_INF"
    # pole PASS; the axis lead (E == 0 here) is not < 0, so it is UNKNOWN and listed before r_inf
    assert w["certificate"]["undecided_before"] == ["axis"]
    assert w["certificate"]["conditions"]["r_inf"]["p_s"] == ["1/16", "1/16"]


def test_every_kept_coefficient_exactly_zero_passes():
    # CR14 order 2: k = 2, the only kept coefficient e_2 is exactly 0 over the degenerate box: E == 0 at x*,
    # PASS like Q2 (irk: A-stable, F == 0). A departure from the design note's (a) "one > 0"; see the module.
    A, b, p = CR14
    assert irk.a_stable(A, b)["verdict"] == VERIFIED
    v = at_root(A, b, p, "A")
    assert v["verdict"] == VERIFIED
    assert v["certificate"]["conditions"]["axis"]["method"] == "kept_exact_zero"


# ---------------------------------------------------------------- the irrational SDIRK2 in a tiny box

# g = 1 - 1/sqrt 2 = 0.29289321881345247..., 1 - g = 1/sqrt 2 = 0.70710678118654752...
G_BOX = (Fr("0.2928932188134524"), Fr("0.2928932188134525"))
H_BOX = (Fr("0.7071067811865475"), Fr("0.7071067811865476"))


def test_the_sdirk2_boxes_contain_the_exact_entries():
    # g in (lo, hi) iff (1 - hi)^2 < 1/2 < (1 - lo)^2 (1 - g > 0); 1/sqrt 2 in (lo, hi) iff lo^2 < 1/2 < hi^2
    assert (1 - G_BOX[1]) ** 2 < Fr(1, 2) < (1 - G_BOX[0]) ** 2
    assert H_BOX[0] ** 2 < Fr(1, 2) < H_BOX[1] ** 2


@pytest.mark.parametrize("kind", ["A", "L"])
def test_irrational_sdirk2_passes_the_axis_by_its_kept_coefficient(kind):
    # x*: A = [[g, 0], [1 - g, g]], b = (1 - g, g), order 2 (and det(A - 1 b^T) = 0: stiffly accurate). Over the
    # box: e_1 is dropped (2 * 1 <= 2); kept e_2 = q_2^2 - p_2^2 with q_2 = a11 a22, p_2 = 0 at x*:
    # g^4 = (3/2 - sqrt 2)^2 = 17/4 - 3 sqrt 2 = 0.0073593129. Routh column of Q(-z) = 1 + 2g z + g^2 z^2 > 0.
    A = [[G_BOX, (Fr(0), Fr(0))], [H_BOX, G_BOX]]
    b = [H_BOX, G_BOX]
    rows = ["t", "[t]"] + ([irk_box.R_INF_ROW] if kind == "L" else [])
    v = irk_box.stable_at_order_root(A, b, 2, kind, order_route="krawczyk", order_conditions=rows)
    assert v["verdict"] == VERIFIED, v["reason"]
    axis = v["certificate"]["conditions"]["axis"]
    assert axis["method"] == "coefficient_signs" and axis["k"] == 2 and axis["dropped"] == [0, 1]
    (g2,) = axis["g"]
    assert Fr("0.0073593128") < Fr(g2[0]) <= Fr(g2[1]) < Fr("0.0073593130")
    # the dropped e_1 is not 0 over the box (only at x*): its enclosure straddles 0
    e1 = v["certificate"]["E"][1]
    assert Fr(e1[0]) < 0 < Fr(e1[1])
    if kind == "L":
        assert v["certificate"]["conditions"]["r_inf"]["status"] == "PASS"


def test_l_without_the_r_inf_row_is_unknown():
    A = [[G_BOX, (Fr(0), Fr(0))], [H_BOX, G_BOX]]
    v = irk_box.stable_at_order_root(A, [H_BOX, G_BOX], 2, "L", order_route="krawczyk",
                                     order_conditions=["t", "[t]"])
    assert v["verdict"] == UNKNOWN and "R(inf) = 0" in v["reason"]


# ---------------------------------------------------------------- Bernstein, and the cases that must stay UNKNOWN

def test_bernstein_needed_case_passes_with_two_pieces():
    A, b, p = BERN
    assert irk.a_stable(A, b)["verdict"] == VERIFIED
    v = at_root(A, b, p, "A")
    assert v["verdict"] == VERIFIED, v["reason"]
    axis = v["certificate"]["conditions"]["axis"]
    assert axis["g"] == [["15/2", "15/2"], ["-95/16", "-95/16"], ["275/64", "275/64"]]
    assert axis["method"] == "bernstein" and axis["T_cauchy"] == "151/55" and axis["T"] == "3"
    assert axis["pieces"] == [["0", "3/2", "195/64"], ["3/2", "3", "2115/256"]]


def test_bernstein_case_over_a_small_box():
    # every entry +-10^-6 (the exact table, order 1, is in the box); our enclosures and the re-check's differ but
    # both decide G > 0
    A, b, p = BERN
    h = Fr(1, 10 ** 6)
    v = irk_box.stable_at_order_root(around(A, h), around(b, h), p, "A", order_route="krawczyk",
                                     order_conditions=["t"])
    assert v["verdict"] == VERIFIED, v["reason"]
    assert v["certificate"]["conditions"]["axis"]["method"] == "bernstein"


def test_not_a_stable_table_ends_unknown_at_the_root():
    A, b, p = NEG
    assert irk.a_stable(A, b)["code"] == "AXIS"
    v = at_root(A, b, p, "A")
    assert v["verdict"] == UNKNOWN and "G(t) < 0" in v["reason"]
    # no box-wide axis refutation: the lead e_3 = 11/729 > 0
    assert irk_box.refute_over_box(exact(A), exact(b), "A")["verdict"] == UNKNOWN


def test_a_double_root_exhausts_the_bernstein_pieces():
    # G = (t - 1)^2: G(1) = 0, so no piece holding t = 1 has every coefficient > 0 and no end value is < 0
    r = irk_box.g_positive([(Fr(1), Fr(1)), (Fr(-2), Fr(-2)), (Fr(1), Fr(1))])
    assert r["status"] == UNKNOWN and r["code"] == "LIMIT" and "256" in r["reason"]
    # (t - 1)^2 + 1/1000 passes after some bisection
    r = irk_box.g_positive([(Fr(1001, 1000), Fr(1001, 1000)), (Fr(-2), Fr(-2)), (Fr(1), Fr(1))])
    assert r["status"] == "PASS" and r["method"] == "bernstein" and len(r["pieces"]) > 2


# ---------------------------------------------------------------- nothing kept (Q2)

@pytest.mark.parametrize("box", ["exact", "tiny"])
def test_implicit_midpoint_nothing_kept_is_a_proved_axis_pass(box):
    # s = 1, p = 2: k = 2 > s. Pole: Q = 1 - a z, Q(-z) = 1 + a z: Routh column a, 1 > 0.
    A, b, p = IM
    if box == "exact":
        v = at_root(A, b, p, "A")
    else:
        h = Fr(5, 10 ** 17)
        v = irk_box.stable_at_order_root(around(A, h), around(b, h), p, "A", order_route="krawczyk",
                                         order_conditions=["t", "[t]"])
    assert v["verdict"] == VERIFIED, v["reason"]
    c = v["certificate"]["conditions"]
    assert c["axis"]["method"] == "nothing_kept" and c["axis"]["k"] == 2
    assert "lemma" in c["axis"]["why"] and "x* only" in c["axis"]["why"]
    assert c["pole"]["status"] == "PASS" and len(c["pole"]["first_column"]) == 2


# ---------------------------------------------------------------- box-wide refutation (Q4)

def test_box_wide_axis_refutation_over_a_wide_box():
    # SDIRK b = (1/2, 1/2) family at g = 1/5 (e_2 = 2 (2/5 - 1/2)(1/5 - 1/2)^2 = -9/500 < 0), every entry +-10^-3:
    # e_2 = q_2^2 - p_2^2 stays < 0 over the whole box, so every table in it has |R(iy)| > 1 for large y.
    A = [["1/5", "0"], ["3/5", "1/5"]]
    b = ["1/2", "1/2"]
    assert irk.a_stable(A, b)["code"] == "AXIS"
    h = Fr(1, 1000)
    w = irk_box.refute_over_box(around(A, h), around(b, h), "A")
    assert w["verdict"] == REFUTED and w["code"] == "AXIS", w["reason"]
    c = w["certificate"]
    assert c["failed_first"] == "axis" and c["conditions"]["pole"]["status"] == "PASS"
    lead = c["conditions"]["axis"]["lead"]
    assert Fr(lead[0]) < Fr(-9, 500) < Fr(lead[1]) < 0


def test_box_wide_needs_no_order_and_does_not_verify():
    A, b, _ = R2
    w = irk_box.refute_over_box(exact(A), exact(b), "L")
    assert w["verdict"] == UNKNOWN


# ---------------------------------------------------------------- refusals and preconditions

def test_refusals():
    A, b, p = R2
    bad = exact(A)
    bad[0][0] = (0.4166666666666667, 0.4166666666666667)
    v = irk_box.stable_at_order_root(bad, exact(b), p, "A", order_route="krawczyk", order_conditions=["t"])
    assert v["verdict"] == UNKNOWN and v["code"] == "FLOAT_ENTRY" and "binary float" in v["reason"]
    five = [[(Fr(1, 2), Fr(1, 2)) if i == j else (Fr(0), Fr(0)) for j in range(5)] for i in range(5)]
    v = irk_box.refute_over_box(five, [(Fr(1, 5), Fr(1, 5))] * 5, "A")
    assert v["verdict"] == UNKNOWN and "4" in v["reason"]
    v = irk_box.stable_at_order_root(exact(A), exact(b), p, "A", order_route="witness")
    assert v["code"] == "PRECONDITION"
    v = irk_box.stable_at_order_root(exact(A), exact(b), p, "A", order_route="krawczyk",
                                     order_conditions=["t", "[t]"])
    assert v["code"] == "PRECONDITION" and "[[t]]" in v["reason"]
    v = irk_box.stable_at_order_root(exact(A), exact(b), 4, "A", order_route="exact")
    assert v["code"] == "PRECONDITION"         # Radau IIA 2 does not have order 4
    v = irk_box.stable_at_order_root(around(A, Fr(1, 10 ** 9)), around(b, Fr(1, 10 ** 9)), p, "A",
                                     order_route="exact")
    assert v["code"] == "PRECONDITION"
    assert irk_box.refute_over_box(exact(A), exact(b), "B")["code"] == "BAD_KIND"


# ---------------------------------------------------------------- the re-check

def _forged(v, edit):
    w = copy.deepcopy(v)
    edit(w)
    return irk_box_recheck.recheck(w)


def _set(path, value):
    def edit(w):
        d = w
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
    return edit


def test_recheck_accepts_the_genuine_certificates():
    for A, b, p in (BE, R2, SD13, BERN, IM):
        v = at_root(A, b, p, "A")
        assert irk_box_recheck.recheck(v) == (True, "ok")
    A, b, _ = HEUN
    assert irk_box_recheck.recheck(irk_box.refute_over_box(exact(A), exact(b), "A")) == (True, "ok")


@pytest.mark.parametrize("path,value", [
    (("certificate", "conditions", "axis", "T"), "2"),                  # below the Cauchy bound 151/55
    (("certificate", "conditions", "axis", "T"), "10/3"),               # not a dyadic
    (("certificate", "conditions", "axis", "pieces"), [["0", "3", "1"]]),          # one piece: b1 = -45/32 < 0
    (("certificate", "conditions", "axis", "pieces"), [["0", "3/2", "195/64"]]),   # does not reach T
    (("certificate", "conditions", "axis", "pieces"),
     [["0", "3/2", "-1"], ["3/2", "3", "2115/256"]]),                   # a listed minimum <= 0
    (("certificate", "conditions", "axis", "k"), 2),
    (("certificate", "conditions", "axis", "method"), "nothing_kept"),
    (("certificate", "conditions", "axis", "method"), "coefficient_signs"),
    (("certificate", "Q", 1), ["5", "6"]),
    (("certificate", "E", 2), ["1", "1"]),
    (("certificate", "p"), 2),
    (("certificate", "precondition", "route"), "witness"),
    (("certificate", "conditions", "pole", "status"), "UNKNOWN"),
    (("certificate", "conditions", "pole", "routh", 2, 0), ["1", "1"]),
    (("verdict",), REFUTED),
    (("claim",), "l_stable"),
    (("certificate", "failed_first"), "axis"),
])
def test_recheck_rejects_forged_at_root_certificates(path, value):
    A, b, p = BERN
    v = at_root(A, b, p, "A")
    assert v["verdict"] == VERIFIED
    ok, why = _forged(v, _set(path, value))
    assert not ok, why


def test_recheck_rejects_forged_krawczyk_preconditions():
    A = [[G_BOX, (Fr(0), Fr(0))], [H_BOX, G_BOX]]
    v = irk_box.stable_at_order_root(A, [H_BOX, G_BOX], 2, "L", order_route="krawczyk",
                                     order_conditions=["t", "[t]", irk_box.R_INF_ROW])
    assert v["verdict"] == VERIFIED
    assert not _forged(v, _set(("certificate", "precondition", "conditions"), ["t", "[t]"]))[0]   # no R(inf) row
    assert not _forged(v, _set(("certificate", "precondition", "conditions"), ["t", irk_box.R_INF_ROW]))[0]
    assert not _forged(v, _set(("certificate", "precondition", "route"), "exact"))[0]    # entries not degenerate
    assert not _forged(v, _set(("certificate", "conditions", "axis", "dropped"), [0]))[0]


@pytest.mark.parametrize("path,value", [
    (("certificate", "failed_first"), "pole"),
    (("certificate", "undecided_before"), ["pole"]),
    (("code",), "R_INF"),
    (("verdict",), VERIFIED),
    (("certificate", "conditions", "axis", "status"), "UNKNOWN"),
    (("certificate", "conditions", "pole", "status"), "UNKNOWN"),
    (("certificate", "P", 2), ["0", "0"]),
])
def test_recheck_rejects_forged_box_wide_certificates(path, value):
    A, b, _ = HEUN
    w = irk_box.refute_over_box(exact(A), exact(b), "A")
    assert w["verdict"] == REFUTED
    ok, why = _forged(w, _set(path, value))
    assert not ok, why


def test_the_recheck_shares_no_code_and_no_float_on_the_decision_path():
    src = inspect.getsource(irk_box_recheck)
    assert "irk_box" not in src.split('"""', 2)[2]          # outside its docstring
    assert "import irk\n" not in src and "from . import irk" not in src
    for mod in (irk_box, irk_box_recheck):
        code = inspect.getsource(mod)
        for word in ("float(", "math.sqrt", "numpy", "mpmath", "decimal"):
            assert word not in code, (mod.__name__, word)
