"""Replay the operation-rounded family after the complete denominator minimum."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-denominator-minimum/replay.py"))
MODULE_SHA256 = "cc191b5ed17811f0971972345269027e095bd9288ed58478f396484dd9cf23ea"
TRANSCRIPT_SHA256 = "125f2962f77598b97ad351118b60cc0f25df843610b70a8a3c227a4cc05d847c"
stage = PARENT["FAMILY"]["stage"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["FAMILY"]["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"]

PRIVATE = ("operation_size", "operation_cell", "operation_grid", "operation_cells", "operation_trace")
PUBLIC = ("OperationRoundLaw", "operationFlux", "operationUpdate", "operationPair",
          "operationPair_exact", "operationPair_rounded", "operationPair_reversal")
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PUBLIC[:4] + PRIVATE + PUBLIC[4:]),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def nearest(p, z):
    if z == 0:
        return z
    a = abs(z)
    lower = Fraction(2) ** (a.numerator.bit_length() - a.denominator.bit_length())
    if lower > a:
        lower /= 2
    if not lower <= a < 2*lower:
        raise ValueError("Incorrect binary binade.")
    step = lower / 2**(p-1)
    return round(z / step) * step


def flux(rnd, a, b):
    central = rnd(rnd(Fraction(1, 4)) * rnd(rnd(a*a) + rnd(b*b)))
    viscosity = rnd(rnd(Fraction(1, 2)) * rnd(max(abs(a), abs(b)) * rnd(b-a)))
    return rnd(central - viscosity)


def update(rnd, r, u):
    a, b, c = u
    return rnd(b - rnd(r * rnd(flux(rnd, b, c) - flux(rnd, a, b))))


def controls():
    one = Fraction(1)
    for p in range(3, 257):
        t = Fraction(1, 2**p)
        x, y, r = -t-2*t*t, -t, 2*t
        u, v = (one, x, one), (one, y, one)
        if not (0 < r <= Fraction(1, 4) and all(r*abs(z) <= r for z in u+v)
                and all(a <= b for a, b in zip(u, v, strict=True))
                and all(nearest(p, z) == z for z in (one, x, y, r))):
            raise ValueError(f"Incorrect guards or inputs at precision {p}.")
        exact_u, exact_v = (update(lambda z: z, r, w) for w in (u, v))
        if not exact_v - exact_u == (1-r)*2*t*t > 0:
            raise ValueError(f"Incorrect exact gap at precision {p}.")

        changes = {}

        def rnd(z):
            result = nearest(p, z)
            if result != z:
                changes[z] = result
            return result

        ru, rv = update(rnd, r, u), update(rnd, r, v)
        if not (ru == -x > -y == rv and rnd(x*x) == (1+4*t)*t*t and rnd(y*y) == t*t
                and rnd(1-x) == 1+2*t and rnd(1-y) == 1):
            raise ValueError(f"Incorrect rounding at precision {p}.")
        for b, s in ((x, t), (y, 0)):
            if (flux(rnd, b, one), flux(rnd, one, b)) != (-one/4-s, 3*one/4+s):
                raise ValueError(f"Incorrect interface at precision {p}.")

        if p in (3, 4, 24, 53, 256):
            yield (
                f"let w := operationPair {p}\n"
                f"  decide (w.lam = {r} ∧ w.u = (1, {x}, 1) ∧ w.v = (1, {y}, 1) ∧\n"
                "    inBox w.lam w.lam w.u ∧ inBox w.lam w.lam w.v ∧ ordered w.u w.v ∧\n"
                f"    H Paper.localFlux w.lam w.u = {exact_u} ∧\n"
                f"    H Paper.localFlux w.lam w.v = {exact_v})",
                "true",
            )
            # Replay only this finite trace in Lean. All other arguments stay fixed.
            table = "".join(f"if z = {z} then {q} else " for z, q in changes.items())
            yield (
                f"let w := operationPair {p}\n"
                f"  let R := fun z : ℚ => {table}z\n"
                f"  decide (operationFlux R w.u.2.1 1 = {-one/4-t} ∧\n"
                f"    operationFlux R 1 w.u.2.1 = {3*one/4+t} ∧\n"
                "    operationFlux R w.v.2.1 1 = -1/4 ∧ operationFlux R 1 w.v.2.1 = 3/4 ∧\n"
                f"    operationUpdate R w.lam w.u = {ru} ∧ operationUpdate R w.lam w.v = {rv})",
                "true",
            )

    # A non-rounding probe makes even the calls on exact constants observable.
    def shift(z):
        return z + Fraction(1, 8)

    a, b, c = Fraction(2, 3), Fraction(-1, 5), Fraction(3, 7)
    yield (
        "let R := fun z : ℚ => z + 1/8\n"
        f"  decide (operationFlux R ({a}) ({b}) = {flux(shift, a, b)} ∧\n"
        f"    operationUpdate R (1/3) ({a}, {b}, {c}) = {update(shift, one/3, (a, b, c))})",
        "true",
    )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 679, 485)
    if (sha256(prefix[0]).hexdigest() != MODULE_SHA256 or len(prefix[1]) != 71212
            or sha256(prefix[1]).hexdigest() != TRANSCRIPT_SHA256):
        raise ValueError("Unexpected denominator minimum module or transcript.")
    source = (HERE / "OperationFamily.lean").read_text(encoding="utf-8")
    suffix = stage(source, REPORTS, CASES)
    check_inventory(suffix[0], 12, 11)
    module, expected = PARENT["assemble"](prefix, suffix)
    check_inventory(module, 691, 496)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
