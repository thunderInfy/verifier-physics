"""rk_box.stable(method, p, kind): A- and L-stability of a method in a printed box (the stability entry point of the
implicit box checker; module docstring of physverify/rk_box.py, STABILITY). Own tables only, none of the registered
ladder's printed tables: each test is a unit test of this function, not a ladder claim.

The two-box rule is checked on every verdict: a REFUTED rests on enclosures over the PRINTED box (the half-ulp
entry boxes, structural zeros exact) and says so ("box": "printed"); a route-(ii) PASS rests on X x {fixed}
("box": "krawczyk_X"), X inside the printed box; a route-(i) PASS on the witness table ("box": "witness")."""
import copy
from fractions import Fraction as F

import pytest

from physverify import rk_box as R
from physverify import rk_box_recheck as RC


def _bt(A, b):
    return {"butcher": {"A": A, "b": b}}


def _half(x: str):
    v, h = R.entry(x)
    return [v - h, v + h]


# implicit midpoint at 2 places; R(inf) = -1 at the midpoint rule
IM2 = _bt([["0.50"]], ["1.00"])
# 2-stage Radau IIA at 8 places (A-stable, L-stable, order 3)
R2_8 = _bt([["0.41666667", "-0.08333333"], ["0.75000000", "0.25000000"]], ["0.75000000", "0.25000000"])
# a 2-stage SDIRK form with g = 1/5, A = [[g, 0], [1 - 2g, g]], b = (1/2, 1/2), at 3 places: order 2, and the t^2
# coefficient of E, g^4 - (1/2 - 2g + g^2)^2 = 1/625 - 49/2500 = -0.018 at the exact table, stays < 0 over the box
SD5 = _bt([["0.200", "0"], ["0.600", "0.200"]], ["0.500", "0.500"])
# trapezoid: first row structurally zero, so det A = 0 for every table of the form
TRAP = _bt([["0", "0"], ["0.5", "0.5"]], ["0.5", "0.5"])
# A exact with eigenvalues -1 and 1 (Q = 1 - z^2: a pole at z = -1, in the left half-plane), b boxed. Order 1 at the
# witness b = (1/2, 1/2). The t^2 coefficient of E is q_2^2 - p_2^2 = 1 - (b2 - b1 - 1)^2: 0 at the witness, and
# its enclosure over the box holds 0, so no box-wide refutation; the pole fails at the witness only
POLE = _bt([["-1", "0"], ["0", "1"]], ["0.5", "0.5"])
# Heun's 2-stage explicit method at 3 places
HEUN = _bt([["0", "0"], ["1.000", "0"]], ["0.500", "0.500"])


def _printed_table(m):
    """A and b as [lo, hi] over the printed box, by hand: structural zeros on or above the diagonal exact."""
    A, b = m["butcher"]["A"], m["butcher"]["b"]
    s = len(b)
    At = [[[F(0), F(0)] if j >= i and R.entry(A[i][j])[0] == 0 else _half(A[i][j]) for j in range(s)]
          for i in range(s)]
    return At, [_half(x) for x in b]


def _frac(t):
    return [[[F(x[0]), F(x[1])] for x in row] for row in t["A"]], [[F(x[0]), F(x[1])] for x in t["b"]]


def _ok(r):
    if r["verdict"] in (R.VERIFIED, R.REFUTED):
        ok, why = RC.recheck_stable(r)
        assert ok, why
    return r


# ---------------------------------------------------------------- REFUTED: the printed box

def test_box_wide_axis_refutation_records_the_printed_box():
    r = _ok(R.stable(SD5, 2, "A"))
    c = r["certificate"]
    assert r["verdict"] == R.REFUTED and r["route"] == "box_wide" and c["box"] == "printed"
    st = c["stability"]["certificate"]
    assert st["failed_first"] == "axis" and st["kind"] == "box_wide"
    # the enclosures rest on the printed half-ulp boxes, the structural zero A[1][2] exact
    assert _frac(st) == _printed_table(SD5)
    assert _frac(st)[0][0][1] == [F(0), F(0)]
    assert "order" not in c                                     # no order needed (Q4)
    assert r["text"].startswith("REFUTED: no method in the box is A-stable (axis: the leading coefficient of E ")
    assert r["text"].endswith("box per entry: +-5e-4 on A[1][1], A[2][1], A[2][2], b[1], b[2]; every other entry "
                              "exact)")
    # an explicit table: Q = 1, so E's lead is -p_s^2 < 0 over the box (A- and L-claims alike)
    for kind in ("A", "L"):
        r = _ok(R.stable(HEUN, 2, kind))
        assert r["verdict"] == R.REFUTED and r["certificate"]["box"] == "printed"
        assert r["certificate"]["stability"]["certificate"]["failed_first"] == "axis"


