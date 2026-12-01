"""TVD claims about a class of schemes (physverify/schemes/harten_class.py): the flux or the limiter is a
variable. Every outcome of both kinds, the replay of certificates and counterexamples, and the example specs
in benchmark/classes (class specs: no scheme, so not under schemes/). No Lean is run here (the class theorems are
in lean/PhysVerify/Harten.lean; the per-spec Lean statement and proof of tvd_monotone_class are checked as text
here and compiled in tests/test_lean.py)."""

from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes
from physverify.claimkinds import KINDS
from physverify.schemes import harten_class as H

ROOT = Path(__file__).resolve().parent.parent
STANDARD = ["a_lo >= 0", "a_hi <= L1", "b_lo >= -L2", "b_hi <= 0", "lam >= 0", "lam*(L1 + L2) <= 1"]
SWEBY = [{"on": "(0, 1]", "lo": "0", "hi": "2*r"}, {"on": "[1, inf)", "lo": "0", "hi": "2"}]


def mono(*conditions):
    cfg = {"conditions": list(conditions)}
    return H.monotone_class({"claims": {"tvd_monotone_class": cfg}}), cfg


def lim(**cfg):
    return H.limiter_class({"claims": {"tvd_limiter_class": cfg}}), cfg


# ---------------------------------------------------------------- tvd_monotone_class

def test_monotone_class_verified_with_replayed_certificates():
    r, cfg = mono(*STANDARD)
    assert r["status"] == "VERIFIED" and r["guarantee"]
    certs = r["witness"]["farkas"]
    assert set(certs) == {lab for lab, _ in H.monotone_targets()}
    for label, cert in certs.items():
        assert H.replay_farkas(cfg, label, cert), label


def test_tampered_farkas_certificate_is_rejected():
    r, cfg = mono(*STANDARD)
    label = "lam * (a_hi - b_lo) <= 1"
    cert = r["witness"]["farkas"][label]
    k = next(iter(cert["multipliers"]))
    bad = {**cert, "multipliers": {**cert["multipliers"], k: str(Fraction(cert["multipliers"][k]) + 1)}}
    assert not H.replay_farkas(cfg, label, bad)
    assert not H.replay_farkas(cfg, label, {**cert, "remainder": str(Fraction(cert["remainder"]) + 1)})
    assert not H.replay_farkas(cfg, label, {**cert, "multipliers": {**cert["multipliers"], "lam >= 0 >= 0": "1"}})


def test_monotone_class_refuted_with_recomputed_counterexample():
    """Twice the CFL bound: a linear flux of the class raises TV in one step, recomputed from the witness."""
    r, cfg = mono(*STANDARD[:-1], "lam*(L1 + L2) <= 2")
    assert r["status"] == "REFUTED"
    ce = r["witness"]["counterexample"]
    assert H.replay_counterexample(ce, "monotone")
    x = {k: Fraction(v) for k, v in ce["parameters"].items()}
    assert all(H._holds(*H.parse_condition(t), x) for t in cfg["conditions"])
    assert x["lam"] * (x["a_hi"] - x["b_lo"]) > 1
    assert not H.replay_counterexample({**ce, "p": str(x["a_hi"] + 1)}, "monotone")      # p outside the bounds
    assert not H.replay_counterexample({**ce, "v": ce["u"]}, "monotone")


def test_monotone_class_negative_lower_bound_refuted():
    r, _ = mono("a_lo >= -1", "a_hi <= 1", "b_lo >= -1", "b_hi <= 0", "lam = 1/4")
    assert r["status"] == "REFUTED" and "lam * a_lo >= 0" in r["detail"]
    assert H.replay_counterexample(r["witness"]["counterexample"], "monotone")


@pytest.mark.parametrize("conds,why", [
    ((), "no conditions"),
    (("lam*a_lo*b_hi >= 0",), "no exact counterexample"),
    (("sqrt(lam) >= 0",), "sqrt"),
    (("a_lo/lam >= 0",), "not a polynomial"),
    (("lam >= 0 >= a_lo",), "one relation"),
])
def test_monotone_class_unknown(conds, why):
    r, _ = mono(*conds)
    assert r["status"] == "UNKNOWN" and why in r["detail"], r["detail"]


