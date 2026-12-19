"""Replay the three exact center stages and the common rounded correction bounds."""

from fractions import Fraction
from functools import cache
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
OUTER = run_path(str(HERE.parent / "rational-outer-order/replay.py"))
UPPER = OUTER["UPPER"]
SHARP = UPPER["SHARP"]
FAMILY = UPPER["FAMILY"]
ROUNDING = UPPER["ROUNDING"]
assemble = OUTER["assemble"]
check_inventory = OUTER["check_inventory"]
check_prefix = OUTER["check_prefix"]
verify = OUTER["verify"]

SIBLINGS = (
    ("rational-center-geometry", "CenterGeometry.lean", 9, 17),
    ("rational-center-widths", "CenterWidths.lean", 6, 59),
    ("rational-center-integer", "CenterInteger.lean", 8, 26),
)


def parents():
    with patch.dict(UPPER, replay=cache(UPPER["replay"])):
        outer = OUTER["replay"]()
        upper = UPPER["replay"]()
        check_prefix(
            outer, 862, 797, 1155589,
            "a6aaa447a4fa59237d8418b74858a052a28679926186e111acaddd75f06f4803",
            93256, "fbb9c280a4535064c9b2b6d5a239bf57ae934e7c82ca176c0bf629cd50e8eb6e",
        )
        parts = [outer]
        for directory, name, reports, evaluations in SIBLINGS:
            driver = SHARP["load_driver"](directory, UPPER)
            suffix = SHARP["MINIMUM"]["checked_stage"](driver, name, *upper)
            check_inventory(suffix[0], reports, evaluations)
            parts.append(suffix)

    prefix = assemble(*parts)
    check_prefix(
        prefix, 885, 899, 1288018,
        "0f8eac107b0a5313f926ccbeeccff83f1bce100bd91452050fc002c3b085e6d8",
        96156, "65ce085e7c540b99db788e11a4ae0f094849d51374683bbaa831ec7564c99ccb",
    )
    return prefix


PRIVATE = ("center214_round",)
PUBLIC = ("center214D", "center214J", "center214_pre", "center214_face", "center214_flux",
          "center214_diff", "center214_error", "center214_large_gap")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(p, r, a, s, t, c, *, large=True, inside=True):
    a, s, t, c = map(Fraction, (a, s, t, c))
    m = max(map(abs, (a, s, t, c)))
    unit = m**2 / 2**214
    if not (p >= 214 and r > 0 and s < t and all(
            FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in (a, s, t, c))):
        raise ValueError("Invalid center comparison inputs.")
    rn = ROUNDING["Trace"](p).rn

    def face(x, y):
        f = FAMILY["flux"](x, y)
        pre = rn(x*x + y*y)/4 - rn(max(abs(x), abs(y)) * (y-x))/2
        g = ROUNDING["flux"](rn, x, y)
        if not (rn(pre) == g and 2*abs(pre-f) <= 3*unit and abs(g-f) <= 4*unit
                and abs(g) <= 2*m**2):
            raise ValueError("Unexpected flux rounding.")
        return f, pre, g

    def endpoint(b):
        fl, pl, gl = face(a, b)
        fr, pr, gr = face(b, c)
        delta = fr - fl
        d = rn(gr - gl)
        j = rn(r*d)
        if not (abs(d-delta) <= 12*unit and abs(d) <= 5*m**2
                and abs(j-r*delta) <= 18*r*unit):
            raise ValueError("Unexpected correction error.")
        return pl, pr, gl, gr, delta, d, j

    lo, hi = endpoint(s), endpoint(t)
    gap = 3*m*(t-s) - (hi[4]-lo[4])
    if ((gap >= 40*unit) != large or (3*r*m <= 1) != inside
            or (large and inside and hi[-1]-lo[-1] > t-s)):
        raise ValueError("Unexpected gap, box or correction order.")

    def row(values):
        return "[" + ", ".join(map(str, values)) + "]"

    return (
        f"let p := {p}\n  let r : ℚ := {r}\n  let a : ℚ := {a}\n"
        f"  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let M := max (max |s| |t|) (max |a| |c|)\n"
        "  let values := fun b : ℚ => [verdictFluxPre p a b, verdictFluxPre p b c,\n"
        "    evalRounded p a b Paper.localFlux, evalRounded p b c Paper.localFlux,\n"
        "    center214Delta a b c, center214D p a b c, center214J p r a b c]\n"
        "  let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)\n"
        f"  decide (values s = {row(lo)} ∧ values t = {row(hi)} ∧ L = {gap} ∧\n"
        f"    decide (40*(1/(2 : ℚ)^214)*M^2 ≤ L) = {str(large).lower()} ∧\n"
        f"    decide (r*M ≤ 1/3) = {str(inside).lower()} ∧\n"
        "    decide (center214J p r a t c - center214J p r a s c ≤ t-s) = "
        f"{str(hi[-1]-lo[-1] <= t-s).lower()})",
        "true",
    )


def controls():
    top = Fraction(10**32 - 1)
    q = Fraction(1, 2**106)
    for p in (214, 215, 219):
        # Adjacent offsets put the exact gap on opposite sides of the threshold.
        s = top - 1
        for k in (26, 27):
            yield control(p, 1/(3*top), k-s, s, top, -s, large=(k == 27))
        yield control(p, 1/(3*top), -top, -s, -q, top)
        yield control(p, Fraction(1, 10**40+1), top, -q, q, 1-top, large=False)
        yield control(p, Fraction(7, 3), -q, -top, 1, top, inside=False)
        yield control(p, Fraction(1, 18), 6, -3, 0, -2)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterBounds.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 18, 38768,
        "61e085dd8c633152b29ac077b6f53deb50fe9e025524f499cea26aa1f9fc04b8",
        907, "28f0745591f63c06e4852225b1380b844371a63be1d2baf639f7933b645dfeb4",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    result = assemble(parents(), stage())
    check_prefix(
        result, 894, 917, 1326786,
        "9a538c36e8b17b19945712c6926f210110802ad26e3859ba7d8864fcfd93c522",
        97063, "7d6081e1c8ebdcb4e1feddb61fb401d9ac6f7d547d8d94c1aabe70903e2f00af",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
