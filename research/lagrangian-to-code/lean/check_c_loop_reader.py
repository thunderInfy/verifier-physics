"""Link 7a and 7b for the chain of n particles: Lean reads the C with loops back as `chainProg n D J`, and the C is tested.

    uv run python research/lagrangian-to-code/lean/check_c_loop_reader.py [--write]

1. Lean compiles CReader, CReaderProof, StepBoundEval, StepBoundIterate, ChainProgram, CLoopReader, CLoopReaderProof and
   CLoopReaderDefined in a temporary directory, with the import lines of HEADERS in front and warnings as errors.
2. For each of the INSTANCES: writes the C of `physverify/chain_c.py`, reads the bytes back from the disk, and Lean checks
   `readLoops (2n) 1 source = some (chainProg n D J)`. The text in the Lean file is taken out again with the decoder of the
   pipeline, and once more from Lean, and both must be the bytes of the C file.
3. For each text of MUTANTS, a change of the C for (n, J) = CHANGED: one theorem that the reader refuses it, or reads another
   program. These proofs succeed, so a timeout or a syntax error cannot be mistaken for a rejection.
4. TEST, not a proof. The compiled C gives the bits of the assignment list of `chainProg` in Python doubles. `assignments` below
   writes that list from the definition in ChainProgram.lean, not from the C, and Lean's own print of `chainProg` must be the
   same list. One more build runs with the sanitizers for addresses and undefined behaviour.

Exit 0 only if all of that holds. `--write` records the run in check_c_loop_reader.json, which tests/test_c_loop_reader.py
compares with the files, without Lean. One Lean process at a time.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from physverify import chain_c, pipeline
from physverify.pipeline import literal

HERE = Path(__file__).resolve().parent
RECORD = HERE / "check_c_loop_reader.json"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cr = _load("check_c_reader_for_loops", HERE / "check_c_reader.py")
chain_program = _load("check_chain_program_for_loops", HERE / "check_chain_program.py")
step = chain_program.step
ROOT, LEAN, sha256, refuse, lean, edit, lines, swap = (
    cr.ROOT, cr.LEAN, cr.sha256, cr.refuse, cr.lean, cr.edit, cr.lines, cr.swap)
REFUSED, ANOTHER = cr.REFUSED, cr.ANOTHER

SPACE = "PhysVerify.LagrangianToCode.CLoopReader"
HEADERS = {
    "CReader": "import PhysVerify.MidpointRounding\n",
    "CReaderProof": "import CReader\n",
    **chain_program.HEADERS,
    "CLoopReader": "import CReader\n",
    "CLoopReaderProof": "import CReaderProof\nimport CLoopReader\nimport ChainProgram\n",
    "CLoopReaderDefined": "import CLoopReaderProof\n",
}
GENERAL = ("unroll_chainTree", "readLoops_defined")
INSTANCES = [(1, 20, "sextic"), (2, 20, "sextic"), (3, 20, "sextic"), (32, 20, "sextic"), (1024, 20, "sextic"),
             (32, 35, "sextic"), (32, 20, "quartic")]
CHANGED = (32, 20, "sextic")
PER_FILE = 24


# ---------------------------------------------------------------- the changed texts, all from the C for CHANGED

def loop(a: int, b: int, target: str) -> str:
    return f"for (int i = {a}; i < {b}; i++) {target} = "


def bound(a: int, b: int, target: str, c: int, d: int):
    return edit(loop(a, b, target), loop(c, d, target))


# the loops over i: (name, A, B, the start of the statement, the result for B + 1, the result for B - 1)
LOOPS = [
    ("t_r", 1, 32, "t_r[i]", ANOTHER, REFUSED),
    ("the start of t_m", 0, 32, "t_m[i]", REFUSED, REFUSED),
    ("t_y", 0, 32, "t_y[i]", REFUSED, REFUSED),
    ("t_s", 1, 32, "t_s[i]", REFUSED, REFUSED),
    ("t_d", 0, 33, "t_d[i]", REFUSED, REFUSED),
    ("t_m in a round", 0, 32, "t_m[i]", REFUSED, ANOTHER),
    ("the final z[i]", 0, 32, "z[i]", REFUSED, ANOTHER),
    ("the final z[i + 32]", 0, 32, "z[i + 32]", REFUSED, ANOTHER),
]
ARRAYS = {"t_m": 32, "t_y": 32, "t_r": 33, "t_s": 33, "t_d": 33}


def resized(name: str, a: int, b: int, target: str, d: int):
    if target != "t_m[i]":
        return bound(a, b, target, a, d)
    return edit(loop(a, b, target), loop(a, d, target), 2, last="round" in name)


def declared(x: str, k: int, new: int):
    """The size in the declaration, not in the statements."""
    return lines(lambda rows: [r.replace(f"{x}[{k}]", f"{x}[{new}]") if r.startswith("    double t_") else r for r in rows])


def moved(first: int, second: int):
    """Exchange two lines, counted from the line of the declaration."""
    def change(rows: list[str]) -> list[str]:
        top = next(k for k, row in enumerate(rows) if row.startswith("    double t_"))
        a, b = top + first, top + second
        rows[a], rows[b] = rows[b], rows[a]
        return rows
    return lines(change)


Y_LOOP = "for (int i = 0; i < 32; i++) t_y[i] = (z[i] + (par[0] * t_m[i]));\n"
Z_LOOP = "    for (int i = 0; i < 32; i++) z[i] = (z[i] + (par[0] * t_m[i]));\n"
ROUNDS = "for (int j = 0; j < 20; j++) {"
S_LOOP = "for (int i = 1; i < 32; i++) t_s[i] = "
PULL = "(t_d[i] - t_d[i + 1])"
END = "        t_s[32] = (-t_y[31]);\n"
BIG = str(2 ** 31)

# what is changed: (the change, what the reader must do)
MUTANTS = {
    **{f"{x}: bound {b + 1} for {b}": (resized(x, a, b, t, b + 1), more) for x, a, b, t, more, _ in LOOPS},
    **{f"{x}: bound {b - 1} for {b}": (resized(x, a, b, t, b - 1), less) for x, a, b, t, _, less in LOOPS},
    "t_r: started at 0": (bound(1, 32, "t_r[i]", 0, 32), REFUSED),
    "t_s: started at 0": (bound(1, 32, "t_s[i]", 0, 32), REFUSED),
    "t_s: started at 2": (bound(1, 32, "t_s[i]", 2, 32), REFUSED),
    "t_y: started at 1": (bound(0, 32, "t_y[i]", 1, 32), REFUSED),
    "the final z[i]: started at 1": (bound(0, 32, "z[i]", 1, 32), ANOTHER),
    "the rounds: started at 1": (edit("(int j = 0;", "(int j = 1;"), REFUSED),
    "one round more": (edit("j < 20", "j < 21"), ANOTHER),
    "one round fewer": (edit("j < 20", "j < 19"), ANOTHER),
    "J = 0": (edit("j < 20", "j < 0"), REFUSED),
    "J = 2^31": (edit("j < 20", f"j < {BIG}"), REFUSED),
    # the form of a loop
    "<= in a loop over i": (edit("i < 32; i++) t_y", "i <= 32; i++) t_y"), REFUSED),
    "<= 31 in a loop over i, the same cells": (edit("i < 32; i++) t_y", "i <= 31; i++) t_y"), REFUSED),
    "<= in the rounds": (edit("j < 20", "j <= 20"), REFUSED),
    "i += 1": (edit("i++) t_y", "i += 1) t_y"), REFUSED),
    "i += 2": (edit("i++) t_y", "i += 2) t_y"), REFUSED),
    "a counter float i": (edit("(int i = 0; i < 32; i++) t_y", "(float i = 0; i < 32; i++) t_y"), REFUSED),
    "a counter unsigned i": (edit("(int i = 0; i < 32; i++) t_y", "(unsigned i = 0; i < 32; i++) t_y"), REFUSED),
    "a counter float j": (edit("(int j", "(float j"), REFUSED),
    "a counter unsigned j": (edit("(int j", "(unsigned j"), REFUSED),
    "a loop over k": (edit(Y_LOOP, Y_LOOP.replace("i", "k").replace("knt", "int")), REFUSED),
    "a start above the bound": (bound(0, 32, "t_y[i]", 33, 32), REFUSED),
    "two statements in one loop body": (edit(
        S_LOOP + "(t_y[i] - t_y[i - 1]);\n", S_LOOP[:-9] + "{ t_s[i] = (t_y[i] - t_y[i - 1]); t_s[i] = t_s[i]; }\n"), REFUSED),
    "two statements on the line of a loop": (edit(Y_LOOP, Y_LOOP[:-1] + " t_s[0] = t_y[0];\n"), REFUSED),
    "a loop in a loop": (edit(Y_LOOP, "for (int i = 0; i < 32; i++) " + Y_LOOP), REFUSED),
    "rounds in rounds": (lambda t: edit("    }\n" + Z_LOOP, "        }\n    }\n" + Z_LOOP)(
        edit(ROUNDS + "\n", ROUNDS + "\n        " + ROUNDS + "\n")(t)), REFUSED),
    "the rounds without a statement": (lines(lambda r: [x for x in r if not x.startswith(" " * 8)][:-7] + r[-7:]), REFUSED),
    "a loop over i without its header": (edit(S_LOOP, "t_s[i] = "), REFUSED),
    "a break": (edit(END, END + "        break;\n"), REFUSED),
    "a #pragma before a loop": (edit("        " + Y_LOOP, "#pragma omp simd\n        " + Y_LOOP), REFUSED),
    # indices
    "t_d[i + 1] to t_d[i]": (edit(PULL, "(t_d[i] - t_d[i])"), ANOTHER),
    "t_d[i + 1] to t_d[i + 2]": (edit(PULL, "(t_d[i] - t_d[i + 2])"), REFUSED),
    "t_d[i + 1] to t_d[i+1]": (edit(PULL, "(t_d[i] - t_d[i+1])"), REFUSED),
    "t_d[i] to t_d[i + 0]": (edit(PULL, "(t_d[i + 0] - t_d[i + 1])"), REFUSED),
    "t_d[i] to t_d[i - 1]": (edit(PULL, "(t_d[i - 1] - t_d[i + 1])"), REFUSED),
    "j in an index": (edit("t_s[0] = t_y[0];", "t_s[0] = t_y[j];"), REFUSED),
    "j in an index of a loop over i": (edit(PULL, "(t_d[i] - t_d[j])"), REFUSED),
    "i in an index outside a loop": (edit("t_s[0] = t_y[0];", "t_s[0] = t_y[i];"), REFUSED),
    "i as a value": (edit(PULL, "(t_d[i] - i)"), REFUSED),
    "2 * i in an index": (edit(PULL, "(t_d[i] - t_d[2 * i])"), REFUSED),
    "a loop that writes one cell 32 times": (edit(loop(0, 32, "t_y[i]"), loop(0, 32, "t_y[0]")), REFUSED),
    "z[64] with 64 state variables": (edit("t_r[0] = z[0];", "t_r[0] = z[64];"), REFUSED),
    "par[1] with one parameter": (edit(Y_LOOP, Y_LOOP.replace("par[0]", "par[1]")), REFUSED),
    "a write to par[0]": (edit(END, END + "        par[0] = t_y[0];\n"), REFUSED),
    # the declaration
    **{f"{x} declared with {k + d} cells for {k}": (declared(x, k, k + d), REFUSED) for d in (-1, 1) for x, k in ARRAYS.items()},
    "t_m and t_y exchanged in the declaration": (edit("t_m[32], t_y[32]", "t_y[32], t_m[32]"), ANOTHER),
    "t_r and t_s exchanged in the declaration": (edit("t_r[33], t_s[33]", "t_s[33], t_r[33]"), ANOTHER),
    "t_y declared twice": (edit("t_y[32], ", "t_y[32], t_y[32], "), REFUSED),
    "t_y not declared": (edit("t_y[32], ", ""), REFUSED),
    "an array that is not used": (edit("t_y[32], ", "t_y[32], t_x[32], "), REFUSED),
    "float arrays": (edit("    double t_m", "    float t_m"), REFUSED),
    "static arrays": (edit("    double t_m", "    static double t_m"), REFUSED),
    # the statements
    "the loops of t_d and t_s exchanged": (moved(8, 10), REFUSED),
    "the loops of t_y and t_m in a round exchanged": (moved(6, 11), REFUSED),
    "the start of t_m missing": (edit("    for (int i = 0; i < 32; i++) t_m[i] = z[i + 32];\n", ""), REFUSED),
    "t_s[32] missing": (edit(END, ""), REFUSED),
    "t_s[0] missing": (edit("        t_s[0] = t_y[0];\n", ""), REFUSED),
    "t_s[32] without its minus": (edit(END, END.replace("(-t_y[31])", "t_y[31]")), ANOTHER),
    "t_r[32] without its minus": (edit("(-z[31])", "z[31]"), ANOTHER),
    "the final loops of z[i] and z[i + 32] exchanged": (moved(13, 14), ANOTHER),
    "the final loop of z[i] missing": (edit(Z_LOOP, ""), ANOTHER),
    "the final loop of z[i] twice": (edit(Z_LOOP, Z_LOOP + Z_LOOP), ANOTHER),
    "the final loop of z[i] inside the rounds": (edit("    }\n" + Z_LOOP, "    " + Z_LOOP + "    }\n"), ANOTHER),
    "+ to - in t_y": (edit(Y_LOOP, Y_LOOP.replace("+ (", "- (")), ANOTHER),
    "a constant of the slope": (edit("(1.0 / 8.0)", "(1.0 / 9.0)"), ANOTHER),
    # the same double, but a quotient of two literals is not one literal
    "1/2 in the slope as a quotient of 1 and 2": (edit("((1.0 / 2.0) + ", "(((1.0 / 1.0) / (2.0 / 1.0)) + "), ANOTHER),
    "t_r and t_s exchanged in the slope": (lines(lambda r: [swap(x, "t_r", "t_s") if "t_d[i] = " in x else x for x in r]), ANOTHER),
    # the end
    "a statement after the last brace": (lambda t: t + "double x;\n", REFUSED),
    "the last brace missing": (lambda t: t.removesuffix("}\n"), REFUSED),
}


# ---------------------------------------------------------------- the Lean files

def program(n: int, J: int, slope: str) -> str:
    return f"chainProg {n} {slope}D {J}"


def name_of(n: int, J: int, slope: str) -> str:
    return f"Chain{n}x{J}{slope}"


TOP = f"import CLoopReaderProof\nopen PhysVerify PhysVerify.LagrangianToCode.StepBound {SPACE}\n"


def instance_file(case: tuple, text: str) -> str:
    n, name = case[0], name_of(*case)
    return (f"{TOP}namespace {name}\n\n{pipeline.SOURCE}{literal(text)}\n\n"
            f"theorem reads_back : readLoops {2 * n} 1 source = some ({program(*case)}) := by\n  read_chain source\n"
            f"#print axioms reads_back\n\nend {name}\n")


def changed_files(text: str) -> dict:
    """module: Lean file, PER_FILE changed texts in each."""
    out = []
    for k, (what, (change, expected)) in enumerate(MUTANTS.items()):
        new = change(text)
        if new == text:
            raise SystemExit(f"NOT CHECKED: {what}: a change that changes nothing")
        read = f"readLoops {2 * CHANGED[0]} 1 text{k}"
        says, by = ((f"{read} = none", "loops_refused") if expected == REFUSED else
                    (f"∃ P, {read} = some P ∧ P ≠ {program(*CHANGED)}", "loops_another"))
        out.append(f"/-! {what} -/\ndef text{k} : String := {literal(new)}\n\n"
                   f"theorem changed{k} : {says} := by\n  {by} text{k}\n#print axioms changed{k}\n\n")
    return {f"Changed{k // PER_FILE}": f"{TOP}\n" + "".join(out[k:k + PER_FILE]) for k in range(0, len(out), PER_FILE)}


def modules(texts: dict) -> dict:
    return {**{name_of(*c): instance_file(c, t) for c, t in texts.items()}, **changed_files(texts[CHANGED])}


# ---------------------------------------------------------------- the test: chainProg in Python doubles

SLOPE = {
    "quartic": "(({r} + {s}) * ((1 / 2) + ((1 / 4) * (({r} * {r}) + ({s} * {s})))))",
    "sextic": "(({r} + {s}) * ((1 / 2) + (((1 / 4) * (({r} * {r}) + ({s} * {s}))) + ((1 / 8) * (((({r} * {r}) * ({r} * {r})) "
              "+ (({r} * {r}) * ({s} * {s}))) + (({s} * {s}) * ({s} * {s})))))))",
}


def assignments(n: int, J: int, slope: str) -> list[str]:
    """`chainProg n D J`, line by line as its definition in ChainProgram.lean says, in the notation of Lean's print."""
    def v(k: int) -> str:
        return f"v[{k}]"
    h, m, y, r, s, d = 2 * n, 2 * n + 1, 3 * n + 1, 4 * n + 1, 5 * n + 2, 6 * n + 3

    def stretch(to: int, x: int) -> list[str]:
        return [f"{v(to + b)} = " + (v(x) if b == 0 else f"(-{v(x + n - 1)})" if b == n else f"({v(x + b)} - {v(x + b - 1)})")
                for b in range(n + 1)]
    one = [*(f"{v(y + i)} = ({v(i)} + ({v(h)} * {v(m + i)}))" for i in range(n)), *stretch(s, y),
           *(f"{v(d + b)} = " + SLOPE[slope].format(r=v(r + b), s=v(s + b)) for b in range(n + 1)),
           *(f"{v(m + i)} = ({v(n + i)} - (((1 / 2) * {v(h)}) * ({v(d + i)} - {v(d + i + 1)})))" for i in range(n))]
    return [*stretch(r, 0), *(f"{v(m + i)} = {v(n + i)}" for i in range(n)), *(J * one),
            *(f"{v(i)} = ({v(i)} + ({v(h)} * {v(m + i)}))" for i in range(n)),
            *(f"{v(n + i)} = (((2 / 1) * {v(m + i)}) - {v(n + i)})" for i in range(n))]


