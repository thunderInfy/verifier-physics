"""irk_recheck.py and the stability paths of rk_box_recheck.py / imex_box_recheck.py, independent of irk.py.

The import guard runs in a fresh interpreter with irk (and irk_imex, irk_box, rk_box) blocked; the planted bugs make
irk.py lie and the re-check must disagree; physverify/recheck_algebra.py is checked against brute force and
against irk.py's own (Sturm-based) code, which the tests may import.
"""
import ast
import json
import random
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify import imex_box, irk, irk_recheck, recheck_algebra as ra, rk_box

ROOT = Path(__file__).resolve().parent.parent
CASE = ([["3", "-1/2"], ["4/3", "2"]], ["5", "-4"])      # E(y) = F(y^2), F(t) = -8/3 t + 175/4 t^2 < 0 near 0
STDLIB = {"__future__", "fractions", "math"}


def qp(*cs):
    return ra.p_trim(ra.QQ, [(Fr(c),) for c in cs])


# ---------------------------------------------------------------- import guard

def test_recheck_algebra_imports_stdlib_only():
    tree = ast.parse((ROOT / "physverify" / "recheck_algebra.py").read_text())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            assert n.level == 0, "relative import"
            mods.add(n.module)
    assert mods <= STDLIB, mods


def test_irk_recheck_imports_no_irk_module():
    tree = ast.parse((ROOT / "physverify" / "irk_recheck.py").read_text())
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom):
            names |= {n.module or ""} | {a.name for a in n.names}
        elif isinstance(n, ast.Import):
            names |= {a.name for a in n.names}
    assert not names & {"irk", "irk_imex", "irk_box", "rk_box", "physverify.irk"}, names


_CHILD = r"""
import importlib.abc, json, sys
BLOCKED = {"physverify.irk", "physverify.irk_imex", "physverify.irk_box", "physverify.rk_box", "physverify.imex_box"}

class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name in BLOCKED:
            raise ImportError(f"blocked: {name}")
        return None

sys.meta_path.insert(0, Block())
from physverify import irk_recheck, rk_box_recheck, imex_box_recheck
data = json.load(open(sys.argv[1]))
out = {"irk": [irk_recheck.recheck(v) for v in data["irk"]],
       "rk_box": [rk_box_recheck.recheck_stable(v) for v in data["rk_box"]],
       "imex_box": [imex_box_recheck.recheck(v) for v in data["imex_box"]],
       "loaded": sorted(m for m in sys.modules if m.startswith("physverify"))}
print(json.dumps(out))
"""


def test_rechecks_run_with_irk_blocked(tmp_path):
    """In a fresh interpreter where importing irk, irk_imex, irk_box, rk_box or imex_box raises, the three
    re-checks still run their exact stability (and exact IMEX) paths on real verdicts and pass them."""
    irk_v = [irk.a_stable(*CASE), irk.l_stable(*CASE), irk.a_stable([["5/12", "-1/12"], ["3/4", "1/4"]],
                                                                      ["3/4", "1/4"]),
             irk.l_stable([["1"]], ["1"]),
             # 2-stage Gauss over Q(sqrt 3): A = [[1/4, 1/4 - sqrt3/6], [1/4 + sqrt3/6, 1/4]]
             irk.a_stable([["1/4", ["1/4", "-1/6"]], [["1/4", "1/6"], "1/4"]], ["1/2", "1/2"],
                          field={"m": ["-3", "0", "1"], "interval": ["1", "2"]}),
             irk.order([["1/2"]], ["1"], 2)]
    assert [v["verdict"] for v in irk_v] == ["REFUTED", "REFUTED", "VERIFIED", "VERIFIED", "VERIFIED", "VERIFIED"]
    rk_v = [rk_box.stable({"butcher": {"A": [["5/12", "-1/12"], ["3/4", "1/4"]], "b": ["3/4", "1/4"]}}, 3, "L"),
            rk_box.stable({"butcher": {"A": [["0", "0"], ["0.5", "0.5"]], "b": ["0.5", "0.5"]}}, 2, "A")]
    assert [(v["verdict"], v["route"]) for v in rk_v] == [("VERIFIED", "exact_table"), ("VERIFIED", "exact_witness")]
    h = "1/2"
    im_v = [imex_box.imex_order_box([["0", "0"], [h, "0"]], ["0", "1"], [["0", "0"], ["0", h]], ["0", "1"], 2)]
    assert [(v["verdict"], v["route"]) for v in im_v] == [("VERIFIED", "exact")]
    f = tmp_path / "verdicts.json"
    f.write_text(json.dumps({"irk": irk_v, "rk_box": rk_v, "imex_box": im_v}, default=str))
    script = tmp_path / "child.py"
    script.write_text(_CHILD)
    r = subprocess.run([sys.executable, str(script), str(f)], capture_output=True, text=True, cwd=ROOT, timeout=600)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert all(x == [True, "ok"] for x in out["irk"]), out["irk"]
    assert all(x[0] for x in out["rk_box"] + out["imex_box"]), out
    assert not {"physverify.irk", "physverify.irk_imex", "physverify.irk_box", "physverify.rk_box"} & \
        set(out["loaded"])
    assert "physverify.recheck_algebra" in out["loaded"]


