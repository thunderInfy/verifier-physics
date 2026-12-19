"""Replay the all-precision cover and check both tail witnesses with exact fractions."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
check_inventory = MINIMUM["check_inventory"]
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "outputTail",
        "outputTail_fields",
        "outputTail_guards",
        "outputTail_values",
        "outputTail_large",
        "outputTail_index_iff",
        "outputTail_checkOutput_iff",
        "outputList106",
        "outputList106_length",
        "outputList106_fields",
        "outputList106_iff",
        "outputList106_cover",
    )),
    {"NumSpec.Edge.outputTail_large"},
)


def controls():
    limit = 10**32 - 1
    gap = Fraction(limit + 1, 3*limit)
    height = Fraction(limit, 3*(limit - 1))
    third = Fraction(1, 3)
    bits = (105, 106, 107, 108, 264)
    tails = []
    for t, hits in ((1, [106, 108, 264]), (2, [105, 107, 108, 264])):
        y = Fraction(limit - t)
        x = y - 1
        r = 3 / (9*x + 1)
        u, v = (-x, x, -x), (-x, y, -x)
        fits = FAMILY["fits"]
        if not (r > 0 and fits(r, 33) and all(i <= j for i, j in zip(u, v, strict=True))
                and all(fits(z, 32) and r*abs(z) <= gap for z in u + v)):
            raise ValueError(f"Invalid fields or guards for tail {t}.")

        # Compute both interface fluxes for each triple before checking the closed forms.
        a, b = (FAMILY["update"](r, triple) for triple in (u, v))
        if not (a == x*(3*x + 1)/(9*x + 1) and a - b == 2/(9*x + 1)
                and 2**109 * (a - b) > 1):
            raise ValueError(f"Unexpected exact outputs for tail {t}.")
        yield (
            f"let w := outputTail {t}\n"
            f"  decide (w.lam = {r} ∧ w.u = (-{x}, {x}, -{x}) ∧ w.v = (-{x}, {y}, -{x}) ∧ "
            f"H Paper.localFlux w.lam w.u = {a} ∧ H Paper.localFlux w.lam w.v = {b})",
            "true",
        )
        indices = {p: (FAMILY["index"](p, a), FAMILY["index"](p, b)) for p in bits}
        if [p for p, (i, j) in indices.items() if j < i] != hits:
            raise ValueError(f"Unexpected rounded comparisons for tail {t}.")
        tails.append((r*y, indices))
        for p, (i, j) in indices.items():
            yield (
                f"let w := outputTail {t}\n"
                f"  decide (proposalIndex {p} (H Paper.localFlux w.lam w.u) = {i} ∧ "
                f"proposalIndex {p} (H Paper.localFlux w.lam w.v) = {j})",
                "true",
            )

    for c in (third, height, Fraction(1, 2)):
        arg = list(str(c).encode("ascii"))
        for p in bits:
            pair = []
            for bound, indices in tails:
                i, j = indices[p]
                pair.append(bound <= c and j < i)
            if any(pair) != (c > third):
                raise ValueError(f"Unexpected coverage at {p} bits for {c}.")
            yield (
                f"(unpackProposal {arg}).map fun c =>\n"
                f"  let hit := checkOutput {p} ⟨Paper.localFlux, c⟩\n"
                "  (hit (outputTail 1), hit (outputTail 2), outputList106.any hit)",
                f"some ({pair[0]}, {pair[1]}, {any(pair)})".lower(),
            )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = MINIMUM["replay"]()
    check_inventory(prefix[0], 601, 404)
    source = (HERE / "OutputAll.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 12, 27)
    module, transcript = MINIMUM["assemble"](prefix, suffix)
    check_inventory(module, 613, 431)
    return module, transcript


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
