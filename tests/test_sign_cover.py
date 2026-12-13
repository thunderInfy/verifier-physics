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

ROOT = Path(__file__).resolve().parent.parent


def _load():
    spec = importlib.util.spec_from_file_location("sign_cover", ROOT / "tools" / "sign_cover.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load()
SPECS = sorted((ROOT / "schemes").glob("*.json"))


def _three_point(spec):
    try:
        e = checks.update(spec)
    except Exception:          # noqa: BLE001  (specs without a scalar update are not in scope)
        return None
    return e if checks.stencil_of(S.lean_cert.variables(e)) == checks.STENCIL else None


def _monotone_specs():
    out = []
    for p in SPECS:
        spec = schemes.exact_numbers(schemes.load(p))
        if "monotone_cfl" not in spec.get("claims", {}):
            continue
        e = _three_point(spec)
        if e is not None:
            out.append((p.name, spec, e))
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
    e = checks.update(schemes.exact_numbers(schemes.load(ROOT / "schemes" / "burgers-rusanov.json")))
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
    spec, r = S._checked(schemes.load(ROOT / uid))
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
    """whole_by_kind (the join p1_tables' Lean column uses): per claim kind, the verdicts it lists are exactly the
    ones ASSURANCE.md counts as `Lean, whole domain (new)` (8 monotone_under_cfl, 4 selects_entropy_solution), each
    with its unit's theorem record; a theorem whose record is missing is "not run" with no seconds, a rejected one
    "rejected", and neither is lifted in the table."""
    monkeypatch.setattr(S, "obligations", lambda store, negative=False: obligations)
    store, rec = _store(), json.loads(S.RESULTS.read_text())
    by = S.whole_by_kind(store, rec)
    counts = {k: sum(len(e["verdicts"]) for e in us.values()) for k, us in by.items()}
    table = dict(re.findall(r"^\| (\w+) \| VERIFIED \| Lean, whole domain \(new\) \| (\d+) \|$", S.TABLE.read_text(), re.M))
    assert counts == {k: int(n) for k, n in table.items()} == {"monotone_under_cfl": 8, "selects_entropy_solution": 4}
    by_name = {t["name"]: t for t in rec["theorems"].values()}
    for us in by.values():
        for uid, e in us.items():
            assert uid in S.cell_units(store) and e["status"] == "accepted"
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
    positive_depth_under_cfl); each gets a theorem per cell, the whole-domain theorem and the claim, last. The split
    trees are full: 1, 1 and 32 leaves, every one a cell of the check."""
    assert S.depth_units(_store()) == DEPTH_UNITS
    for n, uid in enumerate(DEPTH_UNITS):
        ob = depth[uid]
        assert not isinstance(ob, str), ob
        assert [x[0] for x in ob[-2:]] == [f"d{n}_depth_whole", f"d{n}_positive_depth"]
        assert "SignCover.whole" in ob[-2][2] and f"d{n}_depth_whole lam g hm1 h0 hp1 (mm1 / hm1)" in ob[-1][2]
    assert [S._DCELLS[u] for u in DEPTH_UNITS] == [1, 1, 32]


def test_the_depth_statements_are_about_the_real_state(depth):
    """No relaxed variable of the check (s_j, w_j, z_j) is left in the whole-domain theorem or the claim: sqrt(g h_j)
    appears as Real.sqrt itself. The claim's hypotheses are exactly the claim's: lam, g, h_j > 0 and the CFL bound of
    the spec at the three stencil cells; its conclusion is the spec's depth update (over h_j and m_j) > 0."""
    for n, uid in enumerate(DEPTH_UNITS):
        spec, r = S._depth_checked(S.unit_specs({uid})[uid])
        whole, claim = depth[uid][-2][1], depth[uid][-1][1]
        for text in (whole, claim):
            assert not re.search(r"\b(v_)?[swz]_(m1|0|p1)\b", text), uid
        c = S.lean_cert.rat(Fraction(spec["claims"]["riemann"]["cfl"]))
        hyps = ("0 < lam → 0 < g → 0 < hm1 → 0 < h0 → 0 < hp1 → "
                + "".join(f"lam * (|m{j} / h{j}| + Real.sqrt (g * h{j})) ≤ {c} → " for j in ("m1", "0", "p1")))
        roots: list = []
        H = S.real(S.systems.read(spec)["update"][0], {x: x for x in ("lam", "g", "hm1", "h0", "hp1", "mm1", "m0", "mp1")},
                   set(S.DPOS), roots)
        assert claim == f"∀ lam g hm1 h0 hp1 mm1 m0 mp1 : ℝ, {hyps}0 < {H}"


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
    about the same update formula only because the spec files are byte for byte those of the pin commit."""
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
            assert old.stdout == (ROOT / f).read_bytes(), (rev, f)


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
