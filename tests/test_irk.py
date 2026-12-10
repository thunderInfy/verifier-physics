"""physverify/irk.py and irk_recheck.py: field arithmetic, Sturm and Routh-Hurwitz, order of full tables,
stability function, A- and L-stability, IMEX coloured trees, refusals, re-check.

Pre-registration discipline (IMEX stage 1): no implicit or IMEX method from the literature (nor a perturbation of
one) is run here. Implicit tables below are hand-made toys with arbitrary rational entries; the explicit tables are
the ones the repo already uses (forward Euler, explicit midpoint, Heun, SSPRK(3,3), RK4, Dormand-Prince)."""

import copy
import random
from fractions import Fraction as Fr

import numpy as np
import pytest

from physverify import irk, irk_imex, irk_recheck, recheck_algebra
from physverify import rk_box as R
from physverify import rk_round2 as K

S2 = {"m": ["-2", "0", "1"], "interval": ["1", "2"]}                      # sqrt 2
C2 = {"m": ["-2", "0", "0", "1"], "interval": ["1", "2"]}                 # cube root of 2
Q4 = {"m": ["1", "0", "-10", "0", "1"], "interval": ["3", "7/2"]}         # sqrt 2 + sqrt 3
ALPHA = {"S2": 2 ** 0.5, "C2": 2 ** (1 / 3), "Q4": 2 ** 0.5 + 3 ** 0.5}
FIELDS = {"S2": S2, "C2": C2, "Q4": Q4}

