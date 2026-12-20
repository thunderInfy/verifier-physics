"""Replay the 427-bit extension up to the open step-three boundary."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-428-directions/replay.py"))
FAMILY = PRIMARY["FAMILY"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
ROUNDING = CLASSIFICATION["ROUNDING"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1294, 2573, 4698121,
        "ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6",
        145229, "cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7",
    )
    prefix = primary[0][:4323123], primary[1][:139459]
    check_prefix(
        prefix, 1244, 2388, 4323123,
        "2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c",
        139459, "49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb",
    )
    parent = PRIMARY["PRIMARY"]
    branch = parent["PRIMARY"]["PRIMARY"]["branch"]
    _, wide = branch("rational-427-wide-arithmetic", "WideArithmetic427.lean", parent, prefix)
    check_prefix(
        wide, 7, 40, 109482,
        "2c14698c3f2a06b8880b16a8ddfcaaa19130570fe00075e83c397bb8494f048b",
        952, "07e717833aba6f8f35fe641e2a118cff98311034d4bf33b9c4feca01316d188d",
    )
    _, eleven = branch("rational-427-eleven", "Eleven427.lean", parent, prefix)
    check_prefix(
        eleven, 5, 21, 49029,
        "478f9212228681ce073c676544a110422ff0cac7bb710a5d4b004ad218cf7133",
        647, "d1fe57e4de6761f56775879aac11929bc8a8691d05883eabe0a78de554a71062",
    )
    joint = assemble(primary, wide, eleven)
    check_prefix(
        joint, 1306, 2634, 4856632,
        "4856cbeac4293d0894c11e15313e7bf25bd4ff760a473a3bfe42f1c970e2542b",
        146828, "e92df47fbb148f84fe3325da0d31b6dfeb18c7f9ba0cbf697b0fad1433cac1c8",
    )
    return joint


PRIVATE = tuple("ext427_" + name for name in ("swap", "upper", "limits", "grid", "gap", "drop"))
PUBLIC = tuple("compactDyadic_427_" + name for name in (
    "six_exact", "below_first428E", "at_next", "cutoff_below_first428E",
    "mem_below_first428E", "bracket_below_first428E",
))
REPORTS = PRIMARY["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, BASE, CAP, L = 2**106, F(2, 5), F(13, 32), F(5, 4)
CELL, UNIT, TINY = F(1, 2**215), F(1, 2**323), F(1, B)
D = (BASE // CELL + 1)*CELL
E = F(3*86538280975580460475508272153669, 8*B)
ROWS = (
    (3, 1, 86538280975580460475508272153668),
    (5, 1, 51922968585348276285304963292201),
    (7, 2, 74175669407640394693292804703144),
    (9, 2, 57692187317053640317005514769112),
    (11, 4, 94405397427905956882372660531275),
)


def grid(k, q, n):
    r, s, h = F(k, 8*B), F(n, q), F(1, q)
    small = 2*L if k == 3 else L
    margin = 2/r - (5*s - 3*h + small)
    if not (r*s < E <= r*(s+h) and F(10**32, 2*q) < s-h
            and (r*s > BASE) == (k in (5, 11)) and (E == r*(s+h)) == (k == 3)
            and (margin >= F(1, 11)) == (k != 11)
            and (k != 5 or margin == F(31, 20)) and (k != 11 or margin == -F(51, 44))):
        raise ValueError("Unexpected grid or secant margin.")
    xs = [s-h, -s, s+h, F(10**32-1, 2*q)]
    if not all(CLASSIFICATION["compact"](x, 32) for x in xs):
        raise ValueError("Expected compact grid samples.")
    flags = [r*abs(x) <= E-CELL for x in xs]
    if flags != [True, True, False, True]:
        raise ValueError("Wrong open grid boundary.")
    return (
        f"let r : ℚ := {k}/2^109\n  let s : ℚ := {s}\n  let h : ℚ := {h}\n"
        f"  let xs := [s-h, -s, s+h, ({xs[-1]} : ℚ)]\n"
        f"  decide (s*{q} = {n} ∧ h*{q} = 1 ∧ 10^32/(2*{q}) < s-h ∧\n"
        "    r*s < first428E ∧ first428E ≤ r*(s+h) ∧\n"
        f"    decide (r*(s+h) = first428E) = {str(k == 3).lower()} ∧\n"
        f"    decide (r*s ≤ 2/5) = {str(r*s <= BASE).lower()} ∧\n"
        f"    2/r - (5*s-3*h+{small}) = {margin} ∧\n"
        f"    decide (5*s-3*h+{small} ≤ 2/r-1/11) = {str(k != 11).lower()} ∧\n"
        f"    xs.map (fun x => decide (inBox r (first428E-1/2^215) (x,0,0))) = {str(flags).lower()} ∧\n"
        f"    xs.all (fun x => decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧\n"
        f"      x.den = 2^x.den.log2 ∧ (x.den ∣ {q} ∨ 2*{q} ≤ x.den) ∧\n"
        "      (r*|x| < first428E → |x| = s ∨ |x| ≤ s-h))) = true)",
        "true",
    )


def reflect(z):
    return tuple(-x for x in reversed(z))


def triple(z):
    return "(" + ", ".join(map(str, z)) + ")"


def trace(p, r, z, error):
    a, b, d = z
    if not (CLASSIFICATION["compact"](r, 33) and all(CLASSIFICATION["compact"](x, 32) for x in z)
            and r*max(map(abs, z)) <= CAP and min(map(abs, z)) < L):
        raise ValueError("Expected a compact small-field endpoint in the wide box.")
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right-left
    change = r*diff
    exact = FAMILY["update"](r, z)
    ops = ROUNDING["Trace"](p)
    rounded = ROUNDING["update"](ops.rn, r, z)
    if rounded != (right, left, diff, change, exact + error):
        raise ValueError("Unexpected signed operation trace.")
    if any(x != y for x, (_, y) in ops.rows.items() if x != exact):
        raise ValueError("Unexpected intermediate rounding.")
    return (
        f"let p := {p}\n  let r : ℚ := {r}\n  let z : Triple ℚ := {triple(z)}\n"
        "  let f := Paper.localFlux\n  let x := evalRounded p z.2.1 z.2.2 f\n"
        "  let y := evalRounded p z.1 z.2.1 f\n  let diff := RN p (x-y)\n"
        "  let change := RN p (r*diff)\n  let out := HRounded p f r z\n"
        "  decide (inBox r (13/32) z ∧ (|z.1| < 5/4 ∨ |z.2.1| < 5/4 ∨ |z.2.2| < 5/4) ∧\n"
        f"    eval z.2.1 z.2.2 f = {right} ∧ eval z.1 z.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ diff = {diff} ∧ diff = x-y ∧\n"
        f"    change = {change} ∧ change = r*diff ∧ H f r z = {exact} ∧\n"
        f"    out = {rounded[-1]} ∧ out - (z.2.1-change) = {error} ∧ out - H f r z = {error})",
        "true",
    )


def six():
    r, s = F(6, 8*B), F(13*B, 24)
    peak = FAMILY["update"](r, (s, s, L))
    margin = F(B, 2)-peak
    if not (s.denominator == 3 and r*s == CAP and 2*r*s*s == F(169*B, 384)
            and peak == s-r*(s-L)**2/4 and margin > 0
            and margin == F(41*B, 3072)-F(65, 256)+F(75, 256*B)):
        raise ValueError("Unexpected rational envelope.")
    yield (
        "let r : ℚ := 6/2^109\n  let s : ℚ := 13*2^106/24\n"
        "  let peak := H Paper.localFlux r (s,s,5/4)\n"
        f"  decide (s.den = 3 ∧ r*s = 13/32 ∧ 2*r*s^2 = {2*r*s*s} ∧\n"
        f"    peak = {peak} ∧ peak = s-r*(s-5/4)^2/4 ∧ 2^105-peak = {margin} ∧ peak < 2^105)",
        "true",
    )
    top = F(2*s // 1, 2)
    for i in range(3):
        fields = [top]*3
        fields[i] = TINY
        for z in (tuple(fields), reflect(fields)):
            if not (r*max(map(abs, z)) <= CAP and abs(FAMILY["update"](r, z)) <= peak):
                raise ValueError("Unexpected small-field update.")
            yield trace(427, r, z, 0)
    for x, fits, inside in ((top, True, True), (top+F(1, 2), True, False), (s, False, True)):
        z = (x, x, TINY)
        if CLASSIFICATION["compact"](x, 32) != fits or (r*x <= CAP) != inside:
            raise ValueError("Unexpected step-six hypotheses.")
        yield (
            f"let z : Triple ℚ := {triple(z)}\n  let r : ℚ := 6/2^109\n"
            "  let xs := [z.1,z.2.1,z.2.2]\n"
            "  let fits := xs.all fun x => decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧\n"
            "    x.den = 2^x.den.log2)\n"
            f"  decide (fits = {str(fits).lower()} ∧ decide (inBox r (13/32) z) = {str(inside).lower()} ∧\n"
            "    (fits = true ∧ inBox r (13/32) z → HRounded 427 Paper.localFlux r z =\n"
            "      H Paper.localFlux r z))",
            "true",
        )


def pair(p, c, r, u, v, failed, orders, gaps=None):
    if not CLASSIFICATION["compact"](r, 33):
        raise ValueError("Expected a compact step.")
    expr, result = CLASSIFICATION["control"](p, c, r, u, v, orders, failed)
    binding = ""
    tests = [
        f"decide (0 < r ∧ inBox r c u ∧ inBox r c v ∧ ordered u v) = {str(not failed).lower()}",
        f"decide (c < first428E) = {str(c < E).lower()}",
        f"decide (c < compactGuardNext (2/5)) = {str(c < D).lower()}",
    ]
    if gaps is not None:
        binding = f"  let p := {p}\n  let f := Paper.localFlux\n"
        exact, rounded = gaps
        tests += [
            f"H f r v - H f r u = {exact}",
            f"HRounded p f r v - HRounded p f r u = {rounded}",
            "3/32 < H f r v - H f r u", "3/32 < HRounded p f r v - HRounded p f r u",
        ]
    return (
        f"let r : ℚ := {r}\n  let c : ℚ := {c}\n{binding}"
        f"  let u : Triple ℚ := {triple(u)}\n  let v : Triple ℚ := {triple(v)}\n"
        "  decide (" + " ∧\n    ".join(tests) + ") &&\n"
        "  (" + expr.replace("\n", "\n  ") + ")",
        result,
    )


def eleven():
    r, s, h = F(11, 8*B), F(ROWS[-1][2], 4), F(1, 4)
    g = r*s
    v = (s, s, TINY)
    high = FAMILY["update"](r, v)
    if not (r*(s-h) < BASE < D < g == BASE + F(29, 20*2**109) < E
            and high == s-r*(s-TINY)**2/4 and B//4 < high < B//2 and high/UNIT % 4 == 1):
        raise ValueError("Unexpected step-eleven tie.")
    yield (
        f"let r : ℚ := {r}\n  let s : ℚ := {s}\n  let e : ℚ := 1/2^106\n"
        "  let y := H Paper.localFlux r (s,s,e)\n"
        "  decide (r*(s-1/4) < 2/5 ∧ compactGuardNext (2/5) < r*s ∧ r*s < first428E ∧\n"
        "    r*s = 2/5 + 29/(20*2^109) ∧ y = s-r*(s-e)^2/4 ∧ 2^104 < y ∧ y < 2^105 ∧\n"
        f"    y*2^323 = {high/UNIT} ∧ ⌊y*2^323⌋ % 4 = 1)",
        "true",
    )
    for p in (427, 428):
        loss = -UNIT if p == 427 else 0
        yield trace(p, r, v, loss)
        yield trace(p, r, reflect(v), -loss)
        for single in (False, True):
            if single:
                u = (s-h, s-h, F(0))
                gap = h-r*(h*(2*s-h)-2*s*TINY+TINY**2)/4
            else:
                u = (s, s-h, TINY)
                gap = h*(1-r*(3*s-h-TINY)/2)
            left = 0 if single else loss
            yield trace(p, r, u, left)
            yield trace(p, r, reflect(u), -left)
            for flip in (False, True):
                a, b = (reflect(v), reflect(u)) if flip else (u, v)
                errors = (-loss, -left) if flip else (left, loss)
                x, y = (FAMILY["update"](r, z) for z in (a, b))
                rn = ROUNDING["Trace"](p).rn
                m, n = (ROUNDING["update"](rn, r, z)[-1] for z in (a, b))
                if not ((m-x, n-y) == errors and y-x == gap
                        and n-m == gap + (loss if single else 0) and min(gap, n-m) > F(3, 32)):
                    raise ValueError("Unexpected signed gap.")
                below = ("lower" if flip else "upper",) if single else ("lower", "upper")
                for c in (g-CELL, g):
                    yield pair(p, c, r, a, b, below if c < g else (), (-1, -1), (gap, n-m))


def controls():
    for row in ROWS:
        yield grid(*row)
    yield from six()
    yield from eleven()
    # Only the upper box opens. At D both checks then accept a genuine drop.
    r = F(2**107 + 2**54 + 1, 2**109)
    x = F(2**107 - 2**54 + 1, 5*2**104)
    y = x - F(1, 2**104)
    step = F(3, 8*B)
    t = E/step
    if not r*y <= D-CELL < BASE < r*x == D < step*t == E:
        raise ValueError("Unexpected guard thresholds.")
    for p in (427, 428):
        for c in (D-CELL, D):
            yield pair(p, c, r, (-y, y, -y), (-y, x, -y), ("upper",) if c < D else (), (1, 1))
        for c in (E-CELL, E):
            yield pair(p, c, step, (t-1, t-1, F(0)), (t, t, TINY),
                       ("upper",) if c < E else (), (-1, -1))
    # Step five gains one integer before E.
    r, s = F(5, 8*B), F(ROWS[1][2])
    for c in (BASE, r*s, E-CELL):
        yield pair(427, c, r, (s-1, s-1, 0), (s, s, TINY),
                   ("upper",) if c < r*s else (), (-1, -1))
    z = (0, 0, 0)
    yield pair(427, D, F(0), z, z, ("step",), (0, 0))
    yield pair(427, D, step, (0, 1, 0), z, ("order",), (1, 1))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Extension427.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 12, 57, 128711,
        "5d28c366634b4d6c4a8eb949a80a1f513e899be309abf984d95a314fa2ed265a",
        1564, "648a87fda22b760935651f6004e8fcd8e551ac213643c85a155d8ddffa903f34",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Extension427.lean", *joint) != suffix:
        raise ValueError("Inconsistent extension stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
