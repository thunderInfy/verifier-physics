"""The link from PyClaw's classic solver on Burgers (Riemann solver burgers_1D_py, Clawpack 5.15.0) to the checked
scheme: physverify/solvers/clawpack.py. The flux link runs the vendored upstream file itself on exact inputs; the
configuration link reads setup scripts with ast. Fixtures: tests/fixtures/clawpack (sources in their headers)."""
import hashlib
import importlib.util
import inspect
import json
import shutil
import textwrap
from fractions import Fraction as Fr
from pathlib import Path

import numpy
import pytest

from physverify.expr import parse
from physverify.schemes import replay
from physverify.solvers import clawpack as C
from physverify.solvers import order2 as O
from physverify.solvers import pyclaw_step as S
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "clawpack"
SPEC = ROOT / "specs" / "burgers.json"
REQUIRED, SPEC_SHA = C.spec_binding(SPEC)      # the generated specs/generated/burgers/numerics_config.json
f = lambda u: u * u / 2
godunov = lambda l, r: max(f(max(l, 0)), f(min(r, 0)))


def test_vendored_files_match_the_pins_and_any_installed_clawpack():
    """Every vendored file's sha256 equals PINS.json. If clawpack is installed in the environment running the
    tests, each installed file (found without importing clawpack's modules) must have the pinned sha256 too.
    Not installed (CI never installs it: it is no dependency) -> this test asserts the vendored pins only; that is
    the whole of what it checks there, not a skip."""
    pins = json.loads((C.VENDOR / "PINS.json").read_text())["files"]
    # pyclaw/cfl.py: run by the step bridge (physverify/solvers/pyclaw_step.py), not by clawpack.py;
    # riemann/shallow_1D_py.py: run by solvers/sw_interface.py for the symbolic interface checks
    assert set(pins) == {C.BURGERS, C.CLASSIC, C.BASE, C.STATE, C.TVD, "pyclaw/cfl.py", "riemann/shallow_1D_py.py"}
    for rel, pin in pins.items():
        assert hashlib.sha256((C.VENDOR / rel).read_bytes()).hexdigest() == pin["sha256"], rel
    spec = importlib.util.find_spec("clawpack")
    if spec is not None:
        base = Path(spec.submodule_search_locations[0])
        for rel, pin in pins.items():
            assert hashlib.sha256((base / rel).read_bytes()).hexdigest() == pin["sha256"], rel


def test_a_vendored_file_off_its_pin_is_refused(tmp_path, monkeypatch):
    (tmp_path / "riemann").mkdir()
    (tmp_path / "PINS.json").write_text((C.VENDOR / "PINS.json").read_text())
    (tmp_path / C.BURGERS).write_text((C.VENDOR / C.BURGERS).read_text().replace("0.5 *", "0.49 *"))
    monkeypatch.setattr(C, "VENDOR", tmp_path)
    with pytest.raises(ValueError, match="sha256"):
        C.vendored_source(C.BURGERS)


def test_licence_and_fixture_provenance():
    assert "Redistribution and use in source and binary forms" in (C.VENDOR / "LICENSE").read_text()
    assert "Distributed under the terms of the Berkeley Software Distribution" in C.vendored_source(C.BURGERS)
    mark = "# ---- upstream text below this line, unchanged ----\n"
    for name in ("pyclaw_burgers_1d.py", "riemann_book_burgers_setup.py"):
        head, body = (FIX / name).read_text().split(mark)
        sha = head.split("sha256 of ")[1].split(": ")[1].split()[0]
        assert hashlib.sha256(body.encode()).hexdigest() == sha, name
        assert "BSD 3-Clause" in head
    assert (FIX / "LICENSE-clawpack").read_text() == (C.VENDOR / "LICENSE").read_text()


def test_the_classic_step_lines_the_verdicts_quote():
    """check_config cites these lines of the vendored classic solver; keep the citations true."""
    lines = C.vendored_source(C.CLASSIC).splitlines()
    assert lines[342].strip() == "q[m,LL:UL] -= dtdx[LL:UL]*apdq[m,LL-1:UL-1]"
    assert lines[343].strip() == "q[m,LL-1:UL-1] -= dtdx[LL-1:UL-1]*amdq[m,LL-1:UL-1]"
    assert lines[353].strip() == "if self.order == 2:"
    assert lines[133].strip() == "if self.cfl.get_cached_max() >= self.cfl_max:"
    assert [l.strip() for l in lines[346:351]] == [
        "cfl = 0.0", "for mw in range(wave.shape[1]):", "smax1 = np.max(dtdx[LL:UL]*s[mw,LL-1:UL-1])",
        "smax2 = np.max(-dtdx[LL-1:UL-1]*s[mw,LL-1:UL-1])", "cfl = max(cfl,smax1,smax2)"]
    base = C.vendored_source(C.BASE).splitlines()
    assert base[525].strip() == "if cfl > self.cfl_max:"
    assert base[532].strip() == "self.dt = min(self.dt_max,self.dt * self.cfl_desired / cfl)"
    assert base[280].strip() == "if (None in self.bc_lower) or (None in self.bc_upper):"
    burgers = C.vendored_source(C.BURGERS).splitlines()
    assert burgers[46].strip() == "s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])"
    assert burgers[54].strip() == "if problem_data['efix']:"
    assert [l.strip() for l in burgers[45:52]] == [
        "wave[0,:,:] = q_r - q_l", "s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])", "", "s_index = np.zeros((2,num_rp))",
        "s_index[0,:] = s[0,:]", "amdq[0,:] = np.min(s_index,axis=0) * wave[0,0,:]",
        "apdq[0,:] = np.max(s_index,axis=0) * wave[0,0,:]"]
    assert burgers[55].strip() == "transonic = (q_l[0,:] < 0.0) * (q_r[0,:] > 0.0)"
    assert base[585].strip() == "if not self.dt_variable:"
    assert base[589].strip() == "self.max_steps = int((tend - tstart + 1e-10) / self.dt)"
    assert [base[i].strip() for i in (457, 459, 498, 500)] == [
        "if bc_type == BC.extrap:", "array[:,i,...] = array[:,self.num_ghost,...]",
        "if bc_type == BC.extrap:", "array[:,-i-1,...] = array[:,-self.num_ghost-1,...]"]
    assert base[536].strip() == "if self.dt_variable and self.dt_old is not None:"
    evidence = (ROOT / C.EVIDENCE).read_text()
    assert "dt_initial = 0.3 (dt/dx*max|u| = 6)" in evidence and "1.6e+301" in evidence


def test_pyclaw_defaults_from_the_vendored_source():
    d = C.pyclaw_defaults()
    vals = {k: v["value"] for k, v in d["fields"].items()}
    assert vals["order"] == 2 and vals["limiters"] == 1 == d["tvd"]["minmod"]
    assert vals["source_split"] == 1 and vals["kernel_language"] == "Fortran"
    assert vals["cfl_max"] == 1.0 and vals["cfl_desired"] == 0.9 and vals["dt_variable"] is True
    assert vals["bc_lower"] is None and vals["bc_upper"] is None and vals["step_source"] is None
    assert vals["before_step"] is None and vals["index_capa"] == -1 and vals["problem_data"] == {}
    assert d["bc"] == {"custom": 0, "extrap": 1, "periodic": 2, "wall": 3}


# ------------------------------------------------------------------ flux link

def test_rational_transonic_and_sonic_states():
    """Step 0 of the brief, by exact evaluation of the vendored code: at transonic states uL < 0 < uR the efix=True
    flux is 0 = Godunov; with efix=False it is f(uL) (s >= 0) or f(uR) (s < 0), never 0 there; at a shock with
    s = 0 both give f(uL) = f(uR) = Godunov."""
    for uL, uR in [(Fr(-1, 3), Fr(2, 7)), (Fr(-5, 2), Fr(1, 9)), (Fr(-1), Fr(1)), (Fr(-7, 11), Fr(7, 11))]:
        am, ap, _ = C.run_at(True, uL, uR)
        assert f(uL) + am.v == 0 == godunov(uL, uR) and am.v + ap.v == f(uR) - f(uL)
        am, _, _ = C.run_at(False, uL, uR)
        assert f(uL) + am.v == (f(uL) if uL + uR >= 0 else f(uR)) != 0
    for a in (Fr(1), Fr(3, 7)):
        for efix in (True, False):
            am, _, _ = C.run_at(efix, a, -a)
            assert f(a) + am.v == f(a) == godunov(a, -a)


def test_efix_true_implied_flux_is_godunov_exactly():
    r = C.implied_flux_matches(C.GODUNOV_BURGERS, True)
    assert r["verdict"] == "PASS", r
    assert len(r["faces"]) == 17 and all(x["equal"] for x in r["faces"])


def test_efix_false_implied_flux_is_the_broken_roe_spec_flux():
    spec = json.loads((ROOT / "specs" / "generated" / "burgers" / "broken-roe-no-entropy-fix.json").read_text())
    assert spec["scheme"]["numerical_flux"] == C.ROE_NO_FIX
    assert C.implied_flux_matches(C.ROE_NO_FIX, False)["verdict"] == "PASS"
    r = C.implied_flux_matches(C.ROE_NO_FIX, True)
    assert r["verdict"] == "REFUTED"


def test_efix_false_is_not_godunov_with_a_rational_counterexample_only_where_transonic():
    r = C.implied_flux_matches(C.GODUNOV_BURGERS, False)
    assert r["verdict"] == "REFUTED"
    assert r["differs on"] == ["uL < 0, uR > 0, uL - uR < 0, uL + uR > 0", "uL < 0, uR > 0, uL - uR < 0, uL + uR = 0",
                               "uL < 0, uR > 0, uL - uR < 0, uL + uR < 0"]
    cx = r["counterexample"]
    uL, uR = (Fr(x) for x in cx["point"].split("= (")[1].rstrip(")").split(", "))
    assert uL < 0 < uR
    assert Fr(cx["implied flux"]) == f(uL) + C.run_at(False, uL, uR)[0].v != Fr(cx["spec flux"]) == godunov(uL, uR)


def test_conservation_identity():
    for efix in (True, False):
        r = C.conservation(efix)
        assert r["verdict"] == "PASS", r


def test_the_godunov_expression_is_godunov():
    e = parse(C.GODUNOV_BURGERS)
    pts = [Fr(k, 3) for k in range(-7, 8)]
    for uL in pts:
        for uR in pts:
            assert replay.value(e, {"uL": uL, "uR": uR}) == godunov(uL, uR)


def test_unmodified_float64_run_agrees_bit_for_bit_with_the_exact_one():
    """The vendored function with plain numpy on float64, at states k/8 (|k| <= 16) where every operation it does
    is exact in binary64, against the exact piecewise run: equal values. So the object-array shim changed the
    representation only."""
    vals = [k / 8 for k in range(-16, 17)]
    pairs = [(l, r) for l in vals for r in vals]
    q_l = numpy.array([[p[0] for p in pairs]])
    q_r = numpy.array([[p[1] for p in pairs]])
    for efix in (True, False):
        _w, _s, am, ap = C.vendored_burgers(False)(q_l, q_r, None, None, {"efix": efix})
        assert am.dtype == numpy.float64
        for k, (l, r) in enumerate(pairs):
            xa, xp, _ = C.run_at(efix, Fr(l), Fr(r))
            assert (Fr(float(am[0, k])), Fr(float(ap[0, k]))) == (xa.v, xp.v), (efix, l, r)


def test_piecewise_form_of_the_fluctuations():
    rows = C.fluctuations(True)
    assert len(rows) == 13
    tr = [r for r in rows if r["kind"] == "sector" and r["witness"][0] < 0 < r["witness"][1]]
    assert len(tr) == 2
    for r in tr:
        assert C.P.show(r["amdq"]) == "-1/2*uL^2" and C.P.show(r["apdq"]) == "1/2*uR^2"


