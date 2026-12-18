"""Exercise the public binding separately from controls on the actual symbolic trees."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from physverify.solvers import clawpack, pyclaw_step as P, sw_interface as sw

SPECS = Path(__file__).resolve().parents[1] / "specs" / "shallow-water"
FILES = {"roe": SPECS / "broken-shallow-water-roe-order1.json", "hll": SPECS / "shallow-water-hll-order1.json"}
PINS = {"roe": "f2a6031c512179cd7f964d61320a524a414c2a1be673dbd2c03af63259a5a784",
        "hll": "a2a3a69008eb1e99f604f304458a8a09662d4ccc4e133b213a996afd99fd8a9a"}
SOURCE = "riemann/shallow_1D_py.py"
SHA = "e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c"
KEYS = {"wave_sum", "speed_weighted_wave_sum", "amdq", "apdq", "balance", "left_flux", "right_flux"}


@pytest.fixture(params=["roe", "hll"])
def kind(request):
    return request.param


def matrix(unmatched=()):
    return {c: {k: (c, k) not in unmatched for k in KEYS} for c in ("h", "m")}


def test_complete_matrix_and_scope(kind):
    report = sw.check(FILES[kind].read_bytes())
    assert json.loads(json.dumps(report)) == report
    assert report["status"] == "PASS"
    assert report["checks"] == matrix()
    assert report["identities"].keys() == KEYS
    assert report["spec_sha256"] == PINS[kind]
    assert report["function"] == f"shallow_{kind}_1D"
    assert report["source"] == SOURCE and report["release"] == "Clawpack 5.15.0"
    assert report["source_sha256"] == report["expected_source_sha256"] == SHA
    scope = report["scope"]
    assert scope["domain"] == "real hL,hR,g > 0 and arbitrary real momenta mL,mR"
    assert scope["problem_data"] == {"grav": "g", "efix": False}
    assert scope["interface"] == "one symbolic column"
    assert all(x in scope["trusted"] for x in ("Python", "NumPy", "shim", "algebra"))
    assert set(scope["excludes"]) == {"whole step", "indexing", "run coverage", "boundaries", "CFL",
                                      "binary64", "depth positivity verdicts", "Lean"}


def cli(*args):
    return subprocess.run([sys.executable, "-m", sw.__name__, *args], capture_output=True, text=True)


def test_cli_uses_bytes_even_under_other_name(tmp_path):
    path = tmp_path / FILES["hll"].name
    path.write_bytes(FILES["roe"].read_bytes())
    result = cli(path)
    assert result.returncode == 0
    report = json.loads(result.stdout)
    assert report["status"] == "PASS" and report["function"] == "shallow_roe_1D"
    assert report["checks"] == matrix()
    path.write_bytes(path.read_bytes() + b" ")
    result = cli(path)
    assert result.returncode == 3 and json.loads(result.stdout)["status"] == "UNRESOLVED"
    path.unlink()
    result = cli(path)
    assert result.returncode == 3
    report = json.loads(result.stdout)
    assert report["status"] == "UNRESOLVED" and report["spec_sha256"] is None
    assert path.name in report["reason"]
    assert cli().returncode == 2


def forbidden(*args, **kwargs):
    pytest.fail("advanced past a failed guard")


def test_rejects_whitespace_before_parsing_or_execution(kind, monkeypatch):
    data = FILES[kind].read_bytes() + b"\n"
    with monkeypatch.context() as m:
        m.setattr(sw.json, "loads", forbidden)
        m.setattr(P, "_exec_source", forbidden)
        report = sw.check(data)
    assert report["status"] == "UNRESOLVED" and "SHA-256" in report["reason"]
    assert report["spec_sha256"] == hashlib.sha256(data).hexdigest() != PINS[kind]
    assert report["function"] is report["source_sha256"] is None
    assert report["expected_spec_sha256_to_function"][PINS[kind]] == f"shallow_{kind}_1D"


@pytest.fixture
def vendor(tmp_path, monkeypatch):
    (tmp_path / "riemann").mkdir()
    for rel in ("PINS.json", SOURCE):
        shutil.copyfile(clawpack.VENDOR / rel, tmp_path / rel)
    monkeypatch.setattr(clawpack, "VENDOR", tmp_path)
    monkeypatch.setattr(P, "VENDOR", tmp_path)
    return tmp_path


@pytest.mark.parametrize("update_manifest", [True, False])
def test_source_change_refused_before_execution(vendor, monkeypatch, update_manifest):
    path = vendor / SOURCE
    path.write_bytes(path.read_bytes().replace(b"0.5 *", b"0.4 *"))
    changed = hashlib.sha256(path.read_bytes()).hexdigest()
    assert changed != SHA
    if update_manifest:
        pins = vendor / "PINS.json"
        pins.write_text(pins.read_text().replace(SHA, changed))
        assert P.vendored_source(SOURCE) == path.read_text()
    monkeypatch.setattr(P, "_exec_source", forbidden)
    report = sw.check(FILES["roe"].read_bytes())
    assert report["status"] == "UNRESOLVED" and report["expected_source_sha256"] == SHA
    if update_manifest:
        assert report["source_sha256"] == changed and "independent" in report["reason"]
    else:
        assert "PINS.json" in report["reason"] and changed in report["reason"]


@pytest.mark.parametrize("rel,content", [(SOURCE, None), ("PINS.json", None), ("PINS.json", b"!"),
                                         ("PINS.json", b"{}"), ("PINS.json", b'{"files":null}')])
def test_missing_or_corrupt_binding(vendor, monkeypatch, rel, content):
    if content is None:
        (vendor / rel).unlink()
    else:
        (vendor / rel).write_bytes(content)
    monkeypatch.setattr(P, "_exec_source", forbidden)
    report = sw.check(FILES["hll"].read_bytes())
    assert report["status"] == "UNRESOLVED" and rel in report["reason"]
    assert report["source_sha256"] is None and report["expected_source_sha256"] == SHA


def test_single_read_executes_inspected_text_after_disk_replacement(vendor, monkeypatch):
    path = vendor / SOURCE
    original = path.read_text()
    read, guard, execute = Path.read_bytes, sw._guard, P._exec_source
    events = []

    def counted(p):
        if p == path:
            events.append("read")
        return read(p)

    def replace_after_guard(source, name):
        guard(source, name)
        assert source == original
        events.append("guard")
        path.write_text("raise RuntimeError('replacement executed')")

    def run(source, *args):
        assert source == original
        events.append("execute")
        return execute(source, *args)

    monkeypatch.setattr(Path, "read_bytes", counted)
    monkeypatch.setattr(sw, "_guard", replace_after_guard)
    monkeypatch.setattr(P, "_exec_source", run)
    report = sw.check(FILES["roe"].read_bytes())
    assert events == ["read", "guard", "execute"]
    assert path.read_text() != original
    assert report["status"] == "PASS" and report["checks"] == matrix()


@pytest.mark.parametrize("key", ["left_flux", None])
def test_no_pass_with_incomplete_matrix(monkeypatch, key):
    compare = sw._compare

    def incomplete(spec, out):
        checks = compare(spec, out)
        if key:
            del checks["m"][key]
        else:
            del checks["m"]
        return checks

    monkeypatch.setattr(sw, "_compare", incomplete)
    report = sw.check(FILES["roe"].read_bytes())
    assert report["status"] == "UNRESOLVED" and (key or "components") in report["reason"]


@pytest.mark.parametrize("index,split,side", [(2, "amdq", "left_flux"), (3, "apdq", "right_flux")])
def test_corrupt_one_returned_momentum(kind, monkeypatch, index, split, side):
    trace = sw._trace

    def corrupt(*args):
        out = trace(*args)
        out[index][1] = out[index][0]
        return out

    monkeypatch.setattr(sw, "_trace", corrupt)
    report = sw.check(FILES[kind].read_bytes())
    assert report["status"] == "UNRESOLVED"
    assert report["checks"] == matrix({("m", split), ("m", "balance"), ("m", side)})
    assert f"m.{split}" in report["reason"] and f"m.{side}" in report["reason"]


def trace(kind):
    source = P.vendored_source(SOURCE)
    assert hashlib.sha256(source.encode()).hexdigest() == SHA
    return sw._trace(source, sw.SOLVERS[PINS[kind]])


BOTH_FLUXES = {(c, side) for c in ("h", "m") for side in ("left_flux", "right_flux")}


def test_wrong_solver_for_bound_spec(kind):
    other = "hll" if kind == "roe" else "roe"
    spec = json.loads(FILES[kind].read_bytes())
    assert sw._compare(spec, trace(other)) == matrix(BOTH_FLUXES)


def changed(kind, drop_roe=False):
    """Retain a common pair for HLL unless testing the zero-gap refusal."""
    spec = json.loads(FILES[kind].read_bytes())
    mean = "sqrt(g*(hL + hR)/2)"
    u = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR))"
    pair = f"{u} + {mean}, {u} - {mean}"
    left = "mL/hL + sqrt(g*hL), mL/hL - sqrt(g*hL)"
    right = "mR/hR + sqrt(g*hR), mR/hR - sqrt(g*hR)"

    def replace(s):
        if kind == "roe":
            assert mean in s
            return s.replace(mean, "sqrt(g*hL)")
        for op, local in (("min", left), ("max", right)):
            old = f"{op}({op}({pair}), {op}({local}))"
            new = f"{op}({local})" if drop_roe else f"{op}({op}({left}), {op}({right}))"
            assert old in s
            s = s.replace(old, new)
        return s

    flux = spec["scheme"]["numerical_flux"]
    spec["scheme"]["numerical_flux"] = list(map(replace, flux))
    return spec


def test_well_defined_altered_speeds_lose_only_flux_matches(kind):
    assert sw._compare(changed(kind), trace(kind)) == matrix(BOTH_FLUXES)


def test_hll_possible_zero_gap_refused_before_cancellation(monkeypatch):
    # Unit depths and gravity, mL=1, mR=-1 give min(left)=max(right)=0.
    unsafe, out = changed("hll", drop_roe=True), trace("hll")
    gap = sw.sw_flux._gap
    attempted = []

    def record(d, positive):
        attempted.append(d)
        return gap(d, positive)

    monkeypatch.setattr(sw.sw_flux, "_gap", record)
    monkeypatch.setattr(sw.defined, "_nf", forbidden)
    with pytest.raises(sw.sw_flux._Undecided):
        sw._compare(unsafe, out)
    assert len(attempted) == 1


def test_source_guards_refuse_symbolic_flow_and_unproved_division():
    x = sw._Scalar(sw.var("mL"))
    with pytest.raises(TypeError, match="truth"):
        bool(x)
    with pytest.raises(TypeError, match="comparison"):
        x == x
    with pytest.raises(sw.sw_flux._Undecided):
        x / x
    source = P.vendored_source(SOURCE).replace("if problem_data['efix']:", "if q_l:")
    with pytest.raises(ValueError, match="branch"):
        sw._guard(source, "shallow_roe_1D")


@pytest.mark.parametrize("damage", ["shape", "type"])
def test_unexpected_output_is_unresolved(monkeypatch, damage):
    execute = P._exec_source

    def damaged_module(*args):
        mod = execute(*args)
        solve = mod.shallow_roe_1D

        def damaged_solve(*inputs):
            waves, speeds, minus, plus = solve(*inputs)
            if damage == "shape":
                plus = plus[:, 0]
            else:
                plus[0, 0] = 0
            return waves, speeds, minus, plus

        mod.shallow_roe_1D = damaged_solve
        return mod

    monkeypatch.setattr(P, "_exec_source", damaged_module)
    report = sw.check(FILES["roe"].read_bytes())
    assert report["status"] == "UNRESOLVED" and "solver output" in report["reason"]


def test_spec_domain_and_pde_are_required():
    out = trace("roe")
    spec = json.loads(FILES["roe"].read_bytes())
    spec["pde"]["domain"] = {}
    with pytest.raises(ValueError, match="domain"):
        sw._compare(spec, out)
    spec["pde"]["domain"] = {"h": "positive"}
    spec["pde"]["flux"][0] = "2*m"
    with pytest.raises(ValueError, match="PDE flux"):
        sw._compare(spec, out)
