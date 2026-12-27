"""Is the Lean definition the limiter in the input, and does the Lean theorem state the limit in the report?

This file shares no code with the generator: it reads the input itself, chooses points, asks Lean for `phi` over ℚ at
these points (the same `phi` the theorems are about, for it is defined over any ordered field), and compares the
values with its own. It also writes the range theorem again, from the limit in the report, and Lean must accept the
generated theorem as a proof of it.
"""
import re
from fractions import Fraction


def horner(coefficients, r):
    out = Fraction(0)
    for c in reversed(coefficients):
        out = out * r + Fraction(c)
    return out


def input_value(pieces, r):
    """The limiter of the input at the rational number r."""
    if r <= 0:
        return Fraction(0)
    hits = []
    for piece in pieces:
        a = Fraction(piece["from"])
        above = r > a or (r == a and piece["from_closed"])
        below = piece["to"] == "inf" or r < Fraction(piece["to"]) or (r == Fraction(piece["to"]) and piece["to_closed"])
        if above and below:
            hits.append(horner(piece["num"], r) / horner(piece["den"], r))
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} pieces contain r = {r}")
    return hits[0]


def points(pieces):
    """Some r <= 0, every breakpoint, and in each piece more points than two different quotients of these degrees can
    have in common."""
    out = [Fraction(-3), Fraction(-1, 2), Fraction(0)]
    for piece in pieces:
        a = Fraction(piece["from"])
        many = 2 * (len(piece["num"]) + len(piece["den"])) + 3
        if piece["to"] == "inf":
            out += [a + Fraction(k * k, 3) for k in range(1, many + 1)]
        else:
            b = Fraction(piece["to"])
            out += [a + (b - a) * Fraction(k, many + 1) for k in range(1, many + 1)] + [b]
        out.append(a)
    return sorted(set(out))


def lean_number(x):
    x = Fraction(x)
    return f"({x.numerator} / {x.denominator})"


def restated(ident, limit, field):
    """The range theorem, from the limit in the report."""
    head = "example (efix : Bool) "
    if "value" in limit:
        C, use = lean_number(limit["value"]), f"(LimitTool.{ident}.phi_range_iff efix lam).trans (by norm_num)"
    else:
        terms = " + ".join(f"({c}) * C ^ {k}" for k, c in enumerate(limit["minimal_polynomial"]))
        a, b = map(lean_number, limit["interval"])
        head += f"(C : ℝ) (hC : {terms} = 0) (ha : {a} < C) (hb : C < {b}) "
        C, use = "C", f"LimitTool.{ident}.phi_range_iff ⟨by linear_combination hC, by linarith, by linarith⟩ efix lam"
    return (f"{head}(lam : {field}) :\n    (∀ (N : ℕ) [NeZero N] (nu : {field}) (u : ZMod N → {field}), 0 < nu → "
            f"(∀ j, nu * |u j| ≤ lam) →\n      OrderTwoLimit.InRange u (OrderTwoLimit.classStep LimitTool.{ident}.phi "
            f"efix nu u)) ↔ lam ≤ {C} :=\n  {use}\n")


def lean_file(items):
    """`items`: (name, identifier, pieces, limit, field) for each limiter."""
    out = [f"import Generated.{ident}" for _, ident, *_ in items]
    for _, ident, pieces, limit, field in items:
        listed = ", ".join(lean_number(x) for x in points(pieces))
        out.append(f"\n-- {ident}\n" + restated(ident, limit, field)
                   + f'#eval "{ident}: " ++ " ".intercalate (([{listed}] : List ℚ).map fun r => '
                     f"toString (LimitTool.{ident}.phi r))")
    return "\n".join(out) + "\n"


def compare(items, text, output):
    """{name: (number of points, list of complaints)} from what Lean printed for `text` = lean_file(items)."""
    lines, starts = text.splitlines(), {}
    for i, line in enumerate(lines, 1):
        if line.startswith("-- "):
            starts[line[3:]] = i
    errors = [int(n) for n in re.findall(r":(\d+):\d+: error", output)]
    result, first = {}, min(starts.values())
    for name, ident, pieces, *_ in items:
        end = min([s for s in starts.values() if s > starts[ident]], default=len(lines) + 1)
        bad = [f"Lean does not accept line {n} of the check" for n in errors if starts[ident] <= n < end or n < first]
        got = re.findall(rf'"{re.escape(ident)}: ([^"]*)"', output)
        want = points(pieces)
        if len(got) != 1 or len(got[0].split()) != len(want):
            bad.append("Lean did not print the values")
        else:
            bad += [f"phi({r}) is {v} in Lean and {input_value(pieces, r)} in the input"
                    for r, v in zip(want, got[0].split()) if Fraction(v) != input_value(pieces, r)]
        result[name] = len(want), bad
    return result
