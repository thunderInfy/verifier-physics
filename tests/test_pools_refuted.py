"""physverify/pools/refuted.py on hand-written rows and check reports: the operators' outputs, their skips, the
mutant key and the dedup rule; then the committed pool file (a subset regenerated, the rest pinned by sha256)."""
import hashlib
import json
from pathlib import Path

import pytest

from physverify import expr as X
from physverify.pools import refuted as R
from physverify.schemes import poly as P

F_BURGERS = {"flux": "u^2/2"}
LF = "(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)"
EO = "((uL + sqrt(uL^2))/2)^2/2 + ((uR - sqrt(uR^2))/2)^2/2"
RUS = "(uL^2 + uR^2)/4 - (sqrt(uL^2) + sqrt(uR^2) + sqrt((sqrt(uL^2) - sqrt(uR^2))^2))/4*(uR - uL)"
ROE_FIX = "(uL^2 + uR^2)/4 - (sqrt(((uL + uR)/2)^2) + delta*(uR - uL))*(uR - uL)/2"
MAXF = "(uL^2/2 + uR^2/2 + sqrt((uL^2/2 - uR^2/2)^2))/2"


def row(flux, claims=None, named=("consistent", "monotone_under_cfl"), params=None):
    r = {"name": "hand", "pde": dict(F_BURGERS), "scheme": {"numerical_flux": flux},
         "claims": dict(claims or {}), "named_claims": list(named)}
    if params:
        r["params"] = dict(params)
    return r


def same(text_a, text_b):
    return P.from_expr(X.parse(text_a)) == P.from_expr(X.parse(text_b))


def out(op, r):
    return R.OPERATORS[[o.name for o in R.OPERATORS].index(op)].apply(r)["scheme"]


# ---------------------------------------------------------------- the printer

@pytest.mark.parametrize("src, printed", [
    ("((uL))*(uR)", "uL*uR"),
    ("a - (b - c)", "a - (b - c)"),
    ("a/(b*c)", "a/(b*c)"),
    ("-(a + b)", "-(a + b)"),
    ("-x^2", "-x^2"),
    ("(-x)^2", "(-x)^2"),
    ("(a + b)^2/2", "(a + b)^2/2"),
    ("a + -b", "a - b"),
])
def test_text_has_the_fewest_parentheses_and_reads_back(src, printed):
    assert R.text(X.parse(src)) == printed


def test_lin_writes_coefficients():
    a, b = X.var("a"), X.var("b")
    assert R.text(R._lin([(1, a), (-1, b)])) == "a - b"
    assert R.text(R._lin([(R.SCALE, a), (-1, b)])) == "101/100*a - b"
    assert R.text(R._lin([(1, a), (R.Fraction(-1, 2), b)])) == "a - b/2"
    assert R.text(R._lin([(0, a), (-2, b)])) == "-(2*b)"
    assert R.text(R._lin([])) == "0"


# ---------------------------------------------------------------- the split and the operators

def test_split_uses_the_written_parts_when_the_flux_is_central_minus_dissipation():
    A, D, written = R.split(row(LF), X.parse(LF))
    assert written and R.text(A) == "(uL^2 + uR^2)/4" and R.text(D) == "(uR - uL)/(2*lam)"
    A, D, written = R.split(row(EO), X.parse(EO))
    assert not written and same(R.text(A), "(uL^2 + uR^2)/4") and same(R.text(D), f"(uL^2 + uR^2)/4 - ({EO})")


def test_scale_add_flip_halve_swap_on_lax_friedrichs():
    r = row(LF)
    assert out("scale_physical", r)["numerical_flux"] == "101/100*((uL^2 + uR^2)/4) - (uR - uL)/(2*lam)"
    assert out("add_constant", r)["numerical_flux"] == f"{LF} + 1/100"
    assert same(out("flip_dissipation", r)["numerical_flux"], "(uL^2 + uR^2)/4 + (uR - uL)/(2*lam)")
    assert same(out("halve_dissipation", r)["numerical_flux"], "(uL^2 + uR^2)/4 - (uR - uL)/(4*lam)")
    assert same(out("swap_lr", r)["numerical_flux"], "(uL^2 + uR^2)/4 - (uL - uR)/(2*lam)")


