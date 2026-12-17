"""An expression that divides by something identically zero is defined at no state, so no claim about it can be
decided: every entry point that takes an expression from a spec must answer UNKNOWN (or reject the spec), never
VERIFIED and never REFUTED, whatever the spelling of the zero denominator.

Table-driven: SPELLINGS x CASES. A spelling J is put into a field of a spec whose claims are otherwise decided
(base + J; base * J too when careless algebra reads J as 1). Careless algebra reads some of them as 0
(`1/((x - x)^(-1))` as x - x) or as 1 (`(x - x)/(x - x)`), which would leave the base verdict standing: that is
the fault this file is about (found in harten._rational, whose negative-power branch had no division-by-0 check).

What the count means. The table has 84 cases: 48 fields, 36 of them (the scheme specs) asked two ways, through
`schemes.check` and with the exact checks alone. 84 is the size of the table, not a count of wrong answers; how
many of the cases were answered wrongly before the fix was not recorded.

How the first fault was found. While writing the test that kills the mutation survivor
`physverify/schemes/harten.py:108:31:const_minus1`, an automated language-model session tried the neighbouring
spelling without the square root on the unmutated code and got VERIFIED.

Only verdicts decided in Python are covered here. The claims decided by a Lean certificate (derivations,
conserved quantities, discrete Euler-Lagrange equations, exact conservation of an update map, a law against an
evidence box) put "no junk value" inside the Lean statement and are exercised in tests/test_lean.py.

`uv run python tests/test_division_by_zero.py [case ...]` prints the table (case x spelling -> answer)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from conftest import scheme_rows

ROOT = Path(__file__).resolve().parents[1]

# name: (the expression in the variable x, what careless algebra makes of it: None, 0 or 1)
SPELLINGS = {
    "1/0": ("1/0", None),
    "1/(1-1)": ("1/(1 - 1)", None),
    "1/(x-x)": ("1/(x - x)", None),
    "0^(-1)": ("0^(-1)", None),
    "(x-x)^(-1)": ("(x - x)^(-1)", None),
    "(x-x)^(-2)": ("(x - x)^(-2)", None),
    "1/((x-x)^1)": ("1/((x - x)^1)", None),
    "1/sqrt((x-x)^2)": ("1/sqrt((x - x)^2)", None),
    "sqrt((x-x)^(-2))": ("sqrt((x - x)^(-2))", None),
    "1/(x*x-x^2)": ("1/(x*x - x^2)", None),                      # zero only after simplification
    "1/(1/(x-x))": ("1/(1/(x - x))", 0),                         # nested
    "1/((x-x)^(-1))": ("1/((x - x)^(-1))", 0),                   # the spelling of the original fault
    "((x-x)^(-1))^(-1)": ("((x - x)^(-1))^(-1)", 0),
    "0/(x-x)": ("0/(x - x)", 0),
    "0*(1/(x-x))": ("0*(1/(x - x))", 0),
    "(x-x)*(x-x)^(-1)": ("(x - x)*(x - x)^(-1)", 0),
    "(x-x)/(x-x)": ("(x - x)/(x - x)", 1),
    "(1/(x-x))^0": ("(1/(x - x))^0", 1),
    "(x-x)^(-1)/(x-x)^(-1)": ("(x - x)^(-1)/(x - x)^(-1)", 1),
}
DECIDED = ("VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY", "NOT_REFUTED", "SUSPICIOUS", "INCONSISTENT", "EXCLUDED")


def variants(base: str, x: str):
    """(spelling, context, expression): the base expression of a field with one undefined term put in."""
    rel = next((r for r in (" >= ", " <= ", " = ", " > ", " < ") if r in base), None)
    head, base = (base.split(rel, 1)[0] + rel, base.split(rel, 1)[1]) if rel else ("", base)   # a condition: its right side
    for name, (text, naive) in SPELLINGS.items():
        j = text.replace("x", x)
        yield name, "+", f"{head}({base}) + {j}"
        if naive == 1:
            yield name, "*", f"{head}({base})*({j})"


def _get(spec, path):
    for k in path:
        spec = spec[k]
    return spec


def _set(spec, path, value):
    spec = copy.deepcopy(spec)
    _get(spec, path[:-1])[path[-1]] = value
    return spec


def _json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text())


# ---------------------------------------------------------------- how each entry point is asked

def _verdicts(rep: dict) -> dict:
    return {**{"claim " + v["claim"]: v["verdict"] for v in rep["claims"]},
            **{r["check"]: r["status"] for r in rep["checks"]}}


def scheme(spec: dict) -> dict:
    """physverify.schemes.check as the command line runs it (without the smooth-problem convergence study, which
    takes minutes; the shock, rarefaction and Riemann studies run): every named claim and raw check."""
    from physverify import schemes
    return _verdicts(schemes.check({k: v for k, v in spec.items() if k != "test"}))


STUDIES = ("shock_speed", "entropy_rarefaction")          # claims blocks that only ask for a grid study


def exact_checks(spec: dict) -> dict:
    """The exact checks one by one, as `schemes.check` would run them if it did not ask first whether the spec's
    expressions are defined (`schemes.undefined`): each normaliser has to refuse the expression by itself. The
    grid studies are left out: they evaluate in floating point and rely on that first question."""
    from physverify import schemes
    spec = {k: v for k, v in spec.items() if k != "test"}
    spec["claims"] = {k: v for k, v in spec.get("claims", {}).items() if k not in STUDIES}
    if "riemann" in spec["claims"]:                       # its CFL number is read by an exact check: no cases to run
        spec["claims"]["riemann"] = {**spec["claims"]["riemann"], "cases": []}
    keep, schemes.undefined = schemes.undefined, lambda spec: []
    try:
        rep = schemes.check(spec)
    finally:
        schemes.undefined = keep
    exact = [r for r in rep["checks"] if schemes.claims.GUARANTEE.get(r["check"]) == schemes.claims.EXACT]
    return _verdicts({"checks": exact, "claims": schemes.claims.judge(spec.get("named_claims", []), exact)})


def reconstruction(spec: dict) -> dict:
    """physverify.reconstruction.check (also the door to cellaverage, eno and limiter)."""
    from physverify import reconstruction as R
    return {f"{i} {r['claim']}": r["verdict"] for i, r in enumerate(R.check(spec)["claims"])}


def order(spec: dict) -> dict:
    """The order claims of a variational integrator, an update map or a kernel: decided in exact Python."""
    from physverify import kernel, variational as V
    obj = kernel.load_kernel(spec) if kernel.is_kernel(spec) else V.load(spec)
    return {f"{i} {c.kind}": V.judge_order(obj, c).verdict for i, c in enumerate(obj.claims) if c.kind in V.ORDER_KINDS}


def trajectory(spec: dict) -> dict:
    """python -m physverify THEORY trajectory-mercury-10d.json, without Lean: only the interval replay
    (tools/enclosure.py) can decide. The statuses of the findings (the theory verdict follows from them)."""
    from physverify import judge as J, registry
    from physverify.planner import plan
    from physverify.theory import load_theory
    th = load_theory(spec)
    ev = registry.load([str(ROOT / "data/trajectory-mercury-10d.json")], registry.DEFAULT_ALPHA)
    no_lean = J.lean_backend.LeanResult(False, set(), "no Lean here")
    keep, J.lean_backend.check = J.lean_backend.check, lambda *a, **k: no_lean
    try:
        r = J.judge(th, ev, plan(th, ev))
    finally:
        J.lean_backend.check = keep
    assert (r.verdict == "REFUTED") == any(f.status == "REFUTED" for f in r.findings)
    return {f"{i} {f.tool}": f.status for i, f in enumerate(r.findings)}


SSPRK33 = ["alpha_10 = 1", "beta_10 = 1", "alpha_20 = 3/4", "alpha_21 = 1/4", "beta_20 = 0", "beta_21 = 1/4",
           "alpha_30 = 1/3", "alpha_31 = 0", "alpha_32 = 2/3", "beta_30 = 0", "beta_31 = 0", "beta_32 = 2/3"]
SSP_CLASS = {"name": "class", "named_claims": ["ssp_class_preserves"],
             "claims": {"ssp_class": {"stages": 3, "c": "1", "conditions": SSPRK33}}}
FLUX, UPDATE, IDENT = ("scheme", "numerical_flux"), ("scheme", "update"), ("claims", "stated_identity")
# results that do not read the field and so keep their verdict when the exact checks are asked one by one
PDE_ONLY = ("hyperbolicity", "hyperbolic")                              # reads the PDE flux only
NOT_PDE = ("conservation", "conservative", "flux_lipschitz")           # read the scheme only (telescoping; the flux's form)
NOT_STATED = ("consistency", "conservation")                            # read the scheme, not the stated identity
H_ONLY = PDE_ONLY + ("depth_positivity_exact", "positive_depth_under_cfl")   # the depth update: flux component 0 only

OTHER = ("3 update_conserves_order_p",)       # another claim of the file, about a quantity of its own

# case: (how it is asked, the spec, the field (a path into the spec; a condition 'lhs = rhs' gets the term on its
#        right-hand side), the variable the spelling is written in, results that do not read the field: these
#        are left out when the exact checks are asked one by one, never for `schemes.check` itself)
CASES = {
    # a scalar scheme: consistency, conservation, positivity, monotonicity, Tadmor, TVD (Harten), TV increase,
    # maximum principle, truncation order, von Neumann, SSP, the scope checks of the shock rows
    "limiter flux, TVD holds": (scheme, "schemes/limiters/advection-minmod.json", FLUX, "uL", ()),
    "limiter flux, TVD fails": (scheme, "schemes/limiters/broken-advection-superbee-wide-cfl.json", FLUX, "uL", ()),
    "limiter flux, not monotone": (scheme, "schemes/limiters/broken-advection-minmod-monotone.json", FLUX, "uL", ()),
    "limiter flux, smooth-data order": (scheme, "schemes/limiters/broken-advection-minmod-second-order.json", FLUX, "uL", ()),
    "limiter flux, Burgers": (scheme, "schemes/limiters/burgers-muscl-minmod-rusanov.json", FLUX, "uL", ()),
    "Rusanov flux": (scheme, "specs/generated/burgers/rusanov.json", FLUX, "uL", ()),
    "Rusanov, PDE flux": (scheme, "specs/generated/burgers/rusanov.json", ("pde", "flux"), "u", NOT_PDE),
    "Roe flux without entropy fix": (scheme, "specs/generated/burgers/broken-roe-no-entropy-fix.json", FLUX, "uL", ()),
    "Engquist-Osher flux": (scheme, "specs/generated/burgers/engquist-osher.json", FLUX, "uL", ()),
    "upwind flux": (scheme, "schemes/advection-upwind.json", FLUX, "uL", ()),
    "upwind, PDE flux": (scheme, "schemes/advection-upwind.json", ("pde", "flux"), "u", NOT_PDE),
    "Lax-Wendroff flux": (scheme, "schemes/advection-lax-wendroff.json", FLUX, "uL", ()),
    "FTCS flux": (scheme, "schemes/broken-advection-ftcs.json", FLUX, "uL", ()),
    "update form, not conservative": (scheme, "specs/generated/burgers/broken-nonconservative.json", UPDATE, "u0", ()),
    "update form, upwind": (scheme, "benchmark/scheme-claims/specs/advection-upwind-update-form.json", UPDATE, "u0", ()),
    "SSP, flux": (scheme, "schemes/ssp/advection-muscl-minmod-ssprk33.json", FLUX, "uL", ()),
    "SSP fails, flux": (scheme, "schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json", FLUX, "uL", ()),
    # stated identities
    "identity, viscosity Q": (scheme, "schemes/identity/viscosity-lax-friedrichs.json", IDENT + ("Q",), "lam", NOT_STATED),
    "identity, viscosity Q (false)": (scheme, "schemes/identity/broken-viscosity-lax-friedrichs.json", IDENT + ("Q",), "lam", NOT_STATED),
    "identity, viscosity, flux": (scheme, "schemes/identity/viscosity-lax-friedrichs.json", FLUX, "uL", ()),
    "identity, amplification g": (scheme, "schemes/identity/amplification-upwind.json", IDENT + ("g",), "nu", NOT_STATED),
    "identity, amplification g (false)": (scheme, "schemes/identity/broken-amplification-upwind.json", IDENT + ("g",), "nu", NOT_STATED),
    "identity, entropy pair q": (scheme, "schemes/identity/entropy-pair-burgers.json", IDENT + ("q",), "u", NOT_STATED),
    "identity, entropy pair eta (false)": (scheme, "schemes/identity/broken-entropy-pair-burgers.json", IDENT + ("eta",), "u", NOT_STATED),
    "identity, entropy balance, let": (scheme, "schemes/identity/entropy-balance-burgers-corrected.json", IDENT + ("let", "Ft"), "uL", NOT_STATED),
    "identity, entropy balance, dissipation": (scheme, "schemes/identity/entropy-balance-burgers-corrected.json", IDENT + ("dissipation",), "u0", NOT_STATED),
    "identity, entropy balance (false), entropy flux": (scheme, "schemes/identity/broken-entropy-balance-burgers-printed.json", IDENT + ("entropy_flux",), "uL", NOT_STATED),
    # systems
    "shallow water, PDE flux": (scheme, "schemes/systems/shallow-water-rusanov.json", ("pde", "flux", 1), "h", ()),
    "shallow water, numerical flux": (scheme, "schemes/systems/shallow-water-rusanov.json", FLUX + (0,), "hL", PDE_ONLY),
    "shallow water LF, numerical flux": (scheme, "schemes/systems/shallow-water-lax-friedrichs.json", FLUX + (1,), "hL", H_ONLY),
    "shallow water, elliptic PDE flux": (scheme, "schemes/systems/broken-shallow-water-elliptic.json", ("pde", "flux", 1), "h", ()),
    # classes
    "limiter class, bound": (scheme, "benchmark/classes/van-leer-limiter-class.json", ("claims", "tvd_limiter_class", "pieces", 0, "lo"), "r", ()),
    "limiter class (false), bound": (scheme, "benchmark/classes/broken-limiter-class-above-2.json", ("claims", "tvd_limiter_class", "pieces", 0, "hi"), "r", ()),
    "monotone flux class, condition": (scheme, "benchmark/classes/monotone-flux-class.json", ("claims", "tvd_monotone_class", "conditions", 0), "L1", ()),
    "monotone flux class (false), condition": (scheme, "benchmark/classes/broken-monotone-flux-class-wide-cfl.json", ("claims", "tvd_monotone_class", "conditions", 0), "L1", ()),
    "SSP class, condition": (scheme, SSP_CLASS, ("claims", "ssp_class", "conditions", 0), "beta_10", ()),
    # reconstructions
    "WENO5 candidate": (reconstruction, "benchmark/reconstruction/weno5-js-fd.json", ("reconstruction", "candidates", 0), "v0", ()),
    "WENO5 smoothness indicator": (reconstruction, "benchmark/reconstruction/weno5-js-fd.json", ("reconstruction", "weights", "beta", 0), "v0", ()),
    "WENO3 candidate": (reconstruction, "benchmark/reconstruction/weno3-js-fd.json", ("reconstruction", "candidates", 1), "v0", ()),
    "cell-average update": (reconstruction, "benchmark/reconstruction/cell-average/gl-k1-lf-advection.json", ("reconstruction", "update"), "ubar", ()),
    # order claims decided in exact Python
    "variational, discrete Lagrangian": (order, "benchmark/variational/oscillator-midpoint.json", ("discrete_lagrangian",), "x_0", ()),
    "variational, Lagrangian": (order, "benchmark/variational/oscillator-midpoint.json", ("lagrangian",), "x", ()),
    "variational (order false), discrete Lagrangian": (order, "benchmark/variational/oscillator-rectangle-rule.json", ("discrete_lagrangian",), "x_0", ()),
    "update map, step": (order, "benchmark/variational/oscillator-symplectic-euler-map.json", ("update", 0, "p"), "q", ()),
    "update map, quantity": (order, "benchmark/variational/oscillator-symplectic-euler-map.json", ("claims", 2, "quantity"), "q", OTHER),
    "kernel, assignment": (order, "benchmark/kernels/oscillator-symplectic-euler.json", ("program", 0, "to"), "q", ()),
    "kernel, quantity": (order, "benchmark/kernels/oscillator-symplectic-euler.json", ("claims", 2, "quantity"), "q", OTHER),
    # a theory's dynamics against an observed position (the interval replay)
    "trajectory, refuted theory": (trajectory, "theories/power-law-2.1.json", ("dynamics", "state", "vx"), "x", ()),
}


# every scheme case once more with the exact checks alone; there the results that do not read the field stand
CASES.update({f"{name} / exact checks alone": (exact_checks, *case[1:]) for name, case in CASES.items() if case[0] is scheme})


def _spec(case) -> dict:
    return _json(case[1]) if isinstance(case[1], str) else copy.deepcopy(case[1])


def answer(case, expr: str | None = None) -> dict:
    """What the entry point says with `expr` in the field (None: the spec as it is). A rejected spec is 'BAD SPEC'."""
    ask, _, path, _, skip = case
    spec = _spec(case)
    try:
        out = ask(spec if expr is None else _set(spec, path, expr))
    except (ValueError, KeyError) as ex:        # Malformed, NotPolynomial, a bad-spec error
        return {"spec": f"BAD SPEC ({type(ex).__name__})"}
    skip = skip if ask is not scheme else ()    # `schemes.check` judges nothing of a spec with such an expression
    return {k: v for k, v in out.items() if k not in skip and k.removeprefix("claim ") not in skip}


def decided(out: dict) -> dict:
    return {k: v for k, v in out.items() if v in DECIDED}


@pytest.mark.parametrize("name", CASES)
def test_identically_zero_denominator_is_never_decided(name):
    case = CASES[name]
    base = _get(_spec(case), case[2])
    # the table means something only if the unchanged spec gets a verdict the undefined term could leave standing
    assert decided(answer(case)), "the unchanged spec decides nothing"
    bad = {}
    for spelling, ctx, expr in variants(base, case[3]):
        got = decided(answer(case, expr))
        if got:
            bad[f"base {ctx} {spelling}"] = got
    assert not bad


# ---------------------------------------------------------------- the question itself (physverify/defined.py)

DEFINED_SOMEWHERE = ("1/(uR - uL)", "(uR - uL)^2/(uR - uL)", "1/(1 + u^2)", "sqrt(u^2)/u", "1/(pi - 3)", "0/(u - 1)",
                     "(u - u)/2", "1/sqrt(u)", "u^(-2)", "1/(pi - pi + u)", "(u - u)^0", "1/(x*y - y*x + 1)",
                     "1/(exp(u) - exp(u))", "log(u - u)")


def test_every_spelling_is_called_undefined_and_nothing_else_is():
    """`why_undefined` names the dividing subexpression for every spelling, alone and inside a function, a square
    root or a product; and says nothing for expressions that are defined somewhere: a denominator that vanishes
    at some states only, one that is zero by a rule outside the fragment (exp(u) - exp(u), not normalised: None
    means 'not found', not 'defined'), a logarithm of zero (not a division)."""
    from physverify.defined import why_undefined
    from physverify.expr import parse
    for name, (text, _) in SPELLINGS.items():
        for t in (text, text.replace("x", "uL"), f"exp(u) + sin({text})", f"sqrt(u^2 + 1)*({text})", f"u - ({text})^2"):
            why = why_undefined(parse(t))
            assert why and why.startswith("division by 0: ") and why.endswith("identically zero"), t
    assert why_undefined(parse("1/(x - x)")) == "division by 0: (1 / (x - x)) divides by an expression that is identically zero"
    for t in ("1/(pi - pi)", "1/(0*exp(u))", "1/(x*y - y*x)", "u/sqrt(0)", "u*(v - v)^(-1/2)", "1/((u + 1)^2 - u^2 - 2*u - 1)"):
        assert why_undefined(parse(t)), t
    for t in DEFINED_SOMEWHERE:
        assert why_undefined(parse(t)) is None, t


# the no-answer sweep's table after the key-path batch: its inputs are built to stall the parser (x^1000000000,
# 1e999999999), and the checker refuses them past its bounds; a record of probes, not a spec
NO_ANSWER_AFTER = ROOT / "benchmark" / "differential" / "fix1" / "no_answer_after.json"
NO_ANSWER_AFTER_NESTING = ROOT / "benchmark" / "differential" / "fix1" / "no_answer_after_nesting.json"   # the same probes


def test_no_expression_written_in_the_repository_is_called_undefined():
    """Every string of every spec, benchmark and data file that parses as an expression (about 17 000): none
    divides by an identically zero expression, so the question changes no verdict on them."""
    from physverify.defined import why_undefined
    from physverify.expr import parse

    def strings(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, (dict, list)):
            for v in (x.values() if isinstance(x, dict) else x):
                yield from strings(v)
    n = 0
    for top in ("schemes", "benchmark", "theories", "claims", "data"):
        for path in sorted((ROOT / top).rglob("*.json")):
            if path.parent == ROOT / "theories" / "receipts" or path in (NO_ANSWER_AFTER, NO_ANSWER_AFTER_NESTING):
                continue    # sidecars of judge transcripts: records of a run (hashes, versions), no expression;
                #             a sha256 that starts like a number with an exponent stalls the parser, see below
            try:
                doc = json.loads(path.read_text())
            except ValueError:
                continue
            for s in strings(doc):
                if len(s) > 3000:
                    continue
                try:
                    e = parse(s)
                except Exception:                                    # noqa: BLE001 (not an expression)
                    continue
                n += 1
                assert why_undefined(e) is None, (path, s)
    assert n > 10000


def test_a_number_with_a_huge_exponent_gets_an_answer_from_the_parser():
    """The parser either reads the string or refuses it, within 5 seconds. physverify.expr.parse read a number
    with Fraction(token), which computes 10**exponent exactly: a token such as 70e7408073140154 gave no answer
    (found when a receipt sidecar whose sha256 starts with those characters made the scan above run without
    end). Fixed with the key-path batch: the exponent is checked against limits.MAX_DECIMAL_EXPONENT first."""
    import signal
    from physverify.expr import parse

    def late(*a):
        raise TimeoutError("no answer from parse in 5 s")
    old = signal.signal(signal.SIGALRM, late)
    signal.alarm(5)
    try:
        try:
            parse("70e7408073140154")
        except ValueError:
            pass                                                     # a refusal is an answer
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def test_a_scheme_spec_with_such_an_expression_is_not_judged_at_all(capsys, tmp_path):
    """`schemes.check` asks first: one MALFORMED row (ill-posed input, `checks.ill_posed`; UNKNOWN up to the
    key-path batch) naming the field and the subexpression, every named claim MALFORMED with the reason, no grid
    study run (they used to raise ZeroDivisionError on 1/0, and to answer NOT_REFUTED or REFUTED_EMPIRICALLY on
    1/(1/(uL - uL)), which floating point reads as 0). Params are put in first; a condition is read on both
    sides; the command prints it and exits 3 (as for a MALFORMED theory; nothing refuted)."""
    from physverify import schemes
    from physverify.schemes.__main__ import main
    spec = _json("specs/generated/burgers/rusanov.json")
    flux = spec["scheme"]["numerical_flux"]
    for bad in ("1/0", "1/(1/(uL - uL))", "0^(-1)"):
        rep = schemes.check(_set(spec, FLUX, f"{flux} + {bad}"))
        (row,) = rep["checks"]
        assert (row["check"], row["status"]) == ("defined", "MALFORMED")
        assert row["detail"].startswith("ill-posed: scheme.numerical_flux: division by 0: ")
        assert rep["claims"] and all(v["verdict"] == "MALFORMED" and v["detail"].endswith(row["detail"])
                                     and v["detail"].startswith("not judged: ") for v in rep["claims"])
        assert schemes.failed(rep) == [] and "[MALFORMED] (defined)" in schemes.render(spec, rep)
        assert schemes.malformed(rep) == [v["claim"] for v in rep["claims"]]
    adv = _json("schemes/advection-upwind.json")                               # params: a = 1
    assert schemes.undefined(adv) == []
    assert schemes.undefined(_set(adv, FLUX, adv["scheme"]["numerical_flux"] + " + uL/(a - 1)")) == [
        "scheme.numerical_flux: division by 0: (uL / (1 - 1)) divides by an expression that is identically zero"]
    assert [w.split(":")[0] for w in schemes.undefined({**adv, "params": {"a": "1/0"}})] == ["params.a"]
    for bad in ([1, 2], {"value": "1"}, None):               # a param that is no number at all: reported, no crash
        (why,) = schemes.undefined({**adv, "params": {"a": bad}})
        assert why.startswith(f"params.a: {bad!r} is not a number (")
        (row,) = schemes.check({**adv, "params": {"a": bad}})["checks"]
        assert (row["check"], row["status"]) == ("defined", "MALFORMED") and row["detail"] == "ill-posed: " + why
    cls = _json("benchmark/classes/monotone-flux-class.json")
    why = schemes.undefined(_set(cls, ("claims", "tvd_monotone_class", "conditions", 0), "a_lo >= 0/(L1 - L1)"))
    assert len(why) == 1 and why[0].startswith("claims.tvd_monotone_class.conditions[0]: division by 0: (0 / (L1 - L1))")
    assert all(schemes.undefined(json.loads(p.read_text())) == [] for _, p in scheme_rows())
    path = tmp_path / "undefined-flux.json"
    path.write_text(json.dumps({k: v for k, v in _set(spec, FLUX, f"{flux} + 1/(uL - uL)").items() if k != "test"}))
    assert main([str(path)]) == 3
    out = capsys.readouterr().out
    assert "FAILS" not in out and ": MALFORMED " in out.splitlines()[0]
    assert "- [MALFORMED] (defined) every expression of the spec is defined at some state" in out


def test_flux_lipschitz_does_not_pass_a_state_free_division_by_zero():
    """The Lipschitz rules pass any factor free of the states; 1/0 and 0^(-1) are free of the states."""
    from physverify.schemes import shockspeed
    spec = _json("specs/generated/burgers/rusanov.json")
    assert shockspeed.flux_lipschitz(spec)["status"] == "VERIFIED"
    for bad in ("1/0", "1/(1 - 1)", "0^(-1)", "1/(lam - lam)"):
        r = shockspeed.flux_lipschitz(_set(spec, FLUX, spec["scheme"]["numerical_flux"] + " + " + bad))
        assert r["status"] == "UNKNOWN" and "defined at no state" in r["detail"], bad


@pytest.mark.parametrize("rel,path,term", [("specs/generated/burgers/rusanov.json", ("pde", "flux"), " + 1/(1 + u^2)"),
                                           ("schemes/systems/shallow-water-rusanov.json", ("pde", "flux", 1), " + 1/(h + 1)"),
                                           ("schemes/systems/broken-shallow-water-elliptic.json", ("pde", "flux", 1), " + 1/(h + 1)")])
def test_a_pde_flux_that_divides_by_a_sum_is_unknown_not_a_crash(rel, path, term):
    """Not a division by zero: 1/(1 + u^2) is defined everywhere, only outside the polynomial fragment. Three
    places compared the PDE flux with a known one (Burgers, shallow water) or showed the recovered flux without
    catching that, and `check` raised poly.Undecided. Found by this table; nothing about such a flux is decided
    except what does not read it."""
    from physverify import schemes
    spec = _json(rel)
    spec = {k: v for k, v in _set(spec, path, _get(spec, path) + term).items() if k != "test"}
    assert schemes.undefined(spec) == []
    out = _verdicts(schemes.check(spec))
    assert {k: v for k, v in decided(out).items() if k.removeprefix("claim ") not in NOT_PDE} == {}


def table(names=None):
    """case x spelling -> answer, grouped: one line per distinct answer (the lines of one case at a time)."""
    for name in names or CASES:
        case = CASES[name]
        base = _get(_spec(case), case[2])
        lines = [f"### {name}  [{'.'.join(map(str, case[2]))}]",
                 f"  unchanged -> {decided(answer(case)) or 'nothing decided'}"]
        groups: dict = {}
        for spelling, ctx, expr in variants(base, case[3]):
            try:
                out = answer(case, expr)
                key = str(decided(out)) if decided(out) else ("BAD SPEC" if "spec" in out else "undecided")
            except Exception as ex:                                  # noqa: BLE001 (the table shows crashes)
                key = f"CRASH {type(ex).__name__}: {str(ex)[:80]}"
            groups.setdefault(key, []).append(spelling + ("" if ctx == "+" else " (as a factor)"))
        for key, spellings in groups.items():
            lines.append(f"  {key} <- " + (f"all {len(spellings)}" if len(groups) == 1 else " | ".join(spellings)))
        yield "\n".join(lines)


if __name__ == "__main__":
    import sys
    import time
    for block in table(sys.argv[1:] or None):
        print(block, f"\n  ({time.process_time():.0f} s of CPU so far)", flush=True)