def test_poisoned_irk_does_not_reach_the_recheck(monkeypatch):
    """Every polynomial and field routine of irk.py raises: the re-check still passes correct verdicts."""
    vs = [irk.a_stable(*CASE), irk.l_stable([["5/12", "-1/12"], ["3/4", "1/4"]], ["3/4", "1/4"]),
          irk.stability_function([["1/2"]], ["1"], claimed=(["1", "1/2"], ["1", "-1/2"]))]

    def boom(*_a, **_k):
        raise AssertionError("irk.py code reached from the re-check")
    for name in [n for n in dir(irk) if n.startswith("p_")] + ["sturm", "nonneg_halfline", "make_field",
                                                                "irreducibility", "routh", "imag_axis_F"]:
        monkeypatch.setattr(irk, name, boom)
    monkeypatch.setattr(irk.Field, "sign", boom)
    monkeypatch.setattr(irk.Field, "mul", boom)
    monkeypatch.setattr(irk.Field, "inv", boom)
    for v in vs:
        assert irk_recheck.recheck(v) == (True, "ok")


# ---------------------------------------------------------------- planted bugs

def _no_recheck(monkeypatch):
    monkeypatch.setattr(irk_recheck, "recheck", lambda v: (True, "ok"))


def _bug_effective_and_caught(monkeypatch):
    """The planted bug alone turns the correct REFUTED into VERIFIED; with the real re-check it is caught."""
    real = irk_recheck.recheck
    with monkeypatch.context() as m:
        _no_recheck(m)
        bugged = irk.a_stable(*CASE)
    assert bugged["verdict"] == "VERIFIED"                        # the lie, unchecked
    ok, why = real(bugged)
    assert not ok, "the re-check passed a lie"
    v = irk.a_stable(*CASE)
    assert v["verdict"] == "UNKNOWN" and v["code"] == "RECHECK_FAILED", v
    return why


def test_correct_verdict_on_the_case():
    v = irk.a_stable(*CASE)
    assert v["verdict"] == "REFUTED" and v["code"] == "AXIS"
    assert irk_recheck.recheck(v) == (True, "ok")


def test_planted_p_count_zero_on_nonlinear_sequences(monkeypatch):
    orig = irk.p_count
    monkeypatch.setattr(irk, "p_count", lambda F, seq, a, b: 0 if len(seq[0]) > 2 else orig(F, seq, a, b))
    assert _bug_effective_and_caught(monkeypatch) == "root count / samples"


def test_planted_p_count_always_zero(monkeypatch):
    monkeypatch.setattr(irk, "p_count", lambda *a: 0)
    assert _bug_effective_and_caught(monkeypatch) == "root count / samples"


def test_planted_sturm_drops_its_tail(monkeypatch):
    orig = irk.sturm
    monkeypatch.setattr(irk, "sturm", lambda F, p: orig(F, p)[:1])        # no sign changes, ever: 0 roots
    assert _bug_effective_and_caught(monkeypatch) == "root count / samples"


