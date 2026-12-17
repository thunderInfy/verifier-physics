"""The split tree of the sign cells, the whole-domain Lean theorems of monotonicity and the assurance table
(tools/sign_cover.py). Lean itself is not run here: its answers are on record in benchmark/sign_cover/lean_results.json
and judged again by lean_backend.check_batch; the live runs are in tests/test_lean.py."""
import importlib.util
import json
import random
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import checks
from physverify.schemes import poly as P
from conftest import scheme_file, scheme_rows

ROOT = Path(__file__).resolve().parent.parent


def _load():
    spec = importlib.util.spec_from_file_location("sign_cover", ROOT / "tools" / "sign_cover.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load()
SPECS = [(u, p) for u, p in scheme_rows() if u.count("/") == 1]       # (id, file)


def _three_point(spec):
    try:
        e = checks.update(spec)
    except Exception:          # noqa: BLE001  (specs without a scalar update are not in scope)
        return None
    return e if checks.stencil_of(S.lean_cert.variables(e)) == checks.STENCIL else None


def _monotone_specs():
    out = []
    for uid, p in SPECS:
        spec = schemes.exact_numbers(schemes.load(p))
        if "monotone_cfl" not in spec.get("claims", {}):
            continue
        e = _three_point(spec)
        if e is not None:
            out.append((Path(uid).name, spec, e))
    return out


MONO = _monotone_specs()


def test_there_are_split_trees_to_test():
    assert {n for n, _, _ in MONO} >= {"burgers-rusanov.json", "burgers-engquist-osher.json", "advection-upwind.json"}


@pytest.mark.parametrize("name,spec,e", MONO, ids=[n for n, _, _ in MONO])
def test_tree_leaves_are_the_cells(name, spec, e):
    """sign_tree returns sign_cells' list unchanged, and the tree's leaves, by index, are exactly those cells."""
    cells = checks.sign_cells(e)
    got, tree = S.sign_tree(e)
    assert got == cells
    leaves = S.leaves(tree)
    assert sorted(i for i, _ in leaves) == list(range(len(cells)))
    assert all(path == cells[i][1] for i, path in leaves)
    # every internal node splits on x into x and -x
    def nodes(t):
        return [] if t[0] == "leaf" else [t] + nodes(t[2]) + nodes(t[3])
    assert len(nodes(tree)) == len(cells) - 1


def test_a_dropped_or_doubled_cell_is_not_a_split_tree():
    e = checks.update(schemes.exact_numbers(schemes.load(scheme_file("burgers-rusanov"))))
    cells = checks.sign_cells(e)
    assert len(cells) == 32
    for k in range(len(cells)):
        with pytest.raises(ValueError):
            S.split_tree(cells[:k] + cells[k + 1:])
    with pytest.raises(ValueError):
        S.split_tree(cells + [cells[3]])
    flipped = [(cells[0][0], cells[0][1][:-1] + [P.scale(cells[0][1][-1], 2)])] + cells[1:]
    with pytest.raises(ValueError):
        S.split_tree(flipped)


def _store():
    return S.main_store()[1]


@pytest.fixture(scope="module")
def obligations():
    return S.obligations(_store(), negative=True)


def test_every_per_cell_monotonicity_unit_is_stated(obligations):
    """Every unit of the paper's store whose monotonicity verdict has the per-cell label gets a whole-domain theorem."""
    units = S.cell_units(_store())
    assert len(units) == 8
    assert all(not isinstance(obligations[u], str) for u in units), {u: obligations[u] for u in units}


@pytest.mark.parametrize("uid,k", S.NEGATIVE)
def test_the_statement_without_a_cell_is_false(uid, k):
    """At a point strictly inside the left-out cell (and the CFL region) no listed cell's atoms hold, so the statement
    with cell k left out is false there: Lean cannot accept it, whatever the proof (the run on record rejects it)."""
    spec, r = S._checked(schemes.load(dict(scheme_rows())[uid]))
    M = S.monotone_parts(spec, r, drop=k)
    rng = random.Random(0)
    for _ in range(2000):
        pt = {"lam": Fraction(rng.randint(1, 20), 20), **{x: Fraction(rng.randint(-40, 40), 40) for x in checks.STENCIL}}
        if all(P.evaluate(a, pt) > 0 for a in M["cells"][k]["atoms"]) and all(P.evaluate(a, pt) >= 0 for a in M["cfl"]):
            break
    else:
        pytest.fail("no interior point found")
    holds = [i for i in M["listed"] if all(P.evaluate(a, pt) >= 0 for a in M["cells"][i]["atoms"])]
    assert holds == []
    assert k not in M["listed"] and len(M["listed"]) == len(M["cells"]) - 1


def test_lean_results_are_for_the_current_text_and_judged_by_check_batch(obligations):
    """Every theorem stated now (whole-domain and negative) has a Lean run on record for exactly its text, and
    check_batch, fed the recorded output, gives the recorded status. Whole-domain: accepted; negative: rejected."""
    rec = json.loads(S.RESULTS.read_text())
    shas = {}
    for key, ob in obligations.items():
        h = S.sha(S.source(ob))
        assert h in rec["theorems"], f"{key}: no Lean run on record for the current text (run tools/sign_cover.py emit/ingest)"
        t = rec["theorems"][h]
        assert S.judge(ob, t) == (t["status"] == "accepted")
        shas[h] = key
    assert set(rec["theorems"]) == set(shas)
    status = {shas[h]: t["status"] for h, t in rec["theorems"].items()}
    assert all(v == "rejected" for k, v in status.items() if " without cell " in k)
    assert sum(" without cell " in k for k in status) == len(S.NEGATIVE)


def test_whole_by_kind_maps_each_lifted_verdict_to_its_units_theorem(obligations, monkeypatch):
    """whole_by_kind: per claim kind, the verdicts it lists are exactly the ones ASSURANCE.md counts as `Lean, whole
    domain (new)` (8 monotone_under_cfl, and 2 local_max_principle_under_cfl and 3 positive_depth_under_cfl lifted by
    their claim theorems), each with its unit's theorem record; a theorem whose record is missing is "not run" with no
    seconds, a rejected one "rejected", and neither is lifted in the table. With claims=False (the join p1_tables' Lean
    column uses) only the monotonicity theorems of lean_results.json. Since 2026-12-17 the main store has no
    selects_entropy_solution here: its Crandall-Majda row also rests on flux_lipschitz, an exact Python check, so its 4
    verdicts are exact (the pinned run keeps them, test_the_entropy_verdicts_are_conditional)."""
    monkeypatch.setattr(S, "obligations", lambda store, negative=False: obligations)
    store, rec = _store(), json.loads(S.RESULTS.read_text())
    by = S.whole_by_kind(store, rec)
    counts = {k: sum(len(e["verdicts"]) for e in us.values()) for k, us in by.items()}
    table = dict(re.findall(r"^\| (\w+) \| VERIFIED \| Lean, whole domain \(new\) \| (\d+) \|$", S.TABLE.read_text(), re.M))
    assert counts == {k: int(n) for k, n in table.items()} == {
        "monotone_under_cfl": 8, "local_max_principle_under_cfl": 2, "positive_depth_under_cfl": 3}
    assert set(S.whole_by_kind(store, rec, claims=False)) == {"monotone_under_cfl"}
    for kind, us in by.items():
        lift = S.CLAIM_LIFTS.get(kind)
        by_name = {t["name"]: t for t in (json.loads(lift[1].read_text()) if lift else rec)["theorems"].values()}
        for uid, e in us.items():
            assert e["status"] == "accepted"
            assert uid in (lift[2](store) if lift else S.cell_units(store))
            assert e["seconds"] == by_name[e["name"]]["seconds"] and e["theorems"] == by_name[e["name"]]["theorems"]
    rus = next(h for h, t in rec["theorems"].items() if t["unit"] == "schemes/burgers-rusanov.json")
    eo = next(h for h, t in rec["theorems"].items() if t["unit"] == "schemes/burgers-engquist-osher.json")
    broken = {**rec, "theorems": {h: ({**t, "status": "rejected"} if h == eo else t)
                                  for h, t in rec["theorems"].items() if h != rus}}
    mono = S.whole_by_kind(store, broken)["monotone_under_cfl"]
    assert (mono["schemes/burgers-rusanov.json"]["status"], mono["schemes/burgers-rusanov.json"]["seconds"]) == ("not run", None)
    assert mono["schemes/burgers-engquist-osher.json"]["status"] == "rejected"


def test_the_generic_lemmas_are_in_every_file(obligations):
    for ob in obligations.values():
        src = S.source(ob)
        assert "theorem cover {V : Type} (t : SplitTree V) (v : V) : ∃ c ∈ t.paths, ∀ a ∈ c.2, 0 ≤ a v" in src
        assert "SignCover.whole" in ob[-1][2]


@pytest.fixture(scope="module")
def gluing():
    return S.gluing_obligations(_store())


def test_every_gluing_unit_gets_monotone3_on_its_per_value_box(gluing):
    """Every unit's CFL region is C(um1) ∧ C(u0) ∧ C(up1) for one per-value condition C (c ± lam*f'(u) >= 0), so
    each gluing file ends with `<tag>_monotone3`: MonotoneOn3 C H, from `<tag>_monotone` and the generic lemma."""
    assert len(gluing) == 8 and all(not isinstance(ob, str) for ob in gluing.values()), gluing
    for uid, ob in gluing.items():
        tag = ob[-1][0].removesuffix("_monotone3")
        assert ob[-1][0] == f"{tag}_monotone3" and ob[-2][0] == f"{tag}_monotone", uid
        stmt, proof = ob[-1][1], ob[-1][2]
        assert stmt.startswith("∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => 0 ≤ ")
        assert "(fun um1 u0 up1 : ℝ => " in stmt
        assert f"{tag}_monotone lam hlam" in proof and "SignCover.monotoneOn3_of_axes" in proof
    rus = gluing["schemes/burgers-rusanov.json"][-1]
    assert rus[0] == "u7_monotone3"
    assert rus[1].startswith("∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => 0 ≤ ((-1 : ℝ) * lam * u + ((1 : ℝ) / 3)) "
                             "∧ 0 ≤ (lam * u + ((1 : ℝ) / 3))) (fun um1 u0 up1 : ℝ => ")


def test_per_value_cfl_is_the_block_of_one_stencil_value():
    """C is read off the CFL atoms only when they are three equal blocks, block k in lam and the k-th stencil value,
    affine in it; otherwise no `_monotone3` is stated."""
    lam, u = P.var("lam"), P.var("u")
    atom = lambda x, s: P.add(P.const(Fraction(1, 3)), P.mul(lam, P.var(x)), s)
    box = [atom(x, s) for x in checks.STENCIL for s in (-1, 1)]
    assert S.per_value_cfl({"cfl": box}) == [P.add(P.const(Fraction(1, 3)), P.mul(lam, u), s) for s in (-1, 1)]
    assert S.per_value_cfl({"cfl": []}) is None
    assert S.per_value_cfl({"cfl": box[:5]}) is None                         # not three blocks
    assert S.per_value_cfl({"cfl": [box[2], box[3], box[0], box[1], *box[4:]]}) is None   # blocks out of order
    assert S.per_value_cfl({"cfl": [*box[:5], atom("um1", 1)]}) is None      # an up1 atom in another value
    mixed = P.add(P.const(1), P.mul(lam, P.add(P.var("um1"), P.var("u0"))), 1)
    assert S.per_value_cfl({"cfl": [box[0], mixed, *box[2:]]}) is None       # an atom in two values
    sq = P.add(P.const(1), P.mul(lam, P.mul(P.var("um1"), P.var("um1"))), -1)
    assert S.per_value_cfl({"cfl": [sq, box[1], *box[2:]]}) is None           # not affine


def test_gluing_files_have_no_escape_hatch(gluing):
    """The generic lemmas (with `monotoneOn3_of_axes`) are in every gluing file, and no file has sorry, admit,
    native_decide or an axiom declaration."""
    assert "theorem monotoneOn3_of_axes {C : ℝ → Prop} {H : ℝ → ℝ → ℝ → ℝ}" in S.GLUING
    for uid, ob in gluing.items():
        src = S.gluing_source(ob)
        assert "theorem monotoneOn3_of_axes" in src and f"#print axioms {ob[-1][0]}" in src, uid
        for bad in (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b"):
            assert not re.search(bad, src, re.M), (uid, bad)


def test_gluing_results_are_for_the_current_text(gluing):
    """Every record in lean_gluing_results.json is for the current text of its unit's gluing file and check_batch,
    fed the recorded output, gives its status; Rusanov's (with `u7_monotone3`) is accepted, with only propext,
    Classical.choice and Quot.sound."""
    rec = json.loads(S.GLUE_RESULTS.read_text())
    by_sha = {S.sha(S.gluing_source(ob)): (uid, ob) for uid, ob in gluing.items()}
    assert set(rec["theorems"]) <= set(by_sha)
    for h, t in rec["theorems"].items():
        uid, ob = by_sha[h]
        assert t["unit"] == uid and t["name"] == ob[-1][0] and t["theorems"] == len(ob)
        assert S.judge(ob, t, gluing=True) == (t["status"] == "accepted")
    rus = next(t for t in rec["theorems"].values() if t["unit"] == "schemes/burgers-rusanov.json")
    assert rus["status"] == "accepted" and rus["name"] == "u7_monotone3"
    assert "'u7_monotone3' depends on axioms: [propext, Classical.choice, Quot.sound]" in rus["log"]


@pytest.fixture(scope="module")
def harten():
    return S.harten_all(negative=True)


def _harten_spec(uid):
    spec = schemes.exact_numbers(S.unit_specs({uid})[uid])
    return spec, S.lean_cert.checks.update(spec)


def test_the_per_cell_tvd_harten_units_are_stated(harten):
    """The store's verdicts with the per-cell label resting on tvd_harten are on two units (both
    local_max_principle_under_cfl); each gets a whole-domain theorem and the claim, last."""
    units = S.harten_units(_store())
    assert units == ['benchmark/outside ["lax-friedrichs-global-advection.json", {}]', "schemes/limiters/advection-minmod.json"]
    for n, uid in enumerate(units):
        ob = harten[uid]
        assert not isinstance(ob, str), ob
        assert [x[0] for x in ob[-2:]] == [f"t{n}_tvd_harten_whole", f"t{n}_local_max_principle"]
        assert "SignCover.whole" in ob[-2][2] and f"t{n}_tvd_harten_whole lam (w 0)" in ob[-1][2]
    assert S._HALVES["schemes/limiters/advection-minmod.json"] == (64, 18)
    assert S._HALVES[units[0]] == (2, 2)


def test_the_unpruned_split_keeps_the_checks_cells_and_adds_the_dropped_ones():
    """harten_tree redoes limiters.cells' split with nothing dropped: the leaves outside the dropped subtrees are
    exactly the check's cells, the tree has one leaf per sign leaf, and minmod's 8 dropped nodes hold 14 leaves."""
    from physverify.schemes import limiters as Lm
    _, e = _harten_spec("schemes/limiters/advection-minmod.json")
    signs, tree = S.harten_tree(e)
    assert len(signs) == 32 and sum(c["pruned"] for c in signs) == 14
    assert len(Lm.cells(e)["cells"]) == 18 and len(Lm.cells(e)["pruned"]) == 8
    assert sorted(i for i, _ in S.leaves(tree)) == list(range(len(signs)))
    assert all(path == signs[i]["atoms"] for i, path in S.leaves(tree))


def test_the_claim_is_the_statement_the_refutation_side_negates():
    """`<tag>_local_max_principle` states what lean_cert.refutation_obligations negates for a
    max_principle_violation REFUTED (same range, same H), without the refutation's `0 < lam`: the spec's range
    tvd_cfl is closed, [0, 1] for both units with a = 1, so the claim covers lam = 0 and its only hypotheses on lam
    are the range's."""
    class Stub:
        refutation_proof = staticmethod(lambda spec, r: "")
        sqrt_proof = staticmethod(lambda L, n: "")
    for uid in S.harten_units(_store()):
        spec, _ = _harten_spec(uid)
        assert [Fraction(str(x)) for x in spec["claims"]["tvd_cfl"]] == [0, 1]
        neg = S.lean_cert.refutation_obligations(spec, {"check": "max_principle_violation", "witness": {}}, "x", Stub)[0][1]
        claim = S.lmp_statement(spec)
        assert claim.startswith("∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → ")
        assert "0 < lam" not in claim
        assert neg == f"¬ ({claim.replace('∀ lam : ℝ, ', '∀ lam : ℝ, 0 < lam → ', 1)})"


def test_the_harten_statement_without_a_kept_half_is_false():
    """At a point strictly inside the left-out half (and the CFL region) no listed half's atoms hold; for the dense
    route the point is also off every hyperplane (the generic-point theorem's hypotheses hold there) and no leaf
    other than the left-out one holds."""
    from physverify.schemes import limiters as Lm
    for uid, k in S.NEGATIVE_HARTEN:
        spec, _ = _harten_spec(uid)
        dense = uid.endswith("advection-superbee.json")
        M = (S.dense_parts if dense else S.harten_parts)(spec, Lm.tvd_harten(spec), drop=k)
        assert M["cells"][k]["kept"]
        rng = random.Random(0)
        for _ in range(2000):
            pt = {"lam": Fraction(rng.randint(1, 20), 20), **{x: Fraction(rng.randint(-40, 40), 40) for x in checks.STENCIL5}}
            if all(P.evaluate(a, pt) > 0 for a in M["cells"][k]["atoms"]) and all(P.evaluate(a, pt) >= 0 for a in M["cfl"]):
                break
        else:
            pytest.fail("no interior point found")
        assert [i for i in M["listed"] if all(P.evaluate(a, pt) >= 0 for a in M["cells"][i]["atoms"])] == []
        if dense:
            assert all(P.evaluate(x, pt) != 0 for x in M["planes"])
            assert [i for i, c in enumerate(M["cells"]) if all(P.evaluate(a, pt) >= 0 for a in c["atoms"])] == [k]


def test_harten_results_are_for_the_current_text(harten):
    """Every tvd_harten theorem stated now has a Lean run on record for exactly its text (lean_harten_results.json),
    check_batch fed the recorded output gives the recorded status: the units' accepted, the negative one rejected."""
    rec = json.loads(S.HARTEN_RESULTS.read_text())
    shas = {}
    for key, ob in harten.items():
        h = S.sha(S.harten_source(ob))
        assert h in rec["theorems"], f"{key}: no Lean run on record for the current text (run emit-harten/ingest-harten)"
        t = rec["theorems"][h]
        assert S.judge(ob, t) == (t["status"] == "accepted") and t["theorems"] == len(ob)
        shas[h] = key
    assert set(rec["theorems"]) == set(shas)
    status = {shas[h]: t["status"] for h, t in rec["theorems"].items()}
    assert {k: v for k, v in status.items() if " without half " in k} == {
        f"{uid} without half {k}": "rejected" for uid, k in S.NEGATIVE_HARTEN}
    assert all(v == "accepted" for k, v in status.items() if " without half " not in k)
    for t in rec["theorems"].values():
        if t["status"] == "accepted":
            assert f"'{t['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]" in t["log"]


def test_harten_files_have_no_escape_hatch(harten):
    for uid, ob in harten.items():
        src = S.harten_source(ob)
        for bad in (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b"):
            assert not re.search(bad, src, re.M), (uid, bad)


SUPERBEE = "schemes/limiters/advection-superbee.json"
SUPERBEE_BENCH = 'benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}]'


def test_superbee_takes_the_dense_route_with_one_text_for_both_copies(harten):
    """Superbee's tvd_harten verdict is per-cell in the pinned run only, twice (its spec, and the scheme-claims copy);
    its unpruned split has 1444 half-cells (> HARTEN_FULL_MAX), so it takes the dense route: 50 kept halves (the
    check's), 136 leaves, then the generic-point theorem, the whole-domain theorem and the claim. Both copies get the
    same tag and text (one Lean run); minmod and lax-friedrichs-global keep the route and texts they had."""
    pin = S.main_store(S._paper_numbers().PAPER_STORE)[1]
    assert S.harten_units(pin) == sorted(S.harten_units(_store()) + [SUPERBEE, SUPERBEE_BENCH])
    assert SUPERBEE not in S.harten_units(_store())
    ob = harten[SUPERBEE]
    assert isinstance(ob, S.Dense) and S.harten_source(ob) == S.harten_source(harten[SUPERBEE_BENCH])
    assert (ob.leaves, ob.kept) == (136, 50) and S._HALVES[SUPERBEE] == (136, 50)
    assert [n for n, _, _ in ob[-3:]] == ["t2_tvd_harten_generic", "t2_tvd_harten_whole", "t2_local_max_principle"]
    assert sum("_leaf" in n for n, _, _ in ob) == 50
    spec, _ = _harten_spec(SUPERBEE)
    assert ob[-1][1] == S.lmp_statement(spec)                     # the claim, the same statement as the other units
    assert "noncomputable def t2_H " in ob.pre and S.DENSE in ob.pre
    for uid in S.harten_units(_store()):
        assert not isinstance(harten[uid], S.Dense)


LMP = "local_max_principle_under_cfl"
LMP_UNITS = ['benchmark/outside ["lax-friedrichs-global-advection.json", {}]', "schemes/limiters/advection-minmod.json"]
PER_CELL, WHOLE = "Lean, per cell + cover in Python", "Lean, whole domain (new)"


def _pin():
    return S.main_store(S._paper_numbers().PAPER_STORE)[1]


def _claim_lifted(store, records=None):
    """[(unit id, claim, verdict)] of the verdicts CLAIM_LIFTS lifts, by the rule level_rows applies."""
    ct = S.claim_theorems(store, records)
    return sorted((uid, v["claim"], v["verdict"]) for uid, rec in store["specs"].items() for v in rec.get("claims", [])
                  if (ck := S.claim_lift(store, uid, v)) and ct[ck].get(uid, {}).get("status") == "accepted")


def test_lmp_verdicts_lift_by_their_claim_theorem_and_tvd_stays_per_cell(harten):
    """In the pinned run, CLAIM_LIFTS lifts exactly the two local_max_principle_under_cfl VERIFIED verdicts (minmod's
    and the global Lax-Friedrichs's), each by its unit's accepted `<tag>_local_max_principle` for the current text;
    superbee's two tvd_under_cfl verdicts rest on tvd_harten too but are never lifted (TV non-increase is not a theorem
    per unit), and stay per cell in level_rows, as ASSURANCE_PIN.md counts them."""
    pin = _pin()
    assert [x for x in _claim_lifted(pin) if x[1] == LMP] == [(u, LMP, "VERIFIED") for u in LMP_UNITS]
    assert [x for x in _claim_lifted(_store()) if x[1] == LMP] == [(u, LMP, "VERIFIED") for u in LMP_UNITS]
    assert {x[1] for x in _claim_lifted(pin)} == set(S.CLAIM_LIFTS) == {LMP, "positive_depth_under_cfl"}
    ct = S.claim_theorems(pin)[LMP]
    rec = json.loads(S.HARTEN_RESULTS.read_text())["theorems"]
    for n, uid in enumerate(LMP_UNITS):
        assert ct[uid]["status"] == "accepted" and ct[uid]["name"] == f"t{n}_local_max_principle"
        assert rec[S.sha(S.harten_source(harten[uid]))]["name"] == ct[uid]["name"]
    tvd = [(uid, v) for uid, r in pin["specs"].items() for v in r.get("claims", []) if v["claim"] == "tvd_under_cfl"
           and v.get("lean_check") == "tvd_harten" and v["guarantee"].startswith(S.lean_cert.LEAN_CELLS)]
    assert sorted(u for u, _ in tvd) == sorted([SUPERBEE, SUPERBEE_BENCH])
    assert all(S.claim_lift(pin, u, v) is None for u, v in tvd) and "tvd_under_cfl" not in S.CLAIM_LIFTS
    rows = S.level_rows(S._paper_numbers().PAPER_STORE)[3]
    from collections import Counter
    c = Counter((r[1], r[2], r[3]) for r in rows)
    assert (c[LMP, "VERIFIED", WHOLE], c[LMP, "VERIFIED", PER_CELL]) == (2, 0)
    assert (c["tvd_under_cfl", "VERIFIED", PER_CELL], c["tvd_under_cfl", "VERIFIED", WHOLE]) == (2, 0)


def test_a_stale_rejected_or_other_record_does_not_lift(harten):
    """A claim theorem lifts only through an accepted record of the unit's CURRENT text that names the claim: minmod's
    record under another sha (its text changed), the same record rejected, or naming another theorem, leaves minmod's
    verdict per cell (in level_rows too) and the other unit lifted."""
    pin = _pin()
    rec = json.loads(S.HARTEN_RESULTS.read_text())
    h = S.sha(S.harten_source(harten[LMP_UNITS[1]]))
    stale = {**rec, "theorems": {("0" * 20 if k == h else k): t for k, t in rec["theorems"].items()}}
    rejected = {**rec, "theorems": {k: ({**t, "status": "rejected"} if k == h else t) for k, t in rec["theorems"].items()}}
    other = {**rec, "theorems": {k: ({**t, "name": "t1_tvd_harten_whole"} if k == h else t) for k, t in rec["theorems"].items()}}
    for bad, status in ((stale, "not run"), (rejected, "rejected"), (other, "not stated")):
        records = {S.HARTEN_RESULTS: bad}
        assert S.claim_theorems(pin, records)[LMP][LMP_UNITS[1]]["status"] == status
        assert [x for x in _claim_lifted(pin, records) if x[1] == LMP] == [(LMP_UNITS[0], LMP, "VERIFIED")]
    rows = S.level_rows(S._paper_numbers().PAPER_STORE, {S.HARTEN_RESULTS: rejected})[3]
    assert sum(r[1:] == (LMP, "VERIFIED", PER_CELL) for r in rows) == 1
    assert sum(r[1:] == (LMP, "VERIFIED", WHOLE) for r in rows) == 1


def test_the_dense_split_is_the_checks_split_and_its_dropped_leaves_are_on_a_hyperplane():
    """The dense tree's kept cells are limiters.cells' (checked when built); every dropped leaf lies in the hyperplane
    of its plane (an exact Farkas identity: -a = sum mu_i a_i with mu_i >= 0 over its atoms), the direction is on no
    hyperplane, and the leaves of the tree are the leaves listed, each once."""
    from physverify.schemes import limiters as Lm
    spec, e = _harten_spec(SUPERBEE)
    M = S.dense_parts(spec, Lm.tvd_harten(spec))
    assert sorted(i for i, _ in S.leaves(M["tree"])) == list(range(len(M["cells"])))
    assert len(M["planes"]) == 9 and all(P.evaluate(x, M["dir"]) != 0 for x in M["planes"])
    keys = [S.checks._key(x) for x in M["planes"]]
    for c in M["cells"]:
        if c["kept"]:
            continue
        z = c["atoms"][c["zero"]]
        assert S.checks._key(z) in keys or S.checks._key(P.scale(z, -1)) in keys
        assert Lm.lower_dimensional(c["atoms"])["atom"] == P.show(z)
        assert not Lm.lsubst(z, Lm.span(c["atoms"], []))          # z = 0 on the leaf's span
    assert sum(not c["kept"] for c in M["cells"]) == 86


@pytest.fixture(scope="module")
def depth():
    return S.depth_obligations(_store(), negative=True)


DEPTH_UNITS = ["schemes/systems/broken-shallow-water-nonconservative.json",
               "schemes/systems/shallow-water-lax-friedrichs.json", "schemes/systems/shallow-water-rusanov.json"]


def test_the_per_cell_depth_units_are_stated(depth):
    """The store's verdicts with the per-cell label resting on depth_positivity_exact are on three units (all
    positive_depth_under_cfl); each gets a theorem per cell, the whole-domain theorem, the one step and the claim over
    every step n, last, with the induction in the file's own preamble. The split trees are full: 1, 1 and 32 leaves,
    every one a cell of the check."""
    assert S.depth_units(_store()) == DEPTH_UNITS
    for n, uid in enumerate(DEPTH_UNITS):
        ob = depth[uid]
        assert not isinstance(ob, str), ob
        assert isinstance(ob, S.Prefixed) and ob.pre == S.DEPTH_INDUCTION and S.DEPTH_INDUCTION in S.source(ob)
        assert [x[0] for x in ob[-3:]] == [f"d{n}_depth_whole", f"d{n}_positive_depth", f"d{n}_positive_depth_all_n"]
        assert "SignCover.whole" in ob[-3][2] and f"d{n}_depth_whole lam g hm1 h0 hp1 (mm1 / hm1)" in ob[-2][2]
        assert "DepthInduction.step_induction L R h" in ob[-1][2] and f"exact d{n}_positive_depth lam g " in ob[-1][2]
    assert [S._DCELLS[u] for u in DEPTH_UNITS] == [1, 1, 32]


def test_the_depth_statements_are_about_the_real_state(depth):
    """No relaxed variable of the check (s_j, w_j, z_j) is left in the whole-domain theorem or the claim: sqrt(g h_j)
    appears as Real.sqrt itself. The claim's hypotheses are exactly the claim's: lam, g, h_j > 0 and the CFL bound of
    the spec at the three stencil cells; its conclusion is the spec's depth update (over h_j and m_j) > 0."""
    for n, uid in enumerate(DEPTH_UNITS):
        spec, r = S._depth_checked(S.unit_specs({uid})[uid])
        whole, claim, all_n = depth[uid][-3][1], depth[uid][-2][1], depth[uid][-1][1]
        for text in (whole, claim, all_n):
            assert not re.search(r"\b(v_)?[swz]_(m1|0|p1)\b", text), uid
        c = S.lean_cert.rat(Fraction(spec["claims"]["riemann"]["cfl"]))
        hyps = ("0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → "
                + "".join(f"lam * (|m{j} / h{j}| + Real.sqrt (g * h{j})) ≤ {c} → " for j in ("m1", "0", "p1")))
        roots: list = []
        H = S.real(S.systems.read(spec)["update"][0], {x: x for x in ("lam", "g", "hm1", "h0", "hp1", "mm1", "m0", "mp1")},
                   set(S.DPOS), roots)
        assert claim == f"∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, {hyps}0 < {H}"
        Mo = S.real(S.systems.read(spec)["update"][1], {x: x for x in ("lam", "g", "hm1", "h0", "hp1", "mm1", "m0", "mp1")},
                    set(S.DPOS), [])
        at = "(h n (L i)) (h n i) (h n (R i)) (m n (L i)) (m n i) (m n (R i))"
        assert all_n == (
            "∀ (ι : Type) (L R : ι → ι) (lam g : ℝ) (h m : ℕ → ι → ℝ), 0 < lam → 0 < g → (∀ i, 0 < h 0 i) → "
            f"(∀ n i, h (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => {H}) {at}) → "
            f"(∀ n i, m (n + 1) i = (fun hm1 h0 hp1 mm1 m0 mp1 : ℝ => {Mo}) {at}) → "
            f"∀ n, (∀ k < n, ∀ i, lam * (|m k i / h k i| + Real.sqrt (g * h k i)) ≤ {c}) → ∀ i, 0 < h n i")


def test_the_induction_lemma_is_the_induction_over_n():
    """DEPTH_INDUCTION's one lemma: the step at L i, i, R i of step n, and positive initial depth, give positive depth
    at step n whenever the CFL condition held at every cell of every step before n (and nothing at step n itself)."""
    assert ("theorem step_induction {ι : Type*} (L R : ι → ι) (h : ℕ → ι → ℝ) (cfl : ℕ → ι → Prop)\n"
            "    (step : ∀ n i, 0 < h n (L i) → 0 < h n i → 0 < h n (R i) →\n"
            "      cfl n (L i) → cfl n i → cfl n (R i) → 0 < h (n + 1) i)\n"
            "    (h0 : ∀ i, 0 < h 0 i) :\n"
            "    ∀ n, (∀ k < n, ∀ i, cfl k i) → ∀ i, 0 < h n i := by\n") in S.DEPTH_INDUCTION
    assert "DepthInduction" not in S.GENERIC and "DepthInduction" not in S.PREAMBLE


def test_the_perturbed_depth_claim_is_false():
    """The negative case states the claim with a larger CFL bound; there it is false: an exact positive stencil state
    within that bound has h_i^{n+1} < 0 (found by the check's own search and replayed from the spec)."""
    for uid, c in S.NEGATIVE_DEPTH:
        spec, _ = S._depth_checked(S.unit_specs({uid})[uid])
        e = S.systems.read(spec)["update"][0]
        hit = S.systems._depth_point(P.from_expr(e, positive=S.systems.STEP_N), c)
        assert hit is not None and Fraction(hit["h_i^{n+1}"]) < 0
        S.systems._replay_depth(e, hit, c)
        assert all(Fraction(x) <= c for x in hit["cfl_numbers"])


def test_depth_results_are_for_the_current_text(depth):
    """Every depth theorem stated now has a Lean run on record for exactly its text (lean_depth_results.json), and
    check_batch fed the recorded output gives the recorded status: the units' accepted, the negative one rejected."""
    rec = json.loads(S.DEPTH_RESULTS.read_text())
    shas = {}
    for key, ob in depth.items():
        h = S.sha(S.source(ob))
        assert h in rec["theorems"], f"{key}: no Lean run on record for the current text (run emit-depth/ingest-depth)"
        t = rec["theorems"][h]
        assert S.judge(ob, t) == (t["status"] == "accepted") and t["theorems"] == len(ob)
        shas[h] = key
    assert set(rec["theorems"]) == set(shas)
    status = {shas[h]: t["status"] for h, t in rec["theorems"].items()}
    assert {k: v for k, v in status.items() if " with cfl " in k} == {
        f"{uid} with cfl {c}": "rejected" for uid, c in S.NEGATIVE_DEPTH}
    assert all(v == "accepted" for k, v in status.items() if " with cfl " not in k)
    for t in rec["theorems"].values():
        if t["status"] == "accepted":
            assert f"'{t['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]" in t["log"]


def test_depth_files_have_no_escape_hatch(depth):
    for uid, ob in depth.items():
        src = S.source(ob)
        for bad in (r"\bsorry\b", r"\badmit\b", r"native_decide", r"^\s*(private\s+)?axiom\s", r"\bsorryAx\b"):
            assert not re.search(bad, src, re.M), (uid, bad)


DEPTH = "positive_depth_under_cfl"


def test_depth_verdicts_lift_only_by_an_accepted_claim_over_every_step(depth, monkeypatch):
    """The gate: a positive_depth_under_cfl verdict is lifted only by an accepted record of its unit's current file
    that ends in `<tag>_positive_depth_all_n`. With lean_depth_results.json as recorded, the three verdicts lift (in
    level_rows too); with the one-step files' accepted records (no `_all_n`: a file that ends in `<tag>_positive_depth`,
    its record accepted for exactly that text), or the `_all_n` records rejected or under another sha, none does."""
    pin = _pin()
    rec = json.loads(S.DEPTH_RESULTS.read_text())
    assert [x for x in _claim_lifted(pin) if x[1] == DEPTH] == [(u, DEPTH, "VERIFIED") for u in DEPTH_UNITS]
    rows = S.level_rows(S._paper_numbers().PAPER_STORE)[3]
    assert sum(r[1:] == (DEPTH, "VERIFIED", WHOLE) for r in rows) == 3
    assert sum(r[1:] == (DEPTH, "VERIFIED", PER_CELL) for r in rows) == 0
    st = S.depth_status(pin, rec)
    for n, uid in enumerate(DEPTH_UNITS):
        assert [name for name, _ in st[uid]["statements"]] == [f"d{n}_positive_depth_all_n"]
    shas = {S.sha(S.source(depth[u])): u for u in DEPTH_UNITS}
    rejected = {**rec, "theorems": {h: ({**t, "status": "rejected"} if h in shas else t) for h, t in rec["theorems"].items()}}
    stale = {**rec, "theorems": {(h[::-1] if h in shas else h): t for h, t in rec["theorems"].items()}}
    for bad, status in ((rejected, "rejected"), (stale, "not run")):
        records = {S.DEPTH_RESULTS: bad}
        assert {u: e["status"] for u, e in S.claim_theorems(pin, records)[DEPTH].items()} == {u: status for u in DEPTH_UNITS}
        assert [x for x in _claim_lifted(pin, records) if x[1] == DEPTH] == []
    rows = S.level_rows(S._paper_numbers().PAPER_STORE, {S.DEPTH_RESULTS: rejected})[3]
    assert sum(r[1:] == (DEPTH, "VERIFIED", PER_CELL) for r in rows) == 3
    # the one-step files: every theorem up to `<tag>_positive_depth`, accepted for exactly that text
    step = {u: S.Prefixed(depth[u][:-1]) for u in DEPTH_UNITS}
    for ob in step.values():
        ob.pre = S.DEPTH_INDUCTION
    one = {"theorems": {S.sha(S.source(ob)): {"unit": u, "name": ob[-1][0], "theorems": len(ob), "status": "accepted",
                                              "seconds": 1.0, "exit": 0, "log": ""} for u, ob in step.items()}}
    check, path, _, suffix = S.CLAIM_LIFTS[DEPTH]
    monkeypatch.setitem(S.CLAIM_LIFTS, DEPTH, (check, path, lambda store: dict(step), suffix))
    ct = S.claim_theorems(pin, {S.DEPTH_RESULTS: one})[DEPTH]
    assert {u: e["status"] for u, e in ct.items()} == {u: "not stated" for u in DEPTH_UNITS}
    assert [x for x in _claim_lifted(pin, {S.DEPTH_RESULTS: one}) if x[1] == DEPTH] == []
    monkeypatch.undo()
    old =json.loads(subprocess.run(["git", "show", "575aa437:benchmark/sign_cover/lean_depth_results.json"], cwd=ROOT,
                                    capture_output=True, text=True, check=True).stdout)
    assert {t["name"] for t in old["theorems"].values() if t["status"] == "accepted"} >= {
        f"d{n}_positive_depth" for n in range(3)}                  # the one-step records the earlier tables cite
    assert [x for x in _claim_lifted(pin, {S.DEPTH_RESULTS: old}) if x[1] == DEPTH] == []


def test_pinned_runs_depth_units_have_the_specs_of_the_pin():
    """The pinned run (PAPER_STORE) has the same depth units, and their spec files are byte for byte those of its
    commits, so the theorems stated from the current specs are about the pinned verdicts' update formulas."""
    pn = S._paper_numbers()
    store = json.loads(pn.PAPER_STORE.read_text())
    assert S.depth_units(store) == DEPTH_UNITS
    for rev in (store["commit"], store["file_commit"]):
        for f in DEPTH_UNITS:
            old = subprocess.run(["git", "show", f"{rev}:{f}"], cwd=ROOT, capture_output=True)
            assert old.returncode == 0, old.stderr
            assert old.stdout == (ROOT / f).read_bytes(), (rev, f)


def test_pinned_runs_lmp_units_have_the_specs_of_the_pin():
    """The two local_max_principle_under_cfl verdicts CLAIM_LIFTS lifts in the pinned run are on units whose spec files
    are byte for byte those of the pin's commits, so the claim theorems stated from the current specs are about the
    pinned verdicts' updates."""
    pn = S._paper_numbers()
    store = json.loads(pn.PAPER_STORE.read_text())
    assert [u for u in S.harten_units(store) if u in LMP_UNITS] == LMP_UNITS
    files = ["schemes/limiters/advection-minmod.json", "benchmark/outside/specs/lax-friedrichs-global-advection.json"]
    for rev in (store["commit"], store["file_commit"]):
        for f in files:
            old = subprocess.run(["git", "show", f"{rev}:{f}"], cwd=ROOT, capture_output=True)
            assert old.returncode == 0, old.stderr
            assert old.stdout == (ROOT / f).read_bytes(), (rev, f)


def test_assurance_table_is_generated():
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "sign_cover.py"), "table", "--check"], cwd=ROOT,
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_assurance_table_of_the_pinned_run_is_generated():
    """ASSURANCE_PIN.md: the same levels for the verdicts of the pinned run (PAPER_STORE), whose Lean numbers the
    workshop paper prints; its per-level counts are numbers.tex's p1.assure.* keys (paper_numbers.p1_eval)."""
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "sign_cover.py"), "table", "--check", "--store",
                          "papers/scheme-claims/lean_measured_b2cafbe.json"], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    text = S.PIN_TABLE.read_text()
    assert "lean_measured_b2cafbe.json` (the paper's pinned run, PAPER_STORE: 107 units, 278 verdicts)" in text
    numbers = dict(re.findall(r"^\\pnset\{p1\.assure\.(\w+)\}\{(\d+)\}", (ROOT / "papers" / "scheme-claims" /
                                                                          "numbers.tex").read_text(), re.M))
    per = dict(re.findall(r"^\| ([^|]+) \| (\d+) \|$", text.split("## Counts per level", 1)[1].split("##", 1)[0], re.M))
    pn = S._paper_numbers()
    for lv, i in pn.P1_LEVELS.items():
        assert numbers[i] == per.get(lv, "0"), (lv, numbers[i], per.get(lv))
    assert numbers["other"] == "0" and numbers["total"] == per["total"] == "278"


