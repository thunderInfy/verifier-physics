"""s13: the 2026-12-05 AMENDMENT (strata and contract rule) and the PIN 13.2 round-3 population line
(benchmark/ARTIFACT_PREREG.md, the last two bullets).

Checks that both lines appear once, as consecutive lines, AMENDMENT first (only later dated lines, such as AMENDMENT C,
may follow them); that the AMENDMENT is the text
of the brief (sha256); that the file before them is byte-identical to the file at the parent of the commit that added
them, and to main's file at MAINC; that benchmark/stepmap/PIN_POPULATION.md and every file it lists have, at MAINC,
the stated sha256; and that the two sampler files have the stated sha256 at the commit that adds them, which is the
parent of the commit that added the two lines.

The sampler commit and the line commit are work-branch commits whose ids change when the branch is rebased, so they
are found from the history (git log), never written down. Everything is read with `git show`, so later edits to the
working tree do not move it.
"""

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

from conftest import show_on_history

ROOT = Path(__file__).resolve().parents[1]
PREREG_REL = "benchmark/ARTIFACT_PREREG.md"
PREREG = ROOT / PREREG_REL

MAINC = "8dd36f4"
PIN_POP = "benchmark/stepmap/PIN_POPULATION.md"
PIN_POP_SHA256 = "64196e02effa8a8a89416f900b2fc4c47e828605e92d4275ac5a5f3518310437"
N_FILES = 5
SAMPLER = "benchmark/stepmap/sample_delegate.py"
SAMPLER_SHA256 = "ca5767fe7f605283def8ba3d10e170246bc7346d821840e2b3496e3c1e1e308e"
SAMPLE = "benchmark/stepmap/delegate_sample.json"
SAMPLE_SHA256 = "ac1372983f5e5a6eb6a1920f348bb8f4b4e0346b729aada08bcefe7267dd6a75"

A_START = (
    "- 2026-12-05 AMENDMENT (decided after seeing the s13.2 population counts in population.json and before any "
    "probe, layer 1 or layer 2 run on a listed map): "
)
# sha256 of line A as given in the brief, its newline included.
A_SHA256 = "057fd3c8fbb47e4c46cb242b8191de06ac8cc15971473b43c75bffe6094d04f1"

B_START = (
    "- 2026-12-05 PIN 13.2 round-3 population (after PIN 13.9 and the AMENDMENT above; before any harvest, any probe "
    "of a harvested map or any harvested result): "
)
B = (
    B_START + f"at main {MAINC}, {PIN_POP} has sha256 {PIN_POP_SHA256}, and each of its {N_FILES} listed files has "
    f"the sha256 given there; {SAMPLER} has sha256 {SAMPLER_SHA256} and {SAMPLE} has sha256 {SAMPLE_SHA256} (hashes "
    f"at the commit that adds them, made after main {MAINC}; it is the parent of the commit adding this line). "
    "Population: 3528 candidates, 1365 in scope (Python 566, Julia 799), exclusions compiled language: 2079; needs "
    "network or GPU: 38; API cannot take a user f: 17; arithmetic in a compiled extension: 29; source does not "
    "parse: 0. The population script had two development runs, disclosed in PIN_POPULATION.md. The F-delegate route "
    "was added after dev run 1 because it had missed Trixi's PERK and 3Sstar steppers; the name, RHS and contract "
    "patterns did not change after any run. The generated population.md wrongly calls the 190 unread files 'too "
    "large'; they are symlinks (erratum disclosed in PIN_POPULATION.md; the generated file is left as is). Harvest "
    "set = all 242 DIRECT maps + the 150 sampled DELEGATE ids. The population is fixed from here on: a map outside "
    "this set is not harvested in round 3, and no map is added or removed after any result is seen."
)

