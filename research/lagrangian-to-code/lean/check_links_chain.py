"""Links 1 to 6 of the chain: compile the proofs, print the statements and the axioms, run the example and the traps.

    uv run python research/lagrangian-to-code/lean/check_links_chain.py [--write]

1. PROOFS. Like check_chain_bound.py, whose parts it uses: `lake build` of the imported modules, then the files of HEADERS in
   a temporary directory, with these `import` lines in front and warnings as errors. Every theorem of the LinksChain files may
   have only the axioms propext, Classical.choice and Quot.sound.
2. THE EXAMPLE. physverify/pipeline_chain.py on ../chain-sextic.json: links 1 to 6 must be VERIFIED.
3. TRAPS. The same command on Lagrangians with one error: links 3 to 6 must not be VERIFIED, and Lean must prove that the
   wrong L is not the chain. Lean must refuse the certificate for one round fewer and for stiffer springs.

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
HEADERS = bound.HEADERS | OURS
SPACE = f"{step.SPACE}.Links"
# one error each: (what, text in L, what stands there instead)
WRONG = [
    ("a1 of the spring between 1 and 2 is doubled", "a1*(q2 - q1)^2", "2*a1*(q2 - q1)^2"),
    ("the spring between 1 and 2 has q2 + q1", "a1*(q2 - q1)^2", "a1*(q2 + q1)^2"),
    ("a wall spring is missing", "a1*q1^2 + a2*q1^4 + a3*q1^6 + ", ""),
    ("a spring between 1 and 3 is added", " - (", " - (a1*(q3 - q1)^2 + "),
]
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
        done = step.lean(folder, module, text, env)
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


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS), *(step.ROOT / "lean/PhysVerify").glob("*.lean"), EXAMPLE,
             *(step.ROOT / "physverify" / f for f in ("pipeline_chain.py", "pipeline.py", "variational.py", "derivation.py",
                                                      "conserved.py", "expr.py", "lean_backend.py"))]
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
        if pc.exit_code(rs) or rs[-1] != pc.SEVENTH:
            return step.refuse("EXAMPLE: links 1 to 6 are not all VERIFIED")

        traps = {}
        for k, (what, bad) in enumerate(wrong_lagrangians(d)):
            verdicts = {str(r.link): r.verdict for r in pc.run_chain(bad, folder)}
            proof = step.lean(folder, f"Trap{k}", not_the_chain(pc, bad), env)
            traps[what] = {"verdicts": verdicts, "lean_proves_not_the_chain": not proof["exit"] and axioms_ok(proof["output"],
                                                                                                            "not_the_chain")}
            print("TRAP", what, traps[what], flush=True)
            if pc.VERIFIED in [verdicts[x] for x in "3456"] or not traps[what]["lean_proves_not_the_chain"]:
                return step.refuse(f"TRAP: {what}", proof["output"])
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
                                          "report": report.split("\n")}, "traps": traps}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
