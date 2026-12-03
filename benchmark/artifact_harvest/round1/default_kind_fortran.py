"""EXPLORATORY: Fortran entries whose recorded literal is a default-kind (single precision) real.

    uv run python benchmark/artifact_harvest/round1/default_kind_fortran.py [--loader LOADER_S6.jsonl] [--json OUT]

Not pinned and not part of any verdict. Reads the landed adjudicated records (benchmark/artifact_harvest/extracted/
<chunk>/adjudicated.json). An entry counts when its artifact has type_T true, its file ends in .f, .f90, .F90, .f77,
.F or .for, and its recorded text holds at least one real literal (a number with a decimal point or an exponent)
that has no kind suffix (`_dp`, `_wp`, `_rk`, `_8`, any `_name`) and no exponent letter d/D. Such a literal is a
default-kind real in Fortran even when it is assigned to a double (real(0.1, kind=dp) is the classic case). With
--loader, each listed entry also shows the loader row of its artifact at S = 6 (run_round1.py's loader_S6.jsonl).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTRACTED = HERE.parent / "extracted"
FORTRAN = re.compile(r"\.(f|f90|F90|f77|F|for)$")
# a numeric literal: mantissa, optional exponent, optional kind suffix; not preceded by a name character
LITERAL = re.compile(r"(?<![\w.])(\d+\.\d*|\.\d+|\d+)(?:([eEdD])([+-]?\d+))?(_\w+)?(?![\w])")
HEADING = "intended table, not what the code computes"
NOTE = ("the code computes the single-precision value; the relative difference (~1e-8 for 0.1) is inside the S=6 box, "
        "may fall outside at S=10")


def default_kind_literals(text: str) -> list:
    """The real literals of text with no kind suffix and no d/D exponent."""
    out = []
    for m in LITERAL.finditer(text):
        mant, exp_letter, _, kind = m.groups()
        is_real = "." in mant or exp_letter is not None
        if is_real and kind is None and exp_letter not in ("d", "D"):
            out.append(m.group(0))
    return out


def scan(extracted: Path = EXTRACTED) -> list:
    rows = []
    for p in sorted(extracted.glob("*/adjudicated.json")):
        rec = json.loads(p.read_text())
        for reg in rec.get("regions") or []:
            for a in reg.get("artifacts") or []:
                if not a.get("type_T"):
                    continue
                for e in a.get("entries") or []:
                    if not FORTRAN.search(str(e.get("file") or "")):
                        continue
                    lits = default_kind_literals(str(e.get("text") or ""))
                    if lits:
                        rows.append({"repository": rec.get("repository"), "chunk": p.parent.name,
                                     "artifact_id": a.get("artifact_id"), "pos": e.get("pos"), "text": e.get("text"),
                                     "literals": lits, "file": e.get("file"), "line": e.get("line"),
                                     "computed": e.get("computed")})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--loader")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    rows = scan()
    if a.loader:
        lrow = {}
        for x in Path(a.loader).read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                lrow[(r.get("chunk"), r.get("artifact_id"))] = r.get("row")
        for r in rows:
            r["loader_row_S6"] = lrow.get((r["chunk"], r["artifact_id"]), "(not in loader output)")
    per = Counter(r["repository"] for r in rows)
    out = ["# EXPLORATORY: default-kind Fortran real literals in the adjudicated T entries", "",
           "Not pinned; no verdict changes. Command: `uv run python "
           "benchmark/artifact_harvest/round1/default_kind_fortran.py" + (" --loader <out>/loader_S6.jsonl" if a.loader
                                                                          else "") + "`.", "",
           f"## {HEADING}", "", NOTE, "", "| repository | entries |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in sorted(per.items())]
    out += [f"| all | {len(rows)} |", ""]
    head = ["repository", "chunk", "artifact", "pos", "text", "default-kind literals", "file:line", "computed"]
    if a.loader:
        head.append("loader row (S=6)")
    out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        cells = [r["repository"], r["chunk"], r["artifact_id"], r["pos"], f"`{r['text']}`",
                 ", ".join(f"`{x}`" for x in r["literals"]), f"{r['file']}:{r['line']}", r["computed"]]
        if a.loader:
            cells.append(r["loader_row_S6"])
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |")
    if a.json:
        Path(a.json).write_text(json.dumps({"heading": HEADING, "note": NOTE, "per_repository": dict(sorted(per.items())),
                                            "total": len(rows), "entries": rows}, indent=1, sort_keys=True) + "\n")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
