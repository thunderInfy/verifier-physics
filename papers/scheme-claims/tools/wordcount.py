"""Words per section of a .tex file, counted as `wc -w` counts them (whitespace-separated tokens, markup, table rows
and comment lines included, so the numbers run a little high for prose).

Usage:
  uv run python papers/scheme-claims/tools/wordcount.py [FILE.tex] [--sub]

Prints one line per \\section (with --sub also per \\subsection), the abstract, the main body (from
\\begin{abstract} to \\appendix) and the appendices (from \\appendix to the bibliography). The preamble and the
title are not counted. FILE defaults to main.tex next to this directory.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def count(tex: str, sub: bool = False) -> list[tuple[str, int]]:
    body = tex[tex.index("\\begin{abstract}"):].split("\\bibliographystyle")[0]
    main, _, app = body.partition("\\appendix")
    rows = []
    for part, name in ((main, "main body"), (app, "appendices")):
        heads = list(re.finditer(r"^\\(section|subsection)\*?\{((?:[^{}]|\{[^{}]*\})*)\}", part, re.M))
        heads = [h for h in heads if sub or h.group(1) == "section"]
        cuts = [0] + [h.start() for h in heads] + [len(part)]
        titles = ["abstract" if name == "main body" else "(before the first appendix)"] + [
            ("  " if h.group(1) == "subsection" else "") + h.group(2) for h in heads]
        rows += [(t, len(part[a:b].split())) for t, a, b in zip(titles, cuts, cuts[1:]) if part[a:b].strip()]
        rows.append((f"TOTAL {name}", len(part.split())))
    return rows


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = Path(args[0]) if args else Path(__file__).resolve().parent.parent / "main.tex"
    for title, n in count(path.read_text(), "--sub" in sys.argv):
        print(f"{n:7d}  {title}")
