"""A VERIFIED needs a non-empty domain (docs/FAULTS.md, the empty-set family, 2026-12-13 addition): before a
scheme check's VERIFIED is reported, `schemes.empty_domain` asks whether the restrictions on lam = dt/dx it rests
on (the claimed range of nu = a*lam, lam > 0 or lam != 0 where the row assumes it, a CFL bound that reads
|f'|*lam <= c for a constant f', and every denominator the spec writes) have a common point; if not, the row is
MALFORMED (ill-posed input), and so is every claim it decides. A domain of one point stays a domain."""

import hashlib
import json
from pathlib import Path

import pytest

import physverify.schemes as S
from physverify.schemes import checks
from physverify.schemes import check, empty_domain

LF = "(uL+uR)/2-(uR-uL)/(2*lam)"
ROOT = Path(__file__).resolve().parents[1]
RUSANOV_BURGERS = "(uL^2/2+uR^2/2)/2 - max(abs(uL),abs(uR))*(uR-uL)/2"


def spec(flux, nf, kind, claims):
    return {"name": "t", "pde": {"flux": flux}, "scheme": {"numerical_flux": nf}, "named_claims": [kind],
            "claims": claims}


def verdict(s):
    out = check(json.loads(json.dumps(s)))
    return out["claims"][0], {r["check"]: r for r in out["checks"]}


# the two inputs of the external review of 2026-12-12 (finding 1)
AUDIT = [
    pytest.param(spec("u", LF, "positive_under_cfl", {"positive_cfl": ["0", "0"]}), "positivity",
                 ["nu = a*lam in [0, 0] (claims.positive_cfl)", "2 * lam != 0"], id="LF positivity on [0, 0]"),
    pytest.param(spec("u", "0", "monotone_under_cfl", {"monotone_cfl": "0"}), "monotonicity",
                 ["lam = dt/dx > 0", "lam*|f'(u)| <= 0 (f' = 1 at every state)"], id="zero flux, monotone_cfl 0"),
]


@pytest.mark.parametrize("s, row, named", AUDIT)
def test_a_verified_over_an_empty_domain_is_malformed(s, row, named):
    v, rows = verdict(s)
    assert v["verdict"] == "MALFORMED" and "ill-posed: empty domain" in v["detail"], v
    assert rows[row]["status"] == "MALFORMED"
    assert all(any(n in w for w in rows[row]["witness"]["empty domain"]) for n in named), rows[row]["witness"]


@pytest.mark.parametrize("s", [
    pytest.param(spec("u", LF, "von_neumann_stable_under_cfl", {"von_neumann_cfl": ["0", "0"]}), id="von Neumann"),
    pytest.param(spec("u", LF, "tvd_under_cfl", {"tvd_cfl": ["0", "0"]}), id="TVD"),
    pytest.param(spec("-u", LF, "positive_under_cfl", {"positive_cfl": ["0", "0"]}), id="a < 0"),
])
def test_the_other_ranges_of_nu_with_a_denominator_in_lam(s):
    v, _ = verdict(s)
    assert v["verdict"] == "MALFORMED" and "empty domain" in v["detail"], v


def test_the_minmod_carrier_of_the_empty_set_sweep_at_bound_zero():
    """The five-point row assumes lam > 0 and |nu| <= c; at c = 0 with a = 1 no lam meets both (the three answers
    of tests/test_empty_set_sweep.py::EMPTY_DOMAIN_SINCE_1213)."""
    import test_empty_set_sweep as T

    key = ("monotone_under_cfl", "claims.monotone_cfl", "zero", T.MINMOD)
    v, rows = verdict(T.SPEC[key])
    assert v["verdict"] == "MALFORMED" and rows["monotonicity"]["witness"]["empty domain"] == [
        "lam = dt/dx > 0", "nu = a*lam with |nu| <= 0"], rows["monotonicity"]


