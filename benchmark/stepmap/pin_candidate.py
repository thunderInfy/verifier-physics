"""Write benchmark/stepmap/PIN_CANDIDATE.md: the sha256 of every file the s13.9 pin should cover (probe, recogniser,
judge, layer 2, fixtures, mutant generators, keys, scorers, run drivers, both languages), as committed at HEAD
(git show HEAD:<path>, so the working tree does not matter). Usage: uv run python pin_candidate.py
The founders append the PIN line to the prereg themselves; this file is only the candidate list."""
import hashlib
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

GROUPS = [
    ("probe and recogniser (Python)", ["physverify/stepmap/"]),
    ("layer 2 (Python)", []),
    ("probe (Julia)", ["benchmark/stepmap/julia/StepProbe.jl", "benchmark/stepmap/julia/run_probe.jl",
                       "benchmark/stepmap/julia/run_mutants.jl"]),
    ("judge, trace analysis, runners", ["benchmark/stepmap/judge.py", "benchmark/stepmap/julia_traces.py",
                                        "benchmark/stepmap/run_maps.py", "benchmark/stepmap/run_layer2.py",
                                        "benchmark/stepmap/run_soundness.py", "benchmark/stepmap/run_round3.sh",
                                        "benchmark/stepmap/sb.sh", "benchmark/stepmap/adapters/"]),
    ("fixtures and EXPECTED (both languages)", ["benchmark/stepmap/fixtures.py", "benchmark/stepmap/false_accept/",
                                                "benchmark/stepmap/equivalent/",
                                                "benchmark/stepmap/julia/EXPECTED.json",
                                                "benchmark/stepmap/julia/false_accept/",
                                                "benchmark/stepmap/julia/equivalent/"]),
    ("mutant generators, keys, scorers", ["benchmark/stepmap/mutants/mutate.py", "benchmark/stepmap/mutants/keys.py",
                                          "benchmark/stepmap/mutants/mutants.json",
                                          "benchmark/stepmap/mutants/run_mutants.py",
                                          "benchmark/stepmap/mutants/mutate_jl.py",
                                          "benchmark/stepmap/mutants/keys_jl.py",
                                          "benchmark/stepmap/mutants/mutants_jl.json",
                                          "benchmark/stepmap/mutants/run_mutants_jl.py"]),
    ("verdict kernel the recogniser hands its tables to (pinned by earlier sections; listed for completeness)",
     ["physverify/rk_round2.py"]),
]


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, check=True).stdout


def files(spec):
    if spec.endswith("/"):
        return sorted(p for p in _git("ls-tree", "-r", "--name-only", "HEAD", "--", spec).decode().split()
                      if not p.endswith("__init__.pyc"))
    return [spec]


def main():
    head = _git("rev-parse", "--short", "HEAD").decode().strip()
    out = ["# Round 3: s13.9 pin candidate (2026-12-05)", "",
           "Candidate list for the s13.9 PIN of the round-3 artifacts, after the second s13.5 soundness run (both",
           "languages, under the 2026-12-04 floating-point amendment). It is NOT the PIN: the team appends the dated",
           "PIN line to benchmark/ARTIFACT_PREREG.md. Each sha256 is of the file as committed (git show",
           f"<commit>:<path>); the files are those of the commit that adds this list (its parent is {head}; no file",
           "below changes in that commit). Regenerate: `uv run python benchmark/stepmap/pin_candidate.py`.", ""]
    seen = set()
    for title, specs in GROUPS:
        paths = [p for s in specs for p in files(s) if p not in seen]
        if title.startswith("layer 2"):
            paths = []      # physverify/stepmap/layer2.py is listed with the package above
        if not paths:
            continue
        out += [f"## {title}", "", "| file | sha256 |", "|---|---|"]
        for p in paths:
            seen.add(p)
            out.append(f"| {p} | {hashlib.sha256(_git('show', f'HEAD:{p}')).hexdigest()} |")
        out.append("")
    with open(os.path.join(HERE, "PIN_CANDIDATE.md"), "w") as fh:
        fh.write("\n".join(out))
    return out


if __name__ == "__main__":
    print("\n".join(main()))
