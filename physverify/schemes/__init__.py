"""Checks for discrete schemes: a numerical scheme is a theory of a discrete universe.

`check(spec)` runs the exact structural checks (`checks.py`) and the empirical convergence
studies (`convergence.py`, `shock.py`, `entropy.py`) that the spec asks for. It returns
{"checks": [raw result dicts], "claims": [one verdict per named claim]}. The spec declares its
named claims (`named_claims`); the trusted table in `claims.py` decides what each check result
means for them.

A spec that writes an expression which divides by something identically zero (1/(uL - uL), 0^(-1)) is
not judged: such an expression has a value at no state. `check` then returns one MALFORMED row (`defined`,
naming the field and the subexpression; `checks.ill_posed`) and MALFORMED for every named claim (`undefined`,
below): the input breaks the contract, which is not UNKNOWN (the checker did not fail to decide anything).

A spec that writes a denominator which is 0 at SOME states (1/uR, m^2/h, (uL - uR)/(2*lam)) is judged on the
states where it is defined, and the report says so (`partial_domain`, below): every exact VERIFIED or
REFUTED row carries the assumption "every denominator the spec writes is non-zero: ..." with the
denominators named, and so does every named claim decided by such a row. That line may restrict what the
claim does not quantify over: dt/dx, a parameter, a domain the spec declares (h > 0). It may not shrink the
claim's own quantifier: when a denominator involves a state variable (`reached`) and the check is a statement
about every state or all data (`QUANTIFIES`), a row that would be VERIFIED is UNKNOWN, and so is a named claim
that would be VERIFIED by it; what was established where the denominators are non-zero is printed in the
detail as a finding. Since the amendment of 2026-12-01: when such a denominator is exactly 0 at a rational
state (`undefined_state`), the input is ill-posed (the claim is about a set on which the spec has no value
somewhere), and every VERIFIED or REFUTED row of a for-all check is MALFORMED with that state as the witness
(`partial_domain_row`); UNKNOWN as above only when no such state is found. A REFUTED row whose witness is
not known to lie where the denominators are non-zero is reported UNKNOWN. The grid studies stop at a state
where a written denominator is 0 and answer UNKNOWN (`convergence.UndefinedState`). `check` raises on no
spec whose expressions parse: a checker that leaves the polynomial fragment late (`poly.Undecided`) or
divides by zero in exact arithmetic gives an UNKNOWN row with the reason.

A spec with a key under `pde` or `scheme` that no check reads (`step_keys.py`) is about more than the step the
checks read: every named claim about the pde and the scheme is UNKNOWN, one that would be REFUTED included, and
the detail names the key. The raw rows stay.
"""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

from .. import limits
from ..defined import (as_written, denominator_nodes, monomial_in, not_decided, vanishes_at, why_undefined,
                       zero_state)
from ..expr import FUNCS, PIECEWISE, lit, parse, substitute, variables
from . import checks, claims, convergence, entropy, fixedjump, identity, limiters, linear, shock, shockspeed, ssp, systems
from . import harten_class, scalar_riemann, ssp_class, state_range, step_keys, sw_flux

CLASS_ONLY = {"ssp_class_preserves": ssp_class.ssp_class, "ssp_coefficient": ssp_class.ssp_coefficient,
              "tvd_monotone_class": harten_class.monotone_class, "tvd_limiter_class": harten_class.limiter_class}
CLASS_ONLY["local_max_principle_monotone_class"] = harten_class.max_principle_class
from . import class_exists  # noqa: E402  (existential forms of the class kinds)
CLASS_ONLY.update(class_exists.CHECKS)
from . import class_theorems  # noqa: E402  (class claims a theorem decides for the whole class)
CLASS_ONLY["godunov_order_barrier"] = class_theorems.godunov_barrier
CLASS_ONLY["conservation_class"] = class_theorems.conservation
from . import incremental_form  # noqa: E402  (Harten's lemma from the coefficients of the incremental form)
CLASS_ONLY["tvd_incremental_form"] = incremental_form.tvd_check
CLASS_ONLY["max_principle_incremental_form"] = incremental_form.max_check


def load(path) -> dict:
    return exact_numbers(json.loads(Path(path).read_text()))


def read_spec(path) -> dict:
    """`load` for the two commands: a spec none of whose formulas can stop a check with an exception, or a ValueError
    that says why not. Everything here is about the form of the file, decided once, before any check runs.

    Every spec: it is an object, no text in it nests past limits.MAX_NESTING, no formula is higher than
    limits.MAX_TREE_DEPTH, and a function we do not have is named. A scalar scheme (`checks.FLUX_ARGS`,
    `checks.STENCIL5`): the flux and the scheme are formulas, in the names they may use. The names in a system and in a
    spec with claims about a whole class only are left to their own checks."""
    spec = load(path)
    if not isinstance(spec, dict):
        raise ValueError(f"the file holds {_shown(spec)}, not a spec (a JSON object)")
    for key in ("pde", "scheme", "claims", "params"):
        if key in spec and not isinstance(spec[key], dict):
            raise ValueError(f"{key} is {_shown(spec[key])}, not a JSON object")
    names = spec.get("named_claims", [])
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        raise ValueError(f"named_claims is {_shown(names)}, not a list of names")
    for where, text in _texts({k: spec.get(k) for k in ("pde", "scheme", "claims", "test")}):
        for part in _RELATION.split(text):
            limits.nesting_ok(part, where)
            try:
                tree = parse(part)
            except limits.OutsideBounds:
                raise
            except ValueError:
                unknown = [f for f in _CALL.findall(text) if f not in (*FUNCS, *PIECEWISE, "sqrt")]
                if unknown and where.startswith(_FORMULAS):
                    raise ValueError(f"unknown function {unknown[0]} in {where}") from None
            else:
                limits.tree_ok(tree, where)
    if not (names and set(names) <= set(CLASS_ONLY)):
        if "pde" not in spec or "scheme" not in spec:
            raise ValueError(f"the spec has no {'scheme' if 'pde' in spec else 'pde'}")
        if not isinstance(spec["pde"].get("flux"), list):
            _scalar_formulas(spec)
    if "name" not in spec:
        raise ValueError("the spec has no name")
    return spec