def test_box_wide_r_inf_refutation_without_an_order():
    # Q9 exception (Q10): p_1 = b - a and q_1 = -a both exclude 0 over the box, so R(inf) != 0 for every method
    r = _ok(R.stable(IM2, None, "L"))
    c = r["certificate"]
    assert r["verdict"] == R.REFUTED and c["box"] == "printed" and c["route"] == "box_wide"
    st = c["stability"]["certificate"]
    assert st["failed_first"] == "r_inf" and _frac(st) == _printed_table(IM2)
    assert "order" not in c and r["witness_search"] is None


def test_an_order_refutation_is_over_the_printed_box():
    # Radau IIA has order 3, not 4: [[[t]]] is excluded over the box (rk_box.order); then no method in the box
    # has order 4 and is A-stable
    r = _ok(R.stable(R2_8, 4, "A"))
    c = r["certificate"]
    assert r["verdict"] == R.REFUTED and r["route"] == "order" and c["box"] == "printed"
    assert c["order"]["kind"] == "refuted" and c["order"]["condition"] == "[[[t]]]"
    assert c["order"]["box"] == c["printed_box"]
    assert {n: [F(a), F(b)] for n, (a, b) in c["printed_box"].items()} == {
        n: _half(x) for n, x in zip(["A[1][1]", "A[1][2]", "A[2][1]", "A[2][2]", "b[1]", "b[2]"],
                                    [y for row in R2_8["butcher"]["A"] for y in row] + R2_8["butcher"]["b"])}
    assert r["text"].startswith("REFUTED: no method in the box has order 4 and is A-stable (route order: condition "
                                "[[[t]]] of order 4 excluded over the box; box per entry: +-5e-9 on ")
    # it reads differently from a stability failure: the route is named, and no stability verdict is attached
    assert "route order:" in r["text"] and "stability" not in c
    # an all-exact table refuted by its order: the same route, named the same way
    r = _ok(R.stable(_bt([["5/12", "-1/12"], ["3/4", "1/4"]], ["3/4", "1/4"]), 4, "A"))
    assert r["verdict"] == R.REFUTED and r["route"] == "order" and r["text"].startswith(
        "REFUTED: this tableau does not have order 4 (route order: condition [[[t]]] fails), so it is not of order 4")


def test_an_order_refutation_is_rechecked_itself_not_by_its_label():
    # route "order": recheck_stable re-runs the order re-check on the refuted certificate, so a REFUTED whose order
    # refutation does not hold fails, whatever its labels say
    ref = _ok(R.stable(R2_8, 4, "A"))
    # a condition that holds in the box ([t,t], order 2: R2 is in the box)
    _fails(ref, lambda c: c["order"].update(condition="[t,t]", required="1/3"), "order certificate")
    # an enclosure that does not enclose the expression over the box
    _fails(ref, lambda c: c["order"].update(enclosure=["1/100", "1/99"]), "order certificate")
    # an order certificate for another order, or a VERIFIED order certificate under route "order"
    _fails(ref, lambda c: c["order"].update(p=3), "not about this input and order")
    ver = _ok(R.stable(R2_8, 3, "A"))
    _fails(ver, lambda c: c.update(route="order", box="printed", stability=None), "route order gives no VERIFIED")
    f = copy.deepcopy(ver)
    f["verdict"] = R.REFUTED
    f["certificate"].update(route="order", box="printed", stability=None)
    ok, why = RC.recheck_stable(f)
    assert not ok and "an order REFUTED needs a refuted certificate" in why, why
    # an order REFUTED made for the A claim does not stand for the L claim (its system lacks R(inf) = 0)
    _fails(ref, lambda c: c.update(claim_kind="L"), "R(inf) = 0 is in it exactly for L")


# ---------------------------------------------------------------- VERIFIED: route (ii) over X x {fixed}

@pytest.mark.parametrize("m,p,kind,method", [(R2_8, 3, "A", "coefficient_signs"), (R2_8, 3, "L", "coefficient_signs"),
                                             (IM2, 2, "A", "nothing_kept")])
