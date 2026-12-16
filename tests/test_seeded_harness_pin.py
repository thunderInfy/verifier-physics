"""The seeded-referee harness pin (research/next-paper/seeded-referee/PREREG.md section 13).

HARNESS_MAIN_COMMIT and HARNESS_TREE_SHA are read from the PREREG. Checks: (i) the harness tree at that commit is the
pinned tree; (ii) the checked-out harness/ is that tree too (the harness is frozen: an edit under harness/ fails
here); (iii) the pinned tree differs from the tree the v4 controls ran on (df1b2fc7, commit 1b138c98) only in the
three referee-brief files section 13 names. Needs the git objects (CI checks out with fetch-depth 0): both commits
must be on HEAD's history (conftest.assert_on_history) and a missing tree fails (conftest.fail_unless_shallow); the
tests skip only in a shallow clone. Fast, no Lean."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from conftest import assert_on_history, fail_unless_shallow

ROOT = Path(__file__).resolve().parents[1]
HARNESS = "research/next-paper/seeded-referee/harness"
PREREG = ROOT / "research/next-paper/seeded-referee/PREREG.md"
CONTROLS_TREE = "df1b2fc7692ee40f60c435a43cd84782f0910eda"      # harness tree at 1b138c98, as probe/v4/probe.py pins
CONTROLS_COMMIT = "1b138c98107d64ddcd52910d8849f1874765fdaa"
BRIEF_FILES = {"CHANGES.md", "referee_bundles.py", "test_scoring.py"}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def has_object(sha: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", sha], cwd=ROOT, capture_output=True).returncode == 0


def pins() -> tuple[str, str]:
    body = PREREG.read_text(encoding="utf-8").split("\n## Revisions of the draft\n", 1)[0]
    commit = re.search(r"HARNESS_MAIN_COMMIT = `([0-9a-f]{40})`", body)
    tree = re.search(r"HARNESS_TREE_SHA = `([0-9a-f]{40})`", body)
    assert commit and tree, "PREREG section 13 must write HARNESS_MAIN_COMMIT = `<sha>` and HARNESS_TREE_SHA = `<sha>`"
    return commit.group(1), tree.group(1)


@pytest.fixture(scope="module")
def pinned() -> tuple[str, str]:
    commit, tree = pins()
    assert_on_history(commit)
    assert_on_history(CONTROLS_COMMIT)
    missing = [s for s in (tree, CONTROLS_TREE) if not has_object(s)]
    if missing:
        fail_unless_shallow(f"tree objects missing: {', '.join(m[:12] for m in missing)}")
    return commit, tree


def test_harness_tree_at_the_pinned_commit(pinned):
    commit, tree = pinned
    assert git("rev-parse", f"{commit}:{HARNESS}") == tree


def test_pinned_commit_is_the_last_to_touch_the_harness(pinned):
    commit, _ = pinned
    # on the checkout's history (main, or a branch from it): no later commit touched harness/
    assert git("log", "-1", "--format=%H", "HEAD", "--", HARNESS) == commit


def test_checked_out_harness_is_the_pinned_tree(pinned):
    _, tree = pinned
    assert git("rev-parse", f"HEAD:{HARNESS}") == tree
    dirty = git("status", "--porcelain", "--untracked-files=all", "--", HARNESS)
    # untracked byte-code caches are not the harness's content
    dirty = [x for x in dirty.splitlines() if "__pycache__" not in x and not x.endswith(".pyc")]
    assert not dirty, f"harness/ differs from its pinned tree: {dirty}"


def test_controls_tree_is_the_harness_at_the_controls_commit(pinned):
    assert git("rev-parse", f"{CONTROLS_COMMIT}:{HARNESS}") == CONTROLS_TREE


def test_pinned_tree_differs_from_the_controls_tree_only_in_the_brief_files(pinned):
    _, tree = pinned
    changed = set(git("diff", "--name-only", CONTROLS_TREE, tree).splitlines())
    assert changed <= BRIEF_FILES, sorted(changed - BRIEF_FILES)


def test_labelling_path_imports_none_of_the_brief_files():
    for name in ("score.py", "equiv.py", "witness.py", "structure.py", "normalize.py", "leanrun.py", "leanterm.py",
                 "store_units.py"):
        src = (ROOT / HARNESS / name).read_text(encoding="utf-8")
        assert not re.search(r"^\s*(import|from)\s+(referee_bundles|test_scoring)\b", src, re.M), name
