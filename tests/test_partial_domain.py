"""A denominator D that vanishes at SOME states only (uR - uL, uR, lam*uR, a negative power of one of them). The
scheme as written is then defined on part of the state space, and a verdict is a statement about that part:

  P1  an exact VERIFIED or REFUTED reached after cancelling or clearing such a denominator carries the line
      "every denominator the spec writes is non-zero: ..." naming the denominators (or the checker answers
      UNKNOWN); a refuting witness lies where they are all non-zero;
  P2  a floating-point study never answers REFUTED_EMPIRICALLY, SUSPICIOUS or NOT_REFUTED from a NaN, an infinity
      or an exception: a study that reaches a state where a written denominator is 0 answers UNKNOWN and says so;
  P3  `schemes.check` raises on no spec whose expressions parse;
  P4  the line of P1 may restrict what a claim does not quantify over (dt/dx, a parameter, a domain the spec
      declares), never the claim's own quantifier: with a denominator in a state variable, a check about every
      state or all data does not answer VERIFIED. Since the amendment of 2026-12-01 (docs/spec-format.md,
      benchmark/READING_POLICY_PREREG.md section 11) such a row, VERIFIED or REFUTED, is MALFORMED when the
      denominator is exactly 0 at a rational state (`schemes.undefined_state`; the state is the witness and
      replays exactly); UNKNOWN, with what holds where the denominator is non-zero, only when no such state is
      found. A stated identity is, by its reading, a claim about the states where it is defined.

tests/test_division_by_zero.py is the neighbouring file (D identically zero: every answer UNKNOWN). The probes
here put `base + 1/D` or `base*(D/D)` into a field of a spec whose claims are otherwise decided; the second is
equal to the base wherever it is defined, so careless algebra (cancel D) and careless arithmetic (0/0 = NaN, read
as a failure) both show.

The open cases. The first six tests were committed before any fix (the commit whose subject begins "Denominators
that vanish at some states: the open cases on main"; no id here, a rebase changes it) with xfail(strict) markers
whose reasons state what the code answered then: a false REFUTED_EMPIRICALLY from a NaN, two silent
cancellations, three exceptions out of `schemes.check`. Each fix removed its marker; the reasons are in that
commit. Then the table (PROBES x the 48 fields of the neighbouring file) and tests of the pieces.

What is not covered. Only verdicts decided in Python are asked. A claim decided by a Lean certificate states its
own hypotheses in the Lean statement and is not asked here (when Lean replays an order claim, the detail with
the assumption is replaced by the Lean meaning). `defined.denominators` sees divisions only: log(u) at u <= 0, a
root of a negative number, and a denominator inside a limiter or flux the spec names without spelling it out are
not listed. The line names the denominators of the whole spec, not those of the one row; so does P4: a state
denominator in one field makes every for-all row of the report UNKNOWN, also a row that does not read the field
(a stated Q*(uL/uL) takes consistency and conservation with it). A sum of parameters (1 - lam) counts as reached:
only a monomial is known to be non-zero. A REFUTED row of a
check that does not test its witness is UNKNOWN when the spec divides by a state (see
`schemes.WITNESS_WHERE_DEFINED`): a refutation that was right is lost there.

`uv run python tests/test_partial_domain.py [case ...]` prints the table (case x probe -> answer)."""

from __future__ import annotations

import re

import pytest

import test_division_by_zero as Z
from test_division_by_zero import CASES, FLUX, STUDIES, _get, _json, _set
from conftest import scheme_rows

BURGERS, SHALLOW = "specs/generated/burgers/rusanov.json", "schemes/systems/shallow-water-rusanov.json"
SMOOTH = "schemes/limiters/broken-advection-minmod-second-order.json"
UPDATE_MAP = "benchmark/variational/oscillator-symplectic-euler-map.json"
LINE = "every denominator the spec writes is non-zero: "
NOT_DECIDED = "the spec divides by {d}, a state variable the claim's data reach; the claim as stated is not decided"
ILL_POSED = ("ill-posed: the claim is about every state, and the spec is undefined at some of them: it divides by {d}, "
             "which is 0 at {s} (exact: ")


def probed(rel: str, path, change, studies: bool = False) -> dict:
    """The spec with change(base) in the field at `path`, without the smooth-problem convergence study (minutes)
    and, unless `studies`, without the blocks that only ask for a grid study."""
    spec = _json(rel)
    spec = {k: v for k, v in _set(spec, path, change(_get(spec, path))).items() if k != "test"}
    if not studies:
        spec["claims"] = {k: v for k, v in spec.get("claims", {}).items() if k not in STUDIES}
    return spec


def plus(term: str):
    return lambda base: f"({base}) + {term}"


def times(factor: str):
    return lambda base: f"({base})*({factor})"


def _row(rep: dict, check: str) -> dict:
    return next(r for r in rep["checks"] if r["check"] == check)


def test_a_removable_singularity_is_not_refuted_by_a_nan():
    """Shallow water, Rusanov, depth flux B*(D/D) with D = hR - hL: equal to B wherever it is defined, so nothing
    it does on a grid can refute what B satisfies."""
    from physverify import schemes
    rep = schemes.check(probed(SHALLOW, FLUX + (0,), times("(hR - hL)/(hR - hL)"), studies=True))
    row = _row(rep, "depth_positivity")
    assert row["status"] == "UNKNOWN" and "undefined at a state the study reaches" in row["detail"]
    assert {v["claim"]: v["verdict"] for v in rep["claims"]}["positive_depth_under_cfl"] == "UNKNOWN"


def test_a_cancelled_denominator_is_named_scalar_scheme():
    """A factor D/D in the numerical flux. D = lam (dt/dx, which no claim quantifies over as a state): every
    exact row keeps its verdict and names lam. D = uR, a state: the rows that were VERIFIED with the line naming
    uR (this test, before the quantifier rule) were UNKNOWN under the rule and are MALFORMED since the
    amendment of 2026-12-01 (the spec has no value at uR = 0, a state the claims quantify over: ill-posed input,
    with that state as the witness); the detail still says what holds where uR is non-zero."""
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, FLUX, times("lam/lam")))
    exact = [r for r in rep["checks"] if r["status"] in ("VERIFIED", "REFUTED")]
    assert {r["check"] for r in exact if r["status"] == "VERIFIED"} >= {"consistency", "conservation"}
    assert all(LINE + "lam" in r["assumptions"] for r in exact), [r["check"] for r in exact if LINE + "lam" not in r["assumptions"]]
    rep = schemes.check(probed(BURGERS, FLUX, times("uR/uR")))
    assert not [r["check"] for r in rep["checks"] if r["status"] == "VERIFIED"]
    for c, held in (("consistency", "F(u,u) - f(u) normalizes to 0"), ("conservation", "update telescopes: ")):
        r = _row(rep, c)
        assert r["status"] == "MALFORMED" and r["detail"].startswith(ILL_POSED.format(d="uR", s="uR = 0"))
        assert "What it found there: " + held in r["detail"] and r["witness"] == {"denominator": "uR", "state": {"uR": "0"}}


