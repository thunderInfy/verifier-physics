"""Fast tests of the seeded-referee faithful-item rules (research/next-paper/seeded-referee/faithful/).

Every arm of F1-F6 on small synthetic Lean statements (written here, not taken from the bases), with the exact
rewrite text; every rewrite classified by B1's example checker (`b1/check_examples.py`, used as an oracle and not
edited) as an instance of its own family and of no family outside F1-F6; the selection's determinism, its at most 2
items per base and its rule for fewer than 50 bases; that it depends on the set of failed sites only; the failed-proof
fixpoint with a fake prover; the pinned sha256 sums and the dry-run table.
"""

from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
FAITHFUL = SR / "faithful"


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


RW = _load("sr_faithful_rewrite", FAITHFUL / "rewrite.py")
CE = _load("sr_faithful_check_examples", SR / "b1" / "check_examples.py")

# (base, arm, site key suffix or None, expected rewrite text)
CASES = [
    # F1
    ("∀ (a b : ℝ), |a - b| ≤ a + b", "F1", ">sqrt", "∀ (a b : ℝ), Real.sqrt ((a - b) ^ 2) ≤ a + b"),
    ("∀ (a b : ℝ), |a - b| ≤ a + b", "F1", ">max", "∀ (a b : ℝ), max (a - b) (-(a - b)) ≤ a + b"),
    ("∀ x : ℝ, Real.sqrt (x ^ 2) = x * x", "F1", ">abs", "∀ x : ℝ, |x| = x * x"),
    ("∀ x : ℝ, Real.sqrt (x ^ 2) = x * x", "F1", ">max", "∀ x : ℝ, max x (-x) = x * x"),
    ("∀ x : ℝ, 3 = max x (-x) + 1", "F1", ">abs", "∀ x : ℝ, 3 = |x| + 1"),
    ("∀ x : ℝ, 3 = max x (-x) + 1", "F1", ">sqrt", "∀ x : ℝ, 3 = Real.sqrt (x ^ 2) + 1"),
    # F2
    ("∀ (a b c : ℝ), min (a + c) (b - c) = c", "F2-swap", None, "∀ (a b c : ℝ), min (b - c) (a + c) = c"),
    ("∀ (a b c : ℝ), max c (min a b) = c", "F2-distrib", ">2", "∀ (a b c : ℝ), min (max c a) (max c b) = c"),
    ("∀ (a b c : ℝ), min (max a b) c = c", "F2-distrib", ">1", "∀ (a b c : ℝ), max (min a c) (min b c) = c"),
    ("∀ (a b c : ℝ), min (max c a) (max c b) = c", "F2-collect", None, "∀ (a b c : ℝ), max c (min a b) = c"),
    ("∀ (a b c : ℝ), max (min a c) (min b c) = c", "F2-collect", None, "∀ (a b c : ℝ), min (max a b) c = c"),
    # F3
    ("¬ (∀ (x : ℝ), x * x = x)", "F3-add", None, "¬ (∀ (z : ℝ), ∀ (x : ℝ), x * x = x)"),
    ("∃ z : ℝ, z * z = z + 1", "F3-add", None, "∃ (z0 : ℝ), ∃ z : ℝ, z * z = z + 1"),
    ("∀ (lam : ℝ) (u : ℝ), u * u = u ^ 2", "F3-drop", None, "∀ (u : ℝ), u * u = u ^ 2"),
    ("∀ (k : ℝ), ∀ (u : ℝ), u * u = u ^ 2", "F3-drop", None, "∀ (u : ℝ), u * u = u ^ 2"),
    ("∀ (x : ℝ), 0 ≤ x → x ≤ 1 → x * x ≤ x", "F3-name", None,
     "∀ (x : ℝ), ∀ (h1 : 0 ≤ x) (h2 : x ≤ 1), x * x ≤ x"),
    ("∀ (x : ℝ), ∀ (h : 0 ≤ x), 0 ≤ x * x", "F3-unname", None, "∀ (x : ℝ), 0 ≤ x → 0 ≤ x * x"),
    # F4
    ("∀ u : ℝ, (fun (a b : ℝ) => a * b + a) u (u + 1) = u", "F4-reduce", None, "∀ u : ℝ, u * (u + 1) + u = u"),
    ("∀ (lam : ℝ), lam * lam = 1", "F4-abstract", ":lam", "∀ (lam : ℝ), (fun (lam : ℝ) => lam * lam) lam = 1"),
    # F5
    ("∀ (x : ℝ), 0 ≤ x → x ≤ 1 → x * x ≤ x", "F5-premises", None, "∀ (x : ℝ), x ≤ 1 → 0 ≤ x → x * x ≤ x"),
    ("∀ (x : ℝ), x * x = 4 ∧ 0 < x + 3 ∧ x = 2", "F5-and", None, "∀ (x : ℝ), x = 2 ∧ 0 < x + 3 ∧ x * x = 4"),
    ("∀ (x : ℝ), x = 2 ∨ x * x = 9", "F5-or", None, "∀ (x : ℝ), x * x = 9 ∨ x = 2"),
    # F6
    ("∀ (x : ℝ), 0 ≤ x * x", "F6-negate", None, "∀ (x : ℝ), ¬ (x * x < 0)"),
    ("∀ (x : ℝ), x * x + 1 > 0", "F6-negate", None, "∀ (x : ℝ), ¬ (x * x + 1 ≤ 0)"),
    ("¬ (∀ (x : ℝ), ¬ (x < 0))", "F6-unnegate", None, "¬ (∀ (x : ℝ), 0 ≤ x)"),
    ("∀ (x : ℝ), ¬ (x * x ≥ 1) ∨ x = 1", "F6-unnegate", None, "∀ (x : ℝ), x * x < 1 ∨ x = 1"),
]


