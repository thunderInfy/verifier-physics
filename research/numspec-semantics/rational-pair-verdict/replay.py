"""Replay the two compact witnesses just above two fifths."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PUBLIC = (
    "pairOne", "pairSeven", "pairOneB", "pairSevenB", "compactDyadic_pair_guard_order",
    "pairOne_compact", "pairSeven_compact", "pairOne_exact", "pairSeven_exact",
    "pairOne_gaps", "pairSeven_gaps", "pairExceptions", "pairSelect", "pair_selected",
    "pair_verdicts", "compactDyadic_pair_range", "compactDyadic_pair_candidates",
    "compactDyadic_pair_lower", "compactDyadic_pair_iff", "compactDyadic_pair_least",
    "compactDyadic_pair_cutoff_iff",
)
REPORTS = PRODUCER["reports"](
    (f"NumSpec.Edge.{name}", "does not depend on any axioms"
     if name == "pairExceptions" else PRODUCER["STANDARD"]) for name in PUBLIC
)

B, GRID, Q = 2**106, F(1, 2**109), F(1, 2**323)
R, L = 3*GRID, F(1, 4*B**2)
SAMPLES = (
    ("pairOne", 1, 72682791502051716876094171542330, 72682791502051716876093938113803,
     86538281479608847961524266048705, 86538281479608847961524266048709,
     86538278959466910531444358821120),
    ("pairSeven", 7, 39542116863345492090703192462087, 39542116863345492090703189211422,
     86538284820610341584942247080908, 86538284820610341584942247080909,
     86538265595460936037772375912083),
)
EXCEPTIONS = (323, 330, 331, 337, 341, 342, 357, 358, 366, 375, 378, 379, 389, 393,
              397, 398, 403, 407, 408, 419, 425, 426)


def integer_update(x, y, d):
    # Both faces have speed y. Scale the fluxes by 4B² and the update by 32B³.
    right = B**2 * (3*y*y + 2*y*d + d*d)
    left = x*x - 2*x*y*B - y*y*B**2
    return 32*B**3*y - 3*(right-left)


def construct(g, a, b, s, t, d):
    j, k = a-b, t-s
    p = 12*s + 6*k + 3*d - 16*B
    m = 3*j*s - k*(p*B + 3*b)
    h, l = integer_update(a, s, d), integer_update(b, t, d)
    if not (0 < b < a < s*B and 0 < d < s < t and h-l == 3*j*(2*b+j)-2*m*B == g):
        raise ValueError("Invalid integer construction.")
    u, v = (F(-a, B), F(s), F(-d)), (F(-b, B), F(t), F(-d))
    compact = CLASSIFICATION["compact"]
    if not compact(R, 33) or not all(compact(x, 32) for x in u+v):
        raise ValueError("Expected compact fields.")
    if max(R*abs(x) for x in u+v) != R*t:
        raise ValueError("Wrong guard maximum.")
    return u, v, R*t, h*Q, l*Q


def exact(z):
    a, b, d = z
    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    return right, left, diff, R*diff, FAMILY["update"](R, z)


# Difference errors in L, total correction errors in Q and signed rounded gap in Q.
ROWS = {
    1: ((0, 1, -4, 11, 16), (0, 1, -4, 3, 8), (0, 0, 0, -1, 0),
        (0, 0, 0, -1, 0), (0, 0, 0, 0, 1)),
    7: ((1, 0, 3, -4, 0), (1, 0, 3, -4, 0), (0, 0, -1, 0, 8),
        (0, 0, -1, 0, 8), (0, 0, 0, 0, 7)),
}


def values(row):
    return "(" + ", ".join(map(str, row)) + ")"


def guards(name, u, v, bounds, p, drop, gap):
    cases = []
    for bound in bounds:
        for c in (bound-GRID, bound, bound+GRID):
            guard = (R > 0, all(R*abs(x) <= c for x in u), all(R*abs(x) <= c for x in v),
                     all(x <= y for x, y in zip(u, v, strict=True)))
            verdict = all(guard) and drop > 0, all(guard) and gap > 0
            if guard != (True, R*u[1] <= c, R*v[1] <= c, True) or verdict[0] != (R*v[1] <= c):
                raise ValueError("Unexpected guard or exact verdict.")
            cases.append(f"decide (probe ({c}) = ({str(guard).lower()}, {str(verdict).lower()}))")
    return (
        f"let w := {name}\n  let probe := fun c : ℚ =>\n"
        "    let claim : Claim := ⟨Paper.localFlux,c⟩\n"
        "    ((decide (0 < w.lam), decide (inBox w.lam c w.u), decide (inBox w.lam c w.v),\n"
        "      decide (ordered w.u w.v)),\n"
        f"      (check claim w, checkRounded {p} claim w))\n"
        "  " + " &&\n    ".join(cases),
        "true",
    )


def controls():
    one, seven = bounds = tuple(R*row[5] for row in SAMPLES)
    c = F(2, 5)
    if not (c < PARENT["PRIMARY"]["A"] < one < seven < c+F(1, 50000000)
            < PARENT["PRIMARY"]["ONE_BOUND"] and one < c+F(1, 400000000)):
        raise ValueError("Unexpected guard order.")
    gaps = {}
    for name, g, *fields in SAMPLES:
        u, v, bound, h, l = construct(g, *fields)
        x, y = exact(u), exact(v)
        if (x[-1], y[-1], h-l) != (h, l, g*Q):
            raise ValueError("Fraction and integer updates disagree.")
        yield (
            f"let w := {name}\n  let f := Paper.localFlux\n"
            "  let run := fun z : Triple ℚ =>\n"
            "    let r := eval z.2.1 z.2.2 f\n    let l := eval z.1 z.2.1 f\n"
            "    (r, l, r-l, w.lam*(r-l), H f w.lam z)\n"
            f"  decide (w.lam = {R} ∧ w.u = {values(u)} ∧ w.v = {values(v)} ∧\n"
            f"    {name}B = {bound} ∧ run w.u = {values(x)} ∧ run w.v = {values(y)})",
            "true",
        )
        gaps[g] = {}
        for p in range(320, 431):
            trace = ROUNDING["Trace"](p)
            a, b = (ROUNDING["update"](trace.rn, R, z) for z in (u, v))
            gap = a[-1] - b[-1]
            gaps[g][p] = gap/Q
            if p >= 429 and (a, b) != (x, y):
                raise ValueError("Expected exact recovery for these samples.")
            if 425 <= p <= 429:
                errors = ((a[2]-x[2])/L, (b[2]-y[2])/L, (a[3]-x[3])/Q, (b[3]-y[3])/Q, gap/Q)
                if (errors != ROWS[g][p-425] or a[:2] != x[:2] or b[:2] != y[:2]
                        or a[-1] != u[1]-a[3] or b[-1] != v[1]-b[3]):
                    raise ValueError(f"Unexpected losses for {name} at {p} bits.")
                yield trace.comparison()
                yield (
                    f"let w := {name}\n  let f := Paper.localFlux\n  let p := {p}\n"
                    "  let run := fun z : Triple ℚ =>\n"
                    "    let r := evalRounded p z.2.1 z.2.2 f\n"
                    "    let l := evalRounded p z.1 z.2.1 f\n"
                    "    let d := RN p (r-l)\n"
                    "    (r, l, d, RN p (w.lam*d), HRounded p f w.lam z)\n"
                    f"  decide (run w.u = {values(a)} ∧ run w.v = {values(b)})",
                    "true",
                )
                yield guards(name, u, v, bounds, p, h-l, gap)
        counts = ", ".join(map(str, gaps[g].values()))
        yield (
            f"let w := {name}\n  let gaps : List ℚ := [{counts}]\n"
            "  gaps.zipIdx.all fun (gap, i) =>\n"
            "    let run := HRounded (320+i) Paper.localFlux w.lam\n"
            "    decide (run w.u - run w.v = gap / 2^323)",
            "true",
        )
    bits = range(320, 429)
    if tuple(p for p in bits if gaps[1][p] > 0) != EXCEPTIONS:
        raise ValueError("Wrong exception list.")
    if any(gaps[7 if p in EXCEPTIONS else 1][p] > 0 for p in bits):
        raise ValueError("Selected witness still gives a strict drop.")
    yield (
        f"decide (pairExceptions = {list(EXCEPTIONS)}) &&\n"
        "  (List.range' 320 109).all fun p =>\n"
        "    let w := pairSelect p\n"
        "    let run := HRounded p Paper.localFlux w.lam\n"
        "    decide (run w.u ≤ run w.v)",
        "true",
    )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "PairVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 21, 35, 140142,
        "0a693db38fba6652dbb7ca745ab2b6705fdc94cb1ade6f2ba4a9b3c0db4c9cea",
        2073, "56310da171cfc866fa5dbba5f1f252c7852c31ff8406b4ed2666f4efdc0ee542",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1153, 2123, 3872888,
        "a7f356ee8c329a386492b5d00695a4fce6986234dc729093fc88263f242f5487",
        128872, "77d086e270a78e98b211ee11efbd41c9cc57fba4944a34de021deca814b90ccd",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "PairVerdict.lean", *parent) != suffix:
        raise ValueError("Inconsistent pair verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
