"""The narrowing polarity rule (physverify/schemes/narrowing.py) and its post-hoc effect on bench v2
(benchmark/outside_v2/posthoc.py, POSTHOC_NARROWING.md). The rule is opt-in: the frozen runs do not set it."""
import importlib.util
from pathlib import Path

import pytest

from physverify.claimkinds import KINDS
from physverify.schemes import narrowing as N

U, E = N.UNIVERSAL, N.EXISTENTIAL
SLOPE_U = [{"param": "slope", "quantifier": U}]
CFL_E = [{"param": "cfl", "quantifier": E}]


def test_universal_false_sentence_narrowed_to_a_true_instance_is_not_decided():
    # 'stable for every slope' (FALSE), narrowed to the central slope, where it holds
    assert N.sentence_verdict("VERIFIED", "central slope", SLOPE_U) == "NOT_REFUTED"


def test_universal_sentence_narrowed_to_a_failing_instance_is_refuted():
    assert N.sentence_verdict("REFUTED", "one slope", SLOPE_U) == "REFUTED"
    assert N.sentence_verdict("REFUTED_EMPIRICALLY", "one slope", SLOPE_U) == "REFUTED_EMPIRICALLY"


def test_existential_instance_verified_verifies_and_refuted_says_nothing():
    assert N.sentence_verdict("VERIFIED", "nu in (0, 1/4]", CFL_E) == "VERIFIED"
    assert N.sentence_verdict("REFUTED", "nu in (0, 1/4]", CFL_E) == "UNKNOWN"
    assert N.sentence_verdict("NOT_REFUTED", "nu in (0, 1/4]", CFL_E) == "NOT_REFUTED"   # empirical never verifies


def test_unrecorded_or_mixed_quantifier_is_unknown():
    assert N.sentence_verdict("VERIFIED", "f = u", None) == "UNKNOWN"
    assert N.sentence_verdict("REFUTED", "f = u", [{"param": "flux"}]) == "UNKNOWN"
    assert N.sentence_verdict("REFUTED", "two", SLOPE_U + CFL_E) == "UNKNOWN"


def test_not_narrowed_is_unchanged():
    for v in ("VERIFIED", "REFUTED", "UNKNOWN", "SPEC_ERROR", "INCONSISTENT"):
        assert N.sentence_verdict(v, None, None) == v
        assert N.sentence_verdict(v, "", SLOPE_U) == v


def test_negation_swaps_the_quantifier():
    # reading 'not (for every slope ...)' verified on one slope: an existential witness
    assert N.sentence_verdict("VERIFIED", "one slope", SLOPE_U, negated=True) == "VERIFIED"


def test_cfl_quantifier_from_the_registry():
    assert N.cfl_quantifier("stable_for_small_cfl") == E
    assert N.cfl_quantifier("von_neumann_stable_under_cfl") == U
    assert N.cfl_quantifier("positive_under_cfl") == U
    assert N.cfl_quantifier("conservative") is None
    # the registry text fixes it: existential kinds say 'there is nu0', universal ones 'all/every nu'
    assert KINDS["stable_for_small_cfl"]["quantifier"].startswith("there is nu0")
    cfl = [{"param": "cfl"}]
    assert N.sentence_verdict("VERIFIED", "nu0 = 1/4", cfl, ["stable_for_small_cfl"]) == "VERIFIED"
    assert N.sentence_verdict("VERIFIED", "nu in [0, 1/4]", cfl, ["von_neumann_stable_under_cfl"]) == "NOT_REFUTED"
    assert N.sentence_verdict("VERIFIED", "x", cfl, ["stable_for_small_cfl", "positive_under_cfl"]) == "UNKNOWN"


def test_for_reading_reads_the_reading_fields():
    r = {"narrowing": "c = 1", "narrowed": [{"param": "c", "quantifier": U}],
         "formalization": [{"claim": "consistent_order_p", "negated": False}, {"unformalized": "x"}]}
    assert N.for_reading(r, "VERIFIED") == "NOT_REFUTED"
    assert N.for_reading({**r, "narrowing": None}, "VERIFIED") == "VERIFIED"


# ---------------------------------------------------------------- bench v2, post-hoc

