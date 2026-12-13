#!/usr/bin/env python3
"""Regenerate the numbers.tex of this paper and of its supplement from the long manuscript's, and copy their inputs.

The workshop paper and its supplement (papers/workshop-exact-checker-supplement/) print no result typed by hand:
every number goes through \\rn{key} or \\rv{key}, and each directory's numbers.tex holds only the \\pnset lines of
the keys its .tex files print, copied byte for byte (same key, value and source) from papers/scheme-claims/numbers.tex,
in that file's order. The website builds each paper directory on its own (`git archive main papers/<name>`), so
nothing is \\input across directories: the generated .tex files the paper inputs from the long manuscript, and the
files the supplement inputs from this directory (the Rusanov proposition and its proof, the full per-kind table,
the published-claims macros), are copied, and these copies are checked to be identical.

    python3 sync_numbers.py          # rewrite both numbers.tex files and the copied files
    python3 sync_numbers.py --check  # exit 1 if any of them is out of date

Frozen papers. Once the paper is submitted it is frozen at its artifact commit: a file FROZEN in this directory holds
one line, `<full 40-hex sha> <YYYY-MM-DD>` (the commit the paper cites as \\artifactcommit, and the day it was
frozen). While FROZEN exists, the long paper's numbers.tex and every copied source are read at that commit
(`git show <sha>:<path>`) instead of from the working tree, so later changes on main that move a printed number do
not touch the frozen paper, and its numbers stay those of the commit it cites. --check then also fails if the sha is
not a commit of this repository, is not an ancestor of HEAD, or does not start with the paper's \\artifactcommit.
Write mode refuses on a frozen paper. To freeze: `git rev-parse <artifactcommit>`, write that sha and the date to
FROZEN, commit it alone. To unfreeze (to revise the paper): delete FROZEN in its own commit, then run this script.
Without FROZEN the numbers are checked against the working tree, as before. Needs the git history (CI checks out
with fetch-depth: 0).

Standard library only.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
LONG = HERE.parent / "scheme-claims"
LONG_NUMBERS = LONG / "numbers.tex"
NUMBERS = HERE / "numbers.tex"
SUPPLEMENT = HERE.parent / "workshop-exact-checker-supplement"
FROZEN = "FROZEN"
# Generated files of the long paper that this paper \input's, copied unchanged.
COPIED = ("farkas_identity.tex",)
# Files the supplement \input's, copied unchanged from this directory: {name in the supplement: path below HERE}.
SUPPLEMENT_COPIED = {"rusanov_prop.tex": "proofs/rusanov_prop.tex",
                     "p1_eval_table.tex": "p1_eval_table.tex",
                     # the \pub... macros of the published-claims run (benchmark/published/score.py --tex)
                     "published_numbers.tex": "published_numbers.tex"}

USE_RE = re.compile(r"\\r[nv]\{([^}]+)\}")
COMMENT_RE = re.compile(r"(?<!\\)%.*")  # a TeX comment; \% is a percent sign
PNSET_RE = re.compile(r"^\\pnset\{([^}]+)\}")
FROZEN_RE = re.compile(r"([0-9a-f]{40}) (\d{4}-\d{2}-\d{2})")
ARTIFACT_RE = re.compile(r"\\newcommand\{\\artifactcommit\}\{([^}]*)\}")

GitRunner = Callable[[Path, list], "subprocess.CompletedProcess[bytes]"]


def run_git(root: Path, args: list) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)


def _fail(msg: str):
    raise SystemExit(f"sync_numbers.py: {msg}")


class Paper:
    """The paper directory `here` (its parent holds scheme-claims/ and the supplement; its grandparent is the repo
    root) and, if it is frozen, the commit its inputs are read at."""

    def __init__(self, here: Path = HERE, git: GitRunner = run_git):
        self.here, self.git = here, git
        self.root = here.parent.parent
        self.long = here.parent / "scheme-claims"
        self.supplement = here.parent / "workshop-exact-checker-supplement"
        self.pin = self._pin()

    # -- frozen state ------------------------------------------------------------------------------------------------
    def _pin(self) -> str | None:
        """The sha in FROZEN, after checking it against the history and \\artifactcommit; None if not frozen."""
        marker = self.here / FROZEN
        if not marker.exists():
            return None
        lines = [ln.strip() for ln in marker.read_text(encoding="utf-8").splitlines() if ln.strip()]
        m = FROZEN_RE.fullmatch(lines[0]) if len(lines) == 1 else None
        if not m:
            _fail(f"{self.here.name}/{FROZEN} must be one line `<full 40-hex sha> <YYYY-MM-DD>`, got {lines!r}")
        sha = m.group(1)
        try:
            exists = self.git(self.root, ["cat-file", "-e", f"{sha}^{{commit}}"])
        except OSError as e:  # no git binary
            _fail(f"{self.here.name} is frozen at {sha} but git cannot run: {e}")
        if exists.returncode != 0:
            _fail(f"{self.here.name} is frozen at {sha}, which is not a commit here (a shallow clone? fetch the full "
                  "history: actions/checkout with fetch-depth: 0)")
        anc = self.git(self.root, ["merge-base", "--is-ancestor", sha, "HEAD"])
        if anc.returncode == 1:
            _fail(f"{self.here.name} is frozen at {sha}, which is not an ancestor of HEAD")
        if anc.returncode != 0:
            _fail(f"git merge-base --is-ancestor {sha} HEAD failed: {anc.stderr.decode(errors='replace').strip()}")
        cited = ARTIFACT_RE.findall((self.here / "main.tex").read_text(encoding="utf-8"))
        if len(cited) != 1 or len(cited[0]) < 7 or not sha.startswith(cited[0]):
            _fail(f"{self.here.name}/{FROZEN} pins {sha} but main.tex defines \\artifactcommit as {cited!r}")
        return sha

    def read(self, path: Path) -> str:
        """`path` (in the repo) as of the pinned commit if frozen, else from the working tree."""
        if self.pin is None:
            return path.read_text(encoding="utf-8")
        rel = path.relative_to(self.root).as_posix()
        out = self.git(self.root, ["show", f"{self.pin}:{rel}"])
        if out.returncode != 0:
            _fail(f"{rel} is not in the pinned commit {self.pin}")
        return out.stdout.decode("utf-8").replace("\r\n", "\n")

    # -- numbers and copies ------------------------------------------------------------------------------------------
    def copied(self, directory: Path) -> dict[str, Path]:
        """{name: source} of the files `directory` holds as copies."""
        if directory == self.here:
            return {name: self.long / name for name in COPIED}
        return {name: self.here / rel for name, rel in SUPPLEMENT_COPIED.items()}

    def _keys_in(self, text: str) -> set[str]:
        return set(USE_RE.findall("\n".join(COMMENT_RE.sub("", line) for line in text.splitlines())))

    def used_keys(self, directory: Path) -> set[str]:
        """Every key a .tex file of `directory` prints with \\rn or \\rv (numbers.tex itself excluded; a copied file's
        keys are read from its source, at the pinned commit if frozen)."""
        keys: set[str] = set()
        copied = self.copied(directory)
        for tex in sorted(directory.glob("*.tex")):
            if tex.name == "numbers.tex" or tex.name in copied:
                continue
            keys |= self._keys_in(tex.read_text(encoding="utf-8"))
        for src in copied.values():
            keys |= self._keys_in(self.read(src))
        return keys

    def long_lines(self) -> dict[str, str]:
        """key -> its \\pnset line in the long paper's numbers.tex (insertion order = file order)."""
        out: dict[str, str] = {}
        for line in self.read(self.long / "numbers.tex").splitlines():
            m = PNSET_RE.match(line)
            if m:
                out[m.group(1)] = line
        return out

    def render(self, directory: Path) -> str:
        keys = self.used_keys(directory)
        lines = self.long_lines()
        missing = sorted(keys - lines.keys())
        if missing:
            _fail(f"keys of {directory.name} not in numbers.tex of the long paper"
                  f"{f' at {self.pin}' if self.pin else ''}: {missing}")
        return "".join(line + "\n" for key, line in lines.items() if key in keys)

    def expected(self) -> dict[Path, str]:
        files = {}
        for directory in (self.here, self.supplement):
            files[directory / "numbers.tex"] = self.render(directory)
            for name, src in self.copied(directory).items():
                files[directory / name] = self.read(src)
        return files


# The module-level API the tests use, for this paper.
def used_keys(directory: Path = HERE) -> set[str]:
    return Paper().used_keys(directory)


def long_lines() -> dict[str, str]:
    return Paper().long_lines()


def render(directory: Path = HERE) -> str:
    return Paper().render(directory)


def expected() -> dict[Path, str]:
    return Paper().expected()


def main(argv: list[str], here: Path = HERE, git: GitRunner = run_git) -> int:
    check = "--check" in argv
    if not check and (here / FROZEN).exists():
        print(f"sync_numbers.py: {here.name} is frozen ({here.name}/{FROZEN}); its numbers and copies are checked at "
              f"the pinned commit and never rewritten. To revise the paper, unfreeze first (delete {FROZEN} in its "
              "own commit), then rerun.", file=sys.stderr)
        return 2
    paper = Paper(here, git)
    stale = []
    for path, text in paper.expected().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append(f"{path.parent.name}/{path.name}")
            if not check:
                path.write_text(text, encoding="utf-8")
    if check and stale:
        where = f"the long paper at the frozen commit {paper.pin}" if paper.pin else "the long paper"
        print(f"out of date with {where}: {', '.join(stale)}"
              f"{'' if paper.pin else ' (run sync_numbers.py)'}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