MUTANTS = {
    # the speed scaled: neither conservative nor Godunov
    "speed": ("s[0,:] = 0.5 * (q_r[0,:] + q_l[0,:])", "s[0,:] = 0.45 * (q_r[0,:] + q_l[0,:])",
              "REFUTED", "REFUTED"),
    # min and max swapped
    "minmax": ("amdq[0,:] = np.min(s_index,axis=0)", "amdq[0,:] = np.max(s_index,axis=0)", "REFUTED", "REFUTED"),
    # the transonic left fluctuation from the wrong state
    "transonic": ("amdq[0,transonic] = -0.5 * q_l[0,transonic]**2",
                  "amdq[0,transonic] = -0.5 * q_r[0,transonic]**2", "REFUTED", "REFUTED"),
    # a non-homogeneous transonic test (0 < uR <= 1/2 skipped): outside what the arrangement decides
    "threshold": ("(q_r[0,:] > 0.0)", "(q_r[0,:] > 0.5)", "UNRESOLVED", "UNRESOLVED"),
    # the entropy fix applied also at uL = 0 (still Godunov: there both formulas give f(0) = 0)
    "boundary": ("(q_l[0,:] < 0.0)", "(q_l[0,:] <= 0.0)", "PASS", "PASS"),
}


@pytest.mark.parametrize("name", sorted(MUTANTS))
def test_mutated_solvers_are_not_passed(name):
    old, new, cons, flux = MUTANTS[name]
    src = C.vendored_source(C.BURGERS)
    assert src.count(old) == 1
    rp = C.load_function(src.replace(old, new), exact=True)
    assert C.conservation(True, rp=rp)["verdict"] == cons
    r = C.implied_flux_matches(C.GODUNOV_BURGERS, True, rp=rp)
    assert r["verdict"] == flux
    if flux == "REFUTED":
        cx = r["counterexample"]
        uL, uR = (Fr(x) for x in cx["point"].split("= (")[1].rstrip(")").split(", "))
        assert Fr(cx["implied flux"]) != godunov(uL, uR) == Fr(cx["spec flux"])


def test_a_hidden_branch_on_a_symbolic_value_raises():
    src = "import numpy as np\ndef burgers_1D(q_l, q_r, aux_l, aux_r, problem_data):\n" \
          "    if q_l[0, 0]:\n        pass\n    return None, None, q_l, q_r\n"
    rp = C.load_function(src, exact=True)
    with pytest.raises(TypeError, match="outside a logged comparison"):
        C.run_at(True, 1, 2, rp=rp)


def test_the_exact_shim_exposes_only_what_the_code_uses():
    src = "import numpy as np\ndef burgers_1D(q_l, q_r, aux_l, aux_r, problem_data):\n    return np.abs(q_l)\n"
    with pytest.raises(AttributeError):
        C.run_at(True, 1, 2, rp=C.load_function(src, exact=True))
    with pytest.raises(ImportError):
        C.load_function("import os\n", exact=True)


def test_linear_factors():
    uL, uR = C.P.var("uL"), C.P.var("uR")
    p = C.P.mul(C.P.add(uL, uR), C.P.add(uL, uR, -1))                          # uL^2 - uR^2
    assert sorted(C.linear_factors(C.P.scale(p, Fr(-1, 2)))) == [(1, -1), (1, 1)]
    assert C.linear_factors(C.P.scale(C.P.power(uR, 2), 3)) == [(0, 1)]
    with pytest.raises(C.P.Undecided):
        C.linear_factors(C.P.add(uL, C.P.const(1)))
    with pytest.raises(C.P.Undecided):
        C.linear_factors(C.P.add(C.P.power(uL, 2), C.P.power(uR, 2)))


# ------------------------------------------------------------------ configuration link

def test_read_setup_riemann_book():
    c = C.read_setup(FIX / "riemann_book_burgers_setup.py")
    assert c["function"] == "setup"
    assert c["solver"]["value"] == {"name": "clawpack.pyclaw.ClawSolver1D"}
    assert c["riemann_solver"]["value"] == {"name": "clawpack.riemann.burgers_1D_py.burgers_1D"}
    assert c["order"]["value"] == 1 and c["kernel_language"]["value"] == "Python"
    assert c["bc_lower"]["value"] == c["bc_upper"]["value"] == {"name": "clawpack.pyclaw.BC.extrap"}
    assert c["efix"]["status"] == "UNRESOLVED" and "parameter of setup() (default False)" in c["efix"]["why"]
    for k in ("limiters", "cfl_max", "cfl_desired", "dt_variable", "source_split", "step_source", "before_step"):
        assert c[k] == {"status": "unset"}, k


def test_read_setup_pyclaw_example():
    c = C.read_setup(FIX / "pyclaw_burgers_1d.py")
    assert c["efix"]["value"] is True
    assert c["kernel_language"]["status"] == "UNRESOLVED" and "(default 'Fortran')" in c["kernel_language"]["why"]
    assert c["limiters"]["status"] == "UNRESOLVED" and "if not (solver_type == 'sharpclaw')" in c["limiters"]["why"]
    assert c["solver"]["status"] == "UNRESOLVED" and c["order"] == {"status": "unset"}
    assert c["bc_lower"]["status"] == "UNRESOLVED" and "clawpack.petclaw" in c["bc_lower"]["why"]


def test_read_setup_never_runs_the_script(tmp_path):
    p = tmp_path / "s.py"
    p.write_text(f"open({str(tmp_path / 'ran')!r}, 'w').write('x')\nraise SystemExit(5)\n"
                 "def setup():\n    from clawpack import pyclaw, riemann\n"
                 "    solver = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)\n    solver.order = 1\n")
    c = C.read_setup(p)
    assert c["order"]["value"] == 1 and not (tmp_path / "ran").exists()


def _check(tmp_path, body, imports="from clawpack import pyclaw, riemann"):
    p = tmp_path / "s.py"
    p.write_text(f"def setup(flag=False):\n    {imports}\n"
                 "    solver = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)\n"
                 "    xdim = pyclaw.Dimension(-1.0, 1.0, 100, name='x')\n    domain = pyclaw.Domain([xdim])\n"
                 "    state = pyclaw.State(domain, 1)\n"
                 + "".join(f"    {line}\n" for line in body))
    return {v["field"]: v for v in C.check_config(C.read_setup(p), REQUIRED)}


GOOD = ["solver.order = 1", "solver.kernel_language = 'Python'", "solver.all_bcs = pyclaw.BC.periodic",
        "state.problem_data['efix'] = True", "solver.limiters = 0", "solver.dt_variable = False",
        "solver.dt_initial = 0.01", "xc = state.grid.p_centers[0]", "state.q[0, :] = (xc <= 0)*(-1.0) + (xc > 0)*1.0",
        "ctrl = pyclaw.Controller()", "ctrl.solution = pyclaw.Solution(state, domain)", "ctrl.solver = solver",
        "ctrl.tfinal = 0.5"]  # give the single-field checks an aligned schedule even on the periodic grid


def test_check_config_default_order_setup_is_refuted():
    v = {x["field"]: x for x in C.check_config(C.read_setup(FIX / "setup_default_order.py"), REQUIRED)}
    assert v["order"]["verdict"] == "REFUTED" and v["order"]["value"] == 2
    assert "PyClaw's default, pyclaw/classic/solver.py:80" in v["order"]["note"]
    assert v["limiters"]["verdict"] == "REFUTED" and v["limiters"]["value"] == 1
    assert v["time_integrator"]["verdict"] == "REFUTED"
    assert C.main([str(FIX / "setup_default_order.py"), "--spec", str(SPEC)]) == 1


def test_check_config_corrected_setup_is_the_scheme_but_not_the_theorem_run():
    """The notebook's setup with efix=True: the scheme's fields pass, and so does the unset limiter (minmod, inert
    at order 1 in the Python step, H8), but PyClaw's dt_variable=True fails H7, and the CFL bound at the data is not
    decided (the data and grid are parameters of setup())."""
    v = C.check_config(C.read_setup(FIX / "setup_corrected.py"), REQUIRED)
    assert {x["field"] for x in v} >= set(REQUIRED["required"]) | {"code", "solver", "riemann_solver"}
    bad = {x["field"]: x["verdict"] for x in v if x["verdict"] not in ("PASS", "OPEN")}
    assert bad == {"dt_variable": "REFUTED", "cfl_bound": "UNRESOLVED", "bc_certificate": "NOT_CERTIFIED",
                   "data_class": "UNRESOLVED"}, bad
    by = {x["field"]: x for x in v}
    assert by["dt_variable"]["value"] is True and "evidence.txt, run 2" in by["dt_variable"]["note"]
    assert "1.6e+301" in by["dt_variable"]["note"] and "no VERIFIED convergence" in by["dt_variable"]["note"]
    assert by["per_step_monotone"]["verdict"] == "OPEN" and "Not shown" in by["per_step_monotone"]["note"]
    assert by["limiters"]["verdict"] == "PASS" and by["limiters"]["value"] == 1
    assert "inert at order 1: the vendored step applies limiters only under order == 2 " \
           "(pyclaw/classic/solver.py:354)" in by["limiters"]["note"]
    assert by["cfl_monitor"]["note"].startswith("theorem hypothesis, see CONVERGENCE_SCOPE.md")
    assert "`N` is a parameter of setup()" in by["bc_certificate"]["note"]
    assert C.main([str(FIX / "setup_corrected.py"), "--spec", str(SPEC)]) == 1


def test_check_config_fixed_step_setup_passes_and_certifies_the_boundary():
    """setup_fixed_step.py: the transonic problem (-1, 1) on 200 cells of [-1, 1], dt = 0.005 fixed, T = 0.5."""
    c = C.read_setup(FIX / "setup_fixed_step.py")
    assert c["grid"]["value"] == {"lower": -1, "upper": 1, "num_cells": 200}
    assert c["q0"]["value"] == {"left": -1, "right": 1, "x0": 0, "max_abs": 1}
    v = {x["field"]: x for x in C.check_config(c, REQUIRED)}
    assert all(x["verdict"] in ("PASS", "OPEN", "CERTIFIED") for x in v.values()), v
    assert "per_step_monotone" not in v and v["dt_variable"]["value"] is False
    assert v["fixed_schedule"]["value"] == {"steps": 100, "outputs": 10, "T": "1/2"}
    assert v["cfl_bound"]["value"] == "1/2" and "= 1/2 <= 1" in v["cfl_bound"]["note"]
    assert v["bc_certificate"]["verdict"] == "CERTIFIED"
    assert v["bc_certificate"]["value"] == {"steps": 100, "left": 100, "right": 100}
    assert C.main([str(FIX / "setup_fixed_step.py"), "--spec", str(SPEC)]) == 0


def test_spec_names_its_sha_and_refuses_a_spec_its_binding_was_not_generated_from(tmp_path, capsys):
    setup = str(FIX / "setup_fixed_step.py")
    assert C.main([setup, "--spec", str(SPEC)]) == 0
    assert f"sha256 {SPEC_SHA}" in capsys.readouterr().out and SPEC_SHA == hashlib.sha256(SPEC.read_bytes()).hexdigest()
    (tmp_path / "req.json").write_text(json.dumps(REQUIRED))                    # --required still works
    assert C.main([setup, "--required", str(tmp_path / "req.json")]) == 0 and "sha256" not in capsys.readouterr().out
    shutil.copytree(SPEC.parent / "generated" / "burgers", tmp_path / "generated" / "burgers")
    spec, data = tmp_path / "burgers.json", SPEC.read_bytes()
    i = data.index(b'"cfl_bound"') + 1
    for changed in (data[:i] + b"C" + data[i + 1:], b"x" + data[1:]):          # one byte flipped; the JSON broken
        spec.write_bytes(changed)
        assert C.main([setup, "--spec", str(spec)]) == 2
        assert "regenerate with python -m physverify.spec" in capsys.readouterr().out
    spec.write_bytes(data)
    assert C.main([setup, "--spec", str(spec)]) == 0
    cfg = tmp_path / "generated" / "burgers" / "numerics_config.json"
    cfg.write_text(cfg.read_text().replace('"cfl_bound": "1"', '"cfl_bound": "2"'))   # binding edited by hand
    assert C.main([setup, "--spec", str(spec)]) == 2


def test_check_config_computed_value_is_unresolved():
    c = C.read_setup(FIX / "setup_computed.py")
    assert c["order"]["status"] == "UNRESOLVED" and "computed value `int('1')`" in c["order"]["why"]
    v = {x["field"]: x for x in C.check_config(c, REQUIRED)}
    assert v["order"]["verdict"] == "UNRESOLVED"
    # refuted only by PyClaw's default for a field the setup leaves unset (dt_variable=True); whether the default
    # minmod acts depends on the unresolved order
    assert {k for k, x in v.items() if x["verdict"] == "REFUTED"} == {"dt_variable"}
    assert v["limiters"]["verdict"] == "UNRESOLVED" and "whether it acts depends on the order" in v["limiters"]["note"]
    assert C.main([str(FIX / "setup_computed.py"), "--spec", str(SPEC)]) == 1


