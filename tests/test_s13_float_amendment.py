"""s13: the RECORD 13.5 run 1 line, the floating-point coefficient AMENDMENT and
the RECORD 13.5 run 1 (code) line.

Checks that the three dated lines are consecutive bullets at the end of section 13
(only later dated lines, such as the s13.9 PIN, may follow), in that order, each
present once; that every hash in both RECORD
lines matches the file at the named commit (re-hashed with git show); and that
the prereg before them is byte-identical to main's file before they were
appended.
"""

import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "benchmark" / "ARTIFACT_PREREG.md"

# sha256 and length of benchmark/ARTIFACT_PREREG.md on main (08ce4e8) before
# the two lines were appended.
PREFIX_SHA256 = "a99712017a75d974ecf6bcad8b99bc3113598144c00f9acc7f3dcffd96bb600e"
PREFIX_LEN = 82359

RECORD_START = (
    "- 2026-12-04 RECORD 13.5 run 1 (Python only; before the floating-point amendment below; "
    "not a harvest PIN): sha256 of the files that produced benchmark/stepmap soundness run 1, at main "
)
AMEND_START = "- 2026-12-04 AMENDMENT 13.3 consistency rule for floating-point coefficients"
CODE_START = (
    "- 2026-12-05 RECORD 13.5 run 1 (code) (companion to the RECORD 13.5 run 1 line above, which hashes "
    "benchmark/stepmap only; not a harvest PIN): sha256 of every file under physverify/stepmap/ at main "
)
# sha256 and length of the file after the RECORD and AMENDMENT lines, before the
# code RECORD line was appended (main f656bc2).
PREFIX2_SHA256 = "1e3d4d955fdc5b0112e7114bbd0a960924c4ff586a604ea484aaa724346e98a1"
PREFIX2_LEN = 88201
# sha256 of the amendment line as given in the brief, its newline included.
AMEND_SHA256 = "f2e8366679479b0b271bb23378eb9fbc768974a5aa3ee3837a5d5df05a77de8a"


def _lines():
    """The file and its lines, cut after the code RECORD line: later dated lines (the s13.9 PIN, checked by
    tests/test_s13_pin_round3.py) may follow it, and these tests judge only what comes up to it."""
    data = PREREG.read_bytes()
    assert data.endswith(b"\n")
    lines = data.decode("utf-8").split("\n")[:-1]
    code = [i for i, l in enumerate(lines) if l.startswith(CODE_START)]
    assert len(code) == 1
    lines = lines[: code[0] + 1]
    return "".join(l + "\n" for l in lines).encode("utf-8"), lines


def test_prefix_is_mains_file():
    data, _ = _lines()
    assert len(data) > PREFIX_LEN
    assert hashlib.sha256(data[:PREFIX_LEN]).hexdigest() == PREFIX_SHA256


def test_last_three_bullets_of_section_13():
    data, lines = _lines()
    assert PREREG.read_bytes().startswith(data)
    headings = [i for i, l in enumerate(lines) if l.startswith("## ")]
    assert lines[headings[-1]].startswith("## 13. ")
    assert sum(l.startswith(RECORD_START) for l in lines) == 1
    assert sum(l.startswith(AMEND_START) for l in lines) == 1
    assert sum(l.startswith(CODE_START) for l in lines) == 1
    assert lines[-3].startswith(RECORD_START)
    assert lines[-2].startswith(AMEND_START)
    assert lines[-1].startswith(CODE_START)
    # Exactly these three lines follow main's file.
    tail = data[PREFIX_LEN:].decode("utf-8")
    assert tail == lines[-3] + "\n" + lines[-2] + "\n" + lines[-1] + "\n"
    # The code line was appended alone to the file holding the first two.
    assert hashlib.sha256(data[:PREFIX2_LEN]).hexdigest() == PREFIX2_SHA256
    assert data[PREFIX2_LEN:].decode("utf-8") == lines[-1] + "\n"


def test_amendment_text():
    _, lines = _lines()
    amend = lines[-2]
    for part in (
        "prompted by the moose ssprk33 mutant base, whose alpha row (1.0/3.0, 0, 2.0/3.0) "
        "evaluates in doubles to a y-coefficient of 1 - 2^-54).",
        "gamma_n = n*u/(1 - n*u), u = 2^-53",
        "table_kind COMPUTED-WITHIN-BOUND and never prints VERIFIED",
        "or whose gap is within 100 times its bound, is a read-back failure under the 13.5 STOP rule.",
        "(7) 13.9 addition: the harvest and every probe of a harvested map run under the clean-room "
        "sandbox (bwrap); the 13.5 soundness runs did not, and the report says so.",
    ):
        assert part in amend
    assert hashlib.sha256((amend + "\n").encode("utf-8")).hexdigest() == AMEND_SHA256


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def _check_pairs(commit, body, tree):
    pairs = [p.split(" ") for p in body.split("; ")]
    paths = [p for p, _ in pairs]
    assert paths == sorted(paths)
    listed = _git("ls-tree", "-r", "--name-only", commit, "--", tree).decode().split()
    assert sorted(listed) == paths
    for path, digest in pairs:
        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        assert hashlib.sha256(_git("show", f"{commit}:{path}")).hexdigest() == digest, path


def test_record_hashes_match_named_commit():
    _, lines = _lines()
    rec = lines[-3]
    m = re.fullmatch(re.escape(RECORD_START) + r"([0-9a-f]{7,40}): (.*)\.", rec)
    assert m, rec
    _check_pairs(m.group(1), m.group(2), "benchmark/stepmap")


def test_code_record_hashes_match_named_commit():
    _, lines = _lines()
    rec = lines[-1]
    m = re.fullmatch(
        re.escape(CODE_START) + r"([0-9a-f]{7,40}), each computed from git show \1:<path>: (.*)\.", rec
    )
    assert m, rec
    assert m.group(1) == "08ce4e8"
    _check_pairs(m.group(1), m.group(2), "physverify/stepmap")
