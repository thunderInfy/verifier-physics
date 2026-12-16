"""Leak check of B1's clean-room input: fail if the brief or any staged file (path or bytes) names what B1 must not
know.

B1 is written blind (PREREG.md section 10): it never sees the faithful-item rule file or the planting rules. So the
brief and every staged file must not mention the study's atoms, planting, plants, mutation operators, the faithful
rewrite families, the rule file, the word "seeded", the study's hypotheses, or any file of the study other than what
is staged. The faithful-item rule file is committed after B1 is pinned; it may not use a rewrite outside F1-F6 as
listed in check_examples.py.

What is scanned: the brief (with its one referee-prompt placeholder line left out while unfilled, see below; or
filled with the prompt's text when --referee-prompt is given), and every file stage_b1.plan() stages, both its
/work path and its bytes. A hit is any match of FORBIDDEN (case-insensitive regular expressions, listed with the
reason for each). The unfilled placeholder names the prompt's repository path, which holds a forbidden word; that is
why it is left out of the scan, and why stage_b1.py refuses to stage while it is unfilled.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/b1/check_brief_leaks.py                # print the result
  uv run python research/next-paper/seeded-referee/b1/check_brief_leaks.py --write        # write the .out.txt
  uv run python research/next-paper/seeded-referee/b1/check_brief_leaks.py --check        # exit 1 if it drifts
  ... --referee-prompt PATH                                    # scan the brief filled with that prompt
Exit 1 on any hit.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import stage_b1 as SB  # noqa: E402

OUT = HERE / "check_brief_leaks.out.txt"

# (pattern, why). Word boundaries where a short word would hit ordinary text.
FORBIDDEN = [
    (r"\batoms?\b", "the study's atoms"),
    (r"\bplant", "planting / plants / planted"),
    (r"\bmutat|\bmutant", "mutation operators, mutants"),
    (r"\bseed", "seeded (and any seed)"),
    (r"faithful", "the faithful items"),
    (r"rewrite (rule|famil)|rule file|rules file", "the faithful rewrite rules and their file"),
    (r"\bF[1-6]\b", "the family labels"),
    (r"vacuous", "family F3 (vacuous binders)"),
    (r"\bbeta\b|β[- ]?(reduc|redex|conv)|eta-(reduc|expan)|beta-?reduc|\bredex",
     "family F4 (beta-reduced lambdas); the spec format's `beta_10` and the library's type variable `β` are no hit"),
    (r"conjunct order|order of (the )?conjuncts|order-negation|negation flip", "families F5, F6"),
    (r"\bclamp", "family F2 (clamp forms)"),
    (r"sqrt\s*\(\s*x\s*\^\s*2\s*\)\s*(<->|↔|=)|\|x\|\s*(<->|↔|=)", "family F1 written as an equivalence"),
    (r"false[ -]alarm|non-?inferior|mcnemar|baseline|judge?ment|keeps? quiet|catch(es)? rate|\bcatch",
     "the study's hypotheses and measures"),
    (r"\btargets?\b|\bdecoys?\b|\banchor\b|\bstrat(um|a)\b", "the study's item classes"),
    (r"\bcensus\b|\bprobe\b|prereg|preregist|\bstudy\b|\bQ-[ab]\b", "the study and its records"),
    (r"seeded-referee|fresh-writer|g1enc|arm[- ]?10|10\.ii|\barm S\b|research/next-paper|next-paper",
     "files and arms of the study (only staged files may be named)"),
]
_RX = [(re.compile(p, re.IGNORECASE), why) for p, why in FORBIDDEN]


def scan(name: str, text: str) -> list[str]:
    hits = []
    for rx, why in _RX:
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            hits.append(f"{name}:{line}: {m.group()!r} ({why})")
    return hits


def brief_text(filled: bytes) -> str:
    """The brief as scanned: the unfilled placeholder's line left out."""
    text = filled.decode()
    return "\n".join(l for l in text.split("\n") if SB.PLACEHOLDER not in l)


def scan_all(files: dict[str, bytes], filled_brief: bytes) -> list[str]:
    hits = scan("brief", brief_text(filled_brief))
    for rel, data in files.items():
        hits += scan(f"path /work/{rel}", f"/work/{rel}")
        hits += scan(f"/work/{rel}", data.decode("utf-8", errors="replace"))
    return hits


def report(files: dict[str, bytes], filled: bytes, prompt: Path | None) -> tuple[str, list[str]]:
    hits = scan_all(files, filled)
    L = ["# check_brief_leaks.py output (written by `check_brief_leaks.py --write`; do not edit)", "",
         "Forbidden patterns (case-insensitive):"]
    L += [f"- `{p}`: {why}" for p, why in FORBIDDEN]
    placeholder = SB.PLACEHOLDER in filled.decode()
    L += ["", "Scanned (sha256, item):",
          f"{hashlib.sha256(filled).hexdigest()}  brief-b1-cleanroom.md"
          + (" (referee-prompt placeholder UNFILLED: its line is left out of the scan; stage_b1.py refuses to stage "
             "until it is filled)" if placeholder else f" filled with {prompt}")]
    for rel, data in files.items():
        L.append(f"{hashlib.sha256(data).hexdigest()}  /work/{rel} (path and bytes)")
    L += ["", f"hits: {len(hits)}"] + [f"- {h}" for h in hits]
    return "\n".join(L) + "\n", hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--referee-prompt", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files = SB.plan()
    filled = SB.brief(a.referee_prompt)
    text, hits = report(files, filled, a.referee_prompt)
    if a.write:
        OUT.write_text(text)
    elif a.check:
        if not OUT.exists() or OUT.read_text() != text:
            print(f"out of date: {OUT.name}")
            return 1
    else:
        sys.stdout.write(text)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
