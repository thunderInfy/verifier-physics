"""Replay compact dyadic agreement from 427 bits on the open guard interval."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-three-427-verdict/replay.py"))
PARENT = PRIMARY["PARENT"]
FAMILY = PRIMARY["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
branch = PRIMARY["branch"]
assemble = PRIMARY["assemble"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]

SIBLINGS = (
    (
        "Quotient",
        4, 46, 47919,
        "e6213eea0726c150adb9f39a5ca361d4f17db5f68b883ba90200685dde226d2a",
        633, "875103528e4d48366edb677a236c8e93c95b6fadf766a307df2d62ed4a1586f9",
    ),
    (
        "Size",
        7, 41, 48788,
        "437906cf8e70e7076e9d1a17105178e8f3e6184975889fa19b4f2be3861ed428",
        906, "b882c9be9b88c11d5a0ba5f9c1b00f35bb988335139b923fbdcbe9d0998a26e2",
    ),
    (
        "Round",
        7, 9, 50202,
        "426d3f86231ba5decd0e3515b745cfa9384cca8951d9aa036a576078fea937e4",
        777, "444307372d3742577210012c83eea42786ce75a7ceba9c851eacb1e6f533dc5a",
    ),
    (
        "Geometry",
        9, 296, 576485,
        "f089730043a2875ec09e2b8bcb2b94f3c7471e539188abc02235ba423a6e6a67",
        2413, "9e1baae239ee6e77dbddaec73b50126b0a9ae31f2c40576e9d20677709cd1e3a",
    ),
    (
        "Motion",
        11, 60, 125273,
        "5f3fb05247aab5bb16a981c52b83b4d7284064b73809d9c74047f69803b21dec",
        1469, "ae0da821432cbe3f22b4d90adf9dadce9497c4d60c2f0c60c58c62b60b88ffea",
    ),
    (
        "Gap",
        5, 45, 54350,
        "2f4da2725a4d957aaf59d32f7cbaab8707f3cbf8cc58b9ef6425f42a3175f564",
        676, "3aa00babceafce8c3c7bbd3253cd96e3e019641c591e1c57db0c8dc834baea71",
    ),
)


def siblings():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary,
        1614, 4130, 8647718,
        "499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301",
        188232, "0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4",
    )
    prefix = primary[0][:6883645], primary[1][:171295]
    check_prefix(
        prefix,
        1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    parts = []
    for key, *pins in SIBLINGS:
        _, suffix = branch(f"rational-57-{key.lower()}", f"Range57{key}.lean", PARENT, prefix)
        check_prefix(suffix, *pins)
        parts.append(suffix)
    six = assemble(*parts)
    check_prefix(
        six,
        43, 497, 903017,
        "635147d8391ad5f98e183ea6467126910c978d78f0e88062cc4f73b5eddd6b09",
        6874, "6d501b164a33beace851297061aa0569264edde662172860861eaee5886c9cd2",
    )
    joint = assemble(primary, six)
    check_prefix(
        joint,
        1657, 4627, 9550735,
        "c37a031ae73fa38b7089d0a1333769117d67dca20588c458607fb53a408b46f1",
        195106, "4c798d6ab6c1d635f00b956e15e7fa15f9382581d08a778faf24119a7e12e126",
    )
    return joint


B, U, Q = 2**106, F(1, 2**109), F(1, 2**323)
S = (16*B+11)//15
E, LAST, LIMIT = 3*U*S, 3*U*(S+1027000), 3*U*(S+1027001)
CELL = F(1, 2**215)


def fits(z, digits):
    return (abs(z.numerator) < 10**digits and z.denominator < 10**digits
            and z.denominator.bit_count() == 1)


def rn(p, x):
    if not x:
        return F(0)
    e = abs(x.numerator).bit_length()-x.denominator.bit_length()
    width = F(2)**(e + (abs(x) >= F(2)**e) - p)
    return width*round(x/width)


def face(a, b, round_op):
    t = round_op
    average = t(t(F(1, 4))*t(t(a*a)+t(b*b)))
    dissipation = t(t(F(1, 2))*t(max(abs(a), abs(b))*t(b-a)))
    return t(average-dissipation)


def trace(r, state, t):
    a, b, d = state
    left, right = face(a, b, t), face(b, d, t)
    diff = t(right-left)
    correction = t(r*diff)
    return left, right, diff, correction, t(b-correction)


def exact(x):
    return x


def reflect(state):
    return tuple(-z for z in reversed(state))


def last_index(k, m):
    last = (LIMIT*m/U-1)//k
    lo, hi = F(last, m), F(last+1, m)
    if not (k*U*lo < LIMIT <= k*U*hi and fits(lo, 32) and fits(hi, 32)
            and lo > F(10**32, 2*m) and not fits((lo+hi)/2, 32)):
        raise ValueError("Unexpected compact product boundary.")
    return last


def constants():
    for k, m in ((5, 1), (7, 2)):
        r = k*U
        center = F(16*B, 5*k)
        top = center+F(3081006, k)
        if not (LIMIT < r*top and center < top < center+20000000):
            raise ValueError("Unexpected bridge cap.")
        yield "Bridge", (
            f"let bridgeR : ℚ := 16*2^106/(5*{k})\n"
            f"  let t := bridgeR+3081006/{k}\n"
            f"  decide (bridgeR = {center} ∧ t = {top} ∧\n"
            f"    first428Step*((first428Lower : ℚ)+1027001) < {k}/2^109*t)", "true")
        j = last_index(k, m)
        yield "Data", (
            f"let mesh57 : ℚ := {k}/2^109/{m}\n"
            "  let cap := first428Step*((first428Lower : ℚ)+1027001)\n"
            f"  decide (mesh57*{j} = {r*j/m} ∧ mesh57*{j} < cap ∧ cap ≤ mesh57*{j+1})", "true")
        # Synthetic half-grid inputs on both tie parities, including negative values.
        for i in (-3, -2, 1, 2):
            w = Q if k == 7 else 2*Q
            x = w*(i+F(1, 2))
            yield "Verdict", (
                f"let grid57 : ℚ := {w}\n"
                f"  decide (RN 427 (crossRoundGrid grid57 ({x})) = {w*round(x/w)})", "true")
        low = E+(8 if k == 5 else F(15, 2))*U
        if not (low < LAST < LIMIT < F(13, 32)):
            raise ValueError("Unexpected reduction range.")
        yield "Reduction", (
            f"let step57 : ℚ := {k}/2^109\n"
            f"  let start := first428E + {16 if k == 5 else 15}/2^110\n"
            f"  decide (4/2^109 ≤ step57 ∧ step57 ≠ 9/2^109 ∧ start = {low} ∧\n"
            f"    start < {LAST} ∧ ({LAST} : ℚ) < {LIMIT} ∧ ({LIMIT} : ℚ) < 13/32)", "true")


def witnesses():
    # Solve for the small field using two exact updates on the far-left layout.
    for k, dj, h, i, move, n, gap, rounded in (
        (5, 5, 5, 3, 1, 0, 0, 0),
        (5, 14, 20, 1, 2, 25, 575, 576),
        (5, 11, 15, 0, 4, 25, 1225, 1224),
        (7, 5, 7, 2, 1, 0, 0, 0),
        (7, 23, 35, 1, 4, 35, 1757, 1757),
    ):
        m = 1 if k == 5 else 2
        j = 16*m*B//(5*k)+dj
        s, t = F(j-h, m), F(j, m)
        y = F(i, m)-s

        def pair(x):
            return (y, s, F(x, B)), (y+F(move, m), t, F(x+n, B))

        def delta(x):
            u, v = pair(x)
            return trace(k*U, v, exact)[-1]-trace(k*U, u, exact)[-1]

        x = (gap*Q-delta(0))/(delta(1)-delta(0))
        if x.denominator != 1 or (not gap and k*U*t != E+(18 if k == 5 else F(29, 2))*U):
            raise ValueError("Unexpected small field or tie product.")
        yield k, *pair(int(x)), gap, rounded

    # Fixed far neighbor, with speed equality at the lower endpoint.
    for k, m in ((5, 1), (7, 2)):
        last = last_index(k, m)
        start = (E/U+(8 if k == 5 else F(15, 2)))*m/k
        if start.denominator != 1:
            raise ValueError("Expected a mesh product.")
        for j in (int(start), last, last+1):
            s, t = F(j-1, m), F(j, m)
            u, v = (F(0), s, -s), (F(1, B), t, -s)
            yield k, u, v, None, None
            yield k, u[::-1], v[::-1], None, None

    # Exterior pairOne. Its one-unit drop is lost at both tested precisions.
    far = F(-86538278959466910531444358821120)
    yield (3, (F(-72682791502051716876094171542330, B), F(86538281479608847961524266048705), far),
           (F(-72682791502051716876093938113803, B), F(86538281479608847961524266048709), far),
           -1, 0)


def compare(k, p, u, v, gap, rounded):
    r = k*U
    if not (fits(r, 33) and all(fits(z, 32) for z in u+v)
            and all(a <= b for a, b in zip(u, v, strict=True)) and u[1] < v[1]):
        raise ValueError("Unexpected compactness or order.")
    guards = tuple(r*max(map(abs, state)) for state in (u, v))
    at = max(guards)
    lo, hi = (trace(r, state, exact) for state in (u, v))
    a, b = (trace(r, state, lambda x: rn(p, x)) for state in (u, v))
    dx, dy = hi[-1]-lo[-1], b[-1]-a[-1]
    if gap is not None and (dx, dy) != (gap*Q, rounded*Q):
        raise ValueError("Unexpected signed gaps.")
    if (lo[:3], hi[:3]) != (a[:3], b[:3]) or ((dx < 0) != (dy < 0)) != (k == 3):
        raise ValueError("Unexpected face rounding or comparison.")
    if k == 3 and at <= LIMIT:
        raise ValueError("Expected an exterior miss.")

    tests = []
    for c in sorted({at-CELL, at, LAST, LIMIT-CELL, LIMIT}):
        left, right = (g <= c for g in guards)
        accepted = left and right and dx < 0
        actual = left and right and dy < 0
        if ((left and right) != (at <= c) or (accepted != actual) != (k == 3 and at <= c)):
            raise ValueError("Unexpected guarded verdict.")
        tests.append(f"probe ({c}) {left} {right} {accepted} {actual}".lower())

    def values(row):
        return "["+", ".join(map(str, row))+"]"

    triple = PRIMARY["EXTENSION"]["triple"]
    return (
        f"let range57P := {p}\n  let r : ℚ := {k}/2^109\n"
        f"  let u : Triple ℚ := {triple(u)}\n  let v : Triple ℚ := {triple(v)}\n"
        "  let w : Witness := ⟨r,u,v⟩\n  let f := Paper.localFlux\n"
        "  let fits := fun (n : ℕ) (z : ℚ) => decide\n"
        "    (z.num.natAbs < n ∧ z.den < n ∧ z.den = 2^z.den.log2)\n"
        "  let fields := [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2]\n"
        "  let threshold := fun (z : Triple ℚ) => r*max |z.1| (max |z.2.1| |z.2.2|)\n"
        "  let ops := fun (z : Triple ℚ) =>\n"
        "    let l := eval z.1 z.2.1 f\n    let h := eval z.2.1 z.2.2 f\n"
        "    [l,h,h-l,r*(h-l),H f r z]\n"
        "  let rounded := fun (z : Triple ℚ) =>\n"
        "    let l := evalRounded range57P z.1 z.2.1 f\n"
        "    let h := evalRounded range57P z.2.1 z.2.2 f\n"
        "    let d := RN range57P (h-l)\n"
        "    [l,h,d,RN range57P (r*d),HRounded range57P f r z]\n"
        "  let probe := fun (c : ℚ) (l d x y : Bool) => decide (\n"
        "    decide (inBox r c u) = l ∧ decide (inBox r c v) = d ∧\n"
        "    check ⟨f,c⟩ w = x ∧ checkRounded range57P ⟨f,c⟩ w = y)\n"
        f"  let g : Claim := ⟨f,{at}⟩\n"
        "  let reject := fun (z : Witness) => decide\n"
        "    (check g z = false ∧ checkRounded range57P g z = false)\n"
        "  fits (10^33) r && fields.all (fits (10^32)) &&\n"
        f"  decide (threshold u = {guards[0]} ∧ threshold v = {guards[1]} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u) &&\n"
        f"  decide (ops u = {values(lo)} ∧ ops v = {values(hi)}) &&\n"
        f"  decide (rounded u = {values(a)} ∧ rounded v = {values(b)}) &&\n"
        "  reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩ &&\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def controls():
    for k, low, high, gap, rounded in witnesses():
        for u, v in ((low, high), (reflect(high), reflect(low))):
            yield compare(k, 427, u, v, gap, rounded)
            if k == 3:
                yield compare(k, 428, u, v, gap, rounded)


CASES = tuple(controls())
CONSTANTS = tuple(constants())


NAMES = {
    "Bridge": (("r57BridgeFar",), ("compactDyadic_57_bridge",)),
    "Data": (
        ("r57DataCenter", "r57DataOffset", "r57DataSmall", "r57DataCost"),
        ("compactDyadic_57_data",),
    ),
    "Verdict": (
        (), ("compactDyadic_57_reflect", "compactDyadic_57_end", "compactDyadic_57_localized"),
    ),
    "Reduction": (("r57RedSign",), ("compactDyadic_57_box", "compactDyadic_57_reduction")),
    "Agreement": (
        ("r57A", "r57B", "r57C", "r57D", "r57Wide"),
        (
            "compactDyadic_427_through_range", "compactDyadic_427_range_seven",
            "compactDyadic_427_range_five", "compactDyadic_427_range_last",
            "compactDyadic_427_range_cutoff", "compactDyadic_427_range_mem",
            "compactDyadic_427_range_bracket", "compactDyadic_427_range_asym_bracket",
        ),
    ),
}


def reports(key):
    private, public = NAMES[key]
    axioms = {"r57A": "depends on axioms: [propext]"}
    return PRODUCER["reports"](
        ((f"NumSpec.Edge.{name}", axioms.get(name, PRODUCER["STANDARD"]))
         for name in private + public),
        {f"NumSpec.Edge.{name}" for name in private},
    )


REPORTS = reports("Agreement")


def fragment(key):
    filename = f"Range57{key}.lean"
    cases = CASES if key == "Agreement" else tuple(case for k, case in CONSTANTS if k == key)
    source = (HERE / filename).read_text(encoding="utf-8")
    return filename, cases, FAMILY["stage"](source, reports(key), cases)


PINS = {
    "Bridge": (
        2, 2, 5648,
        "4c192d46d21bfeea2271d79d81487f2dfa9097ed835cabc40381c0d64997c79b",
        213, "d74f8704a20ab4d22a6ac6cefcbdbc24a1f77a50e9b58b140d18e08c7bf33b44",
    ),
    "Data": (
        5, 2, 6081,
        "b3e04a175bf3e0e67b2317e039eb2c926ca47a16023c54c598eba2284cdbd58c",
        527, "a804ab97907b61d65ff8f37a5dccf3323c823627d6ea6271bbc6115f789f4482",
    ),
    "Verdict": (
        3, 8, 7270,
        "2adc182a16f140f5373deeb48a78654e857bfced66f2e1b66e42ec69f00f297a",
        335, "23747667cf94cdff7365659839bf80e5f6a6e0bc8561637044c86f40846548ee",
    ),
    "Reduction": (
        3, 2, 8131,
        "b7a796f1206e2975e7f02a006ec0722aad4fdb1f8a47a7ad230ad9bd50fd1ebb",
        309, "21aa2112405728855c2aeb769e4fb91a3ef75133ee6d395c4ebcbafd9c708d6b",
    ),
    "Agreement": (
        13, 38, 206240,
        "dc85b0af30810d09a7eae603298e087e0a53dd97cb796574e588518d49e9dab5",
        1488, "5d92b29acc3e4ccadfe047880eb536bde3328115c0ee76f05ef3a62c9786d22c",
    ),
}


def append(prefix, key):
    name, cases, suffix = fragment(key)
    check_prefix(suffix, *PINS[key])
    result = assemble(prefix, suffix)
    driver = dict(HERE=HERE, CASES=cases, REPORTS=reports(key), replay=lambda: result)
    if checked_stage(driver, name, *prefix) != suffix:
        raise ValueError(f"Inconsistent verdict stage for {name}.")
    return result


def parents():
    prefix = siblings()
    for key in ("Bridge", "Data", "Verdict", "Reduction"):
        prefix = append(prefix, key)
    check_prefix(
        prefix,
        1670, 4641, 9577865,
        "a2ce7ec0c956f2187898b5ffeab78a080e88bc48082aa57c81cdfd249ed1e1f4",
        196490, "733b0c22d697aba16ddf95f841f6d724a5d23569cd3e63bb23c8c9a727b5c32b",
    )
    return prefix


def replay():
    result = append(parents(), "Agreement")
    check_prefix(
        result,
        1683, 4679, 9784105,
        "879a00ea428cad9e111e45883d5bb4a95831ca51b766be346af9d355c3988124",
        197978, "8d243fecea6ce829a1e767550f768ed47813df1092155d2489061e42de400f3c",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