def test_operators_on_an_unwritten_split_are_the_same_function():
    """EO is not written A - D: the operators recompose from F and the central part, as functions."""
    r, C = row(EO), "(uL^2 + uR^2)/4"
    assert same(out("scale_physical", r)["numerical_flux"], f"({EO}) + 1/100*{C}")
    assert same(out("flip_dissipation", r)["numerical_flux"], f"2*{C} - ({EO})")
    assert same(out("halve_dissipation", r)["numerical_flux"], f"({EO})/2 + {C}/2")
    assert same(out("drop_half", r)["numerical_flux"], f"({EO}) + {C}")


def test_central_flux_has_no_dissipation_to_flip():
    for op in ("flip_dissipation", "halve_dissipation"):
        with pytest.raises(R.Skip, match="no dissipation"):
            out(op, row("(uL^2 + uR^2)/4"))


def test_widen_cfl():
    r = row(LF, claims={"monotone_cfl": "1/3"})
    new = R.widen_cfl(r)
    assert new["claims"]["monotone_cfl"] == "2/3" and new["scheme"] == r["scheme"] and r["claims"]["monotone_cfl"] == "1/3"
    with pytest.raises(R.Skip, match="not a named claim"):
        R.widen_cfl(row(LF, claims={"monotone_cfl": "1"}, named=("consistent",)))
    with pytest.raises(R.Skip, match="no monotone_cfl"):
        R.widen_cfl(row(LF))
    with pytest.raises(R.Skip, match="not an exact number"):
        R.widen_cfl(row(LF, claims={"monotone_cfl": 0.5}))


def test_remove_entropy_fix():
    r = row(ROE_FIX, params={"delta": "1/2"})
    new = R.remove_entropy_fix(r)
    assert "params" not in new and "params" in r
    assert same(new["scheme"]["numerical_flux"], "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2")
    with pytest.raises(R.Skip, match="no parameters"):
        R.remove_entropy_fix(row(LF))
    with pytest.raises(R.Skip, match="need exactly one"):
        R.remove_entropy_fix(row("uL*delta + uR*delta", params={"delta": "1"}))


def test_nonconservative_update():
    new = R.nonconservative(row("uL^2/2"))
    assert set(new["scheme"]) == {"update"}
    assert same(new["scheme"]["update"], "u0 - lam*(u0^2/2 - u0^2/2)")
    new = R.nonconservative(row(LF))
    assert same(new["scheme"]["update"],
                "u0 - lam*((u0^2 + up1^2)/4 - (up1 - u0)/(2*lam) - ((u0^2 + um1^2)/4 - (um1 - u0)/(2*lam)))")


def test_abs_to_signed():
    roe = "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"
    assert same(out("abs_to_signed", row(roe))["numerical_flux"], "(uL^2 + uR^2)/4 - (uL + uR)/2*(uR - uL)/2")
    assert same(out("abs_to_signed", row(EO))["numerical_flux"], "((uL + uL)/2)^2/2 + ((uR - uR)/2)^2/2")
    with pytest.raises(R.Skip, match="different arguments"):
        out("abs_to_signed", row(RUS))
    with pytest.raises(R.Skip, match="no \\|.\\| in the dissipation"):
        out("abs_to_signed", row(LF))


def test_max_speed_to_mean():
    got = out("max_speed_to_mean", row(RUS))["numerical_flux"]
    assert same(got, "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)/2*(uR - uL)")
    with pytest.raises(R.Skip, match="rational multiple"):
        out("max_speed_to_mean", row(LF))


