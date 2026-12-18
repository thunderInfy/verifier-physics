"""Sufficient real identities for explicit shallow-water fluxes on the positive domain."""

from .. import defined, expr, limits, schemes
from ..expr import E, piecewise, substitute, var
from . import checks

METHODS = {"consistency": "shallow water: exact diagonal numerators",
           "conservation": "shallow water: shifted interface fluxes"}


class _Undecided(Exception):
    """Keep the original UNKNOWN row."""


def _in_scope(spec):
    if not isinstance(spec, dict):
        return False
    p, s = spec.get("pde"), spec.get("scheme")
    if not isinstance(p, dict) or not isinstance(s, dict):
        return False
    return (not spec.keys() - {"name", "pde", "scheme", "claims", "named_claims"}
            and set(p) == {"state", "domain", "parameters", "flux"}
            and p["state"] == ["h", "m"] and p["domain"] == {"h": "positive"}
            and p["parameters"] == {"g": "positive"} and set(s) == {"numerical_flux"}
            and all(isinstance(pair, list) and len(pair) == 2
                    and all(isinstance(t, str) for t in pair)
                    for pair in (p["flux"], s["numerical_flux"])))


def refuse_depth(spec, error):
    """A deeply nested input can exhaust the reader's stack before the audit."""
    if not _in_scope(spec):
        raise error
    raise limits.OutsideBounds("shallow-water expression exceeds the recursion limit") from error


def _nodes(tree):
    """Children first. Bound even the expanded tree before recursive E hashing or comparison."""
    stack, order = [(tree, 1)], []
    while stack:
        e, depth = stack.pop()
        if depth > 96 or len(order) >= 30000:
            raise _Undecided
        order.append(e)
        stack.extend((x, depth + 1) for x in e.args)
    return reversed(order)


def _extremum(e):
    if e.kind == "div" and (top := e.args[0]).kind in ("add", "sub") and top.args[0].kind == "add":
        op = "min" if top.kind == "sub" else "max"
        pair = top.args[0].args
        if e == piecewise(op, *pair):  # including the absolute difference and the divisor
            return op, pair
    return None


def _leaves(e, op):
    match = _extremum(e)
    if match and match[0] == op:
        for child in match[1]:
            yield from _leaves(child, op)
    else:
        yield e


def _gap(d, positive):
    if d.kind == "sub":
        lo, hi = map(_extremum, d.args)
        if lo and lo[0] == "min" and hi and hi[0] == "max":
            upper = set(_leaves(d.args[1], "max"))
            for x in _leaves(d.args[0], "min"):
                if x.kind == "sub" and x.args[1] in positive and E("add", x.args) in upper:
                    a, b = x.args
                    return (f"min - max <= (a-b)-(a+b) = -2b < 0 with a={a}, "
                            f"b={b} > 0 by {positive[b]}")
    raise _Undecided


def _audit_trees(inputs, positive_names):
    """Prove the supplied expressions real, with only the given variables strictly positive."""
    positive, den, rad = {}, {}, {}
    for tree, allowed in inputs:
        for e in _nodes(tree):
            k, args = e.kind, e.args
            if k == "var":
                if e.name not in allowed:
                    raise _Undecided
                if e.name in positive_names:
                    positive[e] = "domain"
            elif k == "lit":
                limits.coefficient_ok(e.q, "shallow-water flux literal")
                if e.q > 0:
                    positive[e] = "positive literal"
            elif k == "sqrt":
                x, = args
                if x in positive:
                    rad[x] = "> 0 by " + positive[x]
                    positive[e] = "root of a positive argument"
                elif x.kind == "powi":  # only squares pass below
                    rad[x] = ">= 0 by squaring a real expression"
                else:
                    raise _Undecided
            elif k in ("add", "mul", "div"):
                if k == "div":
                    d = args[1]
                    den[d] = "> 0 by " + positive[d] if d in positive else _gap(d, positive)
                if all(x in positive for x in args):
                    positive[e] = {"add": "sum", "mul": "product", "div": "quotient"}[k] + " of positives"
            elif k not in ("neg", "sub") and not (k == "powi" and e.q == 2):
                raise _Undecided
    return den, rad