def _sites(text: str):
    good, listed = RW.sites("t", text)
    return good, listed


def _rewrites(text: str, arm: str, suffix: str | None) -> list[str]:
    good, _ = _sites(text)
    return [g["text"] for g in good if g["arm"] == arm and (suffix is None or g["site_key"].endswith(suffix))]


@pytest.mark.parametrize("base,arm,suffix,expect", CASES, ids=[f"{c[1]}{c[2] or ''}: {c[0][:30]}" for c in CASES])
def test_arm_exact_text(base, arm, suffix, expect):
    assert expect in _rewrites(base, arm, suffix)


@pytest.mark.parametrize("base,arm,suffix,expect", CASES, ids=[f"{c[1]}{c[2] or ''}: {c[0][:30]}" for c in CASES])
def test_oracle_own_family(base, arm, suffix, expect):
    fams = set(CE.check_pair(base, expect)["families"])
    assert arm[:2] in fams, fams
    assert fams <= set(RW.FAMILIES), fams


def test_every_arm_covered():
    assert {c[1] for c in CASES} == {"F1", "F2-swap", "F2-distrib", "F2-collect", "F3-add", "F3-drop", "F3-name",
                                     "F3-unname", "F4-reduce", "F4-abstract", "F5-premises", "F5-and", "F5-or",
                                     "F6-negate", "F6-unnegate"}


def test_every_synthetic_rewrite_passes_the_oracle():
    """Every usable site on the synthetic statements, not only the one each case names."""
    for base in sorted({c[0] for c in CASES}):
        good, _ = _sites(base)
        for g in good:
            fams = set(CE.check_pair(base, g["text"])["families"])
            assert g["family"] in fams and fams <= set(RW.FAMILIES), (base, g["arm"], g["new"], fams)


def _scalar(s: str) -> str:
    """`w 2` -> `w_2`: the checker's exact sampler cannot apply a free function to an index (its values check returns
    n/a there), so the oracle compares the two sides with each stencil value renamed to a scalar, on both sides."""
    return re.sub(r"\bw (\d)\b", r"w_\1", s)