def test_check_config_upstream_fixtures():
    v = {x["field"]: x["verdict"] for x in C.check_config(C.read_setup(FIX / "riemann_book_burgers_setup.py"),
                                                          REQUIRED)}
    assert v["efix"] == "UNRESOLVED" and v["order"] == "PASS" and v["limiters"] == "PASS"   # minmod, inert at order 1
    assert {k for k, x in v.items() if x == "REFUTED"} == {"dt_variable"}                   # PyClaw's default
    v = {x["field"]: x for x in C.check_config(C.read_setup(FIX / "pyclaw_burgers_1d.py"), REQUIRED)}
    assert v["efix"]["verdict"] == "PASS" and v["kernel_language"]["verdict"] == "UNRESOLVED"
    # order is unset but the solver class is not resolved (SharpClaw or ClawSolver1D): no default to apply
    assert v["order"]["verdict"] == "UNRESOLVED" and "solver class is not resolved" in v["order"]["note"]


def test_check_config_single_fields(tmp_path):
    good = _check(tmp_path, GOOD)
    assert all(x["verdict"] in ("PASS", "OPEN", "NOT_CERTIFIED") for k, x in good.items() if k != "data_class")
    assert good["data_class"]["verdict"] == "UNRESOLVED" and "torus" in good["data_class"]["note"]   # periodic
    assert _check(tmp_path, GOOD[:3])["efix"]["verdict"] == "REFUTED"                        # efix unset: KeyError
    assert _check(tmp_path, GOOD + ["state.problem_data['efix'] = False"])["efix"]["verdict"] == "REFUTED"
    assert _check(tmp_path, GOOD[:2] + GOOD[3:])["bc"]["verdict"] == "REFUTED"                # no boundary condition
    v = _check(tmp_path, GOOD + ["solver.bc_upper[0] = pyclaw.BC.extrap"])["bc"]
    assert v["verdict"] == "REFUTED" and "periodic on one side only" in v["note"]
    assert _check(tmp_path, GOOD + ["solver.bc_lower = [pyclaw.BC.wall]"])["bc"]["verdict"] == "REFUTED"
    assert _check(tmp_path, GOOD + ["solver.cfl_max = 1.1"])["cfl_max_le"]["verdict"] == "REFUTED"
    assert _check(tmp_path, GOOD + ["solver.kernel_language = 'Fortran'"])["kernel_language"]["verdict"] == "REFUTED"
    v = _check(tmp_path, GOOD + ["solver.step_source = 0", "solver.source_split = 2"])["source_split"]
    assert v["verdict"] == "REFUTED"
    v = _check(tmp_path, GOOD + ["solver.limiters = pyclaw.limiters.tvd.MC", "solver.order = 2"])
    assert v["limiters"]["verdict"] == v["order"]["verdict"] == "REFUTED"
    assert _check(tmp_path, GOOD + ["solver.limiters = 0", "solver.order = 2"])["limiters"]["verdict"] == "PASS"
    assert _check(tmp_path, GOOD + ["if flag:", "    solver.order = 2"])["order"]["verdict"] == "UNRESOLVED"
    assert _check(tmp_path, GOOD + ["solver.order = flag"])["order"]["verdict"] == "UNRESOLVED"
    assert _check(tmp_path, GOOD + ["solver.before_step = print"])["before_step"]["verdict"] == "UNRESOLVED"
    assert _check(tmp_path, GOOD + ["state.index_capa = 0"])["index_capa"]["verdict"] == "REFUTED"
    assert _check(tmp_path, GOOD)["index_capa"]["verdict"] == "PASS"
    v = _check(tmp_path, GOOD, imports="from clawpack import petclaw as pyclaw, riemann")
    assert v["code"]["verdict"] == "REFUTED" and v["solver"]["verdict"] == "PASS"
    p = tmp_path / "s.py"
    p.write_text("def setup():\n    from clawpack import pyclaw, riemann\n"
                 "    rs = riemann.burgers_1D\n    solver = pyclaw.ClawSolver1D(rs)\n")
    v = {x["field"]: x for x in C.check_config(C.read_setup(p), REQUIRED)}
    assert v["riemann_solver"]["verdict"] == "REFUTED" and v["riemann_solver"]["value"] == "burgers_1D"


@pytest.mark.parametrize("extra,why", [
    (["setattr(solver, 'order', 2)"], "is not a form this reader follows"),
    (["configure(solver)"], "is not a form this reader follows"),
    (["solver.bc_lower.append(1)"], "is not a form this reader follows"),
    (["def hook():", "    solver.order = 2"], "a nested def, lambda or class names solver"),
    (["other = solver", "other.order = 2", "x = [solver]"], "is not a form this reader follows"),
    (["solver = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)"], "more than one solver is constructed"),
    (["s2 = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)", "claw.solver = s2"],
     "more than one solver is constructed"),
    (["claw = pyclaw.Controller()", "claw.solver = solver", "claw.solver = make_solver()"],
     "`claw.solver` is assigned more than once"),
])
def test_read_setup_refuses_to_guess_when_the_solver_may_change(tmp_path, extra, why):
    """Ways a setup can change the solver that read_setup does not follow: every solver field is UNRESOLVED, so the
    corrected configuration is not passed."""
    v = _check(tmp_path, GOOD + extra)
    assert v["order"]["verdict"] == "UNRESOLVED" and why in v["order"]["note"], v["order"]
    assert "PASS" not in {v[k]["verdict"] for k in ("order", "limiters", "kernel_language", "bc", "solver")}


def test_read_setup_field_before_a_later_construction(tmp_path):
    p = tmp_path / "s.py"
    p.write_text("def setup():\n    from clawpack import pyclaw, riemann\n    rs = riemann.burgers_1D_py.burgers_1D\n"
                 "    if True:\n        solver = pyclaw.ClawSolver1D(rs)\n        solver.order = 1\n"
                 "    if True:\n        solver = pyclaw.ClawSolver1D(rs)\n    solver.kernel_language = 'Python'\n")
    c = C.read_setup(p)
    assert c["order"]["status"] == "UNRESOLVED" and "before the solver construction at line 8" in c["order"]["why"]
    assert c["kernel_language"]["value"] == "Python"


@pytest.mark.parametrize("extra", ["state.problem_data.update(efix=False)", "pd = state.problem_data",
                                   "del state.problem_data['efix']", "state2.problem_data['efix'] = True"])
def test_efix_through_other_paths_is_unresolved(tmp_path, extra):
    v = _check(tmp_path, GOOD + [extra])
    assert v["efix"]["verdict"] == "UNRESOLVED"


CORRECTED = (FIX / "setup_corrected.py").read_text()
AFTER_EFIX = "    state.problem_data['efix'] = True\n"
# Counterexamples from the code review of this link (each started from the corrected setup, which passes):
# (where to edit: (old, new) replacements of the fixture text, the field that must not PASS)
REVIEW_CASES = {
    "pd update": ((AFTER_EFIX, AFTER_EFIX + "    state.problem_data.update(efix=False)\n"), "efix"),
    "pd alias": ((AFTER_EFIX, AFTER_EFIX + "    pd = state.problem_data\n    pd['efix'] = False\n"), "efix"),
    "pd key name": ((AFTER_EFIX, AFTER_EFIX + "    key = 'efix'\n    state.problem_data[key] = False\n"), "efix"),
    "pd unpack": ((AFTER_EFIX, "    state.problem_data = {'efix': True, **{'efix': False}}\n"), "efix"),
    "pd other state": ((AFTER_EFIX, "    state.problem_data['efix'] = False\n    st2 = pyclaw.State(domain,1)\n"
                                    "    st2.problem_data['efix'] = True\n"), "efix"),
    "pd del": ((AFTER_EFIX, AFTER_EFIX + "    del state.problem_data['efix']\n"), "efix"),
    "loop binding": ((AFTER_EFIX, "    use = True\n    for use in [False]:\n        pass\n"
                                  "    state.problem_data['efix'] = use\n"), "efix"),
    "import rebinding": (("    solver = pyclaw.ClawSolver1D(rs)",
                          "    from clawpack.riemann.advection_1D_py import advection_1D as rs\n"
                          "    solver = pyclaw.ClawSolver1D(rs)"), "riemann_solver"),
    "other solver": (("    solver.order = 1\n", "    other = pyclaw.ClawSolver1D(rs)\n    other.order = 1\n"), "order"),
    "container alias": (("    claw.solver = solver\n", "    claw.solver = solver\n    alias = claw\n"
                                                         "    alias.solver.order = 2\n"), "order"),
    "tuple target": (("    solver.order = 1\n", "    solver.order = 1\n    solver.order, solver.limiters = 2, 0\n"),
                     "order"),
    "early return": (("    solver.order = 1\n", "    solver.order = 2\n"),
                     ("    return claw", "    if not q_l:\n        return claw\n    solver.order = 1\n    return claw"),
                     "order"),
    "try body": (("    solver.order = 1\n", "    try:\n        int('x')\n        solver.order = 1\n"
                                            "    except ValueError:\n        pass\n"), "order"),
    "setattr source": ((AFTER_EFIX, AFTER_EFIX + "    setattr(solver, 'step_source', lambda s, st, dt: st.q.fill(0))\n"),
                       "source_split"),
    "step override": ((AFTER_EFIX, AFTER_EFIX + "    solver.step_hyperbolic = lambda solution: None\n"), "order"),
    "list alias": ((AFTER_EFIX, AFTER_EFIX + "    lower = solver.bc_lower\n    lower[0] = pyclaw.BC.periodic\n"), "bc"),
    "rp module": ((AFTER_EFIX, AFTER_EFIX + "    solver.rp = riemann.burgers_1D_py\n"), "riemann_solver"),
    "rp later": (("pyclaw.ClawSolver1D(rs)", "pyclaw.ClawSolver1D(None)\n    solver.rp = rs"), "riemann_solver"),
    "num_ghost": ((AFTER_EFIX, AFTER_EFIX + "    solver.num_ghost = 1\n"), "order"),
    "limiters empty": ((AFTER_EFIX, AFTER_EFIX + "    solver.limiters = []\n"), "limiters"),
    "limiters two": ((AFTER_EFIX, AFTER_EFIX + "    solver.limiters = [1, 2]\n"), "limiters"),
    "cfl_desired above": ((AFTER_EFIX, AFTER_EFIX + "    solver.cfl_max = 0.8\n"), "cfl_max_le"),
    "source_split array": ((AFTER_EFIX, AFTER_EFIX + "    import numpy as np\n    solver.source_split = np.array([1, 2])\n"),
                           "source_split"),
    "capacity": ((AFTER_EFIX, AFTER_EFIX + "    state.index_capa = 0\n"), "index_capa"),
    # second review round
    "pd dict name key": ((AFTER_EFIX, "    key = 'efix'\n    state.problem_data = {'efix': True, key: False}\n"),
                         "efix"),
    "pd chained": ((AFTER_EFIX, "    pd = state.problem_data = {'efix': True}\n    pd['efix'] = False\n"), "efix"),
    "pd helper": ((AFTER_EFIX, AFTER_EFIX + "    def disable():\n        state.problem_data['efix'] = False\n"
                                            "    disable()\n"), "efix"),
    "pd external helper": ((AFTER_EFIX, AFTER_EFIX + "    tweak(state)\n"), "efix"),
    "return setattr": (("    return claw", "    return setattr(solver, 'step_source', lambda s, st, dt: st.q.fill(0)) or claw"),
                       "source_split"),
    "boolean alias": (("    return claw", "    s = claw.solver or None\n"
                                          "    s.step_source = lambda s, st, dt: st.q.fill(0)\n    return claw"),
                      "source_split"),
    "module scope": (("def setup(", "fix = False\nsaved = fix\ndef setup("),
                     (AFTER_EFIX, "    fix = True\n    state.problem_data['efix'] = saved\n"), "efix"),
    "match capture": ((AFTER_EFIX, "    fix = True\n    match False:\n        case fix:\n            pass\n"
                                   "    state.problem_data['efix'] = fix\n"), "efix"),
    "with suppress": (("    solver.order = 1\n", "    from contextlib import suppress\n    with suppress(ValueError):\n"
                                                 "        int('x')\n        solver.order = 1\n"), "order"),
    "except star": ((AFTER_EFIX, AFTER_EFIX + "    try:\n        state.problem_data['efix'] = False\n"
                                              "    except* Exception:\n        pass\n"), "efix"),
    "alias rebound": (("    solver.order = 1\n", "    s = solver\n    s = pyclaw.Controller()\n    s.order = 1\n"),
                      "order"),
    "pd emptied": ((AFTER_EFIX, AFTER_EFIX + "    state.problem_data = {}\n"), "efix"),
    "bc list of two": ((AFTER_EFIX, AFTER_EFIX + "    solver.bc_upper = [1, None]\n"), "bc"),
    "state with aux": (("pyclaw.State(domain,1)", "pyclaw.State(domain, 1, 1)"), "state"),
    "state two equations": (("pyclaw.State(domain,1)", "pyclaw.State(domain, 2)"), "state"),
    "max_steps": ((AFTER_EFIX, AFTER_EFIX + "    solver.max_steps = 0\n"), "order"),
    # third review round
    "indexed holder": ((AFTER_EFIX, AFTER_EFIX + "    runs = [pyclaw.Controller()]\n    runs[0].solver = solver\n"
                                                 "    runs[0].solver.order = 2\n"), "order"),
    "helper result": ((AFTER_EFIX, AFTER_EFIX + "    ignored = disable(state)\n"), "efix"),
    "helper in data": ((AFTER_EFIX, AFTER_EFIX + "    state.q[:] = init(state)\n"), "efix"),
    "controller callback": (("    return claw", "    claw.compute_F = disable\n    return claw"), "order"),
    "match guard": ((AFTER_EFIX, AFTER_EFIX + "    match 1:\n        case _ if setattr(solver, 'order', 2):\n"
                                              "            pass\n"), "order"),
    "duplicate key": ((AFTER_EFIX, "    state.problem_data = {'efix': True, 'efix': False}\n"), "efix"),
    "mutable literal": ((AFTER_EFIX, "    flag = [True]\n    state.problem_data['efix'] = flag\n    flag.clear()\n"),
                        "efix"),
}


