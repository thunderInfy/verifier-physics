"""Write the seeded-referee study's referee brief (PREREG.md section 11), or refuse.

Usage:
  uv run python research/next-paper/seeded-referee/referee_prompt.py [--out <file>] [--check]

The brief is arm S's `../fresh-writer/referee-prompt.md` (read only; sha256 checked: ARM_S_SHA256) with DIFF applied,
and nothing else: each issue of the output schema gets a `site` (`slot`, `lean_term`), and one paragraph after the
schema defines the four slot kinds (SLOT_LIST), asks for the smallest Lean subterm that contains everything objected
to, copied verbatim from part 1, and caps the issues at 3 per unit. `{N}` and the 29-row unit table stay as arm S has them; the bundle builder
fills them per bundle, as in arm S. DIFF is PREREG.md section 11's diff block verbatim (test_referee_prompt.py).

Without --out it writes `referee-prompt.md` beside this script; --check writes nothing and refuses unless the
committed file is what this script writes. Prints the output's sha256. Stdlib only.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARM_S = HERE.parent / "fresh-writer" / "referee-prompt.md"
ARM_S_SHA256 = "bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77"   # PREREG-S section 15, since A''
OUT = HERE / "referee-prompt.md"

SLOT_LIST = """\
- `parameters`: the binder block;
- `hypothesis`: one hypothesis;
- `body`: the conclusion;
- `negation`: whether the statement begins with `¬`.
"""
SLOTS = ("parameters", "hypothesis", "body", "negation")

# PREREG.md section 11, the whole diff against arm S's referee-prompt.md (verbatim; test_referee_prompt checks it)
DIFF = """\
@@ referee-prompt.md l.144-144 @@
-          "lean_quote": "the Lean text, with file:line"
+          "lean_quote": "the Lean text, with file:line",
+          "site": {"slot": "parameters | hypothesis | body | negation", "lean_term": "Lean text, verbatim from part 1"}
@@ referee-prompt.md l.154-154 @@
 ```
+
+Each issue's `site` says where it is in part 1. Its `slot` is one of:
+
+- `parameters`: the binder block;
+- `hypothesis`: one hypothesis;
+- `body`: the conclusion;
+- `negation`: whether the statement begins with `¬`.
+
+As its `lean_term`, quote the smallest Lean subterm that contains everything you object to, copied verbatim from part 1.
+List at most 3 issues per unit.
"""


class Refused(Exception):
    pass


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def parse_diff(diff: str = DIFF) -> list[tuple[int, int, list[tuple[str, str]]]]:
    """[(first line, last line, [(op, text)])] of a diff whose hunks are headed `@@ referee-prompt.md l.A-B @@`."""
    hunks: list[tuple[int, int, list[tuple[str, str]]]] = []
    for line in diff.splitlines():
        m = re.fullmatch(r"@@ referee-prompt\.md l\.(\d+)-(\d+) @@", line)
        if m:
            hunks.append((int(m.group(1)), int(m.group(2)), []))
        elif line[:1] in (" ", "-", "+") and hunks:
            hunks[-1][2].append((line[0], line[1:]))
        elif line == "":
            raise Refused("an empty diff line (write an added blank line as `+`)")
        else:
            raise Refused(f"diff line not understood: {line!r}")
    return hunks


def apply_diff(text: str, diff: str = DIFF) -> str:
    """The diff applied, refusing unless every context and removed line is the input's line at its place, each hunk's
    old lines are exactly its header's range, and the hunks are in order without overlap."""
    lines = text.split("\n")
    out: list[str] = []
    at = 0
    for a, b, ops in parse_diff(diff):
        old = [t for op, t in ops if op != "+"]
        if a <= at or b - a + 1 != len(old):
            raise Refused(f"hunk l.{a}-{b}: out of order or {len(old)} old lines")
        if lines[a - 1:b] != old:
            raise Refused(f"hunk l.{a}-{b}: the input's lines are not the diff's")
        out += lines[at:a - 1] + [t for op, t in ops if op != "-"]
        at = b
    return "\n".join(out + lines[at:])


def referee_prompt() -> bytes:
    raw = ARM_S.read_bytes()
    if sha256(raw) != ARM_S_SHA256:
        raise Refused(f"arm S referee-prompt.md sha256 {sha256(raw)} is not {ARM_S_SHA256}")
    out = apply_diff(raw.decode())
    if SLOT_LIST not in out:
        raise Refused("the output does not hold SLOT_LIST verbatim")
    if out.count("{N}") != 1:
        raise Refused("the output must hold exactly one {N}")
    return out.encode()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        data = referee_prompt()
        if a.check:
            if not OUT.is_file() or OUT.read_bytes() != data:
                raise Refused(f"{OUT.name} is not what this script writes")
            print(f"{OUT.name} is what this script writes: sha256 {sha256(data)}")
            return 0
        out = (a.out or OUT).resolve()
        if HERE.parent / "fresh-writer" in out.parents:
            raise Refused("never writes under the frozen fresh-writer/ tree")
        out.write_bytes(data)
        print(f"wrote {out}: sha256 {sha256(data)} (input arm S referee-prompt.md {ARM_S_SHA256[:12]}...)")
        return 0
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
