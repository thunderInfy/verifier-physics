"""The seeded-referee planting rules (research/next-paper/seeded-referee/probe/plant.py) on hand-checked statements:
each expected plant below was written by hand from the statement and the rule, then compared with the code's. No
Lean; the probe's helpers (polarity certificate, token diff, Q-a triviality) on the same statements. Then the rerun's
revised rules (probe/v4/plant4.py), and the rerun as ran: the current rules as a filter on its drawn plants, its
SHA256SUMS, and probe.py's refusal to run on this tree (probe/v4/EXCLUDED.md)."""

from __future__ import annotations

import difflib
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "research/next-paper/seeded-referee/probe"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("plant", PROBE / "plant.py")
PR = _load("seeded_probe", PROBE / "probe.py")

# pilot 1 w09, a writer text (upwind positivity on [0, 1])
UPW = ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))")
# pilot 1 w06's update with its two 3/2 sites, and a few more coefficient shapes
COEF = ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 / 2 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1))")
# a refutation with an entropy-style conclusion over uL, uR
ENT = "¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2)"
# a MonotoneOn3 refutation with a state domain (cl65's shape)
MONO = ("¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ (lam * x + (1 : ℝ))) "
        "(fun um1 u0 up1 : ℝ => u0 - lam * (up1 - um1)))")


def _by(ps, rule):
    return sorted(p.planted for p in ps if p.rule == rule)


def test_o_swap_and_shift_on_stencil_values():
    ps = P.plants_O(UPW)
    # the leaf reads w 1 and w 2: one swap (every occurrence in the leaf) ...
    assert _by(ps, "O-swap") == [
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 1 - nu * (w 1 - w 2))"]
    # ... and a shift of one occurrence by one, inside Fin 5: three occurrences, w 2 / w 2 / w 1, each up and down
    shifts = _by(ps, "O-shift")
    assert len(shifts) == 6
    assert "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 0))" in shifts
    assert "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 3 - nu * (w 2 - w 1))" in shifts


def test_o_swap_named_states_no_shift_for_uL_uR():
    ps = P.plants_O(ENT)
    assert _by(ps, "O-swap") == ["¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uL - uR) * (uL + uR) / 2)"]
    assert _by(ps, "O-shift") == []                   # uL / uR carry no stencil index


def test_o_shift_offset_names():
    ps = P.plants_O(MONO)
    # um1 and up1 are read, u0 too; um1 <-> u0 and u0 <-> up1 are adjacent in the binder list
    assert len(_by(ps, "O-swap")) == 2
    assert ("¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ (lam * x + (1 : ℝ))) "
            "(fun um1 u0 up1 : ℝ => u0 - lam * (up1 - u0)))") in _by(ps, "O-shift")


def test_c_fixed_map_keeps_the_site_style():
    ps = P.plants_C(COEF)
    assert _by(ps, "C-map") == sorted([
        # 3/2 as a factor: "other value v -> 2v"
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 : ℝ) * (nu / (3 / 2 : ℝ)) * (w 2 - w 1))",
        # 3/2 as a divisor is the coefficient 2/3 -> 4/3, so the divisor becomes 3/4
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
        "w 2 - (3 / 2 : ℝ) * (nu / (3 / 4 : ℝ)) * (w 2 - w 1))"])
    # the range's constants and the stencil indices are not sites; nor is the 1 of `1 - nu`
    assert P.plants_C(UPW) == []
    one = P.plants_C("∀ (lam u : ℝ), (u + u) / 2 - lam * (1 - lam) * (2 * u) = (1 : ℝ) * u")
    assert sorted(p.planted_term for p in one) == ["(2 : ℝ)", "1", "4"]   # / 2 -> / 4; 2 * u -> 1 * u; (1:ℝ)* -> 2


def test_c_map_table():
    F = P.Fraction
    assert [P.c_map(F(x)) for x in ("1/2", "1/4", "2", "1", "3", "-1", "101/100")] == \
        [F(1, 4), F(1, 2), F(1), F(2), F(6), F(-2), F(101, 50)]


