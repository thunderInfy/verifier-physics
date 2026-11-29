"""The printed positivity claim is read back from the Lean statement that was checked
(physverify/schemes/lean_readback.py). Before: the printed range came from the spec, the statement was built
separately, and halving the upper bound inside the statement left "[0, 1]" printed beside "proven (Lean)".
Now a statement that does not say what the spec claims earns no Lean label. No Lean runs here: a fake Lean
accepts every theorem, which is exactly the situation the read-back is for."""
import copy
import importlib.util
import json
import re
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import lean_backend, schemes
from physverify.schemes import bench, checks, lean_cert, lean_readback as RB

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "scheme-claims"
MEASURED = PAPER / "lean_measured_991f974.json"      # a run on the Lean machine, before the read-back existed


def _accept_everything(monkeypatch):
    def run(src, timeout):
        names = re.findall(r"^theorem (\w+) :", src, re.M)
        return True, "".join(f"'{n}' depends on axioms: [propext, Classical.choice, Quot.sound]\n" for n in names)
    monkeypatch.setattr(lean_backend, "_run", run)


def _certified(path="schemes/advection-upwind.json", **claims):
    spec = schemes.load(ROOT / path)
    spec = {**spec, "claims": {**spec["claims"], **claims}}
    rep = schemes.check(spec)
    lean_cert.certify([(spec, rep)])
    return spec, rep, {r["check"]: r for r in rep["checks"]}["positivity"]


def test_read_back_recovers_range_speed_and_negation_from_the_text():
    stmt = ("∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ ((1 : ℝ) / 2) → "
            "PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((w 2) - (w 1)))))")
    assert RB.positivity(stmt) == {"negated": False, "a": F(1), "lo": F(0), "hi": F(1, 2)}
    assert RB.positivity(f"¬ ({stmt})") == {"negated": True, "a": F(1), "lo": F(0), "hi": F(1, 2)}
    other = stmt.replace("(0 : ℝ) ≤ ((1 : ℝ) * lam)", "((-3 : ℝ) / 4) ≤ (((-5 : ℝ) / 2) * lam)") \
                .replace("((1 : ℝ) * lam) ≤", "(((-5 : ℝ) / 2) * lam) ≤")
    assert RB.positivity(other) == {"negated": False, "a": F(-5, 2), "lo": F(-3, 4), "hi": F(1, 2)}


@pytest.mark.parametrize("edit", [
    lambda s: s.replace("0 < lam → ", ""),                                          # lam > 0 dropped
    lambda s: s.replace("0 < lam", "0 ≤ lam"),
    lambda s: s.replace(" ≤ ((1 : ℝ) / 2) → ", " < ((1 : ℝ) / 2) → "),              # a strict bound
    lambda s: s.replace("(0 : ℝ) ≤ ((1 : ℝ) * lam)", "(0 : ℝ) ≤ ((2 : ℝ) * lam)"),  # two different multiples
    lambda s: s.replace("(0 : ℝ) ≤ ((1 : ℝ) * lam) → ", ""),                        # the lower bound dropped
    lambda s: s.replace("0 < lam → ", "0 < lam → 0 < lam → "),                      # an extra hypothesis
    lambda s: s.replace("∀ lam : ℝ", "∀ lam mu : ℝ"),
    lambda s: s.replace("NonnegComb", "TVD"),
    lambda s: s.replace("PhysVerify.Scheme.NonnegComb (fun", "True ∨ PhysVerify.Scheme.NonnegComb (fun"),
    lambda s: s.replace("((1 : ℝ) / 2)", "((1 : ℝ) / 0)"),
    lambda s: s + " ∨ True",
    lambda s: "¬ " + s,                                                            # a negation of the head only
])
def test_another_shape_is_unreadable(edit):
    stmt = ("∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ ((1 : ℝ) / 2) → "
            "PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => ((w 2) - (lam * ((w 2) - (w 1)))))")
    assert edit(stmt) != stmt
    with pytest.raises(RB.Unreadable):
        RB.positivity(edit(stmt))