def test_pinned_runs_per_cell_units_have_the_specs_of_the_pin():
    """The whole-domain theorems are stated from each unit's spec as it is now; for the pinned run's verdicts they are
    about the same update formula only because the spec files are byte for byte those of the pin commit. A Burgers
    row replaced by a file generated from specs/burgers.json is the same JSON (keys sorted); claims.json names the
    generated files, so it is compared with them written back as the paths they replaced."""
    ml = S._measure_lean()
    pn = S._paper_numbers()
    store = json.loads(pn.PAPER_STORE.read_text())
    assert S.cell_units(store) == S.cell_units(_store())
    files = {"benchmark/scheme-claims/claims.json"} | {u for u in S.cell_units(store) if u.startswith("schemes/")}
    files |= {"schemes/" + Path(json.loads(u.split(" ", 1)[1])[0]).name for u in S.cell_units(store)
              if u.startswith("benchmark/scheme-claims ")}
    for rev in (store["commit"], store["file_commit"]):           # collected at, ingested last at
        for f in sorted(files):
            old = subprocess.run(["git", "show", f"{rev}:{f}"], cwd=ROOT, capture_output=True)
            assert old.returncode == 0, old.stderr
            now = (ROOT / ml.REPLACED.get(f, f)).read_text()
            if f in ml.REPLACED:
                assert json.loads(old.stdout) == json.loads(now), (rev, f)
            else:
                assert old.stdout.decode() == ml.old_name(now), (rev, f)


