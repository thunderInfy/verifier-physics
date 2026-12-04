"""The '2026-12-04 PIN route (b)' line of benchmark/ARTIFACT_PREREG.md section 12: the 11 route (b) files are
frozen by sha256 before run_route_b.py runs on any round-2 record. Each hash must match the file on disk, on HEAD and
at the main commit the line names, and the line must name every one of them."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PREREG = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
D = "benchmark/artifact_harvest/exec_r2/"
PINS = {
    D + "adapters/CliMA__ClimaTimeSteppers.jl.jl": "86ddcf13da68a3e19759c89720bbf401c5aab06e6ab29883da7af4e615b90894",
    D + "adapters/SciML__RootedTrees.jl.jl": "45dd934ff67f941aabf7920841e27140e767082dc4aaaf826af4d095f392820b",
    D + "adapters/gimli-org__pyGIMLi.py": "f9293f9269fedb570b2f83010a3ac3bbc7f93eafac2d38edc234e16830c4c2a8",
    D + "adapters/idaholab__moose.py": "b9f4253655f62280e3b1dee6b1a9b0e061764303e24d512d6396db94f6452e52",
    D + "adapters/mberto79__XCALibre.jl.jl": "d4ed3301d8a0d32b55891033bd3ba603a39ca4ad18dcea7affde7a8b00b640ad",
    D + "probe.py": "9fc4571e95d34367f7bb4e091cca7c79bce4821932e5dc1006b35f3903ad5f48",
    D + "run_adapter.py": "9a13d26bc471274eabf7a3385886e7d4ff585823022c7a284b86f6befffb386d",
    D + "run_adapter.jl": "4cb947f6fd694e8db2e05c9f0b6d98cd22df88cb3785d7b2db2247ef90e42565",
    D + "stmt_eval.jl": "1486a6f9e30b5ea23451584b61bbf82d61cb82dd2fb72f4928bae0689451de4d",
    D + "run_route_b.py": "9f9c9f89fbd333c46f86f1729d3dca9ce8095005e4c5595b205a2535ba34463d",
    D + "manifest.json": "76067cb951d6d1f98426854f5a6b8472deed4c821b0333ebfc7fbe02f42af8bc",
}


def _git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def _sha_at(rev: str, path: str) -> str:
    p = _git("show", f"{rev}:{path}")
    assert p.returncode == 0, (rev, path, p.stderr.decode())
    return hashlib.sha256(p.stdout).hexdigest()


@pytest.fixture(scope="module")
def pin_line() -> str:
    text = PREREG.read_text()
    sec = text[text.index("\n## 12"):]
    lines = [x for x in sec.splitlines() if x.startswith("- 2026-12-04 PIN route (b)")]
    assert len(lines) == 1, lines
    return lines[0]


def test_eleven_pins():
    assert len(PINS) == 11


@pytest.mark.parametrize("path", sorted(PINS))
def test_file_sha256_on_disk(path):
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == PINS[path]


@pytest.mark.parametrize("path", sorted(PINS))
def test_line_names_each_hash_once(pin_line, path):
    assert pin_line.count(f"{path} {PINS[path]}") == 1, path


@pytest.mark.parametrize("path", sorted(PINS))
def test_sha256_on_head_and_at_the_named_commit(pin_line, path):
    commit = re.search(r"at main ([0-9a-f]{7,40})", pin_line)[1]
    assert _sha_at("HEAD", path) == PINS[path]
    assert _sha_at(commit, path) == PINS[path]


def test_named_commit_is_an_ancestor_of_head(pin_line):
    commit = re.search(r"at main ([0-9a-f]{7,40})", pin_line)[1]
    full = _git("rev-parse", "--verify", f"{commit}^{{commit}}")
    assert full.returncode == 0, full.stderr.decode()
    assert _git("merge-base", "--is-ancestor", full.stdout.decode().strip(), "HEAD").returncode == 0


def test_line_states_control_and_caveats(pin_line):
    assert "control.json CONTINUE (T0015.1 6/6, T0019.1 12/12 COMPUTED, pyGIMLi c = (0,0,0))" in pin_line
    assert "ulp/2" in pin_line and "radius 0" in pin_line
    assert "g++ and gfortran do not" in pin_line
