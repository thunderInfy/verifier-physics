"""research/muscl-hancock/GODUNOV_LIMIT.md: the exact identities, both failing families, the proof's inequalities on samples."""
import hashlib
import importlib.util
import re
from fractions import Fraction as Fr
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "research" / "muscl-hancock"
TEXT = (HERE / "GODUNOV_LIMIT.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("godunov_limit_under_test", HERE / "godunov_limit.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_identities_and_quoted_values(script):
    ids = script.identities()
    assert ids["factor"] == {(6, 3, 0): Fr(1, 256)} and "λ⁶θ³Q(λ, θ)/256" in TEXT
    cross = ids["cross"][0]
    assert f"{float(cross):.6f}" == "1.521368"
    for theta, value in ((Fr(5, 4), "0.987822"), (Fr(3, 2), "0.960093"), (cross, "0.957265")):
        assert f"{float(script.limit(theta)[0]):.6f}" == value and value in TEXT


def test_a_wrong_quartic_is_refused(script, monkeypatch):
    monkeypatch.setitem(script.Q_POLY, (1, 1, 0), Fr(47))
    with pytest.raises(AssertionError):
        script.identities()


def test_short_form_solves_the_quartic(script, monkeypatch):
    assert script.short_form_identity() == 24 and "4·3 + 3·4 = 24" in TEXT
    right = script.short_form
    monkeypatch.setattr(script, "short_form", lambda t: (right(t)[0], right(t)[1] + Fr(1, 100)))
    with pytest.raises(AssertionError):
        script.short_form_identity()


def test_short_form_gives_beta(script):
    assert script.short_form(Fr(0)) == (1, 1) == script.beta(Fr(1))
    assert script.short_form(Fr(1, 4))[0] == Fr(575, 272) > 2 and "575/272" in TEXT
    for theta in (Fr(11, 10), Fr(5, 4), Fr(3, 2), Fr(7, 4), Fr(2)):
        t0, _ = script.bisect(lambda t: script.short_form(t)[0] - theta, Fr(0), Fr(1, 4))
        assert abs(script.short_form(t0)[1] - script.beta(theta)[0]) < Fr(1, 10**15)


def test_beta_is_the_first_lam_where_the_maximum_reaches_one(script):
    """Independent of the quartic: maximum of lam g(d) over a grid in d, just below and just above beta."""
    grid = [Fr(n, 1000) for n in range(501)]
    for theta in (Fr(21, 20), Fr(5, 4), Fr(3, 2), Fr(7, 4)):
        lo, hi = script.beta(theta)
        for lam in (lo * Fr(999, 1000), lo / 2):
            assert max(lam * script.g(d, theta, lam) for d in grid) < 1
        assert max(hi * Fr(1001, 1000) * script.g(d, theta, hi * Fr(1001, 1000)) for d in grid) > 1


def test_both_families_overshoot_just_above_the_limit(script):
    rows = script.necessity()
    assert len(rows) == 13 and "13 values of θ" in TEXT
    assert {name for _, _, name, _, _ in rows} == {"A", "B"}


def test_proof_inequalities_on_samples(script):
    cases = script.sampled()
    assert set(cases) == {"U0", "U1", "U2", "U3", "U4", "U5", "D0", "D1", "D2", "D3", "D4"}


def test_the_checks_can_fail(script):
    """Above the limit the two steps that use beta and 4 - 2 theta must break."""
    theta, lam = Fr(3, 2), Fr(97, 100)
    data = max((script.family_a(theta, Fr(n, 1000)) for n in range(1, 300)), key=lambda x: script.step(x, theta, lam))
    with pytest.raises(AssertionError):
        script.lemma_u(data, theta, lam)
    with pytest.raises(AssertionError):
        script.lemma_u(script.family_b(Fr(7, 4), Fr(27, 100)), Fr(7, 4), Fr(3, 5))


def test_examples_in_the_note(script):
    assert script.dropped_term_fault() == Fr(-3, 4)                        # -1 + lam/2 at lam = 1/2, above the maximum -1
    data, share = script.size_example()
    assert data == [1, 1, Fr(157, 200), Fr(7, 50), Fr(7, 50)] and f"{float(share):.2%}" == "1.41%"


def test_the_lean_record_is_about_the_current_file():
    """Without Lean: the recorded run is of this text, which has no shortcut and only the standard axioms."""
    text = (HERE / "lean/GodunovLimit.lean").read_text(encoding="utf-8")
    record = (HERE / "lean/GodunovLimit.check.txt").read_text(encoding="utf-8")
    assert f"file sha256: {hashlib.sha256(text.encode()).hexdigest()}\n" in record and "exit status 0; no errors" in record
    assert not re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern)\b", text)
    assert "theorem exact_limit : ExactLimit := by" in text
    printed = re.findall(r"^#print axioms (\S+)$", text, re.M)
    assert len(printed) == 3 and all(
        f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n" in record for name in printed)
