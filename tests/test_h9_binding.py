"""H9 compares the setup with the selected numerical flux, including on a convergence cache hit."""
import json
from pathlib import Path

import pytest

from physverify import spec as S
from physverify.solvers import clawpack as K
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "specs/burgers.json"
FIX = ROOT / "tests/fixtures/clawpack"
SETUP = str(FIX / "setup_fixed_step.py")


def scheme(spec, slug="godunov"):
    return next(s for s in spec["schemes"] if s["slug"] == slug)


def implied(result):
    return next(f for f in result["flux"] if f["check"] == "implied flux")


def write_binding(tmp_path, spec, binding):
    """Write just the two files read by --spec, with both hashes correct even for a misleading binding."""
    path = tmp_path / "burgers.json"
    path.write_bytes(S.dump(spec))
    out = tmp_path / "generated/burgers"
    out.mkdir(parents=True, exist_ok=True)
    cfg = out / "numerics_config.json"
    cfg.write_bytes(S.dump(binding))
    manifest = {"spec_sha256": S.sha256(path.read_bytes()), "files": {cfg.name: S.sha256(cfg.read_bytes())}}
    (out / "MANIFEST.json").write_bytes(S.dump(manifest))
    return path, cfg


@pytest.mark.parametrize("slug,pt,solver,expected", [
    ("engquist-osher", "(1, -2)", "2", "5/2"),
    ("broken-roe-no-entropy-fix", "(-1, 2)", "0", "1/2"),
])
def test_same_slug_name_and_bound_different_flux(tmp_path, capsys, slug, pt, solver, expected):
    spec = S.loads(SPEC.read_bytes())
    scheme(spec)["scheme"] = scheme(spec, slug)["scheme"]
    binding = S.numerics_config(spec)
    assert binding["scheme"] == "godunov" and binding["required"]["cfl_bound"] == "1"
    assert V.required_for(spec, "godunov", binding) == binding
    result = K.link(SETUP, binding)
    assert result["exit"] == 1 and list(result["summary"]["not met"]) == ["H9"]
    line = implied(result)
    expr = scheme(spec)["scheme"]["numerical_flux"]
    assert line == K.implied_flux_matches(expr, True)
    assert line["verdict"] == "REFUTED" and expr in line["claim"]
    cx = line["counterexample"]
    assert (cx["point"], cx["implied flux"], cx["spec flux"]) == (f"(uL, uR) = {pt}", solver, expected)

    path, cfg = write_binding(tmp_path, spec, binding)
    for option, arg in (("--spec", path), ("--required", cfg)):
        assert K.main([SETUP, option, str(arg), "--json"]) == 1
        cli = json.loads(capsys.readouterr().out)
        assert implied(cli) == line
        assert ("spec" in cli) == (option == "--spec")


@pytest.mark.parametrize("source,formula,faces", [
    ("godunov", K.GODUNOV_SQUARE, 13),
    ("godunov-max-form", K.GODUNOV_BURGERS, 17),
])
@pytest.mark.parametrize("efix,fixture", [
    (True, "setup_fixed_step.py"), (False, "setup_fixed_step_no_efix.py"),
])
def test_godunov_compares_the_supplied_form(tmp_path, capsys, source, formula, faces, efix, fixture):
    spec = S.loads(SPEC.read_bytes())
    scheme(spec)["scheme"] = scheme(spec, source)["scheme"]
    binding = S.numerics_config(spec)
    expr = binding["spec_scheme"]["scheme"]["numerical_flux"]
    assert binding["scheme"] == "godunov" and expr == formula
    setup = FIX / fixture
    result = K.link(setup, binding)
    line = implied(result)
    assert line == K.implied_flux_matches(expr, efix)
    assert line["verdict"] == ("PASS" if efix else "REFUTED")
    assert result["exit"] == (0 if efix else 1)
    path, _ = write_binding(tmp_path, spec, binding)
    assert K.main([str(setup), "--spec", str(path)]) == result["exit"]
    output = capsys.readouterr().out
    assert expr in line["claim"] and line["claim"] in output
    if efix:
        assert len(line["faces"]) == faces
    else:
        cx = line["counterexample"]
        assert (cx["point"], cx["implied flux"], cx["spec flux"]) == ("(uL, uR) = (-1, 2)", "1/2", "0")
        assert str(cx) in output


@pytest.mark.parametrize("change", [
    {"pde": {"flux": "u"}}, {"pde": {"flux": "u^2/2", "state": ["u"]}}, {"params": {}},
    {"scheme": []}, {"scheme": {}}, {"scheme": {"numerical_flux": ["uL"]}},
    {"scheme": {"numerical_flux": K.GODUNOV_SQUARE, "update": "0"}},
    {"scheme": {"numerical_flux": "1/(uL-uL)"}}, {"name": None},
])
def test_unsupported_bindings_never_reach_the_flux_checker(change, monkeypatch):
    binding = S.numerics_config(S.loads(SPEC.read_bytes()))
    binding["spec_scheme"].update(change)
    monkeypatch.setattr(K, "implied_flux_matches", lambda *args: pytest.fail("unsupported binding"))
    result = K.link(SETUP, binding)
    assert result["exit"] == 3 and implied(result)["verdict"] == "UNRESOLVED"
    assert "spec_scheme" in implied(result)["why"]


