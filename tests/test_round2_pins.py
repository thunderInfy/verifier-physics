"""The '2026-12-04 PIN round 2' line of benchmark/ARTIFACT_PREREG.md section 12: the four pinned sha256 match the
files on HEAD (and at the commit the line names), the readj_chunks_v2.json sha256 matches, and that commit is an
ancestor of HEAD."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PREREG = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
PINNED = ("physverify/typed_entry_v2.py", "physverify/rk_round2.py",
          "benchmark/artifact_harvest/briefs/extractor_T_v2.md", "benchmark/artifact_harvest/briefs/adjudicator_T_v2.md")
READJ = "benchmark/artifact_harvest/readj_chunks_v2.json"


def _git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def _sha_at(rev: str, path: str) -> str:
    p = _git("show", f"{rev}:{path}")
    assert p.returncode == 0, (rev, path, p.stderr.decode())
    return hashlib.sha256(p.stdout).hexdigest()


@pytest.fixture(scope="module")
def pin_line() -> str:
    text = PREREG.read_text()
    sec = text[text.index("\n## 12"):] if "\n## 12" in text else text
    lines = [x for x in sec.splitlines() if x.startswith("- 2026-12-04 PIN round 2")]
    assert len(lines) == 1, lines
    return lines[0]


def test_pin_line_names_every_file_once(pin_line):
    for path in PINNED:
        assert len(re.findall(re.escape(path) + r" [0-9a-f]{64}", pin_line)) == 1, path
    assert len(re.findall(r"readj_chunks_v2\.json sha256 [0-9a-f]{64}", pin_line)) == 1


@pytest.mark.parametrize("path", PINNED)
def test_pinned_sha256_on_head_and_at_the_named_commit(pin_line, path):
    want = re.search(re.escape(path) + r" ([0-9a-f]{64})", pin_line)[1]
    commit = re.search(r"at main ([0-9a-f]{7,40})", pin_line)[1]
    assert _sha_at("HEAD", path) == want
    assert _sha_at(commit, path) == want


def test_readj_chunks_v2_sha256(pin_line):
    want = re.search(r"readj_chunks_v2\.json sha256 ([0-9a-f]{64})", pin_line)[1]
    assert _sha_at("HEAD", READJ) == want
    assert hashlib.sha256((ROOT / READJ).read_bytes()).hexdigest() == want


def test_named_commit_is_an_ancestor_of_head(pin_line):
    commit = re.search(r"at main ([0-9a-f]{7,40})", pin_line)[1]
    full = _git("rev-parse", "--verify", f"{commit}^{{commit}}")
    assert full.returncode == 0, full.stderr.decode()
    assert _git("merge-base", "--is-ancestor", full.stdout.decode().strip(), "HEAD").returncode == 0