_CALL = re.compile(r"([A-Za-z_][A-Za-z_0-9]*)\s*\(")
_FORMULAS = ("pde.flux", "scheme.numerical_flux", "scheme.update")


def _shown(x) -> str:
    text = json.dumps(x)
    return text if len(text) <= 60 else text[:60] + "..."


def _texts(x, where=""):
    """(where, text) for every string in x."""
    if isinstance(x, str):
        yield where, x
    elif isinstance(x, (dict, list)):
        for k, v in x.items() if isinstance(x, dict) else enumerate(x):
            yield from _texts(v, f"{where}[{k}]" if isinstance(x, list) else f"{where}.{k}" if where else k)


def _scalar_formulas(spec: dict) -> None:
    """Refuse a scalar spec whose flux, numerical flux or update is no formula, or has a name with no meaning there."""
    scheme, cells = spec["scheme"], (*checks.STENCIL5, "lam")
    given = [k for k in ("numerical_flux", "update") if scheme.get(k) is not None]
    if not given:
        raise ValueError("the scheme gives no formula: scheme.numerical_flux and scheme.update are both missing or null")
    for where, x, legal in [("pde.flux", spec["pde"].get("flux"), ("u",))] + [
            (f"scheme.{k}", scheme[k], cells if k == "update" else (*checks.FLUX_ARGS, "lam")) for k in given]:
        if not isinstance(x, str) or not x.strip():
            raise ValueError(f"{where} is {_shown(x)}, not a formula")
        unknown = sorted(variables(parse(x)) - {*legal, *spec.get("params", {})})
        if unknown:
            raise ValueError(f"unknown name {unknown[0]} in {where} (known there: "
                             f"{', '.join([*legal, *spec.get('params', {})])})")


def refusal(path, ex: ValueError, as_json: bool, before: str = "") -> str:
    """What a command prints for a file it refuses: past a bound (NOT CHECKED), or not a spec we can read (MALFORMED)."""
    kind = "NOT CHECKED" if isinstance(ex, limits.OutsideBounds) else "MALFORMED"
    return json.dumps({"file": str(path), "refused": kind, "reason": str(ex)}, indent=1) if as_json else f"{kind}: {before}{ex}"


# Keys under `claims` whose number is a float on purpose: the order p of a float study, compared within a
# tolerance (convergence.verdict), never exactly. Their JSON numbers stay floats.
FLOAT_STUDY_KEYS = ("order", "order_l1", "order_linf")
_EXACT_INT = 2 ** 53


def _exact_number(x: float):
    """A JSON number with a fraction part or an exponent (a Python float) as the exact number its decimal text
    names: the text itself, which every check reads as an exact rational (Fraction("1.508") = 377/250), or an
    int for an integer value below 2^53. `str` of a float is the shortest decimal that reads back as that
    float, which is the JSON text whenever that text has at most 15 significant digits; a longer text was
    already rounded to a binary float by the JSON parser and is read as that float's shortest decimal."""
    if x.is_integer() and abs(x) < _EXACT_INT:
        return int(x)
    return str(x)


def exact_numbers(spec: dict) -> dict:
    """The spec with every JSON number in `params` and `claims` read as the decimal it prints, not as the binary
    float next to it (docs/FAULTS.md, 2026-12-02: a JSON `claims.ssp_coefficient.value` 1.508 was the
    float next to 377/250, so '=' against an exact C = 377/250 was REFUTED). The scheme checks read their numbers with
    Fraction(x), which is exact for the string the spec format asks for and for an int, and the binary value
    for a float; this puts the string there at the one place every scheme spec enters (`load`, `check`, and
    `lean_cert.certify`). `test` (the float studies' data) and FLOAT_STUDY_KEYS are left as they are. A spec
    with no float is returned as it is (the same object)."""
    def has_float(x) -> bool:
        if isinstance(x, float):
            return True
        if isinstance(x, dict):
            return any(has_float(v) for v in x.values())
        if isinstance(x, list):
            return any(has_float(v) for v in x)
        return False

    def conv(x):
        if isinstance(x, float):
            return _exact_number(x)
        if isinstance(x, dict):
            return {k: conv(v) for k, v in x.items()}
        if isinstance(x, list):
            return [conv(v) for v in x]
        return x

    if not isinstance(spec, dict):
        return spec
    cl = spec.get("claims")
    touch = {"params": has_float(spec.get("params"))}
    if isinstance(cl, dict):
        touch["claims"] = any(has_float(v) for k, v in cl.items() if k not in FLOAT_STUDY_KEYS)
    if not any(touch.values()):
        return spec
    out = dict(spec)
    if touch["params"]:
        out["params"] = conv(spec["params"])
    if touch.get("claims"):
        out["claims"] = {k: v if k in FLOAT_STUDY_KEYS else conv(v) for k, v in cl.items()}
    return out


_RELATION = re.compile(r"<=|>=|!=|<|>|=")


def undefined(spec: dict) -> list[str]:
    """Why the spec cannot be judged at all: every expression it writes (in pde, scheme, claims or params) that
    divides by something identically zero (`defined.why_undefined`), as 'where: why'. Such an expression has a
    value at no state. The exact checks answer UNKNOWN for it one by one, but the grid studies would run it in
    floating point, where 1/(1/0) is 0 and 1/0 an exception; so `check` asks here first, of every string of the
    spec that parses as an expression (the two sides of a condition 'lhs <= rhs' apart), with the spec's
    params put in. A string that is no expression (a method name, an interval) is not our business here."""
    out = []
    for k, v in spec.get("params", {}).items():
        try:
            limits.fraction(v)
        except limits.OutsideBounds:
            raise                                                     # a refusal, not a malformed number
        except (ValueError, ZeroDivisionError, TypeError) as ex:      # TypeError: a list, a dict, null
            out.append(f"params.{k}: {v!r} is not a number ({ex})")
    for where, e in expressions(spec):
        why = why_undefined(e)
        if why:
            out.append(f"{where}: {why}")
    return out