def test_drop_half():
    assert out("drop_half", row(LF))["numerical_flux"] == "(uL^2 + uR^2)/2 - (uR - uL)/(2*lam)"
    assert out("drop_half", row("(uL^2 + uR^2)/2/2 - uR"))["numerical_flux"] == "(uL^2 + uR^2)/2 - uR"


def test_max_to_min():
    assert same(out("max_to_min", row(MAXF))["numerical_flux"], "(uL^2/2 + uR^2/2 - sqrt((uL^2/2 - uR^2/2)^2))/2")
    assert same(out("max_to_min", row("(uL - uR + sqrt((uL + uR)^2))/2"))["numerical_flux"],
                "(uL - uR - sqrt((uL + uR)^2))/2")
    with pytest.raises(R.Skip, match="0 max"):
        out("max_to_min", row(LF))
    with pytest.raises(R.Skip, match="2 max"):
        out("max_to_min", row(f"{MAXF} + {MAXF}"))


def test_two_point_precondition():
    with pytest.raises(R.Skip, match="not a numerical flux alone"):
        R.swap_lr({**row(LF), "scheme": {"update": "u0"}})
    with pytest.raises(R.Skip, match="not a two-point flux"):
        R.swap_lr(row("uL*um1"))


def test_operator_table():
    names = [o.name for o in R.OPERATORS]
    assert len(names) == len(set(names)) == 12
    stated = {o.name: o.expected_refutes for o in R.OPERATORS if o.source == "stated in the task"}
    assert stated == {"abs_to_signed": ("monotone_under_cfl",), "max_speed_to_mean": ("monotone_under_cfl",),
                      "drop_half": ("consistent",),
                      "max_to_min": ("consistent", "entropy_stable_tadmor", "selects_entropy_solution",
                                     "selects_entropy_solution_semidiscrete")}
    assert all(o.expected_refutes and o.expected_mode in ("all", "any") and o.precondition for o in R.OPERATORS)


# ---------------------------------------------------------------- mutants

def test_mutant_key_identifies_equal_normal_forms_and_mutate_skips_no_ops():
    a, b = row("(uL^2 + uR^2)/4"), row("uR^2/4 + uL^2/4")
    assert R.mutant_key(a) == R.mutant_key(b)
    assert R.mutant_key(a) != R.mutant_key(row("(uL^2 + uR^2)/4", claims={"monotone_cfl": "1"}))
    symmetric = row("(uL^2 + uR^2)/4 - (uR - uL)^2")
    with pytest.raises(R.Skip, match="normal form unchanged"):
        R.mutate(symmetric, next(o for o in R.OPERATORS if o.name == "swap_lr"))
    m = R.mutate(row(LF), next(o for o in R.OPERATORS if o.name == "add_constant"))
    assert m["name"] == "MUTANT add_constant of: hand" and m["named_claims"] == ["consistent", "monotone_under_cfl"]


# ---------------------------------------------------------------- the dedup rule

def test_regime_and_sign():
    F = R.Fraction
    assert [R.regime(F(a), F(b)) for a, b in [(1, 1), (2, 1), (-1, 1), (0, 1), (-1, 0), (1, 2), (-2, -1)]] == \
        ["constant", "shock", "transonic", "sonic", "sonic", "rarefaction", "rarefaction"]
    assert [R.sign(F(x)) for x in (3, 0, -1)] == ["+", "0", "-"]


def test_residual_class_divides_by_the_leading_coefficient():
    assert R.residual_class("2*u^2") == R.residual_class("u^2/100") == R.residual_class("u^2") == "u^2"
    assert R.residual_class("-2*u^2") == R.residual_class("-u^2/100") == "-u^2"    # the sign is kept
    assert R.residual_class("u^2 + u") == R.residual_class("3*u^2 + 3*u") != R.residual_class("-3*u^2 - 3*u")
    assert R.residual_class("u^2 + u") != R.residual_class("u^2 - u")
    assert R.residual_class("0") == "0"
    assert R.residual_class("u +") == "unparsed u +"


