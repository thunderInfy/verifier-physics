"""The committed freeze of the Python probe env /tmp/w0708/venv-py equals the live env.

venv-py was made with `uv venv` and has no pip, so `pip freeze --all` cannot run in it; the freeze is
`uv pip freeze --python /tmp/w0708/venv-py/bin/python` (what rebuild_env_r6.sh wrote, and it lists every installed
distribution, setuptools included). Skipped where the env is absent (CI).

The interpreter test also skips where the live `sys.version` differs from the committed one: venv-py links to the
system python3.12, and once that is rebuilt the frozen interpreter is no longer installed, so its sha256 cannot be
rechecked. The same version string with a different binary still fails.
"""
import hashlib
import shutil
import subprocess
from pathlib import Path

import pytest

ENV = Path(__file__).resolve().parents[1] / "benchmark" / "claims_r7" / "env"
PY = Path("/tmp/w0708/venv-py/bin/python")

live = pytest.mark.skipif(not PY.exists() or not shutil.which("uv"), reason="/tmp/w0708/venv-py absent")


def test_committed_files_shape():
    freeze = (ENV / "venv-py.freeze.txt").read_text().splitlines()
    assert freeze and all("==" in l for l in freeze) and freeze == sorted(freeze, key=str.lower)
    version, digest = (ENV / "venv-py.interpreter.txt").read_text().splitlines()
    assert version.startswith("3.12.3 ")
    sha, path = digest.split("  ")
    assert len(sha) == 64 and path == str(PY)


@live
def test_live_freeze_equals_committed():
    out = subprocess.run(["uv", "pip", "freeze", "--python", str(PY)], capture_output=True, check=True).stdout
    assert out == (ENV / "venv-py.freeze.txt").read_bytes()


@live
def test_live_interpreter_equals_committed():
    version, digest = (ENV / "venv-py.interpreter.txt").read_text().splitlines()
    got = subprocess.run([str(PY), "-I", "-c", "import sys; print(sys.version)"], capture_output=True, text=True,
                         check=True).stdout.rstrip("\n")
    if got != version:
        pytest.skip(f"the frozen interpreter is no longer installed, so the freeze cannot be rechecked here: "
                    f"live sys.version {got!r}, committed {version!r}")
    assert hashlib.sha256(PY.resolve().read_bytes()).hexdigest() == digest.split("  ")[0]
