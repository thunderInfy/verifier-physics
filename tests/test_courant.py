"""claims.courant_speed (physverify/schemes/courant.py): TVD under a bound on the state-dependent Courant number.

- every broken efix-off spec is REFUTED by an exactly replayed frozen witness (its state, nu, lam, speeds and both
  total variations pinned here);
- the minmod [0, 7/8] and MC [0, 3/4] claims are never VERIFIED by a sample or a search: without
  lean/PhysVerify/BurgersOrder2.lean they read UNKNOWN "awaits burgers_coeff_bounds (Lean)", and the Lean route
  needs the pinned flux, a range inside the theorem's, a file declaring the theorems with no sorry AND the measured
  Lean store's registry holding every cited name accepted (physverify/schemes/lean_cite.py; the stores here are
  fake ones, conftest.fake_lean_store; tests/test_lean_cite.py has the rest);
- the efix-on phi = 1 twin declares the key too and is REFUTED the same way (its name, fixed by the team, does not
  name the witness, so it is pinned by its own test);
- specs without the key are untouched (the hand-over in limiters.py needs the key)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import courant, limiters

from conftest import accepted, fake_lean_store

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "specs" / "wave-propagation"


def load(name: str) -> dict:
    return json.loads((D / f"{name}.json").read_text())


def rows(spec: dict) -> dict:
    return {r["check"]: r for r in schemes.check(spec)["checks"]}


def verdicts(spec: dict) -> dict:
    return {c["claim"]: c["verdict"] for c in schemes.check(spec)["claims"]}


# name -> (state, nu, lam, max |s|, TV before, TV after)
WITNESS = {
    "broken-burgers-wave-propagation-minmod-roe-cfl-1": (["0", "0", "-1", "-2"], "1", "2/3", "3/2", "4", "38/9"),
    "broken-burgers-wave-propagation-minmod-roe-cfl-9-10":
        (["-1/2", "-1/2", "-3/2", "-2"], "9/10", "18/35", "7/4", "3", "7411/2450"),
    "broken-burgers-wave-propagation-mc-roe-cfl-1": (["0", "0", "-1", "-2"], "1", "2/3", "3/2", "4", "38/9"),
    "broken-burgers-wave-propagation-mc-roe-cfl-4-5": (["0", "0", "-3/2", "-2"], "4/5", "16/35", "7/4", "4", "4931/1225"),
    "broken-burgers-wave-propagation-unlimited-roe-tvd": (["2", "0", "-2"], "1/2", "1/2", "1", "8", "9"),
}


@pytest.mark.parametrize("name", list(WITNESS))
def test_broken_spec_refuted_by_its_frozen_witness(name):
    spec = load(name)
    r = rows(spec)["tv_increase"]
    assert r["status"] == "REFUTED", r["detail"]
    w = r["witness"]
    u, nu, lam, m, tv0, tv1 = WITNESS[name]
    assert (w["periodic state u^n"], w["nu"], w["lam"], w["max_j |s_j|"], w["TV(u^n)"], w["TV(u^{n+1})"]) == \
        (u, nu, lam, m, tv0, tv1)
    assert w["source"].startswith(courant.SUPPLIED)
    assert len(w["interface speeds s_j = s(u_j, u_{j+1})"]) == len(u)
    # the spec names its witness
    assert f"u = ({', '.join(u)})" in spec["name"] and tv1 in spec["name"]
    assert verdicts(spec)["tvd_under_cfl"] == "REFUTED"


@pytest.mark.parametrize("name,limiter", [("burgers-wave-propagation-minmod-roe", "minmod"),
                                          ("burgers-wave-propagation-mc-roe", "mc")])
def test_roe_specs_are_the_pinned_fluxes(name, limiter):
    spec = load(name)
    assert courant._pinned_limiter(spec) == limiter
    assert spec["claims"]["tvd_cfl"] == ["0", str(courant.THEOREMS[limiter][1])]


@pytest.mark.parametrize("name", ["burgers-wave-propagation-minmod-roe", "burgers-wave-propagation-mc-roe"])
def test_no_verified_without_lean(name, monkeypatch, tmp_path):
    monkeypatch.setattr(courant, "LEAN_FILE", tmp_path / "BurgersOrder2.lean")
    spec = load(name)
    r = rows(spec)
    assert r["tvd_harten"]["status"] == "UNKNOWN"
    assert r["tvd_harten"]["detail"].startswith(courant.AWAITS)
    assert "does not exist" in r["tvd_harten"]["detail"]
    assert r["tv_increase"]["status"] == "UNKNOWN"
    assert verdicts(spec)["tvd_under_cfl"] == "UNKNOWN"


def fake_lean(tmp_path, names, extra=""):
    p = tmp_path / "BurgersOrder2.lean"
    p.write_text("".join(f"theorem {x} : True := trivial\n" for x in names) + extra)
    return p


ALL = (*courant.SUPPORT, "tvd_burgers_minmod", "tvd_burgers_mc")
assert set(ALL) == set(courant.CITED)


@pytest.mark.parametrize("name,theorem", [("burgers-wave-propagation-minmod-roe", "tvd_burgers_minmod"),
                                          ("burgers-wave-propagation-mc-roe", "tvd_burgers_mc")])
def test_lean_route(name, theorem, monkeypatch, tmp_path):
    spec = load(name)
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    store = fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    r = rows(spec)["tvd_harten"]
    assert r["status"] == "VERIFIED" and r["witness"]["lean theorem"] == theorem
    assert r["witness"]["measured store"] == store.name
    assert verdicts(spec)["tvd_under_cfl"] == "VERIFIED"           # empty_domain does not demote it
    # a missing theorem, a missing lemma, or a sorry anywhere: UNKNOWN
    for names, extra in (([x for x in ALL if x != theorem], ""), ([x for x in ALL if x != "burgers_coeff_bounds"], ""),
                         (ALL, "-- sorry\n")):
        monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, names, extra))
        assert rows(spec)["tvd_harten"]["status"] == "UNKNOWN"
    # a range beyond the theorem's, or another flux: UNKNOWN even with the file in place
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    wide = copy.deepcopy(spec)
    wide["claims"]["tvd_cfl"] = ["0", "1"]
    assert rows(wide)["tvd_harten"]["status"] == "UNKNOWN"
    other = copy.deepcopy(spec)
    other["scheme"]["numerical_flux"] += " + 0*uLL + (uR - uL)/1000"
    assert rows(other)["tvd_harten"]["status"] == "UNKNOWN"


@pytest.mark.parametrize("name,theorem", [("burgers-wave-propagation-minmod-roe", "tvd_burgers_minmod"),
                                          ("burgers-wave-propagation-mc-roe", "tvd_burgers_mc")])
def test_file_alone_never_verifies(name, theorem, monkeypatch, tmp_path):
    """The file declares every name with no sorry, but the store's registry citations miss the theorem, hold a
    lemma rejected or an error, rest on sorryAx, or are not there at all: UNKNOWN, naming the store."""
    spec = load(name)
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    full = accepted(*ALL)
    for citations in (None, {k: v for k, v in full.items() if k != theorem},
                      {**full, "burgers_coeff_bounds": {**full["burgers_coeff_bounds"], "status": "rejected"}},
                      {**full, theorem: {**full[theorem], "status": "error"}},
                      {**full, theorem: {**full[theorem], "axioms": [*full[theorem]["axioms"], "sorryAx"]}}):
        store = fake_lean_store(monkeypatch, tmp_path, citations)
        r = rows(spec)["tvd_harten"]
        assert r["status"] == "UNKNOWN" and r["detail"].startswith(courant.AWAITS), citations
        assert store.name in r["detail"], r["detail"]
        assert verdicts(spec)["tvd_under_cfl"] == "UNKNOWN"


def test_broken_specs_never_verified_with_lean(monkeypatch, tmp_path):
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    for name in WITNESS:
        spec = load(name)
        assert rows(spec)["tvd_harten"]["status"] == "UNKNOWN", name
        assert verdicts(spec)["tvd_under_cfl"] == "REFUTED", name


def test_empty_range_is_malformed_not_verified(monkeypatch, tmp_path):
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    spec = load("burgers-wave-propagation-minmod-roe")
    spec["claims"]["tvd_cfl"] = ["0", "-1"]
    assert verdicts(spec)["tvd_under_cfl"] == "MALFORMED"


def test_bad_speed_expression_is_unknown():
    spec = load("burgers-wave-propagation-minmod-roe")
    spec["claims"]["courant_speed"] = "(uLL + uR)/2"
    r = rows(spec)
    assert r["tvd_harten"]["status"] == "UNKNOWN" and r["tv_increase"]["status"] == "UNKNOWN"


def test_efix_on_twin_refuted_by_its_frozen_witness():
    """The efix-on phi = 1 twin (transonic fix, Godunov's flux) bounds the Courant number too; derive.py's phi = 1
    state (1, 0, 0) at Courant 1/20 raises its TV (the state has no transonic rarefaction, uL < 0 < uR)."""
    spec = load("broken-burgers-wave-propagation-unlimited-tvd")
    assert spec["claims"]["courant_speed"] == "(uL + uR)/2" and spec["claims"]["tvd_cfl"] == ["0", "1"]
    r = rows(spec)["tv_increase"]
    assert r["status"] == "REFUTED", r["detail"]
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"], w["lam"], w["max_j |s_j|"], w["TV(u^n)"], w["TV(u^{n+1})"]) == \
        (["1", "0", "0"], "1/20", "1/10", "1/2", "2", "817/400")
    assert w["source"].startswith(courant.SUPPLIED)
    assert verdicts(spec)["tvd_under_cfl"] == "REFUTED"


def test_without_the_key_nothing_hands_over(monkeypatch):
    """The efix-on twin with its courant_speed removed: courant.py is never called, and its row stays UNKNOWN."""
    def boom(*a, **k):
        raise AssertionError("courant.py called for a spec without claims.courant_speed")
    monkeypatch.setattr(courant, "tv_increase", boom)
    monkeypatch.setattr(courant, "tvd_harten", boom)
    spec = load("broken-burgers-wave-propagation-unlimited-tvd")
    del spec["claims"]["courant_speed"]
    assert verdicts(spec)["tvd_under_cfl"] == "UNKNOWN"
    assert limiters.tvd_harten(spec)["status"] != "VERIFIED"
    assert limiters.tv_increase(spec)["status"] != "REFUTED"


def test_seeds_are_the_frozen_states():
    """The supplied states: derive.py's phi = 1 states and SCOPE.md's TV-table rows (Courant 1, 9/10, 4/5)."""
    got = {(tuple(u), nu) for u, nu, _ in courant.SEEDS}
    assert got == {(("2", "0", "-2"), "1/2"), (("1", "0", "0"), "1/20"), (("0", "0", "-1", "-2"), "1"),
                   (("0", "0", "-3/2", "-2"), "1"), (("-1/2", "-1/2", "-3/2", "-2"), "9/10"),
                   (("0", "0", "-3/2", "-2"), "4/5")}