def test_unmodified_statement_is_read_back_and_the_label_upgrades(monkeypatch):
    """Fake Lean accepts: positivity becomes "proven (Lean)", and the printed claim and the line under it carry
    the range read back from the statement (here the spec's own, [0, 1])."""
    _accept_everything(monkeypatch)
    spec, rep, r = _certified()
    assert (r["status"], r["guarantee"], r["lean"]) == (checks.VERIFIED, lean_cert.LEAN, "1 theorems accepted")
    assert r["claim"] == checks.positivity(spec)["claim"] == checks.positivity_claim(F(0), F(1))
    assert r["read_back"] == ("Lean statement s0_positivity_0, read back: for all lam > 0 with nu = 1*lam in [0, 1], "
                              "the update is a non-negative combination of its stencil values")
    assert RB.DISAGREES not in r["detail"]
    text = schemes.render(spec, rep)
    assert "(positivity, proven (Lean)) positivity: every coefficient c_k(nu) >= 0 for nu = a*dt/dx in [0, 1]\n    Lean statement" in text
    claim = {v["claim"]: v for v in rep["claims"]}["positive_under_cfl"]
    assert (claim["verdict"], claim["guarantee"], claim["lean_check"]) == ("VERIFIED", lean_cert.LEAN, "positivity")


def test_refuted_claim_is_read_back_as_a_negation(monkeypatch):
    _accept_everything(monkeypatch)
    spec, rep, r = _certified("schemes/broken-advection-downwind.json")
    assert (r["status"], r["guarantee"]) == (checks.REFUTED, lean_cert.LEAN)
    assert r["read_back"].startswith("Lean statement s0_positivity_0, read back: it is not the case that for all lam > 0")
    # the same statement without its negation would not be this verdict's claim
    stmt = lean_cert.obligations(spec, checks.positivity(spec), "s0")[0][1]
    assert RB.positivity_disagreement(spec, True, stmt)[1] == ""
    assert "negation" in RB.positivity_disagreement(spec, False, stmt)[1]


def _halved_upper_bound(monkeypatch):
    """The outside test's edit: hi -> hi/2 inside the emitted statement, everything else as it is."""
    build = lean_cert.positivity_statement

    def halved(spec, L):
        lo, hi = spec["claims"]["positive_cfl"]
        return build({**spec, "claims": {**spec["claims"], "positive_cfl": [lo, str(F(hi) / 2)]}}, L)
    monkeypatch.setattr(lean_cert, "positivity_statement", halved)


def test_halved_upper_bound_in_the_statement_is_caught(monkeypatch):
    """Lean (fake) accepts the weaker statement, as the real one would. The guarantee is not upgraded, the
    detail names the disagreement, the printed claim is not presented as proven, and no verdict moves."""
    spec = schemes.load(ROOT / "schemes/advection-upwind.json")
    before = schemes.check(spec)
    _accept_everything(monkeypatch)
    _halved_upper_bound(monkeypatch)
    spec, rep, r = _certified()
    stmt = lean_cert.obligations(spec, checks.positivity(spec), "s0")[0][1]
    assert "≤ ((1 : ℝ) / 2) → " in stmt                                 # the statement Lean got is on [0, 1/2]
    assert (r["status"], r["guarantee"]) == (checks.VERIFIED, checks.EXACT)
    assert "statement read-back disagrees (a bug in lean_cert.py)" in r["detail"]
    assert "upper end of the range: the statement has 1/2, the spec 1" in r["detail"]
    assert r["lean"].startswith("1 theorems accepted; statement read-back disagrees (a bug in lean_cert.py)")
    assert "read_back" not in r and r["claim"].endswith("in [0, 1]")
    text = schemes.render(spec, rep)
    assert "(positivity, proven (Lean))" not in text and f"(positivity, {checks.EXACT})" in text
    claim = {v["claim"]: v for v in rep["claims"]}["positive_under_cfl"]
    assert claim["guarantee"] == "exact" and "lean_check" not in claim
    assert [(v["claim"], v["verdict"]) for v in rep["claims"]] == [(v["claim"], v["verdict"]) for v in before["claims"]]
    assert [(x["check"], x["status"]) for x in rep["checks"]] == [(x["check"], x["status"]) for x in before["checks"]]
    # the other checks of the spec are untouched by the disagreement
    g = {x["check"]: x["guarantee"] for x in rep["checks"]}
    assert g["conservation"] == g["consistency"] == lean_cert.LEAN


