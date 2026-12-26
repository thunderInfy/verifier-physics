"""The all-n layer: claims that a scheme keeps a property at every time step, from a one-step kind by induction.

A one-step kind of the scheme layer says: for every state u in a set S (or for every state, of a functional V),
one step T keeps it: T u in S (V(T u) <= V(u)). If T is the same map at every step, induction on n gives the
claim for every n (lean/PhysVerify/AllN.lean: `iterate_mem` for a set, `iterate_le` for a functional). This
module adds no numerics: it runs the one-step check (`schemes.check`) and maps its verdict.

    one step VERIFIED, refusal rule passes  -> VERIFIED, citing the one-step verdict and the lemma
    one step REFUTED, refusal rule passes   -> REFUTED: the one-step witness is a witness at n = 1
    any other one-step answer               -> that answer, passed through
    the refusal rule fails                  -> REFUSED, with the reasons; not a verdict, and nothing is run

The refusal rule (`refusals`) reads the spec, never prose: the layer answers only when the spec makes the step
map the same at every step. See docs/ALL_N_LAYER.md for the kinds that qualify and why the others do not.

A spec asks for the layer with a top-level `all_n` block: {"claims": [names from ALL_N], "step": "fixed"}.
`python -m physverify.all_n spec.json` prints the verdicts as JSON.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction

from . import limits
from .expr import parse, variables
from .schemes import check as one_step_check, exact_numbers, load
from .schemes.checks import STENCIL5

REFUSED = "REFUSED"
SET, FUNCTIONAL = "set", "functional"
LEMMA = {SET: "PhysVerify.AllN.iterate_mem", FUNCTIONAL: "PhysVerify.AllN.iterate_le"}
_POSITIVE = ("S = {u : u_i >= 0 for every i}", SET)
_BOX = ("S = [m, M]^N with m = min_j u^0_j, M = max_j u^0_j: a new value that lies between values of its "
        "stencil, or between the smallest and largest value of the data, stays in [m, M]", SET)
_TV = ("V = TV, the total variation sum_i |u_{i+1} - u_i|; iterated by transitivity", FUNCTIONAL)

# all-n name -> (one-step kind, the claims key the one-step check reads, statement). The set or functional of
# each is `invariant` below (for ssp_preserves it depends on claims.ssp.property).
ALL_N = {
    "positive_under_cfl_all_n": (
        "positive_under_cfl", "positive_cfl",
        "for every fixed nu = a*dt/dx in claims.positive_cfl, used at every step: data u^0 >= 0 give u^n >= 0 for "
        "every n"),
    "local_max_principle_under_cfl_all_n": (
        "local_max_principle_under_cfl", "tvd_cfl",
        "for every fixed nu = a*dt/dx in claims.tvd_cfl, used at every step: min_j u^0_j <= u^n_i <= max_j u^0_j for "
        "every n and every i (the global bound of the initial data, which the local principle gives by induction)"),
    "tvd_under_cfl_all_n": (
        "tvd_under_cfl", "tvd_cfl",
        "for every fixed nu = a*dt/dx in claims.tvd_cfl, used at every step: TV(u^n) <= TV(u^0) for every n"),
    "ssp_preserves_all_n": (
        "ssp_preserves", "ssp",
        "for every fixed nu = a*dt/dx in [0, claims.ssp.cfl], used at every step, the Runge-Kutta step keeps the "
        "claimed property for every n: u^n >= 0 (positivity), TV(u^n) <= TV(u^0) (tvd), or "
        "min_j u^0_j <= u^n_i <= max_j u^0_j (max_principle)"),
}

# The keys the layer knows. Anything else under pde or scheme, or at the top level, may make the step depend on
# n (a source, a boundary condition, a coefficient given some other way): the layer refuses it.
TOP_KEYS = {"name", "pde", "scheme", "params", "named_claims", "claims", "test", "all_n"}
PDE_KEYS = {"flux"}
SCHEME_KEYS = {"numerical_flux", "update"}
# The names an expression of a step may use: the stencil, dt/dx, pi. A param with a number is substituted.
STEP_NAMES = {"u", "uL", "uR", "uLL", "uRR", *STENCIL5, "lam", "nu", "pi"}
STEPS = ("fixed",)


def invariant(name: str, spec: dict) -> tuple[str, str] | None:
    """(the set or functional, SET or FUNCTIONAL) of an all-n claim on this spec; None if the spec does not fix
    it (an ssp block without one of the three properties)."""
    kind = ALL_N[name][0]
    if kind == "positive_under_cfl":
        return _POSITIVE
    if kind == "local_max_principle_under_cfl":
        return _BOX
    if kind == "tvd_under_cfl":
        return _TV
    prop = (spec.get("claims", {}).get("ssp") or {}).get("property") if isinstance(spec.get("claims"), dict) else None
    return {"positivity": _POSITIVE, "max_principle": _BOX, "tvd": _TV}.get(prop)


def _number(x) -> bool:
    try:
        limits.fraction(x)
        return True
    except limits.OutsideBounds:
        raise
    except (ValueError, ZeroDivisionError, TypeError):
        return False


def _strings(x, where):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(v, f"{where}.{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from _strings(v, f"{where}[{i}]")
    elif isinstance(x, str):
        yield where, x


def refusals(spec: dict, name: str) -> list[str]:
    """Why the layer will not answer the all-n claim `name` on this spec: [] when the step map T is fixed by the
    spec as the same map at every step. Read from the spec only:

    - `all_n.step` is "fixed": one dt/dx for every step (inside the claimed range). Absent, "adaptive", a
      formula or anything else: refused (an adaptive step is chosen from the state, so T changes with n).
    - no top-level field, and no field under `pde` or `scheme`, that the layer does not know (a source, a
      boundary condition, a time-dependent coefficient written some other way).
    - every param is a number (a param with no value may change from step to step).
    - every expression of `pde` and `scheme` uses only the stencil names, lam, nu, pi and the params: a name
      such as t, n or x is refused (a coefficient, flux or source that depends on the time or the step).
    - the claim's own parameters (`claims.<key>`) are numbers (and the method of an ssp block a name or a
      table of numbers), so the claimed range, and with it S, is the same at every step.
    - the spec is scalar (no system qualifies) and the set or functional is fixed (`invariant`)."""
    out = []
    kind, key, _ = ALL_N[name]
    block = spec.get("all_n")
    step = block.get("step") if isinstance(block, dict) else None
    if step not in STEPS:
        out.append(f"all_n.step is {step!r}, not 'fixed': the spec does not make dt/dx the same at every step "
                   "(an adaptive or unstated step changes the step map with n)")
    extra = sorted(set(spec) - TOP_KEYS)
    if extra:
        out.append(f"top-level fields the layer does not read: {extra}; they may make the step depend on n")
    pde, scheme = spec.get("pde", {}), spec.get("scheme", {})
    if not isinstance(pde, dict) or not isinstance(scheme, dict):
        return out + ["pde and scheme must be objects"]
    if isinstance(pde.get("flux"), list):
        return out + ["a system: no all-n kind covers systems (docs/ALL_N_LAYER.md)"]
    for where, d, known in (("pde", pde, PDE_KEYS), ("scheme", scheme, SCHEME_KEYS)):
        if set(d) - known:
            out.append(f"fields under {where} the layer does not read: {sorted(set(d) - known)}; they may make the "
                       "step depend on n")
    params = spec.get("params", {})
    if not isinstance(params, dict):
        return out + ["params must be an object"]
    loose = sorted(k for k, v in params.items() if not _number(v))
    if loose:
        out.append(f"params without a number: {loose}; a coefficient without a value may change with n")
    known = STEP_NAMES | {k for k in params if k not in loose}
    for where, text in [*_strings(pde, "pde"), *_strings(scheme, "scheme")]:
        try:
            names = variables(parse(text))
        except limits.OutsideBounds:
            raise
        except Exception as ex:                                # noqa: BLE001 (the one-step check would refuse it)
            out.append(f"{where} does not parse: {ex}")
            continue
        free = sorted(names - known)
        if free:
            out.append(f"{where} uses {free}, which the spec does not fix as constants: a coefficient, flux or "
                       "source that may depend on the time or the step")
    claims = spec.get("claims", {})
    claim = claims.get(key) if isinstance(claims, dict) else None
    if kind == "ssp_preserves":
        if not isinstance(claim, dict) or not _number(claim.get("cfl")):
            out.append("claims.ssp.cfl is not a number: the claimed range is not fixed")
        elif not _fixed_method(claim.get("method")):
            out.append("claims.ssp.method is neither a name nor a table of numbers")
        elif "state_range" in claim:
            out.append("claims.ssp.state_range restricts the data to an interval; the all-n statement does not say so")
    elif not (isinstance(claim, list) and len(claim) == 2 and all(_number(x) for x in claim)):
        out.append(f"claims.{key} is not a range of two numbers: the claimed range, and with it S, is not fixed")
    if invariant(name, spec) is None:
        out.append("claims.ssp.property is not one of positivity, tvd, max_principle: no fixed set or functional")
    return out


def _fixed_method(m) -> bool:
    if isinstance(m, str):
        return True
    return isinstance(m, dict) and len(m) == 1 and all(_number(x) for x in _leaves(m))


def _leaves(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _leaves(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _leaves(v)
    else:
        yield x


def _row(report: dict, check: str) -> dict | None:
    return next((r for r in report["checks"] if r["check"] == check), None)


def _global_violation(row: dict) -> bool:
    """Does a local-maximum-principle refutation also break the global bound at n = 1? max_principle_linear: yes,
    always (data 1 at one cell and 0 elsewhere, a new value c_k < 0). max_principle_violation: when the new value
    is outside [min, max] of the whole periodic state it prints, compared here (no new arithmetic)."""
    if row["check"] == "max_principle_linear":
        return True
    w = row.get("witness") or {}
    try:
        u = [Fraction(x) for x in w["periodic state u^n"]]
        v = Fraction(w["u_i^{n+1}"])
    except (KeyError, ValueError, TypeError, ZeroDivisionError):
        return False
    return not min(u) <= v <= max(u)


def judge(name: str, spec: dict, report: dict | None = None) -> dict:
    """The all-n verdict of `name` on the spec. `report` is the one-step report (`schemes.check` with the
    one-step kind named); it is made here when not given, and only when the refusal rule passes."""
    if name not in ALL_N:
        raise ValueError(f"unknown all-n claim {name!r}; known: {sorted(ALL_N)}")
    kind, _, statement = ALL_N[name]
    spec = exact_numbers(spec)                    # its numbers as check reads them
    out = {"claim": name, "of": kind, "statement": statement, "verdict": None, "one_step": None, "cites": [],
           "refusal": [], "assumes": [], "witness": {}, "detail": ""}
    why = refusals(spec, name)
    if why:
        out.update(verdict=REFUSED, refusal=why,
                   detail="not a verdict: the spec does not make the step map the same at every step (" +
                          "; ".join(why) + ")")
        return out
    if report is None:
        report = one_step_check({**spec, "named_claims": [kind]})
    one = next(v for v in report["claims"] if v["claim"] == kind)
    what, how = invariant(name, spec)
    out.update(one_step=one["verdict"], guarantee=one.get("guarantee", ""), assumes=list(one.get("assumes", [])))
    if one["verdict"] == "VERIFIED":
        out.update(verdict="VERIFIED", cites=[f"{kind} (one step): VERIFIED", LEMMA[how]],
                   detail=f"one step keeps it ({kind} VERIFIED, by {', '.join(one['decided_by'])}); {what}; the "
                          f"step map is the same at every step (all_n.step = fixed), so {LEMMA[how]} gives every n")
        out["assumes"].append("the same step map at every step: one dt/dx (nu) from the claimed range, the spec's "
                              "flux or update with constant coefficients")
    elif one["verdict"] == "REFUTED":
        rows = [r for r in (_row(report, c) for c in one["decided_by"]) if r is not None]
        if kind == "local_max_principle_under_cfl":
            rows = [r for r in rows if _global_violation(r)]
        if not rows:
            out.update(verdict="UNKNOWN", detail="no one-step witness is shown to be a witness at n = 1 (for the "
                       "local maximum principle: a value outside its stencil's range need not leave the range of the "
                       "whole data, which is what the all-n claim bounds)")
        else:
            out.update(verdict="REFUTED", cites=[f"{kind} (one step): REFUTED"],
                       witness={"n": 1, "one_step": {r["check"]: r.get("witness") for r in rows}},
                       detail=f"the one-step witness ({', '.join(r['check'] for r in rows)}) is a witness at n = 1: initial "
                              "data in S (or of finite V) whose first step leaves S (or raises V)")
    else:
        out.update(verdict=one["verdict"], detail=f"the one-step answer, passed through: {kind} is "
                   f"{one['verdict']}" + (f" ({one['detail']})" if one.get("detail") else ""))
    return out


def check(spec: dict) -> dict:
    """{"all_n": one verdict per name of spec["all_n"]["claims"], "one_step": the one-step report or None}."""
    spec = exact_numbers(spec)
    block = spec.get("all_n")
    names = block.get("claims", []) if isinstance(block, dict) else []
    bad = [n for n in names if n not in ALL_N]
    if bad:
        raise ValueError(f"unknown all-n claims {bad}; known: {sorted(ALL_N)}")
    answerable = [n for n in names if not refusals(spec, n)]
    report = one_step_check({**spec, "named_claims": list(dict.fromkeys(ALL_N[n][0] for n in answerable))}) \
        if answerable else None
    return {"all_n": [judge(n, spec, report if n in answerable else None) for n in names], "one_step": report}


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.split("\n\n", 1)[0])
        print("usage: python -m physverify.all_n spec.json")
        return 2
    print(json.dumps(check(load(argv[0]))["all_n"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
