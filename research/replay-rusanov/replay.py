"""Offline, serial replay from a local Git object database. See README.md."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import tarfile
import tempfile
import time

REPO = Path.cwd()
PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
VERSION = "4.30.0-rc1"
LEAN_COMMIT = "714601baf118066cbf3f282361339c6d06665b2a"
MATHLIB = "f369f66ea08e49c46a2fffaceb6699e6bef11555"
SPEC = "schemes/burgers-rusanov.json"
CLAIM = "parametric/burgers-rusanov-monotone-sharp.json"
BRIDGE = "research/next-paper/independent-target/RusanovFlagship.lean"
COVER = "08696da8baaaf72661e8c618e2a8cc8507d4992f223a778bd168264259e84743"
GLUE = "bbdf8f3c127850ddda07c313fc2f8510fc916665194b3076534712659e204d4c"
WHOLE = [f"u7_monotonicity_leaf{i}" for i in range(32)] + ["u7_monotonicity_whole"]
GLUED = WHOLE + ["u7_monotone_" + x for x in ("um1", "u0", "up1")] + ["u7_monotone", "u7_monotone3"]
SHARP = ["s0_monotonicity_sharp", "s0_monotonicity_sharp_sqrt"]
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args],
                                   cwd=REPO, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))


def snapshot(root):
    paths = ["lean/lean-toolchain", "lean/lake-manifest.json", "lean/PhysVerify/Harten.lean",
             "lean/PhysVerify/Scheme.lean", "physverify", "tools/sign_cover.py",
             "tools/parametric_record.py", SPEC, CLAIM, BRIDGE]
    with tarfile.open(fileobj=io.BytesIO(git("archive", PIN, "--", *paths))) as archive:
        archive.extractall(root, filter="data")
    require(not list(root.rglob("*.olean")), "unexpected prebuilt project module")
    print("Extracted", PIN)


def environment(root, lean, packages):
    directory = root / "lean"
    pin = (directory / "lean-toolchain").read_text().strip()
    require(pin == f"leanprover/lean4:v{VERSION}", "toolchain pin mismatch")
    env = {"HOME": str(root), "TMPDIR": str(root), "LANG": "C.UTF-8"}
    version = subprocess.check_output([lean, "--version"], env=env, text=True).strip()
    print(version)
    require(f"version {VERSION}," in version and LEAN_COMMIT in version, "wrong Lean")
    libs = [str(directory)]
    deps = json.loads((directory / "lake-manifest.json").read_text())["packages"]
    require(any(p["name"] == "mathlib" and p["rev"] == MATHLIB for p in deps), "Mathlib pin")
    for dep in deps:
        pkg = packages / dep["name"]
        lib = pkg / ".lake/build/lib/lean"
        require(git("-C", pkg, "rev-parse", "HEAD").decode().strip() == dep["rev"],
                f"wrong revision for {dep['name']}")
        if lib.is_dir():
            libs.append(str(lib))
        else:
            print("No prebuilt library for", dep["name"])
    print("Dependency revisions matched:", len(deps), "including Mathlib", MATHLIB)
    return dict(env, LEAN_PATH=os.pathsep.join(libs))


def generate(root, python_libs):
    os.chdir(root)
    sys.path[:0] = [str(root), str(root / "tools")]
    sys.path.extend(python_libs)
    from tools import parametric_record, sign_cover as cover
    from physverify import lean_backend, parametric
    import numpy
    print("Python", sys.version.split()[0], "NumPy", numpy.__version__)

    spec, row = cover._checked(json.loads(Path(SPEC).read_text()))
    require(row["status"] == cover.checks.VERIFIED, "monotonicity check failed")
    whole = cover.whole_obligation(spec, row, "u7")
    glued = cover.gluing_obligation(spec, row, "u7")
    require(glued[:len(whole)] == whole, "coverage differs between files")
    Path("lean/Generated").mkdir()
    for file, items, source, names, digest, results in [
        ("Coverage", whole, cover.source, WHOLE, COVER, "lean_results"),
        ("Generated/U7Gluing", glued, cover.gluing_source, GLUED, GLUE, "lean_gluing_results"),
    ]:
        data = source(items).encode()
        require(hashlib.sha256(data).hexdigest() == digest, f"{file} digest mismatch")
        require([t[0] for t in items] == names, f"{file} names mismatch")
        records = json.loads(git("show", f"{PIN}:benchmark/sign_cover/{results}.json"))
        rec = records["theorems"][digest[:20]]
        require((rec["unit"], rec["name"], rec["theorems"]) == (SPEC, names[-1], len(names)),
                f"{file} archive mismatch")
        Path(f"lean/{file}.lean").write_bytes(data)
        print(file, len(data), digest)

    built = parametric_record.build(root / CLAIM, lean=False)
    record = json.loads(git("show", f"{PIN}:{CLAIM[:-5]}.record.json"))
    require(parametric_record.same_but_lean(built, record), "parametric record mismatch")
    terms = built["theorems"]
    require([t["name"] for t in terms] == SHARP, "sharpness names mismatch")
    require(all(not lean_backend._DENY.search(t["proof"]) for t in terms), "rejected proof")
    # Same header and separators as parametric.certify -> lean_backend.check_batch.
    src = f"import {cover.MODULE}\nopen {cover.OPENS}\n\n{parametric.PREAMBLE}\n"
    src += "".join(lean_backend._theorem(**t) + "\n" for t in terms)
    Path("lean/Sharp.lean").write_bytes(src.encode())
    print("Sharp matches record", hashlib.sha256(src.encode()).hexdigest())


def check(root, lean, env, file, names=(), compile_module=False):
    cmd = [lean, "-j1"]
    if compile_module:
        cmd.extend(["-o", file + ".olean"])
    cmd.append(file + ".lean")
    print("lean", *cmd[1:])
    start = time.monotonic()
    result = subprocess.run(cmd, cwd=root / "lean", env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    print(result.stdout, end="")
    kib = sum(p.stat().st_blocks for p in root.rglob("*")) // 2
    print(f"{file} exit {result.returncode}, {time.monotonic()-start:.1f}s, scratch {kib} KiB")
    require(result.returncode == 0, f"Lean rejected {file}")
    reports = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", result.stdout, re.M)
    require([n for n, _ in reports] == list(names), f"{file} axiom reports mismatch")
    for name, axioms in reports:
        require(set(axioms.split(", ")) == AXIOMS, f"unexpected axioms for {name}")


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use python -IBS")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packages", type=Path, default=Path("lean/.lake/packages"))
    parser.add_argument("--lean", type=Path, default=Path.home() /
                        f".elan/toolchains/leanprover--lean4---v{VERSION}/bin/lean")
    parser.add_argument("--python-lib", action="append", type=Path, default=[])
    args = parser.parse_args()
    lean = args.lean.resolve(strict=True)
    libs = args.python_lib or [Path(sys.executable).parent.parent / "lib" /
                               f"python{sys.version_info.major}.{sys.version_info.minor}/site-packages"]
    libs = [str(p.resolve(strict=True)) for p in libs]
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (80 << 20, 80 << 20))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        snapshot(root)
        env = environment(root, lean, args.packages.resolve(strict=True))
        generate(root, libs)
        for module in ("PhysVerify/Harten", "PhysVerify/Scheme"):
            check(root, lean, env, module, compile_module=True)
        check(root, lean, env, "Sharp", SHARP)
        check(root, lean, env, "Generated/U7Gluing", GLUED, compile_module=True)
        check(root, lean, env, "../" + BRIDGE[:-5], ["flagship_independent"])
        check(root, lean, env, "Coverage", WHOLE)


if __name__ == "__main__":
    main()