EXPLICIT = {
    "euler": ([["0"]], ["1"]),
    "midpoint": ([["0", "0"], ["1/2", "0"]], ["0", "1"]),
    "heun": ([["0", "0"], ["1", "0"]], ["1/2", "1/2"]),
    "ssprk33": ([["0", "0", "0"], ["1", "0", "0"], ["1/4", "1/4", "0"]], ["1/6", "1/6", "2/3"]),
    "rk4": ([["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["0", "1/2", "0", "0"], ["0", "0", "1", "0"]],
            ["1/6", "1/3", "1/3", "1/6"]),
    "dp5": ([["0"] * 7, ["1/5"] + ["0"] * 6, ["3/40", "9/40"] + ["0"] * 5,
             ["44/45", "-56/15", "32/9"] + ["0"] * 4,
             ["19372/6561", "-25360/2187", "64448/6561", "-212/729"] + ["0"] * 3,
             ["9017/3168", "-355/33", "46732/5247", "49/176", "-5103/18656"] + ["0"] * 2,
             ["35/384", "0", "500/1113", "125/192", "-2187/6784", "11/84", "0"]],
            ["35/384", "0", "500/1113", "125/192", "-2187/6784", "11/84", "0"]),
}

# hand-made implicit toys (arbitrary rationals; no method from the literature)
TOYS = {
    "diag": ([["3/2", "0"], ["-1/7", "2"]], ["2/5", "3/5"], None),
    "stiff": ([["3/2", "0"], ["-1/2", "2"]], ["-1/2", "2"], None),
    "full": ([["2/7", "-1/5"], ["3/4", "5/9"]], ["1/3", "2/3"], None),
    "neg": ([["-1/3", "0"], ["1/2", "1/4"]], ["1/2", "1/2"], None),
    "sqrt2": ([[["0", "1"], "0"], ["1/3", ["3", "-1"]]], [["1", "-1/2"], ["0", "1/2"]], S2),
    "three": ([["1", "1/5", "0"], ["-2/3", "3/2", "1/7"], ["1/4", "1/3", "2"]], ["1/6", "1/2", "1/3"], None),
}

SEEN = []      # every verdict made here, for the re-check test


def keep(v):
    SEEN.append(copy.deepcopy(v))
    assert v["code"] != "RECHECK_FAILED", v["reason"]
    return v


def fval(x, alpha):
    """Float value of a field element (list of coordinate strings) at alpha."""
    if not isinstance(x, list):
        x = [x]
    return sum(float(Fr(c)) * alpha ** k for k, c in enumerate(x))


# ---------------------------------------------------------------- field arithmetic

@pytest.mark.parametrize("name", ["S2", "C2", "Q4"])
def test_field_inverse_product_sign(name):
    F = irk.make_field(FIELDS[name]["m"], FIELDS[name]["interval"])
    rng = random.Random(7)
    for _ in range(30):
        a = tuple(Fr(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(F.d))
        b = tuple(Fr(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(F.d))
        if F.is_zero(a):
            continue
        assert F.mul(a, F.inv(a)) == F.one()
        assert F.mul(a, b) == F.mul(b, a)
        assert F.sub(F.mul(F.add(a, b), a), F.add(F.mul(a, a), F.mul(b, a))) == F.zero()
        val = fval([str(x) for x in a], ALPHA[name])
        if abs(val) > 1e-9:
            assert F.sign(a) == (1 if val > 0 else -1)
    # alpha^d reduces by m: alpha * alpha^(d-1) = -sum m_k alpha^k
    x = (Fr(0), Fr(1)) + (Fr(0),) * (F.d - 2)
    p = F.one()
    for _ in range(F.d):
        p = F.mul(p, x)
    assert p == tuple(-Fr(c) for c in FIELDS[name]["m"][:-1])
    assert F.sign(F.zero()) == 0 and F.is_zero(F.sub(a, a))


def test_sign_near_root():
    F = irk.make_field(S2["m"], S2["interval"])
    assert F.sign((Fr(-141421, 100000), Fr(1))) == 1     # sqrt2 - 1.41421 > 0
    assert F.sign((Fr(-141422, 100000), Fr(1))) == -1
    assert F.sign((Fr(-1414213562373095, 10 ** 15), Fr(1))) == 1


def test_field_refusals():
    assert keep(irk.field_check(S2["m"], S2["interval"]))["verdict"] == "VERIFIED"
    assert keep(irk.field_check(Q4["m"], Q4["interval"]))["verdict"] == "VERIFIED"
    cases = {
        ("-4", "0", "1"): ("FIELD_REDUCIBLE", ["1", "3"]),             # (x - 2)(x + 2)
        ("4", "0", "0", "0", "1"): ("FIELD_REDUCIBLE", ["-2", "0"]),   # (x^2 + 2x + 2)(x^2 - 2x + 2)
        ("6", "0", "-5", "0", "1"): ("FIELD_REDUCIBLE", ["1", "3/2"]),  # (x^2 - 2)(x^2 - 3)
        ("1/4", "0", "-1", "0", "1"): ("FIELD_REDUCIBLE", ["0", "1"]),  # (x^2 - 1/2)^2, rational coefficients
        ("1", "0", "0", "0", "0", "1"): ("FIELD_DEGREE", ["-2", "0"]),
        ("-2", "0", "2"): ("FIELD_NOT_MONIC", ["1", "2"]),
        ("-2", "0", "1"): ("FIELD_INTERVAL", ["-2", "2"]),              # two roots
    }
    for m, (code, iv) in cases.items():
        v = irk.field_check(list(m), iv)
        assert v["verdict"] == "UNKNOWN" and v["code"] == code, (m, v)
    # an irreducible quartic with no quadratic factor but many divisor candidates
    assert irk.field_check(["-6", "0", "0", "0", "1"], ["1", "2"])["verdict"] == "VERIFIED"


# ---------------------------------------------------------------- Sturm and Routh-Hurwitz

def qp(*cs):
    return irk._q([Fr(c) for c in cs])


def test_sturm_counts():
    QQ = irk.QQ
    p = irk.p_mul(QQ, irk.p_mul(QQ, qp(-1, 1), qp(-2, 1)), qp(-3, 1))     # (t-1)(t-2)(t-3)
    seq = irk.sturm(QQ, p)
    assert irk.p_count(QQ, seq, Fr(0), None) == 3
    assert irk.p_count(QQ, seq, Fr(0), Fr(5, 2)) == 2
    assert irk.p_count(QQ, seq, Fr(1), Fr(2)) == 1           # (1, 2]: the root 2 only
    assert irk.p_count(QQ, irk.sturm(QQ, qp(1, 0, 1)), Fr(-10), None) == 0


def test_nonneg_halfline():
    QQ = irk.QQ
    assert irk.nonneg_halfline(QQ, qp(1, -2, 1))[0]                 # (t-1)^2: touches 0
    ok, cert = irk.nonneg_halfline(QQ, qp(2, -3, 1))                # (t-1)(t-2)
    assert not ok and cert["roots_in_(0,inf)"] == 2 and [s for _, s in cert["samples"]] == [1, -1, 1]
    assert irk.nonneg_halfline(QQ, qp(1, 0, 1))[0]
    assert not irk.nonneg_halfline(QQ, qp(0, 1, -1))[0]             # t - t^2
    assert irk.nonneg_halfline(QQ, [])[0]


def test_routh_hurwitz_hand_made():
    QQ = irk.QQ

    def ok(*cs):
        Q = qp(*cs)
        r = irk.routh(QQ, Q)[0]
        assert r == irk_recheck._hurwitz_ok(recheck_algebra.QQ, Q)
        return r

    assert ok(1)                                                    # no roots
    assert ok(1, Fr(-5, 6), Fr(1, 6))                               # (1 - z/2)(1 - z/3): roots 2, 3
    assert ok(1, -1, Fr(1, 2))                                      # roots 1 +- i
    assert not ok(1, 1)                                             # root -1
    assert not ok(1, 0, 1)                                          # roots +-i: on the axis
    assert not ok(1, Fr(-1, 2), 1, Fr(-1, 2))                       # (1 + z^2)(1 - z/2): +-i and 2
    assert not ok(1, 0, -1)                                         # roots +-1
    assert ok(1, -1)                                                # root 1


# ---------------------------------------------------------------- order: explicit repo tables vs rk_box / rk_round2

@pytest.mark.parametrize("name", list(EXPLICIT))
def test_order_matches_rk_box_and_round2(name):
    A, b = EXPLICIT[name]
    s = len(b)
    rb = {p: R.order({"butcher": {"A": A, "b": b}}, p)["verdict"] for p in range(1, R.MAX_ORDER + 1)}
    r2 = K.verdicts([[K.intended(Fr(x)) for x in row] for row in A], [K.intended(Fr(x)) for x in b])
    r2 = {p: o["autonomous"]["label"] for p, o in r2["orders"].items()}
    ours = {p: keep(v)["verdict"] for p, v in irk.orders(A, b).items()}
    assert ours == rb == r2, (name, ours, rb, r2)
    assert s == len(A)


def test_order_refuted_names_first_tree():
    A, b = EXPLICIT["rk4"]
    v = keep(irk.order(A, b, 5))
    assert v["verdict"] == "REFUTED" and v["certificate"]["failing"] == "[[[[t]]]]"
    assert "-1/120" in v["reason"]
    assert irk.order(A, b, 6)["code"] == "LIMIT"


def test_order_full_matrix_toys():
    # order 1 iff sum b = 1; the full A enters at order 2: b.A.1 = 1/2
    for name, (A, b, f) in TOYS.items():
        v = keep(irk.order(A, b, 2, field=f))
        F = irk._field_of(f)
        AA, bb = irk._table(F, A, b)
        c = [irk._rowdot(F, r, [F.one()] * len(r)) for r in AA]
        want = F.eq(irk._rowdot(F, bb, c), F.c(Fr(1, 2))) and F.eq(irk._rowdot(F, bb, [F.one()] * len(bb)),
                                                                 F.one())
        assert (v["verdict"] == "VERIFIED") == want, name


# ---------------------------------------------------------------- stability

def test_rk4_stability_function_and_not_a_stable():
    A, b = EXPLICIT["rk4"]
    v = keep(irk.stability_function(A, b, claimed=(["1", "1", "1/2", "1/6", "1/24"], ["1"])))
    assert v["verdict"] == "VERIFIED"
    assert v["certificate"]["Q"] == [["1"]] and v["certificate"]["R_inf"] == "infinite"
    assert keep(irk.stability_function(A, b, claimed=(["1", "1", "1/2", "1/6", "1/25"], ["1"])))["verdict"] \
        == "REFUTED"
    a = keep(irk.a_stable(A, b))
    c = a["certificate"]
    # refuted by the E certificate (Q = 1 has no roots, so Routh-Hurwitz passes): F(t) = t^3/72 - t^4/576
    ax = c["conditions"]["axis"]
    assert a["verdict"] == "REFUTED" and c["conditions"]["pole"]["status"] == "PASS" and ax["status"] == "FAIL"
    assert a["code"] == "AXIS" and c["failed_first"] == "axis"
    assert ax["F"] == [["0"], ["0"], ["0"], ["1/72"], ["-1/576"]]
    t = Fr(next(t for t, s in ax["sturm"]["samples"] if s < 0))
    assert t > 8 and Fr(ax["witness_t"]) == t and "E(y) < 0" in a["reason"]
    assert keep(irk.l_stable(A, b))["verdict"] == "REFUTED"
    assert keep(irk.stiffly_accurate(A, b))["verdict"] == "REFUTED"


@pytest.mark.parametrize("name", list(TOYS))
def test_toy_stability_against_floats(name):
    A, b, f = TOYS[name]
    alpha = ALPHA["S2"] if f else 0.0
    An = np.array([[fval(x, alpha) for x in r] for r in A])
    bn = np.array([fval(x, alpha) for x in b])
    s = len(bn)
    I = np.eye(s)

    def R(z):
        return np.linalg.det(I - z * An + z * np.outer(np.ones(s), bn)) / np.linalg.det(I - z * An)

    a = keep(irk.a_stable(A, b, field=f))
    poles = np.linalg.eigvals(An)
    poles = [1 / x for x in poles if abs(x) > 1e-12]
    pole_ok = all(p.real > 1e-9 for p in poles)
    ys = np.concatenate([np.linspace(0, 10, 2001), np.logspace(1, 6, 500)])
    axis_ok = max(abs(R(1j * y)) for y in ys) <= 1 + 1e-9
    assert (a["verdict"] == "VERIFIED") == (pole_ok and axis_ok), (name, a["reason"])
    c = a["certificate"]
    # P(z), Q(z) against floats at a few points
    for z in (0.3, -1.7, 2.5 + 1j):
        P = sum(fval(x, alpha) * z ** k for k, x in enumerate(c["P"]))
        Q = sum(fval(x, alpha) * z ** k for k, x in enumerate(c["Q"]))
        assert abs(P / Q - R(z)) < 1e-9
    lv = keep(irk.l_stable(A, b, field=f))
    assert (lv["verdict"] == "VERIFIED") == (a["verdict"] == "VERIFIED" and c["deg_P"] < c["deg_Q"])
    keep(irk.stiffly_accurate(A, b, field=f))


def test_toy_verdicts():
    got = {n: irk.a_stable(A, b, field=f)["verdict"] for n, (A, b, f) in TOYS.items()}
    assert got == {"diag": "VERIFIED", "stiff": "VERIFIED", "full": "REFUTED", "neg": "REFUTED",
                   "sqrt2": "VERIFIED", "three": "VERIFIED"}
    st = irk.l_stable(*TOYS["stiff"][:2])
    assert st["verdict"] == "VERIFIED" and st["certificate"]["gcd"] == [["-1/2"], ["1"]]   # z - 1/2 cancelled
    assert irk.stiffly_accurate(*TOYS["stiff"][:2])["verdict"] == "VERIFIED"
    neg = irk.a_stable(*TOYS["neg"][:2])
    assert neg["certificate"]["conditions"]["pole"]["status"] == "FAIL" and "Routh-Hurwitz" in neg["reason"]


# hand-made toys for the naming rule (pole > axis > r_inf) and for a cancelled factor
ROT = ([["0", "1"], ["-1", "0"]], ["1/2", "1/2"])     # Q = 1 + z^2 (poles +-i), P = 1 + z + z^2: E = -y^2
CANCEL = ([["-1", "0"], ["0", "3"]], ["0", "1"])      # stage 1 unused: Q = (1 + z)(1 - 3z), P = (1 + z)(1 - 2z)


def test_naming_pole_first_axis_also_failed():
    for fn in (irk.a_stable, irk.l_stable):
        v = keep(fn(*ROT))
        c = v["certificate"]
        assert c["Q_reduced"] == [["1"], ["0"], ["1"]] and c["P_reduced"] == [["1"], ["1"], ["1"]]
        assert v["verdict"] == "REFUTED" and v["code"] == "POLE" and c["failed_first"] == "pole"
        st = {k: x["status"] for k, x in c["conditions"].items()}
        assert st == {"pole": "FAIL", "axis": "FAIL", "r_inf": "FAIL"}
        assert c["conditions"]["pole"]["first_column_signs"] == [1, 0]          # the zero pivot: roots on the axis
        assert c["conditions"]["axis"]["F"] == [["0"], ["-1"]] and c["conditions"]["axis"]["witness_t"]
        assert v["reason"].startswith("pole: ") and "also failing: axis" in v["reason"]
    assert c["graded"] == ["pole", "axis", "r_inf"] and c["conditions"]["r_inf"]["R_inf"] == ["1"]


def test_naming_axis_when_poles_fine():
    A, b = [["1/2", "0"], ["2", "1/3"]], ["1", "1"]          # poles 2 and 3; F(t) = 5t/3 - 7t^2/4
    v = keep(irk.a_stable(A, b))
    c = v["certificate"]
    assert v["verdict"] == "REFUTED" and v["code"] == "AXIS" and c["failed_first"] == "axis"
    assert c["conditions"]["pole"]["status"] == "PASS" and c["conditions"]["axis"]["status"] == "FAIL"
    w = Fr(c["conditions"]["axis"]["witness_t"])
    F = irk.QQ
    assert irk.p_sign_at(F, [F.read(x) for x in c["conditions"]["axis"]["F"]], w) < 0
    lv = keep(irk.l_stable(A, b))
    assert lv["code"] == "AXIS" and lv["certificate"]["failed_first"] == "axis"


def test_naming_r_inf_for_an_a_stable_toy():
    A, b, _ = TOYS["diag"]
    a = keep(irk.a_stable(A, b))
    assert a["verdict"] == "VERIFIED" and a["certificate"]["failed_first"] is None
    assert a["certificate"]["conditions"]["r_inf"]["status"] == "FAIL"           # reported, not graded here
    v = keep(irk.l_stable(A, b))
    c = v["certificate"]
    assert v["verdict"] == "REFUTED" and v["code"] == "R_INF" and c["failed_first"] == "r_inf"
    assert [c["conditions"][k]["status"] for k in ("pole", "axis", "r_inf")] == ["PASS", "PASS", "FAIL"]
    assert c["conditions"]["r_inf"]["deg_P"] == c["conditions"]["r_inf"]["deg_Q"] == 2
    assert c["conditions"]["r_inf"]["R_inf"] not in (["0"], "infinite") and v["reason"].startswith("r_inf: ")


def test_cancelled_factor_reported_not_graded():
    a, lv = keep(irk.a_stable(*CANCEL)), keep(irk.l_stable(*CANCEL))
    c = a["certificate"]
    assert c["Q"] == [["1"], ["-2"], ["-3"]] and c["Q_reduced"] == [["1"], ["-3"]]   # root z = -1 cancelled
    assert c["cancelled"]["gcd"] == [["1"], ["1"]] and c["cancelled"]["degree"] == 1
    assert "singular" in c["cancelled"]["roots_note"] and "never graded" in c["cancelled"]["roots_note"]
    assert a["verdict"] == "VERIFIED"                    # the root -1 of Q is not a pole of R = (1 - 2z)/(1 - 3z)
    assert lv["verdict"] == "REFUTED" and lv["code"] == "R_INF"                     # R(inf) = 2/3
    assert irk.a_stable(*TOYS["diag"][:2])["certificate"]["cancelled"] is None
    assert not irk_recheck.recheck(tamper(a, ["cancelled"], None))[0]
    assert not irk_recheck.recheck(tamper(irk.a_stable(*TOYS["diag"][:2]), ["cancelled"], c["cancelled"]))[0]


def test_undecided_condition_is_unknown_never_a_pass(monkeypatch):
    def refuse(*_):
        raise irk.Refused("LIMIT", "test: not decided")

    def refuse_ra(*_):
        raise recheck_algebra.Undecided("LIMIT", "test: not decided")
    # irk.py alone undecided on the axis: the re-check decides it (FAIL) on its own code, so the certificate's
    # UNKNOWN does not match and the verdict fails safe to UNKNOWN
    monkeypatch.setattr(irk, "nonneg_halfline", refuse)
    w = irk.l_stable(*ROT)
    assert w["verdict"] == "UNKNOWN" and w["code"] == "RECHECK_FAILED"
    # both undecided (the re-check's own test too): the naming rule on an UNKNOWN axis
    monkeypatch.setattr(recheck_algebra, "nonneg_halfline", refuse_ra)
    v = irk.l_stable(*ROT)                    # pole decided FAIL, axis UNKNOWN: still REFUTED, named pole
    assert v["verdict"] == "REFUTED" and v["code"] == "POLE" and v["certificate"]["undecided_before"] == []
    assert v["certificate"]["conditions"]["axis"] == {"status": "UNKNOWN", "code": "LIMIT",
                                                      "reason": "test: not decided"}
    u = irk.a_stable(*TOYS["diag"][:2])       # pole PASS, axis UNKNOWN: UNKNOWN
    assert u["verdict"] == "UNKNOWN" and u["code"] == "LIMIT" and u["certificate"]["failed_first"] is None
    # an UNKNOWN before the first failure is listed; the rule itself, on statuses
    assert irk.name_first({"pole": "UNKNOWN", "axis": "FAIL", "r_inf": "FAIL"}, ["pole", "axis", "r_inf"]) == \
        ("REFUTED", "axis", ["pole"])
    assert irk.name_first({"pole": "PASS", "axis": "PASS", "r_inf": "UNKNOWN"}, ["pole", "axis"]) == \
        ("VERIFIED", None, [])
    # a condition irk.py could not decide but the re-check can (Hurwitz instead of Routh): fails safe to UNKNOWN
    monkeypatch.undo()
    monkeypatch.setattr(irk, "routh", refuse)
    w = irk.a_stable(*ROT)
    assert w["verdict"] == "UNKNOWN" and w["code"] == "RECHECK_FAILED"


def test_recheck_rejects_a_later_named_condition():
    v = irk.l_stable(*ROT)
    assert irk_recheck.recheck(v) == (True, "ok")
    for later, code in (("axis", "AXIS"), ("r_inf", "R_INF")):
        w = tamper(v, ["failed_first"], later)
        w["code"] = code
        ok, why = irk_recheck.recheck(w)
        assert not ok and "the rule gives 'pole'" in why
        assert not irk_recheck.recheck({**v, "code": code})[0]           # the code alone changed
    a = irk.l_stable(*TOYS["diag"][:2])
    assert not irk_recheck.recheck(tamper(a, ["conditions", "r_inf", "status"], "PASS"))[0]
    assert not irk_recheck.recheck(tamper(a, ["conditions", "axis", "status"], "UNKNOWN"))[0]
    assert not irk_recheck.recheck(tamper(a, ["graded"], ["pole", "axis"]))[0]


def test_bareiss_matches_evaluation():
    F = irk.make_field(S2["m"], S2["interval"])
    A, b, _ = TOYS["sqrt2"]
    AA, bb = irk._table(F, A, b)
    K = recheck_algebra.field(S2["m"], S2["interval"])        # the re-check's own field: same coordinates
    assert irk._pq(F, AA, bb) == irk_recheck._pq(K, AA, bb)
    AA, bb = irk._table(irk.QQ, *TOYS["three"][:2])
    assert irk._pq(irk.QQ, AA, bb) == irk_recheck._pq(recheck_algebra.QQ, AA, bb)
    # a zero pivot forces a row swap
    AA, bb = irk._table(irk.QQ, [["0", "1"], ["1", "0"]], ["1/2", "1/2"])
    assert irk._pq(irk.QQ, AA, bb) == irk_recheck._pq(recheck_algebra.QQ, AA, bb)


# ---------------------------------------------------------------- IMEX

def test_coloured_tree_counts():
    counts = {}
    for _, n, _ in irk_imex.coloured_trees(5):
        counts[n] = counts.get(n, 0) + 1
    assert counts == irk_imex.A038055 == irk_recheck.a038055(5)
    assert set(irk_imex.coloured_trees(5)) == {(lab, irk_recheck._csize(t), irk_recheck._cgamma(t))
                                         for lab, t in irk_recheck._coloured(5).items()}
    assert {irk_imex.shape(lab) for lab, _, _ in irk_imex.coloured_trees(4)} == {lab for lab, _, _ in R.trees(4)}


@pytest.mark.parametrize("name", ["rk4", "heun", "dp5", "toy_full", "toy_sqrt2"])
def test_imex_collapse(name):
    A, b, f = (EXPLICIT[name] + (None,)) if name in EXPLICIT else TOYS[name[4:]]
    for p in range(1, irk_imex.IMEX_MAX_ORDER + 1):
        v = keep(irk_imex.imex_collapse(A, b, p, field=f))
        assert v["verdict"] == "VERIFIED", v
    v = irk_imex.imex_collapse(A, b, 4, field=f)        # past the stage-1 scope: a limit, not a verdict
    assert v["verdict"] == "UNKNOWN" and v["code"] == "LIMIT", v
    if name in EXPLICIT:
        # the coloured residuals with A_E = A_I collapse onto rk_box's own conditions (exact table: constants)
        prob = R.Problem({"butcher": {"A": A, "b": b}}, 4)
        theirs = {lab: g.get((), Fr(0)) for lab, g, _ in prob.conditions}
        F = irk.QQ
        AA, bb = irk._table(F, A, b)
        col = irk_imex._coloured_residuals(F, {"E": (AA, bb), "I": (AA, bb)}, 4)
        assert {(irk_imex.shape(lab), r[0]) for lab, _, _, r in col} == set(theirs.items())


HEUN = EXPLICIT["heun"]
TOY_I = ([["1/3", "-1/3"], ["2/5", "3/5"]], ["1/2", "1/2"])       # row sums 0, 1: c_I = c_E of Heun


def test_imex_toy_pair():
    v = {p: keep(irk_imex.imex_order(HEUN[0], HEUN[1], TOY_I[0], TOY_I[1], p, check_c=True)) for p in (1, 2, 3)}
    assert [v[p]["verdict"] for p in (1, 2, 3)] == ["VERIFIED", "VERIFIED", "REFUTED"]
    assert v[2]["certificate"]["c"]["equal"] is True
    assert v[3]["certificate"]["counts"] == {"1": 2, "2": 4, "3": 14}
    # a pair whose implicit row sums differ: order 2 fails on a coupling tree
    other = ([["1/3", "1/3"], ["2/5", "3/5"]], ["1/2", "1/2"])
    w = keep(irk_imex.imex_order(HEUN[0], HEUN[1], other[0], other[1], 2, check_c=True))
    assert w["verdict"] == "REFUTED" and w["certificate"]["c"]["equal"] is False
    assert "I" in w["certificate"]["failing"]


def test_imex_refusals():
    v = irk_imex.imex_order(TOY_I[0], TOY_I[1], HEUN[0], HEUN[1], 1)
    assert v["verdict"] == "UNKNOWN" and v["code"] == "IMEX_NOT_EXPLICIT"
    v = irk_imex.imex_order(HEUN[0], HEUN[1], [["1"]], ["1"], 1)
    assert v["verdict"] == "UNKNOWN" and v["code"] == "BAD_SHAPE"


# the embedded fourth-order weights of the dp5 fixture: order 4, not 5 (not a ladder table)
DP5_B4 = ["5179/57600", "0", "7571/16695", "393/640", "-92097/339200", "187/2100", "1/40"]


def test_imex_order_capped_at_stage1_scope():
    """IMEX order is decided for 1..3 only (stage-1 scope); orders 4 and 5 are UNKNOWN / LIMIT, also on a pair that
    has them (A_E = A_I = dp5 has every coloured condition up to order 5), and order 3 still decides."""
    assert irk_imex.IMEX_MAX_ORDER == 3
    A, b = EXPLICIT["dp5"]
    for p in (4, 5):
        for pair in ((A, b, A, b), (HEUN[0], HEUN[1], TOY_I[0], TOY_I[1])):
            v = irk_imex.imex_order(*pair, p, check_c=True)
            assert v["verdict"] == "UNKNOWN" and v["code"] == "LIMIT", v
            assert "stage-1 scope limit 3" in v["reason"] and "1..3" in v["reason"], v["reason"]
        assert irk.decide("imex_order", AE=A, bE=b, AI=A, bI=b, p=p)["code"] == "LIMIT"
    assert keep(irk_imex.imex_order(A, b, A, b, 3))["verdict"] == "VERIFIED"
    v = keep(irk_imex.imex_order(HEUN[0], HEUN[1], TOY_I[0], TOY_I[1], 3))
    assert v["verdict"] == "REFUTED" and v["certificate"]["counts"] == {"1": 2, "2": 4, "3": 14}
    # the coloured-tree count table still runs to order 5
    assert irk_imex.A038055[5] == 214 and len(irk_imex.coloured_trees(5)) == sum(irk_imex.A038055.values())


def test_recheck_enforces_imex_cap(monkeypatch):
    """The re-check refuses an imex_order / imex_collapse certificate with p above the stage-1 scope by itself, so
    the cap does not rest on irk_imex's API alone. Its constant is its own copy and agrees with irk_imex's."""
    assert irk_recheck.IMEX_MAX_ORDER == irk_imex.IMEX_MAX_ORDER == 3
    A, b = EXPLICIT["dp5"]
    with monkeypatch.context() as m:        # forge well-formed p = 4 certificates: lift both caps for the build
        m.setattr(irk_imex, "IMEX_MAX_ORDER", 5)
        m.setattr(irk_recheck, "IMEX_MAX_ORDER", 5)
        forged = [irk_imex.imex_order(A, b, A, b, 4), irk_imex.imex_collapse(A, b, 4)]
        for v in forged:
            assert v["verdict"] == "VERIFIED" and v["certificate"]["p"] == 4, v
            assert irk_recheck.recheck(v) == (True, "ok")     # correct apart from the scope
    for v in forged:
        ok, why = irk_recheck.recheck(v)
        assert not ok and "outside the stage-1 scope 1..3" in why, why
    v = keep(irk_imex.imex_order(A, b, A, b, 3))
    assert irk_recheck.recheck(v) == (True, "ok")
    for p in (0, True, "3", 3.0):
        assert not irk_recheck.recheck(tamper(v, ["p"], p))[0]


def test_imex_cap_does_not_reach_single_table_order():
    """irk.order keeps deciding orders 4 and 5 (MAX_ORDER = 5): VERIFIED on a table that has the order, REFUTED on
    one that does not."""
    A, b = EXPLICIT["dp5"]
    A3, b3 = EXPLICIT["ssprk33"]
    assert irk.MAX_ORDER == 5
    assert keep(irk.order(A, b, 4))["verdict"] == "VERIFIED"
    assert keep(irk.order(A, DP5_B4, 4))["verdict"] == "VERIFIED"
    assert keep(irk.order(A, b, 5))["verdict"] == "VERIFIED"
    v = keep(irk.order(A, DP5_B4, 5))
    assert v["verdict"] == "REFUTED" and v["certificate"]["failing"] == "[[[[t]]]]"
    v = keep(irk.order(A3, b3, 4))
    assert v["verdict"] == "REFUTED" and v["certificate"]["failing"] == "[[[t]]]"
    assert irk.decide("order", A=A, b=b, p=4)["verdict"] == "VERIFIED"


def _pell_near_sqrt2(bits):
    """A rational p/q (a convergent of sqrt 2) with q of more than `bits` bits: |sqrt 2 - p/q| < 1/q^2."""
    p, q = 1, 1
    while q.bit_length() <= bits:
        p, q = p + 2 * q, p + q
    return Fr(p, q)


def test_undecided_before_through_the_public_api():
    """A one-stage toy A = [[a]], b = [1] with a = sqrt 2 - r, r a rational within 2^-4100 of sqrt 2: the sign of a,
    needed by the Routh array of the pole test, is not settled within MAX_REFINE = 4000 bisections, so the pole
    condition is UNKNOWN (FIELD_LIMIT); the axis test fails (E = (2a - 1) y^2, 2a - 1 < 0) and is named; the
    undecided pole is listed in certificate["undecided_before"], through a_stable and l_stable themselves."""
    assert irk.MAX_REFINE == 4000
    r = _pell_near_sqrt2(2060)
    a = [str(-r), "1"]
    for fn in (irk.a_stable, irk.l_stable):
        v = keep(fn([[a]], ["1"], field=S2))
        c = v["certificate"]
        assert v["verdict"] == "REFUTED" and v["code"] == "AXIS", v
        assert c["conditions"]["pole"]["status"] == "UNKNOWN" and c["conditions"]["pole"]["code"] == "FIELD_LIMIT"
        assert c["conditions"]["axis"]["status"] == "FAIL" and c["failed_first"] == "axis"
        assert c["undecided_before"] == ["pole"]
        assert "pole: undecided (FIELD_LIMIT" in v["reason"]
    assert irk.decide("l_stable", A=[[a]], b=["1"], field=S2)["certificate"]["undecided_before"] == ["pole"]


# ---------------------------------------------------------------- refusals

def test_claim_kind_refusals():
    for kind, code in [("multistep", "OUT_OF_SCOPE_MULTISTEP"), ("bdf", "OUT_OF_SCOPE_MULTISTEP"),
                       ("rosenbrock", "OUT_OF_SCOPE_ROSENBROCK"), ("w_method", "OUT_OF_SCOPE_ROSENBROCK"),
                       ("solver_tolerance", "OUT_OF_SCOPE_SOLVER_TOLERANCE"),
                       ("parametrised_family", "OUT_OF_SCOPE_PARAMETRISED_FAMILY"),
                       ("something_else", "UNKNOWN_CLAIM_KIND")]:
        v = irk.decide(kind, A=[["0"]], b=["1"])
        assert v["verdict"] == "UNKNOWN" and v["code"] == code
    assert irk.decide("order", A=[["0"]], b=["1"], p=1)["verdict"] == "VERIFIED"
    assert irk.order([["gamma"]], ["1"], 1)["code"] == "OUT_OF_SCOPE_PARAMETRISED_FAMILY"
    assert irk.order([[0.5]], ["1"], 1)["code"] == "FLOAT_ENTRY"
    assert irk.order([["0"]], ["1"], 1, field={"m": ["1", "0", "0", "0", "0", "1"], "interval": ["-2", "0"]})[
        "code"] == "FIELD_DEGREE"


# ---------------------------------------------------------------- re-check

def test_recheck_accepts_every_certificate():
    for name in TOYS:
        A, b, f = TOYS[name]
        for fn in (irk.a_stable, irk.l_stable, irk.stiffly_accurate, irk.stability_function):
            keep(fn(A, b, field=f))
    assert len(SEEN) > 40
    for v in SEEN:
        if v["verdict"] in ("VERIFIED", "REFUTED"):
            assert irk_recheck.recheck(v) == (True, "ok"), (v["claim"], v["reason"])


def tamper(v, path, value):
    w = copy.deepcopy(v)
    node = w["certificate"]
    for k in path[:-1]:
        node = node[k]
    node[path[-1]] = value
    return w


def test_recheck_rejects_tampering():
    A, b = EXPLICIT["rk4"]
    o = irk.order(A, b, 4)
    assert not irk_recheck.recheck(tamper(o, ["residuals", 3, 2], ["1/7"]))[0]
    assert not irk_recheck.recheck(tamper(o, ["b", 0], ["1/5"]))[0]
    assert not irk_recheck.recheck({**o, "verdict": "REFUTED"})[0]
    a = irk.a_stable(*TOYS["three"][:2])
    assert irk_recheck.recheck(a)[0]
    assert not irk_recheck.recheck(tamper(a, ["conditions", "pole", "routh", 2, 0], ["1"]))[0]
    assert not irk_recheck.recheck(tamper(a, ["conditions", "axis", "F", 1], ["5"]))[0]
    assert not irk_recheck.recheck(tamper(a, ["P", 1], ["5"]))[0]
    assert not irk_recheck.recheck(tamper(a, ["A", 0, 0], ["2"]))[0]
    r = irk.a_stable(*EXPLICIT["rk4"])
    assert not irk_recheck.recheck(tamper(r, ["conditions", "axis", "sturm", "samples", 1, 1], 1))[0]
    assert not irk_recheck.recheck(tamper(r, ["conditions", "axis", "sturm", "samples", 1, 0], "4"))[0]
    assert not irk_recheck.recheck(tamper(r, ["conditions", "axis", "witness_t"], "1"))[0]
    m = irk_imex.imex_order(HEUN[0], HEUN[1], TOY_I[0], TOY_I[1], 2)
    assert irk_recheck.recheck(m)[0]
    assert not irk_recheck.recheck(tamper(m, ["residuals", 5, 2], ["1"]))[0]
    assert not irk_recheck.recheck(tamper(m, ["b_I", 0], ["1/3"]))[0]
    assert not irk_recheck.recheck(tamper(m, ["residuals"], m["certificate"]["residuals"][:-1]))[0]