SANITIZE = ["-g", "-O1", "-std=c99", "-ffp-contract=off", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
# (n, J, slope), starts, steps
RUNS = [((1, 20, "sextic"), 4, 1000), ((2, 20, "sextic"), 4, 1000), ((3, 20, "sextic"), 4, 1000), ((3, 20, "quartic"), 4, 1000),
        ((32, 20, "sextic"), 2, 1000), ((32, 35, "sextic"), 2, 1000), ((32, 20, "quartic"), 2, 1000),
        ((1024, 20, "sextic"), 1, 10)]
SANITIZED = [((1, 20, "sextic"), 1, 50), ((32, 20, "sextic"), 1, 50), ((1024, 20, "sextic"), 1, 5)]
H_STEP = 0.125


def build(text: str, n: int, folder: Path, flags: list[str]) -> Path:
    """The program that runs `step` in a loop, with the `main` of the pipeline."""
    (folder / "step.c").write_bytes(text.encode())
    (folder / "main.c").write_text(pipeline.C_MAIN.replace("STATE", str(2 * n)).replace("PARAMS", "1"))
    exe = folder / "main"
    subprocess.run(["cc", *flags, "-o", str(exe), str(folder / "main.c"), "-lm"], check=True, capture_output=True, text=True)
    return exe


def c_bits(exe: Path, z: list[float], steps: int) -> list[list[str]]:
    args = [str(exe), str(steps), "1", *(x.hex() for x in [*z, H_STEP])]
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    return [[float.fromhex(x).hex() for x in line.split()] for line in out.splitlines()]


def python_bits(rows: list[str], n: int, z: list[float], steps: int) -> list[list[str]]:
    code, v, out = compile("\n".join(rows), "chainProg", "exec"), [float("nan")] * (7 * n + 4), []
    v[:2 * n + 1] = [*z, H_STEP]
    for _ in range(steps):
        exec(code, {"v": v})
        out.append([x.hex() for x in v[:2 * n]])
    return out


def same_bits(case: tuple, starts: list, steps: int, folder: Path, flags: list[str], text: str | None = None) -> dict:
    """Compile the text and compare every value after every step. Raises if one bit differs or a value is not finite."""
    n = case[0]
    exe, rows = build(text or chain_c.chain(*case), n, folder, flags), assignments(*case)
    for q, p in starts:
        mine, want = c_bits(exe, [*q, *p], steps), python_bits(rows, n, [*q, *p], steps)
        if len(mine) != steps or mine != want:
            raise AssertionError(f"{case}: the C and chainProg differ")
        if any(x in ("nan", "inf", "-inf") for x in want[-1]):
            raise AssertionError(f"{case}: the run is not finite")
    return {"case": program(*case), "starts": len(starts), "steps": steps, "doubles": len(starts) * steps * 2 * n}


def test_c(texts: dict) -> dict:
    chain = _load("coupled_chain_for_loops", HERE.parent / "coupled_chain.py")
    out = {"compiler": pipeline.compiler(), "sanitizers": " ".join(SANITIZE), "same_bits": [], "same_bits_sanitized": []}
    for key, runs, flags in (("same_bits", RUNS, pipeline.CFLAGS), ("same_bits_sanitized", SANITIZED, SANITIZE)):
        for case, count, steps in runs:
            starts = chain.starts("random", chain.POTENTIALS[case[2]], case[0], count)
            with tempfile.TemporaryDirectory() as tmp:
                out[key].append(same_bits(case, starts, steps, Path(tmp), flags, texts.get(case)))
            print("TEST", key, out[key][-1], flush=True)
    return out


# ---------------------------------------------------------------- the run

def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS), ROOT / "physverify/chain_c.py", HERE.parent / "coupled_chain.py"]
    return {str(p.relative_to(ROOT)): sha256(p) for p in files}