def test_a_cancelled_denominator_is_named_update_map():
    from physverify import variational as V
    spec = _json(UPDATE_MAP)
    U = V.load(_set(spec, ("update", 0, "p"), f"({spec['update'][0]['p']})*(q/q)"))
    r = V.judge_order(U, U.claims[2])
    assert r.verdict == "UNKNOWN" and "q" in r.detail, (r.verdict, r.detail)
    U = V.load(_set(spec, ("update", 0, "p"), f"({spec['update'][0]['p']})*(h/h)"))       # the step: a parameter
    r = V.judge_order(U, U.claims[2])
    assert r.verdict == "VERIFIED" and r.detail.endswith("; assumes: " + LINE + "h"), (r.verdict, r.detail)


def test_no_crash_truncation_smooth_data():
    from physverify import schemes
    rep = schemes.check(probed(SMOOTH, FLUX, plus("1/uR")))
    assert _row(rep, "truncation_smooth_data")["status"] == "UNKNOWN"


def test_no_crash_entropy_stability():
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, FLUX, plus("1/uR")))
    assert _row(rep, "entropy_stability")["status"] == "UNKNOWN"


def test_no_crash_rh_speed():
    from physverify import schemes
    spec = probed(BURGERS, ("pde", "flux"), plus("1/u"), studies=True)
    spec["claims"] = {k: v for k, v in spec["claims"].items() if k != "entropy_rarefaction"}
    rep = schemes.check(spec, (100, 200))
    assert _row(rep, "shock_speed")["status"] == "UNKNOWN"


# Three checkers that ended `schemes.check` with ZeroDivisionError before `_run` (an evaluation at a state where
# a negative power of a state divides by 0) and had only the table below as their test. Each call here still
# raises inside the checker when it is called directly; `schemes.check` gives an UNKNOWN row with the check's
# name, and the named claim that rests on it is not decided by it.

NOT_DECIDED_DIV = "not decided: a division by zero in exact arithmetic"


def test_no_crash_monotonicity():
    """A non-conservative Burgers update plus u0^(-2), monotone CFL bound claimed: the witness search evaluates
    H at a state with u0 = 0."""
    from physverify import schemes
    spec = probed("specs/generated/burgers/broken-nonconservative.json", ("scheme", "update"), plus("u0^(-2)"))
    spec["claims"]["monotone_cfl"] = "1"
    spec["named_claims"] = ["monotone_under_cfl"]
    with pytest.raises(ZeroDivisionError):
        schemes.checks.monotonicity(spec)
    rep = schemes.check(spec)
    row = _row(rep, "monotonicity")
    assert (row["status"], row["detail"]) == ("UNKNOWN", NOT_DECIDED_DIV)
    (v,) = rep["claims"]
    assert v["verdict"] == "UNKNOWN" and [e["check"] for e in v["evidence"]] == ["monotonicity"]


def test_no_crash_steady_nonentropy_step():
    """Burgers with Rusanov, PDE flux plus u^(-2): the search for a steady non-entropy step evaluates f' at
    u = 0."""
    from physverify import schemes
    spec = probed(BURGERS, ("pde", "flux"), plus("u^(-2)"))
    spec["named_claims"] = ["selects_entropy_solution"]
    with pytest.raises(ZeroDivisionError):
        schemes.checks.steady_nonentropy_step(spec)
    rep = schemes.check(spec)
    row = _row(rep, "steady_nonentropy_step")
    assert (row["status"], row["detail"]) == ("UNKNOWN", NOT_DECIDED_DIV)
    (v,) = rep["claims"]
    assert v["verdict"] not in ("VERIFIED", "REFUTED")
    assert "steady_nonentropy_step NECESSARY UNKNOWN -> UNKNOWN" in schemes.render(spec, rep)


def test_no_crash_steady_nonentropy_step_semidiscrete():
    """The same flux, the method-of-lines check."""
    from physverify import schemes
    spec = probed(BURGERS, ("pde", "flux"), plus("u^(-2)"))
    spec["named_claims"] = ["selects_entropy_solution_semidiscrete"]
    with pytest.raises(ZeroDivisionError):
        schemes.checks.steady_nonentropy_step_semidiscrete(spec)
    rep = schemes.check(spec)
    row = _row(rep, "steady_nonentropy_step_semidiscrete")
    assert (row["status"], row["detail"]) == ("UNKNOWN", NOT_DECIDED_DIV)
    (v,) = rep["claims"]
    assert v["verdict"] == "UNKNOWN"
    assert "steady_nonentropy_step_semidiscrete NECESSARY UNKNOWN -> UNKNOWN" in schemes.render(spec, rep)


# ---------------------------------------------------------------- the claim's own quantifier
# A verdict may not shrink the set the claim quantifies over. "Converges for all smooth data" with the line
# "every denominator the spec writes is non-zero: uL" under the word VERIFIED is a narrower sentence: smooth data
# reach u = 0. The line may restrict what the claim does not quantify over (dt/dx, a parameter, a domain the spec
# declares); a denominator in a state variable under a for-all-states claim leaves the claim undecided.

@pytest.mark.parametrize("rel", ("schemes/advection-lax-friedrichs.json", "schemes/advection-lax-wendroff.json"))
def test_a_verdict_does_not_shrink_the_claims_quantifier(rel):
    from physverify import schemes
    spec = _json(rel)
    spec["test"]["grids"] = [25, 50, 100]
    assert {v["claim"]: v["verdict"] for v in schemes.check(spec)["claims"]}["converges_order_p"] == "VERIFIED"
    rep = schemes.check(_set(spec, FLUX, f"({spec['scheme']['numerical_flux']})*(uL/uL)"))
    why = ILL_POSED.format(d="uL", s="uL = 0")
    assert not [r["check"] for r in rep["checks"] if r["status"] == "VERIFIED"]
    assert not [v["claim"] for v in rep["claims"] if v["verdict"] == "VERIFIED"]
    row = _row(rep, "truncation_order")
    assert row["status"] == "MALFORMED" and row["witness"] == {"denominator": "uL", "state": {"uL": "0"}}
    assert row["detail"].startswith(why) and "What it found there: e_0..e_" in row["detail"]
    v = next(v for v in rep["claims"] if v["claim"] == "converges_order_p")
    assert v["verdict"] == "MALFORMED" and why in v["detail"]
    assert "[MALFORMED] (converges_order_p)" in schemes.render(spec, rep)


