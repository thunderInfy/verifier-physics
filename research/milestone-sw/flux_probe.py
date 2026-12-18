"""Exact, sufficient checks for two explicit flux rows. Run from the repository root."""

from pathlib import Path

from physverify import defined, expr, limits, schemes
from physverify.expr import E, piecewise, substitute, var
from physverify.schemes import systems


class Undecided(Exception):
    """No certificate in this fragment."""


def read(spec):
    if not isinstance(spec, dict) or spec.keys() - {"name", "pde", "scheme", "claims", "named_claims"}:
        raise Undecided("outside spec scope")
    p, s = spec.get("pde"), spec.get("scheme")
    if not (isinstance(p, dict) and set(p) == {"state", "domain", "parameters", "flux"}
            and p["state"] == ["h", "m"] and p["domain"] == {"h": "positive"}
            and p["parameters"] == {"g": "positive"}):
        raise Undecided("need (h,m), h > 0 and g > 0")
    if not isinstance(s, dict) or set(s) != {"numerical_flux"}:
        raise Undecided("need only an explicit numerical flux")
    for pair in p["flux"], s["numerical_flux"]:
        if not (isinstance(pair, list) and len(pair) == 2
                and all(isinstance(t, str) and len(t) <= 8192 for t in pair)):
            raise Undecided("need two bounded expressions per flux")
    return systems.read(spec)


def extremum(e):
    """Recover only a complete parser expansion, including the absolute difference."""
    if e.kind == "div" and (top := e.args[0]).kind in ("add", "sub") and top.args[0].kind == "add":
        op = "min" if top.kind == "sub" else "max"
        pair = top.args[0].args
        if e == piecewise(op, *pair):
            return op, pair
    return None


def show(e):
    if match := extremum(e):
        op, (x, y) = match
        return f"{op}({show(x)}, {show(y)})"
    return expr._to_str(e, show)


def leaves(e, op):
    match = extremum(e)
    if match and match[0] == op:
        for child in match[1]:
            yield from leaves(child, op)
    else:
        yield e


def gap(d, positive):
    if d.kind != "sub":
        return None
    lo, hi = map(extremum, d.args)
    if not (lo and lo[0] == "min" and hi and hi[0] == "max"):
        return None
    upper = set(leaves(d.args[1], "max"))
    for x in leaves(d.args[0], "min"):
        if x.kind == "sub" and x.args[1] in positive and E("add", x.args) in upper:
            a, b = x.args
            return f"<= (a-b)-(a+b) = -2b < 0 with a={show(a)}, b={show(b)} > 0"
    return None


def nodes(e, allowed):
    for child in e.args:
        yield from nodes(child, allowed)
    if e.kind == "var" and e.name not in allowed:
        raise Undecided(f"undeclared variable {e.name}")
    if e.kind == "powi" and e.q != 2:
        raise Undecided("only squares supported")
    if e.kind not in {"lit", "var", "neg", "add", "sub", "mul", "div", "sqrt", "powi"}:
        raise Undecided(f"unsupported {e.kind}")
    yield e


def audit(spec, sys):
    # Bound the expanded tree before hashing E (recursive dataclass equality and hash).
    inputs = [(e, {"h", "m", "g"}) for e in sys["flux"]]
    inputs += [(e, {"hL", "mL", "hR", "mR", "g"}) for e in sys["nf"]]
    inputs += [(e, set()) for _, e in schemes.expressions({"claims": spec.get("claims", {})})]
    positive, den, rad = {}, {}, {}
    for tree, allowed in inputs:
        for i, e in enumerate(nodes(tree, allowed)):
            if i >= 30000:
                raise Undecided("expanded tree limit")
            k, args = e.kind, e.args
            if k == "var" and e.name in sys["positive"]:
                positive[e] = "domain"
            elif k == "lit" and e.q > 0:
                limits.coefficient_ok(e.q, "literal")
                positive[e] = "positive literal"
            elif k == "sqrt":
                x, = args
                if x in positive:
                    rad[x] = "> 0 by " + positive[x]
                    positive[e] = "root of a positive argument"
                elif x.kind == "powi":  # only squares reach here
                    rad[x] = ">= 0 by squaring a real expression"
                else:
                    raise Undecided(f"radicand sign unknown for {show(x)}")
            elif k in ("add", "mul", "div"):
                if k == "div":
                    d = args[1]
                    if d in positive:
                        den[d] = "> 0 by " + positive[d]
                    elif reason := gap(d, positive):
                        den[d] = reason
                    else:
                        raise Undecided(f"denominator may vanish at {show(d)}")
                if all(x in positive for x in args):
                    positive[e] = {"add": "sum", "mul": "product", "div": "quotient"}[k] + " of positives"

    # Cross-check only. The guard indexes by text and omits nonzero constants.
    written = set(schemes._denominators(spec).values())
    if written != {d for d in den if not defined._constant(d)}:
        raise Undecided("uncovered written denominator")
    return den, rad, written


