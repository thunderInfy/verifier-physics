"""The class claim kinds added for v4: local_max_principle_monotone_class (harten_class.py), the existential forms
of the class kinds (class_exists.py), godunov_order_barrier and conservation_class (class_theorems.py). No Lean is run
here: the Lean theorems are read as text, and the per-spec statements and proofs are checked as text."""

from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes
from physverify.claimkinds import KINDS
from physverify.schemes import harten_class as H

ROOT = Path(__file__).resolve().parent.parent
HARTEN = (ROOT / "lean/PhysVerify/Harten.lean").read_text()
STANDARD = ["a_lo >= 0", "a_hi <= L1", "b_lo >= -L2", "b_hi <= 0", "lam >= 0", "lam*(L1 + L2) <= 1"]
SEARCH = ("linarith", "positivity", "polyrith", "simp", "norm_num", "decide", "omega", "aesop", "ring")


def _check(kind: str, cfg: dict) -> dict:
    spec = {"name": kind, "named_claims": [kind], "claims": {kind: cfg}}
    rep = schemes.check(spec)
    (r,) = rep["checks"]
    (v,) = rep["claims"]
    assert v["verdict"] == r["status"], (v, r)
    return r


# ---------------------------------------------------------------- (4) local_max_principle_monotone_class

def maxp(*conditions):
    return _check("local_max_principle_monotone_class", {"conditions": list(conditions)})


def test_max_principle_class_verified_with_the_tvd_targets_and_their_certificates():
    r = maxp(*STANDARD)
    assert r["check"] == "max_principle_class" and r["status"] == "VERIFIED"
    assert H.LEAN_MAX_PRINCIPLE in r["detail"]
    certs = r["witness"]["farkas"]
    assert set(certs) == {lab for lab, _ in H.monotone_targets()}
    for label, cert in certs.items():
        assert H.replay_farkas({"conditions": STANDARD}, label, cert), label
    # the same certificates as the TVD class: same family, same targets
    tvd = H.monotone_class({"claims": {"tvd_monotone_class": {"conditions": STANDARD}}})
    assert tvd["witness"]["farkas"] == certs


@pytest.mark.parametrize("conds,violated", [
    (STANDARD[:-1] + ["lam*(L1 + L2) <= 2"], "lam * (a_hi - b_lo) <= 1"),
    (["a_lo >= -1", "a_hi <= 1", "b_lo >= -1", "b_hi <= 0", "lam = 1/4"], "lam * a_lo >= 0"),
    (["a_lo >= 0", "a_hi <= 1", "b_lo >= 0", "b_hi <= 1", "lam = 1/2"], "lam * b_hi <= 0"),
])
def test_max_principle_class_refuted_by_an_exact_linear_member(conds, violated):
    r = maxp(*conds)
    assert r["status"] == "REFUTED" and violated in r["detail"], r["detail"]
    ce = r["witness"]["counterexample"]
    assert H.replay_counterexample(ce, "max_principle")
    x = {k: Fraction(v) for k, v in ce["parameters"].items()}
    assert all(H._holds(*H.parse_condition(t), x) for t in conds)
    u, v, i = [Fraction(y) for y in ce["u"]], [Fraction(y) for y in ce["v"]], ce["i"]
    st = (u[i - 1], u[i], u[(i + 1) % len(u)])
    assert not min(st) <= v[i] <= max(st)
    # tampered witnesses are rejected
    assert not H.replay_counterexample({**ce, "p": str(x["a_hi"] + 1)}, "max_principle")
    assert not H.replay_counterexample({**ce, "v": ce["u"]}, "max_principle")
    assert not H.replay_counterexample({**ce, "v_i": "0"}, "max_principle")


def test_max_principle_by_hand():
    """Derived by hand: lam = 1, F(a, b) = 2a (p = 2, q = 0) gives H(a, b, c) = b - (2b - 2a) = 2a - b; on
    u = (0, 0, 1, 0, 0) the cell i = 2 gets 2*0 - 1 = -1 < 0 = min(u_1, u_2, u_3)."""
    u = [Fraction(x) for x in (0, 0, 1, 0, 0)]
    v = H.cons_step(lambda a, b: 2 * a, Fraction(1), u)
    assert v[2] == -1 and H.stencil_violation(u, v) == 2
    assert H.stencil_violation(u, H.cons_step(lambda a, b: a / 2, Fraction(1), u)) is None   # weights 1/2, 1/2, 0


