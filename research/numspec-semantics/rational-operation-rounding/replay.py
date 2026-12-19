"""Compare operation-by-operation Rusanov rounding with an exact Fraction trace."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-denominator-minimum/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"]
PARENT_SHA256 = "125f2962f77598b97ad351118b60cc0f25df843610b70a8a3c227a4cc05d847c"

PRIVATE = ("binaryExponent", "nearestEvenInt")
PUBLIC = (
    "RN", "evalRounded", "HRounded", "checkRounded",
    "operationClaim", "operationDelta", "operationWitness",
    "operation_inputs", "operation_exact", "operation_jump", "operation_rounded",
    "operation_false_refutation",
)
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


class Trace:
    """Record the binade and rounded result for each distinct nonzero operand."""

    def __init__(self, p):
        self.p = p
        self.rows = {}

    def rn(self, t):
        if not isinstance(t, Fraction):
            raise TypeError("Rounding requires exact rational arithmetic.")
        if not t:
            return Fraction(0)

        # Normalize by repeated scaling, independently of Lean's two integer logs.
        e = 0
        magnitude = abs(t)
        while magnitude < 1:
            magnitude *= 2
            e -= 1
        while magnitude >= 2:
            magnitude /= 2
            e += 1
        unit = Fraction(2) ** e
        if not unit <= abs(t) < 2 * unit:
            raise ValueError(f"Wrong binade for {t} at exponent {e}.")
        spacing = unit / 2**(self.p - 1)
        index = round(t / spacing)
        result = index * spacing
        error = abs(t - result)
        if (not 2**(self.p - 1) <= abs(index) <= 2**self.p
                or 2*error > spacing or (2*error == spacing and index % 2)):
            raise ValueError(f"Invalid rounding of {t} at {self.p} bits.")
        self.rows[t] = (e, result)
        return result

    def comparison(self):
        rows = ",\n    ".join(f"({t}, {e}, {r})" for t, (e, r) in self.rows.items())
        return (
            f"let rows : List (ℚ × ℤ × ℚ) := [\n    {rows}]\n"
            f"  rows.all fun (t, e, r) => decide (binaryExponent t = e ∧ RN {self.p} t = r)",
            "true",
        )


def flux(rn, left, right):
    squares = rn(rn(left * left) + rn(right * right))
    average = rn(rn(Fraction(1, 4)) * squares)
    speed = max(abs(left), abs(right))
    product = rn(speed * rn(right - left))
    diffusion = rn(rn(Fraction(1, 2)) * product)
    return rn(average - diffusion)


def update(rn, step, triple):
    a, b, c = triple
    right = flux(rn, b, c)
    left = flux(rn, a, b)
    diff = rn(right - left)
    change = rn(step * diff)
    return right, left, diff, change, rn(b - change)


def controls():
    edge = Trace(3)
    # Both parities and signs, the carry to 2, and the wider spacing above 2.
    for n, m in ((16, 16), (18, 16), (22, 24), (29, 28), (30, 32), (31, 32),
                 (32, 32), (35, 32), (36, 32), (37, 40)):
        for sign in (1, -1):
            if edge.rn(Fraction(sign*n, 16)) != Fraction(sign*m, 16):
                raise ValueError("Unexpected signed boundary rounding.")
    for t in (Fraction(1, 3), Fraction(2, 5), Fraction(-3, 7)):
        edge.rn(t)
    yield edge.comparison()
    yield "decide (RN 3 0 = 0)", "true"

    one = Fraction(1)
    step = Fraction(1, 4)
    for p in (11, 24, 53, 113):
        trace = Trace(p)
        rn = trace.rn
        d = Fraction(1, 2**(p + 2))
        u, v = (one, -step + 4*d, one), (one, -step + 5*d, one)
        if not (step > 0 and all(step*abs(z) <= step for z in u + v)
                and all(x <= y for x, y in zip(u, v, strict=True))
                and all(rn(z) == z for z in (step,) + u + v)):
            raise ValueError(f"Invalid inputs at {p} bits.")

        exact = tuple(FAMILY["update"](step, w) for w in (u, v))
        final = tuple(map(rn, exact))
        jumps = tuple(rn(one - w[1]) for w in (u, v))
        traces = tuple(update(rn, step, w) for w in (u, v))
        base = Fraction(1, 16)
        if not (exact == (base + 3*d, base + 15*d/4) and exact[0] < exact[1]
                and final[0] < final[1] and jumps == (5*step, 5*step - 8*d)
                and tuple(row[-1] for row in traces) == (base + 4*d, base + 3*d)):
            raise ValueError(f"Unexpected Rusanov trace at {p} bits.")

        yield trace.comparison()
        for i, field in enumerate(("u", "v")):
            right, left, diff, change, result = traces[i]
            yield (
                f"let w := operationWitness {p}\n"
                f"  let t := w.{field}\n"
                f"  let f := evalRounded {p}\n"
                "  let r := f t.2.1 t.2.2 Paper.localFlux\n"
                "  let l := f t.1 t.2.1 Paper.localFlux\n"
                f"  let delta := RN {p} (r - l)\n"
                "  let h := H Paper.localFlux w.lam t\n"
                f"  decide (t = (1, {(u, v)[i][1]}, 1) ∧ w.lam = {step} ∧\n"
                f"    RN {p} (1 - t.2.1) = {jumps[i]} ∧ r = {right} ∧ l = {left} ∧\n"
                f"    delta = {diff} ∧ RN {p} (w.lam * delta) = {change} ∧\n"
                f"    h = {exact[i]} ∧ RN {p} h = {final[i]} ∧\n"
                f"    HRounded {p} Paper.localFlux w.lam t = {result})",
                "true",
            )
        yield (
            f"let w := operationWitness {p}\n"
            f"  (check operationClaim w, checkRounded {p} operationClaim w)",
            "(false, true)",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 679, 485)
    if len(prefix[1]) != 71212 or sha256(prefix[1]).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected denominator minimum transcript.")
    source = (HERE / "OperationRounding.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 14, 18)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 693, 503)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
