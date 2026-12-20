"""Replay compact verdict agreement through two fifths and the cutoff near one half."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PRIMARY = run_path(str(HERE.parent / "rational-half-verdict/replay.py"))
PARENT = PRIMARY["PRIMARY"]
FAMILY = PRIMARY["FAMILY"]
ROUNDING = PRIMARY["ROUNDING"]
CLASSIFICATION = PRIMARY["CLASSIFICATION"]
PRODUCER = PRIMARY["PRODUCER"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]

PRIVATE = ("penultimateVerdict_drop",)
PUBLIC = (
    "compactDyadic_penultimate_verdict", "compactDyadic_penultimate_mem",
    "compactDyadic_penultimate_bracket", "compactDyadic_penultimate_guard_order",
    "compactDyadic_penultimate_miss", "compactDyadic_penultimate_cutoff_iff",
)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1106, 1984, 3583509,
        "c311d3e325a44890b92a57d049393842b5787c21f72794b00a5b31c92284f1be",
        123415, "2670ee4d11af7a336937ef39d8d0753ff97dee76e66715d6d343f60f965c27d6",
    )
    prefix = primary[0][:2737383], primary[1][:114607]
    check_prefix(
        prefix, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    cached = dict(PARENT, replay=lambda: prefix)

    def sibling(directory, name):
        driver = PRIMARY["PARENT"]["SHARP"]["load_driver"](directory, cached)
        if driver["PARENT"] is not cached:
            raise ValueError(f"Unexpected parent for {directory}.")
        return checked_stage(driver, name, *prefix)

    secant = sibling("rational-penultimate-secant", "PenultimateSecant.lean")
    check_prefix(
        secant, 5, 66, 69746,
        "3fc74157a5c3909563b6f57073582db4b1aa2d5ab338a254fa8550dd8869a29d",
        859, "a150de375a5c10c489310df849aaaa547ce665aaa7917c3098399d504234985f",
    )
    arithmetic = sibling("rational-penultimate-arithmetic", "PenultimateArithmetic.lean")
    check_prefix(
        arithmetic, 14, 18, 44813,
        "81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab",
        1661, "793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438",
    )
    joint = assemble(primary, secant, arithmetic)
    check_prefix(
        joint, 1125, 2068, 3698068,
        "18501f904ee378f17c4b9681818870183440a4172f65f2f1e33805dabca1415e",
        125935, "29310fff2d9980c0261b10c3a997bb2454f8f8537f24700bc2ff3954e28a5afe",
    )
    return joint


B, GRID, C = 2**106, F(1, 2**109), F(2, 5)
UNIT = F(1, 2**323)


def control(r, u, v, *, p=428, c=C, failed=(), errors=(0, 0), drop=False, macro=False):
    u, v = (tuple(map(F, z)) for z in (u, v))
    compact = CLASSIFICATION["compact"]
    if not compact(r, 33) or not all(compact(x, 32) for x in u+v):
        raise ValueError("Expected compact dyadics.")
    guards = {
        "step": r > 0,
        "lower": all(r*abs(x) <= c for x in u),
        "upper": all(r*abs(x) <= c for x in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
    }
    if tuple(key for key, value in guards.items() if not value) != failed:
        raise ValueError("Unexpected guards.")
    h, k = (FAMILY["update"](r, z) for z in (u, v))
    rn = ROUNDING["Trace"](p).rn
    a, b = (ROUNDING["update"](rn, r, z)[-1] for z in (u, v))
    valid = all(guards.values())
    verdicts = valid and h > k, valid and a > b
    if macro:
        witness = "macroMissOne"
        count = {427: 4, 428: 0, 429: 1}[p]
        if (h-k, a-b) != (UNIT, count*UNIT) or verdicts != (valid, valid and p != 428):
            raise ValueError(f"Unexpected macro gap or verdicts at {p} bits.")
    else:
        def triple(z):
            return "(" + ", ".join(map(str, z)) + ")"

        witness = f"⟨{r}, {triple(u)}, {triple(v)}⟩"
        if (h-a, k-b) != tuple(t*UNIT for t in errors) or (h > k, a > b) != (drop, drop):
            raise ValueError(f"Unexpected errors or drops for {u}, {v}.")
        if any(errors) and u[1] < v[1] and not k-h >= F(1, 2**219) > F(2, 2**300):
            raise ValueError("Expected separation beyond the combined error bound.")

    return (
        f"let w : Witness := {witness}\n  let g : Claim := ⟨Paper.localFlux, {c}⟩\n"
        f"  let p := {p}\n  let exact := H g.flux w.lam\n"
        "  let approx := HRounded p g.flux w.lam\n"
        "  let guards := (decide (0 < w.lam), decide (inBox w.lam g.bound w.u),\n"
        "    decide (inBox w.lam g.bound w.v), decide (ordered w.u w.v))\n"
        f"  decide (guards = {str(tuple(guards.values())).lower()} ∧\n"
        f"    exact w.u = {h} ∧ exact w.v = {k} ∧ exact w.u - exact w.v = {h-k} ∧\n"
        f"    approx w.u = {a} ∧ approx w.v = {b} ∧ approx w.u - approx w.v = {a-b} ∧\n"
        f"    (check g w, checkRounded p g w) = {str(verdicts).lower()})",
        "true",
    )


def controls():
    x = F(10**32-1, B)
    for k, error in ((3, 1), (5, -1)):
        r = k*GRID
        s = C // r
        u, v = (s, s-1, x), (s, s, 2)
        yield control(r, u, v, errors=(error, 0))
        # Reflect the stencil and exchange endpoints to move the loss to the left.
        yield control(r, (-2, -s, -s), (-x, 1-s, -s), errors=(0, -error))
        yield control(r, (s, s, x), v, errors=(error, 0))
        yield control(r, (1-s, s-1, 1-s), (1-s, s, 1-s), drop=True)

    m = 10**32-1
    for k in (1, 2):
        yield control(k*GRID, (1-m, m-1, 1-m), (1-m, m, 1-m))
    zero = (0, 0, 0)
    yield control(-GRID, (-1, 0, 0), (1, 0, 0), failed=("step",), drop=True)
    yield control(4*GRID, (0, 1, 0), zero, failed=("order",), drop=True)
    yield control(F(1), (0, -2, 0), zero, failed=("lower",), drop=True)
    yield control(F(1), zero, (0, 2, 0), failed=("upper",), drop=True)

    _, r, u, v, bound, *_ = next(row for row in PRIMARY["examples"]() if row[0] == "macroMissOne")
    if not C < PRIMARY["A"] < bound < PRIMARY["G"] < F(1, 2):
        raise ValueError("Unexpected guard order.")
    for p in (427, 428, 429):
        yield control(r, u, v, p=p, c=bound, macro=True)
        yield control(r, u, v, p=p, c=bound-GRID, macro=True, failed=("upper",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "PenultimateVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 20, 34678,
        "6eee71e04e7bc57b0049936f762f1f8107cd1b219d2f085ace0fc50fd97623a6",
        864, "c2079873fa9acb7c0649fcaae2f4885df7078330d2961462c1f0f3b0aaa0ee46",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "PenultimateVerdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent penultimate verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
