"""Replay the oriented half-box split and the signed grid residue at 428 bits."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-cross-round/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "halfSplitGridFixed", "halfSplitOuter", "halfSplitEndpoint",
    "halfSplitIndex", "halfSplitResidue",
)
PUBLIC = ("compactDyadic_half_split",)
REPORTS = PARENT["PARENT"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q = F(2**106), F(1, 2**323)
grid = PARENT["grid"]


def triple(states):
    return "(" + ", ".join(map(str, states)) + ")"


def endpoint(r, states):
    compact = PARENT["PARENT"]["CLASSIFICATION"]["compact"]
    if not all(compact(z, 32) and r*abs(z) <= F(1, 2) for z in states):
        raise ValueError("Expected compact states in the half box.")
    h = FAMILY["update"](r, states)
    c = states[1] - h
    rn = ROUNDING["Trace"](428).rn
    right, left, diff, change, result = ROUNDING["update"](rn, r, states)
    pre = states[1] - change
    if (right-left != diff or r*diff != c or h % Q or states[1] % (4*Q)
            or pre != (h if abs(c) <= B/2 else grid(h)) or rn(pre) != result):
        raise ValueError("Unexpected endpoint representation.")
    return h, c, pre, result


def coarse(sign, k):
    r = F(k, 2**109)
    b = sign * F(10**32-1 if k == 3 else 4*B // k)
    u = -b, b, -b
    h, c, pre, result = endpoint(r, u)
    if (not (B if k == 3 else B/2) < sign*c < (2*B if k == 3 else B)
            or c % (4*Q) or not h == grid(h) == pre == result):
        raise ValueError("Unexpected coarse correction.")
    return (
        f"let u : Triple ℚ := {triple(u)}\n"
        f"  let r : ℚ := {r}\n"
        "  let h := H Paper.localFlux r u\n"
        "  let c := u.2.1 - h\n"
        f"  decide (inBox r (1/2) u ∧ h = {h} ∧ c = {c} ∧\n"
        f"    2^105 < |c| ∧ decide (2^106 < |c|) = {str(k == 3).lower()} ∧\n"
        f"    c * 2^321 = {c/(4*Q)} ∧ crossRoundGrid (1/2^322) c = c ∧ RN 428 c = c ∧\n"
        "    crossRoundGrid (1/2^322) h = h ∧ HRounded 428 Paper.localFlux r u = h)",
        "true",
    )


def oriented(sign):
    r = F(5, 2**109)
    s, t = F(48272134856690975608994458060719), F(63281117963393211722715424012369)
    a, y = F(40564819207303340847894502572053), F(79953732749909245494494235393403)
    p = F(28243607351630552943213545352635)
    u, v = (-p/B, s, -a), (p/B, t, -y/2)
    if sign < 0:
        u, v = (tuple(-z for z in reversed(w)) for w in (v, u))
    h, c, x, first = endpoint(r, u)
    g, d, z, last = endpoint(r, v)
    small, large = (c, d) if sign > 0 else (d, c)
    m = sign*h/Q
    j = round(m/2)
    if (not u[1] < v[1] or h != g or not abs(small) <= B/2 < sign*large < B
            or m != 2*j+1 or j % 2 or x-z != Q or first-last != Q
            or sign*grid(h) != sign*h-Q):
        raise ValueError("Unexpected orientation or midpoint parity.")
    return (
        f"let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n"
        f"  let r : ℚ := {r}\n"
        "  let f := Paper.localFlux\n"
        "  let h := H f r u\n"
        "  let c := u.2.1 - h\n"
        "  let d := v.2.1 - H f r v\n"
        f"  let signed := ({sign} : ℚ) * h\n"
        "  let j := nearestEvenInt (signed / (1/2^322))\n"
        "  decide (inBox r (1/2) u ∧ inBox r (1/2) v ∧ u.2.1 < v.2.1 ∧\n"
        f"    h = H f r v ∧ h = {h} ∧ c = {c} ∧ d = {d} ∧\n"
        f"    decide (|c| ≤ 2^105) = {str(sign > 0).lower()} ∧\n"
        f"    decide (|d| ≤ 2^105) = {str(sign < 0).lower()} ∧\n"
        f"    j = {j} ∧ j % 2 = 0 ∧ signed * 2^323 = 4 * ({j//2} : ℚ) + 1 ∧\n"
        "    crossRoundGrid (1/2^322) signed = signed - 1/2^323 ∧\n"
        f"    u.2.1 - RN 428 c = {x} ∧ v.2.1 - RN 428 d = {z} ∧\n"
        "    HRounded 428 f r u - HRounded 428 f r v = 1/2^323)",
        "true",
    )


def threshold(sign, base, offset):
    c = sign * (base + offset*Q)
    b = sign * (3*B/8)
    h = b-c
    rn = ROUNDING["Trace"](428).rn
    pre = b-rn(c)
    small = abs(c) <= B/2
    j = round(h/(2*Q))
    residue = int(h/Q) % 4
    if (pre != (h if small else grid(h)) or (abs(c) >= B and c % (4*Q))
            or grid(h)-h != (0, -1, 0, 1)[residue]*Q or (residue % 2 and j % 2)):
        raise ValueError("Unexpected threshold or midpoint behavior.")
    return (
        f"let b : ℚ := {b}\n"
        f"  let c : ℚ := {c}\n"
        "  let h := b - c\n"
        "  let pre := b - RN 428 c\n"
        "  let j := nearestEvenInt (h / (1/2^322))\n"
        f"  decide (decide (|c| ≤ 2^105) = {str(small).lower()} ∧\n"
        f"    decide (2^106 ≤ |c|) = {str(abs(c) >= B).lower()} ∧\n"
        f"    h * 2^323 = 4 * ({int(h/Q)//4} : ℚ) + {residue} ∧ j = {j} ∧ j % 2 = {j%2} ∧\n"
        f"    crossRoundGrid (1/2^322) h - h = {grid(h)-h} ∧ pre = {pre} ∧\n"
        "    pre = (if |c| ≤ 2^105 then h else crossRoundGrid (1/2^322) h))",
        "true",
    )


def unit_gap(sign, offset):
    x = B/8 + offset*Q
    y = x+Q
    a, b = F(0), 3*B/4
    if sign < 0:
        a, b, x, y = -b, -a, -y, -x
    rn = ROUNDING["Trace"](428).rn
    left, right = a-rn(a-x), b-rn(b-y)
    gap = offset*Q
    if (y-x != Q or (abs(a-x) <= B/2) != (sign > 0) or (abs(b-y) <= B/2) != (sign < 0)
            or right-left != gap or rn(right)-rn(left) != gap):
        raise ValueError("Unexpected result at the least positive gap.")
    return (
        f"let a : ℚ := {a}\n"
        f"  let b : ℚ := {b}\n"
        f"  let x : ℚ := {x}\n"
        f"  let y : ℚ := {y}\n"
        "  let l := a - RN 428 (a-x)\n"
        "  let r := b - RN 428 (b-y)\n"
        f"  decide (a < b ∧ y-x = 1/2^323 ∧ decide (|a-x| ≤ 2^105) = {str(sign > 0).lower()} ∧\n"
        f"    decide (|b-y| ≤ 2^105) = {str(sign < 0).lower()} ∧ l = {left} ∧ r = {right} ∧\n"
        f"    r-l = {gap} ∧ RN 428 r - RN 428 l = {gap} ∧ RN 428 l ≤ RN 428 r)",
        "true",
    )


def controls():
    for sign in (1, -1):
        yield coarse(sign, 3)
        yield coarse(sign, 7)
        yield oriented(sign)
        for base, offsets in ((B/2, (-1, 0, 1, 2, 3)), (B, (-3, -1, 0, 4))):
            for offset in offsets:
                yield threshold(sign, base, offset)
        for offset in (0, 2):
            yield unit_gap(sign, offset)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HalfSplit.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 6, 28, 39831,
        "9a5ea0eb2cf923a6b719d1cc1d82744d4dc1417001cb99a19eff03ee438d8333",
        783, "45807ddd032620ba6d9f099a4f891db174a1af3925ee22772f9f727a2efd2120",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1142, 2130, 3792966,
        "8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34",
        128082, "43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1148, 2158, 3832797,
        "6b2204cd5bb3362f48f227db94d46bdaca8306749307c339123588a82d99c00e",
        128865, "ce2555db2c39d0666033b8565025ce25b4c39adf2baca672f9d3562dadeeb25c",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "HalfSplit.lean", *parent) != suffix:
        raise ValueError("Inconsistent half split stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