@pytest.mark.parametrize("conds,status,why", [
    ((), "UNKNOWN", "no conditions"),
    (("a_lo >= 0", "a_lo <= -1"), "MALFORMED", "empty"),   # ill-posed: harten_class.EMPTY_CLASS
    (("lam*a_lo*b_hi >= 0",), "UNKNOWN", "no exact counterexample"),
    (("sqrt(lam) >= 0",), "UNKNOWN", "sqrt"),
])
def test_max_principle_class_unknown(conds, status, why):
    r = maxp(*conds)
    assert r["status"] == status and why in r["detail"], r["detail"]


def test_empty_class_verdict_is_one_constant():
    """An empty class is ill-posed: MALFORMED, read from harten_class.EMPTY_CLASS by every class check (the max
    principle here; the existential forms and the order barrier below)."""
    assert H.EMPTY_CLASS == "MALFORMED"
    assert maxp("a_lo >= 0", "a_lo <= -1")["status"] == "MALFORMED"


def test_tvd_class_outputs_are_unchanged_by_the_shared_driver():
    """The refactor into _monotone_family keeps the TVD check's check name, wording and witnesses."""
    r = H.monotone_class({"claims": {"tvd_monotone_class": {"conditions": STANDARD[:-1] + ["lam*(L1 + L2) <= 2"]}}})
    assert r["check"] == "monotone_class" and r["status"] == "REFUTED"
    assert r["detail"].startswith("parameters in the class violate lam * (a_hi - b_lo) <= 1, and a linear flux with "
                                  "those bounds raises TV in one step: ")
    assert r["claim"].endswith(", is TVD")
    ok = H.monotone_class({"claims": {"tvd_monotone_class": {"conditions": STANDARD}}})
    assert ok["detail"].endswith("every scheme of the class is monotone, so TVD (Harten)")


def test_max_principle_lean_statement_and_proof_text():
    from physverify.schemes import lean_cert, lean_planner
    spec = {"name": "c", "named_claims": ["local_max_principle_monotone_class"],
            "claims": {"local_max_principle_monotone_class": {"conditions": STANDARD}}}
    (r,) = schemes.check(spec)["checks"]
    ((name, stmt, proof),) = lean_cert.class_obligations(spec, r, "s0")
    assert name == "s0_max_principle_class"
    head, tail = stmt.split("∀ (N : ℕ) [NeZero N] (F : ℝ → ℝ → ℝ), ")
    assert head.count(" → ") == len(STANDARD)
    assert tail == ("PhysVerify.Harten.FluxBounds F v_a_lo v_a_hi v_b_lo v_b_hi → ∀ (u : ZMod N → ℝ) (i : ZMod N), "
                    "min (u (i - 1)) (min (u i) (u (i + 1))) ≤ PhysVerify.Harten.consStep F v_lam u i ∧ "
                    "PhysVerify.Harten.consStep F v_lam u i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))")
    assert "PhysVerify.Harten.local_max_principle_monotone_class_meaning (α := ℝ)" in proof
    assert proof.splitlines()[0].endswith(" N _ F hF u i") and proof.splitlines()[-1].endswith(" hF u i")
    assert not any(t in proof.replace("linear_combination", "") for t in SEARCH), proof
    # the TVD statement is what it was
    tspec = {"claims": {"tvd_monotone_class": {"conditions": STANDARD}}}
    assert lean_cert.class_statement(tspec).endswith(
        "∀ u : ZMod N → ℝ, PhysVerify.Harten.TV (PhysVerify.Harten.consStep F v_lam u) ≤ PhysVerify.Harten.TV u")
    tr = H.monotone_class(tspec)
    assert "tvd_monotone_class_meaning" in lean_planner.class_proof(tspec, tr)