def test_levels_of_the_store():
    """Every stored verdict gets one level; the per-cell label is split by the whole-domain result only."""
    store = _store()
    n = sum(len(rec.get("claims", [])) for rec in store["specs"].values())
    text = S.TABLE.read_text()
    assert f"| total | {n} |" in text
    for v in ({"verdict": "UNKNOWN", "guarantee": "exact"}, {"verdict": "REFUTED", "guarantee": "proven (Lean)"},
              {"verdict": "VERIFIED", "guarantee": S.lean_cert.LEAN_CELLS}):
        assert S.level(v, False) in S.LEVELS
    assert S.level({"verdict": "VERIFIED", "guarantee": S.lean_cert.LEAN_CELLS}, True) == "Lean, whole domain (new)"


# ---------------------------------------------------------------- the split levels (what each Lean level proves)

@pytest.fixture(scope="module")
def split():
    """{store name: (store, split_rows rows)} for the pinned run and MAIN_STORE."""
    pn = S._paper_numbers()
    return {name: S.split_rows(p)[1:] for name, p in (("pin", pn.PAPER_STORE), ("main", pn.MAIN_STORE))}


def test_sub_rows_sum_to_their_level(split):
    """Each split level's sub-rows sum to the level's count as level_rows gives it (the old row totals), in both
    stores; no verdict lands in "other"; split_rows keeps level_rows' levels, verdict for verdict."""
    from collections import Counter
    pn = S._paper_numbers()
    for name, p in (("pin", pn.PAPER_STORE), ("main", pn.MAIN_STORE)):
        _, rows = split[name]
        old = S.level_rows(p)[3]
        assert [r[1:5] for r in rows] == [tuple(r) for r in old]
        counts = S.split_counts(rows)
        per = Counter(r[3] for r in old)
        for lv in S.SUBLEVELS:
            assert sum(counts[lv].values()) == per[lv], (name, lv)
            assert counts[lv].get("other", 0) == 0, (name, lv)
        assert all((r[5] is None) == (r[4] not in S.SUBLEVELS) for r in rows)
        assert counts["lam"] <= counts[S.WHOLE_STATEMENT]["match"]