def digest(texts: dict) -> dict:
    return {k: {"characters": len(t), "sha256": hashlib.sha256(t.encode()).hexdigest()} for k, t in texts.items()}


def results() -> dict:
    return {what: expected for what, (_, expected) in MUTANTS.items()}


def axioms_of(run: dict, names: list[str]) -> dict:
    """theorem: its axioms, as Lean printed them. SystemExit if one is missing or has another axiom."""
    found = {t: sorted(re.split(r",\s*", ax)) for t, ax in re.findall(r"'([\w.]+)' depends on axioms: \[(.*?)\]", run["output"], re.S)}
    found |= {t: [] for t in re.findall(r"'([\w.]+)' does not depend on any axioms", run["output"])}
    if run["exit"] or set(found) != set(names) or not all(set(ax) <= step.AXIOMS for ax in found.values()):
        print(run["output"][-6000:], file=sys.stderr)
        raise SystemExit("NOT CHECKED: Lean's answer is not the expected one")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_c_loop_reader.json")
    a = ap.parse_args()
    before, runs, axioms, texts = hashes(), {}, {}, {}
    for path in before:
        if path.endswith(".lean") and step.FORBIDDEN.search((ROOT / path).read_text()):
            return refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", "PhysVerify.MidpointRounding"], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return refuse("lake build", built.stdout + built.stderr)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}

        def checked(module: str, text: str) -> dict:
            done = lean(folder, module, text, env)
            runs[module] = {k: done[k] for k in ("exit", "wall_s", "peak_kb")}
            return done
        for module, header in HEADERS.items():
            done = checked(module, header + (HERE / f"{module}.lean").read_text())
            if done["exit"]:
                return refuse(module, done["output"])
        ask = "".join(f"#check @{t}\n" for t in GENERAL) + "".join(f"#print axioms {t}\n" for t in GENERAL)
        done = lean(folder, "Shown", TOP.replace("import CLoopReaderProof", "import CLoopReaderDefined") + ask, env)
        statements = done["output"].split("'PhysVerify")[0].strip()
        axioms |= axioms_of(done, [f"{SPACE}.{t}" for t in GENERAL])
        print(statements)
        for case in INSTANCES:
            name, path = name_of(*case), folder / f"{name_of(*case)}.c"
            path.write_bytes(chain_c.chain(*case).encode())
            texts[case] = path.read_bytes().decode()
            text = instance_file(case, texts[case])
            done = checked(name, text + f'#eval IO.FS.writeBinFile "{folder}/bytes" {name}.source.toUTF8\n')
            axioms |= axioms_of(done, [f"{name}.reads_back"])
            if pipeline.decode(text).encode() != path.read_bytes() or (folder / "bytes").read_bytes() != path.read_bytes():
                return refuse(f"the text that Lean read for {name} is not the C file")
        for module, text in changed_files(texts[CHANGED]).items():
            axioms |= axioms_of(checked(module, text), re.findall(r"^theorem (\w+)", text, re.M))
        if len(axioms) != len(GENERAL) + len(INSTANCES) + len(MUTANTS):
            return refuse("a theorem is missing")
        printed = [(n, 2, s) for n in (1, 2, 3) for s in ("sextic", "quartic")] + [CHANGED]
        evals = "".join(f'#eval printed "{program(*c)}" ({program(*c)})\n' for c in printed)
        out = lean(folder, "Printed", TOP + chain_program.PRINTER + evals, env)["output"]
    shown = {name: body.splitlines() for name, body in re.findall(r"BEGIN (.*?)\n(.*?)\nEND", out, re.S)}
    if shown != {program(*c): assignments(*c) for c in printed}:
        return refuse("Lean's print of chainProg is not the list of `assignments`", out[-2000:])
    tested = test_c(texts) | {"lean_prints_the_same_list": list(shown)}
    if before != hashes():
        return refuse("a source changed during the run")
    refused = sum(r == REFUSED for r in results().values())
    print(f"{len(MUTANTS)} changed texts: {refused} refused, {len(MUTANTS) - refused} read as another program")
    print(f"axioms: {sorted({x for ax in axioms.values() for x in ax})}")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)), "headers": HEADERS,
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"), "runs": runs, "general": statements.splitlines(),
            "texts": digest({name_of(*c): t for c, t in texts.items()}),
            "modules": digest(modules(texts)),
            "axioms": axioms, "changed": results(), "test": {"what": "a TEST in doubles, not a proof", **tested},
        }, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
