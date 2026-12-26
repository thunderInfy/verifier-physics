"""Links 1 to 7 of the chain: compile the proofs, print the statements and the axioms, run the example and the traps.

    uv run python research/lagrangian-to-code/lean/check_links_chain.py [--write]

1. PROOFS. Like check_chain_bound.py, whose parts it uses: `lake build` of the imported modules, then the files of HEADERS in
   a temporary directory, with these `import` lines in front and warnings as errors. For the files of the C reader the style
   linters are off, as in check_c_loop_reader.py. Every theorem of the LinksChain files may have only the axioms propext, Classical.choice and Quot.sound.
2. THE COMMAND, physverify/pipeline_chain.py, once for each input of RUNS, with its time and its peak memory: links 1 to 6 and
   7a must be VERIFIED and 7b TESTED. n = 32 and the largest n run alone, everything else two at a time.
3. TRAPS. The same functions on Lagrangians with one error, for n = 3 and one of them for the largest n: links 1 to 6 and 7a
   must be UNKNOWN, and Lean must prove that the wrong L is not the chain. The right L with one wrong equation of motion, or
   with one wrong term in the energy: link 1, or link 2, must be UNKNOWN. C texts with one error: links 1 to 6 stay VERIFIED,
   7a must not be, and Lean must prove that the reader refuses the text or reads another program. A step.c that is changed
   after Chain.lean was written must stop 7a and 7b. The certificate of one input used for another, or with one number made
   smaller: links 4 to 6 and 7a must not be VERIFIED, and Lean must prove that `check` is false.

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
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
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
EXAMPLES = {k: HERE.parent / f"chain-{k}.json" for k in ("sextic", "stiff", "harmonic")}
PACKAGE = ["PhysVerify.MidpointRounding", "PhysVerify.Deriv", "PhysVerify.Discrete", "PhysVerify.EulerLagrange",
           "PhysVerify.Conserved"]
BUILT = [*PACKAGE, *bound.COUPLED, bound.FIELD]
OURS = {
    "LinksChain": "import ChainBound\nimport PhysVerify.Deriv\n",
    "LinksChainExec": "import LinksChain\nimport PhysVerify.Discrete\n",
    "LinksChainStep": "import LinksChainExec\n",
    "LinksChainS": "import LinksChainStep\nimport ChainBoundS1\n",
    "LinksChainGeneral": "import LinksChainStep\nimport PhysVerify.Conserved\n",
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
# the right L of chain-stiff.json with one error in what is derived from it: (what, the change, the links that must fail)
WRONG_DERIVED = [
    ("the equation of motion of particle 2 has q2 + q1 in one term",
     lambda d: dataclasses.replace(d, eom=(d.eom[0], once(d.eom[1], "(2*a1*(q2 - q1)", "(2*a1*(q2 + q1)"), *d.eom[2:])), {"1"}),
    ("the energy has 2*a1 for a1 at the spring between 1 and 2",
     lambda d: dataclasses.replace(d, energy=once(d.energy, "a1*(q2 - q1)^2", "2*a1*(q2 - q1)^2")), {"2"}),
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
# (example, what is changed in it); the last one is the largest
RUNS = [("sextic", {}), ("sextic", {"H_max": "2"}), ("stiff", {}), ("harmonic", {}), ("stiff", {"a2": "7/8", "a3": "11/8"}),
        ("sextic", {"h": "1/16", "H_max": "2"}), ("sextic", {"a2": "0"}), ("harmonic", {"a1": "8", "h": "1/8"}), ("stiff", {"n": 32}),
        ("stiff", {"n": 128})]
ALONE = 16      # from this n on, a run has the machine for itself
# The certificate of the stiff example, misused: (what, how the input or the certificate changes, the certificate that `check` refuses)
MISUSED = [
    ("the certificate of chain-sextic.json", lambda pc, d: (d, given(pc, "sextic").cert), "cert"),
    ("h = 1/4 for 1/8", lambda pc, d: (changed(d, h=Fraction(1, 4)), d.cert), "{ cert with h := 1 / 4 }"),
    ("H_max = 2 for 1", lambda pc, d: (changed(d, H_max=Fraction(2)), d.cert), "{ cert with E := 1 }"),
    ("a third of the rounds", lambda pc, d: (d, d.cert | {"J": d.cert["J"] // 3}), "cert"),
    ("n = 4 for N = 3", lambda pc, d: (given(pc, "stiff", n=4), d.cert), "{ cert with N := 4 }"),
    ("K smaller by 1/1000", lambda pc, d: (d, less(d.cert, "K")), "cert"),
    ("res0 smaller by 1/1000", lambda pc, d: (d, less(d.cert, "res0")), "cert"),
    ("B smaller by 1/16", lambda pc, d: (d, d.cert | {"B": d.cert["B"] - Fraction(1, 16)}), "cert"),
]


def changed(d, **values):
    return dataclasses.replace(d, spec=d.spec | {"values": d.spec["values"] | values})


def less(cert: dict, name: str) -> dict:
    return cert | {name: cert[name] * Fraction(999, 1000)}


def environment(folder: Path) -> dict:
    libs = [str(folder), str(step.LEAN / ".lake/build/lib/lean"),
            *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
    return os.environ | {"LEAN_PATH": os.pathsep.join(libs)}


def compile_into(folder: Path, runs: dict | None = None) -> str:
    """Compile the files of HEADERS into `folder`; empty if all is well, else the first error. A file is left out if `folder`
    has it compiled from the same text, the same files before it and the same files of `library`: so do not give a folder that
    others can write to."""
    if not (step.LEAN / ".lake/packages/mathlib").is_dir():
        return "Mathlib not built: run `lake exe cache get && lake build PhysVerify` in lean/"
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    env = environment(folder)
    chain = hashlib.sha256(b"".join(p.read_bytes() for p in sorted({*step.closure(), *library()})))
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


def once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise AssertionError(f"{old!r} is not once in the text")
    return text.replace(old, new)


def wrong_lagrangians(d) -> list[tuple[str, object]]:
    out = []
    for what, old, new in WRONG:
        out.append((what, dataclasses.replace(d, lagrangian=once(d.lagrangian, old, new))))
    return out


def not_the_chain(pc, d) -> str:
    """A Lean file: this L is not the chain. The kernel evaluates it and the chain at one point, in fractions: q = (1, 2, 0, ...),
    v = 0, a1 = 1, a2 = a3 = 0."""
    return (f"import {pc.MODULES}\nopen {pc.OPENS}\n\nset_option linter.all false\n"
            f"set_option maxRecDepth 1000000\nset_option maxHeartbeats 20000000\n{pc.preamble(d)}\n"
            f"theorem not_the_chain : ¬ ∀ a : ℕ → ℝ, IsLagrangian {d.n} (LF a) (a 0) (a 1) (a 2) :=\n"
            f"  General.not_lagrangian (n := {d.n}) (by norm_num) (fun i => if i = 0 then 1 else 0)\n"
            "    (fun i => if i = 0 then 1 else if i = 1 then 2 else 0) (fun _ => 0) (by decide +kernel)\n\n"
            "#print axioms not_the_chain\n")


def not_the_program(pc, d, text: str, expected: str) -> str:
    """A Lean file: the reader refuses this text, or reads a program that is not the one of link 6."""
    read = f"readLoops {2 * d.n} 1 source"
    says, by = ((f"{read} = none", "loops_refused") if expected == reader.REFUSED else
                (f"∃ P, {read} = some P ∧ P ≠ {pc.program(d)}", "loops_another"))
    return (f"{reader.TOP}\n{pc.slope_definition(d)}{pc.pipeline.SOURCE}{pc.pipeline.literal(text)}\n\n"
            f"theorem not_the_program : {says} := by\n  {by} source\n\n#print axioms not_the_program\n")


def refuses_the_certificate(pc, d, cert: str) -> str:
    return (f"import {pc.MODULES}\nopen {pc.OPENS}\n\n{pc.spring_definitions(d)}\n"
            f"theorem refused : ({cert} : ChainNums ℚ).check springs {pc.window(d).rounds} = false := by decide +kernel\n\n"
            "#print axioms refused\n")


def seven(rs: list) -> dict:
    """What the report says of link 7."""
    a, b = rs[-2:]
    return {"verdicts": {str(r.link): r.verdict for r in rs}, "7a": a.note, "7b": b.backed}


def with_(name: str, n: int = 3, **values: str) -> dict:
    spec = json.loads(EXAMPLES[name].read_text())
    return spec | {"n": n, "values": spec["values"] | values}


def given(pc, name: str, n: int = 3, **values: str):
    return pc.derive(pc.load(with_(name, n, **values)))


def run_name(name: str, change: dict) -> str:
    return ", ".join([f"chain-{name}.json", *(f"{k} = {x}" for k, x in change.items())])


def command(name: str, change: dict, folder: Path) -> dict:
    """The command itself, in a process of its own."""
    with tempfile.TemporaryDirectory() as tmp:
        given, stats = Path(tmp) / "in.json", Path(tmp) / "stats"
        given.write_text(json.dumps(with_(name, **change)))
        done = subprocess.run(["/usr/bin/time", "-f", "%e %M", "-o", str(stats), sys.executable, "-m", "physverify.pipeline_chain",
                               str(given), "--out", f"{tmp}/out", "--compiled", str(folder)],
                              cwd=step.ROOT, capture_output=True, text=True)
        seconds, peak = stats.read_text().split("\n")[-2].split()
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "verdicts": dict(re.findall(r"^\[(\w+)\] ([A-Z ]+)", done.stdout, re.M)),
            "rounds": int(re.search(r"^program: chainProg \d+ springD (\d+)", done.stdout, re.M)[1]),
            "report": done.stdout.partition(f"in {tmp}/out\n\n")[2].rstrip("\n").split("\n"), "errors": done.stderr[-600:]}


GOOD = {**dict.fromkeys(["1", "2", "3", "4", "5", "6", "7a"], "VERIFIED"), "7b": "TESTED"}


def trap(kind: str, k: int, folder: Path) -> tuple[str, dict, str]:
    """(what, the record, why this trap was not caught, or empty). In a process of its own: `lean_check` sets LEAN_PATH."""
    pc, env, name = pipeline(), environment(folder), f"Trap{kind.replace(' ', '')}{k}"
    own = folder / name                                    # `lean` writes its time to one file of its folder
    own.mkdir()
    if kind.startswith("L of "):
        example, _, n = kind[5:].partition(" at ")
        what, bad = wrong_lagrangians(given(pc, example, int(n or 3)))[k]
        what = f"chain-{example}.json{n and f', n = {n}'}: {what}"
        rs = pc.run_chain(bad, folder)
        got = seven(rs) | {"exit": pc.exit_code(rs)}
        proof = step.lean(own, name, not_the_chain(pc, bad), env)
        got["lean_proves_not_the_chain"] = not proof["exit"] and axioms_ok(proof["output"], "not_the_chain")
        caught = list(got["verdicts"].values())[:7] == [pc.UNKNOWN] * 7 and got["exit"] and got["lean_proves_not_the_chain"]
    elif kind == "derived":
        what, change, fails = WRONG_DERIVED[k]
        what, proof = f"chain-stiff.json: {what}", {"output": ""}
        rs = pc.run_chain(change(given(pc, "stiff")), folder)
        got = seven(rs) | {"exit": pc.exit_code(rs)}
        caught = got["verdicts"] == GOOD | dict.fromkeys(fails, pc.UNKNOWN) and got["exit"]
    elif kind == "certificate":
        what, misuse, refused = MISUSED[k]
        what = f"the certificate of chain-stiff.json: {what}" if k else f"{what}, for chain-stiff.json"
        bad, cert = misuse(pc, given(pc, "stiff"))
        bad = dataclasses.replace(bad, cert=cert)
        rs = pc.run_chain(bad, folder)
        proof = step.lean(own, name, refuses_the_certificate(pc, bad, refused), env)
        got = seven(rs) | {"4": rs[3].note, "exit": pc.exit_code(rs),
                           "lean_proves_check_is_false": not proof["exit"] and axioms_ok(proof["output"], "refused")}
        caught = (list(got["verdicts"].values())[:7] == [pc.VERIFIED] * 3 + [pc.UNKNOWN] * 4 and got["exit"]
                  and got["lean_proves_check_is_false"])
    elif kind == "C":
        what, H_max, change, expected = WRONG_C[k]
        bad = given(pc, "sextic", H_max=H_max)
        text = change(pc.c_text(bad))
        with tempfile.TemporaryDirectory() as out:
            pc.write(bad, pc.lean_items(bad), Path(out), text)
            rs = pc.run_chain(bad, folder, out=Path(out))
        proof = reader.lean(own, name, not_the_program(pc, bad, text, expected), env)
        got = seven(rs) | {"exit": pc.exit_code(rs), "the_reader": expected,
                           "lean_proves_it": not proof["exit"] and axioms_ok(proof["output"], "not_the_program")}
        caught = (got["verdicts"] == GOOD | {"7a": pc.UNKNOWN, "7b": got["verdicts"]["7b"]} and got["7a"].startswith("reads_back: ")
                  and got["exit"] and got["lean_proves_it"])
    else:
        what, d, proof = CHANGED_LATER, given(pc, "sextic"), {"output": ""}
        with tempfile.TemporaryDirectory() as out:
            pc.write(d, pc.lean_items(d), Path(out))
            (Path(out) / "step.c").write_text(reader.edit("(1.0 / 8.0)", "(1.0 / 9.0)")(pc.c_text(d)))
            rs = pc.run_chain(d, folder, out=Path(out))
        got = seven(rs) | {"exit": pc.exit_code(rs)}
        caught = got["verdicts"] == GOOD | {"7a": pc.UNKNOWN, "7b": pc.NOT_TESTED} and got["exit"]
    return what, got, "" if caught else f"not caught: {got} {proof['output'][:2000]}"


TRAPS = [*((f"L of {name}", k) for name in ("sextic", "stiff") for k in range(len(WRONG))), *(("C", k) for k in range(len(WRONG_C))),
         ("changed later", 0), *(("certificate", k) for k in range(len(MISUSED))), *(("derived", k) for k in range(len(WRONG_DERIVED))),
         (f"L of stiff at {RUNS[-1][1]['n']}", 0)]


def library() -> list[Path]:
    """The files of lean/PhysVerify that a run needs: every PhysVerify module that `lake build` gets in `main`, that a header
    imports, or that a generated Lean file imports, and all that these import. Other files of the library do not count."""
    pc = pipeline()
    heads = [*HEADERS.values(), reader.TOP, *(f"import {m}\n" for m in (*BUILT, pc.MODULES, pc.pipeline.MODULES))]
    walk = step.load("check_step_bound_for_library", HERE / "check_step_bound.py")      # a copy: IMPORTED of `step` stays
    walk.IMPORTED = tuple(re.findall(r"^import (PhysVerify\b[\w.]*)", "".join(heads), re.M))
    return walk.closure()


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS), *library(), *EXAMPLES.values(),
             *(step.ROOT / "physverify" / f for f in ("pipeline_chain.py", "pipeline_family.py", "pipeline.py", "variational.py", "derivation.py",
                                                      "conserved.py", "expr.py", "lean_backend.py", "chain_c.py", "kernel_c.py")),
             HERE / "check_c_loop_reader.py", HERE / "ChainBoundGen.py", HERE / "StepBoundGen.py"]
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
    built = subprocess.run(["lake", "build", *BUILT], cwd=step.LEAN, capture_output=True, text=True)
    if built.returncode:
        return step.refuse("lake build", built.stdout + built.stderr)
    names = [("General." if m == "LinksChainGeneral" else "") + t for m in OURS for t in re.findall(r"^theorem ([^\s:({]+)", step.text_of(m), re.M)]
    runs: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        failed = compile_into(folder, runs)
        if failed:
            return step.refuse("PROOFS", failed)
        env = environment(folder)
        shown = step.lean(folder, "Shown", f"import LinksChainS\nimport LinksChainGeneral\nopen {step.SPACE} {SPACE} PhysVerify\n"
                          + "".join(f"#check @{t}\n#print axioms {t}\n" for t in names), env)
        found = re.findall(rf"'{re.escape(SPACE)}\.([^']+)' (?:depends on axioms: \[(.*?)\]|does not depend)", shown["output"], re.S)
        axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
        print(shown["output"])
        if shown["exit"] or list(axioms) != names or not all(set(ax) <= step.AXIOMS for ax in axioms.values()):
            return step.refuse("the statements or the axioms are not the expected ones")

        # the large ones first, one after the other
        largest, got_largest, wrong = trap(*TRAPS[-1], folder)
        print("TRAP", largest, got_largest, flush=True)
        if wrong:
            return step.refuse(f"TRAP: {largest}", wrong)
        large = {}
        for run in RUNS:
            if run[1].get("n", 3) >= ALONE:
                large[run_name(*run)] = command(*run, folder)
                print("RUN", run_name(*run), large[run_name(*run)], flush=True)
        commands, traps = {}, {}
        with ProcessPoolExecutor(2) as pool:
            asked = {run_name(*run): pool.submit(command, *run, folder) for run in RUNS if run[1].get("n", 3) < ALONE}
            caught = [pool.submit(trap, *t, folder) for t in TRAPS[:-1]]
            for name, job in asked.items():
                commands[name] = job.result()
                print("RUN", name, job.result(), flush=True)
            for job in caught:
                what, got, wrong = job.result()
                traps[what] = got
                print("TRAP", what, got, flush=True)
                if wrong:
                    pool.shutdown(cancel_futures=True)
                    return step.refuse(f"TRAP: {what}", wrong)
        commands |= large
        traps[largest] = got_largest
        for name, done in commands.items():
            if done["exit"] or done["verdicts"] != GOOD:
                return step.refuse(f"RUN: {name}")
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    if before != hashes():
        return step.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": step.sha256(Path(__file__)),
            "toolchain": (step.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": step.sha256(step.LEAN / "lake-manifest.json"), "headers": HEADERS, "runs": runs,
            "axioms": axioms, "commands": commands, "traps": traps}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
