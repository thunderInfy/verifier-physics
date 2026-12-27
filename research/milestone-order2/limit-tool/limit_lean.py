"""Running Lean, one process at a time: the modules a generated file imports, then the generated file.

The imported modules are compiled once and kept in a build folder, each with a key made from the hashes of its source,
of the modules before it, of the Lean version and of the Mathlib version.
"""
import hashlib
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
EXACT = HERE.parent / "exact-limit-lean"
BASE = {"PhysVerify/Harten": LEAN / "PhysVerify/Harten.lean",
        "PhysVerify/BurgersOrder2": LEAN / "PhysVerify/BurgersOrder2.lean",
        **{m: EXACT / f"{m}.lean" for m in ("PyClawStep", "Enough", "NotAbove", "ClassLimit", "ClassLimitFull",
                                            "LimitFormula")},
        "LimitCert": HERE / "LimitCert.lean"}
PINS = (LEAN / "lean-toolchain", LEAN / "lake-manifest.json")
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(r"\b(sorry|admit|native_decide|ofReduceBool|ofReduceNat|trustCompiler|unsafe|implemented_by|"
                       r"extern|skipKernelTC|csimp)\b|^\s*axiom\b", re.M)
SECONDS = 600


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*BASE.values(), *PINS)}


class NoLean(Exception):
    """Lean or a built Mathlib is missing."""


class Lean:
    def __init__(self, packages: Path = LEAN / ".lake/packages", build: Path = HERE / ".build"):
        home = Path.home() / ".elan/bin"
        self.lean = shutil.which("lean") or shutil.which("lean", path=str(home))
        libs = [str(p) for p in sorted(packages.glob("*/.lake/build/lib/lean"))]
        if not self.lean or not any((Path(p) / "Mathlib.olean").exists() for p in libs):
            raise NoLean("no `lean`, or no built Mathlib in " + str(packages))
        self.folder = build
        self.path = os.pathsep.join([str(self.folder), *libs])

    def run(self, text_file: Path, *args: str, seconds: int = SECONDS) -> tuple[int, str, float]:
        """Lean on one file: exit code, output, seconds."""
        start = time.monotonic()
        try:
            done = subprocess.run(["nice", self.lean, "-j2", *args, str(text_file)], cwd=LEAN, text=True,
                                  env={**os.environ, "LEAN_PATH": self.path}, capture_output=True, timeout=seconds)
            code, out = done.returncode, done.stdout + done.stderr
        except subprocess.TimeoutExpired:
            code, out = -1, f"stopped after {seconds} s"
        return code, out, time.monotonic() - start

    def prepare(self, say=print):
        """Compile the imported modules whose key has changed."""
        (self.folder / "PhysVerify").mkdir(parents=True, exist_ok=True)
        key = "".join(sha256(p) for p in PINS)
        for module, source in BASE.items():
            text = source.read_text()
            key = hashlib.sha256((key + text).encode()).hexdigest()
            olean, note = self.folder / f"{module}.olean", self.folder / f"{module}.key"
            if olean.exists() and note.exists() and note.read_text() == key:
                continue
            if FORBIDDEN.search(text):
                raise SystemExit(f"{source}: forbidden word {FORBIDDEN.search(text)[0]!r}")
            note.unlink(missing_ok=True)
            copy = self.folder / f"{module}.lean"
            copy.write_text(text)
            code, out, took = self.run(copy, f"--root={self.folder}", "-o", str(olean))
            say(f"{module}: exit {code}, {took:.0f} s")
            if code or "error" in out or "sorry" in out:
                raise SystemExit(f"{module} does not compile:\n{out}")
            note.write_text(key)


def read_axioms(output: str) -> dict:
    """What `#print axioms` printed: {theorem: [axiom, ...]}."""
    out = {n: re.split(r",\s*", a.strip()) for n, a in
           re.findall(r"'([^'\n]+)' depends on axioms: \[(.*?)\]", output, re.S)}
    return out | {n: [] for n in re.findall(r"'([^'\n]+)' does not depend on any axioms", output)}
