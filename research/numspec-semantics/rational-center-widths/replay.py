"""Replay conditional absolute center rounding budgets from 214 bits."""

from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = ("table", "cap", "interval", "sum", "difference")
REPORTS = UPPER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.center214_{name}" for name in PRIVATE + ("widths",)),
    {f"NumSpec.Edge.center214_{name}" for name in PRIVATE},
)

S = F(2)**212
TINY, SMALL, MEDIUM, LARGE = F(1, 16), F(1, 8), F(1, 4), F(1, 2)
ROWS = (
    (F(".17"), F(".38"), TINY, F(3, 16)),
    (F(".38"), F(".70"), SMALL, F(3, 8)),
    (F(".70"), F(".99"), MEDIUM, F(3, 4)),
    (F(".99"), F("1.14"), LARGE, F(7, 8)),
    (F("1.14"), F("1.234"), LARGE, F(9, 8)),
)


def table(lo, hi, u, a):
    if not (5*u/4 + a + F(".001") <= F(13, 8)*lo
            and F("1.004")*hi**2 <= 4*u
            and F(".251")*hi**2 < F(1, 2)
            and (3*u <= a or (a == F(7, 8) and F(".751")*hi**2 <= F(".98"))
                 or (a == F(9, 8) and F(".751")*hi**2 <= F("1.15")))):
        raise ValueError(f"Invalid budget on [{lo}, {hi}].")
    return (
        f"let u : ℚ := {u}\n"
        f"  let a : ℚ := {a}\n"
        f"  let h : ℚ := ({hi})^2\n"
        f"  decide (5*u/4 + a + 1/1000 ≤ 13/8 * ({lo}) ∧ 1004/1000*h ≤ 4*u ∧\n"
        "    251/1000*h < 1/2 ∧ (3*u ≤ a ∨ (a = 7/8 ∧ 751/1000*h ≤ 49/50) ∨\n"
        "    (a = 9/8 ∧ 751/1000*h ≤ 23/20)))",
        "true",
    )


def operations(trace, m, u, a, sign, x, y, widths):
    r = m**2*S
    z = sign*F("1.001")*r
    rz, rx, ry = map(trace.rn, (z, x, y))
    d = rx - ry
    rd = trace.rn(d)
    wx, wy, wd = widths
    if not (all(-F(".251")*r <= t <= F(".751")*r for t in (x, y))
            and abs(d) <= F("1.004")*r and wx + wy + wd <= a
            and all(abs(t) <= 4*w*S and abs(rt-t) <= w/2
                    for t, rt, w in ((z, rz, u), (x, rx, wx), (y, ry, wy), (d, rd, wd)))
            and abs(rd-(x-y)) <= a/2):
        raise ValueError(f"Invalid widths at {trace.p} bits for {m}, {x}, {y}.")
    return (
        f"let f := NumSpec.Edge.RN {trace.p}\n"
        "  let s : ℚ := 2^212\n"
        f"  let r := ({m})^2*s\n"
        f"  let z : ℚ := {z}\n"
        f"  let x : ℚ := {x}\n"
        f"  let y : ℚ := {y}\n"
        "  let d := f x - f y\n"
        "  decide (|z| = 1001/1000*r ∧ -(251/1000)*r ≤ x ∧ x ≤ 751/1000*r ∧\n"
        "    -(251/1000)*r ≤ y ∧ y ≤ 751/1000*r ∧ |d| ≤ 1004/1000*r ∧\n"
        f"    f z = {rz} ∧ f x = {rx} ∧ f y = {ry} ∧ f d = {rd} ∧\n"
        f"    |x| ≤ 4*({wx})*s ∧ |y| ≤ 4*({wy})*s ∧ |d| ≤ 4*({wd})*s ∧\n"
        f"    |f x - x| ≤ {wx}/2 ∧ |f y - y| ≤ {wy}/2 ∧ |f d - d| ≤ {wd}/2 ∧\n"
        f"    {wx} + {wy} + {wd} ≤ ({a} : ℚ) ∧ |f z - z| ≤ {u}/2 ∧ |f d - (x-y)| ≤ {a}/2)",
        "true",
    )


def ties(trace, w):
    cap = 4*w*S
    step = cap/2**trace.p
    # At the last two midpoints the even neighbors are on opposite sides.
    for sign in (-1, 1):
        for offset, even in ((0, 0), (F(1, 2), 0), (F(3, 2), 2)):
            t = sign*(cap-offset*step)
            if trace.rn(t) != sign*(cap-even*step) or abs(trace.rn(t)-t) > w/2:
                raise ValueError(f"Unexpected boundary rounding at {t}.")
    return (
        f"let f := NumSpec.Edge.RN {trace.p}\n"
        f"  let b : ℚ := 4*({w})*2^212\n"
        f"  let h := b/2^{trace.p}\n"
        "  decide (f b = b ∧ f (-b) = -b ∧ f (b-h/2) = b ∧ f (-b+h/2) = -b ∧\n"
        f"    f (b-3*h/2) = b-2*h ∧ f (-b+3*h/2) = -b+2*h ∧ h ≤ {w})",
        "true",
    )


def controls():
    for row in ROWS:
        yield table(*row)
    for p in (214, 221):
        trace = UPPER["ROUNDING"]["Trace"](p)
        for lo, hi, u, a in ROWS:
            for m, sign in ((lo, -1), (hi, 1)):
                low, high = -F(".251")*m**2*S, F(".751")*m**2*S
                wx, wy = (u, u) if 3*u <= a else (SMALL, a-SMALL-u)
                if sign < 0:
                    low, high, wx, wy = high, low, wy, wx
                yield operations(trace, m, u, a, sign, low, high, (wx, wy, u))
        # Test both sides of each refinement, with both subtraction orders.
        for row, x, wx, wy, wd in (
            (3, S/2, SMALL, MEDIUM, LARGE),
            (3, S/2+1, MEDIUM, MEDIUM, SMALL),
            (4, S/2, SMALL, LARGE, LARGE),
            (4, S/2+1, MEDIUM, LARGE, MEDIUM),
            (4, S, MEDIUM, LARGE, MEDIUM),
            (4, S+1, LARGE, LARGE, TINY),
        ):
            _, m, u, a = ROWS[row]
            y = F(".751")*m**2*S
            yield operations(trace, m, u, a, 1, x, y, (wx, wy, wd))
            yield operations(trace, m, u, a, -1, y, x, (wy, wx, wd))
        _, m, u, a = ROWS[0]
        yield operations(trace, m, u, a, 1, F(0), F(0), (u, u, u))
        for w in (TINY, SMALL, MEDIUM, LARGE):
            yield ties(trace, w)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterWidths.lean").read_text(encoding="utf-8")
    suffix = UPPER["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 6, 59)
    return suffix


def replay() -> tuple[bytes, bytes]:
    common = UPPER["replay"]()
    check_inventory(common[0], 803, 649)
    if len(common[0]) != 940904 or sha256(common[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected upper source.")
    if len(common[1]) != 85885 or sha256(common[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected upper transcript.")
    module, expected = assemble(common, stage())
    check_inventory(module, 809, 708)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
