"""The exact rows for correct_shock_speed (Crandall-Majda; Helly + Lax-Wendroff for TVD schemes), the
Lax-Wendroff row for limit_is_weak_solution, and their preconditions (shockspeed.py). The empirical
shock study is left out here (it is slow on five-point stencils); these rows do not use it."""

from __future__ import annotations

import copy
from pathlib import Path

from physverify.schemes import checks, claims as C, limiters, load, shockspeed
from conftest import scheme_file

S = Path(__file__).resolve().parents[1] / "schemes"


def _exact(spec: dict) -> list[dict]:
    """The exact checks the three rows look at."""
    out = [checks.consistency(spec), checks.conservation(spec), shockspeed.flux_lipschitz(spec),
           shockspeed.shock_scope_monotone(spec), shockspeed.shock_scope_tvd(spec)]
    if "monotone_cfl" in spec["claims"]:
        out.append(checks.monotonicity(spec))
    if "tvd_cfl" in spec["claims"]:
        out.append(limiters.tvd_harten(spec))
    return out


def _verdict(name: str, results: list[dict]) -> dict:
    return C.judge([name], results)[0]


def _with_cases(spec: dict, *lams: str) -> dict:
    spec = copy.deepcopy(spec)
    spec["claims"]["shock_speed"] = {"x0": "1/4", "cases": [{"uL": "1", "uR": "0", "T": "1/2", "lam": l} for l in lams]}
    return spec


def test_row_a_lax_friedrichs_burgers_is_verified():
    spec = load(scheme_file("burgers-lax-friedrichs"))
    v = _verdict("correct_shock_speed", _exact(spec))
    assert v["verdict"] == C.VERIFIED and v["decided_by"] == ["monotonicity"]
    assert any("Crandall-Majda" in a and "Rankine-Hugoniot" in a for a in v["assumes"])


def test_row_a_needs_the_study_inside_the_certified_monotone_range():
    spec = load(scheme_file("burgers-lax-friedrichs"))
    spec["claims"]["shock_speed"]["cases"][0]["lam"] = "3/2"        # 3/2 * |f'(1)| > 1
    assert shockspeed.shock_scope_monotone(spec)["status"] == checks.NOT_APPLICABLE
    v = _verdict("correct_shock_speed", _exact(spec))
    assert v["verdict"] == C.UNKNOWN
    assert v["evidence"][0]["unmet"] == ["shock_scope_monotone: NOT_APPLICABLE"]
    # Rusanov is certified monotone only up to 1/3, and its study runs at 4/5
    rus = load(scheme_file("burgers-rusanov"))
    assert _verdict("correct_shock_speed", _exact(rus))["verdict"] == C.UNKNOWN


def test_row_a_needs_conservation():
    spec = load(scheme_file("broken-burgers-nonconservative"))
    v = _verdict("correct_shock_speed", _exact(spec))
    assert v["verdict"] == C.UNKNOWN and any(u.startswith("conservation") for u in v["evidence"][0]["unmet"])


def test_row_b_fires_on_minmod_inside_the_tvd_range():
    spec = _with_cases(load(S / "limiters" / "advection-minmod.json"), "1/2", "37/100")
    v = _verdict("correct_shock_speed", _exact(spec))
    assert v["verdict"] == C.VERIFIED and v["decided_by"] == ["tvd_harten"]
    note = " ".join(v["assumes"])
    for words in ("Subsequence only", "entropy-violating discontinuity", "nothing about uniqueness or entropy",
                  "Helly", "Lax-Wendroff"):
        assert words in note


def test_row_b_unknown_when_a_precondition_fails():
    base = _with_cases(load(S / "limiters" / "advection-minmod.json"), "1/2")
    out = _with_cases(base, "3/2")                                    # nu = 3/2 outside [0, 1]
    v = _verdict("correct_shock_speed", _exact(out))
    assert v["verdict"] == C.UNKNOWN and v["evidence"][0]["unmet"] == ["shock_scope_tvd: NOT_APPLICABLE"]
    none = copy.deepcopy(base)
    del none["claims"]["shock_speed"]                                 # no study dt/dx at all
    assert _verdict("correct_shock_speed", _exact(none))["verdict"] == C.UNKNOWN
    # the same exact results with conservation or the Lipschitz check not verified
    results = _exact(base)
    for drop in ("conservation", "consistency", "flux_lipschitz"):
        rs = [r if r["check"] != drop else {**r, "status": checks.UNKNOWN} for r in results]
        v = _verdict("correct_shock_speed", rs)
        assert v["verdict"] == C.UNKNOWN and v["evidence"][0]["unmet"] == [f"{drop}: UNKNOWN"]


