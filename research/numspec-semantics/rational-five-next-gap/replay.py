"""Replay the step-five motion bound and integer separation proof together."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = PARENT["ROUNDING"]
PRIMARY = PARENT["PRIMARY"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRODUCER = PRIMARY["PRODUCER"]
MOTION = tuple("NumSpec.Edge.fiveNextMotion" + name for name in (
    "Budget", "Split", "Inside", "Short", "Small", "Index", "Outside", "Far",
))
CERT = tuple("NumSpec.Edge.fiveNextCert" + name for name in (
    "Update", "Slope", "Row", "Table", "Distance", "Gap", "Faces",
))
REPORTS = (
    PRODUCER["standard"](MOTION + ("NumSpec.Edge.compactDyadic_fiveNext_motion",), MOTION)
    + PRODUCER["reports"](
        [(name, "depends on axioms: [propext]") for name in CERT[:3]]
        + [(CERT[3], "depends on axioms: [propext, Quot.sound]")], CERT,
    )
    + PRODUCER["standard"](CERT[4:] + ("NumSpec.Edge.compactDyadic_fiveNext_certificate",), CERT)
)

B, N, Q = 2**106, 10**32, F(1, 2**323)
R, T = F(5, 8*B), F(51922968585348276285304963292202)


def motions(upper, small_left):
    # Each row specifies m, j, k, K, x, n and the flags expected to fail.
    for m in (1, 2):
        for n in (0, 5, 6):
            yield m, m, m, m, F(-1, B), n, ("budget", "shape") if n == 6 else ()
    j = 2 if upper else 1
    if small_left:
        yield 1, j, 1, 2, F(0), 0, ("budget", "shape")
    else:
        yield 1, j, 1, 2, F(0), 1, ()
    if upper:
        # Traverse the last exterior unit up to the lower center's speed tie.
        yield 2, 2, 1, 2, F(0), 0, ("budget", "shape")
    else:
        # End at the far bound, then try passing it.
        yield 2, 4, 4, 6, F(0), 0, ("budget", "shape") if small_left else ("budget",)
        yield 2, 4, 4, 7, F(0), 0, ("budget", "shape")
    yield 1, 1, 1, 1, F(5, 4), 0, ("near",)
    yield 1, 1, 1, 1, F(1, 3), 0, ("compact", "shape")
    yield 2, 1, 1, 1, F(0), 0, ("indices", "shape")
    yield 1, 1, 1, 1, F(0), -1, ("order", "shape")
    yield 1, 2, 1, 1, F(0), 0, ("near",)
    yield 1, 1, -1, -1, F(0), 0, ("box", "near", "shape")


def motion_control(upper, small_left):
    calls = []
    for m, j, k, K, x, n, failed in motions(upper, small_left):
        b = T-m if upper else T
        y, p, z = x+F(n, B), k-T, K-T
        a, d, A, D = (x, p, y, z) if small_left else (p, x, z, y)
        cost = 2*(FAMILY["update"](R, (A, b, D))-FAMILY["update"](R, (a, b, d)))/R

        def potential(left, w):
            speed = max(b, abs(w))
            return (1 if left else -1)*w*w/2 + speed*(w-b)

        delta = potential(True, A)-potential(True, a)+potential(False, D)-potential(False, d)
        if cost != delta:
            raise ValueError("Flux and potential differences disagree.")
        s, f = (y, z) if upper else (x, p)
        fields = (a, d, A, D)
        tests = {
            "compact": all(CLASSIFICATION["compact"](w, 32) for w in fields),
            "box": all(abs(w) <= T for w in fields),
            "order": a <= A and d <= D,
            "indices": 1 <= m <= 2 and m <= j <= 4,
            "near": abs(s) < F(5, 4) and f == j-T,
            "budget": cost <= F(7, 2),
            "shape": m <= k <= K <= 6 and 0 <= n <= 5 and (B*x).denominator == 1
                     and max(abs(x), abs(y)) <= 4 and (not small_left or k == K),
        }
        if tuple(key for key, ok in tests.items() if not ok) != failed:
            raise ValueError(f"Unexpected motion at {upper=}, {small_left=} with {m=}, {j=}, {n=}.")
        flags = str(list(tests.values())).lower()
        calls.append(f"fiveNextProbe {m} {j} ({k}) ({K}) ({x}) ({y}) ({cost}) {flags}")
    probe = f"""let fiveNextRate : ℚ := 5/2^109
  let fiveNextTop : ℚ := {T}
  let fiveNextUpper := {str(upper).lower()}
  let fiveNextLeft := {str(small_left).lower()}
  let fiveNextProbe := fun (m j k K x y value : ℚ) (flags : List Bool) =>
    let fnCenter := if fiveNextUpper then fiveNextTop-m else fiveNextTop
    let fnLo := k-fiveNextTop
    let fnHi := K-fiveNextTop
    let (fnA,fnD,fnA',fnD') := if fiveNextLeft then (x,fnLo,y,fnHi) else (fnLo,x,fnHi,y)
    let (fnSmall,fnFar) := if fiveNextUpper then (y,fnHi) else (x,fnLo)
    let fnH := H Paper.localFlux fiveNextRate
    let fnCost := 2*(fnH (fnA',fnCenter,fnD')-fnH (fnA,fnCenter,fnD))/fiveNextRate
    let fnSteps := (y-x)*2^106
    let fnFields := [fnA,fnD,fnA',fnD']
    decide (fnCost = value ∧ flags = [
      fnFields.all (fun w => decide (w.num.natAbs < 10^32 ∧ w.den < 10^32 ∧
        w.den = 2^w.den.log2)), fnFields.all (fun w => decide (|w| ≤ fiveNextTop)),
      decide (fnA ≤ fnA' ∧ fnD ≤ fnD'), decide (1 ≤ m ∧ m ≤ 2 ∧ m ≤ j ∧ j ≤ 4),
      decide (|fnSmall| < 5/4 ∧ fnFar = j-fiveNextTop), decide (fnCost ≤ 7/2),
      decide (m ≤ k ∧ k ≤ K ∧ K ≤ 6 ∧ 0 ≤ fnSteps ∧ fnSteps ≤ 5 ∧ fnSteps.den = 1 ∧
        (x*2^106).den = 1 ∧ |x| ≤ 4 ∧ |y| ≤ 4 ∧ (fiveNextLeft = true → K = k))])
