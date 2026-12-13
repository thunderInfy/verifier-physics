"""A VERIFIED needs a non-empty domain (docs/FAULTS.md, the empty-set family, 2026-12-13 addition): before a
scheme check's VERIFIED is reported, `schemes.empty_domain` asks whether the restrictions on lam = dt/dx it rests
on (the claimed range of nu = a*lam, lam > 0 or lam != 0 where the row assumes it, a CFL bound that reads
|f'|*lam <= c for a constant f', and every denominator the spec writes) have a common point; if not, the row is
MALFORMED (ill-posed input), and so is every claim it decides. A domain of one point stays a domain."""

import json

import pytest

from physverify.schemes import check, empty_domain

LF = "(uL+uR)/2-(uR-uL)/(2*lam)"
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