@pytest.mark.parametrize("factor", ("uR/uR", "(lam*uR)/(lam*uR)", "(uR - uL)/(uR - uL)",
                                    "(uR - 2*uL + 1/3)*(uR - 2*uL + 1/3)^(-1)", "(uL*uR - 1)/(uL*uR - 1)"))
def test_the_witness_of_a_partial_domain_replays_exactly(factor):
    """The amendment of 2026-12-01: a for-all row on a spec that divides by a state variable is MALFORMED with a
    witness state. Replayed here without the search: the state's values put into the denominator as written
    (parsed again from the witness's text) give an expression whose normal form is the zero polynomial, and the
    spec's flux, evaluated at that state with a value for lam, raises ZeroDivisionError. A monomial denominator
    keeps consistency and conservation in the fragment, so their rows are the MALFORMED ones; a sum leaves them
    UNKNOWN (outside the fragment), and the rule has no exact row to replace."""
    from fractions import Fraction
    from physverify import defined, schemes
    from physverify.expr import lit, parse, substitute
    spec = probed(BURGERS, FLUX, times(factor))
    text, found = schemes.undefined_state(spec)
    w = {"denominator": text, "state": {v: str(q) for v, q in found.items()}}
    rows = [r for r in schemes.check(spec)["checks"] if r["status"] == "MALFORMED"]
    if factor in ("uR/uR", "(lam*uR)/(lam*uR)"):
        assert {r["check"] for r in rows} >= {"consistency", "conservation"}
    assert all(r["witness"] == w for r in rows)
    state = {v: Fraction(q) for v, q in w["state"].items()}
    assert defined.vanishes_at(parse(w["denominator"]), state)
    point = {"lam": lit(Fraction(1, 2)), "uL": lit(5), "uR": lit(7), **{v: lit(q) for v, q in state.items()}}
    with pytest.raises(ZeroDivisionError):
        _eval(substitute(parse(factor), point))          # the factor as the spec writes it (Rusanov's abs aside)


def _eval(e):
    """Exact value of a closed expression of + - * / and integer powers (ZeroDivisionError at a zero divisor)."""
    from fractions import Fraction
    k, a = e.kind, e.args
    if k == "lit":
        return e.q
    if k == "neg":
        return -_eval(a[0])
    if k in ("add", "sub", "mul", "div"):
        x, y = _eval(a[0]), _eval(a[1])
        return {"add": x + y, "sub": x - y, "mul": x * y}[k] if k != "div" else x / y
    if k == "powi":
        return Fraction(_eval(a[0])) ** int(e.q)
    raise ValueError(k)


def test_a_denominator_without_a_rational_zero_keeps_the_old_answer():
    """No rational zero found (uR^2 + 1 has none): `undefined_state` finds no state where the spec is undefined, so
    the spec is not called ill-posed, and no row of the report is VERIFIED or MALFORMED."""
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, FLUX, times("(uR^2 + 1)/(uR^2 + 1)")))
    assert schemes.undefined_state(probed(BURGERS, FLUX, times("(uR^2 + 1)/(uR^2 + 1)"))) is None
    assert not [r["check"] for r in rep["checks"] if r["status"] in ("VERIFIED", "MALFORMED")]


def test_the_quantifier_table_covers_the_exact_checks():
    """`schemes.QUANTIFIES` says of every exact check of the trusted table what it quantifies over, and of no
    other name. The checks that look for one witness never answer VERIFIED on a committed scheme spec."""
    from pathlib import Path
    from physverify import schemes
    C = schemes.claims
    assert set(schemes.QUANTIFIES) == {c for c, g in C.GUARANTEE.items() if g == C.EXACT}
    assert set(schemes.PROVES_ITS_DENOMINATORS) <= set(schemes.QUANTIFIES)
    assert {k for k, _ in schemes.QUANTIFIES.values()} == {schemes.FOR_ALL, schemes.ONE, schemes.LISTED,
                                                           schemes.WHERE_DEFINED}
    # the one claim kind whose own reading leaves out the states where a denominator is 0
    from physverify import claimkinds
    own = [k for k, (kind, _) in schemes.QUANTIFIES.items() if kind == schemes.WHERE_DEFINED]
    assert own == ["stated_identity"] and "with every denominator non-zero" in str(claimkinds.KINDS["stated_identity"])
    one = {c for c, (k, _) in schemes.QUANTIFIES.items() if k == schemes.ONE}
    src = "".join(p.read_text() for p in (Path(schemes.__file__).parent).glob("*.py"))
    for c in one:                       # no `result("<check>", VERIFIED` anywhere in the checkers
        assert not re.search(r'result\(\s*"' + c + r'",\s*VERIFIED', src), c


def test_what_counts_as_a_state_variable():
    """`schemes.reached`: the written denominators a for-all claim cannot assume away. dt/dx (lam, nu), a named
    constant of the spec, the depth of shallow water (its domain says h > 0) and the Fourier variable of a
    stated amplification factor are not states; a stencil value, a sum (also a sum of parameters: only a
    monomial is known to be non-zero) and an unknown symbol are."""
    from physverify import schemes
    assert schemes.reached(_json("schemes/advection-lax-friedrichs.json")) == []                     # 2 * lam
    assert schemes.reached(_json(SHALLOW)) == []                                                     # h, hL, hR
    assert schemes.reached(_json("schemes/identity/amplification-upwind.json")) == []                # z
    assert schemes.reached(_json("schemes/identity/viscosity-lax-friedrichs.json")) == []            # 2 * lam, lam
    assert schemes.reached(probed(BURGERS, FLUX, plus("1/(lam*uR)"))) == ["lam * uR"]
    assert schemes.reached(probed(BURGERS, FLUX, plus("1/(1 - lam)"))) == ["1 - lam"]
    assert schemes.reached(probed(BURGERS, FLUX, plus("1/z"))) == ["z"]                   # no amplification form here
    assert schemes.reached(probed(SHALLOW, FLUX + (0,), times("(hR - hL)/(hR - hL)"))) == ["hR - hL"]
    assert schemes.reached(probed(SHALLOW, FLUX + (0,), times("mL/mL"))) == ["mL"]
    spec = probed("schemes/advection-upwind.json", FLUX, times("a/a"))                    # a is in params: a number
    assert schemes.partial_domain(spec) == ([], [])


