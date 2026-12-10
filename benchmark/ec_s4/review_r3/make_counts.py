"""EC s4 refreeze: the A+B+C mutation rerun (ADDENDUM_READER_2.md B1) tabulated in round 2's COUNTS.md format, next
to round 2's summary row per batch. Raw counts only, no interpretation.

    uv run python benchmark/ec_s4/review_r2/r2_run.py --batch A --out W/r2_A.jsonl     # and B, C (same seeds)
    uv run python benchmark/ec_s4/review_r3/make_counts.py --work W

Writes cases_<B>.jsonl (one slim row per case: id, group, seed, ops, desc, ground-truth label, reader verdict /
reason / tags / re-check, outcome) and COUNTS.md into this directory. Round 2's files are not touched.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R2 = HERE.parent / "review_r2"
ROOT = HERE.parents[2]
sys.path.insert(0, str(R2))
sys.path.insert(0, str(HERE.parent / "reader"))
import r2_run  # noqa: E402

FROZEN = "ad8d00613b9ec0cf799cd4788fedfffb4334794b"
OUTCOMES = ("false_verified", "false_refuted")


def slim(c):
    rd = c["reader"]
    return {"id": c["id"], "group": c["group"], "seed": c["seed"], "ops": c["ops"], "desc": c["desc"],
            "truth": c["truth"]["label"], "verdict": rd["verdict"], "reason": rd["reason"], "tags": rd["tags"],
            "recheck_ok": rd.get("recheck_ok"), "outcome": c["outcome"]}


def round2_summary():
    """batch -> the round-2 'Summary for the freeze' row (strings)."""
    text = (R2 / "COUNTS.md").read_text()
    sec = text.split("## Summary for the freeze", 1)[1]
    rows = {}
    for line in sec.splitlines():
        m = re.match(r"^\| ([ABC]) \| (.+) \|$", line)
        if m:
            rows[m.group(1)] = [x.strip() for x in m.group(2).split("|")]
    return rows


def row(cases):
    non = [c for c in cases if c["truth"]["label"] in ("not EC", "error")]
    ec = [c for c in cases if c["truth"]["label"] == "EC"]
    def n(xs, v):
        return sum(c["reader"]["verdict"] == v for c in xs)
    return [str(len(cases)), str(len(non)), f"{n(non, 'REFUTED')} / {n(non, 'UNKNOWN')}", str(len(ec)),
            f"{n(ec, 'VERIFIED')} / {n(ec, 'UNKNOWN')}",
            str(sum(c["outcome"] == "false_verified" for c in cases)),
            str(sum(c["outcome"] == "false_refuted" for c in cases)), str(sum(c["reader"]["verdict"] == "CRASH"
                                                                              for c in cases))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="directory with r2_<B>.jsonl from r2_run.py --out")
    a = ap.parse_args()
    work = Path(a.work)
    tree = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD:benchmark/ec_s4/reader"], capture_output=True,
                          text=True).stdout.strip()
    r2 = round2_summary()
    L = ["# EC s4 mutation rerun after the refreeze: counts (raw, before any interpretation)", "",
         "ADDENDUM_READER_2.md B1. Generator: `benchmark/ec_s4/review_r2/` unchanged, the round-2 seeds (GEN_SEED",
         "20261211 for A and B, GEN_SEED_C 20261213 for C), no other option. Reader tree `HEAD:benchmark/ec_s4/reader` = "
         f"{tree} ({'the frozen tree of ADDENDUM_READER_2.md' if tree == FROZEN else 'NOT the frozen tree ' + FROZEN}).",
         "Commands:", "",
         "    uv run python benchmark/ec_s4/review_r2/r2_run.py --batch A --out W/r2_A.jsonl   # B, C likewise",
         "    uv run python benchmark/ec_s4/review_r2/r2_run.py --retabulate W/r2_A.jsonl --markdown A.md",
         "    uv run python benchmark/ec_s4/review_r3/make_counts.py --work W", "",
         "Per-case rows: `cases_<batch>.jsonl`.", "",
         "## Next to round 2 (round 2: the 'Summary for the freeze' table of review_r2/COUNTS.md)", "",
         "| batch | run | cases | non-EC (not EC + error) | REFUTED / UNKNOWN on non-EC | EC | VERIFIED / UNKNOWN on EC "
         "| false V | false R | crash |", "|---|---|---|---|---|---|---|---|---|---|"]
    sections = []
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        (HERE / f"cases_{b}.jsonl").write_text("".join(json.dumps(slim(c)) + "\n" for c in cases))
        old = r2[b]
        L.append(f"| {b} | round 2 | " + " | ".join(old[:8]) + " |")
        L.append(f"| {b} | refreeze | " + " | ".join(row(cases)) + " |")
        s = r2_run.summary(cases)
        sections += [f"## Batch {b} ({len(cases)} cases)", "", r2_run.freeze_md(cases), r2_run.render_md(s, cases)]
    L.append("")
    (HERE / "COUNTS.md").write_text("\n".join(L) + "\n" + "\n".join(sections))


if __name__ == "__main__":
    main()
