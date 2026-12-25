"""Link 6 for the quartic oscillator: compile the Lean proof, print its axioms, and check that changed statements fail.

    uv run python research/lagrangian-to-code/lean/check_quartic.py [--write]

1. `lake build` of the imported modules of lean/PhysVerify. This does nothing if they are up to date.
2. Compiles QuarticStep.lean and QuarticRounding.lean in a temporary directory, one after the other. Neither file has
   `import` lines: HEADERS are put in front. Warnings are errors. A last module prints the statements and their axioms.
3. Compiles changed statements (MUTANTS) with the same proof. Lean must reject each in the theorem named. This shows that
   the proof uses these numbers, not that the changed statements are false. For one iteration instead of 18 the bound is
   broken by a run in tests/test_quartic_rounding.py.

Exit 0 only if all of that holds. `--write` records the run in check_quartic.json, which tests/test_quartic_rounding.py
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
RECORD = HERE / "check_quartic.json"


def load(name: str, path: Path):
    """A module from a file, under a name of its own: the other directory has a `check` too."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


roe = load("roe_run_check", ROOT / "research/next-paper/roe-run-lean/check.py")
sha256, AXIOMS, FORBIDDEN = roe.sha256, roe.AXIOMS, roe.FORBIDDEN

IMPORTED = ("PhysVerify.Kernel", "PhysVerify.MidpointRounding")
HEADERS = {
    "QuarticStep": "import PhysVerify.Kernel\nimport Mathlib.Tactic\n",
    "QuarticRounding": "import PhysVerify.MidpointRounding\nimport QuarticStep\nimport Mathlib.Tactic\n",
}
SPACE = "PhysVerify.LagrangianToCode.QuarticRounding"
THEOREMS = ("Rng.iter_step", "step_energy", "quartic_energy_drift", "quartic_energy_drift_million", "quartic_run_exists")

# name: (old text, new text, how often the old text occurs, a theorem that must fail). All in QuarticRounding.lean.
MUTANTS = {
    "one iteration instead of 18": ("quarticProg 18", "quarticProg 1", 6, "step_energy"),
    "20 u H per step instead of 60 u H": (
        "|energy env' - energy env| ≤ 60 * u * energy env", "|energy env' - energy env| ≤ 20 * u * energy env", 2,
        "step_energy"),
    "h up to 1/2 instead of 1/8": (
        "(hh : z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8))", "(hh : z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 2))", 2, "quartic_energy_drift"),
    "N up to 2^47 instead of 2^37": ("(hN : N ≤ 2 ^ 37)", "(hN : N ≤ 2 ^ 47)", 1, "quartic_energy_drift"),
}


def source(module: str) -> str:
    return HEADERS[module] + (HERE / f"{module}.lean").read_text()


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
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*closure(), *(HERE / f"{m}.lean" for m in HEADERS))}


def mutate(name: str) -> str:
    """The changed text of QuarticRounding.lean."""
    old, new, count, _ = MUTANTS[name]
    text = source("QuarticRounding")
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return text.replace(old, new)


def failed_in(text: str, output: str) -> list[str]:
    """The lemmas, theorems and definitions in which Lean reports an error, in order."""
    lines, found = text.split("\n"), []
    for number in re.findall(r"\.lean:(\d+):\d+: error", output):
        heads = (re.match(r"(?:noncomputable )?(?:theorem|lemma|def|structure) ([\w.]+)", s)
                 for s in reversed(lines[:int(number)]))
        name = next((h[1] for h in heads if h), "?")
        if name not in found:
            found.append(name)
    return found


def lean(folder: Path, module: str, text: str, env: dict, keep: bool = True) -> dict:
    """Compile one module in `folder`. `keep` is for a module that others import."""
    path, stats = folder / f"{module}.lean", folder / "stats"
    path.write_text(text)
    cmd = ["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lean", "-j2", "-DwarningAsError=true",
           f"--root={folder}", str(path), *(["-o", str(folder / f"{module}.olean")] if keep else [])]
    done = subprocess.run(cmd, cwd=LEAN, env=env, capture_output=True, text=True, timeout=roe.LIMIT_S)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    print(f"{module}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > roe.LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "output": (done.stdout + done.stderr).replace(f"{folder}/", "")}


def refuse(why: str, output: str = "") -> int:
    print(f"NOT CHECKED: {why}\n{output}", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_quartic.json")
    a = ap.parse_args()
    before = hashes()
    for path in before:
        if FORBIDDEN.search((ROOT / path).read_text()):
            return refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", *IMPORTED], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return refuse("lake build", built.stdout + built.stderr)
    runs, mutants = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module in HEADERS:
            run = lean(folder, module, source(module), env)
            if run["exit"]:
                return refuse(module, run["output"])
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}

        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        shown = lean(folder, "Shown", f"import QuarticRounding\nopen {SPACE}\n{asks}", env, False)
        print(shown["output"])
        found = dict(re.findall(rf"'{re.escape(SPACE)}\.([\w.]+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
        axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
        if shown["exit"] or list(axioms) != list(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            return refuse("the statements or the axioms are not the expected ones")

        for name, (*_, must_fail) in MUTANTS.items():
            text = mutate(name)
            run = lean(folder, "Mutant", text, env, False)
            failed = failed_in(text, run["output"])
            print(f"  changed statement {name}: errors in {failed}", flush=True)
            if not run["exit"] or must_fail not in failed:
                return refuse(f"changed statement {name}", run["output"])
            mutants[name] = {"exit": run["exit"], "errors_in": failed}
    if before != hashes():
        return refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "headers": HEADERS, "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "axioms": axioms, "changed_statements": mutants}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