@pytest.mark.parametrize("name", sorted(REVIEW_CASES))
def test_review_counterexamples_are_not_passed(tmp_path, name):
    *edits, field = REVIEW_CASES[name]
    text = CORRECTED
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    p = tmp_path / "s.py"
    p.write_text(text)
    res = C.link(p, REQUIRED)
    v = {x["field"]: x for x in res["verdicts"]}
    assert v[field]["verdict"] in ("REFUTED", "UNRESOLVED"), v[field]
    assert res["exit"] in (1, 3)


def test_review_flux_cases():
    """A dtype the exact run cannot stand for, a solver that mixes interfaces, and expressions undefined at 0."""
    src = C.vendored_source(C.BURGERS)
    rp = C.load_function(src.replace("s = np.empty( (num_waves, num_rp) )", "s = np.empty( (num_waves, num_rp), dtype=int )"),
                         exact=True)
    assert C.implied_flux_matches(C.GODUNOV_BURGERS, True, rp=rp)["verdict"] == "UNRESOLVED"
    rp = C.load_function(src.replace("np.min(s_index,axis=0)", "np.min(s_index)"), exact=True)
    assert C.implied_flux_matches(C.GODUNOV_BURGERS, True, rp=rp)["verdict"] == "UNRESOLVED"
    assert C.conservation(True, rp=rp)["verdict"] == "UNRESOLVED"
    ret = "    return wave, s, amdq, apdq"
    rp = C.load_function(src.replace(ret, "    amdq[0, 1:] = amdq[0, :-1]\n" + ret), exact=True)   # columns shifted
    assert C.implied_flux_matches(C.GODUNOV_BURGERS, True, rp=rp)["verdict"] == "UNRESOLVED"
    body = ("        transonic = (q_l[0,:] < 0.0) * (q_r[0,:] > 0.0)\n"
            "        amdq[0,transonic] = -0.5 * q_l[0,transonic]**2\n"
            "        apdq[0,transonic] = 0.5 * q_r[0,transonic]**2\n")
    ident = ("        for i in range(num_rp):\n            if (q_l[0, i] < 0.0) is True and q_r[0, i] > 0:\n"
             "                amdq[0, i] = -0.5 * q_l[0, i]**2\n                apdq[0, i] = 0.5 * q_r[0, i]**2\n")
    assert src.count(body) == 1
    rp = C.load_function(src.replace(body, ident), exact=True)              # `is True` fails on numpy.bool_ too
    assert C.implied_flux_matches(C.GODUNOV_BURGERS, True, rp=rp)["verdict"] == "REFUTED"
    assert C.implied_flux_matches(f"({C.GODUNOV_BURGERS})*(uL/uL)", True)["verdict"] == "UNRESOLVED"
    assert C.conservation(True, "u^3/(2*u)")["verdict"] == "UNRESOLVED"


def test_flux_link_needs_the_vendored_riemann_solver(tmp_path):
    p = tmp_path / "s.py"
    p.write_text(CORRECTED.replace("riemann.burgers_1D_py.burgers_1D", "riemann.advection_1D_py.advection_1D"))
    res = C.link(p, REQUIRED)
    assert [f["verdict"] for f in res["flux"]] == ["UNRESOLVED"] and res["exit"] == 1


def test_cli_flux_link_lines(capsys):
    assert C.main([str(FIX / "riemann_book_burgers_setup.py"), "--spec", str(SPEC)]) == 1
    out = capsys.readouterr().out
    assert "[UNRESOLVED] implied flux" in out and "if efix=False: REFUTED" in out and "if efix=True: PASS" in out


# ------------------------------------------------------------------ fixed step (H7), order and limiter (H8), boundary (H11)

FIXED = (FIX / "setup_fixed_step.py").read_text().split("# ---- derived text below this line (changed as said above) ----\n")[1]


def _fixed(tmp_path, *swaps, name="s.py"):
    """The code of setup_fixed_step.py with each (old, new) text swap applied (each old must occur once), checked."""
    text = FIXED
    for old, new in swaps:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    p = tmp_path / name
    p.write_text(text)
    return {v["field"]: v for v in C.check_config(C.read_setup(p), REQUIRED)}


def test_fixed_step_bound_exact_and_refuted_with_the_numbers(tmp_path):
    v = _fixed(tmp_path, ("dt_initial = 0.005", "dt_initial = 0.01"))           # dt/dx * max|u0| = 1: still <= 1
    assert v["cfl_bound"]["verdict"] == "PASS" and v["cfl_bound"]["value"] == "1"
    v = _fixed(tmp_path, ("dt_initial = 0.005", "dt_initial = 0.010000000000000002"))   # one ulp above 0.01
    # One ulp above the bound also breaks alignment. Keep the exact nominal number without refuting the run.
    assert v["cfl_bound"]["verdict"] == "UNRESOLVED" and v["cfl_bound"]["value"] == "5000000000000001/5000000000000000"
    assert v["fixed_schedule"]["verdict"] == "UNRESOLVED"
    v = _fixed(tmp_path, ("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0)*3 + (xc>0)*(-1.0)"))
    assert v["cfl_bound"]["verdict"] == "REFUTED" and v["cfl_bound"]["value"] == "3/2"
    assert "= 3/2 > 1" in v["cfl_bound"]["note"]
    tight = dict(REQUIRED, required={**REQUIRED["required"], "cfl_bound": "0.4"})
    p = tmp_path / "s.py"
    p.write_text(FIXED)
    w = {x["field"]: x for x in C.check_config(C.read_setup(p), tight)}
    assert w["cfl_bound"]["verdict"] == "REFUTED" and "1/2 > 2/5" in w["cfl_bound"]["note"]
    loose = dict(REQUIRED, required={**REQUIRED["required"], "cfl_bound": "1.5"})
    assert {x["field"]: x for x in C.check_config(C.read_setup(p), loose)}["cfl_bound"]["verdict"] == "UNRESOLVED"


@pytest.mark.parametrize("swap,why", [
    (("dt_initial = 0.005", "dt_initial = dt"), "dt_initial"),
    (("Dimension(-1.0,1.0,200,", "Dimension(-1.0,1.0,n,"), "grid"),
    (("domain = pyclaw.Domain([x])", "domain = pyclaw.Domain([x])\n    x.num_cells = 400"), "grid"),
    (("domain = pyclaw.Domain([x])", "domain = make_domain(x)"), "grid"),
    (("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<0)*(-1.0) + (xc>0)*1.0"), "do not split the cells"),
    (("(xc<=0)*(-1.0) + (xc>0)*1.0", "numpy.sin(xc)"), "not of the form"),
    (("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0)*(-1.0) + (xc>0.5)*1.0"), "different x0"),
    (("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0)*(-0.0) + (xc>0)*1.0"), "negative zero"),
    (("xc = state.grid.p_centers[0]", "xc = state.grid.p_centers[0] * 2"), "read off the state"),
    (("xc = state.grid.p_centers[0]", "xc = state.grid.p_centers[0]\n    xc = state.grid.x.centers"), "cell centres"),
    (("state.q[0 ,:] = ", "xc[0] = 5.0\n    state.q[0 ,:] = "), "used other than"),
    (("    state.q[0 ,:] = ", "    if True:\n        state.q[0 ,:] = "), "not exactly one unconditional"),
    (("    claw = pyclaw.Controller()", "    q = state.q\n    q[0, 0] = 9.0\n    claw = pyclaw.Controller()"),
     "read off the state"),
    (("    claw = pyclaw.Controller()", "    s = state\n    s.q[0, 0] = 9.0\n    claw = pyclaw.Controller()"),
     "read off the state"),
    (("    claw = pyclaw.Controller()", "    g = state.grid\n    g.mapc2p = g\n    claw = pyclaw.Controller()"),
     "read off the state"),
    (("claw.solution = pyclaw.Solution(state,domain)", "claw.solution = pyclaw.Solution.read(1)"),
     "controller's solution"),
    (("    claw.solution = pyclaw.Solution(state,domain)\n", ""), "controller's solution"),
])
def test_fixed_step_bound_unresolved_when_a_value_is_not_read(tmp_path, swap, why):
    v = _fixed(tmp_path, swap, ("def setup():", "def setup(dt=0.005, n=200):"))
    assert v["cfl_bound"]["verdict"] == "UNRESOLVED" and why in v["cfl_bound"]["note"], v["cfl_bound"]
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"


@pytest.mark.parametrize("swaps,why", [
    ([("    x = pyclaw.Dimension(", "    x = alias = pyclaw.Dimension("),
      ("    domain = pyclaw.Domain([x])", "    alias.num_cells = 800\n    domain = pyclaw.Domain([x])")], "grid"),
    ([("    xc = state.grid.p_centers[0]\n", "    xc = state.grid.p_centers[0]\n    a = state.grid.p_centers[0]\n"
                                            "    a[5:] = 1\n")], "read off the state"),
    ([("def setup():", "def setup(other=None):"), ("    solver.order = 1\n", "    if False:\n        other = solver\n"
                                                                            "    other.order = 1\n")], "a solver alias bound under a condition"),
    ([("def setup():", "def setup(other=None):"), ("    solver.order = 1\n", "    other = solver\n"
                                                                            "    other.order = 1\n")],
     "`other` is a parameter of setup() and also names the solver"),
    ([("    rs = riemann", "    pyclaw.ClawSolver1D = pyclaw.SharpClawSolver1D\n    rs = riemann")], "written"),
    ([("    rs = riemann", "    setattr(pyclaw, 'ClawSolver1D', pyclaw.SharpClawSolver1D)\n    rs = riemann")],
     "handed on"),
    ([("    rs = riemann", "    pyclaw.BC.extrap = 3\n    rs = riemann")], "written"),
])
def test_review_paths_that_could_pass_are_refused(tmp_path, swaps, why):
    """Cases from the code review (codex exec, gpt-6.3-astra, medium) that passed cfl_bound or H11 before."""
    v = _fixed(tmp_path, *swaps)
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED", v["bc_certificate"]
    assert v["cfl_bound"]["verdict"] != "PASS" or v["order"]["verdict"] != "PASS"
    notes = " ".join(x["note"] for x in v.values())
    assert why in notes, notes