@pytest.mark.parametrize("change", [{}, {"spec_scheme": None}, {"spec_scheme": []}, {"scheme": ["godunov"]}])
def test_required_without_a_valid_binding_has_no_slug_fallback(tmp_path, capsys, change):
    binding = S.numerics_config(S.loads(SPEC.read_bytes()))
    del binding["spec_scheme"]  # the original slug-only --required format
    binding.update(change)
    path = tmp_path / "required.json"
    path.write_bytes(S.dump(binding))
    assert K.main([SETUP, "--required", str(path), "--json"]) == 3
    result = json.loads(capsys.readouterr().out)
    assert "spec" not in result and implied(result)["verdict"] == "UNRESOLVED"
    assert "H9" in result["summary"]["not decided"]


def test_matching_manifest_cannot_substitute_a_binding(tmp_path, capsys):
    spec = S.loads(SPEC.read_bytes())
    good = S.numerics_config(spec)
    scheme(spec)["scheme"] = scheme(spec, "engquist-osher")["scheme"]
    path, cfg = write_binding(tmp_path, spec, good)
    assert K.main([SETUP, "--spec", str(path)]) == 2
    assert "does not match" in capsys.readouterr().out
    assert K.main([SETUP, "--required", str(cfg)]) == 0
    assert "sha256" not in capsys.readouterr().out
    changed = S.numerics_config(spec)
    changed["required"]["efix"] = 1  # equal to True under Python dict equality
    write_binding(tmp_path, spec, changed)
    assert K.spec_binding(path)[0] is None


@pytest.mark.parametrize("case,exit_code,status", [
    ("honest", 0, V.CERTIFIED), ("swap", 1, V.REFUTED), ("pde", 3, V.NOT_CERTIFIED),
    ("params", 3, V.NOT_CERTIFIED), ("other slug", 3, V.NOT_CERTIFIED), ("max", 0, V.CERTIFIED),
])
def test_convergence_uses_selected_row_even_when_binding_names_another(tmp_path, capsys, case, exit_code, status):
    spec = S.loads(SPEC.read_bytes())
    selected, other = scheme(spec), scheme(spec, "engquist-osher")
    spec["solver_binding"]["scheme"] = other["slug"]
    if case == "swap":
        selected["scheme"], other["scheme"] = other["scheme"], selected["scheme"]
    elif case == "max":
        selected["scheme"] = scheme(spec, "godunov-max-form")["scheme"]
    elif case == "pde":
        spec["system"]["pde"]["flux"] = "u"
    elif case == "params":
        selected["params"] = {}
    elif case == "other slug":
        selected = scheme(spec, "godunov-max-form")
    path, cfg = write_binding(tmp_path, spec, S.numerics_config(spec))
    report = S.loads((SPEC.parent / "generated/burgers/convergence_report.json").read_bytes())
    report["spec_sha256"] = S.sha256(path.read_bytes())
    (cfg.parent / "convergence_report.json").write_bytes(S.dump(report))
    assert V.main([str(path), "--scheme", selected["slug"], "--run", SETUP, "--json"]) == exit_code
    result = json.loads(capsys.readouterr().out)
    bound = result["run"]["required"]["spec_scheme"]
    assert bound["name"] == selected["name"] and bound["scheme"] == selected["scheme"]
    assert bound["pde"] == spec["system"]["pde"]
    rows = {h["id"]: h for h in result["schemes"][0]["hypotheses"]}
    assert rows["H9"]["status"] == status
    if case == "swap":
        assert "(1, -2)" in rows["H9"]["reason"] and rows["H7v"]["status"] == V.CERTIFIED


@pytest.mark.parametrize("case", ["missing", "pde", "scheme", "numerical_flux"])
def test_malformed_run_inputs_are_refused_before_report_generation(tmp_path, case):
    spec = S.loads(SPEC.read_bytes())
    if case == "missing":
        del spec["solver_binding"]
    elif case == "pde":
        spec["system"]["pde"] = {}
    elif case == "scheme":
        scheme(spec)["scheme"] = None
    else:
        scheme(spec)["scheme"]["numerical_flux"] = True
    path, _ = write_binding(tmp_path, spec, S.numerics_config(S.loads(SPEC.read_bytes())))
    assert K.main([SETUP, "--spec", str(path)]) == 2
    with pytest.raises(SystemExit) as exc:
        V.main([str(path), "--scheme", "godunov", "--run", SETUP, "--json"])
    assert exc.value.code == 2


def test_other_pde_with_matching_generated_config(tmp_path, capsys):
    spec = S.loads(SPEC.read_bytes())
    spec["system"]["pde"]["flux"] = "u"
    path, cfg = write_binding(tmp_path, spec, S.numerics_config(spec))
    for option, arg in (("--spec", path), ("--required", cfg)):
        assert K.main([SETUP, option, str(arg), "--json"]) == 3
        line = implied(json.loads(capsys.readouterr().out))
        assert line["verdict"] == "UNRESOLVED" and "pde" in line["why"]


@pytest.mark.parametrize("slug", ["engquist-osher", "broken-roe-no-entropy-fix"])
def test_no_efix_does_not_license_substitutions_under_the_godunov_slug(slug):
    spec = S.loads(SPEC.read_bytes())
    scheme(spec)["scheme"] = scheme(spec, slug)["scheme"]
    spec["solver_binding"]["required"]["efix"] = False
    res = K.link(FIX / "setup_fixed_step_no_efix.py", S.numerics_config(spec))
    assert res["exit"] == 3 and implied(res)["verdict"] == "UNRESOLVED"