def _claim(name="consistent", verdict="REFUTED", guarantee="exact", rows=(("consistency", "requires", "REFUTED"),)):
    return {"claim": name, "verdict": verdict, "guarantee": guarantee,
            "evidence": [{"check": c, "relation": rel, "status": s, "polarity": "refuted", "guarantee": "exact"}
                         for c, rel, s in rows]}


def _mono(state, increased, before, after):
    return {"check": "monotonicity", "status": "REFUTED", "witness": {"counterexample": {
        "lam": "1", "state (um1, u0, up1)": state, "increased": increased, "by": "1/10",
        "H before": before, "H after": after}}}


def test_failing_classes():
    assert R.failing_class("consistency", {"residual_normal_form": "u^2/200"}) == "residual u^2"
    assert R.failing_class("conservation", {"telescoping_residual": "0"}) == "residual 0"
    assert R.failing_class("monotonicity", _mono(["2", "1", "-1"], "u0", "1/2", "1/4")["witness"]) == \
        "raise u0 at (shock, shock) sign -"
    assert R.failing_class("entropy_stability", {"counterexample": {"point": {"uL": "-1", "uR": "1"}, "Q": "-1/3"}}) \
        == "at transonic Q sign -"
    assert R.failing_class("steady_nonentropy_step", {"uL": "-1", "uR": "1", "f'(uL)": "-1", "f'(uR)": "1"}) == \
        "at transonic f' jump sign +"
    assert R.failing_class("stationary_rh_violation", {"uL": "2", "uR": "1", "f(uL)": "2", "f(uR)": "1/2"}) == \
        "at shock f jump sign +"
    assert R.failing_class("stated_identity", {"counterexample": {
        "branch": ["uL > 0", "uR < 0"], "point": {"uL": "1", "uR": "-1"}, "LHS - target": "1/2"}}) == \
        "at shock LHS - target sign + on uL > 0 and uR < 0"
    assert R.failing_class("monotonicity", {}) == "unclassified monotonicity"
    assert R.failing_class("entropy_stability", {"counterexample": {"point": {"uL": 0.5, "uR": "1"}, "Q": "1"}}) == \
        "unclassified entropy_stability"
    assert R.failing_class("order_study", {"x": 1}) == "unclassified order_study"


def test_dedup_key_path_and_class():
    scaled = [{"check": "consistency", "status": "REFUTED", "witness": {"residual_normal_form": "u^2/200"}}]
    doubled = [{"check": "consistency", "status": "REFUTED", "witness": {"residual_normal_form": "u^2/2"}}]
    shifted = [{"check": "consistency", "status": "REFUTED", "witness": {"residual_normal_form": "1/100"}}]
    k = R.dedup_key(_claim(), scaled)
    assert k == "consistent | consistency requires REFUTED | residual u^2"
    assert R.dedup_key(_claim(), doubled) == k
    assert R.dedup_key(_claim(), shifted) != k
    assert R.dedup_key(_claim(name="conservative"), scaled) != k
    assert R.dedup_key(_claim(rows=(("consistency", "requires", "REFUTED"), ("conservation", "requires", "REFUTED"))),
                       scaled + [{"check": "conservation", "status": "REFUTED",
                                  "witness": {"telescoping_residual": "u0"}}]) == \
        "consistent | conservation requires REFUTED + consistency requires REFUTED | residual u0; residual u^2"
    mono = _claim(name="monotone_under_cfl", rows=(("monotonicity", "requires", "REFUTED"),))
    shock = R.dedup_key(mono, [_mono(["2", "1", "0"], "um1", "1", "1/2")])
    assert shock == R.dedup_key(mono, [_mono(["5", "3", "1"], "um1", "7", "6")])
    assert shock != R.dedup_key(mono, [_mono(["0", "1", "2"], "um1", "1", "1/2")])
    assert shock != R.dedup_key(mono, [_mono(["2", "1", "0"], "up1", "1", "1/2")])