def test_an_empty_monotone_class_is_ill_posed():
    """Conditions with no solution: the claim is about no flux. UNKNOWN ("vacuous") up to the key-path batch;
    now ill-posed input, MALFORMED (no infeasibility certificate is carried in the row yet)."""
    r, _ = mono("a_lo >= 0", "a_lo <= -1")
    assert r["status"] == "MALFORMED" and r["detail"].startswith("ill-posed: empty class"), r["detail"]


# ---------------------------------------------------------------- tvd_limiter_class

def test_sweby_region_verified_by_sturm_on_every_piece():
    r, _ = lim(pieces=SWEBY, zero_for_nonpositive_r=True, nu_max="1")
    assert r["status"] == "VERIFIED"
    sturm = r["witness"]["sturm"]
    assert len(sturm) == 8 and all("certificate" in c for c in sturm.values())


def test_van_leer_and_the_nu_dependent_region_verify():
    vl, _ = lim(pieces=[{"on": "(0, inf)", "lo": "2*r/(1 + r)", "hi": "2*r/(1 + r)"}], zero_for_nonpositive_r=True,
                nu_max="1")
    assert vl["status"] == "VERIFIED"
    # nu_max = 1/2: phi <= min(4r, 2) suffices (nu phi(r)/r <= 2 and phi <= 2)
    wide, _ = lim(pieces=[{"on": "(0, 1/2]", "lo": "0", "hi": "4*r"}, {"on": "[1/2, inf)", "lo": "0", "hi": "2"}],
                  zero_for_nonpositive_r=True, nu_max="1/2")
    assert wide["status"] == "VERIFIED"
    # the same class at nu_max = 1 is outside Sweby's region on (0, 1)
    assert lim(pieces=[{"on": "(0, 1/2]", "lo": "0", "hi": "4*r"}, {"on": "[1/2, inf)", "lo": "0", "hi": "2"}],
               zero_for_nonpositive_r=True, nu_max="1")[0]["status"] != "VERIFIED"


def test_limiter_class_refuted_with_recomputed_counterexample():
    r, cfg = lim(pieces=[{"on": "(0, 3/2]", "lo": "0", "hi": "2*r"}, {"on": "[3/2, inf)", "lo": "0", "hi": "3"}],
                 zero_for_nonpositive_r=True, nu_max="1")
    assert r["status"] == "REFUTED"
    ce = r["witness"]["counterexample"]
    assert H.replay_counterexample(ce, "limiter", cfg)
    assert Fraction(ce["TV(v)"]) > Fraction(ce["TV(u)"])
    # a value outside the class's bounds, or a different step, is rejected
    k = next(r for r, y in ce["phi at the ratios of the data"].items() if Fraction(y) > 2)
    assert not H.replay_counterexample({**ce, "phi at the ratios of the data": {
        **ce["phi at the ratios of the data"], k: "7"}}, "limiter", cfg)
    assert not H.replay_counterexample({**ce, "v": ce["u"]}, "limiter", cfg)


def test_limiter_unconstrained_on_negative_r_refuted():
    r, cfg = lim(pieces=SWEBY, nu_max="1")
    assert r["status"] == "REFUTED" and "r <= 0" in r["detail"]
    assert H.replay_counterexample(r["witness"]["counterexample"], "limiter", cfg)


def test_outside_sweby_but_not_refuted_is_unknown():
    """phi = 2 on r > 0 leaves Sweby's region on (0, 1) (phi > 2r); Sweby's region is only sufficient, and no
    counterexample is found, so UNKNOWN, never REFUTED."""
    r, _ = lim(pieces=[{"on": "(0, inf)", "lo": "0", "hi": "2"}], zero_for_nonpositive_r=True, nu_max="1")
    assert r["status"] == "UNKNOWN" and "sufficient, not necessary" in r["detail"]
    small, _ = lim(pieces=[{"on": "(0, inf)", "lo": "-1/100", "hi": "0"}], zero_for_nonpositive_r=True, nu_max="1")
    assert small["status"] == "UNKNOWN"