def test_a_stated_identity_is_a_claim_about_the_states_where_it_is_defined():
    """The reading of `stated_identity` is "for all states in the stated domain with every denominator non-zero":
    the claim's own quantifier leaves out the zeros of a denominator, so the rule has nothing to take from it.
    The Lax-Friedrichs viscosity coefficient written Q*(uL/uL) is VERIFIED with the line naming uL; the other
    exact rows of the same report, which are about every state, are not."""
    from physverify import schemes
    spec = _json("schemes/identity/viscosity-lax-friedrichs.json")
    rep = schemes.check(_set(spec, Z.IDENT + ("Q",), f"({spec['claims']['stated_identity']['Q']})*(uL/uL)"))
    row = _row(rep, "stated_identity")
    assert row["status"] == "VERIFIED" and _line(row["assumptions"]).endswith("uL")
    assert {v["claim"]: v["verdict"] for v in rep["claims"]} == {"stated_identity": "VERIFIED"}
    assert _row(rep, "consistency")["status"] == _row(rep, "conservation")["status"] == "MALFORMED"


def test_a_declared_domain_or_a_parameter_keeps_the_verdict():
    """What the assumption line may still restrict. Shallow water divides by h, and its domain says h > 0: the
    exact rows stay VERIFIED with the line. So does Lax-Friedrichs, which divides by 2*lam. A denominator in
    the momentum, which the domain does not bound away from 0, leaves the for-all rows undecided."""
    from physverify import schemes
    rep = schemes.check(probed(SHALLOW, FLUX + (0,), plus("0")))
    ok = {r["check"] for r in rep["checks"] if r["status"] == "VERIFIED"}
    assert ok >= {"hyperbolicity", "consistency", "conservation", "depth_positivity_exact"}
    assert all(_line(r["assumptions"]) for r in rep["checks"] if r["status"] == "VERIFIED")
    rep = schemes.check(probed(SHALLOW, FLUX + (0,), times("mL/mL")))
    assert not [r["check"] for r in rep["checks"] if r["status"] == "VERIFIED"]
    assert _row(rep, "conservation")["detail"].startswith(ILL_POSED.format(d="mL", s="mL = 0"))
    rep = schemes.check(probed("schemes/advection-lax-friedrichs.json", FLUX, plus("0")))
    assert {r["check"] for r in rep["checks"] if r["status"] == "VERIFIED"} >= {"consistency", "truncation_order", "von_neumann"}


def test_an_order_verdict_does_not_shrink_the_claims_quantifier_update_map():
    from physverify import variational as V
    spec = _json(UPDATE_MAP)
    U = V.load(_set(spec, ("update", 0, "p"), f"({spec['update'][0]['p']})*(q/q)"))
    r = V.judge_order(U, U.claims[2])
    assert r.verdict == "UNKNOWN" and r.detail.startswith(NOT_DECIDED.format(d="q") + ". What holds: ")
    assert V.judge_order(V.load(spec), V.load(spec).claims[2]).verdict == "VERIFIED"


# ---------------------------------------------------------------- the table: PROBES x CASES
# The cases of tests/test_division_by_zero.py (48 fields; the 36 scheme specs asked two ways). What the code
# answered for each cell before the policy was implemented is not kept here; it is in the report of the work
# and can be had again by running this file's table on the commit before the first fix (see the module docstring).

# name: (D, written as the term 1/D, written as the factor D/D); x the case's variable, y a second one (the
# constant 1 where the field has no second variable), c a symbol that is not a state (dt/dx for a scheme, the
# step h for an integrator)
PROBES = {
    "sum of states": ("(y - x)", "1/(y - x)", "(y - x)/(y - x)"),
    "single variable": ("x", "1/x", "x/x"),
    "parameter times state": ("c*x", "1/(c*x)", "(c*x)/(c*x)"),
    "sum, negative power": ("(y - x)", "(y - x)^(-1)", "(y - x)*(y - x)^(-1)"),
    "single variable, negative power": ("x", "x^(-2)", "x^2*x^(-2)"),
}
PARTNER = {"uL": "uR", "u0": "up1", "hL": "hR", "v0": "v1", "x_0": "x_1", "q": "p"}
EXACT_DECIDED = ("VERIFIED", "REFUTED", "INCONSISTENT")
# The case variables that are no state: dt/dx (lam, nu = a*lam) and the depth of shallow water, which the stated
# domain keeps positive. A probe whose D is a monomial in one of them and in c (dt/dx, or the step h) is non-zero
# on everything a claim quantifies over, so VERIFIED with the line is allowed there. In every other cell D is 0 at
# a state the claims reach (a sum counts: only a monomial is known to be non-zero), and no result may be VERIFIED.
NOT_A_STATE = ("lam", "nu", "h", "hL")
MONOMIAL = ("single variable", "parameter times state", "single variable, negative power")
# A stated identity is, as its claim kind is read, a statement about the states where every denominator is
# non-zero: VERIFIED with the line is that claim, whatever the denominator.
OWN_QUANTIFIER = ("stated_identity", "claim stated_identity")
STUDY_DECIDED = ("REFUTED_EMPIRICALLY", "NOT_REFUTED", "SUSPICIOUS")
SMALL = (100, 200)        # grids of the Riemann studies here: the policy is about what a study does, not its resolution
# Results that need no assumption line. The limiter-class check proves every denominator of a bound positive on
# its piece, or rejects the spec. The interval replay of a trajectory divides only by an interval that excludes 0
# (enclosure.Unsafe otherwise), so its verdict is about a trajectory on which the theory is defined.
PROVEN_NONZERO = ("limiter_class", "claim tvd_limiter_class", "0 enclosure")


def variants(case):
    """(probe, context, expression) for the case's field."""
    base, x = _get(Z._spec(case), case[2]), case[3]
    rel = next((r for r in (" >= ", " <= ", " = ", " > ", " < ") if r in base), None)
    head, base = (base.split(rel, 1)[0] + rel, base.split(rel, 1)[1]) if rel else ("", base)
    names = {"x": x, "y": PARTNER.get(x, "1"), "c": "h" if case[0] is Z.order else "lam"}
    put = lambda t: re.sub(r"\b[xyc]\b", lambda m: names[m.group()], t)
    for name, (_, term, factor) in PROBES.items():
        yield name, "+", f"{head}({base}) + {put(term)}"
        yield name, "*", f"{head}({base})*({put(factor)})"


# how each entry point is asked; every answer: {result: (verdict, its line about denominators or None, detail)}

def _line(texts) -> str | None:
    return next((t[t.index(LINE):] for t in texts if LINE in t), None)


def _rows(rep: dict) -> dict:
    return {**{"claim " + v["claim"]: (v["verdict"], _line(v["assumes"]), v["detail"]) for v in rep["claims"]},
            **{r["check"]: (r["status"], _line(r["assumptions"]), r["detail"]) for r in rep["checks"]}}


def scheme(spec: dict) -> dict:
    """physverify.schemes.check without the smooth-problem convergence study; the Riemann studies on SMALL."""
    from physverify import schemes
    return _rows(schemes.check({k: v for k, v in spec.items() if k != "test"}, SMALL, SMALL, SMALL))