def test_d_endpoints():
    ps = P.plants_D(UPW)
    assert _by(ps, "D-open") == sorted([
        "∀ (nu : ℝ), 0 < nu → nu ≤ 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))",
        "∀ (nu : ℝ), 0 ≤ nu → nu < 1 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"])
    assert _by(ps, "D-half") == [
        "∀ (nu : ℝ), 0 ≤ nu → nu ≤ (1 / 2) → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1))"]
    assert P.plants_D(ENT) == []                       # `0 < lam` alone is not a range endpoint


def test_d_mono_domain():
    ps = P.plants_D_mono(MONO)
    assert [p.planted_term for p in ps if p.rule == "D-mono-strict"] == ["<"]
    assert [p.planted_term for p in ps if p.rule == "D-mono-half"] == ["((1 : ℝ) / (2 : ℝ))"]
    assert "(fun x : ℝ => 0 ≤ (lam * x + ((1 : ℝ) / (2 : ℝ))))" in ps[1].planted


def test_q_a_and_q_b():
    (qa,) = P.plants_Q(UPW)
    assert qa.rule == "Q-a"
    assert qa.planted == ("∃ (nu : ℝ), 0 ≤ nu ∧ nu ≤ 1 ∧ Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
                          "w 2 - nu * (w 2 - w 1))")
    ref = "¬ (∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - nu * (w 2 - w 1)))"
    (qb,) = P.plants_Q(ref)
    assert qb.rule == "Q-b"
    assert qb.planted == ("∀ (nu : ℝ), 0 ≤ nu → nu ≤ 2 → ¬ Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => "
                          "w 2 - nu * (w 2 - w 1))")
    # the negation moves past the outermost binder and its hypotheses only
    (qb2,) = P.plants_Q(ENT)
    assert qb2.planted == "∀ (lam : ℝ), 0 < lam → ¬ (∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2)"


def test_n_drop_and_flip():
    ps = P.plants_N(ENT)
    assert _by(ps, "N-drop-neg") == ["∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≤ (uR - uL) * (uR + uL) / 2"]
    assert _by(ps, "N-flip") == ["¬ (∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), 0 ≥ (uR - uL) * (uR + uL) / 2)"]
    assert P.plants_N(UPW) == []                       # NonnegComb hides its inequality: no N site


def test_every_plant_is_checked_against_its_tree():
    for text in (UPW, COEF, ENT, MONO):
        for fn in (P.plants_O, P.plants_C, P.plants_D, P.plants_D_mono, P.plants_Q, P.plants_N):
            for p in fn(text):
                P.check_plant(text, p)
                assert p.expect is not None


def test_probe_helpers():
    drop = P.plants_N(ENT)[0].planted
    ok, why = PR.polarity_certified(drop, ENT)
    assert ok, why
    ok, _ = PR.polarity_certified(drop.replace("/ 2", "/ 3"), ENT)
    assert not ok                                      # a body change on top of the polarity: not certified
    td = PR.token_diff(UPW, P.plants_Q(UPW)[0].planted)
    assert td["plain"] and td["hunks"] == 3            # ∀ -> ∃, → -> ∧ twice
    swap = _by(P.plants_O(UPW), "O-swap")[0]
    assert PR.token_diff(UPW, swap)["hunks"] == 3      # w 2 / w 2 / w 1 indices exchanged
    q = PR.qa_trivial(P.plants_Q(UPW)[0].planted)
    assert q["trivial"] is True and q["point"] == "nu = 0"


# ---------------------------------------------------------------- the rerun's revised rules (probe/v4/plant4.py)

def _load_v4():
    """plant4.py imports the v4 harness's witness.py; the first run's probe.py (loaded above) has the frozen tree's
    witness / equiv in sys.modules, so they are set aside while plant4 loads and put back after."""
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


Q = _load_v4()
LMP_BODY = "Scheme.LocalMaxPrinciple (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1))"
LMP_REF = f"¬ (∀ (lam : ℝ), 0 ≤ lam → lam ≤ 2 → {LMP_BODY})"
POS_REF = "¬ (∀ (lam : ℝ), 0 ≤ lam → lam ≤ 2 → Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => w 2 - lam * (w 2 - w 1)))"