def test_malformed_cfl_bound_is_unresolved(tmp_path):
    p = tmp_path / "s.py"
    p.write_text(FIXED)
    for bad in ("bad", "1/0", 1):
        req = dict(REQUIRED, required={**REQUIRED["required"], "cfl_bound": bad})
        v = {x["field"]: x for x in C.check_config(C.read_setup(p), req)}
        assert v["cfl_bound"]["verdict"] == "UNRESOLVED"


def test_default_initial_step_needs_aligned_outputs_to_refute_cfl(tmp_path):
    # PyClaw defaults to dt = 0.1, twice the default output interval here.
    unset = ("    solver.dt_initial = 0.005\n", "")
    v = _fixed(tmp_path, unset)
    assert v["cfl_bound"]["verdict"] == "UNRESOLVED" and v["cfl_bound"]["value"] == "10"
    v = _fixed(tmp_path, unset, ("claw.tfinal = 0.5", "claw.tfinal = 1.0"))
    assert v["fixed_schedule"]["verdict"] == "PASS"
    assert v["cfl_bound"]["verdict"] == "REFUTED" and v["cfl_bound"]["value"] == "10"
    assert "induction" not in v["cfl_bound"]["note"]


@pytest.mark.parametrize("old,new,why", [
    ("claw.tfinal = 0.5", "", "tfinal"),
    ("tfinal = 0.5", "tfinal = 0", "tfinal"),
    ("tfinal = 0.5", "tfinal = T", "tfinal"),
    ("dt_initial = 0.005", "dt_initial = None", "dt_initial"),
    ("dt_initial = 0.005", "dt_initial = -0.005", "dt_initial"),
    ("Dimension(-1.0,1.0,200,", "Dimension(-1.0,1.0,n,", "grid"),
    ("Dimension(-1.0,1.0,200,", "Dimension(1.0,1.0,200,", "grid"),
    *[("tfinal = 0.5", f"tfinal = 0.5\n    claw.{key} = {value}", key)
      for key in ("output_style", "num_output_times") for value in ("None", "True", "False", "0", "unknown")],
])
def test_fixed_schedule_missing_or_invalid_premise(tmp_path, old, new, why):
    v = _fixed(tmp_path, (old, new))
    assert v["dt_variable"]["verdict"] == "PASS"
    assert v["fixed_schedule"]["verdict"] == "UNRESOLVED" and why in v["fixed_schedule"]["note"]
    assert v["cfl_bound"]["verdict"] == "UNRESOLVED"
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"


FIXED_SETUPS = [(1, "setup_fixed_step.py"), (2, "setup_order2_minmod_expansion.py")]


@pytest.mark.parametrize("order,fixture", FIXED_SETUPS)
@pytest.mark.parametrize("settings,outputs", [
    ({}, 10), ({"output_style": 1}, 10), ({"num_output_times": 5}, 5),
    ({"output_style": 1.0, "num_output_times": 4}, 4),
])
def test_controller_defaults_and_explicit_outputs(order, fixture, settings, outputs):
    config = C.read_setup(FIX / fixture)
    config.update({key: {"status": "set", "value": value, "line": 38} for key, value in settings.items()})
    schedule = C._fixed_schedule(config)
    params, reasons = S.step_log_params(config, order=order)
    assert schedule["verdict"] == "PASS" and not reasons
    assert schedule["value"]["outputs"] == params["outputs"] == outputs
    assert Fr(schedule["value"]["T"]) == params["t_end"]


@pytest.mark.parametrize("order,fixture", FIXED_SETUPS)
@pytest.mark.parametrize("field,value", [
    *((key, v) for key in ("num_output_times", "output_style") for v in ("None", "True", "False", "unknown")),
    ("output_style", "2"), ("num_output_times", "0"), ("num_output_times", "-1"), ("num_output_times", "5.0"),
])
def test_invalid_controller_setting_blocks_static_and_logged_runs(tmp_path, monkeypatch, order, fixture, field, value):
    def no_run(*args, **kwargs):
        pytest.fail("unsupported controller setting reached the solver")

    monkeypatch.setattr(S, "logged_run", no_run)
    monkeypatch.setattr(S, "pyclaw", no_run)
    # Skip the separate order-2 spec comparison, which runs the exact solver on its own cases.
    monkeypatch.setattr(O, "step_matches", lambda sel, own: dict(verdict="UNRESOLVED", text="unused"))
    setup = tmp_path / fixture
    source = (FIX / fixture).read_text()
    setup.write_text(source.replace("    return claw", f"    claw.{field} = {value}\n    return claw"))
    config = C.read_setup(setup)
    if value == "None":
        assert config[field]["status"] == "set" and config[field]["value"] is None
    schedule = C._fixed_schedule(config)
    assert schedule["verdict"] == "UNRESOLVED"
    why = schedule["note"]
    assert field in why
    if value == "None" or (field, value) == ("output_style", "True"):
        assert why == f"{field} = {value} is not a schedule parameter"
    if value == "unknown":
        assert config[field]["why"] in why
    assert S.step_log_params(config, order=order) == (None, [why])
    if order == 1:
        scheme = {"hypotheses": [{"id": "H5", "status": V.CERTIFIED, "cfl_range": "c <= 1"}]}
        row = V.per_step_row(scheme, config, "u^2/2")
        assert row["status"] == V.NOT_CERTIFIED and row["assurance"] == V.NONE
        assert why in row["reason"] and "step_log" not in row and "per_step" not in row
    else:
        rows = {r["row"]: r for r in O.rows(config)}
        for name in ("TVD", "weak-solution limit"):
            assert rows[name]["verdict"] == "UNDETERMINED" and why in rows[name]["text"]
        assert "certificate" not in rows["TVD"] and "boundary" not in rows and "float64 note" not in rows
        assert "Thm" not in rows["weak-solution limit"]["text"]


def test_fixed_schedule_independent_of_data_and_boundaries(tmp_path):
    for swap in (("(xc<=0)*(-1.0) + (xc>0)*1.0", "numpy.sin(xc)"),
                 ("solver.bc_upper[0]=pyclaw.BC.extrap", "solver.bc_upper[0]=pyclaw.BC.periodic")):
        v = _fixed(tmp_path, swap)
        assert v["fixed_schedule"]["verdict"] == "PASS"
        assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"


def test_dt_variable_true_is_refuted_with_the_per_step_line(tmp_path):
    v = _fixed(tmp_path, ("solver.dt_variable = False", "solver.dt_variable = True"))
    assert "fixed_schedule" not in v
    assert v["dt_variable"]["verdict"] == "REFUTED" and v["dt_variable"]["value"] is True
    assert v["cfl_bound"]["verdict"] == "UNRESOLVED" and v["per_step_monotone"]["verdict"] == "OPEN"
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"
    v = _fixed(tmp_path, ("solver.dt_variable = False", "solver.dt_variable = 0"))    # PyClaw reads its truth
    assert v["dt_variable"]["verdict"] == "PASS" and "per_step_monotone" not in v
    v = _fixed(tmp_path, ("solver.dt_variable = False", "solver.dt_variable = pyclaw.FIXED"))
    assert v["dt_variable"]["verdict"] == "UNRESOLVED"


def test_order_must_be_set_explicitly(tmp_path):
    """H8: PyClaw's default order is 2; unset is not covered. A solver class not resolved leaves it UNRESOLVED."""
    v = _fixed(tmp_path, ("    solver.order = 1\n", ""))
    assert v["order"]["verdict"] == "REFUTED" and v["order"]["value"] == 2 and "default" in v["order"]["note"]
    assert v["limiters"]["verdict"] == "PASS" and v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"
    v = _fixed(tmp_path, ("    solver = pyclaw.ClawSolver1D(rs)", "    solver = pyclaw.ClawSolver1D(rs) if rs else None"),
               ("    solver.order = 1\n", ""))
    assert v["order"]["verdict"] == "UNRESOLVED"


INERT = "inert at order 1: the vendored step applies limiters only under order == 2 (pyclaw/classic/solver.py:354)"


@pytest.mark.parametrize("swaps,verdict,why", [
    # order 1, Python kernel, ClawSolver1D: any known limiter is inert
    ([("    solver.limiters = 0\n", "")], "PASS", INERT),                                   # unset: minmod
    ([("solver.limiters = 0", "solver.limiters = pyclaw.limiters.tvd.minmod")], "PASS", INERT),
    ([("solver.limiters = 0", "solver.limiters = pyclaw.limiters.tvd.MC")], "PASS", INERT),
    ([("solver.limiters = 0", "solver.limiters = [3]")], "PASS", INERT),
    # the explicit none passes at any order
    ([("solver.limiters = 0", "solver.limiters = [0]")], "PASS", "set at line"),
    ([("solver.order = 1", "solver.order = 2")], "PASS", "set at line"),
    # order 1 with a kernel whose step is not vendored, or not resolved
    ([("    solver.limiters = 0\n", ""), ("solver.kernel_language = 'Python'", "solver.kernel_language = 'Fortran'")],
     "UNRESOLVED", "only the Python step of ClawSolver1D is vendored"),
    ([("    solver.limiters = 0\n", ""), ("    solver.kernel_language = 'Python'\n", "")],      # default Fortran
     "UNRESOLVED", "only the Python step of ClawSolver1D is vendored"),
    ([("    solver.limiters = 0\n", ""), ("solver.kernel_language = 'Python'", "solver.kernel_language = lang"),
      ("def setup():", "def setup(lang='Python'):")], "UNRESOLVED", "only the Python step of ClawSolver1D"),
    # order 2, set or PyClaw's default, with a nonzero limiter: it acts
    ([("    solver.limiters = 0\n", ""), ("solver.order = 1", "solver.order = 2")], "REFUTED", "the limiter acts"),
    ([("    solver.limiters = 0\n", ""), ("    solver.order = 1\n", "")], "REFUTED", "the limiter acts"),
    ([("solver.limiters = 0", "solver.limiters = pyclaw.limiters.tvd.MC"), ("solver.order = 1", "solver.order = 2")],
     "REFUTED", "the limiter acts"),
    # order not resolved, or another order
    ([("    solver.limiters = 0\n", ""), ("solver.order = 1", "solver.order = k"), ("def setup():", "def setup(k=1):")],
     "UNRESOLVED", "whether it acts depends on the order"),
    ([("    solver.limiters = 0\n", ""), ("solver.order = 1", "solver.order = 3")], "UNRESOLVED",
     "only orders 1 and 2 are read"),
    ([("    solver.limiters = 0\n", ""), ("solver.order = 1", "solver.order = True")], "UNRESOLVED",
     "only orders 1 and 2 are read"),
    # a limiter whose value is not read, or a list the setup refuses, at order 1
    ([("solver.limiters = 0", "solver.limiters = pyclaw.limiters.tvd.nosuch")], "UNRESOLVED", "unknown limiter"),
    ([("solver.limiters = 0", "solver.limiters = [1, 1]")], "REFUTED", "no run"),
])
def test_limiter_verdict_by_order_and_kernel(tmp_path, swaps, verdict, why):
    """H8's limiter line: inert (PASS) at order 1 only for the vendored Python step, where limiter_gate reads the
    gating from the source; acting (REFUTED) at order 2; UNRESOLVED where the order or the step is not read."""
    v = _fixed(tmp_path, *swaps)["limiters"]
    assert v["verdict"] == verdict and why in v["note"], v


def test_limiter_gate_reads_the_vendored_step():
    assert C.limiter_gate() == {"ok": True, "where": "pyclaw/classic/solver.py:354"}
    assert C.vendored_source(C.CLASSIC).splitlines()[353].strip() == "if self.order == 2:"


