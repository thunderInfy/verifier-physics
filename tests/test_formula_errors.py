"""A damaged formula is refused with a ValueError, and a spec that has one is reported as malformed."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from physverify import limits
from physverify.expr import parse
from physverify.schemes import check, expressions, read_spec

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


NESTED = "(" * 3000 + "uL" + ")" * 3000
REFUSED = {                                       # numerical flux of a Burgers spec -> a part of the reason
    "(uL^2+uR^2)/4 - alpha*(uR-uL)/2": "unknown name alpha in scheme.numerical_flux",
    "": 'scheme.numerical_flux is "", not a formula',
    "   ": "not a formula",
    None: "the scheme gives no formula",
    NESTED: "MAX_NESTING = 64",
    "-" * 3000 + "uL": "MAX_NESTING = 64",
    "abs(" * 3000 + "uL" + ")" * 3000: "MAX_NESTING = 64",
    " + ".join(["uL"] * 3000): "MAX_TREE_DEPTH = 200",
    "sign(uL)": "unknown function sign in scheme.numerical_flux",
    "uL^2/2 + tanh(uR - uL)": "unknown function tanh in scheme.numerical_flux",
    "if(uL + uR > 0, uL^2/2, uR^2/2)": "unknown function if in scheme.numerical_flux",
    "if(uL >= uR, if(uL + uR >= 0, uL^2/2, uR^2/2), if(uL >= 0, uL^2/2, 0))": "unknown function if in scheme.numerical_flux",
    "uL^2/2 if uL>0 else uR^2/2": "cannot parse '>0 else uR^2/2'",
    "uL > uR": "cannot parse ' > uR'",
    "u^2/2": "unknown name u in scheme.numerical_flux",
    "F_L": "unknown name F_L in scheme.numerical_flux",
    "max(uL)": "max takes",
    "min()": "expected a name, a number or '('",
    "uL^(uR)": "uR",
    "uL^999999999": "MAX_POWER_EXPONENT = 32",
    "-": "expected None, got None",
    "uL^2/2;": "cannot parse ';'",
    "the flux of Godunov": "trailing input",
    "uL\u00b2/2": "cannot parse",
    "\u00bd*uL": "cannot parse",
    7: "scheme.numerical_flux is 7, not a formula",
    ("uL", "uR"): 'scheme.numerical_flux is ["uL", "uR"], not a formula'}
JUDGED = ["1/uL", "(uL^2/2)/(1-1)", "uL^0.5", "sqrt(uL)*uR/2", "uL^2/2 - lam*uR"]      # formulas: a report, not a refusal


def write(tmp_path, flux, **more):
    spec = json.loads(SPEC.read_text())
    spec["scheme"]["numerical_flux"] = flux
    path = tmp_path / "spec.json"
    path.write_text(json.dumps({**spec, **more}))
    return path


def command(module, path, *flags):
    run = subprocess.run([sys.executable, "-m", module, str(path), "--lean-packages=/nowhere", *flags], cwd=ROOT,
                         capture_output=True, text=True)
    assert "Traceback" not in run.stdout + run.stderr, run.stderr[-500:]
    return run


@pytest.mark.parametrize("flux", REFUSED, ids=lambda x: ascii(x)[:40])
def test_a_flux_we_cannot_take_ends_in_its_reason(flux, tmp_path):
    path, kind = write(tmp_path, flux), "NOT CHECKED" if "MAX_" in REFUSED[flux] else "MALFORMED"
    for module in ("physverify.schemes", "physverify"):
        run = command(module, path, "--json")
        said = json.loads(run.stdout)
        assert run.returncode == 3 and said["file"] == str(path) and said["refused"] == kind
        assert REFUSED[flux] in said["reason"]


@pytest.mark.parametrize("flux", JUDGED)
def test_a_flux_we_can_read_gets_a_report(flux, tmp_path):
    path = write(tmp_path, flux)
    for module in ("physverify.schemes", "physverify"):
        run = command(module, path, "--json")
        report = json.loads(run.stdout)
        assert run.returncode in (0, 1, 3) and report["claims"] and all(c["verdict"] for c in report["claims"])


def test_without_json_the_refusal_is_one_line(tmp_path):
    path = write(tmp_path, "sign(uL)")
    for module, before in (("physverify.schemes", ""), ("physverify", f"{path}: ")):
        run = command(module, path)
        assert run.returncode == 3
        assert run.stdout == f"MALFORMED: {before}unknown function sign in scheme.numerical_flux\n"


@pytest.mark.parametrize("change, reason", [
    ({"pde": {}}, "pde.flux is null, not a formula"), ({"pde": {"flux": 3}}, "pde.flux is 3, not a formula"),
    ({"pde": {"flux": "a*u"}}, "unknown name a in pde.flux"), ({"pde": {"flux": "uL^2/2"}}, "unknown name uL in pde.flux"),
    ({"pde": None}, "pde is null, not a JSON object"), ({"scheme": []}, "scheme is [], not a JSON object"),
    ({"scheme": {}}, "the scheme gives no formula"), ({"scheme": {"update": "u0 - lam*(uR - uL)"}}, "unknown name uL in scheme.update"),
    ({"params": [1]}, "params is [1], not a JSON object"), ({"named_claims": "conservative"}, "not a list of names"),
    ({"named_claims": ["no_such_claim"]}, "no_such_claim")])
def test_the_rest_of_the_spec_is_refused_the_same_way(change, reason, tmp_path):
    path = write(tmp_path, "uL", **change)
    for module in ("physverify.schemes", "physverify"):
        run = command(module, path, "--json")
        assert run.returncode == 3 and reason in json.loads(run.stdout)["reason"]


@pytest.mark.parametrize("text", ["[1, 2]", "3", "{}", "{", '{"pde": {"flux": "u"}}', '{"scheme": {"update": "u0"}}'])
def test_a_file_that_is_no_spec(text, tmp_path):
    path = tmp_path / "spec.json"
    path.write_text(text)
    for module in ("physverify.schemes", "physverify"):
        run = command(module, path, "--json")
        assert run.returncode == 3 and json.loads(run.stdout)["reason"]


def test_a_spec_without_a_name(tmp_path):
    spec = json.loads(SPEC.read_text())
    del spec["name"]
    path = tmp_path / "spec.json"
    path.write_text(json.dumps(spec))
    for module in ("physverify.schemes", "physverify"):
        run = command(module, path, "--json")
        assert run.returncode == 3 and json.loads(run.stdout)["reason"] == "the spec has no name"


def test_a_declared_parameter_and_lam_are_names(tmp_path):
    spec = read_spec(write(tmp_path, "(uL^2+uR^2)/4 - alpha*(uR-uL)/(2*lam)", params={"alpha": "1/2"}))
    assert spec["params"] == {"alpha": "1/2"}


def test_formulas_at_the_bounds_still_run(tmp_path):
    n = limits.MAX_NESTING
    deep = "(" * n + "uL" + ")" * n
    high = " + ".join(["uL/1000"] * (limits.MAX_TREE_DEPTH - 1))
    for flux in (deep, high, "-" * n + "uL"):
        path = write(tmp_path, flux, named_claims=["consistent", "conservative", "monotone_under_cfl"], claims={})
        spec = json.loads(path.read_text())
        del spec["test"]                                          # no grid study: minutes, and no recursion in it
        path.write_text(json.dumps(spec))
        assert check(read_spec(path))["claims"]
        for module in ("physverify.schemes", "physverify"):
            assert json.loads(command(module, path, "--json").stdout)["claims"]


def test_no_spec_of_the_repository_is_near_the_bounds():
    for path in sorted((ROOT / "specs/generated").rglob("*.json")):
        if "pde" not in json.loads(path.read_text()):              # the manifest, reports
            continue
        spec = read_spec(path)
        for where, tree in expressions(spec):
            limits.tree_ok(tree, where)


@pytest.mark.parametrize("text, written_out", [
    ("max(a, b, 0)", "max(max(a, b), 0)"), ("min(a,b,1,2)", "min(min(min(a,b),1),2)"),
    ("max(a, min(b, 1, 2), -a)", "max(max(a, min(min(b, 1), 2)), -a)"), ("max(a**2, b)**3", "max(a^2, b)^3")])
def test_more_arguments_and_the_other_power_sign_give_the_same_tree(text, written_out):
    assert parse(text) == parse(written_out)


@pytest.mark.parametrize("text, written_out", [
    ("max(a,b,1,2,3,4,5,6)", "max(max(max(max(max(max(max(a,b),1),2),3),4),5),6)"),
    ("max(a,b,1,2,3,4,5,6,7)", "max(max(max(max(max(max(max(max(a,b),1),2),3),4),5),6),7)"),
    ("max(max(a,b,1,2,3),b,1,2)", "max(max(max(max(max(max(max(a,b),1),2),3),b),1),2)"),
    ("max(max(a,b,1,2,3),b,1,2,3)", "max(max(max(max(max(max(max(max(a,b),1),2),3),b),1),2),3)"),
    ("max(a,b,1,2,3,max(a,b,1))", "max(max(max(max(max(a,b),1),2),3),max(max(a,b),1))"),
    ("max(a,b,1,2,3,abs(max(a,b,1,2,3,4)))", "max(max(max(max(max(a,b),1),2),3),abs(max(max(max(max(max(a,b),1),2),3),4)))"),
    ("max(a,b,1,2,3,abs(max(a,b,1,2,3,4,5)))",
     "max(max(max(max(max(a,b),1),2),3),abs(max(max(max(max(max(max(a,b),1),2),3),4),5)))")])
def test_the_nesting_bound_counts_more_arguments_as_if_written_out(text, written_out):
    """A list of arguments is no way round the bound, and is not refused earlier than the long form."""
    def result(t):
        try:
            return parse(t)
        except limits.OutsideBounds:
            return "outside"
    assert result(text) == result(written_out)


@pytest.mark.parametrize("text", [
    "a***2", "a* *2", "a**", "a**b", "a**2**3", "max(a,)", "max(,a)", "max(a,b,)", "max()", "max(a)", "min(a)",
    "minmod(a,b,0)", "minmod(a)", "abs(a,b)", "sqrt(a,b)"])
def test_the_wrong_number_of_arguments_or_stars_is_refused(text):
    with pytest.raises(ValueError):
        parse(text)
