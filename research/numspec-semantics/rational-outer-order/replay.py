"""Replay equal-center order and the least starting precision for verdict agreement."""

from fractions import Fraction
from functools import cache
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
SHARP = UPPER["SHARP"]
FAMILY = UPPER["FAMILY"]
ROUNDING = UPPER["ROUNDING"]
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
load_driver = SHARP["load_driver"]
checked_stage = SHARP["MINIMUM"]["checked_stage"]

SIBLINGS = (
    ("rational-flux-grid", "FluxGrid.lean", 9, 21),
    ("rational-flux-order", "FluxOrder.lean", 9, 31),
    ("rational-round-binade", "RoundBinade.lean", 5, 16),
)
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "compactDyadic_flux_order", "compactDyadic_outer_mono", "exact_outer_mono",
    "compactDyadic_outer_verdict", "compactDyadic_outer_cutoff_iff",
))


def check_prefix(pair, reports, evaluations, size, source_hash, length, stdout_hash):
    source, expected = pair
    check_inventory(source, reports, evaluations)
    if len(source) != size or sha256(source).hexdigest() != source_hash:
        raise ValueError(f"Unexpected source at {reports} reports.")
    if len(expected) != length or sha256(expected).hexdigest() != stdout_hash:
        raise ValueError(f"Unexpected transcript at {reports} reports.")


def parents():
    # Run upper inside the cache so a caller can reuse both upper and sharp.
    with patch.dict(SHARP, replay=cache(SHARP["replay"])):
        upper = UPPER["replay"]()
        check_prefix(
            upper, 803, 649, 940904,
            "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c",
            85885, "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c",
        )
        sharp = SHARP["replay"]()
        compact = load_driver("rational-compact-reversal", SHARP)
        with patch.dict(compact, replay=cache(compact["replay"])):
            lower = checked_stage(compact, "CompactReversal.lean", *sharp)
            check_inventory(lower[0], 22, 43)
            outer = load_driver("rational-outer-reversal", compact)
            reversal = checked_stage(outer, "OuterReversal.lean", *compact["replay"]())
            check_inventory(reversal[0], 9, 20)

    joined = assemble(upper, lower, reversal)
    check_prefix(
        joined, 834, 712, 1035248,
        "223870f7258b084eaf10f71b7cc914588723fdd6440e178dfbefbe79d5e165cc",
        90072, "dc6ea5382e4d9beab5b7bd5936c48675c6fc23683a866d50180bf4acaff76857",
    )
    cached = dict(UPPER, replay=lambda: upper)
    parts = [joined]
    for directory, name, reports, evaluations in SIBLINGS:
        suffix = checked_stage(load_driver(directory, cached), name, *upper)
        check_inventory(suffix[0], reports, evaluations)
        parts.append(suffix)
    prefix = assemble(*parts)
    check_prefix(
        prefix, 857, 780, 1129843,
        "c680c8d0a74b55b7da51d4ce6ebfb6b3eaef409b5933ed7b39516c4665a5a9fd",
        92675, "9903383b9bd03584f3fc9a8d9e33a1d49c8edcd453de2574695427319d1fdb17",
    )
    return prefix


def control(p, step, u, v, *, inside, gap=None):
    if not (step > 0 and u[1] == v[1] and all(x <= y for x, y in zip(u, v, strict=True))
            and all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in u+v)):
        raise ValueError("Expected ordered compact dyadic states with equal centers.")
    rn = ROUNDING["Trace"](p).rn
    h, k = (FAMILY["update"](step, t) for t in (u, v))
    g, j = (ROUNDING["update"](rn, step, t)[-1] for t in (u, v))
    if not (h <= k and (h == k) == (u == v) and (g > j) == (p == 213)
            and (gap is None or j-g == gap)):
        raise ValueError(f"Unexpected update order at {p} bits for {u} and {v}.")
    checks = []
    for bound in (Fraction(19, 64), Fraction(1, 3), Fraction(3, 8)):
        box = all(step*abs(x) <= bound for x in u+v)
        if box != inside:
            raise ValueError(f"Unexpected box at {bound}.")
        checks.append((box, box and k < h, box and j < g))

    def triple(t):
        return "(" + ", ".join(map(str, t)) + ")"

    return (
        f"let w : Witness := ⟨{step}, {triple(u)}, {triple(v)}⟩\n"
        "  let h := H Paper.localFlux w.lam\n"
        f"  let g := HRounded {p} Paper.localFlux w.lam\n"
        "  let bounds : List ℚ := [19/64, 1/3, 3/8]\n"
        "  let checks := bounds.map fun c =>\n"
        "    let claim : Claim := ⟨Paper.localFlux, c⟩\n"
        "    (decide (inBox w.lam c w.u ∧ inBox w.lam c w.v),\n"
        f"      check claim w, checkRounded {p} claim w)\n"
        "  decide (0 < w.lam ∧ ordered w.u w.v ∧ w.u.2.1 = w.v.2.1 ∧\n"
        f"    h w.u = {h} ∧ h w.v = {k} ∧ h w.u ≤ h w.v ∧\n"
        f"    g w.u = {g} ∧ g w.v = {j} ∧ decide (g w.u ≤ g w.v) = {str(g <= j).lower()} ∧\n"
        f"    checks = {str(checks).lower()})",
        "true",
    )


def controls():
    one = Fraction(1)
    q = one/2**106
    s = Fraction(19*2**102 - 1)
    u, v = (-s, s, one), (1-s, s, one)

    def reflect(t):
        return tuple(-x for x in reversed(t))

    for p, gap in ((213, -q/2), (214, 0), (215, 0), (216, q/16)):
        yield control(p, q/4, u, v, inside=True, gap=gap)
        yield control(p, q/4, reflect(v), reflect(u), inside=True, gap=gap)

    top = Fraction(10**32 - 1)
    equal = (-q, -one, q)
    for p in (214, 215, 219):
        yield control(p, one/5, equal, equal, inside=True)
        yield control(p, 7*one/3, (-top, q, -q), (one, q, top), inside=False)
        yield control(p, one/(10**40+1), (-one, -top, -q), (q, -top, one), inside=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "OuterOrder.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 5, 17)
    return suffix


def replay() -> tuple[bytes, bytes]:
    module, expected = assemble(parents(), stage())
    check_inventory(module, 862, 797)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