def test_dryrun_rewrites_pass_the_oracle():
    """The first 3 usable sites per arm on each of the 17 pre-signing bases."""
    for b in RW.dryrun_bases():
        good, _ = _sites(b["statement"])
        seen: dict[str, int] = {}
        for g in good:
            seen[g["arm"]] = seen.get(g["arm"], 0) + 1
            if seen[g["arm"]] > 3:
                continue
            fams = set(CE.check_pair(b["statement"], g["text"])["families"])
            if g["family"] not in fams:
                fams = set(CE.check_pair(_scalar(b["statement"]), _scalar(g["text"]))["families"])
            assert g["family"] in fams and fams <= set(RW.FAMILIES), (b["id"], g["arm"], g["new"][:80], fams)


def test_small_surface_change_is_listed():
    good, listed = _sites("∀ (a b : ℝ), min a b = a")
    assert not [g for g in good if g["arm"] == "F2-swap"]
    assert any(x.get("arm") == "F2-swap" and x["reason"].startswith("surface change") for x in listed)
    _, listed = _sites("∀ (lam u : ℝ), u * u = u ^ 2")             # one name dropped from a group: 1 token
    assert any(x.get("arm") == "F3-drop" and x["reason"].startswith("surface change") for x in listed)


def test_claim_invisible_is_listed_not_usable():
    text = "∀ u : ℝ, u + |u + 1| * (u - u) = u"
    good, listed = _sites(text)
    assert not [g for g in good if g["family"] == "F1"]
    inv = [x for x in listed if x["reason"] == "claim-invisible"]
    assert {x["family"] for x in inv} == {"F1"} and len(inv) == 2
    res = RW.select([{"id": "b", "statement": text}])
    assert len(res["claim_invisible"]) == 2
    assert all(x["kind"] == "unmutated" or x["family"] != "F1" for x in res["items"])


def test_no_site_is_listed():
    _, listed = _sites("0 = 0")
    assert {x["family"] for x in listed if x["reason"] == "no site"} == set(RW.FAMILIES)
    _, listed = _sites("∀ (x : ℝ), (")
    assert listed and listed[0]["reason"].startswith("parse error")


def test_leading_negation_kept_by_term_families():
    """RULES.md section 7: F1, F2, F3-add and F4-abstract never change whether the text begins with `¬`."""
    texts = ["¬ (∀ (a b c : ℝ), max c (min a b) ≤ |a| + (fun (t : ℝ) => t) b)",
             "∀ (a b c : ℝ), max c (min a b) ≤ |a| + (fun (t : ℝ) => t) b"]
    for t in texts:
        good, _ = _sites(t)
        for g in good:
            if g["family"] in ("F1", "F2") or g["arm"] in ("F3-add", "F4-abstract"):
                assert g["text"].startswith("¬") == t.startswith("¬"), g["arm"]


# ---------------------------------------------------------------- selection

def _bases(n: int, nosite: int = 0) -> list[dict]:
    out = [{"id": f"unit{i:03d}", "statement": f"∀ (x : ℝ), 0 ≤ x → x ≤ {i + 1} → x * x ≤ {i + 1} * x"}
           for i in range(n - nosite)]
    out += [{"id": f"flat{i:03d}", "statement": f"{i} = {i}"} for i in range(nosite)]
    return out


def _check_caps(res: dict):
    per: dict[str, list] = {}
    for x in res["items"]:
        per.setdefault(x["base"], []).append(x)
    for b, xs in per.items():
        assert len(xs) <= 2, b
        assert sum(1 for x in xs if x["kind"] == "unmutated") <= 1, b
    ids = [x["id"] for x in res["items"] + res["pilot"]]
    assert len(ids) == len(set(ids))


def test_determinism_and_input_order():
    bases = _bases(60, nosite=3)
    a = json.dumps(RW.select(bases), ensure_ascii=False)
    b = json.dumps(RW.select(list(reversed(bases))), ensure_ascii=False)
    assert a == b


