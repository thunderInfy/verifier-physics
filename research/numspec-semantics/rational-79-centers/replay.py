"""Replay the fixed-neighbor reductions at the two half-grid transitions."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-427-extension/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRIMARY"]["PRODUCER"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("centers79_" + name for name in (
    "limits", "change", "localize", "grid", "increment", "rows", "positive",
))
PUBLIC = ("compactDyadic_79_sign", "compactDyadic_79_centers")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

STEPS = (
    (7, F(74175669407640394693292804703145, 2), F(27, 14)),
    (9, F(57692187317053640317005514769113, 2), F(37, 18)),
)
ROWS = ((1, 1), (1, 2), (1, 3), (1, 4), (2, 2))
LIMIT, GAP = F(5, 4), F(1, 2**299)


def constants(k, T, D):
    r = F(k, 2**109)
    error = 2*10**32*GAP/r
    if not (5*T-2/r == D and D+error < F(21, 10) and
            10**32//4 < 99*T/100 < T-2 and 4 < T*T/10**62 and 2 < T/10**29):
        raise ValueError("Unexpected transition constants.")
    rows = tuple((m, j) for m in range(1, 4) for u in range(m) for j in range(m, 7)
                 if 2*(m+u)+j < 7)
    if rows != ROWS:
        raise ValueError("Unexpected integer deficits.")
    return (
        f"let step79 : ℚ := {k}/2^109\n  let T : ℚ := {T}\n"
        "  let D := 5*T - 2/step79\n  let E := 2*10^32/(step79*2^299)\n"
        f"  decide (D = {D} ∧ E = {error} ∧ D+E < 21/10 ∧\n"
        "    10^32/4 < 99*T/100 ∧ 99*T/100 < T-2 ∧ 4 < T*T/10^62 ∧ 2 < T/10^29)",
        "true",
    )


def comparison(k, T, D, m, u, j, x, *, flip=False, swap=False, failed=()):
    r, x = F(k, 2**109), F(x)
    s, t, y = T-F(m, 2), T-F(u, 2), F(j, 2)-T
    a, d = (y, x) if swap else (x, y)
    if flip:
        a, s, t, d = -d, -t, -s, -a
    xs = a, s, t, d
    out = [FAMILY["update"](r, (a, b, d)) for b in (s, t)]
    gap = out[1]-out[0]
    w = 2*gap/r
    tests = {
        "states": all(CLASSIFICATION["compact"](z, 32) for z in xs),
        "box": max(map(abs, xs)) <= T,
        "order": s < t,
        "small": min(map(abs, xs)) < LIMIT,
        "gap": gap <= GAP,
    }
    if tuple(name for name, ok in tests.items() if not ok) != failed:
        raise ValueError(f"Unexpected hypotheses for {xs} at step {k} with {tests}.")

    def g(b, z):
        return max(abs(b), abs(z))*(b-z)

    inc = [g(t, z)-g(s, z) for z in (a, d)]
    speeds = [max(abs(b), abs(y)) for b in (s, t)]
    if w != (t-s)*2/r - sum(inc):
        raise ValueError("Inconsistent normalized change.")
    if 0 <= u < m <= j and s*t > 0:
        if w != (t-s)*(m+u+F(j, 2)+x-D):
            raise ValueError("Unexpected center-controlled increment.")
    if not failed and not (
        (0 < s or t < 0) and (m, j) in ROWS and u == 0 and w >= F(-19, 20)
        and (t-s)*(5*T-F(21, 10)) < sum(inc)
    ):
        raise ValueError("Fixed-neighbor reduction failed.")
    flags = [*tests.values(), 0 < s, t < 0, abs(gap) <= GAP, w >= F(-19, 20)]
    return (
        f"let r79 : ℚ := {k}/2^109\n  let T : ℚ := {T}\n"
        f"  let a : ℚ := {a}\n  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let d : ℚ := {d}\n"
        f"  let y := {'a' if swap != flip else 'd'}\n"
        "  let update := fun b => H Paper.localFlux r79 (a,b,d)\n"
        "  let gap := update t - update s\n  let W := 2*gap/r79\n"
        "  let xs := [a,s,t,d]\n  let fits := xs.all fun z =>\n"
        "    decide (z.num.natAbs < 10^32 ∧ z.den < 10^32 ∧ z.den = 2^z.den.log2)\n"
        "  let flags := [fits, xs.all (fun z => decide (|z| ≤ T)), decide (s < t),\n"
        "    xs.any (fun z => decide (|z| < 5/4)), decide (gap ≤ 1/2^299),\n"
        "    decide (0 < s), decide (t < 0), decide (|gap| ≤ 1/2^299), decide (-19/20 ≤ W)]\n"
        f"  decide (flags = {str(flags).lower()} ∧ speed s y = {speeds[0]} ∧ speed t y = {speeds[1]} ∧\n"
        f"    threeG t a - threeG s a = {inc[0]} ∧ threeG t d - threeG s d = {inc[1]} ∧\n"
        f"    update s = {out[0]} ∧ update t = {out[1]} ∧ gap = {gap} ∧ W = {w})",
        "true",
    )


def controls():
    for step in STEPS:
        _, T, D = step
        yield constants(*step)
        for m, j in ROWS:
            for flip in (False, True):
                yield comparison(*step, m, 0, j, -F(9, 8), flip=flip, swap=j == 2)
            yield comparison(*step, m, 0, j, 1, failed=("gap",))

        # The algebraic tie is non-dyadic. Its adjacent dyadics straddle zero.
        tie = D-F(3, 2)
        lower = F(int(tie*2**105), 2**105)
        yield comparison(*step, 1, 0, 1, tie, failed=("states",))
        yield comparison(*step, 1, 0, 1, tie+F(1, 2**195), failed=("states",))
        yield comparison(*step, 1, 0, 1, lower, swap=True)
        yield comparison(*step, 1, 0, 1, lower+F(1, 2**105), failed=("gap",))

        # Outside, switching and tied speeds, then the first excluded deficits.
        for m, u, j in ((2, 0, 0), (2, 0, 1), (2, 1, 1), (1, 0, 5), (2, 0, 3), (2, 1, 2)):
            yield comparison(*step, m, u, j, -F(9, 8), failed=("gap",))
        yield comparison(*step, 2, 0, 1, -1, flip=True, failed=("gap",))
        yield comparison(*step, 4*T, 0, 1, 0, failed=("gap",))
        yield comparison(*step, 2*T, 0, 1, T, failed=("gap",))
        yield comparison(*step, 1, 0, 1, -LIMIT, failed=("small",))
        yield comparison(*step, 1, 0, 1, -2, failed=("small",))
        yield comparison(*step, 1, 0, -1, 0, failed=("box", "gap"))
        yield comparison(*step, 1, 1, 1, 0, failed=("order",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Centers79.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 66, 103458,
        "088c0aeecca11ddac64473608bb59da2e0c8ba152174ddf8c7dcbdc58fcfc106",
        1291, "82f0e33d7c8313cea5c79ba9270d2551cfdae728dcd27a195dc04ade525f0bdb",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1318, 2691, 4985343,
        "0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348",
        148392, "74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd",
    )
    suffix = stage()
    result = assemble(prefix, suffix)
    check_prefix(
        result, 1327, 2757, 5088801,
        "47f89e0e8ee22d1f3196e71db6324a0ac558006b5a78aa24d67712e4634fceb5",
        149683, "b503033240e16537b0459fa12ed95442a99791a898451ff2a17fdcc77f4f4e18",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Centers79.lean", *prefix) != suffix:
        raise ValueError("Inconsistent half-grid stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
