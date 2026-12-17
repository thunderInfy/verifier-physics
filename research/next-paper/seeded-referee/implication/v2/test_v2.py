"""Tests of implication rule v2 (v2/RULES.md; PREREG.md, Amendment 5): synthetic pairs only, nothing from key.json.

The printing, plan and run tests run without Lean (a fake runner); the Lean test (the pairs through the fixed
equivalence tactic, the elaboration check and v1's battery) is skipped unless Mathlib is built in lean/, and is
deselected in the merge gate's wrapper (tests/test_seeded_implication.py).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
SR = V1.parent
ROOT = HERE.parents[4]


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


A = _load("abstract", V1 / "abstract.py")
R = _load("implication_run", V1 / "run.py")
RV = _load("implication_v2_run", HERE / "run_v2.py")
PR = RV.PR
T = A.T

LEAN_READY = (ROOT / "lean" / ".lake" / "packages" / "mathlib").is_dir()

NC = "PhysVerify.Scheme.NonnegComb"
UPW = "(w 2) - lam * ((w 2) - (w 1))"
RNG1 = "(0 : ℝ) ≤ lam → lam ≤ (1 : ℝ)"


def fa(rng: str, body: str, binder: str = "w : Fin 5 → ℝ", pred: str = NC) -> str:
    return f"∀ lam : ℝ, {rng} → {pred} (fun {binder} => {body})"


def nu_ref(pred=NC):
    return f"¬ (∀ nu : ℝ, (0 : ℝ) ≤ nu → nu ≤ (1 : ℝ) → {pred} (fun w : Fin 5 → ℝ => (w 2) - nu * ((w 2) - (w 1))))"


NU_PLANT = f"∃ nu : ℝ, (0 : ℝ) ≤ nu ∧ nu ≤ (1 : ℝ) ∧ ¬ {NC} (fun w : Fin 5 → ℝ => (w 2) - nu * ((w 2) - (w 1)))"
CONS_REF = ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) "
            "(fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ((q0 0) - lam * ((q0 0) - (qm1 0))) - (q0 0))")
CONS_PLANT = ("∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) "
              "(fun a b c d e => (c - lam * (c - b)) - c)")
HALF_RNG = "(0 : ℝ) < (1 : ℝ) / 2"                 # true in ℝ; printed bare, it is false in ℕ

# (name, reference, plant, the reference's lean_check, a, the steps (reference; plant), what the pair is about)
PAIRS = [
    ("p1-real", fa(RNG1, "(w 2) - (lam / (2 : ℝ)) * ((w 2) - (w 1))"),
     fa(RNG1, "(w 2) - (lam / 2) * ((w 2) - (w 1))"), "positivity", None,
     (["P1"], ["P1"]), "v1 edit inside; printed alike; proved"),
    ("p1-fraction", fa(RNG1, "(w 2) - (((3 : ℝ) / 2) * lam) * ((w 2) - (w 1))"),
     fa(RNG1, "(w 2) - (((3 / 2) : ℝ) * lam) * ((w 2) - (w 1))"), "positivity", None,
     (["P1"], ["P1"]), "v1 edit inside; printed alike; proved"),
    ("p1-nat", fa(RNG1, "(w 2) - lam * (((w 2) ^ (2 : ℕ)) - ((w 1) ^ (2 : ℕ)))"),
     fa(RNG1, "(w 2) - lam * (((w 2) ^ 2) - ((w 1) ^ 2))"), "positivity", None,
     (["P1"], ["P1"]), "v1 edit inside; printed alike; proved"),
    ("p2-one-mul", fa(RNG1, "(w 2) - lam * (((1 : ℝ) * (w 2)) - (w 1))"),
     fa(RNG1, UPW), "positivity", None,
     (["P2", "P1"], ["P1"]), "v1 edit inside; printed alike; proved"),
    ("p3-exists-nu", nu_ref(), NU_PLANT, "positivity", Fraction(1),
     (["P2", "P1"], ["P3", "P2", "P1"]), "v1 edit inside (nu read as is); P3 as N2; proved"),
    ("p3-exists-nu-a2", nu_ref(), NU_PLANT, "positivity", Fraction(2),
     (["P1"], ["P3", "P1"]), "a = 2: the plant step is a rescaling the tactic does not prove; keeps v1"),
    ("p4-untyped", fa(RNG1, UPW), fa(RNG1, UPW, binder="w"), "positivity", None,
     (["P1"], ["P4", "P1"]), "v1 abstraction failed (untyped binder); P4 types it; proved"),
    ("meaning-change", fa(HALF_RNG, "(w 2) - (lam / (2 : ℝ)) * ((w 2) - (w 1))"),
     fa(HALF_RNG, "(w 2) - (lam / 2) * ((w 2) - (w 1))"), "positivity", None,
     (["P1"], ["P1"]), "P1 makes a real hypothesis a natural one (0 < 1 / 2 is false in ℕ); the equivalence is "
     "false; keeps v1"),
    ("binder-does-not-elaborate", CONS_REF, CONS_PLANT, "conservation", None,
     ([], ["P4"]), "P4 types scalar uses as Fin 1 → ℝ; does not elaborate; keeps v1"),
    ("identity", "∀ lam : ℝ, 0 ≤ lam → lam ≤ 1 → " + NC + " (fun w : Fin 5 → ℝ => (w 2) - lam * ((w 2) - (w 1)))",
     "∀ lam : ℝ, 0 ≤ lam → lam ≤ 1 → " + NC + " (fun v : Fin 5 → ℝ => (v 2) - lam * ((v 2) - (v 1)))",
     "positivity", None, ([], []), "no step applies; v1's class, nothing sent for printing"),
]
BY = {p[0]: p for p in PAIRS}


def ref_of(text, check="positivity"):
    return {"statement": text, "lean_check": check}


def planned(pair) -> dict:
    name, ref, plant, check, a, *_ = pair
    return PR.plan(plant, ref, ref_of(ref, check), a)


# ---------------------------------------------------------------- the pairs (no Lean)

def test_pairs_cover_the_brief():
    for name in ("p1-real", "p1-fraction", "p1-nat", "p2-one-mul", "p3-exists-nu", "p4-untyped", "meaning-change",
                 "binder-does-not-elaborate", "identity"):
        assert name in BY
    assert len(BY) == len(PAIRS)


def test_pairs_not_from_the_key():
    key = SR / "key" / "key.json"
    if not key.exists():
        pytest.skip("no key")
    texts = {i.get("statement") for i in json.loads(key.read_text())["items"]}
    for _, ref, plant, *_ in PAIRS:
        assert ref not in texts and plant not in texts


@pytest.mark.parametrize("name", sorted(BY))
def test_pair_steps(name):
    p = planned(BY[name])
    want_ref, want_plant = BY[name][5]
    if name == "identity":
        assert p["reason"] == PR.NOT_NEEDED and p["checks"] == {} and p["v2"] is None
        return
    assert p["printing"]["reference"]["steps"] == want_ref
    assert p["printing"]["plant"]["steps"] == want_plant
    assert set(p["checks"]) == ({"reference"} if want_ref else set()) | ({"plant"} if want_plant else set()) \
        | ({"binder"} if "P4" in want_plant else set())


@pytest.mark.parametrize("name", ["p1-real", "p1-fraction", "p1-nat", "p2-one-mul", "p3-exists-nu",
                                  "meaning-change"])
def test_v1_says_edit_inside_and_printing_makes_obligations(name):
    p = planned(BY[name])
    assert p["v1"]["class"] == A.EDIT_INSIDE
    assert set(p["v2"]["obligations"]) == set(A.OBLIGATIONS)


def test_untyped_site_binder_fails_v1_and_p4_types_it():
    p = planned(BY["p4-untyped"])
    assert p["v1"]["class"] == A.ABSTRACTION_FAILED and p["v1"]["reason"].startswith("plant")
    assert "(fun (w : ((Fin 5) → ℝ)) =>" in p["printing"]["plant"]["printed"]
    assert set(p["v2"]["obligations"]) == set(A.OBLIGATIONS)
    assert p["checks"]["binder"].count("→") >= 2


def test_p1_forms():
    for src, want in (("((2 : ℝ) * x)", "(2 * x)"), ("((2 : ℕ) + n)", "(2 + n)"),
                      ("(((3 : ℝ) / 2) * x)", "((3 / 2) * x)"), ("(((3 / 2) : ℝ) * x)", "((3 / 2) * x)"),
                      ("((x : ℝ) * y)", "((x : ℝ) * y)"), ("((2 : ℤ) * x)", "((2 : ℤ) * x)")):
        assert T.pr(PR.p1(T.parse(src))) == T.pr(T.parse(want)), src


def test_p2_forms():
    for src, want in (("((1 : ℝ) * (w 2))", "(w 2)"), ("((w 2) * (1 : ℝ))", "(w 2)"),
                      ("((1 : ℕ) * n)", "((1 : ℕ) * n)"), ("(1 * x)", "(1 * x)")):
        assert T.pr(PR.p2(T.parse(src))) == T.pr(T.parse(want))


def test_p3_needs_a_and_a_free_lam():
    t = T.parse(NU_PLANT)
    assert PR.p3(t, None) == t
    assert T.pr(PR.p3(t, Fraction(1))).startswith("(∃ (lam : ℝ)")
    used = T.parse(NU_PLANT.replace("(w 1)", "(w 1) + lam - lam"))
    assert PR.p3(used, Fraction(1)) == used


def test_decide():
    p = planned(BY["p4-untyped"])
    ok = {k: "proved" for k in p["checks"]}
    assert PR.decide(p, ok) == (True, None)
    assert PR.decide(p, ok | {"plant": "rejected"}) == (False, PR.UNPROVED)
    assert PR.decide(p, ok | {"binder": "rejected", "plant": "rejected"}) == (False, PR.NO_ELAB)
    assert PR.decide(planned(BY["identity"]), {}) == (False, PR.NOT_NEEDED)


def test_plan_is_deterministic():
    for pair in PAIRS:
        assert json.dumps(planned(pair), sort_keys=True, ensure_ascii=False) == \
            json.dumps(planned(pair), sort_keys=True, ensure_ascii=False)


def test_rules_name_the_tactics_and_reasons():
    rules = (HERE / "RULES.md").read_text()
    for s in (PR.EQUIV_TACTIC, PR.ELAB_TACTIC, PR.UNPROVED, PR.NO_ELAB, PR.NOT_NEEDED, A.BATTERY, RV.LABEL):
        assert s in rules, s
    for name in BY:
        assert f"| {name} |" in rules


def test_v1_modules_are_the_ones_imported():
    assert Path(PR.A.__file__).resolve() == (V1 / "abstract.py").resolve()
    assert Path(RV.R.__file__).resolve() == (V1 / "run.py").resolve()


def test_committed_report_is_the_committed_json_rendered():
    """IMPLICATION.md is run_v2.report on the committed implication.json (no Lean), and SHA256SUMS pins both."""
    import hashlib
    data = json.loads((HERE / "implication.json").read_text())
    refs, _ = RV.R.default_inputs()
    md = RV.report(data["targets"], data["pin"], claim_of=lambda uk: (refs.get(uk) or {}).get("claim"))
    assert (HERE / "IMPLICATION.md").read_text() == md
    sums = dict(reversed(line.split("  ", 1)) for line in (HERE / "SHA256SUMS").read_text().splitlines())
    for name in ("IMPLICATION.md", "implication.json"):
        assert sums[f"v2/{name}"] == hashlib.sha256((HERE / name).read_bytes()).hexdigest(), name
    assert data["label"] == RV.LABEL


# ---------------------------------------------------------------- run_v2.py, with a fake runner (no Lean)

def _key(tmp_path):
    items, refs, a_by = [], {}, {}
    for n, (name, ref, plant, check, a, *_rest) in enumerate(PAIRS):
        uk = f"unit{n}"
        refs[uk] = ref_of(ref, check)
        a_by[uk] = {"params": {"a": str(a)}} if a else {}
        items.append({"kind": "target", "item_id": f"X{n:02d}", "run": "pilot", "atom": "Q", "stratum": "s",
                      "truth": "T", "slot": "body", "unit_key": uk, "statement": plant})
    items.append({"kind": "control", "item_id": "K01"})
    key = tmp_path / "key.json"
    key.write_text(json.dumps({"items": items}, ensure_ascii=False))
    return key, refs, a_by


def _fake(calls, refuse=()):
    def fake(batch, heartbeats, timeout=None, log=None, stats=None):
        calls.append(len(batch))
        return {name: (name.endswith("_main") or "_print_" in name) and not any(r in name for r in refuse)
                for name, _, _ in batch}
    return fake


def _run(tmp_path, refuse=()):
    key, refs, a_by = _key(tmp_path)
    calls = []
    pin = {"fake": "pin"}
    v1 = tmp_path / "v1"
    assert R.main(["--targets", str(key), "--out", str(v1)], runner=_fake(calls), inputs=(refs, a_by.get),
                  pin=pin) == 0
    out = tmp_path / "v2"
    args = ["--targets", str(key), "--out", str(out), "--v1", str(v1 / "implication.json")]
    assert RV.main(args, runner=_fake(calls, refuse), inputs=(refs, a_by.get), pin=pin) == 0
    return key, refs, a_by, calls, out, args, pin


def test_run_v2_writes_outputs_beside_v1_and_is_resumable(tmp_path):
    key, refs, a_by, calls, out, args, pin = _run(tmp_path, refuse=("X07_print",))
    data = json.loads((out / "implication.json").read_text())
    rows = {r["item_id"]: r for r in data["targets"]}
    assert data["rule"] == "implication/v2/RULES.md" and data["label"] == RV.LABEL and data["pin"] == pin
    assert data["target_ids"] == [f"X{n:02d}" for n in range(len(PAIRS))]
    assert rows["X00"]["v1_class"] == A.EDIT_INSIDE and rows["X00"]["class"] == A.PROVED
    assert rows["X06"]["v1_class"] == A.ABSTRACTION_FAILED and rows["X06"]["class"] == A.PROVED
    assert rows["X07"]["printing"]["reason"] == PR.UNPROVED and rows["X07"]["class"] == rows["X07"]["v1_class"]
    assert rows["X09"]["printing"]["reason"] == PR.NOT_NEEDED and rows["X09"]["class"] == rows["X09"]["v1_class"]
    md = (out / "IMPLICATION.md").read_text()
    assert md.startswith(f"# Closed-implication sensitivity check, {RV.LABEL}")
    assert f"no-unfolding constraint ({RV.LABEL_INLINE})." in md and "(v2 (" not in md
    assert "## v1 class -> " in md and "## Printing checks" in md
    sums = (out / "SHA256SUMS").read_text()
    for n in ("v2/implication.json", "v2/IMPLICATION.md", "v2/RULES.md", "v2/printing.py", "v2/run_v2.py"):
        assert n in sums
    assert A.drop_ambiguous({"X00", "X07", "K01"}, out / "implication.json") == {"X07", "K01"}
    n_sent = sum(calls)
    before = {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}
    RV.main(args, runner=_fake(calls, ("X07_print",)), inputs=(refs, a_by.get), pin=pin)
    assert sum(calls) == n_sent                           # resumed: nothing sent again
    after = {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}
    assert before == after                                # deterministic


def test_run_v2_refuses_a_v1_file_it_does_not_reproduce(tmp_path):
    key, refs, a_by, calls, out, args, pin = _run(tmp_path)
    v1 = Path(args[-1])
    data = json.loads(v1.read_text())
    for r in data["targets"]:
        if r["obligations"] is None:
            r["reason"] = "something else"
            break
    v1.write_text(json.dumps(data))
    with pytest.raises(RV.V1Mismatch):
        RV.main(args, runner=_fake(calls), inputs=(refs, a_by.get), pin=pin)


def test_binder_failure_keeps_v1_class(tmp_path):
    *_, out, _args, _pin = _run(tmp_path, refuse=("X08_print_binder",))
    r = {r["item_id"]: r for r in json.loads((out / "implication.json").read_text())["targets"]}["X08"]
    assert r["printing"]["reason"] == PR.NO_ELAB and r["class"] == r["v1_class"]


# ---------------------------------------------------------------- Lean

@pytest.mark.lean
@pytest.mark.skipif(not LEAN_READY, reason="needs Mathlib built in lean/ (lake exe cache get)")
def test_synthetic_pairs_in_lean_match_the_committed_table(tmp_path):
    key, refs, a_by = _key(tmp_path)
    v1 = tmp_path / "v1"
    R.main(["--targets", str(key), "--out", str(v1)], inputs=(refs, a_by.get), pin={"synthetic": True})
    out = tmp_path / "v2"
    RV.main(["--targets", str(key), "--out", str(out), "--v1", str(v1 / "implication.json")],
            inputs=(refs, a_by.get), pin={"synthetic": True})
    rows = json.loads((out / "implication.json").read_text())["targets"]
    table = (HERE / "RULES.md").read_text()
    for (name, *_), r in zip(PAIRS, rows):
        pr = "applied" if r["printing"]["applied"] else r["printing"]["reason"]
        assert f"| {name} | {r['v1_class']} | {r['class']} | {pr} |" in table, (name, r["v1_class"], r["class"], pr)
