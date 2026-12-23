"""A damaged formula is refused with a ValueError, and a spec that has one is reported as malformed."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from physverify.expr import parse

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "specs/generated/burgers/rusanov.json"


@pytest.mark.parametrize("text", [
    "uL + )", "2*/uR", "/", "*uL", "+", "uL + ", "", "(", "()", ")", "uL,uR", "(uL", "uL)", "max(uL,", "max()", "2*(uL + *uR)",
    "uL^", "uL^uR", "uL^(", "uL^()", "uL^(1/uR)", "uL^(1/0)", "uL^(1/", "uL^+2", "uL^*", "uL uR", "1.2.3", "sqrt.5", "uL $ uR"])
def test_a_damaged_formula_is_a_value_error(text):
    with pytest.raises(ValueError):
        parse(text)


def test_the_message_names_the_sign():
    with pytest.raises(ValueError, match=r"expected a name, a number or '\(', got '\)'"):
        parse("uL + )")


@pytest.mark.parametrize("text", ["max", "x_1", "_a", "lam", "pi", "Fr*x^(-1/2)", "x^-2.5", "x^((1/2))", ".5*x", "2.*x", "1e-3*x"])
def test_a_name_and_a_number_are_still_read(text):
    assert parse(text) is not None


@pytest.mark.parametrize("module", ["physverify.schemes", "physverify"])
@pytest.mark.parametrize("flux", ["(uL^2 + uR^2)/4 - )", "2*/uR", "uL^2/4 + uR^(1/0)"])
def test_the_command_reports_the_file_as_malformed(module, flux, tmp_path):
    spec = json.loads(SPEC.read_text())
    spec["scheme"]["numerical_flux"] = flux
    path = tmp_path / "damaged.json"
    path.write_text(json.dumps(spec))
    run = subprocess.run([sys.executable, "-m", module, str(path)], cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 3 and run.stdout.startswith("MALFORMED: ") and "Traceback" not in run.stdout + run.stderr


def test_a_formula_past_the_bounds_is_not_called_malformed(tmp_path):
    spec = json.loads(SPEC.read_text())
    spec["scheme"]["numerical_flux"] = "uL^1000000"
    path = tmp_path / "big.json"
    path.write_text(json.dumps(spec))
    for module in ("physverify.schemes", "physverify"):
        run = subprocess.run([sys.executable, "-m", module, str(path)], cwd=ROOT, capture_output=True, text=True)
        assert run.returncode == 3 and run.stdout.startswith("NOT CHECKED: ") and "Traceback" not in run.stderr
