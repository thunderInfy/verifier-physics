"""Real shallow-water flux identities, independently of the depth claim."""
from pathlib import Path

import pytest

from physverify import defined, limits, schemes
from physverify.expr import E, lit, parse, substitute, var
from physverify.schemes import checks, sw_lean, systems

ROOT = Path(__file__).resolve().parents[1] / "specs/shallow-water"
ROE = ROOT / "broken-shallow-water-roe-order1.json"
HLL = ROOT / "shallow-water-hll-order1.json"
NEITHER = (checks.UNKNOWN, checks.UNKNOWN)


def _rows(spec):
    return systems.consistency(spec), systems.conservation(spec)


def _statuses(spec):
    return tuple(r["status"] for r in _rows(spec))


@pytest.mark.parametrize("path", [ROE, HLL])
def test_exact_identities(path):
    spec = schemes.load(path)
    direct = _rows(spec)
    reported = {r["check"]: r for r in schemes.check(spec)["checks"]}
    for row in direct:
        out = reported[row["check"]]
        assert row["status"] == out["status"] == checks.VERIFIED
        assert row["guarantee"] == out["guarantee"] == checks.EXACT
        w = row["witness"]
        assert w == out["witness"]
        assert w[schemes.SETTLED].keys() == schemes._denominators(spec).keys()
        assert all(w[schemes.SETTLED].values())
        assert {"2", "5"} <= w["constant divisors"].keys()
        assert w["radicands"]["hL"].startswith("> 0")
        assert "monomial" not in str(out).lower()
        if path == HLL:
            gap = defined.as_written(parse(f"{sw_lean._S1} - {sw_lean._S2}"))
            reason = out["witness"][schemes.SETTLED][gap]
            assert "min - max <= (a-b)-(a+b) = -2b < 0" in reason
            assert f"b={parse(sw_lean._CBAR)} > 0" in reason
            assert any("-2b < 0" in why for why in w[schemes.SETTLED].values())
        domain = " ".join(row["assumptions"])
        assert "h > 0" in domain and "g > 0" in domain and "monomial" not in domain
    diagonal, periodic = direct
    assert diagonal["witness"]["numerators"] == {"h": "0", "m": "0"}
    assert diagonal["witness"]["atoms"]
    assert set(periodic["witness"]["matched updates"]) == {"h", "m"}
    assert "modulo N" in periodic["detail"]


@pytest.mark.parametrize("path", [ROE, HLL])
def test_public_momentum_offset(path):
    spec = schemes.load(path)
    spec["scheme"]["numerical_flux"][1] += " + 1"
    rows = {r["check"]: r["status"] for r in schemes.check(spec)["checks"]}
    assert rows["consistency"] == checks.UNKNOWN
    assert rows["conservation"] == checks.VERIFIED


@pytest.mark.parametrize("path", [ROE, HLL])
def test_independent_identities(path):
    spec = schemes.load(path)
    nf = spec["scheme"]["numerical_flux"]
    original = nf[1]
    for term in ("1", "sqrt(g*hL) - sqrt(hL*g)"):
        nf[1] = f"{original} + {term}"
        diagonal, periodic = _rows(spec)
        assert diagonal["status"] == checks.UNKNOWN and diagonal["detail"] == "division by a square root"
        assert periodic["status"] == checks.VERIFIED
    nf[1] = f"({original})*(hL+hR)/(hR+hL)"
    for row in _rows(spec):
        assert row["status"] == checks.VERIFIED
        assert "hR + hL" in row["witness"][schemes.SETTLED]


@pytest.mark.parametrize("change", [
    lambda v: substitute(v, {"mm1": var("mp1")}),
    lambda v: substitute(v, {"hp1": var("hm1")}),
    lambda v: E("add", v.args),
    lambda v: substitute(v, {"lam": lit(1)}),
])
def test_actual_update(monkeypatch, change):
    spec = schemes.load(ROE)
    sys = systems.read(spec)
    sys["update"][1] = change(sys["update"][1])
    monkeypatch.setattr(systems, "read", lambda _: sys)
    assert _statuses(spec) == (checks.VERIFIED, checks.UNKNOWN)


@pytest.mark.parametrize("term", [
    "(hL-hR)/(hL-hR)", "sqrt(-hL)", "min(0,_opaque0)", "log(hL)", "mL^(-1)", "hL^3", "g^(1/2)",
    "1/(min(mL-sqrt(mL^2),0)-max(mL+sqrt(mL^2),0))",
    "1/(min(max(mL-hL,mL+hL),mL+hL)-max(0,mL+hL))",
    "1/(min(mL-hL,0)-max(mR+hL,0))",
    "1/(((mL-hL+0)-sqrt((mR-0)^2))/2-max(mL+hL,0))",  # wrong absolute difference
])
def test_hidden_terms(term):
    spec = schemes.load(ROE)
    spec["scheme"]["numerical_flux"][1] += f" + 0*({term})"
    assert _statuses(spec) == NEITHER