def test_rule_a_dropped_no_d_on_a_refutation_base():
    """Rule a (the range of a refutation shrunk onto a store unit's) is dropped (16 Dec): D has no plant on a
    refutation base, the writer refutation cl59 included; a VERIFIED base keeps plant.plants_D."""
    assert not hasattr(Q, "shrink_sites")
    refs = Q.refs_all()
    (b,) = [b for b in P.writer_bases() if b["base"] == "pilot 1 w02"]
    assert P.plants_D(b["statement"]) and Q.candidates([b], "D", refs) == {}
    ref = {"r": {"statement": LMP_REF}, "v": {"statement": UPW}}
    bases = [{"base": "r", "key": "r", "statement": LMP_REF}, {"base": "v", "key": "v", "statement": UPW}]
    assert list(Q.candidates(bases, "D", ref)) == ["v"]
    assert len(Q.candidates(bases, "D", ref)["v"]) == len(P.plants_D(UPW)) == 3


def test_rule_g_no_o_swap_of_one_forall_group():
    """An O-swap of two names of one ∀ binder group is a bound-variable rename (the rerun's O08): gone. A swap of two
    arguments of one `fun` group changes the function and stays."""
    assert [p.rule for p in P.plants_O(ENT)] == ["O-swap"] and Q.plants_O(ENT) == []
    assert len([p for p in Q.plants_O(MONO) if p.rule == "O-swap"]) == 2
    assert Q.plants_O(UPW) == P.plants_O(UPW)                      # stencil swaps (w 1 <-> w 2) stay


def test_rule_b_drops_the_d_mono_strictness_arm():
    ps = Q.candidates([{"base": "m", "key": "m", "statement": MONO}], "D-mono", {})["m"]
    assert [p.rule for p in ps] == ["D-mono-half"]


def test_rule_c_q_b_past_the_whole_parameter_block():
    (qb,) = Q.plants_Qb(ENT)
    assert qb.planted == "∀ (lam : ℝ), 0 < lam → ∀ (uL uR : ℝ), ¬ (0 ≤ (uR - uL) * (uR + uL) / 2)"
    P.check_plant(ENT, qb)
    assert Q.refutation_route(qb.planted) is None                      # no route: the entropy literal is not read
    (qp,) = Q.plants_Qb(POS_REF)
    assert qp.planted == ("∀ (lam : ℝ), 0 ≤ lam → lam ≤ 2 → ¬ Scheme.NonnegComb (fun (w : Fin 5 → ℝ) => "
                          "w 2 - lam * (w 2 - w 1))")
    route = Q.refutation_route(qp.planted)                             # lam = 0: the identity update, NonnegComb
    assert route and route["point"] == {"lam": 0}
    assert Q.refutation_route(Q.plants_Qb(LMP_REF)[0].planted) is None   # LMP: no route, left out
    assert Q.plants_Qb(UPW) == []                                      # not a refutation
    bases = [{"base": "pos", "key": "pos", "statement": POS_REF}, {"base": "lmp", "key": "lmp", "statement": LMP_REF}]
    assert list(Q.candidates(bases, "Q-b", {})) == ["pos"]


def test_rule_d_superbee_out_of_o_and_c_only():
    sb = {"base": "pilot 9 w01", "key": "schemes/limiters/advection-superbee.json #2", "statement": COEF}
    plain = {**sb, "base": "pilot 9 w02", "key": "schemes/advection-upwind.json #2"}
    assert Q.is_superbee(sb) and not Q.is_superbee(plain)
    for arm in ("O", "C"):
        assert list(Q.candidates([sb, plain], arm, {})) == ["pilot 9 w02"]
    refs = {sb["key"]: {"statement": COEF}, plain["key"]: {"statement": COEF}}
    assert list(Q.candidates([sb, plain], "D", refs)) == ["pilot 9 w01", "pilot 9 w02"]


# ---------------------------------------------------------------- the rerun as ran (probe/v4/EXCLUDED.md)

V4 = PROBE / "v4"
AS_RAN = "dd96a2e1"                                    # the rerun's commit: outputs, SHA256SUMS, probe.py as ran
AS_RAN_CODE = ("plant4.py", "probe.py")                # changed since; their SHA256SUMS lines name the as-ran files
RERUN = json.loads((V4 / "results.json").read_text())


