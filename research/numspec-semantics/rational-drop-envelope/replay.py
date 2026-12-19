"""Check the sharp local drop against exact evaluations of the two interface fluxes."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-output-family/replay.py"))
check_inventory = PARENT["check_inventory"]
REPORTS = PARENT["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "speed_drop_bound",
        "neighbor_drop_bound",
        "local_drop_bound",
        "local_drop_attained",
        "compact_third_box",
        "compact_heightProposal_drop",
    )),
    {"NumSpec.Edge.speed_drop_bound", "NumSpec.Edge.neighbor_drop_bound",
     "NumSpec.Edge.compact_third_box"},
)

THIRD = Fraction(1, 3)
LIMIT = 10**32 - 1
HEIGHT = Fraction(LIMIT, 3 * (LIMIT - 1))


def flux(a, b):
    return (a*a + b*b)/4 - max(abs(a), abs(b)) * (b - a)/2


def update(r, triple):
    a, b, d = triple
    return b - r * (flux(b, d) - flux(a, b))


def triple_term(t):
    return "(" + ", ".join(map(str, t)) + ")"


def control(c, r, u, v, *, sharp=False, compact=False):
    if not (THIRD <= c <= 1 and r > 0 and all(x <= y for x, y in zip(u, v, strict=True))
            and all(r*abs(x) <= c for x in u + v)):
        raise ValueError("Invalid order or box guards.")
    a, b = update(r, u), update(r, v)
    scaled, cap = 8*r*(a - b), (3*c - 1)**2
    if scaled > cap or (scaled == cap) != sharp:
        raise ValueError("Unexpected drop or equality status.")
    extra = ""
    if c == HEIGHT:
        extra += " ∧ c = heightProposal"
    if compact:
        if not (c == HEIGHT and all(max(abs(x.numerator), x.denominator) <= LIMIT for x in u + v)
                and r.denominator >= 10**33 and r*LIMIT > THIRD and 0 < 2**107*(a - b) < 1):
            raise ValueError("Invalid compact witness or absolute drop.")
        extra += (" ∧ CompactStates u ∧ CompactStates v ∧ 10^33 ≤ r.den ∧ "
                  "check ⟨Paper.localFlux, 1/3⟩ ⟨r, u, v⟩ = false ∧ 2^107 * (a - b) < 1")
    return (
        f"let c : ℚ := {c}\n"
        f"  let r : ℚ := {r}\n"
        f"  let u : Triple ℚ := {triple_term(u)}\n"
        f"  let v : Triple ℚ := {triple_term(v)}\n"
        f"  let a := H Paper.localFlux r u\n"
        f"  let b := H Paper.localFlux r v\n"
        f"  decide (0 < r ∧ ordered u v ∧ inBox r c u ∧ inBox r c v ∧ a = {a} ∧ b = {b} ∧ "
        f"8*r*(a - b) {'=' if sharp else '<'} (3*c - 1)^2 ∧ "
        f"check ⟨Paper.localFlux, c⟩ ⟨r, u, v⟩ = {str(a > b).lower()}{extra})",
        "true",
    )


def controls():
    one = Fraction(1)
    for c in (THIRD, HEIGHT, Fraction(1, 2), one):
        x = (c + 1)/4
        yield control(c, one, (-x, x, -x), (-x, c, -x), sharp=True)
        if c > THIRD:
            yield control(c, one, (x, -c, x), (x, -x, x), sharp=True)

    # Moving both neighbors and a constant-speed center step at the threshold.
    yield control(one, Fraction(1, 2), (-one, one, -one), (0, 2*one, one))
    yield control(THIRD, 2*one, (-THIRD/2, 0, THIRD/2), (-THIRD/2, THIRD/2, THIRD/2))

    # The states fit even though the reduced ratio exceeds the file's field limit.
    y = Fraction(LIMIT)
    x = y - 1
    r = (HEIGHT - 1/(20*y))/y
    yield control(HEIGHT, r, (-x, x, -x), (-x, y, -x), compact=True)


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_inventory(parent[0], 569, 372)
    source = (HERE / "DropEnvelope.lean").read_text(encoding="utf-8")
    suffix = PARENT["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 6, 10)
    module, expected = PARENT["assemble"](parent, suffix)
    check_inventory(module, 575, 382)
    return module, expected


if __name__ == "__main__":
    PARENT["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