def test_pinned_split_counts(split):
    """The pinned run's split, as the paper prints it: 8 monotonicity + 4 conditional + 5 claim theorems (17 whole
    domain: 2 local maximum principle + 3 positive depth at every step n); 11 known restricted + 80 census-matched + 0 unchecked (91), 43 of the 80 matched only if lam > 0; 47
    negated claims at a witness + 7 failed necessary conditions (54 replayed refutations)."""
    c = S.split_counts(split["pin"][1])
    assert c[S.WHOLE_DOMAIN] == {"monotone": 8, "conditional": 4, "claim": 5, "other": 0}
    assert c[S.WHOLE_STATEMENT] == {"restricted": 11, "match": 80, "unchecked": 0}
    assert c[S.REPLAYED] == {"direct": 47, "necessary": 7, "other": 0}
    assert c["lam"] == 43


def test_the_entropy_verdicts_are_conditional(split):
    """In the pinned run every selects_entropy_solution verdict at the whole-domain level is CONDITIONAL (monotonicity
    is SUFFICIENT for it through Crandall-Majda, an implication not in Lean), and nothing else is. On main (since
    2026-12-17) the row also needs flux_lipschitz, an exact Python check, so none is at the whole-domain level and
    nothing is CONDITIONAL; the same 4 VERIFIED verdicts are exact Python."""
    for name in ("pin", "main"):
        rows = [r for r in split[name][1] if r[4] == S.WHOLE_DOMAIN]
        want = {"selects_entropy_solution"} if name == "pin" else set()
        assert {r[2] for r in rows if r[5] == "conditional"} == {r[2] for r in rows if r[2] == "selects_entropy_solution"} == want
        assert all(r[5] == "conditional" for r in rows if r[2] == "selects_entropy_solution")
        assert all("Crandall-Majda" in r[6] for r in rows if r[5] == "conditional")
        assert {r[2] for r in rows if r[5] == "monotone"} == {"monotone_under_cfl"}
        assert {r[2] for r in rows if r[5] == "claim"} <= set(S.CLAIM_LIFTS)


