"""Is the Lean definition the limiter in the input, and do the Lean theorems say what the report says?

This file shares no code with the generator: it reads the input itself, chooses points, asks Lean for `phi` over ℚ at
these points (the same `phi` the theorems are about, for it is defined over any ordered field), and compares the
values with its own. It also writes the theorems again, from the limit and the field in the report: the range, the total
variation and, for an irrational limit, that there is exactly one such number. Lean must accept each generated theorem as
a proof of the statement written here, so a generated theorem that says less is not enough.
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


def tv_case(limit):
    """Which total-variation claim belongs to the limit in the report: "iff" up to 7/8, "kept and fails" above."""
    low, high = 2 * [Fraction(limit["value"])] if "value" in limit else map(Fraction, limit["interval"])
    if high <= Fraction(7, 8):
        return "iff"
    if low >= Fraction(7, 8):
        return "kept and fails"
    raise ValueError("the interval of the limit contains 7/8")


def restated(ident, limit, field):
    """What the report says, written again from the report alone, each statement with the generated theorem as proof.

    A list of (what it is, Lean text). `field` is the text in the report."""
    F, given = {"every linearly ordered field": ("α", "{α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α] "),
                "the real numbers": ("ℝ", "")}[field]
    made, out = f"LimitTool.{ident}", []
    if "value" in limit:
        C, root, pinned = lean_number(limit["value"]), "", ""
    else:
        terms = " + ".join(f"({c}) * C ^ {k}" for k, c in enumerate(limit["minimal_polynomial"]))
        a, b = map(lean_number, limit["interval"])
        C, root = "C", f"(C : ℝ) (hC : {terms} = 0) (ha : {a} < C) (hb : C < {b}) "
        pinned = " ⟨by linear_combination hC, by linarith, by linarith⟩"
        out.append(("existence and uniqueness of the limit",
                    f"example : ∃! C : ℝ, {terms} = 0 ∧ {a} < C ∧ C < {b} := by\n"
                    f"  obtain ⟨C, ⟨hC, ha, hb⟩, only⟩ := {made}.limit_exists_unique\n"
                    "  exact ⟨C, ⟨by linear_combination hC, by linarith, by linarith⟩,\n"
                    "    fun D ⟨hD, h1, h2⟩ => only D ⟨by linear_combination hD, by linarith, by linarith⟩⟩\n"))
    every = f"∀ (N : ℕ) [NeZero N] (nu : {F}) (u : ZMod N → {F}), 0 < nu → (∀ j, nu * |u j| ≤ lam) →\n      "
    step = f"(OrderTwoLimit.classStep {made}.phi efix nu u)"
    in_range = f"OrderTwoLimit.InRange u {step}"
    no_growth = f"PhysVerify.Harten.TV {step} ≤ PhysVerify.Harten.TV u"
    head = f"example {given}(efix : Bool) {root}(lam : {F})"
    out.append(("range theorem", f"{head} :\n    ({every}{in_range}) ↔ lam ≤ {C} :=\n"
                f"  ({made}.phi_range_iff{pinned} efix lam).trans (by norm_num)\n"))
    if tv_case(limit) == "iff":
        out.append(("total-variation theorem", f"{head} :\n    ({every}{no_growth}) ↔ lam ≤ {C} :=\n"
                    f"  ({made}.phi_tv_iff{pinned} efix lam).trans (by norm_num)\n"))
    else:
        out.append(("total-variation theorem up to 7/8",
                    f"example {given}(efix : Bool) (lam : {F}) (hl : lam ≤ 7 / 8) :\n    {every}{no_growth} :=\n"
                    f"  {made}.phi_tv_kept efix (hl.trans (by norm_num))\n"))
        out.append(("total-variation theorem above the limit",
                    f"{head} (hl : {C} < lam) :\n    ∃ (nu : {F}) (u : ZMod 6 → {F}), 0 < nu ∧ "
                    f"(∀ j, nu * |u j| ≤ lam) ∧\n      ¬ {no_growth} :=\n"
                    f"  {made}.phi_tv_fails{pinned} efix (lt_of_le_of_lt (by norm_num) hl)\n"))
    return out


def lean_file(items):
    """`items`: (name, identifier, pieces, limit, field) for each limiter."""
    out = [f"import Generated.{ident}" for _, ident, *_ in items] + ["\nset_option autoImplicit false"]
    for _, ident, pieces, limit, field in items:
        listed = ", ".join(lean_number(x) for x in points(pieces))
        out.append(f"\n-- {ident}\n" + "".join(f"/- {what} -/\n{text}" for what, text in restated(ident, limit, field))
                   + f'/- values -/\n#eval "{ident}: " ++ " ".intercalate (([{listed}] : List ℚ).map fun r => '
                     f"toString (LimitTool.{ident}.phi r))")
    return "\n".join(out) + "\n"


def compare(items, text, output):
    """{name: (number of points, list of complaints)} from what Lean printed for `text` = lean_file(items)."""
    lines, starts, part, parts = text.splitlines(), {}, "imports", {}
    for i, line in enumerate(lines, 1):
        if line.startswith("-- "):
            starts[line[3:]] = i
        if line.startswith("/- "):
            part = line[3:-3]
        parts[i] = part
    errors = [int(n) for n in re.findall(r":(\d+):\d+: error", output)]
    result, first = {}, min(starts.values())
    for name, ident, pieces, *_ in items:
        end = min([s for s in starts.values() if s > starts[ident]], default=len(lines) + 1)
        bad = list(dict.fromkeys(f"Lean does not accept this part of the check: {parts[n]}" for n in errors
                                 if starts[ident] <= n < end or n < first))
        got = re.findall(rf'"{re.escape(ident)}: ([^"]*)"', output)
        want = points(pieces)
        if len(got) != 1 or len(got[0].split()) != len(want):
            bad.append("Lean did not print the values")
        else:
            bad += [f"phi({r}) is {v} in Lean and {input_value(pieces, r)} in the input"
                    for r, v in zip(want, got[0].split()) if Fraction(v) != input_value(pieces, r)]
        result[name] = len(want), bad
    return result
