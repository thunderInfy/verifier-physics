"""One exact solution of the quartic oscillator's step equation: compile the Lean proof, print statements and axioms.

    uv run python research/lagrangian-to-code/quartic_unique_check.py [--write]

1. Compiles lean/QuarticStep.lean with `lake env lean`, the import lines below in front, into a module in a temporary
   directory. Then, importing that module, lean/QuarticUnique.lean with a `#check` and a `#print axioms` for each theorem
   of THEOREMS. Both texts are unchanged.
2. Runs the changed statements (MUTANTS) with the same proofs. Lean must reject each in the theorem named. A rejected
   proof does not show that the changed statement is false; each record says what we know about that, by hand.

Exit 0 only if all of that holds. `--write` records the run in quartic_unique_check.json, which
tests/test_quartic_unique.py compares with the files, without Lean. Needs `lake build PhysVerify.Kernel` in lean/.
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
ROOT = HERE.parents[1]
LEAN = ROOT / "lean"
RECORD = HERE / "quartic_unique_check.json"
IMPORTS = "import PhysVerify.Kernel\nimport Mathlib.Topology.Order.IntermediateValue\n"
STEP, UNIQUE = HERE / "lean/QuarticStep.lean", HERE / "lean/QuarticUnique.lean"
# the two texts, and the modules of ours that the import line reaches
SOURCES = (STEP, UNIQUE, *(LEAN / f"PhysVerify/{m}.lean" for m in ("Expr", "Deriv", "Update", "Kernel")))
NAMESPACE = "PhysVerify.LagrangianToCode.Quartic"
THEOREMS = ("quarticRho_expands", "quartic_existsUnique", "quarticH_solution", "quarticProg_near",
            "quarticProg_18_near_sqrt")
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(r"\b(sorry|admit|native_decide|ofReduceBool|trustCompiler|unsafe|implemented_by|extern"
                       r"|skipKernelTC)\b|^\s*axiom\b", re.M)
LIMIT_KB, LIMIT_S = 8 * 1024 ** 2, 900
REJECTED = "Lean rejected the unchanged proof. That alone does not show the statement false."

# name: (old text, new text, how often the old text occurs, the theorem that must fail, what we know by hand)
MUTANTS = {
    "1 replaced by 1/2 in the bound on q": (
        "≤ |env 2| *", "≤ 1 / 2 * |env 2| *", 1, "quarticProg_near",
        "By hand, not in Lean: this statement is false. |rho| = (1 + h^2 K / 2) |m - m*|, so the bound with 1/2 fails "
        "whenever h and rho are not 0 and h^2 K < 2. Example: J = 0, h = w = q = 1, lam = p = 0 has rho = 1/2, m* = -2/5 "
        "and |q' - q*| = 2/5 > 1/4. Where h^2 K >= 2 the bound with 1/2 is true."),
    "0 <= lam dropped in statement 2": (
        "theorem quartic_existsUnique {h lam w q p : ℝ} (hlam : 0 ≤ lam) :",
        "theorem quartic_existsUnique {h lam w q p : ℝ} :", 1, "quartic_existsUnique",
        "By hand, not in Lean: this statement is false. h = 1, lam = -4, w = q = p = 0 gives m = m^3/2, with the three "
        "solutions 0, sqrt 2 and -sqrt 2."),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in SOURCES}


def mutate(name: str) -> str:
    """The text of QuarticUnique.lean with one statement changed."""
    old, new, count, *_ = MUTANTS[name]
    text = UNIQUE.read_text()
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return text.replace(old, new)


def errors(text: str, output: str) -> list[list[str]]:
    """[theorem, first line of the message] for each error Lean reports, in order."""
    lines, found = text.split("\n"), []
    for number, message in re.findall(r"\.lean:(\d+):\d+: error(?:\([^)]*\))?: (.*)", output):
        heads = (re.match(r"(?:noncomputable )?(?:theorem|lemma|def) (\w+)", s) for s in reversed(lines[:int(number)]))
        found.append([next((h[1] for h in heads if h), "?"), message])
    return found


def lean(name: str, text: str, tmp: str, module: str) -> dict:
    """Compile `text` as the module `module` of the directory tmp, which is on Lean's search path."""
    path, stats = Path(tmp) / f"{module}.lean", Path(tmp) / "stats"
    path.write_text(text)
    env = os.environ | {"PATH": f"{Path.home()}/.elan/bin:{os.environ.get('PATH', '')}", "LEAN_PATH": tmp}
    done = subprocess.run(["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lake", "env", "lean", "-j2",
                           "-DwarningAsError=true", "-R", tmp, "-o", str(path.with_suffix(".olean")), str(path)],
                          cwd=LEAN, env=env, capture_output=True, text=True, timeout=LIMIT_S)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    output = (done.stdout + done.stderr).replace(f"{tmp}/", "")
    print(f"{name}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak), "output": output}


def refuse(why: str, output: str = "") -> int:
    print(f"NOT CHECKED: {why}\n{output}", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help=f"record the run in {RECORD.name}")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        return check(tmp, a.write)


def check(tmp: str, write: bool) -> int:
    before, unique = hashes(), UNIQUE.read_text()
    if FORBIDDEN.search(STEP.read_text() + unique):
        return refuse("a forbidden word in a source")
    asks = "".join(f"#check @{NAMESPACE}.{t}\n#print axioms {NAMESPACE}.{t}\n" for t in THEOREMS)
    step = lean("QuarticStep", IMPORTS + STEP.read_text(), tmp, "QuarticStep")
    if step["exit"]:
        return refuse("QuarticStep.lean", step["output"])
    head = "import QuarticStep\n" + IMPORTS
    run = lean("QuarticUnique", head + unique + "\n" + asks, tmp, "QuarticUnique")
    print(run["output"])
    found = dict(re.findall(rf"'{re.escape(NAMESPACE)}\.(\w+)' depends on axioms: \[(.*?)\]", run["output"], re.S))
    axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
    if run["exit"] or list(axioms) != list(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
        return refuse("a proof, the statements or the axioms")
    mutants = {}
    for name, (*_, must_fail, by_hand) in MUTANTS.items():
        text = head + mutate(name)
        bad = lean(f"changed statement: {name}", text, tmp, "Changed")
        failed = errors(text, bad["output"])
        print(f"  {failed}")
        if not bad["exit"] or {t for t, _ in failed} != {must_fail}:
            return refuse(f"changed statement {name}", bad["output"])
        mutants[name] = {"exit": bad["exit"], "errors": failed, "meaning": f"{REJECTED} {by_hand}"}
    if before != hashes():
        return refuse("a source changed during the run")
    if write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lake env lean -j2 -DwarningAsError=true (QuarticStep.lean as a module, then QuarticUnique.lean)",
            "runs": {n: {k: r[k] for k in ("exit", "wall_s", "peak_kb")}
                     for n, r in (("QuarticStep", step), ("QuarticUnique", run))}, "axioms": axioms,
            "changed_statements": mutants}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