@pytest.mark.parametrize("edit, what", [
    (lambda s: s.replace("(0 : ℝ) ≤ ((1 : ℝ) * lam)", "((1 : ℝ) / 4) ≤ ((1 : ℝ) * lam)"), "lower end of the range"),
    (lambda s: s.replace("((1 : ℝ) * lam)", "((2 : ℝ) * lam)"), "a in nu = a*lam"),
    (lambda s: f"¬ ({s})", "negation"),
    (lambda s: s.replace("0 < lam → ", ""), "not readable"),
])
def test_other_edits_of_the_statement_are_caught(monkeypatch, edit, what):
    _accept_everything(monkeypatch)
    build = lean_cert.positivity_statement
    monkeypatch.setattr(lean_cert, "positivity_statement", lambda spec, L: (edit(build(spec, L)[0]), "", []))
    spec, rep, r = _certified()
    assert r["guarantee"] == checks.EXACT and RB.DISAGREES in r["detail"] and what in r["detail"]
    assert {v["claim"]: v for v in rep["claims"]}["positive_under_cfl"]["verdict"] == "VERIFIED"


def test_a_disagreement_is_flagged_even_when_lean_rejects(monkeypatch):
    monkeypatch.setattr(lean_backend, "_run", lambda src, t: (False, "Lean not available"))
    _halved_upper_bound(monkeypatch)
    _, _, r = _certified()
    assert r["guarantee"] == checks.EXACT and RB.DISAGREES in r["lean"] and r["lean"].startswith("not proven: ")


def _measure_lean():
    spec = importlib.util.spec_from_file_location("measure_lean", PAPER / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_positivity_theorem_files_are_byte_identical_to_the_measured_run():
    """The read-back changes no theorem: for every spec the paper counts that states a positivity theorem (the
    example specs, our benchmark, the dev readings of the outside benchmark), the file the judge writes now for
    it has the sha recorded in the run measured before this module existed. So that run can still be carried
    (measure_lean.py carry), and each statement reads back as its spec's claim."""
    ml = _measure_lean()
    store = json.loads(MEASURED.read_text())
    specs = [(str(p.relative_to(ROOT)), schemes.load(p)) for p in ml.scheme_paths()]
    B = ROOT / "benchmark" / "scheme-claims"
    specs += [(f"benchmark/scheme-claims {k}", s)
              for k, s in ml.bench_specs(B, json.loads((B / "claims.json").read_text()), bench.components)]
    rd = ml.run_dev()
    specs += [(f"benchmark/outside {k}", s) for k, s in ml.bench_specs(rd.SPECS, rd.load(), rd.components)]
    seen = set()
    for uid, spec in specs:
        if "positive_cfl" not in spec.get("claims", {}):
            continue
        r = checks.positivity(spec)
        if r["status"] not in (checks.VERIFIED, checks.REFUTED):
            continue
        ((name, stmt, proof),) = lean_cert.obligations(spec, r, "s0")
        text = (f"import PhysVerify.Scheme\nopen PhysVerify PhysVerify.Scheme\n\n{lean_cert.PREAMBLE}\n"
                + lean_backend._theorem(name, stmt, proof) + "\n")
        assert dict(store["specs"][uid]["theorems"])[name] == ml.sha(text), uid
        assert store["theorems"][ml.sha(text)]["status"] == "accepted", uid
        said, differs = RB.positivity_disagreement(spec, r["status"] == checks.REFUTED, stmt)
        assert differs == "" and [said["lo"], said["hi"]] == [F(x) for x in spec["claims"]["positive_cfl"]], uid
        seen.add(uid)
    measured = {uid for uid, s in store["specs"].items() if any(n == "s0_positivity_0" for n, _ in s["theorems"])}
    assert seen == measured and len(seen) == 19
