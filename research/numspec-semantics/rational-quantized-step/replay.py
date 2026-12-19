"""Replay the one-unit step obstruction and compare both orientations with exact fluxes."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
check_inventory = MINIMUM["check_inventory"]
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in (
        "quantized_step_drop_pos",
        "quantized_step_drop_neg",
        "quantized_step_integer",
        "quantized_step_gap",
        "quantized_step",
        "quantized_step_106",
    )),
    {"NumSpec.Edge.quantized_step_integer", "NumSpec.Edge.quantized_step_gap"},
)


def controls():
    limit = Fraction(10**32 - 1)
    height = limit / (3 * (limit - 1))
    flux, update, index = FAMILY["flux"], FAMILY["update"], FAMILY["index"]
    triple = MINIMUM["DROP"]["triple_term"]
    for t, hit in ((0, 105), (1, 106), (2, 105)):
        y = limit - t
        x = y - 1
        r = 1/(3*x) if t == 0 else 3/(9*x + 1)
        if not (0 < r*limit <= Fraction(41, 100) and FAMILY["fits"](r, 33)
                and 0 < x < y <= limit and r*y <= height):
            raise ValueError(f"Invalid step guards at offset {t}.")
        for u, v in (((-x, x, -x), (-x, y, -x)), ((x, -y, x), (x, -x, x))):
            if not (all(FAMILY["fits"](z, 32) for z in u + v)
                    and all(a <= b for a, b in zip(u, v, strict=True))):
                raise ValueError(f"Invalid ordered states at offset {t}.")
            a, b = update(r, u), update(r, v)
            scaled = 2**108 * (a - b)
            if a - b != r*(3*x+1) - 1 or not (scaled > 1 if t == 0 else 0 < scaled < 1):
                raise ValueError(f"Unexpected exact drop at offset {t}.")
            comparisons = [
                f"eval ({left} : ℚ) ({right}) Paper.localFlux = {flux(left, right)}"
                for w in (u, v) for left, right in zip(w[:2], w[1:], strict=True)
            ]
            for p in (105, 106):
                i, j = index(p, a), index(p, b)
                if i - j != int(p == hit):
                    raise ValueError(f"Unexpected comparison at offset {t} and precision {p}.")
                comparisons.append(f"proposalIndex {p} a = {i} ∧ proposalIndex {p} b = {j}")
            yield (
                f"let r : ℚ := {r}\n"
                f"  let u : Triple ℚ := {triple(u)}\n"
                f"  let v : Triple ℚ := {triple(v)}\n"
                f"  let a := H Paper.localFlux r u\n"
                f"  let b := H Paper.localFlux r v\n"
                f"  decide (check ⟨Paper.localFlux, heightProposal⟩ ⟨r, u, v⟩ = true ∧ "
                f"a = {a} ∧ b = {b} ∧ 2^108*(a-b) {'>' if t == 0 else '<'} 1 ∧ "
                + " ∧ ".join(comparisons) + ")",
                "true",
            )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = MINIMUM["replay"]()
    check_inventory(prefix[0], 601, 404)
    if len(prefix[1]) != 62173:
        raise ValueError("Unexpected minimum transcript length.")
    source = (HERE / "QuantizedStep.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 6, 6)
    module, expected = MINIMUM["assemble"](prefix, suffix)
    check_inventory(module, 607, 410)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
