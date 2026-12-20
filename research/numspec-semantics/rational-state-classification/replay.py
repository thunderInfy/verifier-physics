"""Replay the uniform precision classification for compact dyadic states."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
SHARP = VERDICT["SHARP"]
FAMILY = VERDICT["FAMILY"]
ROUNDING = VERDICT["ROUNDING"]
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]

PUBLIC = (
    "compactDyadic_states_verdict_214",
    "compactDyadic_states_exists_precision_iff",
    "compactDyadic_states_classification",
    "compactDyadic_verdict_to_limit_iff",
)
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)

N = 10**32
C = F(N, 3*N - 2)
QUARTER, THIRD = F(1, 4), F(1, 3)
ABOVE = C + F(1, 10**200)


def compact(x, digits):
    return FAMILY["fits"](x, digits) and x.denominator.bit_count() == 1


def control(p, c, r, u, v, orders, failed=()):
    u, v = (tuple(map(F, z)) for z in (u, v))
    if not all(compact(x, 32) for x in u+v):
        raise ValueError("Expected compact dyadic states.")
    guards = {
        "step": r > 0,
        "lower": all(r*abs(x) <= c for x in u),
        "upper": all(r*abs(x) <= c for x in v),
        "order": all(x <= y for x, y in zip(u, v, strict=True)),
    }
    if tuple(k for k, ok in guards.items() if not ok) != failed:
        raise ValueError("Unexpected guard failure.")

    rn = ROUNDING["Trace"](p).rn
    h, k = (FAMILY["update"](r, z) for z in (u, v))
    a, b = (ROUNDING["update"](rn, r, z)[-1] for z in (u, v))
    if ((h > k) - (h < k), (a > b) - (a < b)) != orders:
        raise ValueError(f"Unexpected exact or rounded order at {p} bits.")
    valid = all(guards.values())
    verdicts = valid and k < h, valid and b < a

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    return (
        f"let p := {p}\n  let c : ℚ := {c}\n"
        f"  let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        "  let g : Claim := ⟨Paper.localFlux,c⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let guards := (decide (0 < r), decide (inBox r c u), decide (inBox r c v),\n"
        "    decide (ordered u v))\n"
        f"  decide (guards = {str(tuple(guards.values())).lower()} ∧ r.den = {r.denominator}) &&\n"
        f"  decide (H g.flux r u = {h} ∧ H g.flux r v = {k}) &&\n"
        f"  decide (HRounded p g.flux r u = {a} ∧ HRounded p g.flux r v = {b}) &&\n"
        f"  decide ((check g w, checkRounded p g w) = {str(verdicts).lower()})",
        "true",
    )


def controls():
    # Compare the same equal-center witness at 213 and 214 bits.
    x = F(9*2**103 - 1)
    for p in (1, 213, 214):
        if p == 1:
            r, u, v = QUARTER, (-1, 1, F(1, 2)), (-F(1, 2), 1, F(1, 2))
        else:
            r, u, v = F(1, 2**109), (-x, x, 3), (1-x, x, 3)
        if not compact(r, 33):
            raise ValueError("Expected a compact dyadic step.")
        for c in (QUARTER, THIRD, C, ABOVE):
            yield control(p, c, r, u, v, (-1, 1 if p < 214 else 0))

    # Match the maximum box product to the bound, including both sides of C.
    s, t = F(N-1, 2), F(N, 2)
    u, v = (-s, s, -s), (-s, t, -s)
    if (ABOVE/t).denominator < 10**33 or (ABOVE/t).denominator.bit_count() == 1:
        raise ValueError("Expected a large nondyadic denominator for the missed drop.")
    for p in (214, 512):
        for c in (QUARTER - F(1, 1024), QUARTER, THIRD, (THIRD+C)/2):
            yield control(p, c, c/t, u, v, (-1, -1))
        yield control(p, C, C/t, u, v, (0, 0))
        yield control(p, ABOVE, ABOVE/t, u, v, (1, 0))
        yield control(p, F(1, 2), F(1, 2)/t, u, v, (1, 1))

    # Isolate each failed guard, including strict drops in both updates.
    yield control(214, C, F(0), u, v, (-1, -1), ("step",))
    yield control(214, C, F(-1), (-1, 0, 0), (1, 0, 0), (1, 1), ("step",))
    yield control(214, C, QUARTER, (0, 1, 0), (0, 0, 0), (1, 1), ("order",))
    yield control(214, C, F(1), (0, -2, 0), (0, 0, 0), (1, 1), ("lower",))
    yield control(214, C, F(1), (0, 0, 0), (0, 2, 0), (1, 1), ("upper",))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StateClassification.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 4, 31, 40882,
        "a021a4ab6d54aae90c838cf83c50f70e05aff94f21c95167b55766e99a9ebe39",
        597, "ef0af19fbcdd058a2ca8766ad830706588350c552c4caddc1dc2372a042bad7e",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = VERDICT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    cached = dict(VERDICT, replay=lambda: prefix)

    def load(directory, key):
        driver = SHARP["load_driver"](directory, cached)
        if driver[key] is not cached:
            raise ValueError(f"Unexpected verdict dependency for {directory}.")
        return driver

    # The strip includes four intermediate stages before its own suffix.
    strip = load("rational-strip-upper", "VERDICT")["replay"]()
    if not all(stream.startswith(head) for stream, head in zip(strip, prefix, strict=True)):
        raise ValueError("Strip source or transcript lost the verdict prefix.")
    check_prefix(
        strip, 947, 1269, 2209068,
        "dcaab791e306cf3a2025e491043aa820fb8bd91cf14ac409b34602dc8d904591",
        104229, "d186b85f9159cd8721e4e4bdb7604e47add05e1e73dce691dc33c01688a3d4a6",
    )
    checked = SHARP["MINIMUM"]["checked_stage"]
    limit = checked(load("rational-state-limit", "PARENT"), "StateLimit.lean", *prefix)
    miss = checked(load("rational-state-miss", "VERDICT"), "StateMiss.lean", *prefix)
    check_prefix(
        assemble(prefix, limit, miss), 939, 1078, 1750140,
        "b2af1737f74c749b306951700667d04b6a79d28f4376bd307f7ebe31bcbb3cec",
        102552, "617d7494bf4fa9a1b794ebed07859b8cb50c61e9de4192e2699eee2ed58a9c63",
    )
    parent = assemble(strip, limit, miss)
    check_prefix(
        parent, 964, 1295, 2277983,
        "96ece705deb7c73f867b5e2a76b92b53fa42cbef92fd83ec931ebce0620c524c",
        106142, "4675b2dfec9a1d0d5757b1c4923bb4d7308f9b4c30b2eeef5b16b02a8ae2e364",
    )
    result = assemble(parent, stage())
    check_prefix(
        result, 968, 1326, 2318865,
        "8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603",
        106739, "a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
