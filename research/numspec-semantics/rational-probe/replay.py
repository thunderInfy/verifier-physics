"""Replay the minimum state count and the single physical check on raw proposals."""

from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
REFUTATION = runpy.run_path(str(HERE.parent / "rational-refutation/replay.py"))
FILES = REFUTATION["FILES"]
REPORTS = REFUTATION["DISTINGUISH"]["PRODUCER"]["standard"](f"NumSpec.Edge.{name}" for name in (
    "probeLevels",
    "CapturesLocal",
    "refutationWitness_check_iff",
    "probeLevels_captures",
    "probeLevels_card",
    "signedSpan_of_card_le_two",
    "local_safe_of_card_le_two",
    "CapturesLocal.three_le_card",
    "capturesLocal_isLeast",
    "no_finite_capture_local",
    "probeLevels_miss",
    "probeProposal",
    "probeProposal_eq_some",
    "probeProposal_true_iff",
    "probeProposal_false_iff",
    "probeProposal_none_iff",
))


def raw(arg, result):
    data = list(arg.encode("ascii"))
    return (f"decide (probeProposal {data} = {result})", "true")


NEAR = REFUTATION["NEAR"]
CASES = (
    raw("1/3", "some (1/3, false)"),
    raw("1/2", "some (1/2, true)"),
    raw("8/23", "some (8/23, true)"),
    raw(NEAR, f"some ({NEAR}, true)"),
    raw("01/2", "none"),
    raw(f"1/{10**32}", "none"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = REFUTATION["replay"]()
    source = (HERE / "Probe.lean").read_text(encoding="utf-8")
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, CASES)
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 441, 218)
    return module, expected + results


if __name__ == "__main__":
    REFUTATION["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