def exact_checks(spec: dict) -> dict:
    """The exact rows, and the named claims judged from them alone (no grid study is run)."""
    from physverify import schemes
    spec = {k: v for k, v in spec.items() if k != "test"}
    spec["claims"] = {k: v for k, v in spec.get("claims", {}).items() if k not in STUDIES}
    if "riemann" in spec["claims"]:
        spec["claims"]["riemann"] = {**spec["claims"]["riemann"], "cases": []}
    rep = schemes.check(spec)
    exact = [r for r in rep["checks"] if schemes.claims.GUARANTEE.get(r["check"]) == schemes.claims.EXACT]
    return _rows({"checks": exact, "claims": schemes.claims.judge(spec.get("named_claims", []), exact)})


def reconstruction(spec: dict) -> dict:
    from physverify import reconstruction as R
    return {f"{i} {r['claim']}": (r["verdict"], _line([str(r.get("detail", ""))]), str(r.get("detail", "")))
            for i, r in enumerate(R.check(spec)["claims"])}


def order(spec: dict) -> dict:
    from physverify import kernel, variational as V
    obj = kernel.load_kernel(spec) if kernel.is_kernel(spec) else V.load(spec)
    out = {}
    for i, c in enumerate(obj.claims):
        if c.kind in V.ORDER_KINDS:
            r = V.judge_order(obj, c)
            out[f"{i} {c.kind}"] = (r.verdict, _line([r.detail]), r.detail)
    return out


def trajectory(spec: dict) -> dict:
    return {k: (v, None, "") for k, v in Z.trajectory(spec).items()}


ASK = {Z.scheme: scheme, Z.exact_checks: exact_checks, Z.reconstruction: reconstruction, Z.order: order,
       Z.trajectory: trajectory}


def answer(case, expr: str | None = None) -> dict:
    """What the entry point says with `expr` in the field (None: the spec as it is). A rejected spec is 'BAD SPEC'."""
    spec = Z._spec(case)
    try:
        out = ASK[case[0]](spec if expr is None else _set(spec, case[2], expr))
    except (ValueError, KeyError) as ex:        # Malformed, NotPolynomial, a bad-spec error
        if case[0] in (Z.scheme, Z.exact_checks):
            raise                               # P3: `schemes.check` rejects no spec whose expressions parse
        return {"spec": (f"BAD SPEC ({type(ex).__name__})", None, str(ex))}
    # an order claim of the same file about another quantity does not read the field: its verdict stands as it
    # is and names no denominator. A scheme row is never left out: every exact row of the report gets the line.
    return {k: v for k, v in out.items() if case[0] is not Z.order or k not in case[4]}


def faults(out: dict, d: str | None = None, reaches: bool = False) -> dict:
    """The answers the policy forbids. P1: an exact verdict without the assumption line, or with a line that
    does not name the probe's denominator `d`. P2: a study verdict whose own detail shows a NaN or an infinity.
    The quantifier rule, when the probe's denominator is 0 at a state the claims reach (`reaches`): VERIFIED."""
    bad = {}
    for k, (verdict, line, detail) in out.items():
        if verdict in EXACT_DECIDED and k not in PROVEN_NONZERO:
            if reaches and verdict == "VERIFIED" and k not in OWN_QUANTIFIER:
                bad[k] = f"VERIFIED although the spec divides by {d}, which is 0 at states the claim quantifies over"
            elif line is None:
                bad[k] = f"{verdict} without the assumption line"
            elif d is not None and d not in line[len(LINE):].split(", "):
                bad[k] = f"{verdict} with a line that does not name {d}: {line}"
        if verdict in STUDY_DECIDED and re.search(r"\b(nan|inf)\b", detail):
            bad[k] = f"{verdict} from a number that is not finite: {detail[:80]}"
    return bad


def written(case, probe: str) -> str:
    """The probe's denominator as the assumption line names it (`defined.denominators` of the probe term)."""
    from physverify.defined import denominators
    from physverify.expr import parse
    names = {"x": case[3], "y": PARTNER.get(case[3], "1"), "c": "h" if case[0] is Z.order else "lam"}
    (d,) = denominators(parse(re.sub(r"\b[xyc]\b", lambda m: names[m.group()], PROBES[probe][1])))
    return d


def reaches(case, probe: str) -> bool:
    """Is the probe's denominator 0 at a state the case's claims quantify over? (See NOT_A_STATE.)"""
    return not (case[3] in NOT_A_STATE and probe in MONOMIAL)


# The test asks each of the 48 fields once. The second way of asking the 36 scheme specs ("/ exact checks alone",
# which in the neighbouring file goes around the question `schemes.undefined`) is the same call here without the
# grid studies; the printed table has it, the test does not repeat it.
FIELDS = [name for name in CASES if not name.endswith("/ exact checks alone")]
WEAKER = (("REFUTED_EMPIRICALLY", "REFUTED"), ("NOT_REFUTED", "VERIFIED"))       # (with D/D, unchanged): same side


@pytest.mark.parametrize("name", FIELDS)
def test_partial_domain_table(name):
    """No exception (P3); no exact verdict without the line naming the probe's denominator (P1); no study
    verdict from a number that is not finite (P2); no VERIFIED in a cell whose denominator is 0 at a state the
    claims quantify over (the quantifier rule; `reaches`). With the factor D/D the answer is never one the base does not
    get: a removable singularity can make a result UNKNOWN, or leave a named claim with its empirical evidence
    only when the exact row is no longer counted (WEAKER), it cannot change VERIFIED into REFUTED or back.
    The trajectory is asked with the first probe only (an interval replay of ten days takes 10 s; its verdict
    needs no line, see PROVEN_NONZERO, so the other probes would only repeat 'no exception')."""
    case = CASES[name]
    base = answer(case)
    assert any(v in EXACT_DECIDED + STUDY_DECIDED for v, _, _ in base.values()), "the unchanged spec decides nothing"
    bad = {}
    for probe, ctx, expr in variants(case):
        if case[0] is Z.trajectory and probe != "sum of states":
            continue
        out = answer(case, expr)
        got = faults(out, written(case, probe), reaches(case, probe))
        if ctx == "*":
            got.update({k: f"{v[0]}, but the base has {base[k][0]}" for k, v in out.items()
                        if k in base and v[0] in EXACT_DECIDED + STUDY_DECIDED
                        and v[0] != base[k][0] and (v[0], base[k][0]) not in WEAKER})
        if got:
            bad[f"base {ctx} {probe}"] = got
    assert not bad


# ---------------------------------------------------------------- the pieces