@pytest.mark.parametrize("cfg,why", [
    ({"pieces": [{"on": "(0 1]", "lo": "0"}], "nu_max": "1"}, "malformed"),
    ({"pieces": [{"on": "(0, 1]", "lo": "0", "slope": "1"}], "nu_max": "1"}, "malformed"),
    ({"pieces": [{"on": "(0, 1]", "hi": "r/(r - 1/2)"}], "nu_max": "1"}, "denominator"),
    ({"pieces": [{"on": "(0, 1]", "hi": "sin(r)"}], "nu_max": "1"}, "malformed"),
    ({"pieces": SWEBY}, "malformed"),
    ({"pieces": SWEBY, "zero_for_nonpositive_r": True, "nu_max": "0"}, "nu_max must be > 0"),
])
def test_limiter_class_malformed_or_empty_is_unknown(cfg, why):
    r, _ = lim(**cfg)
    assert r["status"] == "UNKNOWN" and why in r["detail"], r["detail"]


def test_an_empty_limiter_class_is_ill_posed_with_the_point():
    """A piece with lo > hi: no limiter meets K there. UNKNOWN ("vacuous") up to the key-path batch; now
    MALFORMED, with the point r as witness."""
    r, _ = lim(pieces=[{"on": "(0, 1]", "lo": "1", "hi": "0"}], nu_max="1")
    assert r["status"] == "MALFORMED" and r["detail"].startswith("ill-posed: empty class"), r["detail"]
    assert "r" in r["witness"]["empty_class"]


def test_nu_max_above_one_is_not_verified():
    r, _ = lim(pieces=[{"on": "(0, inf)", "lo": "0", "hi": "0"}], zero_for_nonpositive_r=True, nu_max="3/2")
    assert r["status"] == "REFUTED"           # upwind (phi = 0) at nu = 3/2
    assert H.replay_counterexample(r["witness"]["counterexample"], "limiter")


def test_unbounded_nonneg_and_cover():
    inf = H.INF
    assert H.nonneg_on([Fraction(-1), Fraction(0), Fraction(1)], (Fraction(1), True, inf, False))["nonneg"]
    out = H.nonneg_on([Fraction(1), Fraction(-1)], (Fraction(0), True, inf, False))
    assert not out["nonneg"] and U_ev([Fraction(1), Fraction(-1)], out["counterexample"]["x"]) < 0
    out = H.nonneg_on([Fraction(0), Fraction(1)], (inf, False, Fraction(1), True))
    assert not out["nonneg"] and out["counterexample"]["x"] < 0
    pos = (Fraction(0), False, inf, False)
    assert H._covered(pos, [H.parse_interval("(0, 1]"), H.parse_interval("[1, inf)")]) is None
    assert H._covered(pos, [H.parse_interval("(0, 1)"), H.parse_interval("(1, inf)")]) == 1
    assert H._covered(pos, [H.parse_interval("(0, 1]")]) is not None


def U_ev(p, x):
    from physverify.schemes import univariate
    return univariate.ev(p, x)


# ---------------------------------------------------------------- the example specs and the registry

EXPECTED = {"monotone-flux-class": "VERIFIED", "broken-monotone-flux-class-wide-cfl": "REFUTED",
            "sweby-region-class": "VERIFIED", "van-leer-limiter-class": "VERIFIED",
            "broken-limiter-class-above-2": "REFUTED"}


def test_example_specs():
    got = {p.stem: schemes.check(schemes.load(p))["claims"][0]["verdict"]
           for p in sorted((ROOT / "benchmark/classes").glob("*.json"))}
    assert got == EXPECTED


def test_registry_meanings_are_the_lean_class_theorems():
    assert KINDS["tvd_monotone_class"]["meaning"] == H.LEAN_MONOTONE.rsplit(".", 1)[1]
    assert KINDS["tvd_limiter_class"]["meaning"] == H.LEAN_LIMITER.rsplit(".", 1)[1]
    lean = (ROOT / "lean/PhysVerify/Harten.lean").read_text()
    for name in (H.LEAN_MONOTONE, H.LEAN_LIMITER):
        assert f"theorem {name.rsplit('.', 1)[1]} " in lean