def test_route_ii_pass_records_X_x_fixed_inside_the_printed_box(m, p, kind, method):
    r = _ok(R.stable(m, p, kind, witness=False))
    c = r["certificate"]
    assert r["verdict"] == R.VERIFIED and r["route"] == "krawczyk" and c["box"] == "krawczyk_X", r["text"]
    oc = c["order"]
    assert oc["method"] == "Krawczyk" and c["X"] == oc["subbox"]
    assert oc.get("extra") == ("r_inf_zero" if kind == "L" else None)
    st = c["stability"]["certificate"]
    assert st["kind"] == "at_order_root" and st["precondition"]["route"] == "krawczyk"
    assert st["conditions"]["axis"]["method"] == method
    if kind == "L":
        assert R.R_INF in st["precondition"]["conditions"]
    # the enclosures are over X x {fixed}: each entry is its X interval, its fixed value, or exact
    At, bt = _frac(st)
    pr = {n: [F(a), F(b)] for n, (a, b) in c["printed_box"].items()}
    s = len(bt)
    got = {**{f"A[{i + 1}][{j + 1}]": At[i][j] for i in range(s) for j in range(s)},
           **{f"b[{i + 1}]": bt[i] for i in range(s)}}
    for n, iv in pr.items():
        want = ([F(v) for v in oc["subbox"][n]] if n in oc["subbox"] else [F(oc["fixed"][n])] * 2)
        assert got[n] == want
        assert iv[0] <= want[0] <= want[1] <= iv[1]                  # X lies inside the printed box
        assert got[n] != iv                                         # and is not the printed box
    assert c["table"] == {"A": st["A"], "b": st["b"]}
    word = f"{kind}-stable"
    assert r["text"].startswith(f"VERIFIED: a method in the box has order {p} and is {word} (witness: a unique "
                                "exact root in the certificate's Krawczyk sub-box of ")


# ---------------------------------------------------------------- VERIFIED: route (i) at the exact witness

def test_route_i_decides_exactly_at_the_witness():
    r = _ok(R.stable(IM2, 2, "A"))
    assert r["verdict"] == R.VERIFIED and r["route"] == "exact_witness" and r["certificate"]["box"] == "witness"
    assert r["text"] == "VERIFIED: a method in the box has order 2 and is A-stable (witness: A[1][1] = 1/2, b[1] = 1)"
    assert r["certificate"]["stability"]["certificate"]["A"] == [[["1/2"]]]
    for kind in ("A", "L"):
        r = _ok(R.stable(R2_8, 3, kind))
        c = r["certificate"]
        assert r["verdict"] == R.VERIFIED and c["box"] == "witness" and r["witness_search"]["points_tried"] == 1
        assert c["stability"]["claim"] == R.KIND_CLAIM[kind]
        assert c["stability"]["certificate"]["A"] == [[["5/12"], ["-1/12"]], [["3/4"], ["1/4"]]]
        assert c["order"].get("extra") == ("r_inf_zero" if kind == "L" else None)
    # the trapezoid is A-stable at its witness (the structural zeros of row 1 are exact)
    r = _ok(R.stable(TRAP, 2, "A"))
    assert r["verdict"] == R.VERIFIED and r["route"] == "exact_witness"


def test_an_all_exact_table_is_decided_as_itself():
    r = _ok(R.stable(_bt([["5/12", "-1/12"], ["3/4", "1/4"]], ["3/4", "1/4"]), 3, "L"))
    assert r["text"] == "VERIFIED: this tableau has order 3 and is L-stable" and r["certificate"]["box"] == "printed"
    # the box is a point: a failure is about the only method in it, so it is a REFUTED (here box-wide: E = -t)
    r = _ok(R.stable(_bt([["-1", "0"], ["0", "1"]], ["1/2", "1/2"]), 1, "A"))
    assert r["verdict"] == R.REFUTED and r["text"].startswith("REFUTED: this tableau is not A-stable (axis: ")


# ---------------------------------------------------------------- UNKNOWN and refusals

def test_q9_no_order_and_no_box_wide_refutation_is_refused():
    r = R.stable(R2_8, None, "A")
    assert r["verdict"] == R.UNKNOWN and r["route"] is None
    assert r["reason"].startswith("refused: an A-stable claim needs an order p (Q9")
    assert "order" not in r["certificate"] and r["certificate"]["box_wide"]["verdict"] == R.UNKNOWN


def test_q3_a_failure_at_the_witness_or_at_x_star_is_unknown():
    r = R.stable(POLE, 1, "A")
    assert r["verdict"] == R.UNKNOWN and r["route"] == "exact_witness"
    assert r["certificate"]["stability"]["verdict"] == R.REFUTED         # irk.a_stable at the witness
    assert "never REFUTED (Q3)" in r["reason"] and r["certificate"]["box_wide"]["verdict"] == R.UNKNOWN
    r = R.stable(POLE, 1, "A", witness=False)
    assert r["verdict"] == R.UNKNOWN and r["route"] == "krawczyk" and "never REFUTED (Q3)" in r["reason"]


def test_l_with_det_a_zero_is_unknown():
    r = R.stable(TRAP, 2, "L")
    assert r["verdict"] == R.UNKNOWN and "det A is 0 for every table of this form" in r["reason"]
    assert r["certificate"]["box_wide"]["verdict"] == R.UNKNOWN          # q_2 = det A is exactly 0: no Q10


