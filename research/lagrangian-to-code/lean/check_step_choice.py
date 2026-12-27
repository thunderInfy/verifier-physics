"""The step size chosen from a tolerance: compile StepChoice.lean, print its axioms, check that wrong choices are rejected,
and run the whole command on rows of the table in README.md.

    uv run python research/lagrangian-to-code/lean/check_step_choice.py [--write]

1. `lake build` of the imported modules of lean/PhysVerify. This does nothing if they are up to date.
2. Compiles MidpointAccuracy.lean and StepChoice.lean in a temporary directory, one after the other. Neither file has
   `import` lines: HEADERS are put in front. Warnings are errors. A last module prints the statements and their axioms.
3. Compiles the theorems that the command writes, for wrong numbers (CASES). Lean must reject each in the theorem named
   and in no other, and accept the control, which has the right numbers. A rejected proof does not show that a statement
   is false. One statement is proved false, in Lean and in the file itself: `tolerance_98_false`.
4. Compiles StepChoice.lean with a condition that lacks the term (h w)^3/12 (MUTANTS). Lean must reject the proof.
5. Runs `python -m physverify.pipeline` on COMMANDS. Each must exit 0 with row 8 VERIFIED.
6. Runs the chain on a step.c with one changed byte, with the same text in Chain.lean. Rows 7a and 8 must be UNKNOWN.

Exit 0 only if all of that holds. `--write` records the run in check_step_choice.json, which tests/test_step_choice.py
compares with the files, without Lean. Two Lean processes run at a time.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_midpoint_accuracy as accuracy  # noqa: E402
import check_quartic as shared  # noqa: E402

from physverify import pipeline  # noqa: E402
from physverify import pipeline_accuracy as pa  # noqa: E402

HERE, ROOT, LEAN = shared.HERE, shared.ROOT, shared.LEAN
sha256, AXIOMS, FORBIDDEN = shared.sha256, shared.AXIOMS, shared.FORBIDDEN
RECORD = HERE / "check_step_choice.json"
INPUT = HERE.parent / "oscillator-accuracy.json"
IMPORTED = re.findall(r"PhysVerify\.\w+", pa.MODULES)
HEADERS = {"MidpointAccuracy": accuracy.HEADER, "StepChoice": "import MidpointAccuracy\n"}
SPACE = "PhysVerify.LagrangianToCode.StepChoice"
THEOREMS = ("accuracy_of_choice", "exists_run_and_solution", "tolerance_98_false")

# name: (what differs from the T = 12 example, the theorem that must fail; None for the control).
CASES = {
    "control: the choice of the command": ({}, None),
    "the next larger h, 13/128": ({"h": F(13, 128), "N": 118}, "choice_ok"),
    "N one too small": ({"N": 119}, "choice_ok"),
    "h just below 1/1024": ({"h": F(63, 65536), "N": 12483, "tol": F(1, 2)}, "choice_ok"),
    "w = 5": ({"w": F(5), "h": F(1, 64), "N": 768, "tol": F(1, 2)}, "choice_ok"),
    "h = 1/2, checked without the term (h w)^3/12": ({"h": F(1, 2), "N": 24, "dropped": True}, "accuracy"),
}
DROPPED = (r"\(\(\d+ / \d+ : ℝ\) \* \(\d+ : ℝ\)\) \^ 3 / 12 \+ ", "")

# name: (old text, new text, how often the old text occurs, a theorem that must fail). All in StepChoice.lean.
MUTANTS = {
    "the condition without (h w)^3/12": ("N * ((h * w) ^ 3 / 12 + 20 / 2 ^ 53) ≤ tol", "N * (20 / 2 ^ 53) ≤ tol", 1,
                                         "accuracy_of_choice"),
}

# w, T, tol, and the h and N that must come out.
COMMANDS = [("1", "12", "1/100", "51/512", 120), ("4", "100", "1/100", "35/8192", 23405), ("1/4", "10", "1/2", "1", 10)]


def source(module: str) -> str:
    return HEADERS[module] + (HERE / f"{module}.lean").read_text()


def hashes() -> dict:
    """The proofs, every file of lean/PhysVerify behind them, and the files the command puts in Chain.lean."""
    todo, seen = list(IMPORTED), set()
    while todo:
        path = LEAN / (todo.pop().replace(".", "/") + ".lean")
        if path not in seen:
            seen.add(path)
            todo += re.findall(r"^import (PhysVerify\.[\w.]+)", path.read_text(), re.M)
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*sorted(seen), pipeline.LINKS_LEAN, *pipeline.READER, *pa.FILES)}


def scripts() -> dict:
    """What picks the numbers and writes the theorems."""
    files = (HERE / "check_step_choice.py", HERE / "check_midpoint_accuracy.py", HERE / "check_quartic.py", INPUT,
             ROOT / "physverify/pipeline.py", ROOT / "physverify/pipeline_accuracy.py")
    return {str(p.relative_to(ROOT)): sha256(p) for p in files}


def spec(w: str = "1", T: str = "12", tol: str = "1/100") -> dict:
    return {**json.loads(INPUT.read_text()), "accuracy": {"w": w, "q0": "1", "p0": "0", "T": T, "tol": tol}}


def mutate(name: str) -> str:
    old, new, count, _ = MUTANTS[name]
    text = source("StepChoice")
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return text.replace(old, new)


def case_text(name: str) -> str:
    """The theorems of row 8 that are about the numbers, as the command writes them, for the numbers of this case."""
    change = dict(CASES[name][0])
    dropped = change.pop("dropped", False)
    d = pa.derive(spec())
    task = replace(d.task, **{k: change.pop(k) for k in ("w", "tol") if k in change})
    items = {i.name: i for i in pa.lean_items(replace(d, task=task, **change)) if i.link == 8}
    if dropped:
        statement, n = re.subn(*DROPPED, items["choice_ok"].statement)
        if n != 1:
            raise SystemExit("the term to drop is not in choice_ok")
        items["choice_ok"] = replace(items["choice_ok"], statement=statement)
    return "".join(pipeline.lean_backend._theorem(i.name, i.statement, i.proof) + "\n"
                   for i in (items[n] for n in ("choice_ok", "h_is_double", "w_is_double", "accuracy")))


def cases_source() -> str:
    """One module with a namespace for each case."""
    return ("import StepChoice\nopen PhysVerify PhysVerify.MidpointRounding PhysVerify.LagrangianToCode.MidpointAccuracy\n"
            f"open {SPACE}\n\n"
            + "".join(f"namespace Case{k}\n{case_text(name)}end Case{k}\n\n" for k, name in enumerate(CASES)))


def errors_by_case(text: str, output: str) -> dict[str, list[tuple[str, str]]]:
    """For each case the theorems with an error, and Lean's message with the goal it could not prove."""
    lines, found = text.split("\n"), {name: [] for name in CASES}
    for m in re.finditer(r"\.lean:(\d+):\d+: error(?:\([\w.]+\))?: (.*?)(?=\n\S+\.lean:\d+:\d+: |\n'Case|\Z)", output, re.S):
        above = "\n".join(lines[:int(m[1])])
        name = list(CASES)[int(re.findall(r"^namespace Case(\d+)", above, re.M)[-1])]
        found[name].append((re.findall(r"^theorem (\w+)", above, re.M)[-1], " ".join(m[2].split())[:400]))
    return found