def expressions(spec: dict, *, strict=False):
    """(where, expression) for every string of pde, scheme and claims that parses as an expression, the two
    sides of a condition apart, with the spec's params put in (a param that is no number is left as a name)."""
    params = {}
    for k, v in spec.get("params", {}).items():
        try:
            params[k] = lit(limits.fraction(v))
        except limits.OutsideBounds:
            raise
        except (ValueError, ZeroDivisionError, TypeError):
            pass

    def walk(x, where):
        if isinstance(x, dict):
            for k, v in x.items():
                yield from walk(v, f"{where}.{k}")
        elif isinstance(x, (list, tuple)):
            for i, v in enumerate(x):
                yield from walk(v, f"{where}[{i}]")
        elif isinstance(x, str):
            for part in _RELATION.split(x):
                try:
                    e = parse(part)
                except limits.OutsideBounds:             # an expression past the bounds: refused, not skipped
                    raise
                except Exception as ex:                  # noqa: BLE001 (not an expression)
                    if strict and not isinstance(ex, ValueError):
                        raise                            # the flux audit cannot silently skip a depth failure
                    continue
                yield where, substitute(e, params)
    for key in ("pde", "scheme", "claims"):
        yield from walk(spec.get(key, {}), key)


DENOMINATORS = "every denominator the spec writes is non-zero: "
# Rows that need no such line: the check proves each denominator positive where it uses it, or rejects the spec
# (harten_class.limiter_class: "a denominator that is not positive on its piece").
PROVES_ITS_DENOMINATORS = ("limiter_class",)
# REFUTED rows whose witness is known to lie where every written denominator is non-zero, whatever the
# denominators: stated_identity evaluates both sides as written at its point (replay.compare: a denominator that
# is 0 there is a failed replay); consistency is refuted at a point with every variable non-zero (replay.compare
# tests it, `nonzero`), where a monomial, the only denominator its normal form accepts, is non-zero.
WITNESS_WHERE_DEFINED = ("stated_identity", "consistency")
# Rows of these checks whose witness carries SETTLED (a list of denominators, as written, and why each is non-zero
# there) keep their status when the list names every denominator the spec writes: sw_lean's supplied witness R3
# (each denominator evaluated exactly at both interfaces and the three cells of the stencil) and its Lean-cited
# VERIFIED (the pinned HLL flux, whose denominators are positive on h > 0, g > 0). Any other row: the rules below.
SETTLES_ITS_DENOMINATORS = ("depth_positivity_exact",)
SETTLED = "denominators non-zero"


def _settled(r: dict, dens: list) -> bool:
    w = r["witness"] if isinstance(r["witness"], dict) else {}
    # Only the explicit flux certificates prove these obligations for all states.
    if r["check"] in sw_flux.METHODS:
        reasons = w.get(SETTLED)
        return (r["status"] == checks.VERIFIED and w.get("method") == sw_flux.METHODS[r["check"]]
                and isinstance(reasons, dict) and reasons.keys() == set(dens)
                and all(isinstance(v, str) and v.strip() for v in reasons.values()))
    s = w.get(SETTLED) or (w.get("counterexample") or {}).get(SETTLED) or {}
    return r["check"] in SETTLES_ITS_DENOMINATORS and isinstance(s, dict) and set(dens) <= set(s)

# What each exact check quantifies over, from its definition: check -> (kind, in words). A VERIFIED row of a
# FOR_ALL check says something about every state (or all data, or every member of a class); with a written
# denominator that is 0 at some of them (`reached`) it is established only on the rest, and the row is UNKNOWN.
# ONE: the check looks for one witness and never answers VERIFIED. LISTED: the check compares numbers the spec
# lists; no state is quantified over, so the assumption line is all it needs. WHERE_DEFINED: the claim itself,
# as its kind is read (claimkinds: "for all states ... in the stated domain with every denominator non-zero"),
# quantifies only over the states where the expressions have a value, so VERIFIED with the line is the claim as
# stated. A check that is not in the table is treated as FOR_ALL. The empirical studies are not here: they never
# answer VERIFIED.
FOR_ALL, ONE, LISTED, WHERE_DEFINED = "for all", "one witness", "listed numbers", "for all, where defined"
_WITNESS = (ONE, "one explicit witness (REFUTED or nothing; never VERIFIED)")
QUANTIFIES = {
    "consistency": (FOR_ALL, "every state u (every state of the stated domain, for a system)"),
    "conservation": (FOR_ALL, "every periodic state"),
    "positivity": (FOR_ALL, "every state (the update is the linear one at every state), every nu in the claimed range"),
    "entropy_stability": (FOR_ALL, "every pair of states (uL, uR)"),
    "monotonicity": (FOR_ALL, "every stencil state within the CFL bound"),
    "steady_nonentropy_step": _WITNESS,
    "steady_nonentropy_step_semidiscrete": _WITNESS,
    "truncation_order": (FOR_ALL, "every smooth solution"),
    "von_neumann": (FOR_ALL, "every grid function (the update is the linear one at every state), every theta, "
                    "every nu in the claimed range"),
    "von_neumann_small_cfl": (FOR_ALL, "every grid function, every theta, every nu in (0, nu0]"),
    "lax_richtmyer_scope": (FOR_ALL, "every state (the update is linear with constant coefficients), and the "
                            "spec's own study"),
    "hyperbolicity": (FOR_ALL, "every state of the stated domain"),
    "depth_positivity_exact": (FOR_ALL, "every positive stencil state within the CFL bound"),
    "euler_positivity": (FOR_ALL, "every periodic state with rho > 0 and p > 0 within the CFL bound"),
    "maxwell_energy": (FOR_ALL, "every periodic state and every dt/dx > 0 within the CFL bound"),
    "tvd_harten": (FOR_ALL, "every state, every nu in the claimed range"),
    "tv_increase": _WITNESS,
    "truncation_branches": (FOR_ALL, "every stencil sampled from smooth data"),
    "truncation_smooth_data": _WITNESS,
    "max_principle_violation": _WITNESS,
    "tvd_linear": (FOR_ALL, "every grid function, every nu in the claimed range"),
    "max_principle_linear": (FOR_ALL, "every grid function, every nu in the claimed range"),
    "flux_lipschitz": (FOR_ALL, "every state"),
    "shock_scope_monotone": (FOR_ALL, "every state between uR and uL of each shock case the spec lists"),
    "shock_scope_tvd": (LISTED, "the dt/dx of the shock cases the spec lists"),
    "stationary_rh_violation": _WITNESS,
    "stationary_shock_rh_violation": _WITNESS,
    "stated_identity": (WHERE_DEFINED, "every state (and lam, nu, theta) in the stated domain at which every "
                        "denominator is non-zero"),
    "ssp": (FOR_ALL, "every state, every nu in [0, cfl]"),
    "ssp_linear": (FOR_ALL, "every grid function, every nu in [0, cfl]"),
    "ssp_violation": _WITNESS,
    "ssp_stage_violation": _WITNESS,
    "ssp_class": (FOR_ALL, "every method of the class, every convex set and forward-Euler operator"),
    "ssp_coefficient": (LISTED, "nothing: a relation between numbers computed from the stated tableau"),
    "monotone_class": (FOR_ALL, "every flux of the class, every state"),
    "max_principle_class": (FOR_ALL, "every flux of the class, every state"),
    **{c: (FOR_ALL, "every state, for one member of the class (found by the check)")
       for c in ("monotone_class_exists", "max_principle_class_exists", "limiter_class_exists", "ssp_class_exists")},
    "godunov_barrier": (FOR_ALL, "every scheme of the class, every non-integer nu of the range"),
    "conservation_class": (FOR_ALL, "every flux of the class, every periodic state"),
    "limiter_class": (FOR_ALL, "every limiter of the class, every state (PROVES_ITS_DENOMINATORS: no rule needed)"),
    "incremental_form_tvd": (FOR_ALL, "every scheme of the class (a point of the conditions at each interface), "
                             "every periodic state"),
    "incremental_form_max_principle": (FOR_ALL, "every scheme of the class (a point of the conditions at each "
                                       "interface), every periodic state"),
}
# A refuting witness at dt/dx = 0. The witness dict of every check that refutes at a value of nu or lam carries
# that value under one of these keys (positivity: violating_nu; truncation_order: nu_value, lam_value; the
# others: nu, lam, at the top or in a 'counterexample', 'negative' or 'rows' entry), and `_at_zero_cfl` reads
# it there. The regular expression on the printed detail ('at nu = 0', 'lam = 0') is asked only of a row whose
# witness carries no such number: a row made by hand, or a check added later without the field.
_CFL_KEYS = ("nu", "lam", "violating_nu", "nu_value", "lam_value")
_AT_ZERO_CFL = re.compile(r"\b(?:nu|lam) = 0(?![\d./])")