def test_denominators_lists_what_is_written_and_is_not_a_constant():
    """`defined.denominators`: the right side of every quotient and the base of every negative power, as
    written, inside a square root or a function too; not the non-zero constants (2, 1/3, pi - 3)."""
    from physverify.defined import denominators
    from physverify.expr import parse
    assert denominators(parse("B*(uR/uR)")) == ["uR"]
    assert denominators(parse("m^2/h + g*h^2/2")) == ["h"]
    assert denominators(parse("(uL - uR)/(2*lam) + u/2 + u/(1/3) + 1/(pi - 3)")) == ["2 * lam"]
    assert denominators(parse("(hR - hL)^(-2) + x^(-1/2) + sqrt(1/y) + exp(1/(1/z))")) == ["hR - hL", "x", "y", "z", "1 / z"]
    assert denominators(parse("u^2/2 + sqrt(u^2) + log(u)")) == []          # log(u) at u <= 0 is not a division


def test_the_float_evaluator_stops_at_a_zero_denominator():
    """`convergence.evaluator` raises UndefinedState where a written denominator is 0 in some cell, before it
    divides: also for 1/(1/D), which floating point would read as 0, and for a denominator that is a plain
    number at run time (dt/dx). Elsewhere it returns what it returned before."""
    import numpy as np
    from physverify.expr import parse
    from physverify.schemes.convergence import UndefinedState, ev, evaluator
    u = {"uL": np.array([1.0, 2.0, 3.0]), "uR": np.array([2.0, 2.0, 5.0]), "lam": 0.5}
    for text, d in (("uL*((uR - uL)/(uR - uL))", "uR - uL"), ("uL + 1/(1/(uR - uL))", "uR - uL"),
                    ("uL + (uR - 2)^(-2)", "uR - 2"), ("uL/(lam - 1/2)", "lam - (1 / 2)")):
        with pytest.raises(UndefinedState, match="the denominator " + re.escape(d) + " is 0 there"):
            evaluator(parse(text))(u)
    for text in ("uL*(uR/uR)", "uL + 1/(lam*uR)", "(uL - uR)/(2*lam)"):
        assert np.array_equal(evaluator(parse(text))(u), ev(parse(text), u))


def test_the_order_studies_stop_at_an_undefined_state():
    """Upwind on the sine wave, flux B*(uL/uL): the first cell has u = sin(0) = 0, so the scheme has no value on
    the initial data; every order row is UNKNOWN with the reason (the denominator is named in the stencil's
    variables: uL at the interface i + 1/2 is u0). A denominator that never vanishes on the states the study
    reaches (uL - 2, |u| <= 1) leaves the study to decide from finite numbers, here against the claim."""
    from physverify.schemes import convergence
    spec = _json("schemes/advection-upwind.json")
    spec["test"]["grids"] = [25, 50, 100]
    flux = spec["scheme"]["numerical_flux"]
    rows = convergence.studies(_set(spec, FLUX, f"({flux})*(uL/uL)"))
    assert [r["check"] for r in rows] == ["order/combined", "order/space", "order/time"]
    assert all(r["status"] == "UNKNOWN" and r["detail"] == "the scheme is undefined at a state the study reaches: "
               "the denominator u0 is 0 there" for r in rows)
    rows = convergence.studies(_set(spec, FLUX, f"({flux}) + 1/(uL - 2)"))
    assert rows[0]["status"] == "REFUTED_EMPIRICALLY" and "nan" not in rows[0]["detail"]


def test_a_study_is_not_decided_when_the_pde_flux_has_no_value_at_a_state_of_its_reference_solution():
    """The studies compare a run with an exact solution of the PDE. With the PDE flux written f*(u/u) the normal
    form is f, but the flux has no value at u = 0, a state of the shock data (uR = 0) and of the rarefaction fan;
    before, both studies ran and answered NOT_REFUTED. For shallow water, a flux that normalises to the
    shallow-water one and writes a denominator other than h is not taken for it (a dam break has m = 0). A free
    symbol in the PDE flux is UNKNOWN too (it raised KeyError out of `schemes.check`)."""
    from physverify import schemes
    rep = schemes.check(probed(BURGERS, ("pde", "flux"), times("u/u"), studies=True), SMALL, SMALL)
    shock, fan = _row(rep, "shock_speed"), _row(rep, "entropy_rarefaction")
    assert shock["status"] == "UNKNOWN" and shock["detail"].endswith("it divides by 0 there (the denominator u)")
    assert fan["status"] == "UNKNOWN" and "this flux divides by u" in fan["detail"]
    rep = schemes.check(probed(BURGERS, ("pde", "flux"), plus("1/(lam*u)"), studies=True), SMALL, SMALL)
    assert _row(rep, "shock_speed")["detail"] == "the PDE flux has free symbols ['lam']: no Rankine-Hugoniot speed"
    rep = schemes.check(probed(SHALLOW, ("pde", "flux", 1), times("m/m"), studies=True), SMALL, SMALL, SMALL)
    assert {_row(rep, c)["status"] for c in ("depth_positivity", "riemann_l1", "depth_positivity_exact")} == {"UNKNOWN"}
    rep = schemes.check(probed(SHALLOW, ("pde", "flux", 1), times("h/h"), studies=True), SMALL, SMALL, SMALL)
    assert _row(rep, "depth_positivity")["status"] == "NOT_REFUTED"            # h > 0 is the stated domain


def test_an_error_that_is_not_finite_has_no_order():
    """An infinite or NaN error in the rows a verdict uses gives UNKNOWN (before: log(e0/inf) = log(0) raised
    ValueError, and log(inf/e1) = inf read as superconvergence, SUSPICIOUS)."""
    from physverify.schemes import convergence as C
    inf, nan = float("inf"), float("nan")
    good = [(25, 1e-1, 1e-1), (50, 5e-2, 5e-2), (100, 2.5e-2, 2.5e-2)]
    assert C.verdict(good, 1)[0] == C.NOT_REFUTED
    for bad in (inf, nan, 0.0):
        for k in (1, 2):
            rows = [r if i != k else (r[0], bad, r[2]) for i, r in enumerate(good)]
            assert C.verdict(rows, 1) == (C.UNKNOWN, "error vanished or is not finite"), (bad, k)
            assert C.table(rows, "N")


def test_a_riemann_study_is_not_decided_by_a_number_that_is_not_finite():
    """systems.riemann_studies: a run whose depth is NaN (here from a square root of a negative number, no
    denominator involved) is UNKNOWN in both rows; before, 'h <= 0 or not finite' refuted positivity."""
    from physverify.schemes import systems
    spec = probed(SHALLOW, FLUX + (0,), plus("sqrt(hL - 100)"), studies=True)
    pos, l1 = systems.riemann_studies(spec, (100, 200))
    assert (pos["status"], l1["status"]) == ("UNKNOWN", "UNKNOWN")
    assert "is not finite" in pos["detail"] and "refutes nothing" in pos["detail"]