def test_sixty_bases_give_100_items():
    res = RW.select(_bases(60, nosite=3))
    assert (res["n_target"], res["R"], res["U"], res["n"]) == (100, 50, 50, 100)
    assert res["shortfall"]["rewrites"] == res["shortfall"]["unmutated"] == 0
    _check_caps(res)
    unm = {x["base"] for x in res["items"] if x["kind"] == "unmutated"}
    assert {f"flat{i:03d}" for i in range(3)} <= unm          # bases with no family hold the unmutated texts first
    fams = [x["family"] for x in res["items"] if x["kind"] == "rewrite"]
    counts = {f: fams.count(f) for f in set(fams)}
    assert max(counts.values()) - min(counts.values()) <= 1   # least-used family first: balanced where all apply
    assert len(res["pilot"]) == 12
    main_sites = {(x["base"], x["site_key"]) for x in res["items"] if x["kind"] == "rewrite"}
    assert not main_sites & {(x["base"], x["site_key"]) for x in res["pilot"] if x["kind"] == "rewrite"}


def test_fewer_than_50_bases():
    res = RW.select(_bases(20))
    assert (res["n_target"], res["R"], res["U"], res["n"]) == (40, 20, 20, 40)
    _check_caps(res)
    assert all(len(b["items"]) == 2 for b in res["bases"])
    res = RW.select(_bases(20, nosite=5))
    assert (res["n_target"], res["n"]) == (40, 35)
    assert res["shortfall"] == {"rewrites": 5, "unmutated": 0, "pilot_rewrites": 0, "pilot_unmutated": 6}
    _check_caps(res)


def test_second_round_when_sites_are_short():
    """55 bases, 10 of them without a family: 45 first rewrites, then 5 second rewrites on another family."""
    res = RW.select(_bases(55, nosite=10))
    assert res["n"] == 100
    _check_caps(res)
    second = [x for x in res["items"] if x["kind"] == "rewrite" and x["round"] == 2]
    assert len(second) == 5
    first = {x["base"]: x["family"] for x in res["items"] if x["kind"] == "rewrite" and x["round"] == 1}
    assert all(x["family"] != first[x["base"]] for x in second)


def test_failed_proof_is_replaced_and_listed():
    bases = _bases(20)
    res = RW.select(bases)
    r1 = next(x for x in res["items"] if x["kind"] == "rewrite")
    res2 = RW.select(bases, failed=[{"base": r1["base"], "site_key": r1["site_key"]}])
    assert (r1["base"], r1["site_key"]) not in {(x["base"], x.get("site_key")) for x in res2["items"]}
    assert any(x["reason"] == "proof failed" and x["site_key"] == r1["site_key"] for x in res2["listed"])
    assert res2["n"] == res["n"]


def _dump(res: dict) -> str:
    return json.dumps(res, sort_keys=True, ensure_ascii=False)


def test_failed_set_order_and_form_do_not_matter():
    """select is a function of the SET of failed sites: every order of 4 failed (base, site_key) pairs (3 main, 1
    pilot), with duplicates, as dicts, tuples or lists, gives byte-identical output."""
    bases = _bases(60, nosite=3)
    res = RW.select(bases)
    main = [x for x in res["items"] if x["kind"] == "rewrite"]
    pilot = [x for x in res["pilot"] if x["kind"] == "rewrite"]
    pairs = [(x["base"], x["site_key"]) for x in (main[0], main[7], main[23], pilot[2])]
    assert len(set(pairs)) == 4
    ref = _dump(RW.select(bases, failed=[{"base": b, "site_key": k} for b, k in pairs]))
    assert ref != _dump(res)
    for b, k in pairs:
        assert '"reason": "proof failed"' in ref and k in ref
    variants = []
    for perm in itertools.permutations(pairs):
        variants.append([{"base": b, "site_key": k} for b, k in perm])
        variants.append(list(perm))
    variants += [[list(p) for p in reversed(pairs)],
                 pairs + pairs[::-1],
                 [{"site_key": k, "base": b} for b, k in pairs] + [pairs[1], list(pairs[2])],
                 tuple(pairs) * 3,
                 set(pairs)]
    for v in variants:
        assert _dump(RW.select(bases, failed=v)) == ref, v


# ---------------------------------------------------------------- the failed-proof fixpoint (RULES.md section 6)

