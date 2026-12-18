"""Check the archive and ask Lean to type-check each theorem at its parsed input."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from physverify.expr import parse  # noqa: E402

PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
STORE = "papers/scheme-claims/lean_measured_b2cafbe.json"
BENCH = "benchmark/scheme-claims"
CLAIM = "entropy_stable_tadmor"
DIRECT = {
    "schemes/burgers-engquist-osher.json": "engquistOsher",
    "schemes/burgers-lax-friedrichs.json": "laxFriedrichs",
    "schemes/burgers-rusanov.json": "rusanov",
}
# (reading id, one-based reading index, theorem)
READINGS = {
    "specs/burgers-engquist-osher-integral.json": ("C09", 1, "integralEO"),
    "specs/burgers-godunov-squared-form.json": ("C17", 2, "squaredGodunov"),
    "specs/burgers-rusanov-u-squared.json": ("C20", 1, "doubledRusanov"),
}
PACKAGES_ENV = "PINNED_INTERFACE_PACKAGES"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def blob(path, rev=PIN):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT)


def benchmark(replaced, refs):
    path = f"{BENCH}/claims.json"
    old = blob(path)
    for ref in refs:
        require(old == blob(path, ref), f"claims changed since {ref}")
    for src, dst in replaced.items():
        old = old.replace(f'"../../{src}"'.encode(), f'"../../{dst}"'.encode())
    require(old == (ROOT / path).read_bytes(), "benchmark drift beyond path migration")
    groups = {p: [] for p in READINGS}
    for item in json.loads(old)["claims"]:
        for i, reading in enumerate(item["readings"], 1):
            for c in reading["formalization"]:
                path = c.get("spec")
                if path in groups:
                    key, index, _ = READINGS[path]
                    require((item["id"], i) == (key, index) and c.get("override", {}) == {}
                            and c["expected"] is True and c["relation"] == "same"
                            and reading["actual"]["verdict"] == "VERIFIED", path)
                    groups[path].append(c["claim"])
    return groups


def inputs():
    archive = (ROOT / STORE).read_bytes()
    require(archive == blob(STORE), "measured store drift")
    data = json.loads(archive)
    refs = (data["commit"], data["file_commit"])
    rows = [(unit, c) for unit, record in data["specs"].items() for c in record["claims"]
            if c["claim"] == CLAIM and c["verdict"] == "VERIFIED"]
    wanted = dict(DIRECT)
    for p, (_, _, name) in READINGS.items():
        wanted[f"{BENCH} {json.dumps([p, {}])}"] = name
    require(sorted(unit for unit, _ in rows) == sorted(wanted), "positive unit set changed")
    table = (ROOT / "benchmark/sign_cover/ASSURANCE_PIN.md").read_text()
    require(table.splitlines().count(f"| {CLAIM} | VERIFIED | exact Python only | 6 |") == 1,
            "assurance count changed")

    # Load the map alone, without importing the optional numerical study dependencies.
    paths = runpy.run_path(str(ROOT / "physverify/spec/replaced.py"))
    groups = benchmark(paths["REPLACED"], refs)
    specs = {}
    for unit, claim in rows:
        record = data["specs"][unit]
        require(record["commit"] == refs[0] and "lean_check" not in claim and
                claim["guarantee"] == "exact; semi-discrete inequality only, time stepping not certified",
                unit)
        if unit in DIRECT:
            require(record["kind"] == "schemes" and paths["same_bytes"](unit, ROOT), unit)
            old, current = unit, paths["REPLACED"][unit]
        else:
            p, override = json.loads(unit.removeprefix(BENCH + " "))
            require(record["kind"] == "bench" and override == {}, unit)
            old = current = f"{BENCH}/{p}"
        raw = (ROOT / current).read_bytes()
        for ref in (PIN, *refs):
            require(raw == blob(old, ref), f"{current} differs from {ref}:{old}")
        spec = json.loads(raw)
        names = spec["named_claims"] if unit in DIRECT else groups[p]
        require(names == [c["claim"] for c in record["claims"]] and CLAIM in names
                and CLAIM in spec["named_claims"] and not spec.get("params"), unit)
        print(unit, "->", wanted[unit], hashlib.sha256(raw).hexdigest(), flush=True)
        specs[wanted[unit]] = spec
    return data["key"], specs


def term(e):
    """Only constructors appearing in these six trees. No algebra here."""
    if e.kind == "var" and e.name in ("u", "uL", "uR", "lam"):
        return e.name
    if e.kind == "lit" and e.q in (2, 3, 4):
        return f"({int(e.q)} : ℝ)"
    if e.kind == "powi" and e.q in (2, 3):
        return f"({term(e.args[0])} ^ ({e.q} : ℕ))"
    if e.kind == "sqrt":
        return f"(Real.sqrt {term(e.args[0])})"
    ops = {"add": "+", "sub": "-", "mul": "*", "div": "/"}
    if e.kind in ops:
        return f"({term(e.args[0])} {ops[e.kind]} {term(e.args[1])})"
    raise ValueError(f"outside the pinned fragment: {e}")


def binding(name, spec):
    f = spec["pde"]["flux"]
    c = spec["claims"]["entropy_stability"]
    if "eta" in c:
        require(set(c) == {"eta", "q"}, name)
        eta, q, v = c["eta"], c["q"], "2*u"
    else:
        require(f == "u^2/2" and c in ({}, {"cfl": "1"}), name)
        eta, q, v = "u^2/2", "u^3/3", "u"
    flux = term(parse(spec["scheme"]["numerical_flux"]))
    args = "uL uR"
    domain = ""
    if "cfl" in c:
        args += " lam"
        domain = "0 < lam → lam * |uL| ≤ 1 → lam * |uR| ≤ 1 →"
    # Expand the target independently of the file's Interface, Pair and Q definitions.
    return f"""
