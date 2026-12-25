"""Links 1 to 7 of the chain: compile the proofs, print the statements and the axioms, run the example and the traps.

    uv run python research/lagrangian-to-code/lean/check_links_chain.py [--write]

1. PROOFS. Like check_chain_bound.py, whose parts it uses: `lake build` of the imported modules, then the files of HEADERS in
   a temporary directory, with these `import` lines in front and warnings as errors. For the files of the C reader the style
   linters are off, as in check_c_loop_reader.py. Every theorem of the LinksChain files may have only the axioms propext, Classical.choice and Quot.sound.
2. THE EXAMPLE. physverify/pipeline_chain.py on ../chain-sextic.json: links 1 to 6 and 7a must be VERIFIED and 7b TESTED.
3. THE COMMAND, once for each (n, H_max) of RUNS, with its time and its peak memory. The same verdicts are needed.
4. TRAPS. The same functions on Lagrangians with one error: links 3 to 6 and 7a must not be VERIFIED, and Lean must prove that
   the wrong L is not the chain. The same on C texts with one error: links 1 to 6 stay VERIFIED, 7a must not be, and Lean must
   prove that the reader refuses the text or reads another program. A step.c that is changed after Chain.lean was written must
   stop 7a and 7b. Lean must refuse the certificate for one round fewer and for stiffer springs.

Exit 0 only if all of that holds. `--write` records the run in check_links_chain.json.
"""
import argparse
import dataclasses
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_chain_bound_for_links", HERE / "check_chain_bound.py")
bound = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bound)
step = bound.step
spec = importlib.util.spec_from_file_location("check_c_loop_reader_for_links", HERE / "check_c_loop_reader.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)

RECORD = HERE / "check_links_chain.json"
EXAMPLE = HERE.parent / "chain-sextic.json"
PACKAGE = ["PhysVerify.MidpointRounding", "PhysVerify.Deriv", "PhysVerify.Discrete", "PhysVerify.EulerLagrange",
           "PhysVerify.Conserved"]
OURS = {
    "LinksChain": "import ChainBound\nimport PhysVerify.Deriv\n",
    "LinksChainExec": "import LinksChain\nimport PhysVerify.Discrete\n",
    "LinksChainStep": "import LinksChainExec\n",
    "LinksChainS": "import LinksChainStep\nimport ChainBoundS1\n",
}
HEADERS = bound.HEADERS | reader.HEADERS | OURS
SPACE = f"{step.SPACE}.Links"
# one error each: (what, text in L, what stands there instead)
WRONG = [
    ("a1 of the spring between 1 and 2 is doubled", "a1*(q2 - q1)^2", "2*a1*(q2 - q1)^2"),
    ("the spring between 1 and 2 has q2 + q1", "a1*(q2 - q1)^2", "a1*(q2 + q1)^2"),
    ("a wall spring is missing", "a1*q1^2 + a2*q1^4 + a3*q1^6 + ", ""),
    ("a spring between 1 and 3 is added", " - (", " - (a1*(q3 - q1)^2 + "),
]
# one error each in the C for n = 3: (what, H_max of the input, the change, what the reader must do)
OUTSIDE = "an index outside its array: t_d[i + 2]"
WRONG_C = [
    ("one round fewer", "1", reader.edit("j < 20", "j < 19"), reader.ANOTHER),
    ("+ to - in t_y", "1", reader.edit("t_y[i] = (z[i] + ", "t_y[i] = (z[i] - "), reader.ANOTHER),
    ("a constant of the slope: 1/9 for 1/8", "1", reader.edit("(1.0 / 8.0)", "(1.0 / 9.0)"), reader.ANOTHER),
    (OUTSIDE, "1", reader.edit("t_d[i + 1]", "t_d[i + 2]"), reader.REFUSED),
    ("the C for H_max = 1 (J = 20), with H_max = 2 (J = 35)", "2", reader.edit("j < 35", "j < 20"), reader.ANOTHER),
]
CHANGED_LATER = "step.c changed after Chain.lean was written: 1/9 for 1/8"
RUNS = [(3, "1"), (3, "2"), (32, "2")]
# The certificate for n <= 32, given springs with a2 doubled and the slope D that belongs to them
STIFFER = """def stifferD : Expr :=
  .mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 2)) (.add
    (.mul (.lit ((1 : ℚ) / 2)) (.add (sqE (.var 0)) (sqE (.var 6))))
    (.mul (.lit ((1 : ℚ) / 8)) (.add (.add (sqE (sqE (.var 0))) (.mul (sqE (.var 0)) (sqE (.var 6)))) (sqE (sqE (.var 6)))))))
def stiffer : Springs where
  D := stifferD
  a₁ := 1 / 2
  a₂ := 1 / 2
  a₃ := 1 / 8
  reads := by decide
  hD := by intro r s; simp only [stifferD, sqE, Expr.eval, famD, springEnv]; push_cast; ring
theorem certificate_for_other_springs : chainS32.check stiffer 20 = false := by decide +kernel
"""


def environment(folder: Path) -> dict:
    libs = [str(folder), str(step.LEAN / ".lake/build/lib/lean"),
            *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
    return os.environ | {"LEAN_PATH": os.pathsep.join(libs)}


def compile_into(folder: Path, runs: dict | None = None) -> str:
    """Compile the files of HEADERS into `folder`; empty if all is well, else the first error. A file is left out if `folder`
    has it compiled from the same text and the same files before it: so do not give a folder that others can write to."""
    if not (step.LEAN / ".lake/packages/mathlib").is_dir():
        return "Mathlib not built: run `lake exe cache get && lake build PhysVerify` in lean/"
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    env = environment(folder)
    chain = hashlib.sha256(b"".join(p.read_bytes() for p in step.closure()))
    for module, header in HEADERS.items():
        text = header + step.text_of(module)
        chain.update(text.encode())
        stamp = folder / f"{module}.key"
        if stamp.exists() and stamp.read_text() == chain.hexdigest() and (folder / f"{module}.olean").exists():
            continue
        done = (step if module in bound.HEADERS or module in OURS else reader).lean(folder, module, text, env)
        if done["exit"]:
            return f"{module}: {done['output']}"
        stamp.write_text(chain.hexdigest())
        if runs is not None:
            runs[module] = {k: done[k] for k in ("exit", "wall_s", "peak_kb")}
    return ""


def pipeline():
    sys.path.insert(0, str(step.ROOT))
    try:
        from physverify import pipeline_chain
    finally:
        sys.path.remove(str(step.ROOT))
    return pipeline_chain


def wrong_lagrangians(d) -> list[tuple[str, object]]:
    out = []
    for what, old, new in WRONG:
        if d.lagrangian.count(old) != 1:
            raise AssertionError(f"{old!r} is not once in L")
        out.append((what, dataclasses.replace(d, lagrangian=d.lagrangian.replace(old, new))))
    return out


def not_the_chain(pc, d) -> str:
    """A Lean file: this L is not the chain, seen at q = (1, 2, 0), v = 0 with a1 = 1, a2 = a3 = 0."""
    return (f"import {pc.MODULES}\nopen {pc.OPENS}\n\n{pc.preamble(d)}\n"
            f"theorem not_the_chain : ¬ ∀ a : ℕ → ℝ, IsLagrangian {d.n} (LF a) (a 0) (a 1) (a 2) := by\n"
            "  intro k\n"
            "  have e := k (fun i => if i = 0 then 1 else 0) (fun i => if i = 0 then 1 else if i = 1 then 2 else 0) (fun _ => 0)\n"
            "  norm_num [LF, lagAt, Expr.eval, Finset.sum_range_succ, str] at e\n\n#print axioms not_the_chain\n")


def not_the_program(pc, d, text: str, expected: str) -> str:
    """A Lean file: the reader refuses this text, or reads a program that is not the one of link 6."""
    read = f"readLoops {2 * d.n} 1 source"
    says, by = ((f"{read} = none", "loops_refused") if expected == reader.REFUSED else
                (f"∃ P, {read} = some P ∧ P ≠ {pc.program(d)}", "loops_another"))
    return (f"{reader.TOP}\n{pc.pipeline.SOURCE}{pc.pipeline.literal(text)}\n\n"
            f"theorem not_the_program : {says} := by\n  {by} source\n\n#print axioms not_the_program\n")


def seven(rs: list) -> dict:
    """What the report says of link 7."""
    a, b = rs[-2:]
    return {"verdicts": {str(r.link): r.verdict for r in rs}, "7a": a.note, "7b": b.backed}


def with_h_max(H_max: str, n: int = 3) -> dict:
    spec = json.loads(EXAMPLE.read_text())
    return spec | {"n": n, "values": spec["values"] | {"H_max": H_max}}


def command(n: int, H_max: str, folder: Path) -> dict:
    """The command itself, in a process of its own."""
    with tempfile.TemporaryDirectory() as tmp:
        given, stats = Path(tmp) / "in.json", Path(tmp) / "stats"
        given.write_text(json.dumps(with_h_max(H_max, n)))
        done = subprocess.run(["/usr/bin/time", "-f", "%e %M", "-o", str(stats), sys.executable, "-m", "physverify.pipeline_chain",
                               str(given), "--out", f"{tmp}/out", "--compiled", str(folder)],
                              cwd=step.ROOT, capture_output=True, text=True)
        seconds, peak = stats.read_text().split("\n")[-2].split()
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "verdicts": dict(re.findall(r"^\[(\w+)\] ([A-Z ]+)", done.stdout, re.M)), "tail": (done.stdout + done.stderr)[-600:]}


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS), *(step.ROOT / "lean/PhysVerify").glob("*.lean"), EXAMPLE,
             *(step.ROOT / "physverify" / f for f in ("pipeline_chain.py", "pipeline.py", "variational.py", "derivation.py",
                                                      "conserved.py", "expr.py", "lean_backend.py", "chain_c.py", "kernel_c.py")),
             HERE / "check_c_loop_reader.py"]
    return {str(p.relative_to(step.ROOT)): step.sha256(p) for p in sorted(set(files))}