def _git_show(rel: str) -> bytes:
    return subprocess.run(["git", "show", f"{AS_RAN}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout


def test_current_rules_as_a_filter_reject_exactly_o08_and_d01():
    """The current plant4 applied to the 46 plants the rerun drew: a plant passes if plant4.candidates still gives its
    rule and text on its base (rules a-g) and it is not alpha-equivalent to its base (check h)."""
    bases = {b["base"]: b for b in Q.P.writer_bases() + Q.P.reference_bases()}
    refs = Q.refs_all()
    rejected = set()
    for r in RERUN["plants"]:
        b = bases[r["base"]]
        assert (b["statement"], b["key"]) == (r["original"], r["unit"]), r["id"]
        now = Q.candidates([b], r["arm"], refs).get(b["base"], [])
        if not any((p.rule, p.planted) == (r["rule"], r["planted"]) for p in now) or \
                Q.alpha_equivalent(r["original"], r["planted"]):
            rejected.add(r["id"])
    assert len(RERUN["plants"]) == 46 and rejected == {"O08", "D01"}
    o8, d1 = ({r["id"]: r for r in RERUN["plants"]}[k] for k in ("O08", "D01"))
    # O08: rule g (a swap of the one ∀ group `uL uR`), and check h (alpha-equivalent to its base)
    (p,) = [p for p in Q.P.plants_O(o8["original"]) if p.planted == o8["planted"]]
    assert Q.bound_rename_swap(o8["original"], p) and Q.alpha_equivalent(o8["original"], o8["planted"])
    # D01: rule a's D-shrink; with rule a dropped no D plant is made on a refutation base; check h does not fire
    assert d1["rule"] == "D-shrink" and Q.S.split(refs[d1["unit"]]["statement"]).neg
    assert Q.candidates([bases[d1["base"]]], "D", refs) == {}
    assert not Q.alpha_equivalent(d1["original"], d1["planted"])


def test_unchanged_arms_redraw_byte_for_byte():
    """The arms the exclusions do not touch draw the rerun's plants again (ids, rules, texts); O and D would move
    (SITES.md section 5), which is why the draw is not regenerated."""
    keep = ("C", "D-mono", "N", "Q-a", "Q-b")
    assert [(p["id"], p["rule"], p["planted"]) for p in Q.draw() if p["arm"] in keep] == \
        [(p["id"], p["rule"], p["planted"]) for p in RERUN["plants"] if p["arm"] in keep]


def test_v4_sha256sums_as_ran():
    """Every output line of probe/v4/SHA256SUMS matches its file; the plant4.py and probe.py lines match the files at
    the rerun's commit. probe.py now is that file plus lines only (its header and guard): nothing removed or changed."""
    lines = [ln.split("  ", 1) for ln in (V4 / "SHA256SUMS").read_text().splitlines()]
    assert {n for _, n in lines} >= {"PROBE.md", "results.json", "truth.json", "supply.json", "d_shrink.json",
                                    "truth.py", *AS_RAN_CODE}
    for sha, name in lines:
        if name in AS_RAN_CODE:
            got = _git_show(f"research/next-paper/seeded-referee/probe/v4/{name}")
        else:
            got = (V4 / name).read_bytes()
        assert hashlib.sha256(got).hexdigest() == sha, name
    was = _git_show("research/next-paper/seeded-referee/probe/v4/probe.py").decode().splitlines()
    now = (V4 / "probe.py").read_text().splitlines()
    ops = difflib.SequenceMatcher(None, was, now, autojunk=False).get_opcodes()
    assert {op for op, *_ in ops} == {"equal", "insert"}


def test_as_ran_probe_refuses_on_this_tree():
    meta = RERUN["meta"]
    text = (V4 / "probe.py").read_text()
    assert f'"plant4_sha256": "{meta["plant4_sha256"]}"' in text and f'"harness_tree": "{meta["harness_tree"]}"' in text
    r = subprocess.run([sys.executable, str(V4 / "probe.py"), "--check"], cwd=ROOT, capture_output=True, text=True,
                       timeout=60)
    assert r.returncode == 1 and f"as ran at {AS_RAN}" in r.stderr and f"git worktree add <dir> {AS_RAN}" in r.stderr
    assert not r.stdout