example : ∀ {args} : ℝ, {domain}
    let f := fun u : ℝ => {term(parse(f))}
    let η := fun u : ℝ => {term(parse(eta))}
    let q := fun u : ℝ => {term(parse(q))}
    let v := fun u : ℝ => {term(parse(v))}
    let F := {flux}
    (ConvexOn ℝ Set.univ η ∧ ∀ u : ℝ,
      HasDerivAt η (v u) u ∧
      (∃ k : ℝ, 0 ≤ k ∧ HasDerivAt v k u) ∧
      ∃ s : ℝ, HasDerivAt f s u ∧ HasDerivAt q (v u * s) u) ∧
    0 ≤ (v uR * f uR - q uR) - (v uL * f uL - q uL) - (v uR - v uL) * F :=
  PinnedInterface.{name}
"""


def lean_path(lean, rev, source):
    packages = Path(os.environ.get(PACKAGES_ENV, lean / ".lake/packages"))
    hint = f"Set {PACKAGES_ENV} to an absolute prebuilt packages directory."
    require(packages.is_absolute(), hint)
    require(packages.is_dir(), f"Missing dependency cache at {packages}. {hint}")
    mathlib = packages / "mathlib"
    require((mathlib / ".git").exists(), f"Missing Mathlib git checkout at {mathlib}. {hint}")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=mathlib, text=True)
    require(head.strip() == rev, f"Expected Mathlib revision {rev}, found {head.strip()}. {hint}")
    for module in re.findall(r"^import (Mathlib[.][\w.]+)", source, re.MULTILINE):
        obj = mathlib / ".lake/build/lib/lean" / (module.replace(".", "/") + ".olean")
        require(obj.is_file(), f"Missing prebuilt Mathlib module {obj}. {hint}")
    libs = sorted(packages.glob("*/.lake/build/lib/lean"))
    return os.pathsep.join(map(str, libs))


def replay(key, specs):
    lean = ROOT / "lean"
    toolchain = key["lean_toolchain"]
    require((lean / "lean-toolchain").read_text().strip() == toolchain, f"Expected {toolchain}")
    source = (HERE / "Interface.lean").read_text()
    source += "\n" + (HERE / "LF.lean").read_text()
    path = lean_path(lean, key["mathlib_rev"], source)
    source += "".join(binding(name, spec) for name, spec in specs.items())
    result = subprocess.run(["lean", "-j1", "-DwarningAsError=true", "--stdin"],
                            env=dict(os.environ, ELAN_TOOLCHAIN=toolchain, LEAN_PATH=path),
                            cwd=lean, input=source, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    print(result.stdout, end="")
    result.check_returncode()
    found = set()
    for name, deps in re.findall(r"'PinnedInterface\.(\w+)' depends on axioms: \[([^\]]*)\]", result.stdout):
        require(set(deps.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}, name)
        found.add(name)
    controls = {"star_spec", "diagonal", "droppedBound", "wrongDirection", "scaleCheck"}
    supplement = {"lfFactor", "lfFailure", "lfThreshold"}
    require(found == set(specs) | controls | supplement, "missing or unexpected axiom reports")
    print("All six archive bindings, controls and the LF supplement passed.")


if __name__ == "__main__":
    try:
        replay(*inputs())
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(f"Replay failed: {err}")
