"""Tests of the closed-implication check (RULES.md): synthetic inputs only, nothing from key.json.

The abstraction / matcher / class tests run without Lean; the Lean test (the synthetic pairs through the committed
battery) is skipped unless Mathlib is built in lean/.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A = _load("abstract", HERE / "abstract.py")
S = _load("implication_synthetic", HERE / "synthetic.py")
R = _load("implication_run", HERE / "run.py")
T = A.T

LEAN_READY = (ROOT / "lean" / ".lake" / "packages" / "mathlib").is_dir()
PAIRS = {p[0]: p for p in S.PAIRS}


def ref_of(text, check="positivity"):
    return {"statement": text, "lean_check": check}


# ---------------------------------------------------------------- abstraction and matcher (no Lean)

def test_at_least_eight_pairs_and_every_brief_case():
    assert len(S.PAIRS) >= 8
    assert len(PAIRS) == len(S.PAIRS)
    for name in ("relabel-mirror", "rescale-with-range", "rescale-without-range", "doubled-inputs-tvd",
                 "dropped-negation", "empty-range-plant", "vacuous-plant", "flux-constant-edit"):
        assert name in PAIRS


def test_pairs_not_from_the_key():
    key = SR / "key" / "key.json"
    if not key.exists():
        pytest.skip("no key")
    texts = {i["statement"] for i in json.loads(key.read_text())["items"]}
    for _, ref, plant, *_ in S.PAIRS:
        assert ref not in texts and plant not in texts


@pytest.mark.parametrize("name", sorted(PAIRS))
def test_pairs_build_as_expected(name):
    b = S.built(PAIRS[name])
    if PAIRS[name][5] == A.EDIT_INSIDE:
        assert b["class"] == A.EDIT_INSIDE
    else:
        assert set(b["obligations"]) == set(A.OBLIGATIONS)


def test_reference_site_body_becomes_opaque_function_of_params_and_stencil():
    t = A.prepare(S.fa(S.RNG1, S.NC, S.UPW), ref_of(""), None)
    ref_h, specs = A.abstract_reference(t)
    assert [sp["head"] for sp in specs] == ["NonnegComb"]
    assert specs[0]["params"] == ["lam"]
    assert "(H1 lam (w 0) (w 1) (w 2) (w 3) (w 4))" in T.pr(ref_h)
    assert "(1 : ℝ)" in T.pr(ref_h)                       # the range stays concrete


def test_sigma_of_relabelling_and_rescaling():
    for name, want in (("relabel-mirror", {"um1": "up1", "up1": "um1", "u0": "u0", "lam": "lam"}),
                       ("rescale-with-range", {"lam": "(lam / (2 : ℝ))"})):
        _, ref, plant, check, a, _ = PAIRS[name]
        _, specs = A.abstract_reference(A.prepare(ref, ref_of(ref, check), a))
        _, sigmas = A.abstract_plant(A.prepare(plant, ref_of(ref, check), a), specs)
        got = {T.pr(k) if k[0] == "id" else T.pr(k): T.pr(v) for k, v in sigmas[0].items()}
        for k, v in want.items():
            assert got[k] == v


def test_inconsistent_binding_is_an_edit():
    ref = S.fa(S.RNG1, S.NC, S.UPW)
    plant = S.fa(S.RNG1, S.NC, "(w 2) - lam * ((w 3) - (w 1))")     # w 2 would meet w 2 and w 3
    assert A.build(plant, ref, ref_of(ref), None)["class"] == A.EDIT_INSIDE


def test_literal_scaling_of_the_whole_update_is_an_edit():
    ref = S.fa(S.RNG1, "PhysVerify.Scheme.TVD", S.UPW)
    plant = S.fa(S.RNG1, "PhysVerify.Scheme.TVD", f"(2 : ℝ) * ({S.UPW})")
    assert A.build(plant, ref, ref_of(ref), None)["class"] == A.EDIT_INSIDE


def test_no_algebra_a_commuted_product_is_an_edit():
    ref = S.fa(S.RNG1, S.NC, S.UPW)
    plant = S.fa(S.RNG1, S.NC, "(w 2) - ((w 2) - (w 1)) * lam")
    assert A.build(plant, ref, ref_of(ref), None)["class"] == A.EDIT_INSIDE


def test_value_may_not_capture_a_local_binder():
    ref = S.fa(S.RNG1, S.NC, "if (∃ k : ℝ, k = lam) then (w 2) else (w 1)")
    plant = S.fa(S.RNG1, S.NC, "if (∃ k : ℝ, k = k) then (w 2) else (w 1)")
    b = A.build(plant, ref, ref_of(ref), None)
    assert b["class"] == A.EDIT_INSIDE and "capture" in b["reason"]


def test_stencil_read_other_than_as_atoms_fails_the_abstraction():
    ref = S.fa(S.RNG1, S.NC, "(w 2) - lam * ((w 2) - (w (1 + 0)))")
    b = A.build(ref, ref, ref_of(ref), None)
    assert b["class"] == A.ABSTRACTION_FAILED and "reads its stencil" in b["reason"]


def test_reference_without_a_scheme_lambda_fails_the_abstraction():
    ref = "¬ (∀ (lam : ℝ), 0 < lam → ∀ uL uR : ℝ, 0 ≤ (uL - uR) * lam)"
    b = A.build(ref, ref, ref_of(ref, "entropy"), None)
    assert b["class"] == A.ABSTRACTION_FAILED and "no scheme site" in b["reason"]


def test_different_predicate_fails_the_abstraction():
    ref = S.fa(S.RNG1, S.NC, S.UPW)
    plant = S.fa(S.RNG1, "PhysVerify.Scheme.TVD", S.UPW)
    b = A.build(plant, ref, ref_of(ref), None)
    assert b["class"] == A.ABSTRACTION_FAILED and "not the reference's" in b["reason"]


def test_nu_needs_a():
    _, ref, plant, check, _, _ = PAIRS["nu-plant-n2"]
    b = A.build(plant, ref, ref_of(ref, check), None)
    assert b["class"] == A.ABSTRACTION_FAILED and "N2" in b["reason"]
    assert "obligations" in A.build(plant, ref, ref_of(ref, check), Fraction(2))


def test_conserves_scalar_binders_lifted_by_n1_before_matching():
    b = S.built(PAIRS["conserves-scalar-binders"])
    main = b["obligations"]["main"]
    assert main.count("(H1 lam (qm2 0) (qm1 0) (q0 0) (qp1 0) (qp2 0))") == 2


def test_opaque_name_fresh_against_the_statements():
    ref = S.fa(S.RNG1, S.NC, S.UPW).replace("lam", "H1")
    b = A.build(ref, ref, ref_of(ref), None)
    assert "(∀ (H1' :" in b["obligations"]["main"]


def test_classify():
    p, r = "proved", "rejected"
    assert A.classify({"main": p, "vacuity": p, "converse": p}) == (A.VACUOUS, False)
    assert A.classify({"main": p, "vacuity": r, "converse": p}) == (A.PROVED, True)
    assert A.classify({"main": "proved at 8000000", "vacuity": r, "converse": "timeout"}) == (A.PROVED, False)
    assert A.classify({"main": "heartbeat", "vacuity": r, "converse": p}) == ("not shown: heartbeat", False)
    assert A.classify({"main": "timeout", "vacuity": r, "converse": r}) == ("not shown: timeout", False)


def test_class_wording_never_claims_a_meaning_change():
    for c in A.CLASSES:
        for bad in ("not ambiguous", "meaning-changing", "genuine"):
            assert bad not in c
    rules = (HERE / "RULES.md").read_text()
    for c in A.CLASSES:
        assert f"`{c}`" in rules
    assert A.BATTERY in rules


def _implication_json(tmp_path, classes):
    rows = [{"item_id": i, "class": c} for i, c in classes.items()]
    p = tmp_path / "implication.json"
    p.write_text(json.dumps({"target_ids": list(classes), "targets": rows}))
    return p


def test_drop_ambiguous(tmp_path):
    p = _implication_json(tmp_path, {"C01": A.PROVED, "C02": A.EDIT_INSIDE, "C03": A.VACUOUS})
    assert A.drop_ambiguous({"C01", "C02", "C03", "K9"}, p) == {"C02", "C03", "K9"}


def test_drop_ambiguous_fails_closed(tmp_path):
    p = tmp_path / "implication.json"
    p.write_text(json.dumps({"target_ids": ["C01", "C02"], "targets": [{"item_id": "C01", "class": A.PROVED}]}))
    with pytest.raises(KeyError):
        A.drop_ambiguous({"C01", "C02"}, p)
    with pytest.raises(FileNotFoundError):
        A.drop_ambiguous({"C01"}, tmp_path / "none.json")


# ---------------------------------------------------------------- run.py, with a fake runner (no Lean)

def test_run_is_resumable_and_writes_outputs(tmp_path):
    items = []
    refs = {}
    for n, (name, ref, plant, check, a, _) in enumerate(S.PAIRS):
        uk = f"unit{n}"
        refs[uk] = ref_of(ref, check)
        items.append({"kind": "target", "item_id": f"X{n:02d}", "run": "pilot", "atom": "Q", "stratum": "s",
                      "truth": "T", "slot": "body", "unit_key": uk, "statement": plant})
    items.append({"kind": "control", "item_id": "K01"})
    key = tmp_path / "key.json"
    key.write_text(json.dumps({"items": items}))
    a_by = {f"unit{n}": {"params": {"a": str(p[4])}} if p[4] else {} for n, p in enumerate(S.PAIRS)}
    calls = []

    def fake(batch, heartbeats, timeout=None, log=None, stats=None):
        calls.append(len(batch))
        return {name: name.endswith("_main") for name, _, _ in batch}

    pin = {"fake": "pin"}
    out = tmp_path / "out"
    assert R.main(["--targets", str(key), "--out", str(out)], runner=fake, inputs=(refs, a_by.get), pin=pin) == 0
    n_sent = sum(calls)
    data = json.loads((out / "implication.json").read_text())
    assert len(data["targets"]) == len(S.PAIRS) and data["pin"] == pin
    cls = {r["item_id"]: r["class"] for r in data["targets"]}
    assert cls["X08"] == A.EDIT_INSIDE and cls["X00"] == A.PROVED
    assert (out / "IMPLICATION.md").read_text().startswith("# Closed-implication")
    assert "implication.json" in (out / "SHA256SUMS").read_text()
    assert A.drop_ambiguous({"X00", "X08", "K01"}, out / "implication.json") == {"X08", "K01"}
    R.main(["--targets", str(key), "--out", str(out)], runner=fake, inputs=(refs, a_by.get), pin=pin)
    assert sum(calls) == n_sent                           # resumed: nothing sent again


# ---------------------------------------------------------------- Lean

@pytest.mark.lean
@pytest.mark.skipif(not LEAN_READY, reason="needs Mathlib built in lean/ (lake exe cache get)")
def test_synthetic_pairs_in_lean_match_the_committed_table():
    rows = S.run_lean()
    table = (HERE / "SYNTHETIC.md").read_text()
    for r in rows:
        assert f"| {r['name']} | {r['expected']} | {r['class']} |" in table, r
