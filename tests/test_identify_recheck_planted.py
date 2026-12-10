"""Planted faults in identify.py's conditional path (reading (b), decide_imex_b), and what identify_recheck says.

Each fault is planted by monkeypatch (identify.py, irk.py, irk_imex.py are never edited). For every fault we first
show that identify.decide_imex_b's output changes (a wrong VERIFIED / REFUTED or a wrong failing tree), then run
identify_recheck.recheck on that output and assert its status and the check that fired (the numbered checks of
identify_recheck's docstring). benchmark/imex_s2/identify_recheck_planted.md is the table of these cases.

Inputs. REAL: CliMA/ClimaTimeSteppers.jl#41 (SSP433, p = 3) from benchmark/imex_s2/out/INPUTS.json, read from the
file; its (b) verdict is VERIFIED in Q(sqrt 57) (#77 is the same input). No recorded (b) input is REFUTED, so the
faults that need a REFUTED pair use DERIVED: the same input with A_E[4][2] = 1/5 (tests/test_identify_recheck.py's
`refuted` fixture), whose first failing tree is E[E].

The primary has its own internal check: irk_imex.imex_order passes every VERIFIED / REFUTED through
irk_recheck.recheck (irk._verdict) and turns a failure into UNKNOWN. Faults inside the tree residuals are stopped
there (test_internal_guard_stops_tree_faults); to see what identify_recheck does with them we also run them with
that guard switched off (GUARD_OFF), i.e. as if the internal check had the same bug.
"""
import copy
import json
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import identify, identify_recheck as R, irk, irk_imex, irk_recheck

ROOT = Path(__file__).resolve().parent.parent
KEY = "CliMA/ClimaTimeSteppers.jl#41"
DOC = ROOT / "benchmark" / "imex_s2" / "identify_recheck_planted.md"


def _real():
    keys = json.loads((ROOT / "benchmark" / "imex_s2" / "out" / "INPUTS.json").read_text(encoding="utf-8"))["keys"]
    lit = next(k["literal"] for k in keys if k["key"] == KEY)
    return {k: lit[k] for k in ("literals", "A_E", "b_E", "A_I", "b_I")}


REAL = _real()
DERIVED = copy.deepcopy(REAL)
DERIVED["A_E"][3][1] = "1/5"
INPUTS = {"real": REAL, "derived": DERIVED}


def decide(inp, p=3):
    return identify.decide_imex_b(inp["literals"], inp["A_E"], inp["b_E"], inp["A_I"], inp["b_I"], p)


def failing(v):
    c = ((v.get("certificate") or {}).get("imex_order") or {}).get("certificate") or {}
    return c.get("failing")


# ---------------------------------------------------------------- the faults (each a function of monkeypatch)

def gamma_wrong(mp):
    """Tree residuals: gamma of the tree I[I,I] doubled (3 -> 6), so its residual is b_I . (A_I 1)^2 - 1/6."""
    orig = irk_imex.coloured_trees
    mp.setattr(irk_imex, "coloured_trees",
               lambda p: [(lab, n, 2 * g if lab == "I[I,I]" else g) for lab, n, g in orig(p)])


def zero_first_residual(mp):
    """Tree residuals: the first nonzero residual forced to 0 (the pair stays REFUTED, on a later tree)."""
    orig = irk_imex._coloured_residuals

    def f(F, tabs, p):
        res = orig(F, tabs, p)
        first = next((lab for lab, _n, _g, r in res if not F.is_zero(r)), None)
        return [(lab, n, g, F.zero() if lab == first else r) for lab, n, g, r in res]
    mp.setattr(irk_imex, "_coloured_residuals", f)


def zero_all_residuals(mp):
    """Tree residuals: every residual forced to 0."""
    orig = irk_imex._coloured_residuals
    mp.setattr(irk_imex, "_coloured_residuals",
               lambda F, tabs, p: [(lab, n, g, F.zero()) for lab, n, g, _r in orig(F, tabs, p)])


def failing_label_swapped(mp):
    """Failing tree label: colours E <-> I swapped in imex_order's reported failing tree (after its internal check)."""
    orig = irk_imex.imex_order

    def f(*a, **k):
        v = orig(*a, **k)
        c = v.get("certificate") or {}
        if c.get("failing"):
            old = c["failing"]
            c["failing"] = old.translate(str.maketrans("EI", "IE"))
            v["reason"] = (v.get("reason") or "").replace(old, c["failing"])
        return v
    mp.setattr(irk_imex, "imex_order", f)


def minus_as_plus(mp):
    """Entry evaluation: binary subtraction evaluated as addition (the input has (1-α) and (1/2-α-β-η))."""
    orig = identify._ev

    def ev(F, node, vals):
        k = node[0]
        if k in ("c", "v", "pow"):
            return orig(F, node, vals)
        if k == "neg":
            return F.neg(ev(F, node[1], vals))
        a, b = ev(F, node[1], vals), ev(F, node[2], vals)
        if k == "/":
            return F.mul(a, F.inv(b))
        return {"+": F.add, "-": F.add, "*": F.mul}[k](a, b)
    mp.setattr(identify, "_ev", ev)


