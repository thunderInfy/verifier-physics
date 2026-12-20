"""Replay the exact compact center gap at the two exceptional steps."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-high-verdict/replay.py"))
CLASSIFICATION = PARENT["CLASSIFICATION"]
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("penSec_limits", "penSec_bound", "penSec_neighbor", "penSec_center")
PUBLIC = ("compactDyadic_penultimate_gap",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N, C = 2**106, 10**32, F(2, 5)
SMALL, GAP = F(5, 4), F(1, 2**219)


def constants(k, r, s, factor):
    slope = 1 - r*(5*s + SMALL)/2
    if not (CLASSIFICATION["compact"](r, 33) and r == F(k, 2**109)
            and s == C // r and F(N, 2) <= s and r*s <= C < r*(s+1)
            and slope == F(factor, 64*B) and slope/N >= F(1, 64*B*N) > GAP
            and B < N <= 2*B):
        raise ValueError(f"Unexpected box or slope at step {r}.")
    return (
        f"let r : ℚ := {k}/2^109\n  let s : ℚ := {s}\n"
        f"  decide (r = {r} ∧ 10^32/2 ≤ s ∧ r*s ≤ 2/5 ∧ 2/5 < r*(s+1) ∧\n"
        f"    1 - r*(5*s + 5/4)/2 = {factor}/(64*2^106) ∧\n"
        f"    (1/2^219 : ℚ) = {GAP} ∧ (1/2^219 : ℚ) < 1/(64*2^106*10^32) ∧\n"
        "    (2 : ℕ)^106 < 10^32 ∧ 10^32 ≤ (2 : ℕ)^107)",
        "true",
    )


def triple(w):
    return "(" + ", ".join(map(str, w)) + ")"


def comparison(r, u, v, small, failed=()):
    u, v = tuple(map(F, u)), tuple(map(F, v))
    if not all(CLASSIFICATION["compact"](x, 32) for x in u+v):
        raise ValueError("Expected compact dyadic states.")
    guards = {
        "step": r > 0,
        "lower": all(r*abs(x) <= C for x in u),
        "upper": all(r*abs(x) <= C for x in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
        "center": u[1] < v[1],
    }
    sides = tuple(abs(x) < SMALL for w in (u, v) for x in w[::2])
    if tuple(key for key, ok in guards.items() if not ok) != failed or sides != small:
        raise ValueError(f"Unexpected hypotheses at {u}, {v}.")
    delta = v[1] - u[1]
    gap = FAMILY["update"](r, v) - FAMILY["update"](r, u)
    if all(guards.values()) and any(sides):
        if not (delta >= F(1, B) and gap >= delta/(64*B) > GAP):
            raise ValueError(f"Unexpected exact gap at {u}, {v}.")
    flags = [*guards.values(), *sides, gap >= GAP]
    return (
        f"let r : ℚ := {r}\n  let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n"
        "  let compact := fun w : Triple ℚ => [w.1, w.2.1, w.2.2].all fun q =>\n"
        "    decide (q.num.natAbs < 10^32 ∧ q.den < 10^32 ∧ q.den = 2^q.den.log2)\n"
        "  let gap := H Paper.localFlux r v - H Paper.localFlux r u\n"
        f"  compact u && compact v && decide (v.2.1 - u.2.1 = {delta} ∧ gap = {gap}) &&\n"
        "  decide ([decide (0 < r), decide (inBox r (2/5) u), decide (inBox r (2/5) v),\n"
        "    decide (ordered u v), decide (u.2.1 < v.2.1),\n"
        "    decide (|u.1| < 5/4), decide (|u.2.2| < 5/4),\n"
        "    decide (|v.1| < 5/4), decide (|v.2.2| < 5/4),\n"
        f"    decide (1/2^219 ≤ gap)] = {str(flags).lower()})",
        "true",
    )


def controls():
    for k, s, factor in (
        (3, 86538280975580460475508272153668, 1),
        (5, 51922968585348276285304963292200, 71),
    ):
        r = F(k, 8*B)
        yield constants(k, r, s, factor)
        # The far neighbor just reaches the speed switch at the lower center.
        near = -SMALL + F(2, B)
        left = (True, False, True, False)
        rows = (
            ((near, s-1, 1-s), (near, s, 1-s), left, ()),
            ((0, F(N-2, B), -s), (0, F(N-1, B), -s), left, ()),
            ((near, s-1, -s), (2, s, 1-s), (True, False, False, False), ()),
            ((-2, s-1, -s), (near, s, 1-s), (False, False, True, False), ()),
            ((0, s, -s), (0, s+1, -s), left, ("upper",)),
            ((0, s-1, 1-s), (0, s, -s), left, ("order",)),
            ((0, s, -s), (0, s, -s), left, ("center",)),
            ((-SMALL, s-1, 1-s), (-SMALL, s, 1-s), (False,)*4, ()),
        )
        for u, v, small, failed in rows:
            # Move the small neighbor across the center, then negate and swap endpoints.
            ul, ur, vl, vr = small
            swapped = ("lower",) if failed == ("upper",) else failed
            for a, b, flags in ((u, v, small), (u[::-1], v[::-1], (ur, ul, vr, vl))):
                yield comparison(r, a, b, flags, failed)
                yield comparison(r, tuple(-x for x in b), tuple(-x for x in a),
                                 flags[2:] + flags[:2], swapped)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "PenultimateSecant.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 66, 69746,
        "3fc74157a5c3909563b6f57073582db4b1aa2d5ab338a254fa8550dd8869a29d",
        859, "a150de375a5c10c489310df849aaaa547ce665aaa7917c3098399d504234985f",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    result = assemble(prefix, stage())
    check_prefix(
        result, 1039, 1623, 2807129,
        "fb526378e64940e8fba57ef481939506a2481fa5a4b14a9f7bab140dfd9de7a1",
        115466, "14a9750e0a1e2121f1d68d7fb300ecd8c59c3822abf4fa396aaf5fa4aec2134a",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