def test_dedup_key_only_for_exact_refutations():
    rows = [{"check": "consistency", "status": "REFUTED", "witness": {"residual_normal_form": "u"}}]
    assert R.dedup_key(_claim(guarantee="exact (with a caveat)"), rows) is not None
    for bad in (_claim(verdict="REFUTED_EMPIRICALLY", guarantee="empirical"), _claim(verdict="MALFORMED"),
                _claim(verdict="INCONSISTENT"), _claim(guarantee="empirical")):
        assert R.dedup_key(bad, rows) is None
    float_row = _claim(rows=())
    float_row["evidence"] = [{"check": "order_study", "relation": "requires", "status": "REFUTED",
                              "polarity": "refuted", "guarantee": "empirical"}]
    assert R.checker_path(float_row) == []


# ---------------------------------------------------------------- the committed pool (commit 2)
# The whole run checks 64 inputs and takes several minutes, over the ~3 min budget for one test, so the test does
# not regenerate the whole file: it reruns a fixed subset of mutants (refuted.SUBSET, through `--check-subset`),
# compares their records byte for byte, and pins the committed file's sha256. The full byte-for-byte check is
# `python -m physverify.pools.refuted --check`; after a regeneration, move POOL_SHA256.
ROOT = Path(__file__).resolve().parents[1]
POOL_SHA256 = "704c4bd5bd4bd8bfade472fe4043a3ae2c9b63ff911130ee38e74476b6de6a6e"


def test_committed_pool_sha256():
    assert hashlib.sha256((ROOT / R.OUT).read_bytes()).hexdigest() == POOL_SHA256


def test_check_subset_reproduces_the_committed_records(capsys):
    assert R.main(["--root", str(ROOT), "--check-subset"]) == 0
    assert "matches" in capsys.readouterr().out


def test_committed_pool_summary_and_gate_line():
    doc = json.loads((ROOT / R.OUT).read_bytes())
    s = doc["summary"]
    assert s["union: exact bases (distinct)"] == len(doc["union_dedup_keys"])
    assert s["exact bases (distinct)"] == len({b["dedup_key"] for b in doc["bases"]})
    gate = "MET" if s["union: exact bases (distinct)"] >= R.GATE else "NOT MET"
    assert doc["summary_lines"][-1] == f"gate (>= {R.GATE} distinct exact bases): {gate}"
    for b in doc["bases"] + doc["existing_pool"]["bases"]:
        assert b["verdict"] == "REFUTED" and b["guarantee"].startswith("exact")
        assert b["negation"].startswith("It is not the case that")
        assert b["dedup_key"].startswith(b["claim"] + " | ")
    assert set(R.SUBSET) <= {m["id"] for m in doc["mutants"]}


# The nine mutants that were INCONSISTENT on `conservative` while the shock-speed study was NECESSARY for it: the
# telescoping check verified them and the float study refuted the speed. With that row gone the exact check decides.
CONSERVATIVE_ONCE_INCONSISTENT = [f"{s}/scale_physical" for s in R.CORRECT] + \
    ["godunov/max_to_min", "godunov-max-form/max_to_min", "engquist-osher/nonconservative"]


def test_committed_pool_conservative_is_decided_by_telescoping_alone():
    doc = json.loads((ROOT / R.OUT).read_bytes())
    by_id = {m["id"]: m for m in doc["mutants"]}
    assert len(CONSERVATIVE_ONCE_INCONSISTENT) == 9
    for mid in CONSERVATIVE_ONCE_INCONSISTENT:
        assert by_id[mid]["verdicts"]["conservative"] == "VERIFIED", mid
    s = doc["summary"]
    assert (s["exact bases (before dedup)"], s["exact bases (distinct)"], s["union: exact bases (distinct)"]) == \
        (115, 28, 37)
    assert s["mutants with an INCONSISTENT claim"] == 0
    assert not any("INCONSISTENT" in v for m in doc["mutants"] for v in m.get("verdicts", {}).values())