CLASSIC_SRC = C.vendored_source(C.CLASSIC)
GATE_MUTANTS = {
    # the test widened: the limiter also acts at order 3
    "order >= 2": [("if self.order == 2:", "if self.order >= 2:")],
    # a second call, here outside any test
    "second call": [("            # If we are doing slope limiting",
                     "            wave = tvd.limit(state.num_eqn,wave,s,limiter,dtdx)\n            # If we are doing slope limiting")],
    # the function imported under another name
    "alias import": [("from clawpack.pyclaw.limiters import tvd\n", "from clawpack.pyclaw.limiters import tvd\n"
                                                                     "from clawpack.pyclaw.limiters.tvd import limit as lim\n")],
    # the limiter array read before the test
    "limiter read outside": [("            # If we are doing slope limiting",
                              "            wave = wave * (limiter > 0).any()\n            # If we are doing slope limiting")],
    # the limiter array bound from something else
    "limiter rebound": [("limiter = np.array(self._mthlim,ndmin=1)", "limiter = np.array(self.limiters,ndmin=1)")],
    # order changed outside the constructor
    "order stored": [("        self._apply_bcs(state)\n            \n", "        self._apply_bcs(state)\n        self.order = 2\n")],
    # the Python branch gone: the call sits under the Fortran test
    "kernel test": [("elif(self.kernel_language == 'Python'):", "elif(self.kernel_language == 'Fortran'):")],
}


@pytest.mark.parametrize("name", sorted(GATE_MUTANTS))
def test_limiter_gate_fails_closed(name):
    """Each edit of the classic step that could let a limiter act at order 1 (or that the reader does not follow)
    makes limiter_gate not ok, so the inert-limiter PASS becomes UNRESOLVED."""
    text = CLASSIC_SRC
    for old, new in GATE_MUTANTS[name]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    g = C.limiter_gate(text)
    assert not g["ok"] and "no longer shows the limiter applied only under `self.order == 2`" in g["why"], g
    assert GATE_WHY[name] in g["why"], g


GATE_WHY = {"order >= 2": "is not under", "kernel test": "is not under", "second call": "named 2 times",
            "alias import": "named 2 times", "limiter read outside": "reads `limiter` outside",
            "limiter rebound": "other than from self._mthlim", "order stored": "stored at lines [80, 293]"}


def test_a_failing_gate_leaves_the_inert_limiter_unresolved(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "limiter_gate", lambda: {"ok": False, "why": "gate not shown"})
    v = _fixed(tmp_path, ("    solver.limiters = 0\n", ""))["limiters"]
    assert v["verdict"] == "UNRESOLVED" and "gate not shown" in v["note"]


# ------------------------------------------------------------------ the summary line per run

# fixture: (limiters verdict, summary verdict, exit, how the summary text starts). Within a hypothesis the
# fields come in the order of the required configuration: sorted, as in the generated numerics_config.json
FIXTURE_TABLE = {
    "riemann_book_burgers_setup.py": ("PASS", "NOT COVERED", 1, "NOT COVERED: H7 not met (dt_variable=True); "
                                      "not decided: H2 (conservation not checked); H6 (cfl_bound); H9 (implied flux, "
                                      "efix); H10 (data_class); H11 (bc_certificate)."),
    "pyclaw_burgers_1d.py": ("UNRESOLVED", "UNDETERMINED", 3, "UNDETERMINED: no hypothesis fails; not decided: H2 "
                             "(conservation not checked); H6 (cfl_bound, cfl_max_le); H7 (dt_variable, source_split, "
                             "time_integrator, before_step); H8 (code, solver, kernel_language, limiters, order); H9 "
                             "(implied flux, riemann_solver); H10 (data_class); H11 (bc, bc_certificate)"),
    "setup_default_order.py": ("REFUTED", "NOT COVERED", 1, "NOT COVERED: H7 not met (dt_variable=True, "
                               "time_integrator='order 2'); H8 not met (limiters=1, order=2); not decided: H6 "
                               "(cfl_bound); H10 (data_class); H11 (bc_certificate)."),
    "setup_corrected.py": ("PASS", "NOT COVERED", 1, "NOT COVERED: H7 not met (dt_variable=True); not decided: "
                           "H6 (cfl_bound); H10 (data_class); H11 (bc_certificate)."),
    "setup_computed.py": ("UNRESOLVED", "NOT COVERED", 1, "NOT COVERED: H7 not met (dt_variable=True); not decided: "
                          "H6 (cfl_bound); H7 (time_integrator); H8 (limiters, order); H10 (data_class); H11 "
                          "(bc_certificate)."),
    "setup_fixed_step.py": ("PASS", "COVERED", 0, "COVERED (argued: H10 u0 not in L1(R), reduced to compact support "
                            "by H11 and finite dependence cones): H1, H2, H6, H7, H8, H9, H10, H11 hold for this run "
                            "(H3-H5 are decided on the spec: CONVERGENCE_SCOPE.md)"),
}
# The same summary lines before the H10 check (data_class) existed: only H10 moves. Each line above, with
# "H10 (data_class); " taken out, still starts with the line here; the one COVERED run gains H10 and the argued tag.
FIXTURE_BEFORE_H10 = {
    "riemann_book_burgers_setup.py": "NOT COVERED: H7 not met (dt_variable=True); not decided: H2 (conservation not "
                                     "checked); H6 (cfl_bound); H9 (implied flux, efix); H11 (bc_certificate).",
    "pyclaw_burgers_1d.py": "UNDETERMINED: no hypothesis fails; not decided: H2 (conservation not checked); H6 "
                            "(cfl_bound, cfl_max_le); H7",
    "setup_default_order.py": "NOT COVERED: H7 not met (dt_variable=True, time_integrator='order 2'); H8 not met "
                              "(limiters=1, order=2); not decided",
    "setup_corrected.py": "NOT COVERED: H7 not met (dt_variable=True); not decided: H6 (cfl_bound); H11 "
                          "(bc_certificate).",
    "setup_computed.py": "NOT COVERED: H7 not met (dt_variable=True); not decided: H6 (cfl_bound); H7 "
                         "(time_integrator); H8 (limiters, order); H11 (bc_certificate).",
    "setup_fixed_step.py": "COVERED: H1, H2, H6, H7, H8, H9, H11 hold for this run",
}


@pytest.mark.parametrize("name", sorted(FIXTURE_BEFORE_H10))
def test_fixture_summary_before_and_after_h10(name):
    text = C.link(FIX / name, REQUIRED)["summary"]["text"]
    if name == "setup_fixed_step.py":
        assert text.replace(" (argued: H10 u0 not in L1(R), reduced to compact support by H11 and finite dependence "
                            "cones)", "").replace("H9, H10, H11", "H9, H11").startswith(FIXTURE_BEFORE_H10[name])
        assert not text.startswith(FIXTURE_BEFORE_H10[name])            # never plain COVERED with an argued step
    else:
        assert "H10 (data_class)" in text and text.replace("H10 (data_class); ", "").startswith(
            FIXTURE_BEFORE_H10[name]), text


@pytest.mark.parametrize("name", sorted(FIXTURE_TABLE))
def test_fixture_verdict_table(name, capsys):
    lim, verdict, code, start = FIXTURE_TABLE[name]
    res = C.link(FIX / name, REQUIRED)
    assert {x["field"]: x["verdict"] for x in res["verdicts"]}["limiters"] == lim
    s = res["summary"]
    assert (s["verdict"], res["exit"]) == (verdict, code) and s["text"].startswith(start), s["text"]
    assert ("does not make the run or its results wrong" in s["text"]) is (verdict == "NOT COVERED")
    assert C.main([str(FIX / name), "--spec", str(SPEC)]) == code
    assert capsys.readouterr().out.splitlines()[0] == s["text"]


def test_summary_json_keeps_the_line_verdicts(capsys):
    assert C.main([str(FIX / "setup_default_order.py"), "--spec", str(SPEC), "--json"]) == 1
    res = json.loads(capsys.readouterr().out)
    assert res["summary"]["verdict"] == "NOT COVERED"
    assert res["summary"]["not met"] == {"H7": ["dt_variable=True", "time_integrator='order 2'"],
                                         "H8": ["limiters=1", "order=2"]}
    assert {x["field"]: x["verdict"] for x in res["verdicts"]}["order"] == "REFUTED"     # line names unchanged


def test_summary_rules():
    res = C.link(FIX / "setup_fixed_step.py", REQUIRED)
    flux, ok = res["flux"], res["verdicts"]
    assert C.summary(flux, ok)["verdict"] == "COVERED"
    line = lambda field, verdict, value=None: {"field": field, "verdict": verdict, "value": value, "note": ""}
    swap = lambda field, new: [new if x["field"] == field else x for x in ok]
    s = C.summary(flux, swap("bc_certificate", line("bc_certificate", "NOT_CERTIFIED")))
    assert s["verdict"] == "UNDETERMINED" and s["not decided"] == {"H11": ["bc_certificate"]}
    s = C.summary([{"check": "implied flux", "verdict": "REFUTED", "counterexample": {"point": "(uL, uR) = (-1, 2)"}},
                   flux[0]], swap("efix", line("efix", "REFUTED")))
    assert s["not met"] == {"H9": ["implied flux fails at (uL, uR) = (-1, 2)", "efix unset"]}
    s = C.summary(flux, ok + [line("newfield", "UNRESOLVED")])       # a line with no hypothesis is not dropped
    assert s["verdict"] == "UNDETERMINED" and s["not decided"] == {"other": ["newfield"]}
    # a decisive line the required configuration leaves out: not decided, never COVERED
    s = C.summary(flux, [x for x in ok if x["field"] != "cfl_bound"])
    assert s["verdict"] == "UNDETERMINED" and s["not decided"] == {"H6": ["cfl_bound not checked"]}
    s = C.summary(flux, [x for x in ok if x["field"] != "fixed_schedule"])
    assert s["verdict"] == "UNDETERMINED" and s["not decided"] == {"H7": ["fixed_schedule not checked"]}
    loose = dict(REQUIRED, required={k: v for k, v in REQUIRED["required"].items() if k != "dt_variable"})
    s = C.link(FIX / "setup_fixed_step.py", loose)["summary"]
    assert s["verdict"] == "UNDETERMINED" and s["not decided"] == {"H7": ["dt_variable not checked"]}


def test_bc_certificate_numbers_and_refusals(tmp_path):
    v = _fixed(tmp_path, ("claw.tfinal = 0.5", "claw.tfinal = 0.55"))              # N = 110 > 100
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED"
    assert v["bc_certificate"]["value"] == {"steps": 110, "left": 100, "right": 100}
    assert "N = 110 steps > 100 constant cells at the lower boundary and 100" in v["bc_certificate"]["note"]
    v = _fixed(tmp_path, ("claw.tfinal = 0.5", "claw.tfinal = 0.5\n    claw.num_output_times = 3"))
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED" and "3 output intervals split evenly" in \
        v["bc_certificate"]["note"]                    # PyClaw: 'dt does not divide (tend-tstart)'
    v = _fixed(tmp_path, ("claw.tfinal = 0.5", "claw.tfinal = 0.505\n    claw.num_output_times = 101"))
    assert v["bc_certificate"]["value"] == {"steps": 101, "left": 100, "right": 100}
    v = _fixed(tmp_path, ("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0.6)*(-1.0) + (xc>0.6)*1.0"))
    assert v["bc_certificate"]["value"] == {"steps": 100, "left": 160, "right": 40}
    assert "> 40 constant cells at the upper boundary" in v["bc_certificate"]["note"]
    v = _fixed(tmp_path, ("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=0.0025)*(-1.0) + (xc>0.0025)*1.0"))  # x0 mid-cell
    assert v["bc_certificate"]["value"] == {"steps": 100, "left": 100, "right": 99}
    v = _fixed(tmp_path, ("(xc<=0)*(-1.0) + (xc>0)*1.0", "(xc<=5)*(-1.0) + (xc>5)*(-1.0)"))     # constant
    assert v["bc_certificate"]["verdict"] == "CERTIFIED" and "constant" in v["bc_certificate"]["note"]
    v = _fixed(tmp_path, ("claw.tfinal = 0.5", "claw.tfinal = 0.5025"))            # T/dt = 100.5
    assert v["bc_certificate"]["verdict"] == "NOT_CERTIFIED" and "= 201/2 is not a positive integer" in \
        v["bc_certificate"]["note"]
    for swap, why in ((("claw.tfinal = 0.5", "claw.tfinal = 0.5\n    claw.output_style = 2"), "output_style"),
                      (("    claw.tfinal = 0.5\n", ""), "tfinal"),
                      (("solver.bc_upper[0]=pyclaw.BC.extrap", "solver.bc_upper[0]=pyclaw.BC.periodic"), "bc_upper"),
                      (("solver.order = 1", "solver.order = 2"), "order: 2"),
                      (("solver.dt_variable = False", "solver.dt_variable = True"), "dt_variable"),
                      (("solver.order = 1", "solver.order = 1\n    solver.before_step = print"), "before_step"),
                      (("solver.order = 1", "solver.order = 1\n    solver.step_source = print"), "step_source"),
                      (("state.problem_data['efix'] = True", "state.problem_data['efix'] = True\n    "
                        "state.index_capa = 0"), "index_capa"),
                      (("claw.tfinal = 0.5", "claw.tfinal = 0.5\n    claw.num_output_times = n_out"),
                       "num_output_times"),
                      (("    claw.tfinal = 0.5\n", "    claw.tfinal = 0.5\n    claw.output_style = 1\n"), None)):
        if why is None:                                                    # output_style 1 written out: fine
            assert _fixed(tmp_path, swap)["bc_certificate"]["verdict"] == "CERTIFIED"
            continue
        w = _fixed(tmp_path, swap)["bc_certificate"]
        assert w["verdict"] == "NOT_CERTIFIED" and w["value"] is None and why in w["note"], (swap, w)