def axioms_ok(text: str, name: str) -> bool:
    found = re.search(rf"'{name}' depends on axioms: \[(.*?)\]", text, re.S)
    return bool(found) and set(re.split(r",\s*", found[1])) <= step.AXIOMS


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_links_chain.json")
    a = ap.parse_args()
    before = hashes()
    for module in HEADERS:
        if step.FORBIDDEN.search(step.text_of(module)):
            return step.refuse(f"{module} has a forbidden word")
    built = subprocess.run(["lake", "build", *PACKAGE, *bound.COUPLED, bound.FIELD], cwd=step.LEAN, capture_output=True, text=True)
    if built.returncode:
        return step.refuse("lake build", built.stdout + built.stderr)
    names = [t for m in OURS for t in re.findall(r"^theorem ([^\s:({]+)", step.text_of(m), re.M)]
    runs: dict = {}
    pc = pipeline()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        failed = compile_into(folder, runs)
        if failed:
            return step.refuse("PROOFS", failed)
        env = environment(folder)
        shown = step.lean(folder, "Shown", f"import LinksChainS\nopen {step.SPACE} {SPACE} PhysVerify\n"
                          + "".join(f"#check @{t}\n#print axioms {t}\n" for t in names), env)
        found = re.findall(rf"'{re.escape(SPACE)}\.([^']+)' (?:depends on axioms: \[(.*?)\]|does not depend)", shown["output"], re.S)
        axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
        print(shown["output"])
        if shown["exit"] or list(axioms) != names or not all(set(ax) <= step.AXIOMS for ax in axioms.values()):
            return step.refuse("the statements or the axioms are not the expected ones")

        d = pc.derive(pc.load(EXAMPLE))
        rs = pc.run_chain(d, folder)
        report = pc.pipeline.table(rs) + "\n\n" + pc.summary(rs)
        print(report, flush=True)
        good = {**dict.fromkeys(["1", "2", "3", "4", "5", "6", "7a"], pc.VERIFIED), "7b": pc.TESTED}
        if pc.exit_code(rs) or {str(r.link): r.verdict for r in rs} != good:
            return step.refuse("EXAMPLE: not every link is VERIFIED or TESTED")
        commands = {}
        for n, H_max in RUNS:
            commands[f"n = {n}, H_max = {H_max}"] = done = command(n, H_max, folder)
            print("RUN", n, H_max, done, flush=True)
            if done["exit"] or done["verdicts"] != good:
                return step.refuse(f"RUN: n = {n}, H_max = {H_max}")

        traps = {}
        for k, (what, bad) in enumerate(wrong_lagrangians(d)):
            got = seven(pc.run_chain(bad, folder))
            verdicts = got["verdicts"]
            proof = step.lean(folder, f"Trap{k}", not_the_chain(pc, bad), env)
            traps[what] = got | {"lean_proves_not_the_chain": not proof["exit"] and axioms_ok(proof["output"], "not_the_chain")}
            print("TRAP", what, traps[what], flush=True)
            if pc.VERIFIED in [verdicts[x] for x in ("3", "4", "5", "6", "7a")] or not traps[what]["lean_proves_not_the_chain"]:
                return step.refuse(f"TRAP: {what}", proof["output"])
        for k, (what, H_max, change, expected) in enumerate(WRONG_C):
            bad = pc.derive(pc.load(with_h_max(H_max)))
            text = change(pc.c_text(bad))
            with tempfile.TemporaryDirectory() as out:
                pc.write(bad, pc.lean_items(bad), Path(out), text)
                bad_rows = pc.run_chain(bad, folder, out=Path(out))
            proof = reader.lean(folder, f"TrapC{k}", not_the_program(pc, bad, text, expected), env)
            traps[what] = seven(bad_rows) | {"exit": pc.exit_code(bad_rows), "the_reader": expected,
                                             "lean_proves_it": not proof["exit"] and axioms_ok(proof["output"], "not_the_program")}
            print("TRAP", what, traps[what], flush=True)
            verdicts = traps[what]["verdicts"]
            if (verdicts != good | {"7a": pc.UNKNOWN, "7b": verdicts["7b"]} or not traps[what]["7a"].startswith("reads_back: ")
                    or not traps[what]["exit"] or not traps[what]["lean_proves_it"]):
                return step.refuse(f"TRAP: {what}", proof["output"])
        with tempfile.TemporaryDirectory() as out:
            pc.write(d, pc.lean_items(d), Path(out))
            (Path(out) / "step.c").write_text(reader.edit("(1.0 / 8.0)", "(1.0 / 9.0)")(pc.c_text(d)))
            bad_rows = pc.run_chain(d, folder, out=Path(out))
        traps[CHANGED_LATER] = seven(bad_rows) | {"exit": pc.exit_code(bad_rows)}
        print("TRAP", CHANGED_LATER, traps[CHANGED_LATER], flush=True)
        if traps[CHANGED_LATER]["verdicts"] != good | {"7a": pc.UNKNOWN, "7b": pc.NOT_TESTED} or not traps[CHANGED_LATER]["exit"]:
            return step.refuse(f"TRAP: {CHANGED_LATER}")
        other = step.lean(folder, "Other", f"import ChainBoundS\nopen {step.SPACE} PhysVerify\n{STIFFER}\n"
                          "#print axioms certificate_for_other_springs\n", env)
        if other["exit"]:
            return step.refuse("TRAP: the certificate is not refused for stiffer springs", other["output"])
        traps["the certificate for n <= 32, used for springs with a2 doubled"] = {"lean_proves_check_is_false": True}
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    if before != hashes():
        return step.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": step.sha256(Path(__file__)),
            "toolchain": (step.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": step.sha256(step.LEAN / "lake-manifest.json"), "headers": HEADERS, "runs": runs,
            "axioms": axioms, "example": {"file": EXAMPLE.name, "verdicts": {str(r.link): r.verdict for r in rs},
                                          "report": report.split("\n")}, "commands": commands, "traps": traps}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