def test_certify_labels_the_max_principle_class_only_when_lean_accepts(monkeypatch):
    from physverify import lean_backend
    from physverify.schemes import checks, lean_cert
    spec = {"name": "c", "named_claims": ["local_max_principle_monotone_class"],
            "claims": {"local_max_principle_monotone_class": {"conditions": STANDARD}}}
    for ok, label in ((True, lean_cert.LEAN), (False, checks.EXACT)):
        seen = []

        def batch(items, **kw):
            seen.extend(items)
            return {n: lean_backend.LeanResult(ok, set(lean_backend.STD_AXIOMS), "") for n, _, _ in items}
        monkeypatch.setattr(lean_backend, "check_batch", batch)
        rep = schemes.check(spec)
        lean_cert.certify([(spec, rep)])
        assert [n for n, _, _ in seen] == ["s0_max_principle_class"]
        (r,), (v,) = rep["checks"], rep["claims"]
        assert (r["status"], r["guarantee"], v["verdict"]) == ("VERIFIED", label, "VERIFIED")


def test_max_principle_lean_theorems_exist():
    assert KINDS["local_max_principle_monotone_class"]["meaning"] == H.LEAN_MAX_PRINCIPLE.rsplit(".", 1)[1]
    for name in ("monotone_max_principle", "local_max_principle_monotone_class_meaning"):
        assert f"theorem {name} " in HARTEN
    body = HARTEN.split("theorem local_max_principle_monotone_class_meaning", 1)[1].split("\n\n", 1)[0]
    assert "monotone3_of_bounds hF h1 h2 h3 h4" in body and "sorry" not in HARTEN


# ---------------------------------------------------------------- (8) existential forms of the class kinds

SWEBY = [{"on": "(0, 1]", "lo": "0", "hi": "2*r"}, {"on": "[1, inf)", "lo": "0", "hi": "2"}]
RK2 = {"stages": 2, "c": "1", "families": ["alpha_nonneg", "beta_nonneg", "alpha_row_sums_1"]}


@pytest.mark.parametrize("kind,cfg", [
    ("tvd_monotone_class_exists", {"conditions": STANDARD}),
    ("local_max_principle_monotone_class_exists", {"conditions": STANDARD[:-1] + ["lam*(L1 + L2) <= 2"]}),
    ("tvd_limiter_class_exists", {"pieces": SWEBY, "zero_for_nonpositive_r": True, "nu_max": "1"}),
    ("tvd_limiter_class_exists", {"pieces": SWEBY, "nu_max": "1"}),
    ("ssp_class_preserves_exists", RK2),
])
def test_existential_verified_by_one_member_in_the_class(kind, cfg):
    from physverify.schemes import class_exists as CE
    r = _check(kind, cfg)
    assert r["status"] == "VERIFIED" and r["check"] == CE.KINDS[kind][0]
    w = r["witness"]
    assert "note" not in w["member"], w["member"]               # a non-degenerate member is found first
    assert w["instance check"]["status"] == "VERIFIED"
    base = CE.KINDS[kind][1]
    again = CE.UNIVERSAL[base]({"claims": {base: w["one-member class"]}})   # the instance check, run again
    assert again["status"] == "VERIFIED"
    if base == "tvd_limiter_class":
        assert CE.in_limiter_class(cfg, w["one-member class"])
    elif base == "ssp_class":
        assert CE.in_ssp_class(cfg, w["member"])
    else:
        assert CE.in_monotone_class(cfg, w["member"])


def test_existential_member_by_hand():
    """STANDARD at lam = 1/2: the member of widest spread meeting the class theorem's hypotheses has a_hi = L1 = 2,
    and its flux F = 2a gives v_i = u_i - (1/2)(2u_i - 2u_i-1) = u_i-1, a shift (weights 1, 0, 0): TVD."""
    r = _check("tvd_monotone_class_exists", {"conditions": STANDARD})
    m = r["witness"]["member"]
    assert (m["lam"], m["p"], m["q"]) == ("1/2", "2", "0")
    u = [Fraction(x) for x in (0, 3, 1, 4)]
    assert H.cons_step(lambda a, b: 2 * a, Fraction(1, 2), u) == [u[-1], *u[:-1]]


def test_existential_never_refuted_and_members_that_fail_are_reported():
    # no Sweby-region limiter in phi in [3, 4]: both members tried fail (REFUTED as instances); still UNKNOWN
    r = _check("tvd_limiter_class_exists", {"pieces": [{"on": "(0, inf)", "lo": "3", "hi": "4"}],
                                            "zero_for_nonpositive_r": True, "nu_max": "1"})
    assert r["status"] == "UNKNOWN" and "never refuted" in r["detail"] and "REFUTED (this member fails" in r["detail"]
    one = _check("ssp_class_preserves_exists", {"stages": 1, "c": "2", "conditions": ["alpha_10 = 1", "beta_10 = 1"]})
    assert one["status"] == "UNKNOWN" and "REFUTED (this member fails" in one["detail"]
    # every member has lam = 2 and a_hi - b_lo >= 1: none is monotone
    r = _check("tvd_monotone_class_exists",
               {"conditions": ["a_lo >= 1", "a_hi <= 2", "b_lo >= -1", "b_hi <= 0", "lam = 2"]})
    assert r["status"] == "UNKNOWN"