def test_the_refutation_split_covers_every_replayed_refutation(split):
    """All 54 replayed refutations of the pinned run are either a direct counterexample or a failed NECESSARY condition
    with the row's premise cited; the necessary ones are exactly the steady-step ones."""
    rows = [r for r in split["pin"][1] if r[4] == S.REPLAYED]
    assert len(rows) == 54 and {r[5] for r in rows} == {"direct", "necessary"}
    nec = [r for r in rows if r[5] == "necessary"]
    assert {r[2] for r in nec} == {"selects_entropy_solution", "selects_entropy_solution_semidiscrete"}
    assert all("(NECESSARY)" in r[6] and "converges, trivially, to that step" in r[6] for r in nec)


def test_a_sufficient_deciding_row_is_never_a_refutation():
    """A REFUTED verdict whose deciding check is SUFFICIENT for its claim raises JudgeBug (it is never counted), and
    the judge itself never gives REFUTED from a failing SUFFICIENT row alone, for every claim with one."""
    from physverify.schemes import claims as C
    with pytest.raises(S.JudgeBug):
        S.refutation_class({"claim": "selects_entropy_solution", "verdict": "REFUTED", "guarantee": "proven (Lean)",
                            "lean_check": "monotonicity"})
    with pytest.raises(S.JudgeBug):
        S.refutation_class({"claim": "selects_entropy_solution_semidiscrete", "verdict": "REFUTED",
                            "guarantee": "proven (Lean)", "lean_check": "entropy_stability"})
    n = 0
    for claim, (_, rows) in C.CLAIMS.items():
        for check, relation, _, *req in rows:
            if relation != C.SUFFICIENT:
                continue
            others = [{"check": c, "status": C.VERIFIED, "guarantee": "exact"} for c in (req[0] if req else ())]
            v = C.judge_one(claim, [{"check": check, "status": C.REFUTED, "guarantee": "exact"}, *others])
            assert v["verdict"] != C.REFUTED or check not in v["decided_by"], (claim, check, v)
            n += 1
    assert n >= 10


