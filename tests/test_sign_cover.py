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


def test_assurance_table_is_generated():
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "sign_cover.py"), "table", "--check"], cwd=ROOT,
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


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
