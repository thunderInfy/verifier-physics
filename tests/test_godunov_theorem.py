"""The Lean theorem on H2 to H6 for the `godunov` row (research/milestone-burgers/check_godunov.py) and its record.

Without Lean: the committed record is about the current spec, sources, toolchain and Mathlib pin, and the convergence
report uses it only then. With a Lean build: a spec with another `godunov` flux is refused.
"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from physverify import lean_backend
from physverify import spec as S
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / V.THEOREM_DIR / "check_godunov.py"
RAW = (ROOT / "specs/burgers.json").read_bytes()
SHA = S.sha256(RAW)


def _script():
    spec = importlib.util.spec_from_file_location("check_godunov", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _changed() -> bytes:
    """The spec with the last 2 of the `godunov` row's flux, `(...)^2/2`, made a 3: same length, another flux."""
    flux = json.loads(RAW)["schemes"]
    flux = next(r["scheme"]["numerical_flux"] for r in flux if r["slug"] == "godunov")
    old = f'"numerical_flux": "{flux}"'.encode()
    assert RAW.count(old) == 1 and flux.endswith("^2/2")
    return RAW.replace(old, old[:-2] + b'3"')


@pytest.fixture
def copy(tmp_path):
    """A root with only the files the record is checked against."""
    rec = json.loads((ROOT / V.THEOREM_RECORD).read_text())
    for name in [V.THEOREM_RECORD, "lean/lean-toolchain", "lean/lake-manifest.json",
                 *(f"{V.THEOREM_DIR}/{n}" for n in rec["sources"])]:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    return tmp_path


def test_the_record_is_about_the_current_files():
    rec, mod = V.spec_theorem(SHA), _script()
    assert rec and rec["exit"] == 0 and rec["scheme"] == "godunov"
    assert rec["theorem"] == mod.THEOREM and rec["axioms"] == mod.AXIOMS and tuple(rec["sources"]) == mod.SOURCES
    assert set(rec["axioms"].values()) == {"[propext, Classical.choice, Quot.sound]"}


def test_the_lean_text_holds_the_bytes_and_no_shortcut():
    mod = _script()
    text = mod.source(RAW).decode()
    rows = re.findall(r"^  \((\d+), 0x([0-9a-f]+)\)[],]$", text, re.M)
    assert b"".join(bytes.fromhex(h) for _, h in rows) == RAW and all(len(h) == 2 * int(n) for n, h in rows)
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern)\b", text)


@pytest.mark.parametrize("name", ["Godunov.lean", "SpecReader.lean", "GodunovSpec.lean.in", "lean-toolchain",
                                  "lake-manifest.json"])
def test_the_record_lapses_when_a_file_changes(copy, name):
    assert V.spec_theorem(SHA, root=copy)
    path = next(copy.rglob(name))
    path.write_text(path.read_text() + "x")
    assert V.spec_theorem(SHA, root=copy) is None


def test_the_record_does_not_apply_to_other_bytes_or_a_failed_run(copy):
    assert V.spec_theorem(S.sha256(_changed())) is None
    path = copy / V.THEOREM_RECORD
    path.write_text(json.dumps(json.loads(path.read_text()) | {"exit": 1}))
    assert V.spec_theorem(SHA, root=copy) is None


needs_lean = pytest.mark.skipif(
    shutil.which("lake") is None and not (Path.home() / ".elan/bin/lake").exists()
    or not (lean_backend.LEAN_DIR / ".lake/packages/mathlib").is_dir(),
    reason="no Lean toolchain / Mathlib build")


@needs_lean
@pytest.mark.lean
def test_a_changed_flux_fails_the_check(tmp_path):
    """Lean reads the other flux out of the changed bytes, so the theorem about what they say is refused, there and
    nowhere earlier. That the unchanged spec passes is the committed record."""
    raw = _changed()
    path = tmp_path / "burgers.json"
    path.write_bytes(raw)
    r = subprocess.run([sys.executable, str(SCRIPT), "--spec", str(path)], env=lean_backend._env(),
                       capture_output=True, text=True, timeout=1800)
    assert r.returncode == 1 and "NOT CHECKED: lean exit 1" in r.stderr, (r.stdout + r.stderr)[-3000:]
    lines = _script().source(raw).decode().split("\n")
    at = [lines[int(n) - 1] for n in re.findall(r"^<stdin>:(\d+):\d+: error", r.stdout, re.M)]
    assert at and at[0].startswith("theorem reads_fluxes "), r.stdout[-3000:]
    assert re.search(r"reads_fluxes' depends on axioms: \[.*sorryAx", r.stdout), r.stdout[-3000:]
