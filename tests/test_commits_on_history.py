"""Every commit id the repository's code, tests and pages name is on main's history, or is a record listed below.

A work branch is rebased onto main before it is merged, so a commit made on it is in no clone but the one it was made
in: CI clones main and does not have it. A generated page that says "generated at <commit of this branch>", or a test
that reads such a commit with `git show`, passes on the branch and fails in CI (2026-12-02: RESULTS_dev_amended.md
recorded its tree as a commit of a rebased branch). Pages name their inputs by sha256 of the files instead; tests
read only commits of main (`conftest.show_on_history`).

This test scans the tracked .py and .md files for words of 7 to 40 hex digits, keeps those that name a commit of this
clone, and requires each to be an ancestor of HEAD. In CI the rebased-away commits are absent, so it can only fail in
a clone that still has the old branches (a work tree), which is where a new one is made. A commit that cannot be on
the history because it is the record of something done on a rebased branch is listed in OFF_HISTORY with why; no
test reads it with git."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OFF_HISTORY = {
    "055abd1": "benchmark/outside/DEV_RESULTS.md: the checker fix of the outside dev set, as recorded then",
    "a929b43": "benchmark/outside/DEV_RESULTS.md: the expected verdicts of the limiter reconstruction, as recorded then",
    "0a6f383": "outside set 3: the translation commit the verdict files recorded (tests/test_paper_numbers.py)",
    "86179cc": "benchmark/outside_v3/V3_PIN.md: a readings file 'rebased from' this commit",
    "8cbaacb": "benchmark/outside_v3/V3_PIN.md: a readings file 'rebased from' this commit",
    "d1ad108": "benchmark/outside_v2/V2_PIN.md: a readings file 'rebased from' this commit",
    "556add1": "round 2 of the reading policy: `git rev-parse HEAD` when the scorer ran (tests/test_policy_dev_round2.py)",
    "991f974": "a Lean run on a work branch; its store is lean_measured_991f974.json (docs/lean-certificates.md)",
    "d8689dd": "the Lean run the store on main is carried from (papers/scheme-claims/paper_numbers.py, OFF_HISTORY there)",
    "dcb4d09": "the measured Lean run of outside set 3's NEW pin (lean_measured_dcb4d09.json)",
    "fdcdddd": "a Lean measurement recorded in docs/derivations.md",
}


def _git(*args: str, data: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], input=data, capture_output=True)


def test_every_named_commit_is_on_the_history_or_a_listed_record():
    files = _git("ls-files", "-z", "*.py", "*.md").stdout.decode().split("\0")
    where: dict[str, set[str]] = {}
    for rel in filter(None, files):
        path = ROOT / rel
        if path.is_file():
            for tok in set(re.findall(r"\b[0-9a-f]{7,40}\b", path.read_text(errors="replace"))):
                where.setdefault(tok, set()).add(rel)
    toks = sorted(where)
    # one git process for all words: "<word>^{commit}" is either "<sha> commit" or "missing"/"ambiguous"
    out = _git("cat-file", "--batch-check=%(objectname) %(objecttype)",
               data="".join(f"{t}^{{commit}}\n" for t in toks).encode()).stdout.decode().splitlines()
    assert len(out) == len(toks)
    bad = []
    for tok, line in zip(toks, out):
        parts = line.split()
        if len(parts) != 2 or parts[1] != "commit":
            continue
        if _git("merge-base", "--is-ancestor", parts[0], "HEAD").returncode == 0:
            continue
        if tok[:7] in OFF_HISTORY:
            continue
        bad.append(f"{tok} in {', '.join(sorted(where[tok]))}")
    assert not bad, ("commits not on main's history (a rebase destroys them; name the input files by sha256): "
                     + "; ".join(bad))


def test_the_listed_records_are_still_named():
    """OFF_HISTORY lists only what some file still names."""
    files = [ROOT / rel for rel in _git("ls-files", "-z", "*.py", "*.md").stdout.decode().split("\0") if rel]
    text = "\n".join(p.read_text(errors="replace") for p in files
                     if p.is_file() and p.name != Path(__file__).name)
    assert [c for c in OFF_HISTORY if c not in text] == []
