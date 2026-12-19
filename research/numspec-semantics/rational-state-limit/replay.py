"""Replay the exact compact dyadic state limit with rational controls."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
verify = PARENT["verify"]
PRIVATE = ("stateLimit_abs", "stateLimit_ratio", "stateLimit_drop")
PUBLIC = ("compactDyadic_exact_holdsOn", "compactDyadic_exact_safe_iff")
REPORTS = PARENT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
C = F(N, 3*N - 2)


def update(r, triple):
    def flux(x, y):
        return (x*x + y*y)/4 - max(abs(x), abs(y))*(y-x)/2

    a, b, d = triple
    return b - r*(flux(b, d) - flux(a, b))


def control(c, r, u, v, sign, failed=()):
    u, v = tuple(map(F, u)), tuple(map(F, v))
    if not all(abs(x.numerator) < N and x.denominator < N and x.denominator.bit_count() == 1
               for x in u + v):
        raise ValueError("Expected compact dyadic coordinates.")
    guards = {
        "step": r > 0,
        "lower": all(r*abs(x) <= c for x in u),
        "upper": all(r*abs(x) <= c for x in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
    }
    low, high = update(r, u), update(r, v)
    if tuple(k for k, ok in guards.items() if not ok) != failed or (low > high)-(low < high) != sign:
        raise ValueError("Unexpected guards or update order.")
    hit = all(guards.values()) and high < low
    if hit and c <= C:
        raise ValueError("Unexpected strict reversal within the limit.")

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    return (
        f"let c : ℚ := {c}\n  let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
        "    decide (ordered u v))\n"
        f"  decide (guards = {str(tuple(guards.values())).lower()} ∧\n"
        f"    (u.2.1.den, v.2.1.den) = ({u[1].denominator}, {v[1].denominator}) ∧\n"
        f"    H Paper.localFlux r u = {low} ∧ H Paper.localFlux r v = {high} ∧\n"
        f"    check ⟨Paper.localFlux,c⟩ w = {str(hit).lower()})",
        "true",
    )


def controls():
    s, t = F(N-1, 2), F(N, 2)
    u, v = (-s, s, -s), (-s, t, -s)
    if (s.denominator, t.denominator) != (2, 1) or t/(t+2*s) != C or C <= F(1, 3):
        raise ValueError("Incorrect extremal pair.")
    above = C + F(1, 10**80)
    for c, sign in ((F(1, 3), -1), (C, 0), (above, 1), (F(1, 2), 1)):
        yield control(c, c/t, u, v, sign)
        yield control(c, c/t, (s, -t, s), (s, -s, s), sign)
    yield control(C, F(1, 10**45+3), (-2, 0, 1), (-1, 1, 2), -1)
    yield control(C, F(0), u, v, -1, ("step",))
    yield control(C, F(-1), (-1, 0, 0), (1, 0, 0), 1, ("step",))
    yield control(C, F(1, 4), (0, 1, 0), (0, 0, 0), 1, ("order",))
    yield control(C, above/t, u, v, 1, ("upper",))
    yield control(C, above/t, (s, -t, s), (s, -s, s), 1, ("lower",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StateLimit.lean").read_text(encoding="utf-8")
    suffix = PARENT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 14, 17823,
        "3626683a2da2d4b7d62956ff5eab623ba809abfb1c9992b5e953231fbc57df34",
        599, "b4921fa0173d9fd9e537b3532ab1001d94f130bc65a5f20f96d0bc9adc5bd93a",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    result = assemble(prefix, stage())
    check_prefix(
        result, 927, 1066, 1699048,
        "1aeb978e01a0dfdffe9c3c77b5ff70729fcc6a3283d84fbea2ef341560ce9435",
        101238, "14292ca7ea511a5a796fd1d658ea954df9604a6194921978b6a589d19468bcff",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
