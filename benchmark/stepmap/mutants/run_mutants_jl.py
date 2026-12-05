"""s13.5 (iii), Julia: score the Julia mutants of mutants_jl.json against their static keys with the shared scorer
(run_mutants.score). Two steps:
  uv run python run_mutants_jl.py tasks MUTANT_DIR TASKS.txt    (checks every file's sha256, writes the ID:MAP list)
  julia --startup-file=no ../julia/run_mutants.jl TRACES.jsonl MUTANT_DIR $(cat TASKS.txt)
  uv run python run_mutants_jl.py score TRACES.jsonl OUT.json
The traces are analysed by physverify.stepmap.recognise.analyse, as for the Python probe. A file that fails to load
is UNKNOWN with its error (an INVALID key must meet that)."""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import run_mutants as RM  # noqa: E402
from physverify.stepmap.recognise import analyse  # noqa: E402

BASES = ("BASE_CTS",)


def tasks(mutdir, out):
    doc = json.load(open(os.path.join(HERE, "mutants_jl.json")))
    lines = []
    for m in doc["mutants"]:
        src = open(os.path.join(mutdir, f"{m['id']}.jl"), "rb").read()
        assert hashlib.sha256(src).hexdigest() == m["sha256"], f"{m['id']}: file differs from mutants_jl.json"
        lines += [f"{m['id']}:{mp}" for mp in m["maps"]]
    with open(out, "w") as fh:
        fh.write(" ".join(lines) + "\n")
    return len(lines)


def score(traces, out):
    doc = json.load(open(os.path.join(HERE, "mutants_jl.json")))
    results = {}
    with open(traces) as fh:
        for line in fh:
            if not line.strip():
                continue
            d = json.loads(line)
            if "load_error" in d:
                got = {"verdict": "UNKNOWN", "error": d["load_error"]}
            else:
                got = analyse(d["trace"], d["contract"])
            if got.get("site"):
                got["site"] = os.path.basename(got["site"])
            results[(d["id"], d["map"])] = got
    missing = [(m["id"], mp) for m in doc["mutants"] for mp in m["maps"] if (m["id"], mp) not in results]
    assert not missing, f"no trace for {missing[:5]}"
    rows, summary, _ = RM.score(doc, results)
    with open(out, "w") as fh:
        json.dump({"summary": summary, "rows": rows}, fh, indent=1, default=str)
        fh.write("\n")
    return summary


if __name__ == "__main__":
    if sys.argv[1] == "tasks":
        print(tasks(sys.argv[2], sys.argv[3]))
    else:
        print(json.dumps(score(sys.argv[2], sys.argv[3]), indent=1, default=str))
