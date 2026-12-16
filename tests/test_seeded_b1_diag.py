"""The pre-signing B1 polarity diagnostic (research/next-paper/seeded-referee/b1/diag/): the consequence rule was
committed alone before the diagnostic's code and has not changed since, no diagnostic unit is a base row or uses a
base text, diag.py --check reproduces units.json, the bundle and DIAG.md, and b1.py is the pinned one."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import _git, fail_unless_shallow, show_on_history

ROOT = Path(__file__).resolve().parent.parent
SR = ROOT / "research" / "next-paper" / "seeded-referee"
DIAG = SR / "b1" / "diag"
CONSEQUENCE = DIAG / "CONSEQUENCE.md"
B1_SHA256 = "03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e"
B1_AUTHOR = SR / "b1" / "author" / "b1.py"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def adding_commit(p: Path) -> str:
    added = _git("log", "--no-renames", "--diff-filter=A", "--format=%H", "--", rel(p)).stdout.decode().split()
    if not added:
        fail_unless_shallow(f"no commit adds {rel(p)}")
    assert len(added) == 1, added
    return added[0]


def test_consequence_committed_alone_before_the_diagnostic_and_unchanged():
    c = adding_commit(CONSEQUENCE)
    files = _git("show", "--name-only", "--format=", c).stdout.decode().split("\n")
    assert [f for f in files if f] == [rel(CONSEQUENCE)], f"the commit adding CONSEQUENCE.md also adds {files}"
    for later in (DIAG / "diag.py", DIAG / "raw" / "plain-1.json", DIAG / "DIAG.md"):
        d = adding_commit(later)
        assert d != c, f"{rel(later)} was added together with CONSEQUENCE.md"
        assert _git("merge-base", "--is-ancestor", c, d).returncode == 0, \
            f"CONSEQUENCE.md's commit is not an ancestor of the commit adding {rel(later)}"
    touched = _git("log", "--no-renames", "--format=%H", "--", rel(CONSEQUENCE)).stdout.decode().split()
    assert touched == [c], f"CONSEQUENCE.md was changed after its first commit: {touched}"
    assert CONSEQUENCE.read_bytes() == show_on_history(c, rel(CONSEQUENCE)), "CONSEQUENCE.md differs from its commit"


def test_consequence_holds_the_rule():
    text = " ".join(CONSEQUENCE.read_text().replace("> ", " ").split())
    for part in ("If FA_neg >= 0.5, OR FA_neg - FA_pos >= 0.2 (point estimates)",
                 "polarity read on the item as presented, not on its base",
                 "claims no judgement advantage on false alarms."):
        assert part in text


def test_no_diagnostic_unit_is_a_base_or_uses_a_base_text():
    units = json.loads((DIAG / "units.json").read_text())["units"]
    bases = {ln.strip() for ln in (SR / "bases" / "units.txt").read_text().splitlines()
             if ln.strip() and not ln.startswith("#")}
    assert len(bases) == 56
    popmap = json.loads((ROOT / "research/next-paper/fresh-writer/harness/controls-v3c/population_map.json")
                        .read_text())["units"]
    refs = json.loads((ROOT / "research/next-paper/fresh-writer/harness/data/references.json").read_text())["references"]
    base_keys = {popmap[b.split(" | ")[0].strip()]["key"] for b in bases}
    base_texts = {sha(refs[k][f].encode()) for k in base_keys for f in ("statement", "source_statement")}
    assert units
    for tag, u in units.items():
        assert u["row"] not in bases, tag
        assert u["key"] not in base_keys, tag
        assert u["statement_sha256"] not in base_texts, f"{tag} is a base text"
        lean = (DIAG / "bundle" / "bundles" / "x" / "statements" / f"{tag}.lean").read_text()
        part1 = re.search(rf"def {tag}_statement : Prop :=\n  (.*)\n", lean).group(1)
        assert sha(part1.encode()) == u["statement_sha256"], tag


def test_diag_check_reproduces_the_report():
    got = subprocess.run([sys.executable, "-B", str(DIAG / "diag.py"), "--check"], cwd=ROOT, capture_output=True,
                         text=True, timeout=600)
    assert got.returncode == 0, got.stdout + got.stderr


def test_runs_used_the_pinned_b1_and_plain_runs_agree():
    run = json.loads((DIAG / "raw" / "RUN.json").read_text())
    assert run["b1_sha256"] == B1_SHA256
    assert run["plain_runs_byte_identical"] is True
    assert (DIAG / "raw" / "plain-1.json").read_bytes() == (DIAG / "raw" / "plain-2.json").read_bytes()
    for name, s in run["sha256"].items():
        assert sha((DIAG / "raw" / f"{name}.json").read_bytes()) == s, name


def test_b1_on_main_is_the_pinned_one():
    if not B1_AUTHOR.is_file():
        pytest.skip("b1/author/b1.py is not committed yet (another worker commits it); the diagnostic ran the "
                    "read-only clean-room copy, whose sha raw/RUN.json records and the test above checks")
    assert sha(B1_AUTHOR.read_bytes()) == B1_SHA256