def test_planted_nonneg_halfline_says_pass(monkeypatch):
    orig = irk.nonneg_halfline

    def lie(F, f):
        ok, cert = orig(F, f)
        if "samples" in cert:
            cert = {**cert, "samples": [[t, 1] for t, _ in cert["samples"]]}
        return True, cert
    monkeypatch.setattr(irk, "nonneg_halfline", lie)
    assert _bug_effective_and_caught(monkeypatch) == "sign of F at sample 0"      # the gap (0, 32/525), where F < 0


def test_planted_nonneg_halfline_forged_consistent_certificate(monkeypatch):
    """A forged axis certificate that irk.py's own Sturm code would accept (0 roots, one positive sample), produced
    with p_count lying at certificate time; the re-check's root count and its own nonnegativity both reject it."""
    orig = irk.p_count
    monkeypatch.setattr(irk, "p_count", lambda F, seq, a, b: 0 if len(seq[0]) > 2 else orig(F, seq, a, b))
    with monkeypatch.context() as m:
        _no_recheck(m)
        bugged = irk.a_stable(*CASE)
    monkeypatch.setattr(irk, "p_count", orig)
    ax = bugged["certificate"]["conditions"]["axis"]
    assert ax["status"] == "PASS" and ax["sturm"]["roots_in_(0,inf)"] == 0
    assert not irk_recheck.recheck(bugged)[0]
    # with the axis marked UNKNOWN (so only our own test speaks), the statuses still disagree
    forged = json.loads(json.dumps(bugged))
    forged["certificate"]["conditions"]["axis"] = {"status": "UNKNOWN", "code": "LIMIT", "reason": "x"}
    forged["verdict"] = "UNKNOWN"
    ok, why = irk_recheck.recheck(forged)
    assert not ok


# ---------------------------------------------------------------- the field

FIELDS = [(["-2", "0", "1"], ["1", "2"]), (["-3", "0", "1"], ["-2", "-1"]), (["-2", "0", "0", "1"], ["1", "2"]),
          (["1", "-1", "0", "1"], ["-2", "-1"]), (["-2", "0", "0", "0", "1"], ["1", "2"]),
          (["1", "0", "-10", "0", "1"], ["3", "4"]),            # x^4 - 10x^2 + 1: sqrt2 + sqrt3, reducible mod p
          (["-1/2", "1/3", "0", "1"], ["0", "1"])]


def _alpha(m, lo, hi, bits=400):
    """alpha to 2^-bits by plain bisection on the sign of m (brute force, for the tests)."""
    m = [Fr(x) for x in m]
    lo, hi = Fr(lo), Fr(hi)
    s = ra._sgn(ra._qeval(m, lo))
    for _ in range(bits):
        mid = (lo + hi) / 2
        if ra._sgn(ra._qeval(m, mid)) == s:
            lo = mid
        else:
            hi = mid
    return lo