def test_no_stored_refutation_rests_on_a_sufficient_row(split):
    """In both stores, every REFUTED verdict that names its deciding check (`lean_check`) has a NECESSARY or EQUIVALENT
    row for it (W2)."""
    from physverify.schemes import claims as C
    for name in ("pin", "main"):
        store = split[name][0]
        for rec in store["specs"].values():
            for v in rec.get("claims", []):
                if v["verdict"] == "REFUTED" and v.get("lean_check"):
                    row = S._row(v["claim"], v["lean_check"])
                    assert row is not None and row[1] in (C.NECESSARY, C.EQUIVALENT), (v, row)


def test_an_unknown_whole_statement_kind_is_unchecked(tmp_path):
    """A whole-statement verdict of a kind the census does not list, or a `consistent` one whose spec is not found
    (no sub-case), lands in "unchecked", never in "match"."""
    lean = "proven (Lean)"
    store = {"specs": {
        "nowhere/a.json": {"kind": "variational", "claims": [
            {"claim": "x: made_up_kind", "kind": "made_up_kind", "verdict": "VERIFIED", "guarantee": lean},
            {"claim": "x: update_conserves", "kind": "update_conserves", "verdict": "VERIFIED", "guarantee": lean}]},
        "nowhere/b.json": {"kind": "schemes", "claims": [
            {"claim": "consistent", "verdict": "VERIFIED", "guarantee": lean, "lean_check": "consistency"}]}}}
    p = tmp_path / "store.json"
    p.write_text(json.dumps(store))
    rows = S.split_rows(p)[2]
    assert [(r[2], r[4], r[5]) for r in rows] == [("made_up_kind", S.WHOLE_STATEMENT, "unchecked"),
                                                 ("update_conserves", S.WHOLE_STATEMENT, "match"),
                                                 ("consistent", S.WHOLE_STATEMENT, "unchecked")]
    assert S.split_counts(rows)[S.WHOLE_STATEMENT] == {"restricted": 0, "match": 1, "unchecked": 2}