def witness_cfl(witness) -> list[Fraction]:
    """The values of nu and lam a witness carries (`_CFL_KEYS`, at any depth), as Fractions. An entry under one
    of the keys that is no number (the formula 'nu: 1*lam (a = 1)', a range of nu) is passed over."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in _CFL_KEYS and isinstance(v, str):
                    try:
                        out.append(Fraction(v))
                    except (ValueError, ZeroDivisionError):
                        pass
                else:
                    walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                walk(v)
    walk(witness)
    return out


def _at_zero_cfl(row: dict) -> bool:
    """Does the refuting witness of the row sit at nu = 0 or lam = 0? From the witness where it carries the
    value, from the printed detail otherwise."""
    values = witness_cfl(row["witness"])
    return any(v == 0 for v in values) if values else bool(_AT_ZERO_CFL.search(row["detail"]))


def partial_domain(spec: dict) -> tuple[list[str], list[str]]:
    """(the denominators the spec writes that are not non-zero constants, as text; those of them that may be 0
    at a state a refuting witness uses). The second list leaves out a denominator that is a monomial in
    variables the witness searches keep non-zero: lam = dt/dx (taken to be > 0 at every witness; what backs
    that is said in `_on_the_domain`) and, for a system, the variables its domain declares positive (h, g and
    their stencil copies; the system searches draw them positive). Anything else (a state variable, a sum,
    something outside the fragment of `defined`) is on it."""
    nodes = _denominators(spec)
    safe = {"lam", "pi"} | _declared_positive(spec)
    return list(nodes), [text for text, d in nodes.items() if not monomial_in(d, safe)]


def _denominators(spec: dict) -> dict:
    """as written -> node, for every denominator of the spec that is not a non-zero constant."""
    nodes: dict = {}
    for _, e in expressions(spec):
        for d in denominator_nodes(e):
            nodes.setdefault(as_written(d), d)
    return nodes


def _declared_positive(spec: dict) -> set:
    """The variables a system's stated domain declares positive, with their stencil copies."""
    if "pde" in spec and systems.is_system(spec):            # a class-only spec has no pde block
        try:
            return systems.read(spec)["positive"] | set(spec["pde"].get("domain", {}))
        except Exception:                                # noqa: BLE001 (a spec the system reader rejects)
            pass
    return set()


def reached(spec: dict) -> list[str]:
    """The written denominators that are 0 at a state a for-all claim quantifies over: all of them except a
    monomial in what no claim here quantifies over as a state. That is dt/dx (lam, and nu = a*lam), a constant
    the spec names in `params`, a variable the stated domain of a system declares positive, and, in a stated
    amplification factor, the Fourier variable z = e^{i theta} (the identity is one of Laurent polynomials in
    z; |z| = 1). Everything else counts as a state variable: a stencil value, a sum, a symbol we do not know,
    something outside the fragment of `defined`."""
    outside = _not_states(spec)
    return [text for text, d in _denominators(spec).items() if not monomial_in(d, outside)]


def _not_states(spec: dict) -> set:
    """The names no claim here quantifies over as a state (see `reached`)."""
    outside = {"lam", "nu", "pi"} | set(spec.get("params", {})) | _declared_positive(spec)
    block = spec.get("claims", {}).get("stated_identity")
    if isinstance(block, dict) and block.get("form") == "amplification":
        outside.add("z")
    return outside


def undefined_state(spec: dict) -> tuple[str, dict] | None:
    """(denominator as written, state) for the first reached denominator (`reached`) that is exactly 0 at a
    state (`defined.zero_state`: the state variables get rational values, and the denominator is then the zero
    function of what is left, dt/dx and the params whatever their values); None when no such state is found.
    At that state the spec's expressions have no value, so a claim about every state is about a set on which
    the spec is not defined: ill-posed input (MALFORMED), with the state as the witness (`vanishes_at` replays
    it). The state is a point of every set the for-all checks quantify over that does not bound the variable:
    all states, the stencil states within a CFL bound (lam free), the states of a system's stated domain (the
    variables it declares positive are not assigned)."""
    outside = _not_states(spec)
    nodes = _denominators(spec)
    for text in reached(spec):
        state = zero_state(nodes[text], outside)
        if state is not None:
            return text, state
    return None


