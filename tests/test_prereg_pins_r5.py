"""Round 5 PIN R5 ADAPTER TOOLING line (benchmark/ARTIFACT_PREREG.md): every file it names must hash, on the working
tree, to the sha256 the line states. A later edit to a pinned file without a new dated line fails here."""
import hashlib
import re
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "- 2026-12-06 PIN R5 ADAPTER TOOLING"
ADAPTERS = "benchmark/adapters_r5/"
EXPECTED = [ADAPTERS + f for f in (
    "ADAPTER_WRITER_BRIEF.md", "REWRITE_BRIEF.md", "CONTRACT.md", "templates/adapter_template.py",
    "templates/adapter_template.jl", "make_adapter_inputs.py", "pack_output.py", "EXCLUDED_CANDIDATES.json",
    "SUBTREE_SIZES.json", "manifest_r5.py", "smoke.py", "smoke_run.py", "smoke_run.jl")] + [
    "benchmark/claims_r5/report_r5.py", "benchmark/stepmap/harvest.py", "physverify/schemes/checks.py",
    "physverify/__init__.py"]


def _line() -> str:
    lines = [ln for ln in prereg_index().lines() if ln.startswith(PREFIX)]
    assert len(lines) == 1
    return lines[0]


def _pins() -> dict:
    # '<file> sha256 <hex>' or '<file> sha256 <hex> (<note>)'; names under benchmark/ or physverify/ are repository
    # paths, the rest are relative to benchmark/adapters_r5/
    out = {}
    for name, h in re.findall(r"(\S+) sha256 ([0-9a-f]{64})", _line()):
        rel = name if name.startswith(("benchmark/", "physverify/")) else ADAPTERS + name
        assert rel not in out, rel
        out[rel] = h
    return out


def test_line_names_the_expected_files_and_a_main_commit():
    assert list(_pins()) == EXPECTED
    assert re.search(r"\. At main [0-9a-f]{7}: ADAPTER WRITER INPUTS", _line())
    assert "<" not in _line().split(". At main ", 1)[1]          # no unfilled placeholder


def test_line_comes_after_stage_a_inputs():
    # entry order (ARTIFACT_PREREG.md's dated lines, then benchmark/prereg/ by file name), so a line that lives in
    # either place is judged the same way
    texts = [t for _, t in prereg_index().entries()]
    stage_a = [i for i, t in enumerate(texts) if t.startswith("- STAGE A INPUTS (2026-12-06):")]
    pin = [i for i, t in enumerate(texts) if t.startswith(PREFIX)]
    assert len(stage_a) == 1 and len(pin) == 1 and stage_a[0] < pin[0]


DEVIATION = "- 2026-12-08 DEVIATION R5 REPORT ("
REPLACED = re.compile(r"(\S+) pinned by PIN R5 ADAPTER TOOLING at sha256 ([0-9a-f]{64}) is replaced by sha256 "
                      r"([0-9a-f]{64})")


def _replaced() -> dict:
    """{path: (old, new)} for the pins a later DEVIATION R5 REPORT entry replaces."""
    out = {}
    for ln in prereg_index().lines():
        if ln.startswith(DEVIATION):
            for rel, old, new in REPLACED.findall(ln):
                out[rel] = (old, new)
    return out


def test_pinned_files_match_tree():
    """Each named file hashes to the line's sha256, or, where a dated DEVIATION entry replaces that value (naming the
    old one), to the replacement."""
    rep = _replaced()
    assert set(rep) == {"benchmark/claims_r5/report_r5.py"}
    for rel, h in _pins().items():
        if rel in rep:
            assert rep[rel][0] == h, rel
            h = rep[rel][1]
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == h, rel