def _audit(spec, sys):
    """Every occurrence, including zero multiples, before identifying atoms or cancelling."""
    if any(len(t) > 8192 for t in spec["pde"]["flux"] + spec["scheme"]["numerical_flux"]):
        raise _Undecided
    inputs = [(e, {"h", "m", "g"}) for e in sys["flux"]]
    inputs += [(e, {"hL", "mL", "hR", "mR", "g"}) for e in sys["nf"]]
    inputs += [(e, set()) for _, e in schemes.expressions({"claims": spec.get("claims", {})}, strict=True)]
    den, rad = _audit_trees(inputs, {"h", "hL", "hR", "g"})

    # Text is only the guard's index. Refuse collisions and require the same actual divisor trees.
    written = {defined.as_written(d): d for d in den}
    roots = {expr.to_str(x): reason for x, reason in rad.items()}
    if len(written) != len(den) or len(roots) != len(rad):
        raise _Undecided
    guard = schemes._denominators(spec)
    if guard != {s: d for s, d in written.items() if not defined._constant(d)}:
        raise _Undecided
    return {schemes.SETTLED: {s: den[d] for s, d in guard.items()},
            "constant divisors": {s: den[d] for s, d in written.items() if s not in guard},
            "radicands": roots}


def _zero(residual):
    # Check every intermediate, including ones the normalizer could discard under a zero.
    # Limit pairwise products before distributing (including squaring) in the rational helper.
    memo = {}
    for e in _nodes(residual):
        nf = defined._nf(e, memo)
        if nf is None or not nf[1]:
            raise _Undecided
        for poly in nf:
            limits.terms_ok(len(poly) ** 2, "shallow-water diagonal product bound")
            for coefficient in poly.values():
                limits.coefficient_ok(coefficient, "shallow-water diagonal")
    if nf[0]:
        raise _Undecided  # different atoms can still agree over the reals


def _diagonal(sys):
    same = {c + side: var(c) for c in ("h", "m") for side in "LR"}
    atoms = {}

    def abstract(e):
        if e.kind == "sqrt" or _extremum(e):
            # The audit excludes every input name in this namespace.
            return atoms.setdefault(e, var(f"_opaque{len(atoms)}"))
        return E(e.kind, tuple(abstract(x) for x in e.args), e.name, e.q)

    residuals = {}
    for c, F, f in zip(sys["state"], sys["nf"], sys["flux"], strict=True):
        residual = abstract(E("sub", (substitute(F, same), f)))
        _zero(residual)
        residuals[c] = expr.to_str(residual)
    return {"atoms": {v.name: expr.to_str(e) for e, v in atoms.items()},
            "F(q,q) - f(q)": residuals, "numerators": {"h": "0", "m": "0"}}


def _interfaces(sys):
    right = {"hL": var("h0"), "mL": var("m0"), "hR": var("hp1"), "mR": var("mp1")}
    left = {"hL": var("hm1"), "mL": var("mm1"), "hR": var("h0"), "mR": var("m0")}
    matches = {}
    for c, F, update in zip(sys["state"], sys["nf"], sys["update"], strict=True):
        difference = E("sub", (substitute(F, right), substitute(F, left)))
        if update != E("sub", (var(c + "0"), E("mul", (var("lam"), difference)))):
            raise _Undecided
        matches[c] = f"{c}0 - lam*(F_{c}(q0,qp1) - F_{c}(qm1,q0))"
    return {"matched updates": matches}


def fallback(spec, sys, row):
    if sys is None or not _in_scope(spec):
        return row
    check = row["check"]
    try:
        witness = _audit(spec, sys)
        if not schemes.systems._shallow_water(spec):
            return row
        witness["method"] = METHODS[check]
        assumptions = ["real states (h,m) with h > 0 in every cell and common g > 0"]
        if check == "consistency":
            witness.update(_diagonal(sys))
            detail = ("Both F_k(q,q) - f_k(q) have zero rational polynomial numerator after sharing "
                      "structurally equal roots and extrema. All original divisions are defined.")
        else:
            witness.update(_interfaces(sys))
            assumptions.append("finite periodic grid of N >= 1 cells, spatially constant real lam = dt/dx")
            detail = ("Both shifted copies match G_i = F_k(q_i,q_{i+1}) and G_{i-1} for each component. "
                      "The total change -lam*(sum_i G_i - sum_i G_{i-1}) is zero because i -> i-1 "
                      "permutes indices modulo N.")
        return checks.result(check, checks.VERIFIED, row["claim"], detail, witness, assumptions)
    except (_Undecided, defined._Undefined, limits.OutsideBounds, RecursionError, ZeroDivisionError):
        return row
