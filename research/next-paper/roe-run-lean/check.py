"""No CFL limit protects a whole run of Roe's scheme: compile the proof from source, print statements and axioms.

    uv run python research/next-paper/roe-run-lean/check.py [--packages DIR] [--write]

Compiles, one after the other in a temporary directory: the reader (SpecReader.lean), Statement.lean and RoeProblem.lean
of ../roe-lean and Loss.lean of ../roe-limit-lean, all unchanged, then the modules here. A last module prints the
statements and their axioms. Then the mutants: a changed statement with the same proof, which Lean must reject inside a
theorem that the change touches.
Before any of that, the bytes written in RoeProblem.lean must be those of ../derived-cfl/fixtures/problem.json.
Exit 0 only if all of that holds. `--write` records the run in check.json, which tests/test_roe_run_lean.py compares
with the files, without Lean.

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
ROE = HERE.parent / "roe-lean"
RECORD = HERE / "check.json"
PROBLEM = HERE.parent / "derived-cfl/fixtures/problem.json"
READER = ROOT / "research/milestone-burgers/SpecReader.lean"
HEADER = "import Mathlib.Data.Real.Sqrt\n"  # the reader has no import line of its own
OWN = ("RunStatement", "Recurrence", "Faces", "Run", "LongStatement", "LeftCells", "LongRun")
SOURCES = {"SpecReader": READER, "Statement": ROE / "Statement.lean", "RoeProblem": ROE / "RoeProblem.lean",
           "Loss": HERE.parent / "roe-limit-lean/Loss.lean", **{m: HERE / f"{m}.lean" for m in OWN}}
PINS = ("lean-toolchain", "lake-manifest.json")
THEOREMS = ("update_fst", "gridStep_state", "region_step", "recurrence_ends", "run_ends", "no_cfl_limit_for_a_run",
            "rowStep_two", "fast_step", "long_run_ends", "no_cfl_limit_on_a_row")
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(r"\b(sorry|admit|native_decide|ofReduceBool|trustCompiler|unsafe|implemented_by|extern"
                       r"|skipKernelTC)\b|^\s*axiom\b", re.M)
LIMIT_KB, LIMIT_S = 8 * 1024 ** 2, 600

# name: (module, old text, new text, how often the old text occurs, a theorem that must fail)
MUTANTS = {
    "start momentum -6/10": (
        "Run", "W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧", "W = ((1 / 4, -6 / 10), (1, 1 / 10)) ∧", 1,
        "no_cfl_limit_for_a_run"),
    "last depth < -1": (
        "Run", "(p.run 1 lam W (n + 1)).1.1 < 0 := by", "(p.run 1 lam W (n + 1)).1.1 < -1 := by", 1,
        "no_cfl_limit_for_a_run"),
    "f2 = 52/100 in the step": (
        "Faces", "x ^ 2 / 2 - 51 / 100)) := by", "x ^ 2 / 2 - 52 / 100)) := by", 1, "gridStep_state"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*SOURCES.values(), PROBLEM)}


def text_of(module: str) -> str:
    text = SOURCES[module].read_text()
    return HEADER + text if module == "SpecReader" else text


def has_bytes(text: str, raw: bytes) -> bool:
    """The table `bytes` in the text of RoeProblem.lean, rows (length, hex number), is `raw`, and so is its length."""
    table = re.search(r"def bytes : Bytes := unpackAll \[\n(.*?)\]\n", text, re.S)
    rows = [re.fullmatch(r"  \((\d+), 0x([0-9a-f]+)\)", row) for row in table[1].split(",\n")] if table else [None]
    return (all(row and len(row[2]) == 2 * int(row[1]) for row in rows)
            and bytes.fromhex("".join(row[2] for row in rows)) == raw and f"bytes.length = {len(raw)} :=" in text)


def mutate(name: str) -> tuple[str, str]:
    """The module of a mutant and its changed text."""
    module, old, new, count, _ = MUTANTS[name]
    text = text_of(module)
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return module, text.replace(old, new)


def failed_theorems(text: str, output: str) -> list[str]:
    """The theorems in which Lean reports an error, in order."""
    lines, found = text.split("\n"), []
    for number in re.findall(r"\.lean:(\d+):\d+: error", output):
        heads = (re.match(r"(?:theorem|def|noncomputable def) (\w+)", s) for s in reversed(lines[:int(number)]))
        name = next((h[1] for h in heads if h), "?")
        if name not in found:
            found.append(name)
    return found


def lean(folder: Path, module: str, text: str, env: dict, keep: bool = True) -> dict:
    """Compile one module in `folder`. `keep` is for a module that others import."""
    path = folder / f"{module}.lean"
    path.write_text(text)
    stats = folder / "stats"
    cmd = ["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lean", "-j2", "-DwarningAsError=true", f"--root={folder}",
           str(path), *(["-o", str(folder / f"{module}.olean")] if keep else [])]
    done = subprocess.run(cmd, cwd=LEAN, env=env, capture_output=True, text=True, timeout=LIMIT_S)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    print(f"{module}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "output": (done.stdout + done.stderr).replace(f"{folder}/", "")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in check.json")
    a = ap.parse_args()
    for pin in PINS:
        if (a.packages.resolve().parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    before = hashes()
    if not has_bytes(text_of("RoeProblem"), PROBLEM.read_bytes()):
        ap.error("the bytes in RoeProblem.lean are not those of problem.json")
    for module in SOURCES:
        if FORBIDDEN.search(text_of(module)):
            ap.error(f"{module} has a forbidden word")
    runs, mutants = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, *map(str, sorted(a.packages.resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module in SOURCES:
            run = lean(folder, module, text_of(module), env)
            if run["exit"]:
                print(run["output"], file=sys.stderr)
                return 1
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        shown = lean(folder, "Shown", f"import Run\nimport LongRun\nopen OneStep Problem\n{asks}", env, False)
        print(shown["output"])
        found = dict(re.findall(r"'OneStep\.(?:Problem\.)?(\w+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
        axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
        if shown["exit"] or set(axioms) != set(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            print("NOT CHECKED: the statements or the axioms are not the expected ones", file=sys.stderr)
            return 1
        for name, (*_, must_fail) in MUTANTS.items():
            module, text = mutate(name)
            run = lean(folder, f"{module}Mutant", text, env, False)
            failed = failed_theorems(text, run["output"])
            print(f"  mutant {name}: errors in {failed}")
            if not run["exit"] or must_fail not in failed:
                print(f"NOT CHECKED: mutant {name}\n{run['output']}", file=sys.stderr)
                return 1
            mutants[name] = {"module": module, "exit": run["exit"], "errors_in": failed}
    if before != hashes():
        ap.error("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "axioms": axioms, "mutants": mutants}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