def test_empirical_shock_study_alone_never_verifies():
    study = checks.result("shock_speed", "NOT_REFUTED", "shock speed")
    assert _verdict("correct_shock_speed", [study])["verdict"] == C.NOT_REFUTED
    assert _verdict("limit_is_weak_solution", [study])["verdict"] == C.UNKNOWN


def test_limit_is_weak_solution_row():
    lf = load(scheme_file("burgers-lax-friedrichs"))
    v = _verdict("limit_is_weak_solution", _exact(lf))
    assert v["verdict"] == C.VERIFIED and v["decided_by"] == ["conservation"]
    assert any("Lax-Wendroff theorem (1960)" in a for a in v["assumes"])
    for bad in ("broken-burgers-nonconservative", "broken-burgers-scaled-flux"):   # not conservative; inconsistent
        assert _verdict("limit_is_weak_solution", _exact(load(scheme_file(bad))))["verdict"] == C.UNKNOWN


def _entropy_rows(spec: dict) -> list[dict]:
    """The exact checks the monotonicity row of selects_entropy_solution reads (Crandall-Majda)."""
    return [checks.consistency(spec), checks.conservation(spec), shockspeed.flux_lipschitz(spec),
            checks.monotonicity(spec)]


def test_selects_entropy_solution_monotone_row_keeps_a_flux_in_the_fragment():
    spec = load(scheme_file("burgers-lax-friedrichs"))
    v = _verdict("selects_entropy_solution", _entropy_rows(spec))
    assert v["verdict"] == C.VERIFIED and v["decided_by"] == ["monotonicity"]
    assert "flux_lipschitz" in C.rests_on("selects_entropy_solution", v["decided_by"])
    assert any("Crandall-Majda" in a and "flux_lipschitz" in a for a in v["assumes"])


def test_selects_entropy_solution_monotone_row_needs_flux_lipschitz():
    """Lax-Friedrichs for Burgers plus uL*uR/uR - uL, which is 0 where it is defined: the exact checks see the same
    polynomial flux (consistent, conservative, monotone), but by form it divides by a state, outside the Lipschitz
    rules, so the Crandall-Majda row gives nothing and names the missing requirement."""
    spec = load(scheme_file("burgers-lax-friedrichs"))
    spec["scheme"] = {"numerical_flux": "(uL^2 + uR^2)/4 - (uR - uL)/(2*lam) + uL*uR/uR - uL"}
    rows = _entropy_rows(spec)
    assert {r["check"]: r["status"] for r in rows} == {"consistency": checks.VERIFIED, "conservation": checks.VERIFIED,
                                                       "flux_lipschitz": checks.UNKNOWN, "monotonicity": checks.VERIFIED}
    v = _verdict("selects_entropy_solution", rows)
    assert v["verdict"] == C.UNKNOWN
    assert [e["unmet"] for e in v["evidence"] if e["check"] == "monotonicity"] == [["flux_lipschitz: UNKNOWN"]]
    # an exp in the flux is outside the rules as well
    assert _lip("(uL^2 + uR^2)/4 - (uR - uL)/(2*lam) + (uR - uL)^2*exp(uL)") == checks.UNKNOWN


def _lip(flux: str, update: bool = False) -> str:
    spec = {"pde": {"flux": "u^2/2"}, "scheme": {("update" if update else "numerical_flux"): flux}}
    return shockspeed.flux_lipschitz(spec)["status"]


def test_flux_lipschitz_by_form():
    for ok in ("(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)", "max(uL, 0)^2/2 + min(uR, 0)^2/2",
               "uL + (1 - lam)/2*minmod(uR - uL, uL - uLL)", "abs(uL - uR)^3", "uL/2"):
        assert _lip(ok) == checks.VERIFIED, ok
    for bad in ("sqrt(uL^2 + uR^2)", "sqrt(uL)", "uL/uR", "(uL^2 - uR^2)/(uL - uR)", "uL^(1/2)", "sin(uL)",
                "uL^(-1)", "uL/(lam - lam)"):
        assert _lip(bad) == checks.UNKNOWN, bad
    assert _lip("u0 - lam*(u0^2 - um1^2)/2", update=True) == checks.VERIFIED
    assert _lip("u0 - lam*u0*(u0 - um2)", update=True) == checks.UNKNOWN          # five-point update, no flux