@pytest.mark.parametrize("s", [
    pytest.param(spec("u", "uL", "positive_under_cfl", {"positive_cfl": ["0", "0"]}), id="upwind on [0, 0]: lam = 0"),
    pytest.param(spec("u^2/2", RUSANOV_BURGERS, "monotone_under_cfl", {"monotone_cfl": "0"}),
                 id="Burgers Rusanov, c = 0: u = 0"),
    pytest.param(spec("u", LF, "positive_under_cfl", {"positive_cfl": ["1", "1"]}), id="LF on [1, 1]: lam = 1"),
])
def test_a_domain_of_one_point_keeps_its_verdict(s):
    v, rows = verdict(s)
    assert v["verdict"] == "VERIFIED", v
    assert not any("empty domain" in r["detail"] for r in rows.values())


@pytest.mark.parametrize("s", [
    pytest.param(spec("u", LF, "positive_under_cfl", {"positive_cfl": ["0", "1"]}), id="LF positivity"),
    pytest.param(spec("u", LF, "monotone_under_cfl", {"monotone_cfl": "1"}), id="LF monotone"),
    pytest.param(spec("u^2/2", RUSANOV_BURGERS, "monotone_under_cfl", {"monotone_cfl": "1/3"}), id="Rusanov monotone"),
])
def test_a_normal_spec_is_unchanged(s):
    v, rows = verdict(s)
    assert v["verdict"] == "VERIFIED", v
    assert all(empty_domain(s, r) is None for r in rows.values())


# The nu-range gap (docs/FAULTS.md, 2026-12-13): a range of nu = a*lam needs a constant speed a to bound lam.
SSP0 = {"method": "ssprk33", "property": "tvd", "cfl": "0"}


def test_ssp_at_cfl_zero_is_dt_zero_whatever_the_flux():
    """ssp with cfl = 0 is VERIFIED as "dt = 0 and every stage is u^n" before the flux is read; its domain is
    lam in [0, 0], read exactly with no speed a. Rusanov-Burgers writes no denominator in lam: {0} is a domain."""
    s = spec("u^2/2", RUSANOV_BURGERS, "ssp_preserves", {"ssp": SSP0})
    v, rows = verdict(s)
    assert v["verdict"] == "VERIFIED", v
    assert rows["ssp"]["status"] == "VERIFIED" and "cfl = 0" in rows["ssp"]["detail"]
    assert not any("constant speed" in json.dumps(r) or "not decided" in r["detail"] for r in rows.values())
    bounds, nonzero, undecided = S._lam_restrictions(s, rows["ssp"])
    assert undecided == [] and bounds == [("lam in [0, 0] (claims.ssp.cfl = 0: dt = 0)", 0, False, 0, False)]
    assert empty_domain(s, rows["ssp"]) is None


def test_ssp_at_cfl_zero_is_the_same_bound_for_a_linear_flux():
    """With a constant speed (upwind on 2*u) the bound is the one nu = a*lam in [0, 0] gave before: lam in [0, 0]."""
    s = spec("2*u", "2*uL", "ssp_preserves", {"ssp": SSP0})
    v, rows = verdict(s)
    assert v["verdict"] == "VERIFIED", v
    assert S._lam_restrictions(s, rows["ssp"])[0] == [("lam in [0, 0] (claims.ssp.cfl = 0: dt = 0)", 0, False, 0,
                                                       False)]


def _verified(check, assumptions=()):
    return {"check": check, "status": "VERIFIED", "guarantee": "exact", "claim": "c", "detail": "found",
            "witness": {}, "assumptions": list(assumptions)}


