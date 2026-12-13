"""A frozen paper (papers/workshop-exact-checker/FROZEN) is checked against the long paper's numbers as they were at its
artifact commit, not at head (papers/workshop-exact-checker/sync_numbers.py, docstring).

Each test builds a small git repository with the same layout (the long paper, the workshop paper and its supplement)
in which commit 1 is the paper's artifact commit and commit 2 moves a printed number and a copied input on main.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "papers" / "workshop-exact-checker" / "sync_numbers.py"

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs the git binary to build a test repository")

_spec = importlib.util.spec_from_file_location("frozen_sync_numbers", SCRIPT)
sync = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sync)

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def git(repo: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                          *args], capture_output=True, text=True, env=ENV, check=True)
    return out.stdout.strip()


def long_numbers(a: str) -> str:
    return (f"\\pnset{{a.x}}{{{a}}}{{gen.py}}\n"
            "\\pnset{b.y}{20}{gen.py}\n"
            "\\pnset{c.unused}{30}{gen.py}\n")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Repo:
    """papers/{scheme-claims, workshop-exact-checker, workshop-exact-checker-supplement} in a fresh repository."""

    def __init__(self, root: Path):
        self.root = root
        self.long = root / "papers" / "scheme-claims"
        self.paper = root / "papers" / "workshop-exact-checker"
        self.supp = root / "papers" / "workshop-exact-checker-supplement"
        git(root, "init", "-q", "-b", "main")
        write(self.long / "numbers.tex", long_numbers("10"))
        write(self.long / "farkas_identity.tex", "farkas v1\n")
        self.main_tex("TBD")
        write(self.paper / "proofs" / "rusanov_prop.tex", "rusanov \\rn{b.y}\n")
        write(self.paper / "p1_eval_table.tex", "table\n")
        write(self.paper / "published_numbers.tex", "pub\n")
        write(self.supp / "main.tex", "supplement \\rv{b.y}\n")
        assert self.main([]) == 0                       # unfrozen write mode generates numbers.tex and the copies
        self.c1 = self.commit("commit 1: the artifact commit")
        write(self.long / "numbers.tex", long_numbers("11"))     # a soundness fix moves a.x on main
        write(self.long / "farkas_identity.tex", "farkas v2\n")  # and a copied input
        self.c2 = self.commit("commit 2: main moves on")

    def main_tex(self, cited: str) -> None:
        write(self.paper / "main.tex", f"\\newcommand{{\\artifactcommit}}{{{cited}}}\nprints \\rn{{a.x}}\n")

    def commit(self, msg: str) -> str:
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", msg)
        return git(self.root, "rev-parse", "HEAD")

    def freeze(self, sha: str, cited: str | None = None) -> None:
        self.main_tex(sha[:8] if cited is None else cited)
        write(self.paper / "FROZEN", f"{sha} 2026-12-15\n")

    def main(self, argv: list[str]) -> int:
        return sync.main(argv, here=self.paper)

    def numbers(self) -> str:
        return (self.paper / "numbers.tex").read_text(encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)


def test_unfrozen_check_follows_head(repo):
    """No FROZEN: today's behaviour. Head moved, so --check fails and write mode re-syncs to head."""
    assert "\\pnset{a.x}{10}" in repo.numbers()
    assert repo.main(["--check"]) == 1
    assert repo.main([]) == 0
    assert "\\pnset{a.x}{11}" in repo.numbers()
    assert (repo.paper / "farkas_identity.tex").read_text() == "farkas v2\n"
    assert repo.main(["--check"]) == 0


def test_frozen_check_uses_the_pinned_commit(repo):
    repo.freeze(repo.c1)
    repo.commit("freeze at commit 1")
    assert sync.Paper(repo.paper).pin == repo.c1
    assert repo.main(["--check"]) == 0                  # commit-1 numbers pass although head moved
    files = sync.Paper(repo.paper).expected()
    assert "\\pnset{a.x}{10}" in files[repo.paper / "numbers.tex"]
    assert files[repo.paper / "farkas_identity.tex"] == "farkas v1\n"
    assert files[repo.supp / "numbers.tex"] == "\\pnset{b.y}{20}{gen.py}\n"


