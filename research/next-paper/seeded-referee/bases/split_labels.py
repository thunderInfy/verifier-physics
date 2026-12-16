"""Label a writer run whose one-batch Lean run fails (leanrun.BatchFailed), by splitting the batch around the texts
that make it fail. The pinned harness is not changed: every batch is `harness/equiv.py` itself (its CLI, default
budget, the same obligations and proofs); only the set of texts per call differs.

Why: on 2026-12-16 the one-batch runs of k2 and k3 failed with "Lean did not reach elab_u<i>n (no error of its own,
no axiom report)". The text's N1 rewrite does not elaborate (a lifted `Fin 1 → ℝ` state under a body written for
real states), and this Lean prints that error as `error(lean.synthInstanceFailed): ...`, which leanrun's error reader
(`:(\\d+):(\\d+): error: ?`) does not match, so leanrun reads the theorem as never reached and fails the whole run.
Each theorem of a batch is checked on its own (Lean's heartbeat cap is per declaration), so the other texts' verdicts
do not depend on which texts share their batch.

Procedure, mechanical: run equiv.py on the run's texts; on a FAILED RUN, take the obligation it names, map its unit
index to the text (equiv.run numbers the unit keys in sorted order), set that text (its whole stage-manifest group)
aside, and run again on the rest, until a run succeeds. Then run equiv.py on each text set aside, alone: if it fails
alone too, its failure is its own (no verdict: it is labelled HARNESS_ERROR in labels.py). Inputs and outputs, under
lean/<run>/: statements.labelled.json and stage-manifest.labelled.json (the run's files without the texts set aside,
what equiv.json was computed from), equiv.json, equiv-errors.json, and per text set aside alone/<id>/ (its
statements.json, stage-manifest.json and the equiv.py output); batches.json records every call and its result.

Usage (from the repository root): uv run python research/next-paper/seeded-referee/bases/split_labels.py <run>
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SR / "harness"))
import equiv as E  # noqa: E402  (load_statements and DATA only: the same key order equiv.run uses)

EQUIV = SR / "harness" / "equiv.py"


def subset(statements: dict, manifest: dict, ids: list[str]) -> tuple[dict, dict]:
    st = {w: statements[w] for w in statements if w in ids}
    man = {"duplicates": {w: manifest["duplicates"][w] for w in ids},
           "ids": {w: manifest["ids"][w] for w in ids},
           "input_sha256": {w: manifest["input_sha256"][w] for w in ids}}
    return st, man


def dump(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def equiv(st_path: Path, man_path: Path, out: Path, errors: Path) -> tuple[int, str]:
    r = subprocess.run(["uv", "run", "python", str(EQUIV), "--statements", str(st_path), "--ids", str(man_path),
                        "--out", str(out), "--errors", str(errors)], cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def culprit(msg: str, st_path: Path, man_path: Path) -> str:
    """The writer id of the text whose obligation the FAILED RUN message names."""
    m = re.search(r"Lean did not reach (\S+)", msg) or re.search(r"before the first theorem of a continuation \((\S+)\)",
                                                                   msg)
    if not m:
        sys.exit(f"refused: a failure this script does not handle: {msg}")
    idx = int(re.search(r"u(\d{3})", m.group(1)).group(1))
    refs = json.loads((E.DATA / "references.json").read_text())["references"]
    st, bad = E.load_statements(st_path, man_path, refs)
    return st[sorted(st)[idx]]["id"]


def main(run: str) -> int:
    src = HERE / "runs" / run
    out = HERE / "lean" / run
    out.mkdir(parents=True, exist_ok=True)
    statements = json.loads((src / "statements.json").read_text())
    manifest = json.loads((src / "stage-manifest.json").read_text())
    keep = sorted(manifest["ids"])
    aside, calls = [], []
    while True:
        st, man = subset(statements, manifest, keep)
        sp, mp = out / "statements.labelled.json", out / "stage-manifest.labelled.json"
        sp.write_text(dump(st))
        mp.write_text(dump(man))
        code, msg = equiv(sp, mp, out / "equiv.json", out / "equiv-errors.json")
        calls.append({"texts": list(keep), "exit": code, "output": msg.splitlines()[-1] if msg else ""})
        print(run, len(keep), "texts:", calls[-1]["output"], flush=True)
        if code == 0:
            break
        if code != 2 or "FAILED RUN" not in msg:
            sys.exit(f"refused: equiv.py exited {code}: {msg}")
        w = culprit(msg, sp, mp)
        aside.append(w)
        keep = [x for x in keep if x != w]
    for w in aside:
        d = out / "alone" / w
        d.mkdir(parents=True, exist_ok=True)
        st, man = subset(statements, manifest, [w])
        (d / "statements.json").write_text(dump(st))
        (d / "stage-manifest.json").write_text(dump(man))
        code, msg = equiv(d / "statements.json", d / "stage-manifest.json", d / "equiv.json", d / "equiv-errors.json")
        calls.append({"texts": [w], "alone": True, "exit": code, "output": msg.splitlines()[-1] if msg else ""})
        print(run, w, "alone:", calls[-1]["output"], flush=True)
    (out / "batches.json").write_text(dump({"run": run, "set_aside": aside, "calls": calls}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