def partial_domain_row(r: dict, text: str, state: dict) -> dict:
    """The MALFORMED row of a for-all check on a spec whose denominator `text` is 0 at `state`."""
    shown = ", ".join(f"{v} = {q}" for v, q in state.items())
    return checks.ill_posed(
        r["check"], r["claim"],
        f"the claim is about every state, and the spec is undefined at some of them: it divides by {text}, which "
        f"is 0 at {shown} (exact: those values put in, {text} is identically 0 in what is left); the check's "
        f"{r['status']} would be about the states where {text} is non-zero only. What it found there: {r['detail']}",
        {"denominator": text, "state": {v: str(q) for v, q in state.items()}}, r["assumptions"])


def _on_the_domain(spec: dict, rows: list[dict], narrow: bool = False) -> list[dict]:
    """P1 of the partial-domain policy, applied to the finished rows (see the module docstring). With `narrow`
    the quantifier rule is left out: the rows as they hold where every denominator is non-zero, which `check`
    uses only to say, in a claim's detail, what was established."""
    dens, risky = partial_domain(spec)
    if not dens:
        return rows
    states = [] if narrow else reached(spec)
    zero = undefined_state(spec) if states else None
    out = []
    for r in rows:
        if r["status"] not in (checks.VERIFIED, checks.REFUTED) or r["check"] in PROVES_ITS_DENOMINATORS:
            out.append(r)
            continue
        if zero and QUANTIFIES.get(r["check"], (FOR_ALL,))[0] == FOR_ALL:
            out.append(partial_domain_row(r, *zero))
            continue
        if _settled(r, dens):
            out.append({**r, "assumptions": r["assumptions"] + [DENOMINATORS + ", ".join(dens)]})
            continue
        if r["status"] == checks.VERIFIED and states and QUANTIFIES.get(r["check"], (FOR_ALL,))[0] == FOR_ALL:
            out.append(checks.result(r["check"], checks.UNKNOWN, r["claim"], not_decided(states, r["detail"]),
                                     r["witness"], r["assumptions"]))
            continue
        at_risk = risky
        if r["status"] == checks.REFUTED and not risky and _at_zero_cfl(r):
            # lam is taken to be non-zero at every witness. The one way we know to get lam = 0 is a claimed
            # range of nu = a*lam that starts at 0 (positivity, von Neumann, the linear and SSP checks), refuted
            # at its end nu = 0. The witness carries its nu and lam (`witness_cfl`), so the point itself is asked.
            at_risk = [d for d in dens if "lam" in d]
        if r["status"] == checks.REFUTED and at_risk and r["check"] not in WITNESS_WHERE_DEFINED:
            out.append(checks.result(
                r["check"], checks.UNKNOWN, r["claim"],
                f"not counted as a refutation: the spec divides by {', '.join(at_risk)}, which is 0 at some states, "
                f"and this check does not test that its witness lies where the spec is defined. What it found: "
                f"{r['detail']}", r["witness"], r["assumptions"]))
        else:
            out.append({**r, "assumptions": r["assumptions"] + [DENOMINATORS + ", ".join(dens)]})
    return out


# The domain a VERIFIED row rests on must have a point (docs/FAULTS.md, 2026-12-13): a for-all claim over an empty
# set is true of nothing. The restrictions that bound dt/dx: the claimed range of nu = a*lam of the checks below,
# and the assumption lines whose text is one of the forms below. A line not of these forms bounds no lam (the state
# bounds lam*|uL| <= c of entropy_stability, the shallow-water CFL line, whose check refuses c <= 0 itself, prose).
# A range of nu with no constant speed a, or a state bound with f' not affine, is not read as a bound: the row is
# UNKNOWN (no committed spec reaches either; each check before refuses such a flux, except ssp with cfl = 0, which
# is read exactly as dt = 0).
NU_RANGE = {"positivity": "positive_cfl", "von_neumann": "von_neumann_cfl", "tvd_linear": "tvd_cfl",
            "max_principle_linear": "tvd_cfl", "tvd_harten": "tvd_cfl", "ssp": "ssp", "ssp_linear": "ssp"}
_LAM_POSITIVE = re.compile(r"lam = dt/dx > 0\b|lam > 0$")
_LAM_NONZERO = ("lam = dt/dx != 0", "lam is non-zero", "nu is non-zero")
_STATE_CFL = re.compile(r"every state u in the stencil has lam\*\|f'\(u\)\| <= (\S+)$")
_NU_CFL = re.compile(r"nu = a\*lam with \|nu\| <= (\S+)$")


def _speed(spec: dict) -> Fraction | None:
    """a for a flux f = a*u, else None."""
    try:
        f = checks.P.from_expr(checks.pde_flux(spec))
    except Exception:                                    # noqa: BLE001 (no pde block, outside the fragment)
        return None
    one = ((("v", "u"), 1),)
    return f[one] if list(f) == [one] else None


NO_SPEED = ("a nu range for a non-linear flux bounds no lam (the check's proof needs lam*|f'(u)| <= c at every "
            "state, and the spec gives no state box)")
NOT_AFFINE = ("a state bound lam*|f'(u)| <= c with f' not affine bounds lam by c / min |f'(u)| over the states, and "
              "that minimum is not decided here")


