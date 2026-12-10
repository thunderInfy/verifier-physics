"""Unit tests of the IMEX stage 3 ladder (benchmark/imex_s3/ladder_plan.py, ladder.py, ladder_recheck.py) on small
hand-made inputs: m' and the identity check, pivot selection with a tie, the exact Krawczyk step (a root, no root),
the L3 mover formula, and the re-check rejecting tampered certificates."""
from __future__ import annotations

import copy
import sys
import time
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "imex_s3"))

import importlib.util  # noqa: E402


def _load(name, path):
    """Load by file path under a unique name: benchmark/ikraw/ladder.py is also a module called 'ladder'."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ladder = _load("imex_s3_ladder", ROOT / "benchmark" / "imex_s3" / "ladder.py")  # noqa: E402
import ladder_plan as LP  # noqa: E402
import ladder_recheck as LR  # noqa: E402
from physverify import rk_box  # noqa: E402

HARVEST = {"sources": {"toy": {"definition_text": "IMEXTableau(; a_exp = A, a_imp = B)", "call": {"lines": [1, 1]},
                               "constructor": {"text": "function IMEXTableau(; a_exp, b_exp = a_exp[end, :], c_exp = "
                                                       "vec(sum(a_exp; dims = 2)), a_imp, b_imp = a_imp[end, :], "
                                                       "c_imp = vec(sum(a_imp; dims = 2)), )"}}}}


def key(literals: dict, AE, bE, AI, bI, p: int, named=()) -> dict:
    lit = {"literals": literals, "A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI,
           "variables": [{"name": n, "text": t, "named": n in named} for n, t in literals.items()]}
    return {"key": "toy#1", "scheme": "TOY", "p": p, "source": "toy", "literal": lit}


def V(i):
    return rk_box._pvar(i)


def C(c):
    return rk_box._pconst(Q(c))


def add(*ps):
    out = {}
    for p in ps:
        out = rk_box._padd(out, p)
    return out


def mul(a, b):
    return rk_box._pmul(a, b)


# ---------------------------------------------------------------- m' and the identity check

def test_m_prime_and_identity_check():
    # x0, x1; r0 = x0 + x1 - 1, r1 = x0*x1 - 1/4, r2 = 2*r0 + r1 (identity), r3 = r0 + 1 (same gradient, constant
    # off by 1: a non-identity), r4 = 1/2 - 1/2 (no variable, holds exactly), r5 = 3/7 (no variable, nonzero)
    r0 = add(V(0), V(1), C(-1))
    r1 = add(mul(V(0), V(1)), C(Q(-1, 4)))
    r2 = add(rk_box._padd(r0, r0), r1)
    r3 = add(r0, C(1))
    sel = LP.select(["r0", "r1", "r2", "r3", "r4", "r5"], [r0, r1, r2, r3, {}, C(Q(3, 7))], ["x0", "x1"])
    assert sel["m_prime"] == 2 and sel["kept"] == ["r0", "r1"]
    dep = {d["condition"]: d for d in sel["dependent"]}
    assert dep["r2"]["identity"] and dep["r2"]["coefficients"] == {"r0": "2", "r1": "1"}
    assert not dep["r3"]["identity"] and dep["r3"]["coefficients"] == {"r0": "1"}
    assert dep["r3"]["constant_mismatch"] == "1"
    assert dep["r4"]["identity"] and dep["r4"]["coefficients"] == {}
    assert not dep["r5"]["identity"] and dep["r5"]["constant_mismatch"] == "3/7"


def test_plan_u2_non_identity_is_unknown():
    # p = 2, s = 2: b_E = (x, 1/2), b_I = (x, 1/2) exact except x: E and I residuals x + 1/2 - 1 coincide (identity),
    # E[E] = 1/2 * a - 1/2 ... built so that a dependence has the same gradient and a different constant
    k = key({"x": "0.5", "a": "1.0"}, [["0", "0"], ["a", "0"]], ["x", "1/2"], [["0", "0"], ["a", "0"]],
            ["(x + 1/4)", "1/2"], 2, named=("x", "a"))
    pk = LP.plan_key(k, HARVEST)
    u = pk["u2"]
    # I = x + 1/4 + 1/2 - 1 has E's gradient (E = x + 1/2 - 1) but its constant differs by 1/4
    assert "I" in u["non_identity"]
    assert u["status"] == "UNKNOWN" and u["reason"].startswith("non-identity dependence")
    assert u["free"] is None


# ---------------------------------------------------------------- pivot selection with a tie

def test_column_pivots_tie_breaks_by_variable_order():
    J = [[Q(1), Q(-1), Q(1)],          # |1| three times: column 0 wins the tie
         [Q(2), Q(5), Q(5)]]           # after eliminating column 0: [0, 7, 3]: column 1
    cols, pv, bad = LP.column_pivots(J)
    assert cols == [0, 1] and bad is None and pv == ["1", "7"]
    J2 = [[Q(0), Q(-3), Q(3)], [Q(1), Q(0), Q(0)]]
    assert LP.column_pivots(J2)[0] == [1, 0]           # |-3| = |3|: the earlier column
    cols, _pv, bad = LP.column_pivots([[Q(1), Q(2)], [Q(2), Q(4)]])
    assert cols is None and bad == 1                    # singular: row 2 has nothing left


def test_plan_pivot_tie_on_a_toy_pair():
    k = key({"x": "0.3", "y": "0.70000000001"}, [["0", "0"], ["1/2", "0"]], ["x", "y"], [["0", "0"], ["0", "1"]],
            ["1/2", "1/2"], 1, named=("x", "y"))
    u = LP.plan_key(k, HARVEST)["u2"]
    assert u["m_prime"] == 1 and u["kept"] == ["E"]
    assert u["free"] == ["x"] and u["fixed"] == {"y": "70000000001/100000000000"}   # dE/dx = dE/dy = 1: x first


# ---------------------------------------------------------------- the exact Krawczyk step of L2

def _circle():
    x, y = V(0), V(1)
    return [add(mul(x, x), mul(y, y), C(-1)), add(x, {k: -c for k, c in y.items()})]


def test_krawczyk_exact_root_inside():
    pt = {"x": Q(7071, 10000), "y": Q(7071, 10000)}
    kr = ladder.krawczyk_exact(_circle(), ["x", "y"], ["x", "y"], pt, {"x": Q(1, 1000), "y": Q(1, 1000)},
                               time.monotonic() + 60)
    assert kr["inside"] is True
    for nm in ("x", "y"):
        lo, hi = (Q(v) for v in kr["K"][nm])
        assert Q(7061, 10000) < lo and hi < Q(7081, 10000)


def test_krawczyk_exact_no_root_fails():
    pt = {"x": Q(1, 2), "y": Q(1, 2)}
    kr = ladder.krawczyk_exact(_circle(), ["x", "y"], ["x", "y"], pt, {"x": Q(1, 100), "y": Q(1, 100)},
                               time.monotonic() + 60)
    assert kr["inside"] is False


def test_krawczyk_time_limit():
    with pytest.raises(ladder.TimeUp):
        ladder.krawczyk_exact(_circle(), ["x", "y"], ["x", "y"], {"x": Q(1), "y": Q(1)}, {"x": Q(1), "y": Q(1)},
                              time.monotonic() - 1)


def test_float_inverse_is_exact_conversion_of_floats():
    Y = ladder.float_inverse([[Q(2), Q(0)], [Q(0), Q(4)]])
    assert Y == [[Q(1, 2), Q(0)], [Q(0), Q(1, 4)]]
    assert ladder.float_inverse([[Q(1), Q(2)], [Q(2), Q(4)]]) is None
    Y = ladder.float_inverse([[Q(3)]])
    assert Y[0][0] == Q(1.0 / 3.0) and Y[0][0] != Q(1, 3)


def _pk_root():
    return LP.plan_key(key({"x": "0.3", "y": "0.70000000001"}, [["0", "0"], ["1/2", "0"]], ["x", "y"],
                           [["0", "0"], ["0", "1"]], ["1/2", "1/2"], 1, named=("x", "y")), HARVEST)


def test_run_l2_verified_on_a_toy_with_a_root():
    out = ladder.run_l2(_pk_root())
    assert out["verdict"] == "VERIFIED" and out["recheck"] == {"ok": True, "why": ""}
    c = out["certificate"]
    assert c["inside"] and c["X"]["x"] == ["1/4", "7/20"]
    assert Q(c["K"]["x"][0]) == Q(c["K"]["x"][1]) == Q(3, 10) - Q(1, 10 ** 11)


def test_run_l2_no_root_is_unknown_never_refuted():
    pk = LP.plan_key(key({"x": "0.3", "y": "0.80000000001"}, [["0", "0"], ["1/2", "0"]], ["x", "y"],
                         [["0", "0"], ["0", "1"]], ["1/2", "1/2"], 1, named=("x", "y")), HARVEST)
    out = ladder.run_l2(pk)
    assert out["verdict"] == "UNKNOWN" and out["reason"] == "the Krawczyk image is not strictly inside X"
    assert out["certificate"]["inside"] is False and out["recheck"]["ok"] is True


# ---------------------------------------------------------------- the L3 mover formula

def test_l3_mover_formula_on_a_toy_row():
    # row 2: c_E = e21 = 0.505, c_I = a21 + a22 = 0.20 + 0.310: gap = -1/200, movers a21 (w 1/200), a22 (w 1/2000)
    k = key({"e21": "0.505", "a21": "0.20", "a22": "0.310"}, [["0", "0"], ["e21", "0"]], ["1/2", "1/2"],
            [["0", "0"], ["a21", "a22"]], ["1/2", "1/2"], 1)
    t = LP.plan_key(k, HARVEST)["L3"]
    assert [e.get("eliminated") for e in t["eliminations"]] == ["e21"]
    row = t["rows"][1]
    assert row["gap"] == "-1/200" and row["movers"] == ["a21", "a22"]
    W = Q(1, 200) + Q(1, 2000)
    d21, d22 = Q(row["moves"]["a21"]["delta"]), Q(row["moves"]["a22"]["delta"])
    assert d21 == -Q(1, 200) * Q(1, 200) / W and d22 == -Q(1, 200) * Q(1, 2000) / W   # sign closes the gap
    assert (-1) * d21 + (-1) * d22 == -Q(-1, 200)                                    # sum a_k delta_k = -gap
    assert row["gap_after"] == "0"
    assert t["eliminated_at_fixed_point"]["e21"]["value"] == "101/200"              # = printed 0.505
    assert t["pre_check"]["passes"] and t["status"] == "READY"
    out = ladder.run_l3(LP.plan_key(k, HARVEST))
    assert out["verdict"] == "CONDITIONAL [c-tie] VERIFIED" and out["recheck"]["ok"]


def test_l3_gap_without_mover_is_unknown():
    # the only private variable of row 2 is named: no mover
    k = key({"e21": "0.505", "g": "0.51"}, [["0", "0"], ["e21", "0"]], ["1/2", "1/2"],
            [["0", "0"], ["0", "g"]], ["1/2", "1/2"], 1, named=("g",))
    t = LP.plan_key(k, HARVEST)["L3"]
    assert t["status"] == "UNKNOWN" and t["reason"].startswith("no fixed variable to close the gap (row 2")


# ---------------------------------------------------------------- the re-check rejects tampering

def _pk_ident():
    # p = 2, A_I = A_E below the diagonal and b_I = b_E: every I-rooted condition is an E-rooted one (coefficient 1)
    return LP.plan_key(key({"a": "0.5", "b1": "0.0", "b2": "1.0"}, [["0", "0"], ["a", "0"]], ["b1", "b2"],
                           [["0", "0"], ["a", "0"]], ["b1", "b2"], 2, named=("a", "b1", "b2")), HARVEST)


def test_recheck_accepts_then_rejects_tampered_K_and_coefficient():
    pk = _pk_ident()
    assert pk["u2"]["kept"] == ["E", "E[E]"] and pk["u2"]["free"] == ["a", "b1"]
    out = ladder.run_l2(pk)
    assert out["verdict"] == "VERIFIED"
    cert = out["certificate"]
    assert LR.recheck(cert) == (True, "")
    bad = copy.deepcopy(cert)
    lo, hi = bad["K"]["a"]
    bad["K"]["a"] = [lo, str(Q(hi) + Q(1, 10 ** 30))]
    ok, why = LR.recheck(bad)
    assert not ok and "K[a] differs" in why
    bad = copy.deepcopy(cert)
    d = next(x for x in bad["dependent"] if x["coefficients"])
    k0 = next(iter(d["coefficients"]))
    d["coefficients"][k0] = "2"
    ok, why = LR.recheck(bad)
    assert not ok and "identity fails" in why
    bad = copy.deepcopy(cert)
    bad["inside"] = False
    assert not LR.recheck(bad)[0]
    bad = copy.deepcopy(cert)
    bad["X"]["a"] = ["0", "1"]
    assert not LR.recheck(bad)[0]


def test_recheck_rejects_tampered_l3_elimination():
    k = key({"e21": "0.505", "a21": "0.20", "a22": "0.310"}, [["0", "0"], ["e21", "0"]], ["1/2", "1/2"],
            [["0", "0"], ["a21", "a22"]], ["1/2", "1/2"], 1)
    cert = ladder.run_l3(LP.plan_key(k, HARVEST))["certificate"]
    assert LR.recheck(cert)[0]
    bad = copy.deepcopy(cert)
    bad["eliminations"][0]["expression"] = {"a21": "1"}
    ok, why = LR.recheck(bad)
    assert not ok and "elimination of e21" in why
    bad = copy.deepcopy(cert)
    bad["fixed"]["a21"] = "1"
    assert not LR.recheck(bad)[0]