def test_existential_degenerate_member_is_said_so():
    r = _check("tvd_monotone_class_exists", {"conditions": ["lam = 0", "a_lo >= 1", "a_hi <= 2", "b_lo >= 0",
                                                            "b_hi <= 0"]})
    assert r["status"] == "VERIFIED" and "a degenerate member: dt = 0" in r["detail"]


@pytest.mark.parametrize("kind,cfg,why", [
    ("tvd_monotone_class_exists", {"conditions": ["a_lo >= 0", "a_lo <= -1"]}, "the class is empty"),
    ("ssp_class_preserves_exists", {"stages": 1, "c": "1", "conditions": ["alpha_10 >= 1", "alpha_10 <= 0"]},
     "the class is empty"),
    ("tvd_limiter_class_exists", {"pieces": [{"on": "(0, 1]", "lo": "1", "hi": "0"}], "nu_max": "1"},
     "the class is empty"),
    ("tvd_monotone_class_exists", {"conditions": []}, "malformed"),
    ("tvd_limiter_class_exists", {"pieces": SWEBY}, "malformed"),
    ("ssp_class_preserves_exists", {"stages": 0, "c": "1"}, "malformed"),
])
def test_existential_empty_or_malformed(kind, cfg, why):
    r = _check(kind, cfg)
    assert r["status"] == (H.EMPTY_CLASS if "empty" in why else "UNKNOWN") and why in r["detail"], r["detail"]


def test_existential_kinds_state_their_quantifier_and_the_negated_universal():
    from physverify.schemes import class_exists as CE, claims
    for kind, (check, base, _) in CE.KINDS.items():
        q = KINDS[kind]["quantifier"]
        assert q.startswith("there exist") and "never refuted" in q, kind
        universal = "ssp_class_preserves" if base == "ssp_class" else base
        assert universal in KINDS and f"{universal} negated" in q
        ((c, rel, _),) = claims.CLAIMS[kind][1]
        assert (c, rel) == (check, claims.SUFFICIENT)              # the check can only verify
        assert set(KINDS[kind]["params"]) == set(KINDS[universal]["params"])


# ---------------------------------------------------------------- (5) godunov_order_barrier

CLASSKINDS = (ROOT / "lean/PhysVerify/ClassKinds.lean").read_text()


def barrier(**cfg):
    return _check("godunov_order_barrier", cfg)


@pytest.mark.parametrize("cfg", [{"stencil": [-1, 1], "nu_range": ["1/10", "9/10"]}, {"stencil": [-1, 1]}, {},
                                 {"stencil": [-2, 2], "nu_range": ["-1", "1"]}, {"nu_range": ["0", "1"]}])
def test_barrier_verified_with_the_identity_and_the_lp_cross_check(cfg):
    from physverify.schemes import class_theorems as T
    r = barrier(**cfg)
    assert r["check"] == "godunov_barrier" and r["status"] == "VERIFIED", r["detail"]
    assert T.LEAN_BARRIER in r["detail"] and "negated" in r["detail"]
    for nu, entry in r["witness"]["cross-check at"].items():
        nu = Fraction(nu)
        assert nu.denominator != 1
        d = T.dist_to_integers(nu)
        assert Fraction(entry["dist(nu, Z)^2"]) == d * d > 0
        if "stencil" in cfg:
            assert Fraction(entry["LP minimum of sum j^2 c_j - nu^2"]) >= d * d


def test_barrier_names_the_excluded_integer_shifts():
    r = barrier(stencil=[-1, 1], nu_range=["0", "1"])
    assert "nu = 0 (the shift v_i = u_i is" in r["detail"] and "nu = 1 (the shift v_i = u_(i-1)" in r["detail"]
    assert "Excluded" not in barrier(stencil=[-1, 1], nu_range=["1/4", "3/4"])["detail"]