"""
    return probe + "  " + " &&\n  ".join(calls), "true"


def rows(side):
    for m in (1, 2):
        for k in range(m, 7):
            for upper in ((k,) if side == -1 else range(k, 7)):
                for n in range(6):
                    yield m, k, upper, n


def bracket(side, row):
    m, k, upper, n = row

    def units(i, j, x):
        c, y = (int(T)-i)*B, (j-int(T))*B
        return 32*B**2*c - 5*(side*(x*x-y*y) + 2*c*(2*c-x-y))

    def state(i, j, x):
        field, center, far = F(x, B), T-i, j-T
        if max(abs(field), abs(far)) > center:
            raise ValueError("The center must set both speeds at each sample.")
        return (field, center, far) if side == -1 else (far, center, field)

    offset = units(0, upper, n) - units(m, k, 0)
    slope = 10*(m*B - side*n)
    if slope <= 0:
        raise ValueError("Expected an increasing gap.")
    quotient, residue = divmod(offset, slope)
    if min(residue, slope-residue) <= 2**24:
        raise ValueError("A multiple of the slope is too close to the offset.")
    for x, signed in ((-quotient-1, residue-slope), (-quotient, residue)):
        lo, hi = state(m, k, x), state(0, upper, x+n)
        # Recompute both maxima in the rational flux before comparing scaled updates.
        lower, higher = (FAMILY["update"](R, z) for z in (lo, hi))
        if not (lower == Q*units(m, k, x) and higher == Q*units(0, upper, x+n)
                and (higher-lower)/Q == offset + slope*x == signed
                and abs(higher-lower) > F(1, 2**299)):
            raise ValueError(f"Rational and integer updates disagree at {(side, row, x)}.")
        yield lo, hi, signed


def sample(side, lo, hi, signed):
    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    compact = all(CLASSIFICATION["compact"](x, 32) for x in lo + hi)
    index = 0 if side == -1 else 2
    inside = max(abs(lo[index]), abs(hi[index])) <= 4
    field = "1" if side == -1 else "2.2"
    expr = f"""let fiveNextCertLo : Triple ℚ := {triple(lo)}
  let fiveNextCertHi : Triple ℚ := {triple(hi)}
  let fiveNextCertH := H Paper.localFlux ((5 : ℚ)/2^109)
  let fiveNextCertD := (fiveNextCertH fiveNextCertHi - fiveNextCertH fiveNextCertLo) * 2^323
  let fiveNextCertFields := [fiveNextCertLo.1, fiveNextCertLo.2.1, fiveNextCertLo.2.2,
    fiveNextCertHi.1, fiveNextCertHi.2.1, fiveNextCertHi.2.2]
  (fiveNextCertD.num, decide (fiveNextCertD.den = 1 ∧
    decide (|fiveNextCertLo.{field}| ≤ 4 ∧ |fiveNextCertHi.{field}| ≤ 4) = {str(inside).lower()} ∧
    fiveNextCertFields.all (fun z => decide (z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧
      z.den = 2^z.den.log2)) = {str(compact).lower()}))"""
    return expr, f"({signed}, true)"


def controls():
    if not (T.denominator == 1 and 2*(T-6) > N > B and 6*(T-4)/B > F(7, 2)
            and 5*T-2/R == F(26, 5) and 5*T == 3*(86538280975580460475508272153669+1)
            and CLASSIFICATION["compact"](R, 33) and CLASSIFICATION["compact"](T, 32)):
        raise ValueError("Unexpected step-five constants.")
    for upper in (False, True):
        for left in (False, True):
            yield motion_control(upper, left)
    for side, count, minimum, target in (
        (-1, 66, 32451855365842672678315602057553, (1, 1, 1, 3)),
        (1, 216, 56790746890224677187052303600639, (2, 3, 4, 3)),
    ):
        distances = {}
        for row in rows(side):
            below, above = bracket(side, row)
            if not below[2] < 0 < above[2]:
                raise ValueError("The sampled gaps must have opposite signs.")
            distances[row] = min(-below[2], above[2])
            if row in (target, (1, 1, 1 if side == -1 else 2, 0), (2, 2, 2, 5)):
                yield sample(side, *below)
                yield sample(side, *above)
        if len(distances) != count or min(distances.values()) != minimum or distances[target] != minimum:
            raise ValueError(f"Unexpected table size or minimum for {side=}.")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FiveNextGap.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 17, 16, 44537,
        "fd59a468a9dbee6b9e0d56022aedd7748bacb7bd3f29cf67cb89ba5e96a14c55",
        2304, "66ae19d0a93114899cd52feb042abadb01b42c4b66ee7aa6bc410ce73968d9ac",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1335, 2707, 5029880,
        "280615eb616de087d89c49c05a49cfc9444374bbe7467814c51bf2e5e7705631",
        150696, "183ff696293cc4fccba0d04c7549cea91fc143d489cd3338f2f19027a8b83a64",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "FiveNextGap.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-five gap stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
