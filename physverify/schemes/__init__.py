"""Checks for discrete schemes: a numerical scheme is a theory of a discrete universe.

`check(spec)` runs the exact structural checks (`checks.py`) and the empirical convergence
studies (`convergence.py`, `shock.py`, `entropy.py`) that the spec asks for. It returns
{"checks": [raw result dicts], "claims": [one verdict per named claim]}. The spec declares its
named claims (`named_claims`); the trusted table in `claims.py` decides what each check result
means for them.

A spec that writes an expression which divides by something identically zero (1/(uL - uL), 0^(-1)) is
not judged: such an expression has a value at no state. `check` then returns one UNKNOWN row (`defined`,
naming the field and the subexpression) and UNKNOWN for every named claim (`undefined`, below).
"""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

from ..defined import why_undefined
from ..expr import lit, parse, substitute
from . import checks, claims, convergence, entropy, fixedjump, identity, limiters, linear, shock, shockspeed, ssp, systems
from . import harten_class, ssp_class

CLASS_ONLY = {"ssp_class_preserves": ssp_class.ssp_class, "ssp_coefficient": ssp_class.ssp_coefficient,
              "tvd_monotone_class": harten_class.monotone_class, "tvd_limiter_class": harten_class.limiter_class}


def load(path) -> dict:
    return json.loads(Path(path).read_text())


_RELATION = re.compile(r"<=|>=|!=|<|>|=")


def undefined(spec: dict) -> list[str]:
    """Why the spec cannot be judged at all: every expression it writes (in pde, scheme, claims or params) that
    divides by something identically zero (`defined.why_undefined`), as 'where: why'. Such an expression has a
    value at no state. The exact checks answer UNKNOWN for it one by one, but the grid studies would run it in
    floating point, where 1/(1/0) is 0 and 1/0 an exception; so `check` asks here first, of every string of the
    spec that parses as an expression (the two sides of a condition 'lhs <= rhs' apart), with the spec's
    params put in. A string that is no expression (a method name, an interval) is not our business here."""
    params, out = {}, []
    for k, v in spec.get("params", {}).items():
        try:
            params[k] = lit(Fraction(v))
        except (ValueError, ZeroDivisionError, TypeError) as ex:      # TypeError: a list, a dict, null
            out.append(f"params.{k}: {v!r} is not a number ({ex})")

    def walk(x, where):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{where}.{k}")
        elif isinstance(x, (list, tuple)):
            for i, v in enumerate(x):
                walk(v, f"{where}[{i}]")
        elif isinstance(x, str):
            for part in _RELATION.split(x):
                try:
                    e = substitute(parse(part), params)
                except Exception:                        # noqa: BLE001 (not an expression)
                    continue
                why = why_undefined(e)
                if why:
                    out.append(f"{where}: {why}")
    for key in ("pde", "scheme", "claims"):
        walk(spec.get(key, {}), key)
    return out


def check(spec: dict, shock_grids=shock.GRIDS, rarefaction_grids=entropy.GRIDS) -> dict:
    names = spec.get("named_claims", [])
    claims.validate(names)
    why = undefined(spec)
    if why:                                               # defined at no state: nothing is run, nothing is decided
        row = checks.result("defined", checks.UNKNOWN, "every expression of the spec is defined at some state",
                            "; ".join(why))
        return {"checks": [row], "claims": [{**v, "detail": "not judged: " + row["detail"]}
                                            for v in claims.judge(names, [row])]}
    if names and set(names) <= set(CLASS_ONLY):          # claims about a class (coefficients, fluxes, limiters): no scheme
        out = [f(spec) for n, f in CLASS_ONLY.items() if n in names]
        return {"checks": out, "claims": claims.judge(names, out)}
    if systems.is_system(spec):
        out = systems.check_all(spec)
        return {"checks": out, "claims": claims.judge(names, out)}
    params = spec.get("claims", {})
    wanted = {c for n in names for c, *_ in claims.CLAIMS[n][1]}
    out = [checks.consistency(spec), checks.conservation(spec), checks.positivity(spec)]
    if "test" in spec:
        out += convergence.studies(spec)
    if "shock_speed" in params:
        out.append(shock.study(spec, shock_grids))
    if "entropy_stability" in params or "entropy_stability" in wanted:
        # a named claim can need Tadmor's check without the spec claiming it: run it with the defaults
        out.append(checks.entropy_stability({**spec, "claims": {"entropy_stability": {}, **params}}))
    if "monotone_cfl" in params or "monotone_under_cfl" in names:
        out.append(checks.monotonicity(spec))
    if "steady_nonentropy_step" in wanted:
        out.append(checks.steady_nonentropy_step(spec))
    if "steady_nonentropy_step_semidiscrete" in wanted:
        out.append(checks.steady_nonentropy_step_semidiscrete(spec))
    if "stationary_rh_violation" in wanted:
        out.append(fixedjump.stationary_rh_violation(spec))
    if "stationary_shock_rh_violation" in wanted:
        out.append(fixedjump.stationary_shock_rh_violation(spec))
    if "entropy_rarefaction" in params:
        out.append(entropy.study(spec, rarefaction_grids))
    if "consistent_order" in params or "consistent_order_p" in names:
        out.append(linear.truncation_order(spec))
        if "converges_order_p" in names:
            out.append(linear.lax_richtmyer_scope(spec))
    if "von_neumann_cfl" in params or "von_neumann_stable_under_cfl" in names:
        out.append(linear.von_neumann(spec))
    if "von_neumann_small_cfl" in wanted:
        out.append(linear.von_neumann_small_cfl(spec))
    if "tvd_cfl" in params or {"tvd_under_cfl", "local_max_principle_under_cfl"} & set(names):
        out += [limiters.tvd_harten(spec), limiters.tv_increase(spec), linear.tvd_linear(spec)]
    if "local_max_principle_under_cfl" in names:
        out += [limiters.max_principle_violation(spec), linear.max_principle_linear(spec)]
    if "stated_identity" in params or "stated_identity" in names:
        out.append(identity.stated_identity(spec))
    if "smooth_truncation" in params or "truncation_order_smooth_data" in names:
        out += [limiters.truncation_branches(spec), limiters.truncation_smooth_data(spec)]
    if "ssp" in params or "ssp_preserves" in names:
        out += [ssp.ssp(spec), ssp.ssp_linear(spec), ssp.ssp_violation(spec)]
    out += [f(spec) for n, f in CLASS_ONLY.items() if n in names]
    # preconditions of the convergence rows for correct_shock_speed and limit_is_weak_solution
    out += [f(spec) for c, f in (("flux_lipschitz", shockspeed.flux_lipschitz),
                                 ("shock_scope_monotone", shockspeed.shock_scope_monotone),
                                 ("shock_scope_tvd", shockspeed.shock_scope_tvd))
            if any(c in row[3] for n in names for row in claims.CLAIMS[n][1] if len(row) > 3)]
    return {"checks": out, "claims": claims.judge(names, out)}


FAILURES = (checks.REFUTED, convergence.REFUTED_EMPIRICALLY, convergence.SUSPICIOUS)


def failed(report: dict) -> list[str]:
    """The failing named claims; with no named claims, the failing raw checks."""
    if report["claims"]:
        return [v["claim"] for v in report["claims"] if v["verdict"] in claims.FAILURES]
    return [r["check"] for r in report["checks"] if r["status"] in FAILURES]


def render(spec: dict, report: dict) -> str:
    bad, results = failed(report), report["checks"]
    lines = [f"## {spec['name']}: " + (f"FAILS {', '.join(bad)}" if bad else "no claim refuted")]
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
