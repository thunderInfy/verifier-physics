"""Check the exact step-five change with both neighbors fixed."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("fiveNextCenter_" + name for name in (
    "limits", "change", "localize", "grid", "increment", "rows", "positive",
))
PUBLIC = ("compactDyadic_fiveNext_sign", "compactDyadic_fiveNext_centers")
REPORTS = PARENT["PRIMARY"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

R, T = F(5, 2**109), F(51922968585348276285304963292202)
LIMIT, GAP, DEFICIT = F(5, 4), F(1, 2**299), F(26, 5)
ROWS = ((1, 1), (1, 2), (1, 3), (1, 4), (2, 2))


def constants():
    error = 2*10**32*GAP/R
    if not (5*T == 3*(86538280975580460475508272153669+1) and
            5*T-2/R == DEFICIT and DEFICIT+error < F(53, 10) and
            10**32//2 < 99*T/100 < T-4 and 16 < T*T/10**62 and 4 < T/10**29):
        raise ValueError("Incorrect step-five constants.")
    triples = tuple((m, u, j) for m in range(1, 7) for u in range(m)
                    for j in range(m, 7) if 2*(m+u)+j < 7)
    if triples != tuple((m, 0, j) for m, j in ROWS):
        raise ValueError("Unexpected integral offsets.")
    return (
        f"let fncCap : ℚ := {T}\n  let fncStep : ℚ := 5/2^109\n"
        "  let fncLoss := 5*fncCap - 2/fncStep\n"
        "  let fncError := 2*10^32/(fncStep*2^299)\n"
        "  decide (5*fncCap = 3*((first428Lower : ℚ)+1) ∧ fncLoss = 26/5 ∧\n"
        f"    fncError = {error} ∧ fncLoss+fncError < 53/10 ∧\n"
        "    10^32/2 < 99*fncCap/100 ∧ 99*fncCap/100 < fncCap-4 ∧\n"
        "    16 < fncCap^2/10^62 ∧ 4 < fncCap/10^29)",
        "true",
    )


def comparison(m, u, j, x, *, right=False, reflect=False, failed=()):
    x, y = F(x), j-T
    s, t = T-m, T-u
    a, d = (y, x) if right else (x, y)
    if reflect:
        a, s, t, d = -d, -t, -s, -a
    fields = a, s, t, d
    low, high = (FAMILY["update"](R, (a, b, d)) for b in (s, t))
    gap = high-low
    cost = 2*gap/R
    tests = {
        "centers": all(CLASSIFICATION["compact"](b, 32) for b in (s, t)),
        "neighbors": all(CLASSIFICATION["compact"](z, 32) for z in (a, d)),
        "box": max(map(abs, fields)) <= T,
        "order": s < t,
        "small": min(map(abs, fields)) < LIMIT,
        "gap": gap <= GAP,
    }
    if tuple(key for key, ok in tests.items() if not ok) != failed:
        raise ValueError(f"Unexpected hypotheses for {fields} with {tests}.")

    def g(b, z):
        return max(abs(b), abs(z))*(b-z)

    left_inc, right_inc = (g(t, z)-g(s, z) for z in (a, d))
    speeds = [max(abs(b), abs(y)) for b in (s, t)]
    if cost != (t-s)*2/R - (left_inc+right_inc):
        raise ValueError("Face increments disagree with the update.")
    if max(abs(x), abs(y)) <= T-m and cost != (m-u)*(2*(m+u)+j+x-DEFICIT):
        raise ValueError("Incorrect change at center speeds.")
    if all(ok for key, ok in tests.items() if key != "neighbors") and not (0 < s or t < 0):
        raise ValueError("A qualifying interval contains zero.")
    if not failed and not (
        u == 0 and (m, j) in ROWS and cost >= F(-69, 20)
        and (m != 2 or cost >= F(-9, 10))
        and (t-s)*(5*T-F(53, 10)) < left_inc+right_inc
    ):
        raise ValueError("Unexpected row or cost.")
    flags = [*tests.values(), 0 < s, t < 0, abs(gap) <= GAP, cost >= F(-69, 20)]
    return (
        f"let fncR : ℚ := 5/2^109\n  let fncT : ℚ := {T}\n"
        f"  let fncA : ℚ := {a}\n  let fncD : ℚ := {d}\n"
        f"  let fncLo : ℚ := {s}\n  let fncHi : ℚ := {t}\n"
        f"  let fncFar := {'fncA' if right != reflect else 'fncD'}\n"
        "  let fncH := fun b => H Paper.localFlux fncR (fncA,b,fncD)\n"
        "  let fncGap := fncH fncHi - fncH fncLo\n  let fncCost := 2*fncGap/fncR\n"
        "  let fncFields := [fncA,fncLo,fncHi,fncD]\n"
        "  let fncFits := fun z : ℚ => decide (z.num.natAbs < 10^32 ∧\n"
        "    z.den < 10^32 ∧ z.den = 2^z.den.log2)\n"
        "  let fncFlags := [[fncLo,fncHi].all fncFits, [fncA,fncD].all fncFits,\n"
        "    fncFields.all (fun z => decide (|z| ≤ fncT)), decide (fncLo < fncHi),\n"
        "    fncFields.any (fun z => decide (|z| < 5/4)), decide (fncGap ≤ 1/2^299),\n"
        "    decide (0 < fncLo), decide (fncHi < 0), decide (|fncGap| ≤ 1/2^299),\n"
        "    decide (-69/20 ≤ fncCost)]\n"
        f"  decide (fncFlags = {str(flags).lower()} ∧\n"
        f"    speed fncLo fncFar = {speeds[0]} ∧ speed fncHi fncFar = {speeds[1]} ∧\n"
        f"    threeG fncHi fncA - threeG fncLo fncA = {left_inc} ∧\n"
        f"    threeG fncHi fncD - threeG fncLo fncD = {right_inc} ∧\n"
        f"    fncH fncLo = {low} ∧ fncH fncHi = {high} ∧\n"
        f"    fncGap = {gap} ∧ fncCost = {cost})",
        "true",
    )


def controls():
    yield constants()
    for m, j in ROWS:
        for right in (False, True):
            for reflect in (False, True):
                yield comparison(m, 0, j, -F(9, 8), right=right, reflect=reflect)
        tie = DEFICIT-2*m-j
        if abs(tie) < LIMIT:
            # Both of these probes use a non-dyadic neighbor.
            yield comparison(m, 0, j, tie, failed=("neighbors",))
            yield comparison(m, 0, j, tie+F(1, 2**195), failed=("neighbors",))
            lower = F(tie*2**106 // 1, 2**106)
            if not (lower < tie < lower+F(1, 2**106) and 0 < m*R/2**196 < GAP):
                raise ValueError("The probes missed the tie or the gap window.")
            yield comparison(m, 0, j, lower, right=True)
            yield comparison(m, 0, j, lower+F(1, 2**106), failed=("gap",))

    # Outside the center speeds, at a switch, and past the integer cutoff.
    for m, u, j in ((2, 1, 0), (2, 0, 0), (2, 0, 1), (2, 1, 1),
                    (1, 0, 5), (2, 0, 3), (2, 1, 2), (3, 0, 3)):
        yield comparison(m, u, j, -F(9, 8), failed=("gap",))
    yield comparison(2*T, 0, 1, 0, failed=("gap",))
    yield comparison(T, 0, 1, T, failed=("gap",))
    yield comparison(1, 0, 1, -LIMIT+F(1, 2**105))
    yield comparison(1, 0, 1, -LIMIT, failed=("small",))
    yield comparison(1, 0, 1, -LIMIT-F(1, 2**105), failed=("small",))
    yield comparison(1, 0, 1, LIMIT, failed=("small",))
    yield comparison(1, 0, -1, 0, failed=("box", "gap"))
    yield comparison(1, 1, 1, 0, failed=("order",))
    yield comparison(F(1, 2), 0, 1, 0, failed=("centers",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "FiveNextCenters.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 54, 104465,
        "c64abf38a823a20fc64219d227dd24b0667ac57fae1cd00e69042591bf28b993",
        1278, "0ecbf58745f579f5f94653e4e52f19424f61b1194d81aa08bfaa7d3416e43043",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(prefix, suffix)
    check_prefix(
        result, 1327, 2745, 5089808,
        "6877f65cb518c78c134e781ce40a36372d0b2bb0085d950e5588019d6962f3f2",
        149670, "91e7c19426e879e447b882d2c2c3271a57027bc0bc1f0a4f4528b15241ff089d",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "FiveNextCenters.lean", *prefix) != suffix:
        raise ValueError("Inconsistent step-five center stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