def _posthoc():
    p = Path(__file__).resolve().parent.parent / "benchmark/outside_v2/posthoc.py"
    s = importlib.util.spec_from_file_location("posthoc_v2", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def ph():
    return _posthoc()


def test_v2_p_row_under_the_rule(ph):
    out = ph.narrowing()["P"]
    assert out["before"]["match"] == 14 and out["before"]["wrong"] == 2
    moved = {(m["id"], m["field"]): m for m in out["moved"]}
    for f in ("alone", "with_hypotheses"):
        m = moved["barsukow_uzh_notes:13", f]
        assert (m["before"], m["annotated"], m["sentence_verdict"]) == ("WRONG", "GAP", ["NOT_REFUTED"])
    assert out["moves"] == {"MATCH -> GAP": 14, "WRONG -> GAP": 2}
    assert out["annotated"]["match"] == out["annotated"]["wrong"] == 0
    assert out["unrecorded"] == out["annotated"]          # every annotated narrowing is universal


def test_v2_frozen_scoring_is_unchanged_without_the_flag(ph):
    rows = ph._rows(False, False)
    assert ph.R.tally(rows)["match"] == 14 and all("instance_verdict" not in a for r in rows for a in r["readings"])


def test_posthoc_ssp_verdicts(ph):
    got = {(r["file"], r["name"][:24]): list(r["verdicts"].values())[0] for r in ph.ssp()}
    assert {k[0]: v for k, v in got.items() if not k[0].startswith("ketcheson")} == {
        "cockburn-01-ssp-class.json": "VERIFIED", "cockburn-06-printed-class.json": "REFUTED",
        "gp-04-ssprk33.json": "VERIFIED", "kt-09-family-s2.json": "VERIFIED", "kt-09-family-s3.json": "VERIFIED"}
    assert [v for k, v in got.items() if k[0].startswith("ketcheson")] == ["VERIFIED"] * 3
    assert ph.ssprk33_third_order()


# ---- exact witnesses for holes found by the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc).
# They test physverify/schemes/ssp.py and sit here because this is the cheapest file that runs those lines
# (the file the run's record names for them).

def _ssp_spec(flux, prop, cfl, method="forward_euler"):
    return {"name": "mutation witness", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": flux},
            "claims": {"ssp": {"method": method, "property": prop, "cfl": cfl}}}


def _tv(u):
    return sum(abs(u[i] - u[i - 1]) for i in range(len(u)))


def test_mutation_central_flux_with_forward_euler_is_refuted_below_cfl_one():
    """Central flux F = a (uL + uR)/2, a = 1, one forward-Euler step: v_i = u_i - (nu/2)(u_{i+1} - u_{i-1}), so
    the weight of u_{i+1} is R_1(nu) = -nu/2 < 0 for every nu > 0 (it is 0 only at nu = 0). Derived by hand at
    nu = 1/2 on the periodic state u = (0, 1, 1, 0): v = (-1/4, 3/4, 5/4, 1/4); TV(u) = 2 and
    TV(v) = 1 + 1/2 + 1 + 1/2 = 3 > 2, min v = -1/4 < 0 = min u, max v = 5/4 > 1 = max u. So for cfl = 1/2 the
    claims tvd, positivity and max_principle are all false: REFUTED by the linear check (R_1 < 0 on (0, 1/2],
    not only its value 0 at nu = 0) and by the search for a violating step. Upwind, with weights 1 - nu and nu,
    is the control: VERIFIED on [0, 1]."""
    from fractions import Fraction as F
    from physverify.schemes import ssp
    u, nu = [F(0), F(1), F(1), F(0)], F(1, 2)
    v = [u[i] - nu / 2 * (u[(i + 1) % 4] - u[i - 1]) for i in range(4)]
    assert v == [F(-1, 4), F(3, 4), F(5, 4), F(1, 4)] and (_tv(u), _tv(v)) == (2, 3)
    for prop in ("tvd", "positivity", "max_principle"):
        central = _ssp_spec("a*(uL + uR)/2", prop, "1/2")
        assert ssp.ssp_linear(central)["status"] == "REFUTED", prop
        assert ssp.ssp_violation(central)["status"] == "REFUTED", prop
        assert ssp.ssp_linear(_ssp_spec("a*uL", prop, "1"))["status"] == "VERIFIED", prop


def test_mutation_each_property_is_judged_by_its_own_violation():
    """On u = (0, 1, 0, 0) -> v = (1, 0, 1, 0): TV grows from 2 to 4 (derived: |0-0| + |1-0| + |0-1| + |0-0| = 2 and
    1 + 1 + 1 + 1 = 4), min v = 0 is not negative, and v stays in [0, 1]. So this pair breaks tvd and neither
    positivity nor the maximum principle. On u = (0, 1) -> v = (1/2, 1/2): TV falls, v is non-negative and inside
    [0, 1]: nothing is broken."""
    from fractions import Fraction as F
    from physverify.schemes import ssp
    u, v = [F(0), F(1), F(0), F(0)], [F(1), F(0), F(1), F(0)]
    assert (_tv(u), _tv(v)) == (2, 4)
    assert "TV grows from 2 to 4" in ssp._violates("tvd", u, v)
    assert ssp._violates("positivity", u, v) == "" and ssp._violates("max_principle", u, v) == ""
    assert all(ssp._violates(p, [F(0), F(1)], [F(1, 2), F(1, 2)]) == "" for p in ("tvd", "positivity", "max_principle"))


def test_mutation_failed_search_states_the_number_of_pairs_it_tried():
    """Upwind with forward Euler is TVD on [0, 1] (weights 1 - nu and nu, both >= 0), so the search for a
    violating step fails and says how many (state, nu) pairs it tried. Derived: the search steps every candidate
    state at the ten values nu = cfl * t/8 for t = 8, 4, 2, 1, 6, 7, 5, 3, then cfl/16 and cfl/32 (all distinct
    and positive for cfl = 1), so the count is 10 times the number of candidate states (the length of the
    candidate list, read here, not typed)."""
    from physverify.schemes import limiters, ssp
    r = ssp.ssp_violation(_ssp_spec("a*uL", "tvd", "1"))
    n = 10 * len(list(limiters._candidates()))
    assert r["status"] == "UNKNOWN" and r["detail"].startswith(f"no violation among {n} (state, nu) pairs")


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_ssp_violation_sees_a_maximum_exceeded_when_the_minimum_is_kept():
    """Pins behaviour (found by the mutation run, post hoc): the violation search for the maximum principle
    reports a step that exceeds max(u) while staying above min(u). Witness: forward Euler on upwind plus a
    bump B = 3/2 switched on only where the flux arguments (uLL, uL, uR, uRR) are exactly (0, 1, 2, 0)
    (Lagrange polynomials on the values -2..2 of the search's states), claimed up to nu = 1/4. Derived by
    hand at nu = 1/4 (the first nu tried) on u = [0, 0, 0, 0, 1, 2]: the upwind step gives
    [1/2, 0, 0, 0, 3/4, 7/4]; the bump sits at the interface between cells 4 and 5, so cell 4 loses
    nu*B = 3/8 and cell 5 gains 3/8: v = [1/2, 0, 0, 0, 3/8, 17/8]. Its range [0, 17/8] leaves [0, 2] at the
    top only. The states tried before it have no such interface, and upwind keeps the range there."""
    from physverify.schemes import ssp
    delta = lambda x, c: "*".join(f"({x} - ({k}))/({c - k})" for k in range(-2, 3) if k != c)
    bump = "*".join(f"({delta(x, c)})" for x, c in (("uLL", 0), ("uL", 1), ("uR", 2), ("uRR", 0)))
    spec = {"name": "upwind with a bump on one stencil pattern", "pde": {"flux": "a*u"}, "params": {"a": "1"},
            "scheme": {"numerical_flux": f"a*uL + 3/2*{bump}"},
            "claims": {"ssp": {"method": "forward_euler", "property": "max_principle", "cfl": "1/4"}}}
    r = ssp.ssp_violation(spec)
    assert r["status"] == "REFUTED"
    w = r["witness"]
    assert (w["periodic state u^n"], w["nu"]) == (["0", "0", "0", "0", "1", "2"], "1/4")
    assert w["u^{n+1}"] == ["1/2", "0", "0", "0", "3/8", "17/8"]
    assert "leaves [0, 2]: its range is [0, 17/8]" in r["detail"]