class NotChecked(Exception):
    pass


def library(folder: Path, env: dict) -> dict:
    """Steps 2 to 4."""
    runs = {}
    for module in HEADERS:
        run = shared.lean(folder, module, source(module), env)
        if run["exit"]:
            raise NotChecked(f"{module}\n{run['output']}")
        runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}

    asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
    shown = shared.lean(folder, "Shown", f"import StepChoice\nopen {SPACE}\n{asks}", env, False)
    print(shown["output"])
    found = dict(re.findall(rf"'{re.escape(SPACE)}\.([\w.]+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
    axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
    if shown["exit"] or list(axioms) != list(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
        raise NotChecked("the statements or the axioms are not the expected ones")

    text = cases_source()
    done = shared.lean(folder, "Cases", text, env, False)
    cases = {}
    for name, errors in errors_by_case(text, done["output"]).items():
        must_fail = CASES[name][1]
        print(f"  {name}: {errors or 'accepted'}", flush=True)
        if [t for t, _ in errors] != ([must_fail] if must_fail else []):      # one error, in the theorem named
            raise NotChecked(f"case {name!r}\n{done['output']}")
        cases[name] = {"errors_in": [t for t, _ in errors], "first_error": errors[0][1] if errors else ""}

    mutants = {}
    for name, (*_, must_fail) in MUTANTS.items():
        text = mutate(name)
        run = shared.lean(folder, "Mutant", text, env, False)
        failed = shared.failed_in(text, run["output"])
        first = re.search(r"error(?:\([\w.]+\))?: (.*)", run["output"])
        print(f"  changed statement {name}: errors in {failed}", flush=True)
        if not run["exit"] or must_fail not in failed:
            raise NotChecked(f"changed statement {name}\n{run['output']}")
        mutants[name] = {"exit": run["exit"], "errors_in": failed, "first_error": first[1] if first else ""}
    return {"runs": runs, "axioms": axioms, "cases": cases, "changed_statements": mutants}


def command(folder: Path, k: int) -> dict:
    """Step 5: one run of the whole command, with its output."""
    w, T, tol, h, N = COMMANDS[k]
    file, out, stats = folder / f"input{k}.json", folder / f"out{k}", folder / f"stats{k}"
    file.write_text(json.dumps(spec(w, T, tol)))
    done = subprocess.run(["/usr/bin/time", "-f", "%e %M", "-o", str(stats), sys.executable, "-m", "physverify.pipeline",
                           str(file), "--out", str(out)], cwd=ROOT, capture_output=True, text=True)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    said = done.stdout.replace(str(folder), "DIR")
    print(f"command w={w} T={T} tol={tol}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak",
          flush=True)
    if done.returncode or "[8] VERIFIED" not in said or f"h = {h}, N = {N} steps" not in said:
        raise NotChecked(f"command {COMMANDS[k]}\n{said}{done.stderr}")
    return {"w": w, "T": T, "tol": tol, "h": h, "N": N, "exit": done.returncode, "wall_s": float(seconds),
            "peak_kb": int(peak), "output": said.splitlines()}


def changed_byte(folder: Path) -> dict:
    """Step 6: `-` becomes `+` once in step.c, and Chain.lean gets the same changed text."""
    d, out = pa.derive(spec()), folder / "changed"
    items = pa.lean_items(d)
    pa.write(d, items, out)
    text = (out / "step.c").read_text()
    changed = text.replace(" - ", " + ", 1)
    if changed == text:
        raise NotChecked("step.c has no minus sign to change")
    (out / "step.c").write_text(changed)
    (out / "Chain.lean").write_text(pipeline.lean_source(items, pipeline.with_text(pa.preamble(), changed), pa.MODULES))
    rows, _ = pa.run_chain(d, items=items, out=out)
    verdicts = {str(r.link): r.verdict for r in rows}
    notes = {str(r.link): r.note for r in rows if str(r.link) in ("7a", "7b", "8")}
    print(f"  a changed byte in step.c: {verdicts}\n  {notes}", flush=True)
    if [verdicts[k] for k in ("7a", "7b", "8")] != [pipeline.UNKNOWN, pipeline.TEST_FAILED, pipeline.UNKNOWN]:
        raise NotChecked("a changed byte in step.c")
    return {"verdicts": verdicts, "notes": notes, "exit": pipeline.exit_code(rows)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_step_choice.json")
    a = ap.parse_args()
    before = hashes(), scripts()
    for path in before[0]:
        if FORBIDDEN.search((ROOT / path).read_text()):
            return shared.refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", *IMPORTED], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return shared.refuse("lake build", built.stdout + built.stderr)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        with ThreadPoolExecutor(2) as pool:      # two Lean processes at a time
            lib = pool.submit(library, folder, env)
            commands = [pool.submit(command, folder, k) for k in range(len(COMMANDS))]
            byte = pool.submit(changed_byte, folder)
        try:
            lib, commands, byte = lib.result(), [c.result() for c in commands], byte.result()
        except NotChecked as why:
            return shared.refuse(str(why))
    if before != (hashes(), scripts()):
        return shared.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before[0], "scripts": before[1],
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "headers": HEADERS,
            **lib, "changed_byte_in_step_c": byte, "commands": commands}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