def test_posthoc_tvd_readings():
    """POST-HOC (benchmark/outside/posthoc_tvd.py): the three 'monotone => TVD' dev items read with
    tvd_monotone_class are VERIFIED as narrowed readings: MATCH without the narrowing rule, GAP with it."""
    import importlib.util
    s = importlib.util.spec_from_file_location("posthoc_tvd", ROOT / "benchmark/outside/posthoc_tvd.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    rows = m.table()
    assert [r["id"] for r in rows] == ["mfa_oslo_notes:14", "harten_1982_highres:02", "barsukow_uzh_notes:09"]
    for r in rows:
        assert r["instance verdict"] == "VERIFIED" and r["sentence verdict (rule)"] == "NOT_REFUTED"
        assert set(r["score"].values()) == {"MATCH"} and set(r["score under the narrowing rule"].values()) == {"GAP"}


# ---------------------------------------------------------------- the Lean replay of tvd_monotone_class
# The statement and proof text only (no Lean here); tests/test_lean.py compiles them.

CLASS_SPECS = [ROOT / "benchmark/classes/monotone-flux-class.json",
               ROOT / "benchmark/outside/posthoc_tvd/monotone-flux-class.json",
               ROOT / "benchmark/outside_v2/posthoc_tvd/monotone-flux-class.json",
               ROOT / "benchmark/outside_v3/specs/three-point-monotone-flux-class.json"]
SEARCH = ("linarith", "positivity", "polyrith", "simp", "norm_num", "decide", "omega", "aesop", "ring")
EQ_STRICT = ["a_lo > 0", "a_hi = L", "b_lo = -L", "b_hi < 0", "lam > 0", "lam*L <= 1/2"]


def _class_spec(*conditions):
    return {"name": "class", "named_claims": ["tvd_monotone_class"],
            "claims": {"tvd_monotone_class": {"conditions": list(conditions)}}}


def _fake_lean(monkeypatch, ok):
    """certify with Lean replaced by a recorder that accepts (or rejects) every theorem."""
    from physverify import lean_backend
    seen = []

    def batch(items, **kw):
        seen.extend(items)
        return {n: lean_backend.LeanResult(ok, set(lean_backend.STD_AXIOMS), "") for n, _, _ in items}
    monkeypatch.setattr(lean_backend, "check_batch", batch)
    return seen


def test_every_verified_class_spec_states_the_class_claim_in_lean():
    """Each dev spec with a VERIFIED tvd_monotone_class gets one Lean theorem: the class claim itself, with the
    spec's conditions as hypotheses, proven through the class theorem."""
    from physverify.schemes import lean_cert
    for path in CLASS_SPECS:
        spec = schemes.load(path)
        (r,) = schemes.check(spec)["checks"]
        assert r["status"] == "VERIFIED", path
        ((name, stmt, proof),) = lean_cert.class_obligations(spec, r, "s0")
        assert name == "s0_monotone_class"
        n = len(spec["claims"]["tvd_monotone_class"]["conditions"])
        head, tail = stmt.split("∀ (N : ℕ) [NeZero N] (F : ℝ → ℝ → ℝ), ")
        assert head.count(" → ") == n and head.startswith("∀ (") and "v_lam v_a_lo v_a_hi v_b_lo v_b_hi : ℝ), " in head
        assert tail == ("PhysVerify.Harten.FluxBounds F v_a_lo v_a_hi v_b_lo v_b_hi → ∀ u : ZMod N → ℝ, "
                        "PhysVerify.Harten.TV (PhysVerify.Harten.consStep F v_lam u) ≤ PhysVerify.Harten.TV u")
        assert H.LEAN_MONOTONE in proof


def test_class_statement_keeps_strict_and_equal_conditions():
    from physverify.schemes import lean_cert
    stmt = lean_cert.class_statement(_class_spec(*EQ_STRICT))
    assert stmt.startswith("∀ (v_L v_lam v_a_lo v_a_hi v_b_lo v_b_hi : ℝ), 0 < (v_a_lo) → "
                           "((-1 : ℝ) * v_L + v_a_hi) = 0 → (v_L + v_b_lo) = 0 → 0 < ((-1 : ℝ) * v_b_hi) → "
                           "0 < (v_lam) → 0 ≤ ((-1 : ℝ) * v_L * v_lam + ((1 : ℝ) / 2)) → ")


@pytest.mark.parametrize("conds", [STANDARD, ["a_lo >= 0", "b_hi <= 0", "lam >= 0", "lam*(a_hi - b_lo) <= 1"],
                                   EQ_STRICT,
                                   ["a_lo >= 0", "a_hi <= 3", "b_lo >= -2", "b_hi <= 0", "lam >= 0", "lam <= 1/7"]])
def test_lean_proof_carries_exactly_the_python_multipliers(conds):
    """The Lean proof of each target is one `linear_combination` whose coefficients are the certificate's
    multipliers, one term per multiplier and in its order (an equality row with the opposite sign, as the
    identity needs); each term's proof is the row the multiplier belongs to; no tactic that searches."""
    from physverify.schemes import lean_cert, lean_planner, poly as P
    spec = _class_spec(*conds)
    (r,) = schemes.check(spec)["checks"]
    assert r["status"] == "VERIFIED"
    C = lean_cert.class_layout(spec)
    products, rows = H.products(C["conds"]), lean_planner.class_rows(C)
    by_label = dict(zip((lab for lab, _, _ in products), rows, strict=True))
    proof = lean_planner.class_proof(spec, r)
    lines = [ln.strip()[2:] for ln in proof.splitlines() if ln.strip().startswith("· ")]
    assert len(lines) == 4 and all(ln.startswith("linear_combination ") for ln in lines)
    for (label, _), line in zip(H.monotone_targets(), lines, strict=True):
        cert = r["witness"]["farkas"][label]
        assert H.replay_farkas(spec["claims"]["tvd_monotone_class"], label, cert)
        terms = line[len("linear_combination "):].split(" + ")
        assert len(terms) == len(cert["multipliers"])
        for term, (row, y) in zip(terms, cert["multipliers"].items(), strict=True):
            kind, h, factor = by_label[row]
            y = Fraction(y)
            assert y > 0 or kind == "eq"
            assert term == (f"{lean_cert.rat(y)} * {h}" if kind == "le" else
                            f"{lean_cert.rat(-y)} * {factor} * {h}" if factor else f"{lean_cert.rat(-y)} * {h}")
    assert not any(t in proof.replace("linear_combination", "") for t in SEARCH), proof
    # the proof terms are the rows: a product row is mul_nonneg of its two conditions, an equality row its equality
    for (_, p, rel), (kind, h, _) in zip(products, rows, strict=True):
        assert (kind == "eq") == (rel == "=")
        if h.startswith("(mul_nonneg "):
            i, k = (int(x[1:]) for x in h[len("(mul_nonneg "):-1].split())
            assert p == P.mul(C["conds"][i][0], C["conds"][k][0])


def test_certify_labels_a_verified_class_only_when_lean_accepts(monkeypatch):
    from physverify.schemes import checks, lean_cert
    spec = schemes.load(CLASS_SPECS[0])
    for ok, label in ((True, lean_cert.LEAN), (False, checks.EXACT)):
        seen = _fake_lean(monkeypatch, ok)
        rep = schemes.check(spec)
        lean_cert.certify([(spec, rep)])
        assert [n for n, _, _ in seen] == ["s0_monotone_class"]
        (r,), (v,) = rep["checks"], rep["claims"]
        assert (r["status"], r["guarantee"], v["verdict"]) == ("VERIFIED", label, "VERIFIED")
        assert v["guarantee"] == (lean_cert.LEAN if ok else "exact")
        assert v.get("lean_check") == ("monotone_class" if ok else None)
        assert r["lean"] == ("1 theorems accepted" if ok else "not proven: s0_monotone_class")


@pytest.mark.parametrize("conds,status", [
    (STANDARD[:-1], "REFUTED"),                                   # the CFL condition dropped
    (STANDARD[:-1] + ["lam*(L1 + L2) <= 2"], "REFUTED"),          # twice the CFL bound
    (["lam*a_lo*b_hi >= 0"], "UNKNOWN"),
])
def test_no_lean_certificate_when_the_conditions_do_not_imply_the_targets(monkeypatch, conds, status):
    """A K that does not imply a target yields no Lean theorem at all (even with a Lean that would accept
    anything), and the verdict is what it was: REFUTED by its exact counterexample, or UNKNOWN."""
    from physverify.schemes import lean_cert
    seen = _fake_lean(monkeypatch, True)
    spec = _class_spec(*conds)
    rep = schemes.check(spec)
    before = [(r["status"], r["guarantee"]) for r in rep["checks"]]
    assert before[0][0] == status
    lean_cert.certify([(spec, rep)])
    assert seen == [] and [(r["status"], r["guarantee"]) for r in rep["checks"]] == before
    assert "lean" not in rep["checks"][0] and "lean_check" not in rep["claims"][0]
    assert not rep["claims"][0]["guarantee"].startswith("proven (Lean")


# ---- exact witnesses for holes found by the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc)

def test_mutation_forged_farkas_certificate_with_negative_remainder_is_rejected():
    """A certificate 'target = remainder + sum y_j row_j' proves target >= 0 only if the remainder is >= 0.
    Derived, on exactlp.replay directly: from x >= 0 the target x - 1/2 >= 0 does not follow (x = 0), and the only
    multiplier that matches the x terms is y = 1, which leaves the remainder -1/2: no certificate. The target
    x >= 0 itself has y = 1, remainder 0, and x + 1 >= 0 has remainder 1.
    Through replay_farkas, for the class a_hi <= L1, b_lo >= -L2, lam >= 0, lam (L1 + L2) <= 3/2 and the target
    lam (a_hi - b_lo) <= 1: the three rows 3/2 - lam L1 - lam L2, (L1 - a_hi) lam, (L2 + b_lo) lam sum to
    3/2 - lam a_hi + lam b_lo = (1 - lam a_hi + lam b_lo) + 1/2, so with all multipliers 1 the remainder is -1/2.
    The target is in fact false in the class (lam = 3/2, L1 = a_hi = 1, L2 = b_lo = 0 gives 3/2 > 1), so a
    replay that accepts this certificate accepts a proof of a false statement."""
    from physverify.schemes import exactlp
    x, conds = {"x": Fraction(1)}, [(Fraction(0), {"x": Fraction(1)}, ">=")]
    assert exactlp.replay(conds, (Fraction(-1, 2), x), ["x"], [Fraction(1)]) is None
    assert exactlp.replay(conds, (Fraction(-1), x), ["x"], [Fraction(1)]) is None
    assert exactlp.replay(conds, (Fraction(0), x), ["x"], [Fraction(1)]) == {"multipliers": [1], "remainder": 0}
    assert exactlp.replay(conds, (Fraction(1), x), ["x"], [Fraction(1)]) == {"multipliers": [1], "remainder": 1}
    wide = STANDARD[:-1] + ["lam*(L1 + L2) <= 3/2"]
    rows = ["-L1*lam - L2*lam + 3/2 >= 0", "(L1 - a_hi) * (lam) >= 0", "(L2 + b_lo) * (lam) >= 0"]
    assert set(rows) <= {lab for lab, _, _ in H.products([H.parse_condition(t) for t in wide])}    # not rejected for a label
    forged = {"remainder": "-1/2", "multipliers": {k: "1" for k in rows}}
    assert not H.replay_farkas({"conditions": wide}, "lam * (a_hi - b_lo) <= 1", forged)
    r, cfg = mono(*wide)
    assert r["status"] == "REFUTED" and H.replay_counterexample(r["witness"]["counterexample"], "monotone")


def test_mutation_denominator_root_beyond_the_coefficient_ratios_is_seen():
    """A bound of a piece must be defined on the piece. d(r) = 3r^3 - r^2 - r - 1 has d(1) = 3 - 1 - 1 - 1 = 0 and
    1 is in [3/4, inf), while every |c_i / c_n| is 1/3 < 3/4: the root lies beyond the coefficient ratios, and only
    the 1 + of the Cauchy bound (4/3 here) makes the search interval contain it. So `_no_root` is False on
    [3/4, inf) and True on [5/4, inf) (for r >= 5/4: 3r^3 - r^2 - r - 1 >= r^2 (3r - 1) - r - 1 > 0), and a class
    whose bound is 1/d^2 there is malformed: UNKNOWN, with the denominator named. Derived by hand."""
    d = [Fraction(-1), Fraction(-1), Fraction(-1), Fraction(3)]
    assert U_ev(d, Fraction(1)) == 0
    assert not H._no_root(d, (Fraction(3, 4), True, H.INF, False))
    assert H._no_root(d, (Fraction(5, 4), True, H.INF, False))
    r, _ = lim(pieces=[{"on": "(0, 3/4]", "lo": "0", "hi": "2*r"},
                       {"on": "[3/4, inf)", "lo": "0", "hi": "1/(3*r^3 - r^2 - r - 1)^2"}],
               zero_for_nonpositive_r=True, nu_max="1")
    assert r["status"] == "UNKNOWN" and "denominator" in r["detail"] and "not positive on [3/4, inf)" in r["detail"]


def test_mutation_class_with_no_condition_on_zero_to_one_is_refuted():
    """One piece [1, inf) with 0 <= phi <= 2, and phi = 0 for r <= 0: nothing bounds phi on (0, 1), so the class
    contains limiters outside Sweby's region there and is REFUTED by an exact counterexample (the first piece
    starts at 1, the uncovered gap ends there; the piece's upper end is infinite). The counterexample is not
    pinned: it is recomputed from its own fields by replay_counterexample, its phi value at a ratio in (0, 1)
    is above 2r, and TV grows."""
    r, cfg = lim(pieces=[{"on": "[1, inf)", "lo": "0", "hi": "2"}], zero_for_nonpositive_r=True, nu_max="1")
    assert r["status"] == "REFUTED"
    ce = r["witness"]["counterexample"]
    assert H.replay_counterexample(ce, "limiter", cfg) and Fraction(ce["TV(v)"]) > Fraction(ce["TV(u)"])
    assert any(0 < Fraction(k) < 1 and Fraction(y) > 2 * Fraction(k) for k, y in ce["phi at the ratios of the data"].items())


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_lp_ray_is_a_ray():
    """An unbounded answer of the LP names a point and a ray; by definition every point + L * ray (L >= 0) must
    stay feasible and the target must decrease along the ray. Checked here from the definition, on two LPs:
    min -2x - 2y over 2x + y >= 1 (unbounded: x -> inf), and min -x over x >= 1, y >= 2, x = y (unbounded along
    (1, 1), the only direction that keeps x = y)."""
    from fractions import Fraction as F
    from physverify.schemes import exactlp
    lps = [([(F(-1), {"x": F(2), "y": F(1)}, ">=")], (F(0), {"x": F(-2), "y": F(-2)})),
           ([(F(-1), {"x": F(1)}, ">="), (F(-2), {"y": F(1)}, ">="), (F(0), {"x": F(1), "y": F(-1)}, "=")], (F(0), {"x": F(-1)}))]
    for conds, target in lps:
        m = exactlp.minimize_affine(conds, target, ["x", "y"])
        assert m["status"] == "unbounded"
        for L in (0, 1, 7):
            pt = {v: m["point"][v] + L * m["ray"][v] for v in ("x", "y")}
            assert all(exactlp.holds(c, pt) for c in conds), (conds, L, pt)
        assert sum(c * m["ray"][v] for v, c in target[1].items()) < 0
    assert m["ray"]["x"] == m["ray"]["y"] > 0


def test_mutation_limiter_class_gap_refutation_uses_a_value_that_breaks_the_named_bound():
    """Pins behaviour (found by the mutation run, post hoc): where K leaves phi unbounded at some r <= 0, the
    refutation of 'phi(r) >= 0' is built with a negative phi there, and says so. Witness: Sweby's region on
    r > 0 with nothing stated for r <= 0, nu_max = 3/2. Derived by hand for u = [0, 0, 0, -1, 0, 0, 0, 0],
    nu = 3/2, phi(-1) = -1, phi(0) = 0: the only non-zero increments are Delta_2 = -1 and Delta_3 = 1, with
    ratios r_2 = 0 and r_3 = -1; nu (1 - nu)/2 = -3/8, so G_3 = (3/2)(-1) + (-3/8)(-1)(1) = -9/8 and every
    other G is 0. Then v_3 = -1 + 9/8 = 1/8 and v_4 = 0 - 9/8 = -9/8: TV(v) = 1/8 + 5/4 + 9/8 = 5/2 > 2."""
    from physverify.schemes import harten_class as H
    cfg = {"pieces": [{"on": "(0, 1]", "lo": "0", "hi": "2*r"}, {"on": "[1, inf)", "lo": "0", "hi": "2"}], "nu_max": "3/2"}
    r = H.limiter_class({"claims": {"tvd_limiter_class": cfg}})
    assert r["status"] == "REFUTED"
    assert "(r <= 0: phi(r) >= 0 fails at r = -1: phi(r) = -1) and one step at nu = 3/2 raises TV: 2 -> 5/2" in r["detail"]
    ce = r["witness"]["counterexample"]
    assert ce["phi at the ratios of the data"] == {"0": "0", "-1": "-1"}
    assert (ce["u"], ce["v"]) == (["0", "0", "0", "-1", "0", "0", "0", "0"], ["0", "0", "0", "1/8", "-9/8", "0", "0", "0"])
    assert H.replay_counterexample(ce, "limiter", cfg)