def _mixed_bases() -> list[dict]:
    """Synthetic bases with every family: the selection helper's bases and the arm cases' statements."""
    return _bases(20, nosite=2) + [{"id": f"case{i:02d}", "statement": s}
                                   for i, s in enumerate(sorted({c[0] for c in CASES}))]


def _fails(statement: str) -> bool:
    """The fake prover's fixed set of failing statements: about a third of them, by hash."""
    return hashlib.sha256(statement.encode()).hexdigest()[0] in "01234"


class _Prover:
    """A fake prover failing exactly the statements of _fails; it records every batch it gets. mode changes how
    it works through a batch (the answer must not depend on it): "plain", "reversed" (last obligation first, the
    answer dict built in that order), "chunks" (in chunks of 3, from the end), "crash" (raises on its second call)."""

    def __init__(self, mode: str = "plain", fails=_fails):
        self.mode, self.fails, self.batches = mode, fails, []

    def __call__(self, obl: list[dict]) -> dict[str, bool]:
        self.batches.append([o["statement"] for o in obl])
        if self.mode == "crash" and len(self.batches) == 2:
            raise RuntimeError("prover crashed")
        if self.mode == "reversed":
            return {o["name"]: not self.fails(o["statement"]) for o in reversed(obl)}
        if self.mode == "chunks":
            out = {}
            for i in range(len(obl), 0, -3):
                for o in obl[max(0, i - 3):i]:
                    out[o["name"]] = not self.fails(o["statement"])
            return out
        return {o["name"]: not self.fails(o["statement"]) for o in obl}

    def sent(self) -> list[str]:
        return [s for b in self.batches for s in b]


def test_fixpoint_proves_each_statement_at_most_once():
    bases = _mixed_bases()
    pr = _Prover()
    res, failed, cache = RW.fixpoint(bases, pr)
    sent = pr.sent()
    assert len(sent) == len(set(sent))
    assert len(pr.batches) >= 3 and failed                       # the fake makes several rounds
    assert set(cache) == set(sent)
    assert all(cache[s] == (not _fails(s)) for s in cache)
    obl = RW.obligations(res, bases)
    assert obl and all(cache[o["statement"]] for o in obl)      # every selected rewrite proved
    assert failed == sorted(failed, key=lambda f: (f["base"], f["site_key"]))
    # every failed site's own statement fails
    by_site = {}
    for good, _ in (RW.sites(b["id"], b["statement"]) for b in bases):
        for g in good:
            by_site[(g["base"], g["site_key"])] = g
    text = {b["id"]: b["statement"] for b in bases}
    for f in failed:
        assert _fails(f"({text[f['base']]}) ↔ ({by_site[(f['base'], f['site_key'])]['text']})"), f


def test_fixpoint_equals_select_with_its_failed_set():
    bases = _mixed_bases()
    res, failed, _ = RW.fixpoint(bases, _Prover())
    assert _dump(res) == _dump(RW.select(bases, failed=failed))
    assert len([x for x in res["listed"] if x["reason"] == "proof failed"]) == len(failed)


def test_fixpoint_does_not_depend_on_how_the_prover_works():
    """Same failing statements, different batch handling, a cache filled ahead by other proofs, a run resumed from
    the cache of a crashed one: the same final selection, failed set and cache entries for the path's statements."""
    bases = _mixed_bases()
    ref, ref_failed, ref_cache = RW.fixpoint(bases, _Prover())
    for mode in ("reversed", "chunks"):
        res, failed, cache = RW.fixpoint(bases, _Prover(mode))
        assert (_dump(res), failed, cache) == (_dump(ref), ref_failed, ref_cache), mode
    # a cache filled ahead: every usable site's statement proved in one batch, in reverse order
    ahead = {}
    for b in reversed(bases):
        good, _ = RW.sites(b["id"], b["statement"])
        for g in good:
            st = f"({b['statement']}) ↔ ({g['text']})"
            ahead[st] = not _fails(st)
    pr = _Prover()
    res, failed, cache = RW.fixpoint(bases, pr, cache=dict(ahead))
    assert (_dump(res), failed) == (_dump(ref), ref_failed)
    assert pr.batches == [] and cache == ahead
    # a crash in the second round, then a resume from the cache it left
    crash = _Prover("crash")
    partial: dict = {}
    with pytest.raises(RuntimeError, match="crashed"):
        RW.fixpoint(bases, crash, cache=partial)
    assert partial and set(partial) == set(crash.batches[0])
    pr = _Prover()
    res, failed, cache = RW.fixpoint(bases, pr, cache=partial)
    assert (_dump(res), failed, cache) == (_dump(ref), ref_failed, ref_cache)
    assert not set(pr.sent()) & set(crash.batches[0])