def _lam_restrictions(spec: dict, r: dict) -> tuple[list, list, list]:
    """(bounds, non-zero, undecided) on lam = dt/dx for the row r: each bound (text, lo, lo strict, hi, hi strict)
    with None for no bound; each non-zero (text, expression in lam and nu); each undecided a text, a restriction
    the row rests on that is not read as a bound on lam (`empty_domain` then makes the VERIFIED UNKNOWN). The
    SSP row with cfl = 0 means dt = 0 whatever the flux ("every stage is u^n"): lam in [0, 0], no speed needed."""
    bounds, nonzero, undecided = [], [], []
    a, cl = _speed(spec), spec.get("claims", {})

    def nu_in(text, lo, hi, lo_strict=False, hi_strict=False):
        if a is None:
            undecided.append(f"{text}: {NO_SPEED}")
        elif a > 0:
            bounds.append((text, lo / a, lo_strict, hi / a, hi_strict))
        else:
            bounds.append((text, hi / a, hi_strict, lo / a, lo_strict))
    key = NU_RANGE.get(r["check"])
    try:
        if key == "ssp" and state_range.declared(spec):
            bounds.append(state_range.lam_bound(spec))
        elif key == "ssp" and isinstance(cl.get("ssp"), dict) and Fraction(cl["ssp"]["cfl"]) == 0:
            bounds.append(("lam in [0, 0] (claims.ssp.cfl = 0: dt = 0)", Fraction(0), False, Fraction(0), False))
        elif key == "ssp" and isinstance(cl.get("ssp"), dict):
            nu_in(f"nu = a*lam in [0, {cl['ssp']['cfl']}] (claims.ssp.cfl)", Fraction(0), Fraction(cl["ssp"]["cfl"]))
        elif key == "tvd_cfl" and "courant_speed" in cl and isinstance(cl[key], (list, tuple)) and len(cl[key]) == 2:
            hi = Fraction(cl[key][1])                  # nu = lam*max_j |s_j| >= 0, and a state's speeds scale it freely
            bounds.append((f"nu = lam*max_j |s_j| in [{cl[key][0]}, {hi}] (claims.tvd_cfl, claims.courant_speed): "
                           f"{'every lam > 0 has states in it' if hi >= 0 else 'nu >= 0, so no lam'}",
                           Fraction(0), True, None if hi >= 0 else Fraction(0), False))
        elif key and isinstance(cl.get(key), (list, tuple)) and len(cl[key]) == 2:
            lo, hi = (Fraction(x) for x in cl[key])
            nu_in(f"nu = a*lam in [{lo}, {hi}] (claims.{key})", lo, hi)
    except (ValueError, TypeError, ZeroDivisionError, KeyError):
        undecided.append(f"claims.{key}: not read as two numbers")
    nodes = _denominators(spec)
    for s in r["assumptions"]:
        if _LAM_POSITIVE.match(s):
            bounds.append((s, Fraction(0), True, None, False))
        elif s in _LAM_NONZERO:
            nonzero.append((s, parse(s.split()[0])))
        elif m := _STATE_CFL.match(s):
            fp = checks.P.derivative(checks.P.from_expr(checks.pde_flux(spec)), "u")
            if not fp or set(fp) == {()}:                # f' = b, a constant: |b|*lam <= c
                b = abs(fp.get((), Fraction(0)))
                if b:
                    bounds.append((f"{s} (f' = {fp[()]} at every state)", None, False, Fraction(m[1]) / b, False))
            elif not (checks.P.variables(fp) <= {"u"} and all(k <= 1 for mono in fp for _, k in mono)):
                undecided.append(f"{s} (f' = {checks.P.show(fp)}): {NOT_AFFINE}")
            # f' affine and not constant: f'(u) = 0 at a state, which meets the bound for every lam
        elif (m := _NU_CFL.match(s)) and a is not None:
            c = Fraction(m[1]) / abs(a)
            bounds.append((s, -c, False, c, False))
        elif s.startswith(DENOMINATORS):
            nonzero += [(f"{d} != 0 (a denominator the spec writes)", nodes[d]) for d in nodes]
    return bounds, nonzero, undecided


def empty_domain(spec: dict, r: dict) -> dict | None:
    """The MALFORMED row for a VERIFIED row r whose restrictions on lam (`_lam_restrictions`) have no common
    point, else None. Exact: the bounds are linear in lam with rational ends, so they meet in an interval; it is
    empty, or one point p, where a written denominator that is identically 0 once lam = p and nu = a*p are put in
    (`defined.vanishes_at`) leaves no point; or it has more than one point, and then no finite set of zeros of
    the written denominators (none of them identically zero: `undefined`) empties it. The interval of one point
    with no vanishing denominator (positivity of upwind on [0, 0]) is a domain, and the row stays. When the bounds
    read leave a point but a restriction was not read as a bound (`_lam_restrictions`' undecided), the domain is
    not decided: the UNKNOWN row, with the reason (an empty domain from the bounds read is MALFORMED all the same,
    since a further restriction only removes points)."""
    if r["status"] != checks.VERIFIED:
        return None
    bounds, nonzero, undecided = _lam_restrictions(spec, r)
    lows = [(b[1], b[2], b[0]) for b in bounds if b[1] is not None]
    highs = [(b[3], b[4], b[0]) for b in bounds if b[3] is not None]
    lo = max(lows, key=lambda x: (x[0], x[1]), default=None)
    hi = min(highs, key=lambda x: (x[0], not x[1]), default=None)
    if lo is None or hi is None or lo[0] < hi[0]:
        return _not_decided(r, undecided)
    why = [lo[2], hi[2]] if lo[2] != hi[2] else [lo[2]]
    if lo[0] == hi[0] and not lo[1] and not hi[1]:
        a = _speed(spec)
        point = {"lam": lo[0], **({"nu": a * lo[0]} if a is not None else {})}
        zero = [t for t, e in nonzero if vanishes_at(e, point)]
        if not zero:
            return _not_decided(r, undecided)
        why += zero
        where = f"they leave only lam = {lo[0]}, where {', '.join(t.split(' != ')[0] for t in zero)} is 0"
    elif lo[0] == hi[0]:
        where = f"they meet only at lam = {lo[0]}, which a strict one excludes"
    else:
        where = f"lam >{'' if lo[1] else '='} {lo[0]} and lam <{'' if hi[1] else '='} {hi[0]} do not meet"
    return checks.ill_posed(
        r["check"], r["claim"],
        f"empty domain: no lam = dt/dx satisfies all of: {'; '.join(why)} ({where}); the check's VERIFIED would "
        f"be about no point. What it found: {r['detail']}",
        {"empty domain": why, **({"also asked, not decided exactly": undecided} if undecided else {})},
        r["assumptions"])


def _not_decided(r: dict, undecided: list) -> dict | None:
    """The UNKNOWN row for a VERIFIED row r whose domain in lam rests on the undecided restrictions, else None."""
    if not undecided:
        return None
    return checks.result(
        r["check"], checks.UNKNOWN, r["claim"],
        f"not decided: whether some lam = dt/dx meets every restriction this check rests on: {'; '.join(undecided)}. "
        f"The check's VERIFIED is withheld. What it found: {r['detail']}",
        {**r["witness"], "domain not decided": undecided}, r["assumptions"])


