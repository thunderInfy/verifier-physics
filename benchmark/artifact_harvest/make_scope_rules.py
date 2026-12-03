"""Write benchmark/artifact_harvest/briefs/scope_rules.md, the scope rules given verbatim to every extractor and
adjudicator session (benchmark/ARTIFACT_PREREG.md, section 12, 2026-12-03 PIN extraction).

Content, all copied verbatim from benchmark/ARTIFACT_PREREG.md: a one-line header, then section 1.3 (heading and
body), then the two section-12 dated lines that begin "2026-12-03 Scope cases" and "2026-12-03 Step code".
The script refuses if either dated line is missing or occurs more than once.

Usage: uv run python benchmark/artifact_harvest/make_scope_rules.py [--write]
Without --write it checks that scope_rules.md matches.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE.parent / "ARTIFACT_PREREG.md"
OUT = HERE / "briefs" / "scope_rules.md"
HEADER = ("# Scope rules (copied verbatim from the preregistration, benchmark/ARTIFACT_PREREG.md: section 1.3 and two "
          "dated lines of section 12)\n")
DATED_HEADING = "## 12. Dated lines\n"
LINE_PREFIXES = ("- 2026-12-03 Scope cases", "- 2026-12-03 Step code")


def section_1_3(text: str) -> str:
    start = text.index("\n### 1.3 ") + 1
    end = text.index("\n### 1.4 ", start) + 1
    return text[start:end].rstrip("\n") + "\n"


def dated_line(text: str, prefix: str) -> str:
    dated = text.split(DATED_HEADING, 1)[1]
    found = [ln for ln in dated.splitlines() if ln.startswith(prefix)]
    if len(found) != 1:
        raise SystemExit(f"expected exactly one section-12 line starting {prefix!r}, found {len(found)}")
    return found[0] + "\n"


def render(text: str) -> str:
    return HEADER + "\n" + section_1_3(text) + "\n" + "".join(dated_line(text, p) for p in LINE_PREFIXES)


def main(argv: list[str]) -> int:
    out = render(DOC.read_text())
    if "--write" in argv:
        OUT.write_text(out)
        print(f"wrote {OUT.relative_to(HERE.parent.parent)}")
        return 0
    if OUT.read_text() != out:
        print("scope_rules.md differs from a fresh build")
        return 1
    print("scope_rules.md matches")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