def test_a_refuting_point_of_a_stated_identity_lies_where_the_stated_expression_is_defined():
    """The stated Q*(1/(1/uL)) is Q*uL where it is defined and has no value at uL = 0. The residual's
    denominator Dn does not show that (1/(1/uL) clears to uL), and the first point of the search with a
    non-zero residual has uL = 0. The search now also asks every written denominator to be non-zero."""
    from physverify.schemes import identity
    spec = _json("schemes/identity/broken-viscosity-lax-friedrichs.json")
    spec = _set(spec, Z.IDENT + ("Q",), f"({spec['claims']['stated_identity']['Q']})*(1/(1/uL))")
    r = identity.stated_identity(spec)
    assert r["status"] == "REFUTED" and r["witness"]["counterexample"]["point"]["uL"] != "0"
    lhs, rhs, _ = identity._sides(spec, "viscosity_form")
    N, Dn, _ = identity.reduced(identity._sub(lhs, rhs))
    dom = [(identity.P.var("lam"), identity.P.const(1), True)]
    names = identity.P.variables(N) | identity.P.variables(Dn)
    assert identity._witness(N, Dn, dom, names)[0]["uL"] == 0                       # what Dn != 0 alone allows
    written = identity._written_denominators(identity._sub(lhs, rhs))
    assert identity._witness(N, Dn, dom, names, written)[0]["uL"] != 0


def test_a_refutation_is_not_counted_when_its_witness_may_lie_where_the_spec_is_undefined():
    """`schemes.check`: a REFUTED row of a spec that divides by a state variable becomes UNKNOWN, with what was
    found kept in the detail, unless the check is known to refute only where the spec is defined (consistency,
    stated_identity). A denominator in lam alone, or in a variable the domain of a system declares positive,
    does not do this: the witness searches keep those non-zero."""
    from physverify import schemes
    wide = "schemes/limiters/broken-advection-superbee-wide-cfl.json"
    assert schemes.partial_domain(_json(wide)) == ([], [])
    assert _row(schemes.check(probed(wide, FLUX, plus("0"))), "tv_increase")["status"] == "REFUTED"
    row = _row(schemes.check(probed(wide, FLUX, times("uL/uL"))), "tv_increase")
    assert row["status"] == "UNKNOWN" and row["detail"].startswith(
        "not counted as a refutation: the spec divides by uL, which is 0 at some states, and this check does not "
        "test that its witness lies where the spec is defined. What it found: ")
    assert schemes.partial_domain(_json("schemes/advection-lax-friedrichs.json")) == (["2 * lam"], [])
    assert schemes.partial_domain(_json(SHALLOW)) == (["h", "(hL)^(2)", "(hR)^(2)", "hL", "hR"], [])
    assert schemes.partial_domain(probed(BURGERS, FLUX, plus("1/(lam*uR)"))) == (["lam * uR"], ["lam * uR"])


def test_a_refutation_printed_at_zero_cfl_is_not_counted_for_a_spec_that_divides_by_lam():
    """lam = dt/dx is taken to be non-zero at every witness, which we have not checked search by search. The
    one way we know to get lam = 0 is a range of nu = a*lam that starts at 0, refuted at nu = 0; a REFUTED row
    that prints such a point is UNKNOWN for a spec that divides by lam (Lax-Friedrichs: 1/(2*lam)). No committed
    spec does this; the rows here are made by hand."""
    from physverify import schemes
    from physverify.schemes import checks
    spec = _json("schemes/broken-advection-lax-friedrichs-wide-cfl.json")
    details = ("coefficient of up1 is -1/20 < 0 at nu = 11/10", "coefficient of up1 is -1 < 0 at nu = 0",
               "H decreases at lam = 0, state [1, 1, 1]", "|g|^2 = 2 > 1 at nu = 0.5 (lam = 0.5)")
    out = schemes._on_the_domain(spec, [checks.result("positivity", "REFUTED", "claim", d) for d in details])
    assert [r["status"] for r in out] == ["REFUTED", "UNKNOWN", "UNKNOWN", "REFUTED"]
    assert out[0]["assumptions"] == [LINE + "2 * lam"] and out[1]["detail"].startswith(
        "not counted as a refutation: the spec divides by 2 * lam, which is 0 at some states")
    plain = _json("schemes/advection-upwind.json")                     # divides by nothing: rows are left alone
    rows = [checks.result("positivity", "REFUTED", "claim", details[1])]
    assert schemes._on_the_domain(plain, rows) == rows


def test_a_row_made_after_a_late_exception_has_the_name_of_a_check(monkeypatch):
    """`schemes._run` turns a checker's late exception into an UNKNOWN row. The row was named after the Python
    function; for the functions whose rows have other names (`convergence.studies`: order/combined, ...;
    `systems.riemann_studies`: depth_positivity and riemann_l1; `shock.study`, `entropy.study`) that is no check
    name, so the named claims said "no check bearing on this claim was run". The rows now have the names the
    function would have returned (`schemes.ROWS_OF`). The exceptions here are raised by hand, inside each
    function, after its own handlers."""
    from physverify import schemes
    from physverify.schemes import convergence, entropy, shock, systems

    def boom(*a, **k):
        raise ZeroDivisionError

    spec = _json("specs/generated/burgers/lax-friedrichs.json")
    spec["test"]["grids"] = [25, 50]
    spec["claims"]["order"], spec["claims"]["order_l1"] = {"combined": 1, "space": 1, "time": 1}, {"combined": 1}
    spec["named_claims"] = ["converges_order_p", "converges_order_p_l1", "correct_shock_speed", "selects_entropy_solution"]
    monkeypatch.setattr(convergence, "_all_studies", boom)
    monkeypatch.setattr(shock, "rh_speed", boom)
    monkeypatch.setattr(entropy, "run", boom)
    rep = schemes.check(spec, SMALL, SMALL)
    rows = {r["check"]: r for r in rep["checks"]}
    for k in ("order/combined", "order/space", "order/time", "order_l1/combined", "shock_speed", "entropy_rarefaction"):
        assert rows[k]["status"] == "UNKNOWN" and rows[k]["detail"] == "not decided: a division by zero in exact arithmetic", k
    assert not {"studies", "study"} & set(rows)
    by = {v["claim"]: v for v in rep["claims"]}
    assert {e["check"] for e in by["converges_order_p"]["evidence"]} >= {"order/combined", "order/space", "order/time"}
    assert [e["check"] for e in by["converges_order_p_l1"]["evidence"]] == ["order_l1/combined"]
    assert all(v["detail"] != "no check bearing on this claim was run" for v in rep["claims"])

    monkeypatch.setattr(systems, "wave_speeds", boom)
    rep = schemes.check({k: v for k, v in _json(SHALLOW).items() if k != "test"}, SMALL, SMALL, SMALL)
    rows = {r["check"]: r for r in rep["checks"]}
    assert rows["depth_positivity"]["status"] == rows["riemann_l1"]["status"] == "UNKNOWN" and "riemann_studies" not in rows
    by = {v["claim"]: v for v in rep["claims"]}
    assert [e["check"] for e in by["converges_to_riemann_solution"]["evidence"]] == ["riemann_l1"]