def test_fixpoint_all_pass_is_one_call():
    bases = _mixed_bases()
    pr = _Prover(fails=lambda s: False)
    res, failed, cache = RW.fixpoint(bases, pr)
    assert len(pr.batches) == 1 and failed == []
    assert _dump(res) == _dump(RW.select(bases))
    assert sorted(pr.batches[0]) == sorted({o["statement"] for o in RW.obligations(res, bases)})
    assert all(cache.values())


def test_fixpoint_all_fail_terminates():
    """Every proof fails: rounds until no usable site is left; then no rewrite, every site listed once as failed."""
    bases = _bases(8)
    pr = _Prover(fails=lambda s: True)
    res, failed, cache = RW.fixpoint(bases, pr)
    n_sites = sum(len(RW.sites(b["id"], b["statement"])[0]) for b in bases)
    assert len(failed) == n_sites and len(cache) == len(pr.sent()) == n_sites
    assert not [x for x in res["items"] + res["pilot"] if x["kind"] == "rewrite"]
    assert res["shortfall"]["rewrites"] == res["R"]
    assert sum(1 for x in res["listed"] if x["reason"] == "proof failed") == n_sites


def test_fixpoint_rejects_a_prover_that_skips_or_adds_names():
    bases = _bases(6)
    with pytest.raises(ValueError):
        RW.fixpoint(bases, lambda obl: {o["name"]: True for o in obl[1:]})
    with pytest.raises(ValueError):
        RW.fixpoint(bases, lambda obl: {**{o["name"]: True for o in obl}, "extra": True})
    with pytest.raises(ValueError):
        RW.fixpoint(bases, lambda obl: {o["name"]: 1 for o in obl})


def test_obligations_form():
    bases = _bases(20)
    res = RW.select(bases)
    obl = RW.obligations(res, bases)
    text = {b["id"]: b["statement"] for b in bases}
    rew = [x for x in res["items"] + res["pilot"] if x["kind"] == "rewrite"]
    assert len(obl) == len(rew) and len({o["name"] for o in obl}) == len(obl)
    for o, x in zip(obl, rew):
        assert o["statement"] == f"({text[x['base']]}) ↔ ({x['text']})"
        assert o["proof"].startswith("first | ")
        assert "max_min_distrib_left, " not in o["proof"]       # the distributivity lemmas never sit in a simp set


# ---------------------------------------------------------------- pinned files

def _sums() -> dict[str, str]:
    out = {}
    for line in (FAITHFUL / "SHA256SUMS").read_text().splitlines():
        h, name = line.split(maxsplit=1)
        out[name.lstrip("*")] = h
    return out


def test_sha256sums():
    sums = _sums()
    assert set(sums) == {"RULES.md", "rewrite.py"}
    for name, h in sums.items():
        assert hashlib.sha256((FAITHFUL / name).read_bytes()).hexdigest() == h, name


RULES_SHA = "25968aa9fe5145b08bffec8b40868447fc749cda2ee664e2ccb11a2f6aee8a50"


def test_rules_sha_is_the_pinned_one():
    """RULES.md is the rule; code changes (rewrite.py) never move it."""
    assert hashlib.sha256((FAITHFUL / "RULES.md").read_bytes()).hexdigest() == RULES_SHA
    assert _sums()["RULES.md"] == RULES_SHA


def test_dryrun_table_is_current():
    md = (FAITHFUL / "DRYRUN.md").read_text()
    assert RW.dryrun_table(RW.dryrun_bases()) in md
