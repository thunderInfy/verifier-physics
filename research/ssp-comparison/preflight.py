"""Validate the frozen tree, import sources and both representations before searching."""

import base64
from hashlib import sha256
from importlib import metadata
from io import BytesIO
import os
from pathlib import Path
import platform
import subprocess
import sys
from zipfile import ZipFile

from protocol import ARCHIVE, HERE, PIN, SCRATCH, THREADS, digest, inputs, require

TREE = "a879e8596b166817f3ab16aa665985833ae92961"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=HERE.parents[1])


def verify():
    for entry in git("ls-tree", TREE).decode().splitlines():
        _, _, blob, name = entry.split()
        require((HERE/name).read_bytes() == git("cat-file", "blob", blob), "changed " + name)
    with ZipFile(ARCHIVE) as actual, ZipFile(BytesIO(
            git("archive", "--format=zip", PIN, "physverify"))) as expected:
        names = actual.namelist()
        require(actual.comment == PIN.encode() and names == expected.namelist()
                and len(set(names)) == len(names)
                and all(actual.read(n) == expected.read(n) for n in names), "archive contents")
    lock = (HERE / "requirements.txt").read_bytes()
    versions = dict(line.split()[0].split("==") for line in lock.decode().splitlines())
    require(sys.version_info[:3] == (3, 12, 15) and sys.implementation.name == "cpython"
            and Path(sys.prefix) == SCRATCH / "env", "interpreter")
    for package, version in versions.items():
        dist = metadata.distribution(package)
        require(dist.version == version and dist.files and
                dist.locate_file("").resolve().is_relative_to(SCRATCH / "env"), "wheel " + package)
        for f in dist.files:
            if f.hash and f.suffix in (".py", ".so"):
                actual_hash = base64.urlsafe_b64encode(sha256(f.read_binary()).digest())
                require(f.hash.mode == "sha256" and actual_hash.rstrip(b"=").decode() == f.hash.value,
                        "wheel file " + package)
    return dict(pin=PIN, tree=TREE, archive_sha256=digest(ARCHIVE.read_bytes()),
                lock_sha256=digest(lock), wheels=versions,
                input_sha256=digest((HERE/"known-pilot.json").read_bytes()))


def inspect_inputs(pilot, pins):
    import nodepy
    pilot.check_environment()
    require(nodepy.__version__ == "1.0.1" and
            all(os.environ[k] == v for k, v in THREADS.items()), "module or threads")
    errors = {}
    for name, data in inputs().items():
        _, node = pilot.prepare(data)
        errors[name] = pilot.conversion_errors(node)
    blas = pilot.np.show_config(mode="dicts")["Build Dependencies"]["blas"]
    cpu = next((line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")), "unknown")
    return dict(pins=pins, cpu=cpu, platform=[platform.system(), platform.machine(),
                                             platform.release(), *platform.libc_ver()],
                interpreter=[platform.python_implementation(), platform.python_version()],
                threads=THREADS, node_module=nodepy.__version__, conversion_errors=errors,
                blas={k: blas[k] for k in ("name", "version", "openblas configuration")})