def test_every_checker_the_report_runs_has_rows_named_in_the_claims_table(monkeypatch):
    """The names `schemes._run` would give the rows of each checker (after a late exception) are check names of
    the trusted table, for every checker any committed scheme, system or class spec asks for. No checker is run."""
    from pathlib import Path
    from physverify import schemes
    seen = {}

    def record(f, *args):
        seen[f.__module__, f.__name__] = schemes.rows_of(f, args[0])
        return []

    monkeypatch.setattr(schemes, "_run", record)
    root = Path(__file__).resolve().parent.parent
    paths = [p for _, p in scheme_rows()] + sorted((root / "benchmark" / "classes").glob("*.json"))
    for p in paths:
        spec = schemes.load(p)
        schemes._rows(spec, spec.get("named_claims", []), SMALL, SMALL, SMALL)
    assert len(seen) >= 30
    bad = {k: v for k, v in seen.items() if not v or any(n not in schemes.claims.GUARANTEE for n in v)}
    assert not bad


def test_a_refutation_at_zero_cfl_is_read_from_the_witness():
    """The same rule asked of the witness, not of the printed sentence. An update that divides by lam (the term
    (lam/lam - 1)*u0, which is 0 where it is defined) and has the coefficient -1/10 of up1 at every nu: with
    the range [0, 1] claimed, the first point the search of positivity tries is nu = 0, where lam = 0 and the
    update has no value. Since schemes/replay.py that witness is refused where it is made (the replay evaluates
    the update as written: UNKNOWN, "witness not confirmed by replay: no value at the point"); before, the row
    was REFUTED with violating_nu = 0 and this rule turned it into UNKNOWN. The verdict of `check` is UNKNOWN as
    it was. With the range [1/2, 1] the witness is at nu = 1/2 and the refutation stands. Rows made by hand: the
    positivity row as it was built before the replay (violating_nu = 0) is still caught by the rule; a witness
    at nu = 0 whose detail does not print it is caught; a witness at nu = 1/2 is not taken for one at 0 because
    the detail has the words 'nu = 0'."""
    from fractions import Fraction
    from physverify import schemes
    from physverify.schemes import checks
    spec = _json("benchmark/scheme-claims/specs/advection-upwind-update-form.json")
    spec = {k: v for k, v in spec.items() if k != "test"}
    spec["scheme"]["update"] = "u0 - lam*(u0 - um1) - (up1 - 2*u0 + um1)/10 + (lam/lam - 1)*u0"
    spec["named_claims"] = ["positive_under_cfl"]
    # Since the key-path batch (docs/FAULTS.md, 2026-12-01, the lost refutation of positivity) the search passes
    # over nu = 0, where the replay finds no value, and takes the next negative point of its grid: the coefficient
    # of um1, 2/3*nu - 1/10 (a = 3/2), at nu = 1/64. The refutation that was withdrawn (UNKNOWN, "witness not
    # confirmed by replay: no value at the point") now stands
    for rng, status, nu in ((["0", "1"], "REFUTED", Fraction(1, 64)), (["1/2", "1"], "REFUTED", Fraction(1, 2))):
        spec["claims"] = {"positive_cfl": rng}
        raw = checks.positivity(spec)
        assert raw["status"] == "REFUTED" and schemes.witness_cfl(raw["witness"]) == [nu]
        row = _row(schemes.check(spec), "positivity")
        assert row["status"] == status, (rng, row)
    assert row["assumptions"] == [LINE + "lam"]
    before = checks.result("positivity", "REFUTED", raw["claim"], "coefficient of up1 = -1/10 is -1/10 < 0 at nu = 0",
                           {**raw["witness"], "offending": "up1", "violating_nu": "0", "value": "-1/10"})
    assert schemes.witness_cfl(before["witness"]) == [0]
    assert [r["status"] for r in schemes._on_the_domain(spec, [before])] == ["UNKNOWN"]
    lf = _json("schemes/broken-advection-lax-friedrichs-wide-cfl.json")
    made = [checks.result("von_neumann", "REFUTED", "claim", "|g| > 1 at the left end of the range",
                          {"counterexample": {"nu": "0", "lam": "0", "z = cos(theta)": "1/2"}}),
            checks.result("von_neumann", "REFUTED", "claim", "|g| > 1; the range starts at nu = 0, the point is inside",
                          {"nu": "1*lam (a = 1)", "counterexample": {"nu": "1/2", "lam": "1/2"}}),
            checks.result("truncation_smooth_data", "REFUTED", "claim", "its dx^1 term is not 0",
                          {"rows": [{"cell": "a"}, {"cell": "b", "nu": "0"}]})]
    assert [r["status"] for r in schemes._on_the_domain(lf, made)] == ["UNKNOWN", "REFUTED", "UNKNOWN"]
    assert schemes.witness_cfl({"nu": "1*lam (a = 1)", "certificate": {"boxes": [{"nu": ["-1", "1"]}]}}) == []


def short(out: dict) -> str:
    """One line for the table: the decided results, with a * where the assumption line is present."""
    keep = {k: v + ("*" if line else "") for k, (v, line, _) in out.items()
            if v in EXACT_DECIDED + STUDY_DECIDED + ("EXCLUDED",) or v.startswith("BAD SPEC")}
    return ", ".join(f"{k}: {v}" for k, v in keep.items()) or "nothing decided"


def table(names=None):
    """case x probe -> answer; a crash is shown as CRASH (the test itself lets it raise)."""
    for name in names or CASES:
        case = CASES[name]
        lines = [f"### {name}  [{'.'.join(map(str, case[2]))}]", f"  unchanged -> {short(answer(case))}"]
        for probe, ctx, expr in variants(case):
            try:
                out = answer(case, expr)
                got = short(out) + "".join(f"\n      FAULT {k}: {v}" for k, v in
                                           faults(out, written(case, probe), reaches(case, probe)).items())
            except Exception as ex:                                  # noqa: BLE001 (the table shows crashes)
                got = f"CRASH {type(ex).__name__}: {str(ex)[:100]}"
            lines.append(f"  {'base + 1/D' if ctx == '+' else 'base*(D/D)':<10} D = {probe:<32} -> {got}")
        yield "\n".join(lines)


if __name__ == "__main__":
    import sys
    import time
    for block in table(sys.argv[1:] or None):
        print(block, f"\n  ({time.process_time():.0f} s of CPU so far)", flush=True)
