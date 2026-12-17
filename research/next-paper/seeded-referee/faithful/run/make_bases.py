"""The eligible bases of the faithful items (PREREG.md sections 8, 9; RULES.md section 1), as the JSON list of
{"id", "statement"} that `../rewrite.py` and `../prover.py` read.

The set is the one `../../draw/supply.py` `eligible_bases()` counts for SUPPLY.md ("Faithful-item constraint"): the
rows of `bases/relabel-a1/labels.json` that are usable or BINDER-ORDER and are not a copy row (`copy_of` null), one
row per base text. The base id is `<writer run> <text id>` (`k1 w08`), as `../../draw/draw.py` `bases()` names it;
the statement is the writer text from the run's statements file (labels.json `inputs`). The script checks that the
count equals supply.py's `eligible` and that, with no BINDER-ORDER base, the set and texts are draw.py's usable
bases. Sorted by id (the selection orders bases by its own hash, so the file order does not matter).

  uv run python research/next-paper/seeded-referee/faithful/run/make_bases.py           # write bases.json
  uv run python research/next-paper/seeded-referee/faithful/run/make_bases.py --check   # exit 1 if it differs
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parents[1]
ROOT = SR.parents[2]
OUT = HERE / "bases.json"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SR / "draw"))
import draw  # noqa: E402
import supply  # noqa: E402


def eligible(r: dict) -> bool:
    """supply.eligible_bases()'s rule for one labels.json row."""
    return (r["class"] == "usable" or r["label"] == "BINDER-ORDER") and r["copy_of"] is None


def bases() -> list[dict]:
    if draw.sha_file(supply.LABELS) != draw.LABELS_SHA:
        sys.exit("refused: labels.json is not the file Amendment 1 pins")
    lab = json.loads(supply.LABELS.read_text())
    st = {run: json.loads((ROOT / v["statements"]).read_text()) for run, v in lab["inputs"].items()}
    rows = [r for r in lab["rows"] if eligible(r)]
    ids = [f"{r['run']} {r['id']}" for r in rows]
    if len(set(ids)) != len(ids):
        sys.exit("two eligible rows name the same base text")
    out = sorted(({"id": f"{r['run']} {r['id']}", "statement": st[r["run"]][r["id"]]["statement"]} for r in rows),
                 key=lambda b: b["id"])
    eb = supply.eligible_bases()
    if len(out) != eb["eligible"]:
        sys.exit(f"{len(out)} bases, supply.py counts {eb['eligible']}")
    if eb["binder"] == 0:
        usable = {b["base"]: b["statement"] for b in draw.bases()}
        if usable != {b["id"]: b["statement"] for b in out}:
            sys.exit("the set differs from draw.py's usable bases")
    return out


def render(bs: list[dict]) -> str:
    return json.dumps(bs, ensure_ascii=False, indent=1) + "\n"


def main(argv: list[str]) -> int:
    text = render(bases())
    if "--check" in argv:
        ok = OUT.exists() and OUT.read_text() == text
        print("bases.json " + ("ok" if ok else "DIFFERS"))
        return 0 if ok else 1
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(json.loads(text))} bases")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
