"""Focused offline replay. Run from the repository root with python -B."""

import json
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from rows import AXIOMS, ROWS, blob, check_rows

PACKAGES_VAR = "CLOSED_CFL_PACKAGES"


def package_libs():
    packages = Path(os.environ.get(PACKAGES_VAR, "lean/.lake/packages")).resolve()
    mathlib = packages / "mathlib"
    lib = Path(".lake/build/lib/lean")
    hint = f"Set {PACKAGES_VAR} to a Lake packages directory with prebuilt dependencies."
    if not (mathlib / ".git").exists():
        raise SystemExit(f"Missing Mathlib Git checkout at {mathlib}. {hint}")
    if not (mathlib / lib / "Mathlib").is_dir():
        raise SystemExit(f"Missing compiled Mathlib modules under {mathlib / lib}. {hint}")

    manifest = json.loads(Path("lean/lake-manifest.json").read_bytes())
    [pin] = [p["rev"] for p in manifest["packages"] if p["name"] == "mathlib"]
    try:
        revision = subprocess.check_output(
            ["git", "-C", mathlib, "rev-parse", "HEAD"], text=True).strip()
    except subprocess.CalledProcessError:
        raise SystemExit(f"Cannot read the Mathlib revision at {mathlib}. {hint}") from None
    if revision != pin:
        raise SystemExit(f"Expected Mathlib {pin} at {mathlib}, found {revision}. {hint}")
    libs = [packages / p["name"] / lib for p in manifest["packages"]]
    return revision, [path for path in libs if path.is_dir()]


def lean(command, env, name, *options, source=None):
    start = monotonic()
    result = subprocess.run(
        [*command, "-j1", "-DwarningAsError=true", *options], cwd="lean", env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(result.stdout, end="")
    print(f"{name} {monotonic() - start:.2f}s", flush=True)
    if result.returncode:
        raise SystemExit(f"{name} failed. For missing imports, check the prebuilt "
                         f"dependencies in {PACKAGES_VAR} or lean/.lake/packages.")
    return result.stdout


def replay():
    start = monotonic()
    # Keep git show local even in a partial clone.
    os.environ["GIT_NO_LAZY_FETCH"] = "1"
    os.environ["GIT_ALLOW_PROTOCOL"] = ""
    try:
        key, types = check_rows()
        for path in ("lean/lean-toolchain", "lean/lake-manifest.json",
                     "lean/PhysVerify/Harten.lean", "lean/PhysVerify/Scheme.lean"):
            assert Path(path).read_bytes() == blob(path), path
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"{exc}\nReplay needs Git, a complete checkout and the original "
                         "commits and blobs listed in research/closed-cfl/README.md.") from None
    toolchain = Path("lean/lean-toolchain").read_text().strip()
    assert toolchain == key["lean_toolchain"]
    revision, libs = package_libs()
    assert revision == key["mathlib_rev"]
    # Unlike the lean proxy, elan run without --install requires a local toolchain.
    command = ["elan", "run", toolchain, "lean"]
    try:
        version = subprocess.check_output([*command, "--version"], cwd="lean", text=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        raise SystemExit(f"Replay requires elan with {toolchain} already installed.") from None
    assert "version " + key["lean_toolchain"].split(":v")[1] + "," in version
    print(version.strip(), "mathlib", revision, flush=True)
    with TemporaryDirectory() as tmp:
        env = {**os.environ, "LEAN_PATH": os.pathsep.join([tmp, *map(str, libs)])}
        out = Path(tmp) / "PhysVerify"
        out.mkdir()
        # Harten.monotone_max_principle has an unused ordered-ring instance.
        lean(command, env, "Harten", "-Dlinter.unusedSectionVars=false",
             "-o", out / "Harten.olean", "PhysVerify/Harten.lean")
        lean(command, env, "Scheme", "-o", out / "Scheme.olean", "PhysVerify/Scheme.lean")
        source = Path(__file__).with_name("Closed.lean").read_text()
        source += "\nopen PhysVerify.Scheme ClosedCFL\n" + "\n".join(types) + "\n"
        log = lean(command, env, "Closed + row checks", "--stdin", source=source)

    required = {row[-1] for row in ROWS} | {"Closed.onSource", "zero_control", "sign_control"}
    reports = re.findall(r"'ClosedCFL\.([^']+)' depends on axioms:\s*\[([^\]]*)\]", log)
    assert {name for name, _ in reports} == required and len(reports) == len(required), log
    for name, deps in reports:
        assert {dep.strip() for dep in deps.split(",")} <= AXIOMS, (name, deps)
    print(f"{len(types)} rows passed, {len(reports)} axiom reports checked, {monotonic() - start:.2f}s total")


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parents[2])
    replay()