def test_mutation_sign_cell_search_gives_up_only_past_its_limit(monkeypatch):
    """Exact witness for a hole of the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc); a
    function-level test of harten._cells with the limit lowered, because a flux that explores exactly the real
    limit of 4000 cells takes minutes. It sits here because this is the cheapest file that runs that line.
    The search gives up when MORE than limiters.MAX_CELLS sign cells have been explored (internal nodes of the
    split tree included). Derived: |uR - uL| + |uL - uLL| splits on the sign of uR - uL, then on the sign of
    uL - uLL: 1 + 2 + 4 = 7 nodes explored, 4 cells kept, none pruned (the four sign patterns are all
    full-dimensional). With the limit at 7 the search finishes; at 6 it gives up. An expression without a
    split explores 1 node and finishes with the limit at 1."""
    from physverify.expr import parse
    from physverify.schemes import harten
    G = parse("abs(uR - uL) + abs(uL - uLL)")
    monkeypatch.setattr(limiters, "MAX_CELLS", 7)
    cells, explored, pruned = harten._cells(G)
    assert (len(cells), explored, pruned) == (4, 7, 0)
    monkeypatch.setattr(limiters, "MAX_CELLS", 6)
    try:
        harten._cells(G)
        raise AssertionError("7 cells explored with the limit at 6")
    except limiters.TooMany as ex:
        assert "more than 6 sign cells" in str(ex)
    monkeypatch.setattr(limiters, "MAX_CELLS", 1)
    assert harten._cells(parse("uL"))[1:] == (1, 0)


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def _f2_sweby(slope):
    return {"name": "t", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + a/2*(1 - a*lam)*({slope})"}, "claims": {"tvd_cfl": ["0", "1"]}}


def test_mutation_flux_dividing_by_the_root_of_one_over_zero_is_not_verified():
    """The slope 3 minmod(q, p) / sqrt(((uL - uL)^(-1))^2) divides by |1/0|: the flux is defined at no state, so
    no verdict about it can be VERIFIED (derived). The Harten form answers UNKNOWN.

    When this test was written the inner (uL - uL)^(-1) was let through as 1/0 with a zero denominator, and the
    square-root branch rejected it by the sign of that denominator: 'a denominator vanishes identically on a sign
    cell'. A reading that takes the sign of the zero polynomial as -1 turned 1/(1/0) into 0 there and verified the
    upwind flux instead. Since then harten._rational rejects the negative power of zero itself ('division by 0'),
    so this flux no longer reaches the sign, and no denominator is the zero polynomial any more. The sign of the
    zero polynomial is therefore pinned directly as well: 0, the value the square-root branch relies on."""
    from fractions import Fraction

    from physverify.schemes import checks, harten, limiters
    slope = "3*minmod(uR - uL, uL - uLL)/sqrt(((uL - uL)^(-1))^2)"
    r = limiters.tvd_harten(_f2_sweby(slope))
    assert r["status"] == checks.UNKNOWN and "division by 0" in r["detail"]
    assert harten._sign({}, {}) == 0 and (harten._sign({(): Fraction(2)}, {}), harten._sign({(): Fraction(-2)}, {})) == (1, -1)


def test_mutation_interface_cell_counts_are_the_true_counts():
    """F = uL has no absolute value: one cell is explored and kept, none pruned. F = uL + |uR - uL| has one sign
    split whose two half-planes are both full-dimensional: the root and two children are explored (3), two cells
    kept, none pruned. Counted by hand."""
    from fractions import Fraction
    from physverify.expr import parse
    from physverify.schemes import harten
    pruned = "pruned (lower-dimensional, certified)"
    assert harten.interface_cells(parse("uL"), Fraction(1))[1] == {"retained": 1, "explored": 1, pruned: 0}
    assert harten.interface_cells(parse("uL + abs(uR - uL)"), Fraction(1))[1] == {"retained": 2, "explored": 3, pruned: 0}
