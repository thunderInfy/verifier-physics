"""The program of the chain for every n: compile ChainProgram.lean, print the statements and the axioms, and test the program.

    uv run python research/lagrangian-to-code/lean/check_chain_program.py [--write]

1. PROOFS. Like check_step_bound.py, whose functions it uses: `lake build` of the imported module, then StepBoundEval,
   StepBoundIterate and ChainProgram in a temporary directory, with the `import` lines of HEADERS in front and warnings as
   errors. Every theorem may have only the axioms propext, Classical.choice and Quot.sound.
2. TEST: is it the program we mean? Lean prints `chainProg n D J` with `#eval` for the CASES. The printed assignments run in
   Python doubles from COUNT random starts for each case, and the results must be those of `step` in coupled_chain.py, bit for bit.
   Every variable that is not an input starts as NaN.
3. A WRONG PROGRAM, which must fail this test for n >= 2: each round updates the particles one after the other, and calculates
   all y, s and D again from the partly updated m before each m_i. For n = 1 it is the same program.

Exit 0 only if all of that holds. `--write` records the run in check_chain_program.json. The program coupled_chain.py is read
from this directory's parent if it is there, and otherwise from the commit PROTOTYPE.
"""
import argparse
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_step_bound_for_chain", HERE / "check_step_bound.py")
step = importlib.util.module_from_spec(spec)
spec.loader.exec_module(step)

RECORD = HERE / "check_chain_program.json"
HEADERS = {
    "StepBoundEval": step.HEADERS["StepBoundEval"],
    "StepBoundIterate": step.HEADERS["StepBoundIterate"],
    "ChainProgram": "import StepBoundIterate\n",
}
PROTOTYPE = "e7797514"
J, COUNT = 2, 200
CASES = [(slope, n) for slope in ("quartic", "sextic") for n in (1, 2, 3, 8)]

PRINTER = """
def text : Expr → String
  | .var i => s!"v[{i}]"
  | .lit q => s!"({q.num} / {q.den})"
  | .neg a => s!"(-{text a})"
  | .add a b => s!"({text a} + {text b})"
  | .sub a b => s!"({text a} - {text b})"
  | .mul a b => s!"({text a} * {text b})"
  | _ => "UNEXPECTED"
def printed (name : String) (prog : Prog) : IO Unit := do
  IO.println s!"BEGIN {name}"
  for (x, e) in prog do IO.println s!"v[{x}] = {text e}"
  IO.println "END"
"""


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS)]
    return {str(p.relative_to(step.ROOT)): step.sha256(p) for p in files}


def prototype(folder: Path) -> Path:
    """coupled_chain.py, from the tree or from the commit."""
    path = HERE.parent / "coupled_chain.py"
    if not path.exists():
        path = folder / "coupled_chain.py"
        path.write_bytes(subprocess.run(["git", "show", f"{PROTOTYPE}:research/lagrangian-to-code/coupled_chain.py"],
                                        cwd=step.ROOT, capture_output=True, check=True).stdout)
    return path


def one_by_one(lines: list[str], n: int) -> list[str]:
    """The wrong program. The program is r, m, then J rounds of y, s, D, m, then q and p."""
    before, start, size = 3 * n + 2, 2 * n + 1, 4 * n + 2
    out = lines[:start]
    for j in range(J):
        part = lines[start + j * size:start + (j + 1) * size]
        out += [x for i in range(n) for x in (*part[:before], part[before + i])]
    return out + lines[start + J * size:]


def run(code, n: int, q: list, p: list, h: float) -> tuple[list, list]:
    v = [math.nan] * (7 * n + 4)
    v[:2 * n + 1] = [*q, *p, h]
    exec(code, {"v": v})
    assert v[2 * n] == h
    return v[:n], v[n:2 * n]


def compare(chain, printed: dict) -> list[dict]:
    """TEST. In each case: on how many starts both programs give the bits of `step`."""
    bits = lambda state: [x.hex() for part in state for x in part]                               # noqa: E731
    rows = []
    for slope, n in CASES:
        lines = printed[f"{slope} {n}"]
        assert len(lines) == 2 * n + 1 + J * (4 * n + 2) + 2 * n
        right, wrong = (compile("\n".join(x), slope, "exec") for x in (lines, one_by_one(lines, n)))
        same = [0, 0]
        for q, p in chain.starts("random", chain.POTENTIALS[slope], n, COUNT):
            want = bits(chain.step(slope == "sextic", q, p, J))
            for k, code in enumerate((right, wrong)):
                same[k] += bits(run(code, n, q, p, chain.H_STEP)) == want
        rows.append({"slope": slope, "n": n, "J": J, "starts": COUNT, "same_bits": same[0],
                     "wrong_program_differs": COUNT - same[1]})
        print("TEST", rows[-1])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_chain_program.json")
    a = ap.parse_args()
    before = hashes()
    for path in before:
        if step.FORBIDDEN.search((step.ROOT / path).read_text()):
            return step.refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", "PhysVerify.MidpointRounding"], cwd=step.LEAN, capture_output=True, text=True)
    if built.returncode:
        return step.refuse("lake build", built.stdout + built.stderr)
    names = re.findall(r"^theorem ([^\s:({]+)", step.text_of("ChainProgram"), re.M)
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(step.LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module, header in HEADERS.items():
            done = step.lean(folder, module, header + step.text_of(module), env)
            if done["exit"]:
                return step.refuse(module, done["output"])
            runs[module] = {k: done[k] for k in ("exit", "wall_s", "peak_kb")}
        top = f"import ChainProgram\nopen {step.SPACE} PhysVerify\n"
        shown = step.lean(folder, "Shown", top + "".join(f"#check @{t}\n#print axioms {t}\n" for t in names), env)
        evals = "".join(f'#eval printed "{s} {n}" (chainProg {n} {s}D {J})\n' for s, n in CASES)
        out = step.lean(folder, "Printed", top + PRINTER + evals, env)
        source = prototype(folder)
        source_sha256 = step.sha256(source)
        chain = step.load("coupled_chain_for_test", source)
    found = re.findall(rf"'{re.escape(step.SPACE)}\.([^']+)' (?:depends on axioms: \[(.*?)\]|does not depend)",
                       shown["output"], re.S)
    axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
    print(shown["output"])
    if shown["exit"] or list(axioms) != names or not all(set(ax) <= step.AXIOMS for ax in axioms.values()):
        return step.refuse("the statements or the axioms are not the expected ones")
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    printed = {name: body.splitlines() for name, body in re.findall(r"BEGIN (.*?)\n(.*?)\nEND", out["output"], re.S)}
    if out["exit"] or len(printed) != len(CASES) or "UNEXPECTED" in out["output"]:
        return step.refuse("the programs were not printed", out["output"][-2000:])
    rows = compare(chain, printed)
    if any(r["same_bits"] != COUNT for r in rows):
        return step.refuse("TEST: the printed program does not give the bits of `step`")
    if any((r["wrong_program_differs"] > 0) != (r["n"] > 1) for r in rows):
        return step.refuse("TEST: the wrong program is not told apart for n >= 2, or differs for n = 1")
    if before != hashes():
        return step.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": step.sha256(Path(__file__)),
            "toolchain": (step.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": step.sha256(step.LEAN / "lake-manifest.json"), "headers": HEADERS, "runs": runs,
            "axioms": axioms,
            "test": {"what": "a TEST in doubles, not a proof: the program that Lean prints against `step` of coupled_chain.py",
                     "coupled_chain_sha256": source_sha256, "rows": rows}}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
