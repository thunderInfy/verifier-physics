"""The class claim kinds added for v4: local_max_principle_monotone_class (harten_class.py), the existential forms
of the class kinds (class_exists.py), godunov_order_barrier and conservation_class (barrier.py). No Lean is run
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
    (("a_lo >= 0", "a_lo <= -1"), "UNKNOWN", "empty"),
    (("lam*a_lo*b_hi >= 0",), "UNKNOWN", "no exact counterexample"),
    (("sqrt(lam) >= 0",), "UNKNOWN", "sqrt"),
])
def test_max_principle_class_unknown(conds, status, why):
    r = maxp(*conds)
    assert r["status"] == status and why in r["detail"], r["detail"]


def test_empty_class_verdict_is_one_constant():
    """An empty class is ill-posed; on this branch the verdict is UNKNOWN, read from harten_class.EMPTY_CLASS (the
    one line to change when MALFORMED exists)."""
    assert H.EMPTY_CLASS == "UNKNOWN"
    assert maxp("a_lo >= 0", "a_lo <= -1")["status"] == H.EMPTY_CLASS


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