def _nonempty(spec: dict, rows: list[dict]) -> list[dict]:
    """The rows with every VERIFIED whose domain is empty (`empty_domain`) made MALFORMED, and every one whose
    domain is not decided UNKNOWN."""
    return [empty_domain(spec, r) or r for r in rows]


# The checkers whose rows are not named after the function: (module, function) -> the check names of the rows
# it returns for a spec. Every other checker returns one row, named after the function.
ROWS_OF = {("convergence", "studies"): convergence.study_keys,
           ("systems", "riemann_studies"): lambda spec: ["depth_positivity", "riemann_l1"],
           ("scalar_riemann", "study"): lambda spec: ["riemann_l1"],
           ("shock", "study"): lambda spec: ["shock_speed"],
           ("entropy", "study"): lambda spec: ["entropy_rarefaction"]}


def rows_of(f, spec: dict) -> list[str]:
    """The check names of the rows the checker f returns for the spec."""
    names = ROWS_OF.get((f.__module__.rsplit(".", 1)[-1], f.__name__))
    return names(spec) if names else [f.__name__]


def _run(f, *args) -> list[dict]:
    """The rows of one checker; if it leaves the decided fragment without saying so, an UNKNOWN row for each
    check it would have returned (`rows_of`), so that a named claim sees them as its evidence, undecided."""
    try:
        out = f(*args)
    except (checks.P.Undecided, ZeroDivisionError) as ex:
        why = "a division by zero in exact arithmetic" if isinstance(ex, ZeroDivisionError) else str(ex)
        return [checks.result(name, checks.UNKNOWN, name, f"not decided: {why}") for name in rows_of(f, args[0])]
    return out if isinstance(out, list) else [out]


def check(spec: dict, shock_grids=shock.GRIDS, rarefaction_grids=entropy.GRIDS, riemann_grids=None) -> dict:
    """The report of the spec. An input past the checker's bounds (physverify/limits.py) is refused: the
    refusal (`limits.OutsideBounds`, a ValueError) is raised, as the parser's refusals are; so is the language's
    ValueError on printing a number too long to print, turned into such a refusal here. A JSON number in
    `params` or `claims` is read as the decimal it prints (`exact_numbers`)."""
    try:
        return _check(exact_numbers(spec), shock_grids, rarefaction_grids, riemann_grids)
    except RecursionError as ex:
        sw_flux.refuse_depth(spec, ex)
    except ValueError as ex:
        limits.refuse_unprintable(ex)
        raise


def _check(spec: dict, shock_grids, rarefaction_grids, riemann_grids) -> dict:
    names = spec.get("named_claims", [])
    claims.validate(names)
    why = undefined(spec)
    if why:                                               # defined at no state: nothing is run, nothing is decided
        row = checks.ill_posed("defined", "every expression of the spec is defined at some state",
                               "; ".join(why),
                               {"undefined": why})
        # no claim's table row reads `defined`, so the verdicts are set here: every named claim needs the spec's
        # expressions, and one of them has no value anywhere
        return {"checks": [row], "claims": [
            {**v, "verdict": claims.MALFORMED, "decided_by": ["defined"],
             "detail": "not judged: input violates the contract; not a verdict on physics: " + row["detail"]}
            for v in claims.judge(names, [row])]}
    raw = _rows(spec, names, shock_grids, rarefaction_grids, riemann_grids)
    out = _nonempty(spec, _on_the_domain(spec, raw))
    verdicts = claims.judge(names, out)
    if state_range.declared(spec):                        # the claim is about data in the stated interval only
        verdicts = [{**v, "statement": state_range.STATEMENT} if v["claim"] == "ssp_preserves" else v for v in verdicts]
    if any(a["status"] != b["status"] for a, b in zip(raw, out)):
        # a claim that would be VERIFIED where every denominator is non-zero, and is not: the reason, and the
        # narrower statement as a finding
        for v, n in zip(verdicts, claims.judge(names, _nonempty(spec, _on_the_domain(spec, raw, narrow=True)))):
            if n["verdict"] == claims.VERIFIED != v["verdict"] != claims.MALFORMED:
                by = claims.rests_on(v["claim"], n["decided_by"])
                v["detail"] = not_decided(reached(spec), f"this claim (by {', '.join(by)}: see the "
                                          f"row{'s' if len(by) > 1 else ''} below)")
    return {"checks": out, "claims": step_keys.withhold(spec, verdicts, CLASS_ONLY)}


def _half_entropy_pair(spec: dict) -> dict | None:
    """The MALFORMED entropy_stability row when claims.entropy_stability gives eta without q or q without eta (an
    entropy pair is both or neither), naming the missing key; else None. Decided here, before
    checks.entropy_stability runs, because checks.py is pinned by sha256 (benchmark/claims_r5/run_r5.py PINS)."""
    given = spec["claims"]["entropy_stability"]
    if ("eta" in given) == ("q" in given):
        return None
    have, missing = ("eta", "q") if "eta" in given else ("q", "eta")
    cfl = given.get("cfl")
    claim = ("semi-discrete entropy stability (Tadmor): Q = -(v(uR) - v(uL))*(F(uL, uR) - F*(uL, uR)) >= 0 "
             "for all uL, uR" + (f" with lam*|uL|, lam*|uR| <= {cfl}" if cfl else ""))
    return checks.ill_posed("entropy_stability", claim,
                            f"claims.entropy_stability gives {have} without {missing}: an entropy pair is (eta, q), "
                            f"both or neither (neither: the default for Burgers' u^2/2); the missing key is "
                            f"'{missing}', so the spec, not the scheme, is at fault",
                            {"missing key": missing, "given": {have: given[have]}})