def _conjugate(F, coords):
    """a + b g -> a + b g' = (a + b tr) - b g, g' the other root of g's monic quadratic m (tr = -m_1)."""
    return (coords[0] + coords[1] * -F.m[1], -coords[1])


def member_conjugate(mp):
    """Field membership: each non-generator quadratic literal gets its conjugate's coordinates in Q(g) (both pass
    q(e) = 0; the conjugate's enclosure is outside the box, the check this bug skips)."""
    orig = identify._in_field

    def f(F, g, beta):
        c = orig(F, g, beta)
        return None if c is None else _conjugate(F, c)
    mp.setattr(identify, "_in_field", f)


ETA = "0.12915286960590"


def eta_as_decimal(mp):
    """Identification: η identified as its printed decimal value (degree 1, height 10^13 > H_max = 100), i.e. the
    candidate search returning the literal's own rational as the unique admissible number."""
    orig = identify.identify_literal

    def f(text):
        r = orig(text)
        if text == ETA:
            v, lo, hi = identify.printed_box(text)
            r = {**r, **identify.uniqueness([{"coeffs": [-v.numerator, v.denominator], "roots": 1}], lo, hi)}
        return r
    mp.setattr(identify, "identify_literal", f)


def guard_off(mp):
    mp.setattr(irk_recheck, "recheck", lambda v: (True, "ok"))


# name -> (fault, input, guard off?, correct (verdict, failing), faulty (verdict, failing), re-check status,
#          reason substring, the check that fired)
CASES = {
    "gamma I[I,I] doubled": (gamma_wrong, "real", True, ("VERIFIED", None), ("REFUTED", "I[I,I]"),
                             "FAILED", "recomputed VERIFIED, certificate says REFUTED", 5),
    "first nonzero residual 0": (zero_first_residual, "derived", True, ("REFUTED", "E[E]"), ("REFUTED", "I[E]"),
                                 "FAILED", "certificate names failing tree 'I[E]', first nonzero here E[E]", 5),
    "all residuals 0": (zero_all_residuals, "derived", True, ("REFUTED", "E[E]"), ("VERIFIED", None),
                        "FAILED", "recomputed REFUTED (first nonzero tree E[E]), certificate says VERIFIED", 5),
    "failing label E<->I": (failing_label_swapped, "derived", False, ("REFUTED", "E[E]"), ("REFUTED", "I[I]"),
                            "FAILED", "certificate names failing tree 'I[I]', first nonzero here E[E]", 5),
    "minus read as plus": (minus_as_plus, "real", False, ("VERIFIED", None), ("REFUTED", "E[I]"),
                           "FAILED", "embedded A_I[3][2] differs", 4),
    "member conjugate": (member_conjugate, "real", False, ("VERIFIED", None), ("REFUTED", "E[I[E]]"),
                         "FAILED", "member β", 3),
    "eta as its decimal": (eta_as_decimal, "real", False, ("VERIFIED", None), ("REFUTED", "E[I[E]]"),
                           "RECHECKED", None, None),
}


def _planted(mp, name):
    fault, which, off, *_ = CASES[name]
    fault(mp)
    if off:
        guard_off(mp)
    return INPUTS[which]


@pytest.fixture(scope="module")
def clean():
    return {w: decide(inp) for w, inp in INPUTS.items()}


def test_clean_baseline(clean):
    assert (clean["real"]["verdict"], failing(clean["real"])) == ("VERIFIED", None)
    assert (clean["derived"]["verdict"], failing(clean["derived"])) == ("REFUTED", "E[E]")
    for w, inp in INPUTS.items():
        assert R.recheck(inp, clean[w])["status"] == "RECHECKED"


@pytest.mark.parametrize("name", list(CASES))
def test_planted(monkeypatch, clean, name):
    _fault, which, _off, right, wrong, status, why, _check = CASES[name]
    assert (clean[which]["verdict"], failing(clean[which])) == right
    inp = _planted(monkeypatch, name)
    v = decide(inp)
    got = (v["verdict"], failing(v))
    assert got == wrong and got != right, (got, v.get("reason"))       # a. the primary output changed
    monkeypatch.undo()                                                   # the re-check runs on unpatched code
    out = R.recheck(inp, v)                                              # b. the re-check on the faulty output
    assert out["status"] == status, out
    if why:
        assert why in out["reason"], out["reason"]


# ---------------------------------------------------------------- why each catch happens (c.)

def _faulty(mp, name):
    inp = _planted(mp, name)
    v = decide(inp)
    mp.undo()
    return inp, v


def test_check4_catch_is_not_the_only_one(monkeypatch):
    """minus read as plus: caught at check 4 (the embedded tables are the faulty evaluation). Without the embedded
    tables, check 5 alone still catches it (recomputed VERIFIED)."""
    inp, v = _faulty(monkeypatch, "minus read as plus")
    w = copy.deepcopy(v)
    w["certificate"]["imex_order"]["certificate"] = None
    out = R.recheck(inp, w)
    assert out["status"] == "FAILED" and "recomputed VERIFIED, certificate says REFUTED" in out["reason"], out


