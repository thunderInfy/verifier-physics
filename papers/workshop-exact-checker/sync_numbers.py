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

Standard library only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LONG = HERE.parent / "scheme-claims"
LONG_NUMBERS = LONG / "numbers.tex"
NUMBERS = HERE / "numbers.tex"
SUPPLEMENT = HERE.parent / "workshop-exact-checker-supplement"
# Generated files of the long paper that this paper \input's, copied unchanged.
COPIED = ("farkas_identity.tex",)
# Files the supplement \input's, copied unchanged from this directory: {name in the supplement: source}.
SUPPLEMENT_COPIED = {"rusanov_prop.tex": HERE / "proofs" / "rusanov_prop.tex",
                     "p1_eval_table.tex": HERE / "p1_eval_table.tex",
                     # the \pub... macros of the published-claims run (benchmark/published/score.py --tex)
                     "published_numbers.tex": HERE / "published_numbers.tex"}

USE_RE = re.compile(r"\\r[nv]\{([^}]+)\}")
COMMENT_RE = re.compile(r"(?<!\\)%.*")  # a TeX comment; \% is a percent sign
PNSET_RE = re.compile(r"^\\pnset\{([^}]+)\}")


def _keys_in(path: Path) -> set[str]:
    text = "\n".join(COMMENT_RE.sub("", line) for line in path.read_text(encoding="utf-8").splitlines())
    return set(USE_RE.findall(text))


def _copied(directory: Path) -> dict[str, Path]:
    """{name: source} of the files `directory` holds as copies."""
    return {name: LONG / name for name in COPIED} if directory == HERE else dict(SUPPLEMENT_COPIED)


def used_keys(directory: Path = HERE) -> set[str]:
    """Every key a .tex file of `directory` (this paper's by default, or the supplement's) prints with \\rn or \\rv
    (numbers.tex itself excluded; a copied file's keys are read from its source)."""
    keys: set[str] = set()
    copied = _copied(directory)
    for tex in sorted(directory.glob("*.tex")):
        if tex.name == "numbers.tex" or tex.name in copied:
            continue
        keys |= _keys_in(tex)
    for src in copied.values():
        keys |= _keys_in(src)
    return keys


def long_lines() -> dict[str, str]:
    """key -> its \\pnset line in the long paper's numbers.tex (insertion order = file order)."""
    out: dict[str, str] = {}
    for line in LONG_NUMBERS.read_text(encoding="utf-8").splitlines():
        m = PNSET_RE.match(line)
        if m:
            out[m.group(1)] = line
    return out


def render(directory: Path = HERE) -> str:
    keys = used_keys(directory)
    lines = long_lines()
    missing = sorted(keys - lines.keys())
    if missing:
        raise SystemExit(f"sync_numbers.py: keys of {directory.name} not in {LONG_NUMBERS.name} of the long paper: "
                         f"{missing}")
    return "".join(line + "\n" for key, line in lines.items() if key in keys)


def expected() -> dict[Path, str]:
    files = {}
    for directory in (HERE, SUPPLEMENT):
        files[directory / "numbers.tex"] = render(directory)
        for name, src in _copied(directory).items():
            files[directory / name] = src.read_text(encoding="utf-8")
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for path, text in expected().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append(f"{path.parent.name}/{path.name}")
            if not check:
                path.write_text(text, encoding="utf-8")
    if check and stale:
        print(f"out of date: {', '.join(stale)} (run sync_numbers.py)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
