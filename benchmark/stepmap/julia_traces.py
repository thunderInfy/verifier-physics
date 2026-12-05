"""Analyse the traces a Julia probe run wrote (julia/run_probe.jl, julia/run_mutants.jl) with the shared recogniser.
Usage: uv run python julia_traces.py TRACES.jsonl OUT.json   (OUT: {file: recogniser result with rk_round2 verdicts})
Used by fixtures.py and mutants/run_mutants_jl.py; the analysis is physverify.stepmap.recognise.analyse, the same
function the Python probe's results go through."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from physverify.stepmap.recognise import ABI, RK_FORM, analyse, attach_verdicts  # noqa: E402


def read(path):
    """{file: (contract, trace)} in file order."""
    out = {}
    with open(path) as fh:
        for line in fh:
            if line.strip():
                d = json.loads(line)
                out[d["file"]] = (d["contract"], d["trace"])
    return out


def results(path, verdicts=True):
    res = {}
    for f, (contract, trace) in read(path).items():
        r = analyse(trace, contract)
        if verdicts and r["verdict"] in (RK_FORM, ABI):
            attach_verdicts(r)
        r["language"] = trace.get("language")
        res[f] = r
    return res


if __name__ == "__main__":
    with open(sys.argv[2], "w") as fh:
        json.dump(results(sys.argv[1]), fh, indent=1, default=str)
        fh.write("\n")