def _rows(spec: dict, names, shock_grids, rarefaction_grids, riemann_grids) -> list[dict]:
    """The raw rows: every checker the spec asks for, each through `_run`."""
    if names and set(names) <= set(CLASS_ONLY):          # claims about a class (coefficients, fluxes, limiters): no scheme
        return [r for n, f in CLASS_ONLY.items() if n in names for r in _run(f, spec)]
    if systems.is_system(spec):
        return systems.check_all(spec, riemann_grids, _run)
    params = spec.get("claims", {})
    wanted = {c for n in names for c, *_ in claims.CLAIMS[n][1]}
    out: list[dict] = []
    run = lambda f, *args: out.extend(_run(f, *args))
    for f in (checks.consistency, checks.conservation, checks.positivity):
        run(f, spec)
    if "test" in spec:
        run(convergence.studies, spec)
    if "shock_speed" in params:
        run(shock.study, spec, shock_grids)
    if "entropy_stability" in params or "entropy_stability" in wanted:
        # a named claim can need Tadmor's check without the spec claiming it: run it with the defaults
        tadmor = {**spec, "claims": {"entropy_stability": {}, **params}}
        half = _half_entropy_pair(tadmor)
        if half:
            out.append(half)
        else:
            run(checks.entropy_stability, tadmor)
    if "monotone_cfl" in params or "monotone_under_cfl" in names:
        run(checks.monotonicity, spec)
    if "steady_nonentropy_step" in wanted:
        run(checks.steady_nonentropy_step, spec)
    if "steady_nonentropy_step_semidiscrete" in wanted:
        run(checks.steady_nonentropy_step_semidiscrete, spec)
    if "stationary_rh_violation" in wanted:
        run(fixedjump.stationary_rh_violation, spec)
    if "stationary_shock_rh_violation" in wanted:
        run(fixedjump.stationary_shock_rh_violation, spec)
    if "entropy_rarefaction" in params:
        run(entropy.study, spec, rarefaction_grids)
    if "riemann" in params:                               # the scalar riemann_l1 (systems: systems.check_all)
        run(scalar_riemann.study, spec, riemann_grids)
    if "consistent_order" in params or "consistent_order_p" in names:
        run(linear.truncation_order, spec)
        if "converges_order_p" in names:
            run(linear.lax_richtmyer_scope, spec)
    if "von_neumann_cfl" in params or "von_neumann_stable_under_cfl" in names:
        run(linear.von_neumann, spec)
    if "von_neumann_small_cfl" in wanted:
        run(linear.von_neumann_small_cfl, spec)
    if "tvd_cfl" in params or {"tvd_under_cfl", "local_max_principle_under_cfl"} & set(names):
        for f in (limiters.tvd_harten, limiters.tv_increase, linear.tvd_linear):
            run(f, spec)
    if "local_max_principle_under_cfl" in names:
        for f in (limiters.max_principle_violation, linear.max_principle_linear):
            run(f, spec)
    if "stated_identity" in params or "stated_identity" in names:
        run(identity.stated_identity, spec)
    if "smooth_truncation" in params or "truncation_order_smooth_data" in names:
        for f in (limiters.truncation_branches, limiters.truncation_smooth_data):
            run(f, spec)
    if "ssp" in params or "ssp_preserves" in names:
        for f in state_range.checkers(spec) if state_range.declared(spec) else (ssp.ssp, ssp.ssp_linear, ssp.ssp_violation):
            run(f, spec)
    for n, f in CLASS_ONLY.items():
        if n in names:
            run(f, spec)
    # preconditions of the convergence rows for correct_shock_speed and limit_is_weak_solution
    for c, f in (("flux_lipschitz", shockspeed.flux_lipschitz), ("shock_scope_monotone", shockspeed.shock_scope_monotone),
                 ("shock_scope_tvd", shockspeed.shock_scope_tvd)):
        if any(c in row[3] for n in names for row in claims.CLAIMS[n][1] if len(row) > 3):
            run(f, spec)
    return out


FAILURES = (checks.REFUTED, convergence.REFUTED_EMPIRICALLY, convergence.SUSPICIOUS)


def malformed(report: dict) -> list[str]:
    """The named claims whose input is ill-posed (MALFORMED: `checks.ill_posed`); with no named claims, the raw
    checks that say so. Not failures of the claims: the input breaks the contract."""
    if report["claims"]:
        return [v["claim"] for v in report["claims"] if v["verdict"] == claims.MALFORMED]
    return [r["check"] for r in report["checks"] if r["status"] == checks.MALFORMED]


def failed(report: dict) -> list[str]:
    """The failing named claims; with no named claims, the failing raw checks."""
    if report["claims"]:
        return [v["claim"] for v in report["claims"] if v["verdict"] in claims.FAILURES]
    return [r["check"] for r in report["checks"] if r["status"] in FAILURES]


def render(spec: dict, report: dict) -> str:
    bad, ill, results = failed(report), malformed(report), report["checks"]
    head = "; ".join([f"FAILS {', '.join(bad)}"] * bool(bad) + [f"MALFORMED {', '.join(ill)}"] * bool(ill))
    lines = [f"## {spec['name']}: " + (head or "no claim refuted")]
    if report["claims"]:
        lines.append("claims (judged by the table in claims.py):")
    for v in report["claims"]:
        g = f", {v['guarantee']}" if v["guarantee"] else ""
        loud = "!!! " if v["verdict"] == claims.INCONSISTENT else ""
        lines.append(f"- {loud}[{v['verdict']}] ({v['claim']}{g}) {v['statement']}")
        ev = "; ".join(f"{e['check']} {e['relation']} {e['status']} -> {e['gives']}"
                       + (f" (requires {', '.join(e['unmet'])})" if e.get("unmet") else "") for e in v["evidence"])
        lines.append(f"    evidence: {ev or 'none'}")
        if v["detail"]:
            lines.append(f"    {v['detail']}")
        for a in v["assumes"]:
            lines.append(f"    assumes: {a}")
    if report["claims"]:
        lines.append("checks (raw evidence):")
    for r in results:
        g = f", {r['guarantee']}" if r["guarantee"] else ""
        lines.append(f"- [{r['status']}] ({r['check']}{g}) {r['claim']}")
        if "read_back" in r:
            lines.append(f"    {r['read_back']}")
        if r["detail"]:
            lines.append(f"    {r['detail']}")
        for a in r["assumptions"]:
            lines.append(f"    assumes: {a}")
        w = r["witness"]
        if "table" in w:
            lines.append(f"    study: {w['study']}")
            lines += [f"      {row}" for row in w["table"]]
        elif w:
            for k, v in w.items():
                lines.append(f"    {k}: {v}")
    return "\n".join(lines)
