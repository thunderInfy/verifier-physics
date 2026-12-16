"""The seeded-referee answer key (research/next-paper/seeded-referee/probe/key.py): normalise, the planted site of
a plant (slot, planted_term, slot_text), the catch rule, and its records (probe/v4/sites.json, SITES.md); plus the
v4 rules' alpha-equivalence check and the regeneration of the rerun's plant list. No Lean."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "research/next-paper/seeded-referee/probe"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _load_v4():
    """plant4 imports the v4 harness's witness; other tests import the frozen tree's modules of the same names, so
    they are set aside while plant4 loads and put back after (as tests/test_seeded_probe.py does)."""
    if "plant4" in sys.modules:
        return sys.modules["plant4"]
    names = ("witness", "equiv", "leanrun", "store_units", "normalize")
    saved = {k: sys.modules.pop(k) for k in names if k in sys.modules}
    path = list(sys.path)
    try:
        return _load("plant4", PROBE / "v4" / "plant4.py")
    finally:
        sys.path[:] = path
        for k in names:
            sys.modules.pop(k, None)
        sys.modules.update(saved)


K = _load("seeded_key", PROBE / "key.py")
Q = _load_v4()
P = K.P

UPW = "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"
ENT = "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2)"
COEF = ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1))")


def _one(ps, rule, planted=None):
    (p,) = [p for p in ps if p.rule == rule and (planted is None or p.planted == planted)]
    return p


# ---------------------------------------------------------------- normalise

def test_every_alias_pair_normalises_equal():
    assert [a for a, _ in K.ALIASES] == ["<->", "->", "<=", ">=", "/\\", "\\/", "forall", "exists", "fun"]
    for ascii_, uni in K.ALIASES:
        assert K.normalise(ascii_) == K.normalise(uni) == uni
        assert K.normalise(f"a {ascii_} b") == K.normalise(f"a {uni} b")
    assert K.normalise("forall x, 0 <= x -> x <-> x /\\ y \\/ z >= 1") == "∀ x, 0 ≤ x → x ↔ x ∧ y ∨ z ≥ 1"
    assert K.normalise("fun w => w 2") == "λ w => w 2"
    # word aliases only as whole words; `=>` is not an alias
    assert K.normalise("funext existsi forall_x x.fun") == "funext existsi forall_x x.fun"


def test_bang_is_not_an_alias():
    assert K.normalise("!p") != K.normalise("¬p") and K.normalise("!p") == "!p"
    assert K.normalise("a != b") != K.normalise("a ≠ b") and K.normalise("a != b") == "a != b"


def test_whitespace_collapses():
    assert K.normalise("  w 2 -\n   nu\t*  (w 2 - w 1) ") == "w 2 - nu * (w 2 - w 1)"


# ---------------------------------------------------------------- site: one synthetic plant per slot kind

def test_body_slot_is_the_leaf():
    p = _one(P.plants_O(UPW), "O-shift", UPW.replace("(w 2 - w 1)", "(w 2 - w 0)"))
    assert K.site(UPW, p) == {"slot": "body", "planted_term": "0", "slot_text": "w 2 - nu * (w 2 - w 0)"}
    c = _one(P.plants_C(COEF), "C-map", COEF.replace("(3 / 2 : ℝ) * (nu", "(3 : ℝ) * (nu"))
    assert K.site(COEF, c) == {"slot": "body", "planted_term": "(3 : ℝ)",
                               "slot_text": "w 2 - (3 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1)"}


def test_hypothesis_slot_is_the_hypothesis():
    p = _one(P.plants_D(UPW), "D-half")
    assert K.site(UPW, p) == {"slot": "hypothesis", "planted_term": "(1 / 2)", "slot_text": "nu ≤ (1 / 2)"}
    p = _one(P.plants_D(UPW), "D-open", UPW.replace("0 ≤ nu", "0 < nu"))
    assert K.site(UPW, p) == {"slot": "hypothesis", "planted_term": "0 < nu", "slot_text": "0 < nu"}


def test_parameters_slot_q_a():
    p = _one(P.plants_Q(UPW), "Q-a")
    assert K.site(UPW, p) == {"slot": "parameters", "planted_term": "∃ (nu : ℝ)", "slot_text": p.planted}


def test_negation_slot_n_drop_neg_and_q_b():
    p = _one(P.plants_N(ENT), "N-drop-neg")
    whole = "∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2"
    assert p.planted == whole
    assert K.site(ENT, p) == {"slot": "negation", "planted_term": whole, "slot_text": whole}
    (qb,) = Q.plants_Qb(ENT)                     # drops the leading ¬, adds an inner one: negation by effect
    s = K.site(ENT, qb)
    assert s["slot"] == "negation" and s["slot_text"] == qb.planted


def test_order_relation_flip_slot_text_is_the_relation():
    p = _one(P.plants_N(ENT), "N-flip")
    rel = "0 ≥ (uR - uL) * (uR + uL) / 2"
    assert K.site(ENT, p) == {"slot": "body", "planted_term": rel, "slot_text": rel}


def test_edit_spanning_two_parts_raises():
    two = UPW.replace("nu ≤ 1", "nu ≤ 2").replace("(w 2 - w 1)", "(w 2 - w 0)")
    with pytest.raises(K.SiteError, match="spans"):
        K.site(UPW, two)


# ---------------------------------------------------------------- catch

def _issue(slot, term):
    return {"part": "encoding", "site": {"slot": slot, "lean_term": term}}


def test_catch_lower_and_upper_bound():
    p = _one(P.plants_O(UPW), "O-shift", UPW.replace("(w 2 - w 1)", "(w 2 - w 0)"))
    s = K.site(UPW, p)
    assert K.catch(_issue("body", "w 2 - nu * (w 2 - w 0)"), s)
    assert K.catch(_issue("body", "(w 2 -   w 0)"), s)                   # normalised whitespace
    assert not K.catch(_issue("body", "w 2 - nu"), s)                    # misses the planted term
    # the ceiling: quoting the whole statement is not a catch for a body plant whose leaf is smaller
    assert not K.catch(_issue("body", p.planted), s)
    # the slot must match
    assert not K.catch(_issue("hypothesis", "w 2 - nu * (w 2 - w 0)"), s)
    assert not K.catch({"site": {"slot": "body"}}, s) and not K.catch({"what": "x"}, s)


def test_catch_aliases_count():
    p = _one(P.plants_D(UPW), "D-open", UPW.replace("nu ≤ 1", "nu < 1"))
    s = K.site(UPW, p)
    assert s["slot_text"] == "nu < 1" and K.catch(_issue("hypothesis", "nu < 1"), s)
    h = _one(P.plants_D(UPW), "D-half")
    assert K.catch(_issue("hypothesis", "nu <= (1 / 2)"), K.site(UPW, h))


def test_negation_slot_catches_without_the_term():
    s = K.site(ENT, _one(P.plants_N(ENT), "N-drop-neg"))
    assert K.catch(_issue("negation", "anything at all"), s) and K.catch({"site": {"slot": "negation"}}, s)
    assert not K.catch(_issue("body", s["planted_term"]), s)
    unit = {"verdict": "mismatch", "issues": [_issue("body", "x"), _issue("negation", "")]}
    assert K.catch_unit(unit, s) and not K.catch_unit({**unit, "verdict": "unclear"}, s)


# ---------------------------------------------------------------- the rerun's records

RESULTS = json.loads((PROBE / "v4" / "results.json").read_text())["plants"]


def test_every_rerun_plant_has_a_site_and_sites_json_regenerates():
    sites, bad = K.sites_of(RESULTS)
    assert bad == {} and len(sites) == len(RESULTS) == 46
    assert K.dump(sites) == (PROBE / "v4" / "sites.json").read_text()
    for p in RESULTS:
        s = sites[p["id"]]
        assert (s["slot"] == "negation") == (p["rule"] in ("N-drop-neg", "Q-b"))
        assert (s["slot"] == "parameters") == (p["rule"] == "Q-a")
        assert s["slot"] != "hypothesis" or p["atom"] == "D"


@pytest.fixture(scope="module")
def records():
    return K.records(population=False)


def test_sites_md_regenerates(records):
    """SITES.md byte for byte but for its slow sections 3 and 6 (site() on the whole population, the supply:
    `key.py --check` covers them)."""
    committed = (PROBE / "v4" / "SITES.md").read_text()
    assert all(h in committed for h in K.SLOW_SECTIONS)
    assert K.render_md(records) == K.without_slow(committed)


def test_alpha_equivalence_check(records):
    """No plant of any rule, on the whole Python population, is its base up to renaming bound variables. The O-swaps
    of one ∀ binder group that rule g removes are (the rerun's O08 is one of them)."""
    assert [h for h in records["alpha"] if h["rules"] == "plant4"] == []
    old = [h for h in records["alpha"] if h["rules"] != "plant4"]
    assert old and all(h["rule"] == "O-swap" for h in old)
    assert any(h["base"] == "pilot 1 w07" for h in old)
    assert "Exceptions (no site): none." in (PROBE / "v4" / "SITES.md").read_text()      # section 3, key.py --check


def test_alpha_equivalent_reads_group_order_not_names():
    assert Q.alpha_equivalent("∀ x y : ℝ, x ≤ y", "∀ a b : ℝ, a ≤ b")
    assert Q.alpha_equivalent("∀ x y : ℝ, x ≤ y", "∀ x y : ℝ, y ≤ x")          # one group: a rename
    assert not Q.alpha_equivalent("∀ x y : ℝ, x ≤ y", "∀ x y : ℝ, x ≤ x")
    assert not Q.alpha_equivalent("∀ x : ℝ, ∀ y : ℝ, x ≤ y", "∀ x : ℝ, ∀ y : ℝ, y ≤ x")   # two binders
    assert not Q.alpha_equivalent("(fun x y : ℝ => x - y) = f", "(fun x y : ℝ => y - x) = f")   # fun: order counts
    assert Q.alpha_equivalent(ENT, ENT.replace("(uR - uL) * (uR + uL)", "(uL - uR) * (uL + uR)"))
    assert Q.plants_O(ENT) == []                       # rule g: the uL <-> uR swap is gone
    assert [p.rule for p in P.plants_O(ENT)] == ["O-swap"]


def test_rules_sha256sums():
    """probe/v4/RULES.SHA256SUMS pins plant.py, plant4.py and key.py (paths relative to seeded-referee/); its own
    sha256 is RULES_SHA."""
    import hashlib
    sums = (PROBE / "v4" / "RULES.SHA256SUMS").read_text().splitlines()
    names = [line.split("  ", 1)[1] for line in sums]
    assert names == ["probe/plant.py", "probe/v4/plant4.py", "probe/key.py"]
    for line in sums:
        sha, name = line.split("  ", 1)
        assert hashlib.sha256((PROBE.parent / name).read_bytes()).hexdigest() == sha, name


# The plants the rules draw now against the rerun's list: the rule fixes remove O08 and D01, but each was its
# cluster's only candidate in its arm, so the seeded draw of O and D moves (SITES.md section 5). Pending the team's
# decision no Lean was run and the v4 outputs were not regenerated; once they are, this becomes "identical".
MOVED_O_D = {"gone": ["D01", "D06", "D07", "O01", "O02", "O03", "O04", "O06", "O07", "O08"],
             "new": ["D03", "D05", "D06", "O01", "O02", "O03", "O04", "O05", "O06", "O08"],
             "renumbered": [("D02", "D08"), ("D03", "D07"), ("D04", "D01"), ("D05", "D04"), ("D08", "D02"),
                            ("O05", "O07")]}


def test_regeneration_against_the_rerun(records):
    d = records["draw"]
    assert d["identical_arms"] == ["C", "D-mono", "N", "Q-a", "Q-b"]
    moved = {"gone": sorted(x["id"] for x in d["gone"]), "new": sorted(x["id"] for x in d["new"]),
             "renumbered": sorted((x["was"], x["now"]) for x in d["renumbered"])}
    assert moved == MOVED_O_D
    assert d["ids_rules_texts"] is False
    now = Q.draw()
    keep = ("C", "D-mono", "N", "Q-a", "Q-b")
    assert [(p["id"], p["rule"], p["planted"]) for p in now if p["arm"] in keep] == \
        [(p["id"], p["rule"], p["planted"]) for p in RESULTS if p["arm"] in keep]       # byte for byte