def test_member_conjugate_narrow(monkeypatch, clean):
    """member conjugate, narrower: the certificate lists the TRUE member coordinates but the tables were evaluated
    with the conjugates. Check 3 passes; check 4 fires; without embedded tables check 5 fires."""
    inp, v = _faulty(monkeypatch, "member conjugate")
    w = copy.deepcopy(v)
    w["certificate"]["field"]["members"] = copy.deepcopy(clean["real"]["certificate"]["field"]["members"])
    out = R.recheck(inp, w)
    assert out["status"] == "FAILED" and "embedded A_I[4][1] differs" in out["reason"], out
    assert any("member(s) agree" in c for c in out["checked"])
    w["certificate"]["imex_order"]["certificate"] = None
    out = R.recheck(inp, w)
    assert out["status"] == "FAILED" and "recomputed VERIFIED, certificate says REFUTED" in out["reason"], out


def test_eta_as_decimal_is_a_miss(monkeypatch):
    """The identification is outside the re-check (its docstring): the conditional statement "if η equals the
    rational 0.12915286960590 then REFUTED" is true, so every check passes. The claimed height (10^13) is above
    the certificate's own H_max (100); the re-check does not compare them."""
    inp, v = _faulty(monkeypatch, "eta as its decimal")
    a = next(x for x in v["certificate"]["assumed"] if x["variable"] == "η")
    assert max(abs(c) for c in a["coeffs"]) > a["H_max"]["1"] == 100
    out = R.recheck(inp, v)
    assert out["status"] == "RECHECKED" and "4 nonzero, first E[I[E]]" in out["checked"][-1], out


# ---------------------------------------------------------------- faults that do not give a wrong verdict

@pytest.mark.parametrize("name", ["gamma I[I,I] doubled", "first nonzero residual 0", "all residuals 0"])
def test_internal_guard_stops_tree_faults(monkeypatch, name):
    """With irk_recheck's internal check on, the tree-residual faults end as UNKNOWN in the primary."""
    fault, which, *_ = CASES[name]
    fault(monkeypatch)
    v = decide(INPUTS[which])
    assert v["verdict"] == "UNKNOWN" and "certificate failed re-check" in v["reason"], v.get("reason")
    monkeypatch.undo()
    assert R.recheck(INPUTS[which], v)["status"] == "NOT RECHECKED"


def _sign_negated(mp):
    orig = irk.Field.sign
    mp.setattr(irk.Field, "sign", lambda self, a: -orig(self, a))


def _pcount_plus_one(mp):
    orig = irk.p_count
    mp.setattr(irk, "p_count", lambda F, seq, a, b: orig(F, seq, a, b) + 1)


def _mul_no_m0(mp):
    orig = irk.Field.mul

    def mul(self, a, b):
        r = orig(self, a, b)
        if self.d == 2 and a[1] and b[1]:
            return (r[0] + a[1] * b[1] * self.m[0], r[1])      # x^2 reduced as -m_1 x, the m_0 term lost
        return r
    mp.setattr(irk.Field, "mul", mul)


def _generator_conjugate(mp):
    orig = irk.make_field

    def mf(m, interval):
        tr = -Fraction(m[1])
        lo, hi = (Fraction(x) for x in interval)
        return orig(m, [str(tr - hi), str(tr - lo)])
    mp.setattr(irk, "make_field", mf)


DROPPED = {
    # name: (fault, primary verdict on REAL); the comment says why it proves nothing about the re-check
    "Field.sign negated": (_sign_negated, "VERIFIED"),                   # every Sturm sign flips: counts unchanged
    "Sturm count + 1": (_pcount_plus_one, "UNKNOWN"),                    # every literal has many candidates
    "field mul loses m_0": (_mul_no_m0, "UNKNOWN"),                      # the membership check q(e) = 0 fails
    "generator conjugate": (_generator_conjugate, "UNKNOWN"),            # the membership enclosure check fails
}


@pytest.mark.parametrize("name", list(DROPPED))
def test_dropped_faults(monkeypatch, name):
    fault, want = DROPPED[name]
    fault(monkeypatch)
    v = decide(REAL)
    assert v["verdict"] == want, v.get("reason")


def test_root_index_certificate_only(monkeypatch):
    """_root_index off by one: the verdict is unchanged (the field is built from the interval, not the index), so
    it is not counted; the re-check still rejects the certificate at check 2."""
    orig = identify._root_index
    monkeypatch.setattr(identify, "_root_index", lambda c, lo: (lambda r: (r[0] + 1, r[1]))(orig(c, lo)))
    v = decide(REAL)
    monkeypatch.undo()
    assert v["verdict"] == "VERIFIED"
    out = R.recheck(REAL, v)
    assert out["status"] == "FAILED" and "root index" in out["reason"], out


def test_doc_first_line():
    n = len(CASES)
    k = sum(1 for c in CASES.values() if c[5] == "FAILED")
    first = DOC.read_text(encoding="utf-8").splitlines()[0]
    assert first == f"Of {n} planted faults that change identify.py's verdict, the re-check catches {k}.", first