def test_hypotheses_exact_helpers():
    from physverify.solvers import hypotheses as H
    assert H.fixed_ratio(Fr(1, 200), Fr(1, 100), Fr(1), Fr(1))["courant"] == Fr(1, 2)
    assert H.step_count(Fr(1, 2), Fr(1, 200)) == 100 and H.step_count(Fr(1, 2), Fr(3, 200)) is None
    assert H.step_count(Fr(0), Fr(1, 200)) is None
    assert H.riemann_constant_cells(Fr(-1), Fr(1), 200, Fr(0)) == (100, 100)
    assert H.riemann_constant_cells(Fr(-1), Fr(1), 200, Fr(-2)) == (0, 200)
    assert H.riemann_constant_cells(Fr(-1), Fr(1), 200, Fr(2)) == (200, 0)
    assert H.riemann_constant_cells(Fr(-1), Fr(1), 3, Fr(0)) == (1, 1)        # x0 at the middle cell's centre
    assert H.dependence_certificate(5, 5, 7, False)["certified"]
    assert not H.dependence_certificate(6, 5, 7, False)["certified"]
    assert H.dependence_certificate(10 ** 6, 0, 0, True)["certified"]


# The empirical side of H11: the vendored PyClaw classic step itself (solver.py, classic/solver.py, state.py,
# limiters/tvd.py and the Riemann solver, executed from their pinned text), with stand-ins only for what they import
# from files not vendored: util.add_parent_doc, the CFL holder, riemann.static's tables, geometry's Patch.

class _CFL:
    def __init__(self, desired):
        self.v = 0.0

    def set_global_max(self, v):
        self.v = v

    def update_global_max(self, v):
        self.v = max(self.v, v)

    def get_cached_max(self):
        return self.v


class _Grid:
    def __init__(self, lower, upper, cells):
        self.num_cells, self.delta = [cells], [(upper - lower) / cells]
        self.dimensions, self.on_lower_boundary, self.on_upper_boundary, self.gauges = [None], [True], [True], []
        self.centers = lower + (numpy.arange(cells) + 0.5) * self.delta[0]


class _Patch:
    num_dim = 1

    def __init__(self, grid):
        self.grid = grid


class _Solution:
    num_aux = 0

    def __init__(self, state):
        self.state, self.states, self.t = state, [state], 0.0


def _vendored_pyclaw(monkeypatch):
    import sys
    import types

    def mod(name, **attrs):
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules, name, m)
        return m
    static = types.SimpleNamespace(num_eqn={"burgers_1D": 1}, num_waves={"burgers_1D": 1}, fwave={"burgers_1D": False})
    top = mod("clawpack", riemann=mod("clawpack.riemann", static=static))
    top.pyclaw = mod("clawpack.pyclaw", CFL=_CFL, geometry=mod("clawpack.pyclaw.geometry", Patch=_Patch, Domain=_Patch))
    mod("clawpack.pyclaw.util", add_parent_doc=lambda cls: "")
    limiters = mod("clawpack.pyclaw.limiters")
    for name, rel in (("limiters.tvd", C.TVD), ("solver", C.BASE), ("classic.solver", C.CLASSIC), ("state", C.STATE)):
        m = mod("clawpack.pyclaw." + name)
        exec(compile(C.vendored_source(rel), str(C.VENDOR / rel), "exec"), m.__dict__)
        limiters.tvd = getattr(limiters, "tvd", m)
    return sys.modules["clawpack.pyclaw.classic.solver"], sys.modules["clawpack.pyclaw.solver"].BC, \
        sys.modules["clawpack.pyclaw.state"].State


def _run(monkeypatch, lower, upper, cells, dt, tfinal, left=-1.0, right=1.0, outputs=10):
    """q after evolve_to_time(tfinal) of the vendored ClawSolver1D: order 1, no limiter, Python kernel,
    burgers_1D_py with efix=True, extrapolation at both ends, dt_variable=False, the data (xc <= 0)*left + (xc >
    0)*right, stepped to each of `outputs` equally spaced output times as Controller.run does with output_style
    1, and dt set as Controller.run sets it from dt_initial (controller.py:304; neither is vendored, so this
    mirrors upstream rather than running it). Returns (dx, q)."""
    classic, BC, State = _vendored_pyclaw(monkeypatch)
    solver = classic.ClawSolver1D(C.load_function(C.vendored_source(C.BURGERS), exact=False))
    solver.order, solver.limiters, solver.kernel_language = 1, 0, "Python"
    solver.dt_variable, solver.dt_initial = False, dt
    solver.dt = solver.dt_initial
    solver.bc_lower[0] = solver.bc_upper[0] = BC.extrap
    grid = _Grid(lower, upper, cells)
    state = State(_Patch(grid), 1)
    state.problem_data["efix"] = True
    state.q[0, :] = (grid.centers <= 0) * left + (grid.centers > 0) * right
    sol = _Solution(state)
    for t_out in numpy.linspace(0.0, tfinal, outputs + 1)[1:]:      # Controller.run, output_style 1
        solver.evolve_to_time(sol, t_out)
    assert solver.status["numsteps"] == round(tfinal / dt)
    return grid.delta[0], state.q[0, :].copy()


def _riemann_setup(tmp_path, name, lower, upper, cells, tfinal, left, right, outputs):
    return _fixed(tmp_path, ("Dimension(-1.0,1.0,200,", f"Dimension({lower!r},{upper!r},{cells},"),
                  ("dt_initial = 0.005", "dt_initial = 0.025"),
                  ("tfinal = 0.5", f"tfinal = {tfinal!r}\n    claw.num_output_times = {outputs}"),
                  ("(xc<=0)*(-1.0) + (xc>0)*1.0", f"(xc<=0)*({left!r}) + (xc>0)*({right!r})"), name=name)