ROW = re.compile(r"- `(\S+)` sha256 `([0-9a-f]{64})`:.*")


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def _lines():
    """The file and its lines, cut after the PIN 13.2 population line: later dated lines (AMENDMENT C, checked by
    tests/test_s13_amend_c.py) may follow it, and these tests judge only what comes up to it."""
    data = PREREG.read_bytes()
    assert data.endswith(b"\n")
    lines = data.decode("utf-8").split("\n")[:-1]
    pin = [i for i, l in enumerate(lines) if l.startswith(B_START)]
    assert len(pin) == 1
    lines = lines[: pin[0] + 1]
    cut = "".join(l + "\n" for l in lines).encode("utf-8")
    assert data.startswith(cut)
    return cut, lines


def _line_commit():
    """The commit that added line B (the oldest commit changing the number of its occurrences)."""
    out = _git("log", "--format=%H", "-S", B_START, "--", PREREG_REL)
    assert out.returncode == 0, out.stderr.decode()
    commits = out.stdout.decode().split()
    if not commits:
        if _git("rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true":
            pytest.skip("the commit that added the PIN line is not in this shallow clone")
        pytest.fail("no commit on HEAD's history added the PIN 13.2 line")
    return commits[-1]


def test_two_lines_once_and_last():
    _, lines = _lines()
    assert sum(l.startswith(A_START) for l in lines) == 1
    assert sum(l.startswith(B_START) for l in lines) == 1
    assert lines[-2].startswith(A_START)
    assert lines[-1] == B
    headings = [l for l in lines if l.startswith("## ")]
    assert headings[-1].startswith("## 13. ")


def test_amendment_text():
    _, lines = _lines()
    a = lines[-2]
    assert hashlib.sha256((a + "\n").encode("utf-8")).hexdigest() == A_SHA256
    for part in (
        "DIRECT (adapter_kind != delegate, 242 maps, all run; headline)",
        "a seeded proportional sample of 150",
        "sha256('20261205:deleg3|'+id) ascending",
        "ACCEPTED only if exactly one contract gives RK-FORM; both = AMBIGUOUS-CONTRACT",
        "no 13.9-pinned file is edited, otherwise re-pin and rerun 13.5.",
    ):
        assert part in a


def test_file_before_lines_is_unchanged():
    data, lines = _lines()
    tail = (lines[-2] + "\n" + lines[-1] + "\n").encode("utf-8")
    assert data.endswith(tail)
    before = data[: len(data) - len(tail)]
    assert before == show_on_history(_line_commit() + "^", PREREG_REL)
    assert before == show_on_history(MAINC, PREREG_REL)
    # the line commit added exactly these two lines
    assert show_on_history(_line_commit(), PREREG_REL) == data


def test_pin_population_at_mainc():
    text = show_on_history(MAINC, PIN_POP)
    assert hashlib.sha256(text).hexdigest() == PIN_POP_SHA256
    text = text.decode("utf-8")
    rows = [m.groups() for line in text.splitlines() if (m := ROW.fullmatch(line))]
    assert len(rows) == N_FILES
    assert len({p for p, _ in rows}) == N_FILES
    assert len(re.findall(r"\b[0-9a-f]{64}\b", text)) == N_FILES
    for path, digest in rows:
        assert hashlib.sha256(show_on_history(MAINC, path)).hexdigest() == digest, path


def test_sampler_files_at_the_commit_that_adds_them():
    parent = _git("rev-parse", _line_commit() + "^").stdout.decode().strip()
    for path, digest in ((SAMPLER, SAMPLER_SHA256), (SAMPLE, SAMPLE_SHA256)):
        added = _git("log", "--format=%H", "--diff-filter=A", "--", path).stdout.decode().split()
        assert added, path
        assert added[-1] == parent, path
        assert hashlib.sha256(show_on_history(parent, path)).hexdigest() == digest, path
        # and the working tree has not moved since
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    # the sampler commit came after MAINC on the same history
    assert _git("merge-base", "--is-ancestor", MAINC, parent).returncode == 0