def test_barrier_by_hand():
    """3 points, nu = 1/2: the class is c_-1 + c_0 + c_1 = 1, c_1 - c_-1 = -1/2. Then sum j^2 c_j = c_-1 + c_1 =
    2 c_-1 - 1/2, smallest at the least c_-1 = 1/2 (c_1 = 0, c_0 = 1/2): 1/2, and 1/2 - 1/4 = 1/4 = dist(1/2, Z)^2.
    Lax-Wendroff (weights nu(1 + nu)/2, 1 - nu^2, -nu(1 - nu)/2 on u_i-1, u_i, u_i+1) is second order and its last
    weight is negative: it is not in the class."""
    from physverify.schemes import class_theorems as T
    m = T.lp_minimum([-1, 0, 1], Fraction(1, 2))
    assert (m["status"], m["value"]) == ("optimal", Fraction(1, 4))
    nu = Fraction(1, 2)
    lw = {-1: nu * (1 + nu) / 2, 0: 1 - nu * nu, 1: -nu * (1 - nu) / 2}
    assert sum(lw.values()) == 1 and sum(j * c for j, c in lw.items()) == -nu
    assert sum(j * j * c for j, c in lw.items()) == nu * nu and min(lw.values()) < 0


def test_barrier_identity_replay_and_tampering():
    from physverify.schemes import class_theorems as T, poly as P
    for js in ([-1, 0, 1], [-3, -2, -1, 0, 1, 2], [0, 1]):
        assert T.replay_identity(js)
    parts = T.identity_parts([-1, 0, 1])
    assert P.add(parts["lhs"], P.add(parts["rhs"], P.var("nu")), -1)       # a wrong right side does not replay


@pytest.mark.parametrize("cfg,status,why", [
    ({"stencil": [-1, 1], "nu_range": ["1", "1"]}, "MALFORMED", "vacuous"),   # harten_class.EMPTY_CLASS
    ({"stencil": [0, 1], "nu_range": ["1/4", "3/4"]}, "MALFORMED", "vacuous"),     # -nu must lie in [0, 1]
    ({"stencil": [1, -1]}, "UNKNOWN", "malformed"),
    ({"nu_range": ["1", "0"]}, "UNKNOWN", "malformed"),
    ({"stencil": [-1, "1"]}, "UNKNOWN", "malformed"),
])
def test_barrier_vacuous_or_malformed(cfg, status, why):
    r = barrier(**cfg)
    assert r["status"] == status and why in r["detail"], r["detail"]


def test_barrier_verdict_direction_is_stated():
    q = KINDS["godunov_order_barrier"]["quantifier"]
    assert "sum_j j^2 c_j != nu^2" in q and "negated" in q
    assert KINDS["godunov_order_barrier"]["meaning"] == "godunov_order_barrier_meaning"
    assert "at most first order" in KINDS["godunov_order_barrier"]["gloss"]


def test_barrier_lean_text():
    for name in ("second_moment_identity", "godunov_order_barrier_meaning"):
        assert f"theorem {name} " in CLASSKINDS
    assert "sorry" not in CLASSKINDS and "import PhysVerify.ClassKinds" in (ROOT / "lean/PhysVerify.lean").read_text()
    body = CLASSKINDS.split("theorem godunov_order_barrier_meaning", 1)[1].split("\n\n", 1)[0]
    for hyp in ("(hν : ∀ k ∈ s, j k + ν ≠ 0)", "(hc : ∀ k ∈ s, 0 ≤ c k)", "(h1 : ∑ k ∈ s, c k = 1)",
                "(h2 : ∑ k ∈ s, j k * c k = -ν)", "∑ k ∈ s, j k ^ 2 * c k ≠ ν ^ 2"):
        assert hyp in body, hyp


# ---------------------------------------------------------------- the shapes brief (physverify/claimkinds_readme.py)

NEW_KINDS = {"local_max_principle_monotone_class", "tvd_monotone_class_exists",
             "local_max_principle_monotone_class_exists", "tvd_limiter_class_exists", "ssp_class_preserves_exists",
             "godunov_order_barrier", "conservation_class"}


