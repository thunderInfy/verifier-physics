"""Correction 20261212T083000Z (prereg): rescore every committed record scored by run_toys_f5.false_verdict (f5,
and run_toys_a7.false_verdict, which calls it) or run_toys_ix.false_verdict, with the corrected functions ('driver
failed' / 'timeout' count as a throw; any unknown label raises), from the records alone (no reader, no Julia). Writes
out/j0/RESCORE_SCORER_HOLE.md and rescore_scorer_hole.json: per record, the false verdicts as stored and as
rescored, and every row whose flag changed.

    uv run python benchmark/ec_s4/v4/rescore_scorer_hole.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "j0"
F5_RECORDS = ("out/f5/main/toys_f5.json", "out/a7/main/toys_a7_main.json", "out/a7/toys_a7.json",
              "out/a7/f5/toys_f5_a7.json")
IX_RECORDS = ("out/ix/toys_ix_main.json", "out/ix/toys_ix.json")
IX_JULIA = "out/ix/julia_ix.json"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rescore() -> dict:
    sys.path.insert(0, str(HERE))
    import run_toys_f5 as RF  # noqa: PLC0415
    import run_toys_ix as RX  # noqa: PLC0415
    out = {}
    for rec in F5_RECORDS:
        rows = json.loads((HERE / rec).read_text())
        stored = changed = rescored = 0
        labels = {}
        diffs = []
        for x in rows:
            j = x["julia"]
            labels[j["label"] if j else None] = labels.get(j["label"] if j else None, 0) + 1
            for k in ("s6", "s4", "frozen"):
                if k not in x:
                    continue
                v = x[k]["counted"] if k != "frozen" else x[k]["reader"]
                new = RF.false_verdict(v, j)
                old = x[k].get("false")
                stored += bool(old)
                rescored += bool(new)
                if bool(old) != bool(new) or (old is None) != (new is None):
                    changed += 1
                    diffs.append({"id": x["id"], "reader": k, "verdict": v, "label": j and j["label"],
                                  "stored": old, "rescored": new})
        out[rec] = {"sha256": _sha(HERE / rec), "rows": len(rows), "julia_labels": labels, "false_stored": stored,
                    "false_rescored": rescored, "changed": changed, "diffs": diffs}
    jl = {r["id"]: r for r in json.loads((HERE / IX_JULIA).read_text())["toys"]}
    for rec in IX_RECORDS:
        d = json.loads((HERE / rec).read_text())
        stored = rescored = changed = 0
        diffs = []
        n = 0
        for w, rows in d["rows"].items():
            for x in rows:
                n += 1
                for s in ("a2", "a6"):
                    if f"false_{s}" not in x:
                        continue
                    old = x[f"false_{s}"]
                    new = RX.false_verdict(x[s], jl.get(x["id"])) if w == "ix" else None
                    stored += bool(old)
                    rescored += bool(new)
                    if old != new:
                        changed += 1
                        diffs.append({"set": w, "id": x["id"], "stack": s, "stored": old, "rescored": new})
        out[rec] = {"sha256": _sha(HERE / rec), "rows": n, "false_stored": stored, "false_rescored": rescored,
                    "changed": changed, "diffs": diffs}
    return out


def markdown(res: dict) -> str:
    L = ["# Scorer hole rescored (correction 20261212T083000Z)", "",
         "run_toys_f5.false_verdict returned None (not scored) for the Julia labels 'driver failed' and 'timeout', "
         "and run_toys_ix.false_verdict for any label it did not know, so a toy whose Julia driver died or timed out "
         "would have been silently left out of the false-verdict counts (a harness fault, not a reader fault). Both "
         "now count 'driver failed' / 'timeout' as a throw and raise on any other unknown label, as "
         "run_toys_blind1.false_verdict does. Every committed record they scored, rescored from the record alone:", "",
         "| record (sha256) | rows | Julia labels | false flags as stored (all readers of the record) | false flags rescored | flags changed |",
         "|---|---|---|---|---|---|"]
    for rec, r in res.items():
        lab = ", ".join(f"{k} {v}" for k, v in sorted(r.get("julia_labels", {}).items(), key=str)) or "(julia_ix.json)"
        L.append(f"| `{rec}` ({r['sha256'][:16]}) | {r['rows']} | {lab} | {r['false_stored']} | {r['false_rescored']} "
                 f"| {r['changed']} |")
    tot = sum(r["changed"] for r in res.values())
    L += ["", f"Flags changed in all: {tot}. " + (
        "No record holds a 'driver failed' or 'timeout' label (nor any label the rule does not know), so no count "
        "moves: every false-verdict count printed from these records (TOYS_F5.md, TOYS_A7*.md, TOYS_F5_A7.md, "
        "TOYS_IX*.md, the inventory's fault-12 / fault-10 rows, the papers' fault numbers) is unchanged."
        if tot == 0 else "Changed rows are listed in rescore_scorer_hole.json."), ""]
    return "\n".join(L) + "\n"


def main(check: bool) -> int:
    res = rescore()
    js = json.dumps(res, indent=1) + "\n"
    md = markdown(res)
    if check:
        ok = (OUT / "rescore_scorer_hole.json").read_text() == js and (OUT / "RESCORE_SCORER_HOLE.md").read_text() == md
        print("ok" if ok else "differs")
        return 0 if ok else 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "rescore_scorer_hole.json").write_text(js)
    (OUT / "RESCORE_SCORER_HOLE.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    raise SystemExit(main(ap.parse_args().check))