def test_other_explicit_flux_and_existing_decisions():
    spec = schemes.load(ROE)
    del spec["name"]
    spec["scheme"]["numerical_flux"] = ["mR + (hL-hR)/(min(mL-hL,mR)-max(mL+hL,mR))", "mR^2/hR + g*hR^2/2"]
    assert _statuses(spec) == (checks.VERIFIED, checks.VERIFIED)
    spec["scheme"]["numerical_flux"] = ["mL+1", "mL^2/hL + g*hL^2/2"]
    diagonal, periodic = _rows(spec)
    assert diagonal["status"] == checks.REFUTED and diagonal["witness"]["residual_value"] == "1"
    assert periodic["status"] == checks.VERIFIED and "recovered_flux" in periodic["witness"]
    assert not any(schemes.SETTLED in r["witness"] for r in (diagonal, periodic))


def test_scope():
    spec = schemes.load(ROE)
    for key in ("domain", "parameters"):
        pde = dict(spec["pde"])
        del pde[key]
        assert _statuses({**spec, "pde": pde}) == NEITHER
    for edit in ({"params": {}}, {"scheme": {**spec["scheme"], "update": ["h0", "m0"]}},
                 {"scheme": {"update": ["h0 + 0/sqrt(h0)", "m0"]}},
                 {"pde": {**spec["pde"], "flux": ["m", "m"]}},
                 {"claims": {"bound": "0 <= 0*(1/mL)"}}, {"claims": {"data": ["sqrt(-1)"]}}):
        assert _statuses({**spec, **edit}) == NEITHER
    spec["claims"] = {"data": "1/sqrt(2)"}
    for row in _rows(spec):
        assert row["status"] == checks.VERIFIED
        assert "sqrt(2)" in row["witness"][schemes.SETTLED]


def test_only_complete_flux_evidence_settles(monkeypatch):
    spec = schemes.load(ROE)
    rows = _rows(spec)
    dens = list(schemes._denominators(spec))
    for r in rows:
        assert not schemes._settled({**r, "status": checks.REFUTED}, dens)
        assert not schemes._settled({**r, "check": "hyperbolicity"}, dens)
        w = r["witness"]
        method = w.pop("method")
        assert not schemes._settled(r, dens)
        w["method"] = method
        w[schemes.SETTLED][dens[0]] = " "
        assert not schemes._settled(r, dens)
        del w[schemes.SETTLED][dens[0]]
    assert all(r["status"] == checks.UNKNOWN for r in schemes._on_the_domain(spec, rows))
    monkeypatch.setattr(schemes, "undefined_state", lambda _: ("mL", {"mL": 0}))
    assert all(r["status"] == checks.MALFORMED for r in schemes._on_the_domain(spec, _rows(spec)))


def test_guard_must_agree_structurally(monkeypatch):
    spec = schemes.load(ROE)
    guard = schemes._denominators(spec)
    guard["h"] = var("hL")
    monkeypatch.setattr(schemes, "_denominators", lambda _: guard)
    assert _statuses(spec) == NEITHER


def test_ambiguous_guard_index(monkeypatch):
    monkeypatch.setattr(defined, "as_written", lambda _: "collision")
    monkeypatch.setattr(schemes, "as_written", defined.as_written)
    assert _statuses(schemes.load(ROE)) == NEITHER


def test_audit_the_reader_trees(monkeypatch):
    spec = schemes.load(ROE)
    sys = systems.read(spec)
    sys["nf"][1] = E("add", (sys["nf"][1], parse("0*sqrt(-hL)")))
    monkeypatch.setattr(systems, "read", lambda _: sys)
    assert _statuses(spec) == NEITHER


def test_limits(monkeypatch, limit_1000):
    spec = schemes.load(ROE)
    nf = spec["scheme"]["numerical_flux"]
    original = nf[1]
    for term in ("1" + " " * 8192, "+".join(["hL"] * 120), "minmod(" * 5 + "mL" + ",mR)" * 5):
        nf[1] = f"{original} + 0*({term})"
        assert _statuses(spec) == NEITHER
    n = limits.MAX_PIECEWISE_DEPTH + 1
    nf[1] = original + " + " + "min(" * n + "mL" + ",mR)" * n
    for call in (systems.consistency, systems.conservation, schemes.check):
        with pytest.raises(limits.OutsideBounds, match="MAX_PIECEWISE_DEPTH"):
            call(spec)
    nf[1] = original + " + " + "+".join(["hL"] * 3000)
    for call in (systems.consistency, systems.conservation, schemes.check):
        with pytest.raises(limits.OutsideBounds, match="recursion"):
            call(spec)
    term = "hL + mL"
    for _ in range(10):
        term = f"({term})^2"
    nf[1] = f"{original} + 0*({term})"
    assert _statuses(spec) == (checks.UNKNOWN, checks.VERIFIED)
    nf[1] = original
    assert _statuses({**spec, "claims": {"data": "(" * 1200 + "1/mL" + ")" * 1200}}) == NEITHER
    monkeypatch.setattr(defined, "LIMIT", 1)
    assert systems.consistency(spec)["status"] == checks.UNKNOWN
