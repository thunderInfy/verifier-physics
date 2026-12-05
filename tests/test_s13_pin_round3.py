"""s13.9: the dated PIN line for the round-3 artifacts (benchmark/ARTIFACT_PREREG.md, last bullet).

Checks that the line appears once, as the last line of the file up to it (only later dated lines, such as the s13
AMENDMENT and PIN 13.2 population, may follow); that the file before it is byte-identical to
benchmark/ARTIFACT_PREREG.md at the main commit the line names; that benchmark/stepmap/PIN_CANDIDATE.md at that
commit has the stated sha256; and that every file it lists has, at that commit, the sha256 listed. Everything is read
with `git show <commit>:<path>` (the commit is on main's history, checked by conftest.show_on_history), so later
edits to the working tree do not move it.
"""

import hashlib
import re
from pathlib import Path

from conftest import show_on_history

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "benchmark" / "ARTIFACT_PREREG.md"

MAINC = "32b192d"
CANDIDATE = "benchmark/stepmap/PIN_CANDIDATE.md"
CANDIDATE_SHA256 = "9a4778e5b0e3aee2cbaa4821ad83d51d36585b4a2bc75da1778801ca6196b509"
N_FILES = 53

PIN_START = (
    "- 2026-12-05 PIN 13.9 round-3 artifacts (after 13.5 run 2c, both languages, under bwrap and under the "
    "2026-12-04 floating-point amendment; before any population script, harvest or probe of a harvested map): "
    f"at main {MAINC}, {CANDIDATE} has sha256 {CANDIDATE_SHA256}, and each of its {N_FILES} listed files has the "
    "sha256 given there. "
)
# sha256 of the whole line as given in the brief (MAINC and N filled in), its newline included.
PIN_SHA256 = hashlib.sha256(
    (
        PIN_START
        + "13.5 run 2c result: STOP not fired. Python: false-accept 8/8, equivalent 4/4, read-back 90/90, "
        "non-equivalent mutants 82/82. Julia: 8/8, 4/4, 56/56, 52/52. Amendment rule 5 re-score: all 74 run-1 "
        "detections kept; minimum gap/bound ratio 6.9e13. Restarts disclosed: attempts 2a (command line) and 2b "
        "(Julia driver world-age bug, all UNKNOWN) were stopped with nothing scored and re-run as 2c with no probe, "
        "fixture or key change. Observed before harvest and NOT acted on: moose ssprk33 is layer-2 INCONCLUSIVE on "
        "y'=-y and on the rotation (spread 0.44 > 0.3; last ratio near the 1e3*eps floor); 13.4 is not amended, "
        "and the harvest reports INCONCLUSIVE counts. Stated limit: a constant computed with more than one double "
        "operation before the probe sees it is counted as one rounding, so its carried bound can be too small. "
        "This can produce a false CANDIDATE, never a false VERIFIED. Before any harvested CANDIDATE is reported as "
        "a defect, a person checks the provenance of its constants in the source and records the check. No "
        "BigFloat path: p >= 5 is reported as inconclusive in doubles (13.4).\n"
    ).encode("utf-8")
).hexdigest()

ROW = re.compile(r"\| (\S+) \| ([0-9a-f]{64}) \|")


def _data():
    """The file cut after the PIN line: later dated lines (the s13 AMENDMENT and PIN 13.2 population, checked by
    tests/test_s13_pin_population.py) may follow it, and these tests judge only what comes up to it."""
    data = PREREG.read_bytes()
    assert data.endswith(b"\n")
    lines = data.decode("utf-8").split("\n")[:-1]
    pin = [i for i, l in enumerate(lines) if l.startswith(PIN_START)]
    assert len(pin) == 1
    cut = "".join(l + "\n" for l in lines[: pin[0] + 1]).encode("utf-8")
    assert data.startswith(cut)
    return cut


def test_pin_line_once_and_last():
    data = _data()
    lines = data.decode("utf-8").split("\n")[:-1]
    assert sum(l.startswith(PIN_START) for l in lines) == 1
    assert lines[-1].startswith(PIN_START)
    assert hashlib.sha256((lines[-1] + "\n").encode("utf-8")).hexdigest() == PIN_SHA256
    headings = [l for l in lines if l.startswith("## ")]
    assert headings[-1].startswith("## 13. ")


def test_file_before_pin_is_mains():
    data = _data()
    before = data[: data.rindex(b"\n", 0, len(data) - 1) + 1]
    assert before == show_on_history(MAINC, "benchmark/ARTIFACT_PREREG.md")


def test_candidate_hash_at_mainc():
    assert hashlib.sha256(show_on_history(MAINC, CANDIDATE)).hexdigest() == CANDIDATE_SHA256


def test_every_listed_file_matches_at_mainc():
    text = show_on_history(MAINC, CANDIDATE).decode("utf-8")
    rows = [m.groups() for line in text.splitlines() if (m := ROW.fullmatch(line))]
    assert len(rows) == N_FILES
    assert len({p for p, _ in rows}) == N_FILES
    assert ("physverify/rk_round2.py", "fb337abe72b4b1aa5f4a9b5f4636d6ae34b7791f80b451a7de3b90b462321c6b") in rows
    # every 64-hex word in the list is in a counted row
    assert len(re.findall(r"\b[0-9a-f]{64}\b", text)) == N_FILES
    for path, digest in rows:
        assert hashlib.sha256(show_on_history(MAINC, path)).hexdigest() == digest, path
