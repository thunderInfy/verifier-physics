#!/usr/bin/env python3
"""Regenerate this paper's numbers.tex from the long manuscript's, and copy its generated inputs.

The workshop paper prints no result typed by hand: every number goes through \\rn{key} or \\rv{key}, and
numbers.tex here holds only the \\pnset lines of those keys, copied byte for byte (same key, value and source)
from papers/scheme-claims/numbers.tex, in that file's order. The website builds each paper directory on its own,
so nothing is \\input across directories; the generated .tex files this paper inputs are copied too.

    python3 sync_numbers.py          # rewrite numbers.tex and the copied files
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
# Generated files of the long paper that this paper \input's, copied unchanged.
COPIED = ("rusanov_excerpt.tex", "farkas_identity.tex")

USE_RE = re.compile(r"\\r[nv]\{([^}]+)\}")
COMMENT_RE = re.compile(r"(?<!\\)%.*")  # a TeX comment; \% is a percent sign
PNSET_RE =re.compile(r"^\\pnset\{([^}]+)\}")


def used_keys() -> set[str]:
    """Every key a .tex file of this directory prints with \\rn or \\rv (numbers.tex itself excluded)."""
    keys: set[str] = set()
    for tex in sorted(HERE.glob("*.tex")):
        if tex.name == NUMBERS.name or tex.name in COPIED:
            continue
        text = "\n".join(COMMENT_RE.sub("", line) for line in tex.read_text(encoding="utf-8").splitlines())
        keys.update(USE_RE.findall(text))
    for name in COPIED:
        keys.update(USE_RE.findall((LONG / name).read_text(encoding="utf-8")))
    return keys


def long_lines() -> dict[str, str]:
    """key -> its \\pnset line in the long paper's numbers.tex (insertion order = file order)."""
    out: dict[str, str] = {}
    for line in LONG_NUMBERS.read_text(encoding="utf-8").splitlines():
        m = PNSET_RE.match(line)
        if m:
            out[m.group(1)] = line
    return out


def render() -> str:
    keys = used_keys()
    lines = long_lines()
    missing = sorted(keys - lines.keys())
    if missing:
        raise SystemExit(f"sync_numbers.py: keys not in {LONG_NUMBERS.name} of the long paper: {missing}")
    return "".join(line + "\n" for key, line in lines.items() if key in keys)


def expected() -> dict[Path, str]:
    files = {NUMBERS: render()}
    for name in COPIED:
        files[HERE / name] = (LONG / name).read_text(encoding="utf-8")
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for path, text in expected().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            stale.append(path.name)
            if not check:
                path.write_text(text, encoding="utf-8")
    if check and stale:
        print(f"out of date: {', '.join(stale)} (run sync_numbers.py)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
