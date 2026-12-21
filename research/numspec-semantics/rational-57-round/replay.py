"""Replay the localized step-five and step-seven endpoint theorem."""

from fractions import Fraction as F
from math import ceil
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
check_inventory = PARENT["check_inventory"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("NumSpec.Edge.r57Round" + name for name in (
    "Faces", "Terms", "Bounds", "Grid", "Even", "Error",
))
REPORTS = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]["standard"](
    PRIVATE + ("NumSpec.Edge.compactDyadic_57_round",), PRIVATE,
)

B, Q, LIMIT = 2**106, F(1, 2**323), 20000000


def rn(x):
    if not x:
        return F(0)
    e = abs(x.numerator).bit_length() - x.denominator.bit_length()
    if abs(x) < F(2)**e:
        e -= 1
    spacing = F(2)**(e-426)
    return round(x/spacing)*spacing


def face(u, v):
    speed = max(abs(u), abs(v))
    exact = (u*u + v*v + 2*speed*(u-v))/4
    squares = rn(rn(u*u) + rn(v*v))
    jump = rn(speed*rn(v-u))
    operational = rn(rn(rn(F(1, 4))*squares) - rn(rn(F(1, 2))*jump))
    if exact != operational:
        raise ValueError("An endpoint face changed.")
    return exact


def trace(k, e, x, b, y):
    r, radius = F(k, 8*B), F(16*B, 5*k)
    if not (k in (5, 7) and e in (-1, 1) and abs(x) <= 2 and abs(y) <= b
            and (2*b).denominator == 1 and max(abs(b-radius), abs(-y-radius)) <= LIMIT):
        raise ValueError("Endpoint outside the localized hypotheses.")
    a, d = (x, y) if e == -1 else (y, x)
    left, right = face(a, b), face(b, d)
    delta = right-left
    c = r*delta
    h, z = b-c, rn(b-rn(r*rn(delta)))
    w = Q if (k, e) == (7, 1) else 2*Q
    grid = w*round(h/w)
    if not (rn(delta) == delta and c*32*B == k*(e*(x*x-y*y) + 2*b*(2*b-x-y))
            and rn(c) == w*round(c/w) and b-rn(c) == grid and z == rn(grid)
            and abs(z-h) <= 2*Q):
        raise ValueError("Endpoint trace disagrees with the grid.")
    return left, right, h, z


def comparisons():
    # Step, upper center offset, center gap, lower far offset, far rise,
    # small rise, lower small numerator, exact and operational gaps in Q units.
    for k, j, gap, i, m, n, x, exact, rounded in (
        (5, 5, 5, 3, 1, 0, B//2, 0, 0),
        (7, 5, 7, 2, 1, 0, -B//4, 0, 0),
        (5, 14, 20, 1, 2, 25, 97355566097528018034946806172862, 575, 576),
        (5, 11, 15, 0, 4, 25, -32451855365842672678315602057643, 1225, 1224),
        (7, 23, 35, 1, 4, 35, 68380695235168488857879304335690, 1757, 1757),
    ):
        scale = 1 if k == 5 else 2
        upper = 16*scale*B//(5*k) + j
        lower = upper-gap
        lo = F(x, B), F(lower, scale), F(i-lower, scale)
        hi = F(x+n, B), F(upper, scale), F(i-lower+m, scale)
        yield k, 1, (lo, hi), (exact, rounded)


def synthetic():
    # Odd half-integer centers just inside each end of the localization interval.
    for k in (5, 7):
        radius = F(16*B, 5*k)
        lo = ceil(radius-F(1, 2)) + F(1, 2) - LIMIT
        hi = lo + 2*LIMIT - 1
        for e in (-1, 1):
            points = [(F(x, B), hi, -lo) for x in (-3, -2, 0, 2, 3)]
            points.extend([(F(-2), lo, -lo), (F(2), hi, -hi)])
            yield k, e, points, None


def controls():
    errors = set()
    for index, (k, e, points, gaps) in enumerate((*comparisons(), *synthetic())):
        calls, values = [], []
        for point in points:
            left, right, h, z = trace(k, e, *point)
            errors.add((z-h)/Q)
            values.append((h, z))
            args = " ".join(f"({v})" for v in (*point, left, right, h, z))
            calls.append(f"probe {args}")
        if gaps is not None:
            actual = tuple((v-u)/Q for u, v in zip(*values))
            if actual != gaps:
                raise ValueError(f"Unexpected signed gaps {actual}.")
        expr = f"""let probeK : ℚ := {k}
  let probeE : ℚ := {e}
  let probeB : ℚ := 2^106
  let probeR := 16*probeB/(5*probeK)
  let probeRate := probeK/(8*probeB)
  let probeW : ℚ := if probeK = 7 ∧ probeE = 1 then 1/2^323 else 1/2^322
  let probe := fun (x b y l f h z : ℚ) =>
    let (probeA,probeD) := if probeE = -1 then (x,y) else (y,x)
    let probeLeft := evalRounded 427 probeA b Paper.localFlux
    let probeRight := evalRounded 427 b probeD Paper.localFlux
    let probeDelta := RN 427 (probeRight-probeLeft)
    let probeCorrection := probeRate*probeDelta
    let probeGrid := crossRoundGrid probeW h
    let probeExact := H Paper.localFlux probeRate (probeA,b,probeD)
    let probeOperational := HRounded 427 Paper.localFlux probeRate (probeA,b,probeD)
    let probeOk := decide ((probeK = 5 ∨ probeK = 7) ∧
      ((probeE = -1 ∧ probeA = x ∧ probeD = y) ∨ (probeE = 1 ∧ probeA = y ∧ probeD = x)) ∧
      |b-probeR| ≤ 20000000 ∧ |(-y)-probeR| ≤ 20000000 ∧ |x| ≤ 2 ∧ |y| ≤ b ∧
      (2*b).den = 1 ∧ eval probeA b Paper.localFlux = l ∧ eval b probeD Paper.localFlux = f ∧
      probeLeft = l ∧ probeRight = f ∧ probeDelta = f-l ∧ probeExact = h ∧ probeOperational = z ∧
      RN 427 probeCorrection = crossRoundGrid probeW probeCorrection ∧ b-RN 427 probeCorrection = probeGrid ∧
      z = RN 427 probeGrid ∧ |z-h| ≤ 2/2^323)
    (probeOk, probeExact, probeOperational)
"""
        if gaps is None:
            expr += "  [" + ",\n    ".join(calls) + "].all (·.1)"
        else:
            expr += f"""  let probeLow := {calls[0]}
  let probeHigh := {calls[1]}
  probeLow.1 && probeHigh.1 && decide ((probeHigh.2.1-probeLow.2.1)*(2 : ℚ)^323 = {gaps[0]} ∧
    (probeHigh.2.2-probeLow.2.2)*(2 : ℚ)^323 = {gaps[1]})"""
        yield expr.replace("probe", f"r57Probe{index}"), "true"
    if not {-1, 0, 1} <= errors:
        raise ValueError("Missing signed or exact controls.")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Round.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 9, 50202,
        "426d3f86231ba5decd0e3515b745cfa9384cca8951d9aa036a576078fea937e4",
        777, "444307372d3742577210012c83eea42786ce75a7ceba9c851eacb1e6f533dc5a",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1493, 3502, 6933847,
        "773a282de1666c2d3d8da8d6f73e4bd9147b0253edeb99baa84d3cbcf240ba30",
        172072, "dabce6685cd3f13939e6db12d748eb9de4fcebfcd447a8fa63fcddd910e65f1b",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Round.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-five and step-seven rounding stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
