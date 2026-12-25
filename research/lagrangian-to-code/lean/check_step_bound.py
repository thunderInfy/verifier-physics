"""The calculated rounding bound of one step and of N steps: compile the Lean files, print the axioms, and record the run.

    uv run python research/lagrangian-to-code/lean/check_step_bound.py [--write]

1. The generated files must be what StepBoundGen.py writes now.
2. `lake build` of the imported modules of lean/PhysVerify. This does nothing if they are up to date.
3. Compiles the files of HEADERS in a temporary directory, one after the other. They have no `import` lines: HEADERS are
   put in front. Warnings are errors. StepBoundWrong.lean holds the wrong certificates: its theorems say that the checks
   return `false`.
4. A last module prints the axioms of every theorem of these files.

Exit 0 only if all of that holds. `--write` records the run in check_step_bound.json, which tests/test_step_bound.py
compares with the files, without Lean.
"""
import argparse
import importlib.util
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
RECORD = HERE / "check_step_bound.json"


def load(name: str, path: Path):
    """A module from a file, under a name of its own."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


roe = load("roe_run_check", ROOT / "research/next-paper/roe-run-lean/check.py")
gen = load("step_bound_gen", HERE / "StepBoundGen.py")
sha256, AXIOMS, FORBIDDEN = roe.sha256, roe.AXIOMS, roe.FORBIDDEN

IMPORTED = ("PhysVerify.Kernel", "PhysVerify.MidpointRounding")
HEADERS = {
    "QuarticStep": "import PhysVerify.Kernel\nimport Mathlib.Tactic\n",
    "StepBoundEval": "import PhysVerify.MidpointRounding\n",
    "StepBoundIterate": "import StepBoundEval\n",
    "StepBoundFamily": "import StepBoundIterate\n",
    "StepBoundRun": "import StepBoundFamily\n",
    "StepBoundQ": "import StepBoundRun\nimport QuarticStep\n",
    "StepBoundS": "import StepBoundRun\n",
    "StepBoundWrong": "import StepBoundQ\nimport StepBoundS\n",
}
SPACE = "PhysVerify.LagrangianToCode.StepBound"
LIMIT_S = {"StepBoundQ": 300, "StepBoundS": 300}      # fixed before the work, like the 6 GB
LIMIT_KB = 6 * 1024**2


def text_of(module: str) -> str:
    return (HERE / f"{module}.lean").read_text()


def theorems() -> dict:
    """The theorems of our files, by file."""
    return {m: re.findall(r"^theorem ([^\s:({]+)", text_of(m), re.M) for m in HEADERS if m.startswith("StepBound")}


def closure() -> list[Path]:
    """The files of lean/PhysVerify that IMPORTED needs, themselves included."""
    todo, seen = list(IMPORTED), set()
    while todo:
        path = LEAN / (todo.pop().replace(".", "/") + ".lean")
        if path not in seen:
            seen.add(path)
            todo += re.findall(r"^import (PhysVerify\.[\w.]+)", path.read_text(), re.M)
    return sorted(seen)


def hashes() -> dict:
    ours = [HERE / "StepBoundGen.py", *(HERE / f"{m}.lean" for m in HEADERS)]
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*closure(), *ours)}


def lean(folder: Path, module: str, text: str, env: dict) -> dict:
    """Compile one module in `folder`."""
    path, stats = folder / f"{module}.lean", folder / "stats"
    path.write_text(text)
    cmd = ["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lean", "-j2", "-DwarningAsError=true",
           f"--root={folder}", str(path), "-o", str(folder / f"{module}.olean")]
    done = subprocess.run(cmd, cwd=LEAN, env=env, capture_output=True, text=True,
                          timeout=LIMIT_S.get(module, roe.LIMIT_S))
    seconds, peak = stats.read_text().split("\n")[-2].split()
    print(f"{module}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "output": (done.stdout + done.stderr).replace(f"{folder}/", "")}


def refuse(why: str, output: str = "") -> int:
    print(f"NOT CHECKED: {why}\n{output}", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_step_bound.json")
    a = ap.parse_args()
    before = hashes()
    for path in before:
        if path.endswith(".lean") and FORBIDDEN.search((ROOT / path).read_text()):
            return refuse(f"{path} has a forbidden word")
    for module, text in gen.FILES.items():
        if text() != text_of(module):
            return refuse(f"{module}.lean is not what StepBoundGen.py writes")
    built = subprocess.run(["lake", "build", *IMPORTED], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return refuse("lake build", built.stdout + built.stderr)
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module in HEADERS:
            run = lean(folder, module, HEADERS[module] + text_of(module), env)
            if run["exit"]:
                return refuse(module, run["output"])
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
        names = [t for ts in theorems().values() for t in ts]
        asks = "".join(f"#check @{n}_{t}\n" for n in gen.CASES for t in ("step", "run", "exists"))
        asks += "".join(f"#print axioms {t}\n" for t in names)
        shown = lean(folder, "Shown", f"import StepBoundWrong\nopen {SPACE}\n{asks}", env)
    found = re.findall(rf"'{re.escape(SPACE)}\.([^']+(?:'(?! ))?)' (?:depends on axioms: \[(.*?)\]|does not depend)",
                       shown["output"], re.S)
    axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
    print(shown["output"].split(f"'{SPACE}")[0])
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    if shown["exit"] or list(axioms) != names or not all(set(ax) <= AXIOMS for ax in axioms.values()):
        return refuse("the statements or the axioms are not the expected ones", shown["output"])
    if before != hashes():
        return refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "headers": HEADERS, "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()), "axioms": axioms}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