@pytest.mark.parametrize("m,iv", FIELDS)
def test_field_arithmetic_against_brute_force(m, iv):
    K = ra.field(m, iv)
    d = K["d"]
    rng = random.Random(len(m) * 7 + int(Fr(iv[0])))
    al = _alpha(m, *iv)
    alpha = tuple(Fr(int(i == 1)) for i in range(d)) if d > 1 else (al,)
    # the minimal polynomial is satisfied by alpha in K
    assert ra.is_zero(K, ra.p_eval(K, [ra.c(K, x) for x in m], alpha))
    Fk = irk.make_field(m, iv)
    for _ in range(40):
        a, b, c = (tuple(Fr(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(d)) for _ in range(3))
        if ra.is_zero(K, b):
            continue
        ab = ra.mul(K, a, b)
        assert ra.mul(K, ab, ra.inv(K, b)) == a                             # a * b / b == a
        assert ra.mul(K, ab, c) == ra.mul(K, a, ra.mul(K, b, c))            # associativity
        assert ra.mul(K, a, ra.add(K, b, c)) == ra.add(K, ab, ra.mul(K, a, c))
        assert ab == Fk.mul(a, b) and ra.inv(K, b) == Fk.inv(b)             # same as irk.py's (other code)
        val = ra._qeval(list(b), al) if d > 1 else b[0]                     # b(alpha), alpha to 2^-400
        assert ra.sign(K, b) == ra._sgn(val)
    with pytest.raises(ZeroDivisionError):
        ra.inv(K, ra.zero(K))


@pytest.mark.parametrize("m,iv,code", [
    (["-2", "0", "2"], ["1", "2"], "FIELD_NOT_MONIC"),
    (["1", "0", "0", "0", "0", "1"], ["-2", "0"], "FIELD_DEGREE"),
    (["-4", "0", "1"], ["1", "3"], "FIELD_REDUCIBLE"),
    (["4", "0", "0", "0", "1"], ["0", "1"], "FIELD_REDUCIBLE"),            # (y^2 + 2y + 2)(y^2 - 2y + 2)
    (["-2", "0", "1"], ["-2", "2"], "FIELD_INTERVAL"),                    # two roots
    (["-2", "0", "1"], ["2", "3"], "FIELD_INTERVAL"),                     # none
    (["-2", "0", "1"], ["2", "1"], "FIELD_INTERVAL"),                     # empty
    ([-2.0, 0, 1], ["1", "2"], "BAD_ENTRY"),                              # a float
])
def test_field_refusals(m, iv, code):
    with pytest.raises(ra.Undecided) as e:
        ra.field(m, iv)
    assert e.value.code == code


def test_irreducibility_against_irk_and_by_construction():
    rng = random.Random(5)
    for _ in range(1500):
        d = rng.choice([2, 3, 4])
        if rng.random() < 0.4:                                            # reducible by construction
            k = rng.choice([1, 2]) if d == 4 else 1
            g = [Fr(rng.randint(-4, 4), rng.choice([1, 2])) for _ in range(k)] + [Fr(1)]
            h = [Fr(rng.randint(-4, 4), rng.choice([1, 3])) for _ in range(d - k)] + [Fr(1)]
            m = ra._qmul(g, h)
            assert ra.reducible(m) is not None, m
        else:
            m = [Fr(rng.randint(-7, 7), rng.choice([1, 1, 2, 5])) for _ in range(d)] + [Fr(1)]
        assert (ra.reducible(m) is None) == irk.irreducibility(m)["irreducible"], m


def test_integer_roots():
    assert ra.integer_roots([6, -5, 1]) == [2, 3]
    assert ra.integer_roots([0, 0, -4, 1]) == [0, 4]
    assert ra.integer_roots([2, 0, 1]) == []
    assert ra.integer_roots([-10 ** 13, 0, 1]) == []                      # beyond irk's divisor limit
    assert ra.integer_roots(ra._qmul([-(10 ** 7), 1], [3, 1])) == [-3, 10 ** 7]


# ---------------------------------------------------------------- roots and nonnegativity

def _expand(roots, extra=(Fr(1),)):
    p = list(extra)
    for r in roots:
        p = ra._qmul(p, [-Fr(r), Fr(1)])
    return p


def test_root_counts_on_known_roots():
    rng = random.Random(11)
    for _ in range(150):
        roots = [Fr(rng.randint(-20, 20), rng.randint(1, 4)) for _ in range(rng.randint(1, 6))]
        roots += rng.sample(roots, k=min(2, len(roots)))                  # repeated roots
        extra = rng.choice([(Fr(1),), (Fr(rng.randint(1, 5)), Fr(0), Fr(1)), (Fr(-2),)])   # no real roots added
        p = qp(*_expand(roots, extra))
        a = Fr(rng.randint(-25, 5), rng.randint(1, 3))
        b = a + Fr(rng.randint(1, 40), rng.randint(1, 3))
        want = len({r for r in roots if a < r <= b})
        assert ra.distinct_roots(ra.QQ, p, a, b) == want
        assert ra.distinct_roots(ra.QQ, p, a, None) == len({r for r in roots if r > a})


def test_root_counts_against_sturm_on_random_polynomials():
    """Random rational and Q(sqrt 2) coefficients: Descartes counts equal irk.py's Sturm counts."""
    rng = random.Random(3)
    K = ra.field(["-2", "0", "1"], ["1", "2"])
    Fk = irk.make_field(["-2", "0", "1"], ["1", "2"])
    for k in range(120):
        field_k, field_i = (ra.QQ, irk.QQ) if k % 2 else (K, Fk)
        d = field_k["d"]
        p = ra.p_trim(field_k, [tuple(Fr(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(d))
                                for _ in range(rng.randint(2, 7))])
        if len(p) < 2:
            continue
        g = irk.p_exact_div(field_i, p, irk.p_gcd(field_i, p, irk.p_deriv(field_i, p)))
        seq = irk.sturm(field_i, g)
        for a, b in ((Fr(0), None), (Fr(-3), Fr(1, 2)), (Fr(1, 3), Fr(5))):
            assert ra.distinct_roots(field_k, p, a, b) == irk.p_count(field_i, seq, a, b)


def test_field_coefficient_roots():
    K = ra.field(["-2", "0", "1"], ["1", "2"])
    al = (Fr(0), Fr(1))
    p = ra.p_mul(K, [ra.neg(K, al), ra.one(K)], [ra.c(K, Fr(-1, 2)), ra.one(K)])    # (x - sqrt2)(x - 1/2)
    p = ra.p_mul(K, p, [ra.neg(K, al), ra.one(K)])                                   # sqrt2 twice
    assert ra.distinct_roots(K, p, 0, None) == 2
    assert ra.distinct_roots(K, p, 0, 1) == 1
    assert ra.distinct_roots(K, p, Fr(1414, 1000), Fr(1415, 1000)) == 1
    assert ra.distinct_roots(K, p, Fr(1415, 1000), None) == 0
    assert not ra.nonneg_halfline(K, p)            # sign change at 1/2 (sqrt2 is a double root)


def test_yun():
    f = qp(*_expand([1, 2, 2, 3, 3, 3], (Fr(5),)))
    assert ra.yun(ra.QQ, f) == [qp(-1, 1), qp(-2, 1), qp(-3, 1)]
    assert ra.yun(ra.QQ, qp(4)) == []


@pytest.mark.parametrize("roots,extra,want", [
    ([], (1,), True), ([], (-1,), False), ([], (), True),                 # 1, -1, the zero polynomial
    ([1, 1], (1,), True),                                                 # (t-1)^2: touches 0
    ([1, 2], (1,), False),                                                # (t-1)(t-2)
    ([1, 1, 1], (1,), False),                                             # odd multiplicity 3
    ([0], (1,), True), ([0], (-1,), False),                               # t, -t
    ([-1, -1, -1], (1,), True),                                           # (t+1)^3
    ([1, 1, 2, 2, -1], (1,), True),                                       # double roots on the half-line
    ([1, 1], (-1,), False),                                               # -(t-1)^2
    ([Fr(1, 3), Fr(1, 3), 5, 5], (1, 0, 1), True),                        # (t^2 + 1) times two double roots
    ([0, Fr(32, 525)], (Fr(175, 4),), False),                             # the case's F
])
def test_nonneg_halfline_known(roots, extra, want):
    p = qp(*_expand(roots, tuple(Fr(x) for x in extra))) if extra else []
    assert ra.nonneg_halfline(ra.QQ, p) is want


def test_nonneg_halfline_against_irk_on_random_polynomials():
    rng = random.Random(8)
    for _ in range(200):
        roots = [Fr(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(rng.randint(0, 4))]
        roots += [r for r in roots if rng.random() < 0.5]                 # some doubled
        extra = (Fr(rng.choice([-2, -1, 1, 3])),) + ((Fr(rng.randint(0, 3)), Fr(0), Fr(1)) if rng.random() < .3
                                                     else ())
        extra = extra if len(extra) == 1 else tuple(extra[0] * x for x in extra[1:])
        p = qp(*_expand(roots, extra))
        assert ra.nonneg_halfline(ra.QQ, p) == irk.nonneg_halfline(irk.QQ, p)[0], (roots, extra)
