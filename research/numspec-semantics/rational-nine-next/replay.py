"""Replay the step-nine verdict proof and rational diagnostics."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
EXTENSION = PARENT["EXTENSION"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("NumSpec.Edge.nineNext" + name for name in ("Diff", "High", "Gap", "Drop"))
REPORTS = EXTENSION["PRIMARY"]["PRODUCER"]["standard"](
    PRIVATE + ("NumSpec.Edge.compactDyadic_next_nine_verdict",), PRIVATE,
)

B, U, Q = 2**106, F(1, 2**109), F(1, 2**323)
R, T = 9*U, F(28846093658526820158502757384557)
AT, CELL, CAP = PARENT["E"]+6*U, F(1, 2**215), F(801, 2000)


def samples():
    for k, x, gap in (
        (2, -18028808536579262599064223365351, -85),
        (4, -99158446951185944294853228509410, 365),
    ):
        far = F(k, 2)-T
        u, v = (F(x, B), T-1, far), (F(x+5, B), T, far)
        for p in (427, 428, 429):
            yield p, u, v, gap, (0, 0)

    # Both final subtractions move up one unit on the correction grid.
    top, y = T-F(1, 2), F(1, B)
    u, v = (T-1, T-1, y), (top, top, y)
    gap = (FAMILY["update"](R, v)-FAMILY["update"](R, u))/Q
    if gap.denominator != 1 or gap*Q <= F(3, 8):
        raise ValueError("Expected a separated ordinary pair.")
    yield 427, u, v, gap, (1, 1)


def pair(index, p, u, v, gap, shifts, flip):
    if flip:
        u, v = EXTENSION["reflect"](v), EXTENSION["reflect"](u)
        shifts = -shifts[1], -shifts[0]
    if not (all(CLASSIFICATION["compact"](x, 32) for x in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True)) and u[1] < v[1]):
        raise ValueError("Expected ordered compact triples with increasing centers.")

    # The parent family checks the Fraction flux and every rounded operation.
    endpoint = PARENT["PRIMARY"]["endpoint"]
    lo, a = endpoint(p, u, shifts[0])
    hi, b = endpoint(p, v, shifts[1])
    if not (hi-lo == gap*Q and b-a == gap*Q):
        raise ValueError("Unexpected signed gap.")

    w = f"nineNextWitness{index}"
    f = "Paper.localFlux"
    r = f"{w}.lam"
    fields = ", ".join(f"{w}.{z}.{slot}" for z in ("u", "v") for slot in ("1", "2.1", "2.2"))
    tests = [
        f"{r}.num.natAbs < 10^33 ∧ {r}.den < 10^33 ∧ {r}.den = 2^{r}.den.log2",
        f"[{fields}].all (fun x => decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ "
        "x.den = 2^x.den.log2)) = true",
        f"{r} * {T} = first428E + 6/2^109",
        f"first428E + 6/2^109 = {AT}",
        f"0 < {r} ∧ ordered {w}.u {w}.v ∧ {w}.u.2.1 < {w}.v.2.1",
        f"H {f} {r} {w}.u = {lo}",
        f"H {f} {r} {w}.v = {hi}",
        f"HRounded {p} {f} {r} {w}.u = {a}",
        f"HRounded {p} {f} {r} {w}.v = {b}",
        f"(H {f} {r} {w}.v - H {f} {r} {w}.u)*2^323 = {gap}",
        f"(HRounded {p} {f} {r} {w}.v - HRounded {p} {f} {r} {w}.u)*2^323 = {gap}",
    ]
    for c in (AT-CELL, AT, CAP):
        boxes = tuple(R*max(map(abs, z)) <= c for z in (u, v))
        expected = (not flip, flip) if c < AT and shifts == (0, 0) else (True, True)
        if boxes != expected:
            raise ValueError("Unexpected step-nine admission.")
        hit, rounded = all(boxes) and hi < lo, all(boxes) and b < a
        if hit != (c >= AT and gap < 0) or rounded != hit:
            raise ValueError("Unexpected step-nine verdict.")
        tests.extend((
            f"decide (inBox {r} ({c}) {w}.u) = {str(boxes[0]).lower()}",
            f"decide (inBox {r} ({c}) {w}.v) = {str(boxes[1]).lower()}",
            f"check ⟨{f},{c}⟩ {w} = {str(hit).lower()}",
            f"checkRounded {p} ⟨{f},{c}⟩ {w} = {str(rounded).lower()}",
        ))
    triple = EXTENSION["triple"]
    return (
        f"let {w} : Witness := ⟨9/2^109,{triple(u)},{triple(v)}⟩\n"
        "  decide (" + " ∧\n    ".join(tests) + ")",
        "true",
    )


def controls():
    if not (CLASSIFICATION["compact"](R, 33) and R*T == AT < CAP < F(13, 32)):
        raise ValueError("Unexpected product or guard.")
    for i, sample in enumerate(samples()):
        for flip in (False, True):
            yield pair(2*i+int(flip), *sample, flip)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "NineNext.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 14, 67321,
        "e5f45ddc7bf132a297bb91f38f43405e41da6f3d1022b1f4a4773549c00f3256",
        595, "286e2816b6e1fcb975f9f688a62390c40e0ca58a3b3c348d421ce1411ed75f95",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1491, 3507, 6950966,
        "f5f5bfc3851c076a9d1b5a2a7c4b9899ae819ab84f46c01cea2b081d27859732",
        171890, "a761ed0fcfd57fcad50829854fdfbb7c081426a0bcf9f087a5f862bd58c30eb5",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "NineNext.lean", *parent) != suffix:
        raise ValueError("Inconsistent step-nine verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
