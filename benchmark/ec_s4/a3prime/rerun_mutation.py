"""A3' draft: the mutation review rounds rerun on the draft reader (round-2 generator, unchanged; round-2 seeds:
GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C; no other option), and the counts next to round 2 and the
refreeze rerun (review_r3), with every per-case verdict change against the refreeze rerun.

    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py run --batch A --out W/r2_A.jsonl    # B, C likewise
    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py counts --work W

`counts` writes benchmark/ec_s4/a3prime/rerun/mutation/{COUNTS.md, cases_<B>.jsonl}.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draft_env  # noqa: E402,F401  (the draft reader under the reader's module names)

R2 = HERE.parent / "review_r2"
R3 = HERE.parent / "review_r3"
OUT = HERE / "rerun" / "mutation"
sys.path.insert(0, str(R2))
sys.path.insert(0, str(R3))
import r2_run  # noqa: E402
import make_counts as MC  # noqa: E402  (review_r3: row(), slim(), round2_summary(); only read)


def reason_class(r):
    return (r or "").split(":")[0]


def counts(work: Path):
    OUT.mkdir(parents=True, exist_ok=True)
    tree = draft_env.DRAFT
    import tripwire_a3 as TW
    h = TW.A2.files_tree_hash(tree)
    r2 = MC.round2_summary()
    L = ["# EC s4 A3' DRAFT: mutation rerun on the draft reader (raw counts)", "",
         "Generator `benchmark/ec_s4/review_r2/` unchanged, round-2 seeds (GEN_SEED 20261211 for A and B, GEN_SEED_C "
         f"20261213 for C), no other option. Reader: the A3' draft, benchmark/ec_s4/a3prime/reader, files tree {h} "
         "(NOT frozen). Reader only (no package tripwire), as in round 2 and the refreeze rerun.", "",
         "    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py run --batch A --out W/r2_A.jsonl   # B, C",
         "    uv run python benchmark/ec_s4/a3prime/rerun_mutation.py counts --work W", "",
         "| batch | run | cases | non-EC (not EC + error) | REFUTED / UNKNOWN on non-EC | EC | VERIFIED / UNKNOWN on EC "
         "| false V | false R | crash |", "|---|---|---|---|---|---|---|---|---|---|"]
    moved_sections = []
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        (OUT / f"cases_{b}.jsonl").write_text("".join(json.dumps(MC.slim(c)) + "\n" for c in cases))
        old = [json.loads(x) for x in (R3 / f"cases_{b}.jsonl").read_text().splitlines()]
        L.append(f"| {b} | round 2 | " + " | ".join(r2[b][:8]) + " |")
        ref = [{"truth": {"label": c["truth"]}, "reader": {"verdict": c["verdict"]}, "outcome": c["outcome"]}
               for c in old]
        L.append(f"| {b} | refreeze (review_r3) | " + " | ".join(MC.row(ref)) + " |")
        L.append(f"| {b} | A3' draft | " + " | ".join(MC.row(cases)) + " |")
        byid = {c["id"]: c for c in old}
        assert len(byid) == len(cases) and all(c["id"] in byid for c in cases), "case lists differ"
        moves = collections.Counter()
        examples = {}
        for c in cases:
            o = byid[c["id"]]
            nv, nr = c["reader"]["verdict"], c["reader"]["reason"]
            if (o["verdict"], o["reason"]) != (nv, nr):
                key = (c["truth"]["label"], o["verdict"], reason_class(o["reason"]), nv, reason_class(nr))
                moves[key] += 1
                examples.setdefault(key, (c["id"], o["reason"], nr))
        sec = [f"## Batch {b}: per-case changes against the refreeze rerun ({sum(moves.values())} of {len(cases)})",
               "", "| truth | refreeze verdict | refreeze reason | A3' verdict | A3' reason | cases | example (id: old -> "
               "new reason) |", "|---|---|---|---|---|---|---|"]
        for key, n in sorted(moves.items(), key=lambda kv: -kv[1]):
            ex = examples[key]
            sec.append(f"| {' | '.join(key)} | {n} | {ex[0]}: {(ex[1] or '')[:60]} -> {(ex[2] or '')[:90]} |")
        moved_sections += sec + [""]
    L.append("")
    sections = []
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        sections += [f"## Batch {b} ({len(cases)} cases)", "", r2_run.freeze_md(cases)]
    (OUT / "COUNTS.md").write_text("\n".join(L) + "\n" + "\n".join(moved_sections) + "\n" + "\n".join(sections))
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "counts"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase == "run":
        r2_run.main(["--batch", a.batch, "--out", a.out])
        draft_env.check()
        assert r2_run._reader is not None and Path(r2_run._reader.__file__).resolve().parent == draft_env.DRAFT
        print(f"reader used: {r2_run._reader.__file__}")
    else:
        counts(Path(a.work))