def diagonal(sys):
    """After audit only. False means undecided, even for a nonzero numerator."""
    same = {c + side: var(c) for c in ("h", "m") for side in "LR"}
    atoms = {}

    def abstract(e):
        if e.kind == "sqrt" or extremum(e):
            return atoms.setdefault(e, var(f"_opaque{len(atoms)}"))
        return E(e.kind, tuple(abstract(x) for x in e.args), e.name, e.q)

    def zero(F, f):
        residual = E("sub", (substitute(F, same), f))
        try:
            nf = defined._nf(abstract(residual), {})
        except (limits.OutsideBounds, defined._Undefined):
            return False
        return nf is not None and bool(nf[1]) and not nf[0]

    return tuple(zero(F, f) for F, f in zip(sys["nf"], sys["flux"], strict=True))


def conservative(sys):
    def matches(c, F, update):
        right = substitute(F, {"hL": var("h0"), "mL": var("m0"), "hR": var("hp1"), "mR": var("mp1")})
        left = substitute(F, {"hL": var("hm1"), "mL": var("mm1"), "hR": var("h0"), "mR": var("m0")})
        difference = E("sub", (right, left))
        return update == E("sub", (var(c + "0"), E("mul", (var("lam"), difference))))

    return tuple(matches(*args) for args in zip(("h", "m"), sys["nf"], sys["update"], strict=True))


def probe(spec, report=False):
    try:
        sys = read(spec)
        den, rad, written = audit(spec, sys)
        if report:
            print(f"  guard coverage {len(written.intersection(den))}/{len(written)}")
            for d, why in den.items():
                print("  denominator", show(d), why + ("" if d in written else " (constant)"))
            for x, why in rad.items():
                print("  radicand", show(x), why)
        return diagonal(sys), conservative(sys)
    except (ValueError, ZeroDivisionError, RecursionError) as ex:
        raise Undecided(str(ex)) from ex


def baseline(specs):
    for path, spec in specs.items():
        for check in (systems.consistency, systems.conservation):
            row = check(spec)
            print(path.name, row["check"], row["status"], row["detail"])


def controls(spec):
    h, m = spec["scheme"]["numerical_flux"]
    both = (True, True)

    def replace_m(text):
        return {**spec, "scheme": {"numerical_flux": [h, text]}}

    def refuse(label, modified, reason):
        try:
            probe(modified)
        except Undecided as ex:
            assert str(ex).startswith(reason), (label, ex)
            print("  control", label, "-> both undecided,", reason)
        else:
            raise AssertionError(label)

    assert probe(replace_m(m + " + 1")) == ((True, False), both)
    print("  control +1 -> only momentum consistency undecided")
    # Equal over the reals, distinct as opaque trees. No refutation follows.
    assert probe(replace_m(m + " + sqrt(g*hL) - sqrt(hL*g)")) == ((True, False), both)
    print("  control reordered radicand -> only momentum consistency undecided")
    assert probe(replace_m(f"({m})*(hL+hR)/(hR+hL)")) == (both, both)
    print("  control reordered depth sum -> both PASS")

    # Corrupt the reader's output, since the input format supplies no separate update.
    sys = read(spec)
    audit(spec, sys)
    u, v = sys["update"]
    for label, bad in (("left shift", substitute(v, {"mm1": var("mp1")})),
                       ("sign", E("add", v.args)),
                       ("factor", substitute(v, {"lam": expr.lit(1)}))):
        changed = {**sys, "update": [u, bad]}
        assert diagonal(changed) == both and conservative(changed) == (True, False)
        print("  control", label, "-> only momentum conservation undecided")

    for field in ("domain", "parameters"):
        refuse("missing " + field, {**spec, "pde": {**spec["pde"], field: {}}}, "need (h,m)")
    refuse("update only", {**spec, "scheme": {"update": ["h0", "m0"]}}, "need only")
    for label, term, reason in (
        ("removable pole", "(hL-hR)/(hL-hR)", "denominator"),
        ("negative root argument", "sqrt(-hL)", "radicand"),
        ("wrong nesting", "1/(min(max(mL-hL,mL+hL),mL+hL)-max(0,mL+hL))", "denominator"),
        ("different centers", "1/(min(mL-hL,0)-max(mR+hL,0))", "denominator"),
        ("zero width", "1/(min(mL-sqrt(mL^2),0)-max(mL+sqrt(mL^2),0))", "denominator"),
        ("stray symbol", "min(0,_opaque0)", "undeclared"),
        ("unsupported operation", "log(hL)", "unsupported"),
        ("negative power", "mL^(-1)", "only squares"),
    ):
        refuse(label, replace_m(f"{m} + 0*({term})"), reason)


def main():
    specs = {p: schemes.load(p) for p in sorted(Path("specs/shallow-water").glob("*.json"))}
    assert len(specs) == 2
    baseline(specs)
    passed = 0
    for path, spec in specs.items():
        print(path.name)
        try:
            result = probe(spec, report=True)
        except Undecided as ex:
            print("  both undecided", ex)
            continue
        for row, components in zip(("consistency", "conservation"), result):
            print(" ", row, "(h,m)", components, "PASS" if all(components) else "undecided")
            passed += all(components)
        controls(spec)
    assert passed == 4


if __name__ == "__main__":
    main()
