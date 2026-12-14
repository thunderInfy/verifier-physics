"""Write (or check) the table of section 9 of PREREG-10ii.md from the files themselves.

Usage: uv run python research/next-paper/g1enc-referee/arm-10ii/fill_table.py [--check]

The table sits between the markers `<!-- fixed inputs begin -->` and `<!-- fixed inputs end -->` (on first use it
replaces the line FIXED-INPUTS-TABLE). One row per registered path (`stage_10ii.FILES`, `stage_10ii.LISTINGS`), in the
form stage_run.ROW reads: | `path` (what) | `sha256` |.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage_10ii as S  # noqa: E402

WHAT = {"prompt.md": "the referee brief", "key.json": "the answer key", "MANIFEST.json": "the builder's manifest",
        "build_10ii.py": "the builder", "extract_10ii.py": "writes sources/", "lmp_sources.py": "its helper",
        "stage_10ii.py": "the stager", "score_10ii.py": "the scorer", "PROVENANCE.md": "the provenance",
        "common/": "listing hash, shared by both bundles", "bundles/b10p/": "listing hash, bundle P",
        "bundles/b10f/": "listing hash, bundle F", "sources/": "listing hash, the accepted Lean files"}
BEGIN, END = "<!-- fixed inputs begin -->", "<!-- fixed inputs end -->"


def table() -> str:
    have = S.actual()
    rows = [f"| `{k}` ({WHAT[k]}) | `{have[k]}` |" for k in (*S.FILES, *S.LISTINGS)]
    return "\n".join([BEGIN, "", "| path | sha256 |", "|---|---|", *rows, "", END])


def main() -> int:
    text = S.PREREG.read_text()
    new = table()
    if BEGIN in text:
        out = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda m: new, text, flags=re.S)
    else:
        assert text.count("FIXED-INPUTS-TABLE") == 1
        out = text.replace("FIXED-INPUTS-TABLE", new)
    if "--check" in sys.argv:
        print("ok" if out == text else "differs")
        return 0 if out == text else 1
    S.PREREG.write_text(out)
    print(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