@pytest.mark.parametrize("left,right,half,tfinal,outputs,steps,certified,equal", [
    (-1.0, 1.0, 1.0, 0.5, 10, 20, True, True),     # transonic rarefaction, N = 20 <= 20 constant cells each end
    (-1.0, 1.0, 1.0, 0.525, 3, 21, False, True),   # N = 21: not certified; equal anyway (both ends outflow)
    (0.5, -1.0, 0.25, 0.125, 5, 5, True, True),    # shock moving left at speed -1/4, N = 5 <= 5
    (0.5, -1.0, 0.25, 1.0, 10, 40, False, False),  # N = 40: the shock reaches the inflow end and the runs differ
])
def test_bc_certificate_against_the_vendored_solver(tmp_path, monkeypatch, left, right, half, tfinal, outputs,
                                                    steps, certified, equal):
    """Riemann data at x0 = 0, dx = 0.05, dt = 0.025 (dt/dx = 1/2), efix=True: a small run on [-half, half] and a
    large run on [-2, 2] (80 cells, 40 constant at each end, certified for every N here, so it stands for the
    whole-line run on the small run's cells). CERTIFIED: the small run's cells equal the large run's bit for bit.
    NOT_CERTIFIED says nothing either way: with outflow at both ends the cells still agree (the certificate is a
    sufficient condition), while the shock that reaches the inflow end makes them differ."""
    n = round(2 * half / 0.05)
    small = _riemann_setup(tmp_path, "small.py", -half, half, n, tfinal, left, right, outputs)["bc_certificate"]
    large = _riemann_setup(tmp_path, "large.py", -2.0, 2.0, 80, tfinal, left, right, outputs)["bc_certificate"]
    assert small["value"] == {"steps": steps, "left": n // 2, "right": n // 2}
    assert large["value"] == {"steps": steps, "left": 40, "right": 40} and large["verdict"] == "CERTIFIED"
    assert small["verdict"] == ("CERTIFIED" if certified else "NOT_CERTIFIED")
    dx_s, q_s = _run(monkeypatch, -half, half, n, 0.025, tfinal, left, right, outputs)
    dx_l, q_l = _run(monkeypatch, -2.0, 2.0, 80, 0.025, tfinal, left, right, outputs)
    assert dx_s == dx_l and not numpy.array_equal(q_l, numpy.where(numpy.arange(80) < 40, left, right))
    assert (q_s.tobytes() == q_l[40 - n // 2:40 + n // 2].tobytes()) is equal


# ------------------------------------------------------------------ the class of the data (H10)

H10_D = "(xc<=0)*(-1.0) + (xc>0)*1.0"
H10_T = ("claw.tfinal = 0.5", "claw.tfinal = 0.25")     # N = 50: H11 certified with x0 one cell off 0
H10_CASES = {   # case: (swaps of setup_fixed_step.py, data_class verdict, value["cells"], argued steps, first-order tag)
    "face": ([], "PASS", "face", 1, None),
    "inside": ([H10_T, (H10_D, "(xc<=0.0025)*(-1.0) + (xc>0.0025)*1.0")], "PASS", "inside", 2, 100),
    "centre": ([H10_T, (H10_D, "(xc<=0.005)*(-1.0) + (xc>0.005)*1.0")], "PASS", "centre", 2, 100),
    "near centre": ([H10_T, (H10_D, "(xc<=0.0050000000000001)*(-1.0) + (xc>0.0050000000000001)*1.0")],
                    "PASS", "centre", 2, 100),
    "a=b=0": ([(H10_D, "(xc<=0)*0.0 + (xc>0)*0.0")], "PASS", "constant", 0, None),
    "constant": ([(H10_D, "(xc<=5)*(-1.0) + (xc>5)*(-1.0)")], "PASS", "constant", 1, None),
    "bc not certified": ([("claw.tfinal = 0.5", "claw.tfinal = 0.5\n    claw.num_output_times = 3")],
                         "UNRESOLVED", "face", 0, None),
    "outside": ([(H10_D, "(xc<=5)*(-1.0) + (xc>5)*1.0")], "UNRESOLVED", "outside", 0, None),
    "cone leaves": ([(H10_D, "(xc<=0)*(-3.0) + (xc>0)*3.0")], "UNRESOLVED", "face", 0, None),
    "periodic": ([("solver.bc_upper[0]=pyclaw.BC.extrap", "solver.bc_upper[0]=pyclaw.BC.periodic")],
                 "UNRESOLVED", None, 0, None),
    "bc not read": ([(H10_D, "(xc<=0)*0.0 + (xc>0)*0.0"),     # 2.0 == BC.periodic to PyClaw, not a name here
                     ("solver.bc_upper[0]=pyclaw.BC.extrap", "solver.bc_upper[0]=2.0")], "UNRESOLVED", None, 0, None),
    "non-literal data": ([(H10_D, "0.5*xc")], "UNRESOLVED", None, 0, None),
}


def _h10_link(tmp_path, case):
    text = FIXED
    for old, new in H10_CASES[case][0]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    p = tmp_path / "h10.py"
    p.write_text(text)
    r = C.link(p, REQUIRED)
    return r, {v["field"]: v for v in r["verdicts"]}


def _h10_row(tmp_path, case) -> tuple:
    r, v = _h10_link(tmp_path, case)
    dc = v["data_class"]
    tags = r["summary"]["first_order_rate"]
    return (dc["verdict"], (dc["value"] or {}).get("cells"), len(dc["argued"]),
            int(tags[0].rsplit(" ", 1)[1].rstrip(")")) if tags else None)


def _h10_table(tmp_path) -> dict:
    return {case: _h10_row(tmp_path, case) for case in H10_CASES}


@pytest.mark.parametrize("case", sorted(H10_CASES))
def test_h10_data_class_cases(tmp_path, case):
    """H10's decision table (case -> verdict, where x0 sits, argued steps, first-order tag). Never REFUTED; every
    line carries the [S] label; an argued step never leaves a plain COVERED."""
    r, v = _h10_link(tmp_path, case)
    dc = v["data_class"]
    assert _h10_row(tmp_path, case) == H10_CASES[case][1:]
    assert "hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate" in dc["note"]
    assert "lines 40-43" in dc["note"] and "the initial data projected to cell averages" in dc["note"]
    text = r["summary"]["text"]
    assert (text.startswith("COVERED (argued: H10 ") if dc["argued"] and r["exit"] == 0 else
            not text.startswith("COVERED (argued"))
    assert len(r["summary"]["argued"]) == len(dc["argued"])
    if case == "face":
        assert "dx/2 = 1/200" in dc["note"] and "assumed" in dc["note"]
        assert dc["value"]["cones"] == {"pde": "1/2", "scheme": "1"} and "H10_REDUCTION.md" in dc["note"]
    if case == "inside":
        assert dc["value"]["cell"] == 100 and dc["value"]["share"] == "1/4"
        assert "L1 contraction of a monotone conservative scheme keeps it O(Δx) for all steps" in dc["note"]
        assert "= 2 * 1/4 * 1/100 = 1/200" in dc["note"] and "the run sets that cell to the right state" in dc["note"]
        assert r["summary"]["first_order_rate"] == ["argued step not valid at this order (x0 inside cell 100)"]
        assert text.startswith("COVERED (argued: H10 u0 not in L1(R), reduced to compact support by H11 and finite "
                               "dependence cones; x0 inside cell 100, an O(Δx) L1 change of the cell averages): H1, "
                               "H2, H6, H7, H8, H9, H10, H11 hold")
        assert text.endswith("; no first-order rate rests on this run: argued step not valid at this order (x0 "
                             "inside cell 100)")
    if case in ("centre", "near centre"):        # either state for cell 100: an argued O(Δx) change, as "inside"
        tag = "argued step not valid at this order (x0 at the centre of cell 100)"
        assert "within 1e-12 * max(1, |x0|) of the centre of cell 100" in dc["note"] and dc["value"]["cell"] == 100
        assert "the run may give that cell either state (float rounding is not modelled)" in dc["note"]
        assert "L1 contraction of a monotone conservative scheme keeps it O(Δx) for all steps" in dc["note"]
        assert dc["argued"][-1]["order_1"] == tag and r["summary"]["first_order_rate"] == [tag]
        assert text.startswith("COVERED (argued: H10 u0 not in L1(R), reduced to compact support by H11 and finite "
                               "dependence cones; x0 at the centre of cell 100, an O(Δx) L1 change of the cell "
                               "averages): H1, H2, H6, H7, H8, H9, H10, H11 hold")
        assert text.endswith(f"; no first-order rate rests on this run: {tag}")
    if case == "centre":                               # gap 0: exactly |a - b| * dx / 2 = 2 * 1/2 * 1/100
        assert dc["value"]["bound"] == "1/100" and "* (1/2 + (0)/(1/100)) * 1/100 = 1/100)" in dc["note"]
    if case == "near centre":                          # gap 10^-16: |a - b| * (1/2 + gap/dx) * dx
        assert Fr(dc["value"]["bound"]) == 2 * (Fr(1, 2) + Fr(1, 10 ** 16) / Fr(1, 100)) * Fr(1, 100)
    if case == "a=b=0":
        assert text.startswith("COVERED: H1, H2, H6, H7, H8, H9, H10, H11 hold") and dc["value"]["L1"] == "u0 = 0"
    if case == "bc not certified":
        assert "H11's bc_certificate is NOT_CERTIFIED" in dc["note"] and v["bc_certificate"]["verdict"] != "CERTIFIED"
    if case == "cone leaves":                          # H11 certified, but max|u0| * T = 3/2 > 1 = x0 - lower
        assert v["bc_certificate"]["verdict"] == "CERTIFIED"
        assert "the pde cone leaves the window" in dc["note"] and "= 3/2" in dc["note"]
    if case == "periodic":
        assert "torus" in dc["note"]
    if case == "bc not read":                          # zero data, which would pass L1 and the cells, still fail closed
        assert "not read as a named PyClaw BC (it may be periodic)" in dc["note"]
    if case == "non-literal data":
        assert "only literal Riemann data are read" in dc["note"]


def test_h10_cones_exact_and_both_sides():
    from physverify.solvers import hypotheses as H
    c = H.dependence_cones(Fr(0), Fr(1, 2), 100, Fr(1, 100), Fr(1), Fr(-1), Fr(1))
    assert c == {"pde": Fr(1, 2), "scheme": Fr(1), "pde_inside": True, "scheme_inside": True}
    c = H.dependence_cones(Fr(1, 2), Fr(1, 2), 100, Fr(1, 100), Fr(1), Fr(-1), Fr(1))   # the upper side leaves
    assert c["pde_inside"] and not c["scheme_inside"]
    assert H.cell_place(-1, 1, 200, Fr(1, 400), Fr(0))["share"] == Fr(1, 4)
    assert H.cell_place(-1, 1, 200, Fr(-1), Fr(0))["where"] == "face"            # the end faces count
    assert H.cell_place(-1, 1, 200, Fr(1), Fr(0))["where"] == "face"


def _mutate(monkeypatch, mod, name, old, new):
    """Replace mod.name by its source with `old` (occurring once) replaced by `new`, compiled in the module's names."""
    src = textwrap.dedent(inspect.getsource(getattr(mod, name)))
    assert src.count(old) == 1, old
    scope = dict(vars(mod))
    exec(compile(src.replace(old, new), f"<mutant {name}>", "exec"), scope)
    monkeypatch.setattr(mod, name, scope[name])


H10_TABLE = {case: row[1:] for case, row in H10_CASES.items()}


def test_h10_mutant_centres_for_faces_fails(tmp_path, monkeypatch):
    """Mutant: cell_place measures x0 from the centres instead of the faces. The face case reads as x0 inside a
    cell (an argued step and a first-order tag it does not need), so test_h10_data_class_cases fails."""
    from physverify.solvers import hypotheses as H
    _mutate(monkeypatch, H, "cell_place", "s = (x0 - lower) / dx ", "s = (x0 - lower) / dx - Fraction(1, 2) ")
    got = _h10_table(tmp_path)
    flipped = {c for c in got if got[c] != H10_TABLE[c]}
    assert "face" in flipped and got["face"] == ("PASS", "inside", 2, 99), got


def test_h10_mutant_without_bc_certificate_fails(tmp_path, monkeypatch):
    """Mutant: the L1 part no longer asks for H11's certificate. The run whose certificate is NOT_CERTIFIED then
    passes H10 on the argued reduction it may not use, so test_h10_data_class_cases fails."""
    _mutate(monkeypatch, C, "_h10_l1", 'if bc["verdict"] != "CERTIFIED":', "if False:")
    got = _h10_table(tmp_path)
    flipped = {c for c in got if got[c] != H10_TABLE[c]}
    assert "bc not certified" in flipped and got["bc not certified"] == ("PASS", "face", 1, None), got


def test_h10_mutant_centre_without_order_1_tag_fails(tmp_path, monkeypatch):
    """Mutant: the centre case keeps its argued note but drops the first-order tag. The summary then no longer says
    that no first-order rate rests on the run, so test_h10_data_class_cases fails for both centre cases."""
    _mutate(monkeypatch, C, "_h10_cells", '"note": note, "order_1": tag}', '"note": note}')
    got = _h10_table(tmp_path)
    flipped = {c for c in got if got[c] != H10_TABLE[c]}
    assert flipped == {"centre", "near centre"} and got["centre"] == ("PASS", "centre", 2, None), got


def test_h10_centre_bound_and_threshold():
    """x0 1e-13 off a centre: the bound |a - b| * (1/2 + gap/dx) * dx, exactly. A grid so fine that the 1e-12
    threshold reaches dx/2 (x0 on a face reads as 'centre'): UNRESOLVED, one cell no longer bounds the change."""
    g = {"lower": Fr(-1), "upper": Fr(1), "num_cells": 200}
    c = C._h10_cells({"left": Fr(3), "right": Fr(-1), "x0": Fr(1, 200) + Fr(1, 10 ** 13)}, g)
    assert c["verdict"] == "PASS" and c["value"]["cells"] == "centre"
    assert Fr(c["value"]["bound"]) == 4 * (Fr(1, 2) + Fr(1, 10 ** 11)) * Fr(1, 100)
    fine = C._h10_cells({"left": Fr(-1), "right": Fr(1), "x0": Fr(0)},
                        {"lower": Fr(0), "upper": Fr(1), "num_cells": 10 ** 12})
    assert fine["verdict"] == "UNRESOLVED" and fine["argued"] == [] and "at least dx/2" in fine["note"]


def test_h10_citations_point_at_the_text():
    """The H10 note quotes CONVERGENCE_SCOPE.md by line; those lines hold the quotes, the reduction file the check
    cites exists and states both cones, and the label is in the scope row, the docstrings and the CLI text."""
    scope = (ROOT / "research" / "milestone-burgers" / "CONVERGENCE_SCOPE.md").read_text().splitlines()
    flat = lambda s: " ".join(s.split())
    assert flat(C.H10_CITED.split('lines 40-43: "')[1].split('";')[0]) in flat(" ".join(scope[39:43]))
    assert "the initial data projected to cell averages" in " ".join(scope[52:54])
    label = "hypothesis wording as cited in [S]; [CM] Theorem 1 (read on page images) has the convergence part, not the rate"
    row = next(line for line in scope if line.startswith("| H10 |"))
    assert ("H" + label[1:]) in row and "H10_REDUCTION.md" in row and "argued step not valid at this order" in row
    assert "COVERED (argued: H10" in " ".join(scope[:30])
    from physverify.solvers import hypotheses as H
    assert label in flat(C.__doc__) and label in flat(C._data_class.__doc__) and label in flat(H.__doc__)
    red = (ROOT / C.H10_REDUCTION).read_text()
    assert "max|f'(u)| over [min u0, max u0], times T" in red and "N·Δx = T/λ" in red and ("H" + label[1:]) in red


@pytest.mark.parametrize("dt,start,t,target,expected", [
    ("0.005", "0", "0.005", "0.00999999999", "0.00499999999"),
    ("0.005", "0", "500000000000", "500000000000.01", "0.005"),
    ("0.005", "0", "500000000000.005", "500000000000.015", "0.01"),
    ("0.005", "250000000000.01", "500000000000.01", "500000000000.02", "0.01"),
    ("0.005", "500000000000.01", "500000000000.01", "500000000000.015", "0.005"),
    ("0.01", "0", "1000000000000.01", "1000000000000.03", "0.02"),
    ("0.01", "0", "0.01", "0.02000000000000001", "0.01000000000000001"),
    ("0.010000000000000002", "0", "0", "0.01", "0.01"),
    ("0.01", "0.01", "0.01", "0.02", "0.01"),
])
def test_pinned_fixed_get_dt_at_one_target(dt, start, t, target, expected):
    """One isolated call per case. Exact lifts the pinned epsilon from its binary float. The adjacent
    decimal controls straddle its threshold too. No evolution, controller, output arrays or step logs."""
    from physverify.solvers.pyclaw_step import Exact, pyclaw
    pinned = pyclaw(True)
    solver = pinned["ClawSolver1D"](pinned["rp"])
    solver.dt_variable, solver.dt = False, Exact(dt)
    solver.get_dt(Exact(t), Exact(start), Exact(target), False)
    assert type(solver.dt) is Exact and solver.dt == Exact(expected)
    if target == "1000000000000.03":
        assert solver.dt / Exact("0.01") == 2 > solver.cfl_max  # both states 1, fixed mode would abort