def test_refusals():
    with pytest.raises(R.Unsupported, match="binary float"):
        R.stable(_bt([[0.5]], ["1.00"]), 2, "A")
    with pytest.raises(R.Unsupported, match="binary float"):
        R.stable(_bt([["0.50"]], [1.0]), None, "L")
    with pytest.raises(R.Unsupported, match="Butcher table"):
        R.stable({"shu_osher": {"alpha": [["1"]], "beta": [["1"]]}}, 1, "A")
    with pytest.raises(R.Unsupported, match="kind"):
        R.stable(IM2, 2, "B")
    with pytest.raises(R.Unsupported, match="order"):
        R.stable(IM2, 6, "A")


# ---------------------------------------------------------------- forged certificates

def _fails(r, mutate, why):
    f = copy.deepcopy(r)
    mutate(f["certificate"])
    ok, msg = RC.recheck_stable(f)
    assert not ok and why in msg, msg


def test_forged_box_labels_and_boxes_fail_the_recheck():
    ref = _ok(R.stable(SD5, 2, "A"))
    _fails(ref, lambda c: c.update(box="krawczyk_X"), "box label")
    _fails(ref, lambda c: c.update(box="witness"), "box label")

    # a refutation over a sub-box alone: shrink A[1][1]'s enclosure inside the printed box
    def shrink(c):
        c["stability"]["certificate"]["A"][0][0] = ["1/5", "1/5"]
    _fails(ref, shrink, "not over the printed box")

    ii = _ok(R.stable(R2_8, 3, "A", witness=False))
    _fails(ii, lambda c: c.update(box="printed"), "box label")

    # a PASS claimed with enclosures over the printed box under the krawczyk_X label
    def printed(c):
        At, bt = _printed_table(R2_8)
        c["stability"]["certificate"]["A"] = [[[str(x[0]), str(x[1])] for x in row] for row in At]
        c["stability"]["certificate"]["b"] = [[str(x[0]), str(x[1])] for x in bt]
    _fails(ii, printed, "not over X x {fixed}")

    # X widened past the printed box, everywhere it is listed
    n = ii["certificate"]["order"]["free"][0]
    lo = F(ii["certificate"]["printed_box"][n][0]) - F(1, 10 ** 6)

    def widen(c):
        for box in (c["order"]["subbox"], c["X"]):
            box[n] = [str(lo), box[n][1]]
        i, j = (int(n[2]) - 1, int(n[5]) - 1) if n[0] == "A" else (None, int(n[2]) - 1)
        tgt = c["stability"]["certificate"]["A"][i] if i is not None else c["stability"]["certificate"]["b"]
        tgt[j] = [str(lo), tgt[j][1]]
    _fails(ii, widen, "not inside")
    f = copy.deepcopy(ii)
    widen(f["certificate"])
    assert not RC.recheck_stable(f)[0]
    assert not RC.recheck(f["certificate"]["order"])[0]                  # the order re-check fails as well

    wit = _ok(R.stable(R2_8, 3, "L"))
    _fails(wit, lambda c: c.update(box="printed"), "box label")
    # the stability decided at another table than the witness
    _fails(wit, lambda c: c["stability"]["certificate"]["A"][0].__setitem__(0, ["2/5"]), "not about the witness")
    # the claim kind swapped: the stability verdict is about the other property
    _fails(wit, lambda c: c.update(claim_kind="A"), "not the claim's verdict")


def test_route_i_witness_must_lie_in_the_printed_box_and_is_decided_by_the_recheck():
    # ruling (a): a route (i) PASS is an existence claim decided at one exact table; the re-check confirms that
    # table lies in the printed box and decides the property there itself
    wit = _ok(R.stable(R2_8, 3, "A"))
    assert wit["certificate"]["box"] == "witness" and wit["route"] == "exact_witness"

    # the witness moved outside the printed box, consistently everywhere it is written (order witness, its
    # table, the stability table): b[2] = 1/4 + 1/10^6 is outside [0.249999995, 0.250000005]
    def outside(c):
        c["order"]["witness"]["b[2]"] = "250001/1000000"
        c["order"]["table_at_witness"]["b"][1] = "250001/1000000"
        c["stability"]["certificate"]["b"][1] = ["250001/1000000"]
    _fails(wit, outside, "outside its box")

    # a stability verdict forged at the witness: POLE fails the pole test at its witness (UNKNOWN, Q3); claim it
    # VERIFIED by flipping the verdict and every status, and the re-check, which decides it again, refuses
    r = R.stable(POLE, 1, "A")
    assert r["verdict"] == R.UNKNOWN and r["certificate"]["box"] == "witness"
    f = copy.deepcopy(r)
    f["verdict"] = R.VERIFIED
    st = f["certificate"]["stability"]
    st.update(verdict=R.VERIFIED, code=None, reason=None)
    for cond in st["certificate"]["conditions"].values():
        cond["status"] = "PASS"
    st["certificate"]["failed_first"] = None
    ok, why = RC.recheck_stable(f)
    assert not ok and "Routh array against its status" in why, why       # irk_recheck re-derives the pole test