def test_shapes_cover_the_new_kinds_in_the_reading_vocabulary():
    import importlib.util
    from physverify import claimkinds_readme as R
    s = importlib.util.spec_from_file_location("reading_schema", ROOT / "benchmark/reading_schema.py")
    S = importlib.util.module_from_spec(s)
    s.loader.exec_module(S)
    assert {row[0] for row in R.SHAPES} == NEW_KINDS and NEW_KINDS <= set(KINDS)
    for kind, scope, q, fam, cp, (prop, pp), tags, direction, _ in R.SHAPES:
        assert scope in S.SCOPE and q in S.QUANTIFIER["scheme"] and fam in S.FAMILIES and prop in S.PROPERTIES, kind
        assert direction in S.DIRECTION
        for k, v in pp.items():
            allowed = S.PROPERTY_PARAMS[prop][k]
            assert allowed is None or v in allowed, (kind, k, v)
        for k, v in cp.items():
            assert k in S.CLASS_PARAMS_REQUIRED or k in S.CLASS_PARAMS_SYMBOLIC or k in S.CLASS_PARAMS_OPTIONAL, k
        for t in tags:
            assert t in S.HYPOTHESIS_TAGS or (t.startswith("premise:") and t[len("premise:"):] in S.PROPERTIES), t
    text = R.shapes()
    assert "von Neumann" in text and "not built" in text and "ssp_class_preserves is unchanged" in text
    # the rows for v4 (2026-12-01): every new kind but conservation_class is reached by a row of layer B or by a
    # row's existential form; conservation_class is a named gap (no tag says the data are periodic)
    lb = importlib.util.spec_from_file_location("reading_layer_b_v4", ROOT / "benchmark/reading_layer_b.py")
    B = importlib.util.module_from_spec(lb)
    lb.loader.exec_module(B)
    reached = {row[5] for row in B.ROWS} | {f[0] for forms in B.EXISTENTIAL.values() for f in forms if f}
    assert NEW_KINDS & reached == NEW_KINDS - {"conservation_class"}
    assert "conservation_class has no row" in B.__doc__


# ---------------------------------------------------------------- (6) conservation_class

@pytest.mark.parametrize("cfg", [{}, {"stencil": [0, 1]}, {"stencil": [-2, 3]}])
def test_conservation_class_verified_by_the_telescoping(cfg):
    from physverify.schemes import class_theorems as T
    r = _check("conservation_class", cfg)
    assert r["check"] == "conservation_class" and r["status"] == "VERIFIED"
    assert T.LEAN_CONSERVATION in r["detail"] and r["witness"]["replayed on N"] == [1, 2, 3, 4, 5, 6]


def test_conservation_by_hand_and_a_non_conservative_update_is_caught():
    """On 3 cells with fluxes G = (1, 5, -2) and lam = 1/3 the changes are -(1 - (-2))/3 = -1, -(5 - 1)/3 = -4/3 and
    -(-2 - 5)/3 = 7/3, which sum to 0. Two different values at one interface (G_0 for the cell on the left, G_0 + 1
    for the cell on the right) leave a residual: the replay would see it."""
    from physverify.schemes import class_theorems as T, poly as P
    G, lam = [Fraction(1), Fraction(5), Fraction(-2)], Fraction(1, 3)
    changes = [-lam * (G[i] - G[i - 1]) for i in range(3)]
    assert changes == [-1, Fraction(-4, 3), Fraction(7, 3)] and sum(changes) == 0
    for n in range(1, 7):
        assert not T.telescoping_residual(n)
    # not in conservation form: cell i reads its right interface as A_i and its left one as B_(i-1), two values
    total = P.const(0)
    for i in range(3):
        total = P.add(total, P.mul(P.var("lam"), P.add(P.var(f"A_{i}"), P.var(f"B_{(i - 1) % 3}"), -1)), -1)
    assert total and not P.subst(total, {f"B_{i}": P.var(f"A_{i}") for i in range(3)})


@pytest.mark.parametrize("cfg", [{"stencil": [1, 0]}, {"stencil": [0]}, {"stencil": ["0", 1]}])
def test_conservation_class_malformed_stencil(cfg):
    r = _check("conservation_class", cfg)
    assert r["status"] == "UNKNOWN" and "malformed" in r["detail"]


def test_conservation_lean_text():
    assert KINDS["conservation_class"]["meaning"] == "conservation_class_meaning"
    body = CLASSKINDS.split("theorem conservation_class_meaning", 1)[1]
    assert "∑ i, (u i - lam * (G i - G (i - 1))) = ∑ i, u i" in body and "PhysVerify.Harten.sum_shift" in body