def test_frozen_paper_edited_to_head_values_fails(repo, capsys):
    repo.freeze(repo.c1)
    write(repo.paper / "numbers.tex", repo.numbers().replace("{a.x}{10}", "{a.x}{11}"))
    assert repo.main(["--check"]) == 1
    assert "workshop-exact-checker/numbers.tex" in capsys.readouterr().err


def test_frozen_copy_edited_to_head_fails(repo):
    repo.freeze(repo.c1)
    write(repo.paper / "farkas_identity.tex", "farkas v2\n")
    assert repo.main(["--check"]) == 1


def test_pin_not_an_ancestor_of_head_fails(repo):
    git(repo.root, "checkout", "-q", "-b", "side", repo.c1)
    write(repo.long / "numbers.tex", long_numbers("12"))
    side = repo.commit("a commit main does not contain")
    git(repo.root, "checkout", "-q", "main")
    repo.freeze(side)
    with pytest.raises(SystemExit, match="not an ancestor of HEAD"):
        repo.main(["--check"])


def test_pin_that_is_not_a_commit_fails(repo):
    repo.freeze("0123456789abcdef" * 2 + "01234567")
    with pytest.raises(SystemExit, match="not a commit here"):
        repo.main(["--check"])


def test_pin_missing_from_a_shallow_history_fails(tmp_path):
    """An injected git runner stands in for a clone without the old commit: the error names fetch-depth."""
    def no_history(root, args):
        return subprocess.CompletedProcess(args, 128, b"", b"fatal: Not a valid object name")
    here = tmp_path / "papers" / "workshop-exact-checker"
    write(here / "main.tex", "\\newcommand{\\artifactcommit}{aaaaaaaa}\n")
    write(here / "FROZEN", f"{'a' * 40} 2026-12-15\n")
    with pytest.raises(SystemExit, match="fetch-depth: 0"):
        sync.Paper(here, no_history)


def test_marker_and_artifactcommit_disagree_fails(repo):
    repo.freeze(repo.c1, cited=repo.c2[:8])
    with pytest.raises(SystemExit, match="artifactcommit"):
        repo.main(["--check"])
    repo.freeze(repo.c1, cited=repo.c1[:6])             # too short to name a commit
    with pytest.raises(SystemExit, match="artifactcommit"):
        repo.main(["--check"])
    repo.freeze(repo.c1, cited=repo.c1)                 # the full sha is fine
    assert repo.main(["--check"]) == 0


def test_malformed_marker_fails(repo):
    repo.main_tex(repo.c1[:8])
    write(repo.paper / "FROZEN", f"{repo.c1[:8]} 2026-12-15\n")
    with pytest.raises(SystemExit, match="40-hex sha"):
        repo.main(["--check"])
    write(repo.paper / "FROZEN", f"{repo.c1}\n")       # the date is required
    with pytest.raises(SystemExit, match="40-hex sha"):
        repo.main(["--check"])


def test_write_mode_refuses_on_a_frozen_paper(repo, capsys):
    repo.freeze(repo.c1)
    before = repo.numbers()
    assert repo.main([]) == 2
    assert "unfreeze first" in capsys.readouterr().err
    assert repo.numbers() == before


def test_unfreezing_restores_head_behaviour(repo):
    repo.freeze(repo.c1)
    repo.commit("freeze")
    (repo.paper / "FROZEN").unlink()
    assert repo.main(["--check"]) == 1                  # head moved since the freeze
    assert repo.main([]) == 0 and repo.main(["--check"]) == 0


def test_the_real_paper_passes_its_check():
    """Frozen or not, the workshop paper passes sync_numbers.py --check. A frozen paper needs the history; a shallow
    checkout skips (CI checks out with fetch-depth: 0)."""
    marker = ROOT / "papers" / "workshop-exact-checker" / "FROZEN"
    if not marker.exists():
        assert sync.main(["--check"]) == 0
        return
    if subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", "HEAD~1"],
                      capture_output=True).returncode != 0:
        pytest.skip("the paper is frozen but this checkout has no git history (shallow clone)")
    assert sync.main(["--check"]) == 0