@pytest.mark.parametrize("row, claims_, reason", [
    pytest.param(_verified("positivity"), {"positive_cfl": ["0", "1"]}, S.NO_SPEED, id="nu range, Burgers"),
    pytest.param(_verified("ssp"), {"ssp": {**SSP0, "cfl": "1/2"}}, S.NO_SPEED, id="ssp cfl 1/2, Burgers"),
    pytest.param(_verified("monotonicity", ["every state u in the stencil has lam*|f'(u)| <= 1"]), {}, S.NOT_AFFINE,
                 id="state CFL, f' = u^2 not affine"),
])
def test_an_undecided_restriction_makes_the_verified_unknown(row, claims_, reason):
    """The guards: no check reaches them today (each refuses such a flux before VERIFIED), so the rows are built
    by hand. A range of nu with no constant speed a, or a state bound with f' not affine, bounds no lam that is
    read here: the row is UNKNOWN with the reason, never VERIFIED with a note."""
    flux = "u^3/3" if reason == S.NOT_AFFINE else "u^2/2"
    s = spec(flux, RUSANOV_BURGERS, "positive_under_cfl", claims_)
    out = empty_domain(s, row)
    assert out["status"] == "UNKNOWN" and reason in out["detail"] and "found" in out["detail"], out
    assert out["witness"]["domain not decided"] and all(reason in w for w in out["witness"]["domain not decided"])
    assert S._nonempty(s, [row]) == [out]


def test_an_empty_domain_beside_an_undecided_one_is_still_malformed():
    """A further restriction only removes points: lam > 0 with lam in [0, 0] is empty, undecided or not."""
    s = spec("u^2/2", RUSANOV_BURGERS, "ssp_preserves", {"ssp": SSP0})
    row = _verified("ssp", ["lam = dt/dx > 0", "every state u in the stencil has lam*|f'(u)| <= 1"])
    s["pde"]["flux"] = "u^3/3"
    out = empty_domain(s, row)
    assert out["status"] == "MALFORMED" and "empty domain" in out["detail"]
    assert out["witness"]["also asked, not decided exactly"]


# claims.entropy_stability: an entropy pair is (eta, q), both or neither (docs/spec-format.md 3.3)
@pytest.mark.parametrize("given, missing", [({"eta": "u^2/2"}, "q"), ({"q": "u^3/3"}, "eta")])
def test_half_an_entropy_pair_is_malformed_and_names_the_missing_key(given, missing):
    s = spec("u^2/2", RUSANOV_BURGERS, "entropy_stable_tadmor", {"entropy_stability": given})
    v, rows = verdict(s)
    row = rows["entropy_stability"]
    assert v["verdict"] == "MALFORMED" and row["status"] == "MALFORMED", v
    assert f"the missing key is '{missing}'" in row["detail"] and row["witness"]["missing key"] == missing
    assert f"'{missing}'" in v["detail"]
    # decided in schemes._half_entropy_pair (checks.py is pinned): the row's claim is the check's own text
    for cfl in (None, "1/2"):
        claimed = {"cfl": cfl} if cfl else {}
        whole = checks.entropy_stability({**s, "claims": {"entropy_stability": claimed}})
        half = S._half_entropy_pair({**s, "claims": {"entropy_stability": {**given, **claimed}}})
        assert half["claim"] == whole["claim"] and half["status"] == "MALFORMED"
    assert hashlib.sha256((ROOT / "physverify/schemes/checks.py").read_bytes()).hexdigest() == \
        "22f61f4d252fbce891f674c04a189742d7726ce1927c390a9d672c543d9d39d8"


def test_the_two_chen_shu_readings_get_a_verdict():
    """The two specs of the second outside set that give eta without q raised KeyError: 'q' (their readings are
    stored as SPEC_ERROR, and are not rewritten): now MALFORMED, naming q."""
    from pathlib import Path

    specs = json.loads((Path(__file__).resolve().parents[1] / "benchmark/outside_v2/readings.json").read_text())["specs"]
    names = sorted(k for k in specs if k.startswith("chen-shu-"))
    assert names == ["chen-shu-godunov-burgers.json", "chen-shu-hll-rusanov-burgers.json"]
    for k in names:
        v, rows = verdict(specs[k])
        assert v["verdict"] == "MALFORMED" and rows["entropy_stability"]["witness"]["missing key"] == "q", (k, v)