def test_the_census_table_cites_real_lines():
    """Every DOMAIN_CENSUS entry names a claim kind of the registry, and census, writer and domain citations whose
    files exist and have the cited lines; it covers every kind the census and the supplement discuss."""
    from physverify import claimkinds
    for (kind, case), (verdict, line, writer, domain) in S.DOMAIN_CENSUS.items():
        assert verdict in (S.MATCH, S.MATCH_LAM, S.RESTRICTED)
        assert kind in claimkinds.KINDS, kind
        for f, n in re.findall(r"([\w./-]+\.(?:py|md|json)):(\d+)", f"{line}; {writer}; {domain}"):
            assert (ROOT / f).exists() and len((ROOT / f).read_text().splitlines()) >= int(n), (f, n)
    assert {k for k, _ in S.DOMAIN_CENSUS} >= {"conservative", "consistent", "del_equations",
                                               "discrete_momentum_conserved", "update_conserves",
                                               "update_conserves_order_p", "positive_under_cfl", "tvd_under_cfl"}


def test_split_numbers_are_the_generated_ones(split):
    """numbers.tex's p1.assure.<level>.<sub> keys are split_counts of the pinned run (paper_numbers.p1_eval)."""
    pn = S._paper_numbers()
    numbers = dict(re.findall(r"^\\pnset\{p1\.assure\.(\w+\.\w+)\}\{(\d+)\}",
                              (ROOT / "papers" / "scheme-claims" / "numbers.tex").read_text(), re.M))
    c = S.split_counts(split["pin"][1])
    want = {f"{i}.{s}": str(c[lv][s]) for lv, (i, subs) in pn.P1_SUBLEVELS.items() for s in subs}
    want["wholestatement.lamonly"] = str(c["lam"])
    assert numbers == want
