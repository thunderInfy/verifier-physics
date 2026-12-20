"""Replay the exact step-eleven gap and compare rational endpoint calculations."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-427-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("eleven427_positive", "eleven427_distance", "eleven427_neighbor", "eleven427_sum")
PUBLIC = ("compactDyadic_427_eleven_gap",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

R, C, L = F(11, 2**109), F(13, 32), F(5, 4)
S, HIGH, GAP = C/R, 2**104, F(1, 2**219)


def constants():
    lower = F(89, 100)*F(29, 20) - F(1, 4)
    cap = 2/R - F(1, 11)
    if not (S == F(13*2**106, 44) and L < S/100 and lower > 1
            and 2*C < F(89, 100) and (1-C)*S < HIGH
            and F(49, 10)*S < cap and 1-R*cap/2 == R/22 and R/(22*10**32) > GAP):
        raise ValueError("Unexpected step-eleven constants.")
    return (
        "let r : ℚ := 11/2^109\n  let S := (13/32)/r\n  let K := 2/r - 1/11\n"
        f"  decide (S = {S} ∧ K = {cap} ∧ 5/4 < S/100 ∧\n"
        f"    (89/100*29/20 - 1/4 : ℚ) = {lower} ∧ 2*r*S < 89/100 ∧\n"
        f"    (1-r*S)*S = {(1-C)*S} ∧ (1-r*S)*S < 2^104 ∧\n"
        "    49/10*S < K ∧ 1-r*K/2 = r/22 ∧ r/(22*10^32) > 1/2^219)",
        "true",
    )


def comparison(u, v, index, failed=(), far=False, r=R):
    u, v = tuple(map(F, u)), tuple(map(F, v))
    a, e, d = (u, v)[index]
    s, t = u[1], v[1]
    small = [abs(x) < L for x in u+v]
    outputs = [FAMILY["update"](r, w) for w in (u, v)]
    high = [abs(h) > HIGH for h in outputs]
    indicated = [any(small[3*i:3*i+3]) and high[i] for i in range(2)]
    tests = {
        "step": r == R,
        "states": all(CLASSIFICATION["compact"](x, 32) for x in u+v),
        "box": all(r*abs(x) <= C for x in u+v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
        "strict": s < t,
        "endpoint": any(indicated),
    }
    if tuple(k for k, ok in tests.items() if not ok) != failed:
        raise ValueError(f"Unexpected hypotheses at {u}, {v} with {tests}.")
    if tests["endpoint"] and indicated != [index == 0, index == 1]:
        raise ValueError("Expected exactly the selected endpoint.")

    def g(x, y):
        return max(abs(x), abs(y))*(x-y)

    distance = abs(e-a) + abs(e-d)
    diff = (d*d-a*a)/4 + (g(e, a)+g(e, d))/2
    if outputs[index] != e-r*diff or (distance > F(29, 10)*S) != far:
        raise ValueError("Unexpected endpoint geometry.")
    if far and not (S**2 < abs(diff) <= 2*S**2 and e*diff > 0
                    and e*outputs[index] > 0 and abs(outputs[index]) <= (1-C)*S):
        raise ValueError("Expected a low output with a large signed flux difference.")
    increments = [g(t, y)-g(s, y) for y in (a, d)]
    fixed = t-s-r*sum(increments)/2
    gap = outputs[1]-outputs[0]
    if not failed:
        for inc, y in zip(increments, (a, d), strict=True):
            if inc > (t-s)*(S+abs(e-y)):
                raise ValueError("Neighbor increment exceeds the endpoint bound.")
        if far or not gap >= fixed >= (t-s)*r/22 > GAP:
            raise ValueError("Missing center separation.")

    def triple(w):
        return "(" + ", ".join(map(str, w)) + ")"

    return (
        f"let r : ℚ := {r}\n  let S : ℚ := {S}\n"
        f"  let u : Triple ℚ := {triple(u)}\n  let v : Triple ℚ := {triple(v)}\n"
        f"  let (a,e,d) := {'v' if index else 'u'}\n"
        "  let s := u.2.1\n  let t := v.2.1\n  let update := H Paper.localFlux r\n"
        "  let xs := [u.1,s,u.2.2,v.1,t,v.2.2]\n"
        "  let fits := xs.all fun x =>\n"
        "    decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
        "  let small := fun w : Triple ℚ => [w.1,w.2.1,w.2.2].any fun x => decide (|x| < 5/4)\n"
        "  let high := fun w => decide (2^104 < |update w|)\n"
        "  let flags := [decide (r = 11/2^109), fits, decide (inBox r (13/32) u ∧\n"
        "    inBox r (13/32) v), decide (ordered u v), decide (s < t),\n"
        "    (small u && high u) || (small v && high v)]\n"
        f"  decide (flags = {str(list(tests.values())).lower()} ∧\n"
        f"    xs.map (fun x => decide (|x| < 5/4)) = {str(small).lower()} ∧\n"
        f"    [high u, high v] = {str(high).lower()} ∧\n"
        f"    |e-a| + |e-d| = {distance} ∧ decide (29/10*S < |e-a| + |e-d|) = {str(far).lower()} ∧\n"
        f"    center214Delta a e d = {diff} ∧ update u = {outputs[0]} ∧ update v = {outputs[1]} ∧\n"
        f"    threeG t a - threeG s a = {increments[0]} ∧ threeG t d - threeG s d = {increments[1]} ∧\n"
        f"    update (a,t,d) - update (a,s,d) = {fixed} ∧ update v - update u = {gap} ∧\n"
        f"    decide (1/2^219 ≤ update v - update u) = {str(gap >= GAP).lower()})",
        "true",
    )


def controls():
    yield constants()
    x = F(4*S // 1, 4)
    h = F(1, 4)
    near = L - F(1, 2**104)

    def reflect(w):
        return tuple(-z for z in reversed(w))

    # Reflection exchanges endpoints, reverses the neighbors and negates the output.
    for u, v, index, failed, far in (
        ((x-h, x-h, near), (x, x, L), 0, (), False),
        ((x-h, x-h, -L), (x, x, -near), 1, (), False),
        ((-x, -x, -L), (x, x, 0), 1, (), False),
        ((x, near, x), (x, x, x), 0, ("endpoint",), False),
        ((-x, x-h, 0), (-x, x, L), 0, ("endpoint",), True),
        ((0, x-h, -x), (L, x, -x), 0, ("endpoint",), True),
    ):
        yield comparison(u, v, index, failed, far)
        yield comparison(reflect(v), reflect(u), 1-index, failed, far)

    # Isolate the step, box, compactness, outer order and strict center assumptions.
    v = (x, x, 0)
    yield comparison((x, x-h, -L), v, 1, ("step",), r=R-F(1, 2**110))
    yield comparison((x, x-h, -L), (x, x+h, 0), 1, ("box",))
    yield comparison((x, x-h, -L), (x, x, F(1, 3)), 1, ("states",))
    yield comparison((x, x-h, -L), (x, x-h/2, 0), 1, ("states",))
    yield comparison((x, x-h, -L), (x-h, x, 0), 1, ("order",))
    yield comparison((x, x, -L), v, 1, ("strict",))
    yield comparison((x, x-h, L), (x, x, L), 0, ("endpoint",))
    yield comparison((0, 0, 0), (HIGH, HIGH, HIGH), 1, ("endpoint",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Eleven427.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 21, 49029,
        "478f9212228681ce073c676544a110422ff0cac7bb710a5d4b004ad218cf7133",
        647, "d1fe57e4de6761f56775879aac11929bc8a8691d05883eabe0a78de554a71062",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1244, 2388, 4323123,
        "2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c",
        139459, "49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb",
    )
    suffix = stage()
    result = assemble(prefix, suffix)
    check_prefix(
        result, 1249, 2409, 4372152,
        "e8faa41925e80476cfd8b4303a1bfcd6dbe40f9ca834e1b260df5007560c3f82",
        140106, "128806e94ba5c747685289bde2c0e905614d22c84ac98ec5bbd68702d1b46ae7",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Eleven427.lean", *prefix) != suffix:
        raise ValueError("Inconsistent step-eleven stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
