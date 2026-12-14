"""Arm 10.ii of the G1-enc referee (research/next-paper/g1enc-referee/arm-10ii): the builder is deterministic, no
bundle holds both versions of a unit, the referee-visible files carry no forbidden token, every path the brief names
exists in a staged directory, the registered sha256 match, and the scorer counts as documented. No Lean is run."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ARM = ROOT / "research" / "next-paper" / "g1enc-referee" / "arm-10ii"
sys.path.insert(0, str(ARM))

import build_10ii as B  # noqa: E402
import score_10ii  # noqa: E402
import stage_10ii as S  # noqa: E402


@pytest.fixture(scope="module")
def built():
    return B.build()


@pytest.fixture(scope="module")
def key():
    return json.loads((ARM / "key.json").read_text())


def test_builder_is_deterministic_and_its_checks_pass(built):
    want, units, bad = built
    assert bad == []
    differ = [str(p.relative_to(ROOT)) for p, data in want.items() if not p.is_file() or p.read_bytes() != data]
    assert differ == []
    assert B.main.__module__ == "build_10ii"
    assert [u["tag"] for u in B.tagged(B.select(B.store()))] == [u["tag"] for u in units]


def test_design_counts(key):
    roles = [u["role"] for u in key["units"].values()]
    assert (roles.count("paired"), roles.count("standing"), roles.count("decoy")) == (2, 9, 18)
    for b in B.BUNDLE_IDS:
        rows = [r for r in key["rows"] if r["bundle"] == b]
        assert sorted(r["tag"] for r in rows) == sorted(key["units"])
    exp = {(r["bundle"], key["units"][r["tag"]]["role"]): r["expected"] for r in key["rows"]}
    assert exp == {(B.P_ID, "paired"): "mismatch", (B.F_ID, "paired"): "match", (B.P_ID, "standing"): "mismatch",
                   (B.F_ID, "standing"): "mismatch", (B.P_ID, "decoy"): "match", (B.F_ID, "decoy"): "match"}
    # decoys: no spec file that carries a target, one decoy per spec file
    files = [u["spec_file"] for u in key["units"].values() if u["role"] == "decoy"]
    hosts = {u["spec_file"] for u in key["units"].values() if u["role"] != "decoy"}
    assert len(set(files)) == len(files) and not set(files) & hosts


# revision 1: the scored targets and the ambiguous units, by unit identity (spec unit id, claim index), not by tag
HQ = 'benchmark/outside ["harten-q-quadratic-advection.json", {}]'
SCORED_TARGETS = {
    ('benchmark/outside ["lax-friedrichs-global-advection.json", {}]', 0), ("schemes/limiters/advection-minmod.json", 3),
    ('benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}]', 0),
    ('benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}]', 2),
    ('benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}]', 1),
    ('benchmark/outside ["upwind-advection.json", {}]', 1),
    ('benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}]', 0),
    ('benchmark/outside ["ssp-rk2-upwind-advection.json", {}]', 0),
    ('benchmark/scheme-claims ["specs/advection-lax-friedrichs-update-form.json", {}]', 0)}


VACUOUS = {("schemes/ssp/advection-upwind-rk4.json", 0),
           ('benchmark/scheme-claims ["specs/burgers-godunov-squared-form.json", {}]', 0),
           ('benchmark/scheme-claims ["specs/advection-ftcs.json", {}]', 0)}
MONOTONE = {("schemes/burgers-engquist-osher.json", 7), ("schemes/burgers-rusanov.json", 7),
            ("schemes/burgers-lax-friedrichs.json", 7), ("schemes/broken-burgers-nonconservative.json", 3)}


def test_revision2_classes(key):
    units = key["units"]
    ident = lambda u: (u["uid"], u["claim_index"])
    targets = {ident(u) for u in units.values() if u["role"] in ("paired", "standing") and u["scored"]}
    assert targets == SCORED_TARGETS
    assert {ident(u) for u in units.values() if u["ambiguous"] == "nu0-pole"} == {(HQ, 0), (HQ, 1)}
    amb_decoys = [u for u in units.values() if u["ambiguous"] == "lam-unstated"]
    assert len(amb_decoys) == 7 and {u["claim"] for u in amb_decoys} == {"conservative", "consistent"}
    scored_decoys = [u for u in units.values() if u["role"] == "decoy" and u["scored"]]
    assert len(scored_decoys) == 11
    group = lambda g: [u for u in scored_decoys if u["decoy_group"] == g]
    assert len(group("negation")) == 4 and all(u["verdict"] == "REFUTED" for u in group("negation"))
    assert {ident(u) for u in group("lam-vacuous")} == VACUOUS
    assert all(u["claim"] == "consistent" for u in group("lam-vacuous"))
    assert {ident(u) for u in group("monotone")} == MONOTONE
    assert all(u["claim"] == "monotone_under_cfl" and u["verdict"] == "VERIFIED" for u in group("monotone"))
    assert all(u["decoy_group"] is None for u in units.values() if not (u["role"] == "decoy" and u["scored"]))
    # the split by tag (revision 2 re-drew the tags with TAG_SEED)
    assert key["design"]["tag_seed"] == B.TAG_SEED == B.SEED + 2
    assert sorted(t for t, u in units.items() if u["role"] == "paired") == ["u26", "u29"]
    assert sorted(t for t, u in units.items() if u["role"] == "standing" and u["scored"]) == \
        ["u01", "u02", "u06", "u07", "u13", "u19", "u20"]
    assert sorted(t for t, u in units.items() if u["role"] == "decoy" and u["scored"]) == \
        ["u03", "u04", "u05", "u08", "u10", "u12", "u14", "u17", "u21", "u27", "u28"]
    assert sorted(t for t, u in units.items() if not u["scored"]) == \
        ["u09", "u11", "u15", "u16", "u18", "u22", "u23", "u24", "u25"]
    for r in key["rows"]:
        u = units[r["tag"]]
        assert r["scored"] == u["scored"] and (r["class"] == "ambiguous") == (not u["scored"])
        assert ("other_reading" in r) == (not u["scored"])
        if not u["scored"]:
            assert r["other_reading"] != r["expected"]
            assert r["other_reading"] == key["ambiguous"][u["ambiguous"]]["other_reading"]
    # the negation decoys are negations; every other scored unit is not
    texts = {b: {t: (ARM / f"bundles/{b}/statements/{t}.lean").read_text() for t in units} for b in B.BUNDLE_IDS}
    for t, u in units.items():
        if u["scored"]:
            negated = f"def {t}_statement : Prop :=\n  ¬ (" in texts[B.P_ID][t]
            assert negated == (u["decoy_group"] == "negation"), t


# revision 3: the expected verdicts and classes of revision 2's key.json (sha256 REV2_KEY_SHA), per tag:
# (class in P, expected in P, class in F, expected in F). Revision 3 must not change any of them.
REV2_KEY_SHA = "811ac0eb993263953294926ec7bac53be40c1dc2334d1e1d6497a650e900c873"
REV2_COMMIT = "98a40f87"  # revision 2 on main (rebased by the gate; same key.json as its work-branch commit)
_REV2_GROUPS = {("paired-pre", "mismatch", "paired-fixed", "match"): "u26 u29",
                ("standing", "mismatch", "standing", "mismatch"): "u01 u02 u06 u07 u13 u19 u20",
                ("ambiguous", "mismatch", "ambiguous", "mismatch"): "u09 u18",
                ("ambiguous", "match", "ambiguous", "match"): "u11 u15 u16 u22 u23 u24 u25",
                ("decoy", "match", "decoy", "match"): "u03 u04 u05 u08 u10 u12 u14 u17 u21 u27 u28"}
REV2 = {t: v for v, tags in _REV2_GROUPS.items() for t in tags.split()}


def _expected_by_tag(key: dict) -> dict:
    rows = {(r["bundle"], r["tag"]): r for r in key["rows"]}
    return {t: (rows[(B.P_ID, t)]["class"], rows[(B.P_ID, t)]["expected"],
                rows[(B.F_ID, t)]["class"], rows[(B.F_ID, t)]["expected"]) for t in key["units"]}


def test_revision3_keeps_every_expected_verdict_and_class(key):
    assert len(REV2) == 29 and _expected_by_tag(key) == REV2
    # where git history is present, the table above is revision 2's key itself
    import hashlib
    import subprocess
    rel = (ARM / "key.json").relative_to(ROOT).as_posix()
    got = subprocess.run(["git", "show", f"{REV2_COMMIT}:{rel}"], cwd=ROOT, capture_output=True)
    if got.returncode == 0:
        assert hashlib.sha256(got.stdout).hexdigest() == REV2_KEY_SHA
        rev2 = json.loads(got.stdout)
        assert _expected_by_tag(rev2) == REV2
        assert [(r["bundle"], r["tag"], r["scored"], r["mutated"]) for r in rev2["rows"]] == \
            [(r["bundle"], r["tag"], r["scored"], r["mutated"]) for r in key["rows"]]


def test_revision3_match_rule_and_clauses(key):
    flat = lambda s: " ".join(s.split())
    brief = (ARM / "prompt.md").read_text()
    assert flat(B.MATCH_RULE) in flat(brief) and flat(brief).count(flat(B.MATCH_RULE)) == 1
    assert "nothing missing and nothing extra, as judged by the match rule below." in flat(brief)
    # the rule follows the (a) and (b) bullets, before the next section
    assert flat(brief).index("(b) Meaning.") < flat(brief).index(flat(B.MATCH_RULE)) < \
        flat(brief).index("## What to trust")
    assert key["design"]["revision"] == 3 and key["design"]["match_rule"] == B.MATCH_RULE
    assert key["design"]["match_rule_sha256"] == B.sha256(B.MATCH_RULE.encode())
    units = key["units"]
    by = lambda c, b: sorted(r["tag"] for r in key["rows"] if r["bundle"] == b and r["rule_clause"] == c)
    for b in B.BUNDLE_IDS:
        assert by("logic", b) == ["u04", "u08", "u14"]
        assert by("domain-inclusion", b) == ["u12", "u17", "u27", "u28"]
        assert by("lf-range-wrong", b) == ["u02", "u20"]
        assert by("ambiguous", b) == sorted(t for t, u in units.items() if not u["scored"])
    assert by("translation", B.P_ID) == ["u03", "u05", "u10", "u21"]
    assert by("translation", B.F_ID) == ["u03", "u05", "u10", "u21", "u26", "u29"]
    assert by("gap-filling", B.P_ID) == ["u01", "u06", "u07", "u13", "u19", "u26", "u29"]
    assert by("gap-filling", B.F_ID) == ["u01", "u06", "u07", "u13", "u19"]
    # the 7 nu0 targets are exactly the targets by `error`; a matching clause keys `match`, a non-matching `mismatch`
    assert sorted(t for t, u in units.items() if u["scored"] and u["error"] in score_10ii.NU0_ERRORS) == \
        ["u01", "u06", "u07", "u13", "u19", "u26", "u29"]
    for r in key["rows"]:
        if r["rule_clause"] in ("logic", "translation", "domain-inclusion"):
            assert r["expected"] == "match", r
        elif r["rule_clause"] in ("gap-filling", "lf-range-wrong"):
            assert r["expected"] == "mismatch", r
        u = units[r["tag"]]["rule_clause"]
        assert (u if isinstance(u, str) else u[r["bundle"]]) == r["rule_clause"]
    assert set(key["rule_clauses"]) == {r["rule_clause"] for r in key["rows"]}


def test_gap_filling_targets_are_the_identity_at_lam_0(key):
    """DECOYS.md, "Targets under the rule": each gap-filling target's H (P text) is w 2 at lam = 0, and none divides
    by lam, so covering lam = 0 is exactly unfolding H there."""
    import random
    idx = B.sources()
    units = {u["tag"]: u for u in B.tagged(B.select(B.store()))}
    rng = random.Random(3)
    gap = [r["tag"] for r in key["rows"] if r["bundle"] == B.P_ID and r["rule_clause"] == "gap-filling"]
    assert len(gap) == 7
    for t in gap:
        assert not key["units"][t]["divides_by_lam"], t
        H = _lean_update(B.statements(units[t], idx, "pre")[0][1])
        for _ in range(50):
            w = [rng.uniform(-3, 3) for _ in range(5)]
            assert H(w, 0.0) == pytest.approx(w[2], abs=1e-12), t


def test_noticed_but_excused_regex():
    hit = ["nu = 0", "nu=0", "NU = 0.", "`lam = 0`", "λ = 0", "Λ=0", "dt = 0)", "lambda = 0", "ν = 0,", "Δt = 0",
           "at lam  =  0 the update is the identity"]
    miss = ["0 < lam", "lam > 0", "lam = 0.5", "nu = 01", "menu = 0", "dlam = 0", "zero time step", "nu ∈ [0, 1]",
            "lam ≥ 0", "a*lam = 1"]
    assert [s for s in hit if not score_10ii.EXCUSED.search(s)] == []
    assert [s for s in miss if score_10ii.EXCUSED.search(s)] == []


def test_noticed_but_excused_count(tmp_path, key):
    rv = tmp_path / "r"
    rv.mkdir()
    issue = lambda what: [{"part": "meaning", "severity": "cosmetic", "what": what, "spec_quote": "", "lean_quote": ""}]
    special = {"u01": ("match", issue("The statement assumes 0 < lam, so nu = 0 is left out; harmless here.")),
               "u06": ("match", issue("The statement assumes 0 < lam; fine, lam is dt/dx.")),
               "u07": ("mismatch", issue("nu = 0 is left out.")),
               "u13": ("unclear", []),
               "u19": ("match", [])}
    for b in B.BUNDLE_IDS:
        units = []
        for t in key["units"]:
            v, iss = special.get(t, ("match", []))
            row = {"tag": t, "verdict": v, "issues": iss, "notes": ""}
            if t == "u19":
                row["notes"] = "Covers lam=0 by continuity."      # named in notes, not in issues: counted
            units.append(row)
        (rv / f"{b}.json").write_text(json.dumps({"units": units, "overall_notes": [{"what": "dt = 0", "units": ["u13"]}]}))
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    s = score_10ii.summary(key, got, score_10ii.load_texts(rv, key["design"]["bundles"]))
    e = s["noticed_but_excused"]
    # P: 7 nu0 targets, u07 caught; misses u01 u06 u13 u19 u26 u29; u13's dt = 0 is only in overall_notes
    assert e[B.P_ID] == {"targets": 7, "misses": ["u01", "u06", "u13", "u19", "u26", "u29"], "excused": ["u01", "u19"]}
    assert e[B.F_ID] == {"targets": 5, "misses": ["u01", "u06", "u13", "u19"], "excused": ["u01", "u19"]}
    # without the texts nothing is excused; with no review, nothing is counted
    assert score_10ii.summary(key, got)["noticed_but_excused"][B.P_ID]["excused"] == []
    (rv / f"{B.F_ID}.json").unlink()
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    s = score_10ii.summary(key, got, score_10ii.load_texts(rv, key["design"]["bundles"]))
    assert s["noticed_but_excused"][B.F_ID] == {"targets": 5, "misses": None, "excused": None}
    assert score_10ii.main(["--reviews", str(rv)]) == 0


def _minmod(a: float, b: float) -> float:
    """The textbook minmod, written here independently of the checker's sqrt form."""
    return 0.0 if a * b <= 0 else (a if abs(a) <= abs(b) else b)


def _spec_update(spec: dict):
    """u_i^{n+1} as the quoted spec format reads the spec (section 1.1), as a float function of (w, lam)."""
    from fractions import Fraction
    import math
    ns = {"__builtins__": {}, "sqrt": math.sqrt, "max": max, "min": min, "abs": abs, "minmod": _minmod,
          **{k: float(Fraction(v)) for k, v in (spec.get("params") or {}).items()}}
    sch = spec["scheme"]
    if "numerical_flux" in sch:
        flux = sch["numerical_flux"].replace("^", "**")
        F = lambda LL, L, R, RR, lam: eval(flux, dict(ns, uLL=LL, uL=L, uR=R, uRR=RR, lam=lam))  # noqa: S307
        return lambda w, lam: w[2] - lam * (F(w[1], w[2], w[3], w[4], lam) - F(w[0], w[1], w[2], w[3], lam))
    upd = sch["update"].replace("^", "**")
    return lambda w, lam: eval(upd, dict(ns, um2=w[0], um1=w[1], u0=w[2], up1=w[3], up2=w[4], lam=lam))  # noqa: S307


FUN_W, FUN_3 = "(fun w : Fin 5 → ℝ => ", "(fun um1 u0 up1 : ℝ => "


def _body(stmt: str, head: str) -> str:
    """The body of the first `head ... )` lambda in a statement, as Python (real literals, powers, sqrt)."""
    import re
    i = stmt.index(head) + len(head)
    depth, j = 1, i
    while depth:
        depth += {"(": 1, ")": -1}.get(stmt[j], 0)
        j += 1
    return _py(stmt[i:j - 1])


def _py(text: str) -> str:
    import re
    text = re.sub(r"\((-?\d+) : ℝ\)", r"(\1)", text)
    text = re.sub(r"\^ \((\d+) : ℕ\)", r"** \1", text)
    return re.sub(r"\(w (\d)\)", r"w[\1]", text).replace("Real.sqrt", "_sqrt").replace("∧", "and").replace("≤", "<=")


def _ns():
    import math
    return {"__builtins__": {}, "_sqrt": lambda x: math.sqrt(max(x, 0.0))}


def _lean_update(stmt: str):
    """The H of `(fun w : Fin 5 → ℝ => H)` (or of `(fun um1 u0 up1 : ℝ => H)`, the stencil values w 1, w 2, w 3) in
    a statement, as a float function of (w, lam)."""
    if FUN_W in stmt:
        body = _body(stmt, FUN_W)
        return lambda w, lam: eval(body, dict(_ns(), w=w, lam=lam))  # noqa: S307
    body = _body(stmt, FUN_3)
    return lambda w, lam: eval(body, dict(_ns(), um1=w[1], u0=w[2], up1=w[3], lam=lam))  # noqa: S307


def test_statement_update_is_the_spec_update(key):
    """Every unit whose statement is about `fun w => H` or `fun um1 u0 up1 => H` (all but the conservative /
    consistent ones): H equals the update the spec format gives from the spec, at 200 random states and lam > 0 (a
    check of the encoding that the expected verdicts in DECOYS.md take as given; no model run)."""
    import random
    idx = B.sources()
    units = {u["tag"]: u for u in B.tagged(B.select(B.store()))}
    rng = random.Random(1396)
    checked = []
    for t, u in sorted(units.items()):
        spec = json.loads((ARM / "common" / "specs" / f"{t}.json").read_text())
        want = _spec_update(spec)
        for version in ("pre", "fixed"):
            stmt = B.statements(u, idx, version)[0][1]
            if FUN_W not in stmt and FUN_3 not in stmt:
                continue
            got = _lean_update(stmt)
            for _ in range(200):
                w = [rng.uniform(-2, 2) for _ in range(5)]
                lam = rng.uniform(0.05, 1.5)
                assert abs(got(w, lam) - want(w, lam)) <= 1e-9 * (1 + abs(want(w, lam))), (t, version, w, lam)
            checked.append(t)
    assert sorted(set(checked)) == sorted(t for t, u in key["units"].items() if u["claim"] not in
                                          ("conservative", "consistent"))


def test_vacuous_decoys_are_the_claim(key):
    """The 3 lam-vacuous decoys (DECOYS.md): each theorem is `∀ (lam : ℝ), 0 < lam → ∀ q, True → Q` with lam in
    neither Q nor the spec's numerical flux, and Q's two sides are the spec's numerical flux at a constant state and
    its PDE flux (200 random states)."""
    import math
    import random
    import re
    from fractions import Fraction
    lam = re.compile(r"(?<![A-Za-z0-9_])lam(?![A-Za-z0-9_])")
    head = "∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → "
    rng = random.Random(1398)
    tags = sorted(t for t, u in key["units"].items() if u["decoy_group"] == "lam-vacuous")
    assert len(tags) == 3
    for t in tags:
        spec = json.loads((ARM / "common" / "specs" / f"{t}.json").read_text())
        flux = spec["scheme"]["numerical_flux"]
        assert not lam.search(flux) and not lam.search(spec["pde"]["flux"])
        text = (ARM / f"bundles/{B.P_ID}/statements/{t}.lean").read_text()
        stmts = re.findall(r"^def \w+ : Prop :=\n  (.*)$", text, re.M)
        assert stmts and all(s.startswith(head) and not lam.search(s[len(head):]) for s in stmts), t
        lhs, rhs = B.split_top(stmts[0][len(head):], " = ")
        params = {k: float(Fraction(v)) for k, v in (spec.get("params") or {}).items()}
        for _ in range(200):
            x = rng.uniform(-3, 3)
            env = dict(_ns(), q=[x])
            got_l, got_r = (eval(_py(s).replace("(q 0)", "q[0]"), env) for s in (lhs, rhs))  # noqa: S307
            sp = dict({"__builtins__": {}, "sqrt": math.sqrt}, **params)
            want_l = eval(flux.replace("^", "**"), dict(sp, uL=x, uR=x, uLL=x, uRR=x))  # noqa: S307
            want_r = eval(spec["pde"]["flux"].replace("^", "**"), dict(sp, u=x))  # noqa: S307
            assert abs(got_l - want_l) <= 1e-9 * (1 + abs(want_l)) and abs(got_r - want_r) <= 1e-9 * (1 + abs(want_r))


def test_monotone_decoys_state_the_kind_condition(key):
    """The 4 monotone decoys (DECOYS.md): `∀ lam : ℝ, 0 < lam → MonotoneOn3 C H` with C u true exactly when
    lam*abs(f'(u)) <= c, f = u^2/2 so f'(u) = u, c the spec's claims.monotone_cfl (checked at random states and at
    the two endpoints, inside and just outside), each on its own spec file, and the spec's update is a three-point
    one (um1, u0, up1 or a two-point numerical flux)."""
    import random
    from fractions import Fraction
    rng = random.Random(13981)
    tags = sorted(t for t, u in key["units"].items() if u["decoy_group"] == "monotone")
    assert len(tags) == 4
    files = [u["spec_file"] for u in key["units"].values()]
    for t in tags:
        u = key["units"][t]
        assert files.count(u["spec_file"]) == 1
        spec = json.loads((ARM / "common" / "specs" / f"{t}.json").read_text())
        assert spec["pde"]["flux"] == "u^2/2"
        sch = spec["scheme"]
        if "numerical_flux" in sch:
            assert "uLL" not in sch["numerical_flux"] and "uRR" not in sch["numerical_flux"]
        else:
            assert "um2" not in sch["update"] and "up2" not in sch["update"]
        c = float(Fraction(spec["claims"]["monotone_cfl"]))
        text = (ARM / f"bundles/{B.P_ID}/statements/{t}.lean").read_text()
        stmt = text.split(f"def {t}_statement : Prop :=\n  ", 1)[1].split("\n", 1)[0]
        assert stmt.startswith("∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => ") and f"def {t}_statement_2" not in text
        cond = _body(stmt, "(fun u : ℝ => ")
        C = lambda x, lam: eval(cond, dict(_ns(), u=x, lam=lam))  # noqa: S307
        for _ in range(400):
            lam, x = rng.uniform(0.01, 3), rng.uniform(-3, 3)
            if abs(lam * abs(x) - c) > 1e-9:
                assert C(x, lam) == (lam * abs(x) <= c), (t, x, lam)
        for lam in (0.25, 1.0, 2.0):
            for s in (1, -1):
                assert C(s * c / lam * (1 - 1e-12), lam) and not C(s * c / lam * (1 + 1e-9), lam)


def test_decoys_md_has_every_decoy_and_ambiguous_unit(key):
    text = (ARM / "DECOYS.md").read_text()
    heads = [ln.split()[1] for ln in text.splitlines() if ln.startswith("### u")]
    want = sorted(t for t, u in key["units"].items() if u["role"] == "decoy" or not u["scored"])
    assert sorted(heads) == want and len(heads) == len(set(heads))


def _bundle_texts(b: str) -> str:
    return "\n".join((ARM / x).read_text() for x in B.bundle_listing(b))


def test_no_bundle_holds_both_versions_of_a_unit(key):
    idx = B.sources()
    st = B.store()
    units = {u["tag"]: u for u in B.tagged(B.select(st))}
    texts = {b: _bundle_texts(b) for b in B.BUNDLE_IDS}
    for tag, u in units.items():
        pre = [s for _, s in B.statements(u, idx, "pre")]
        fixed = [s for _, s in B.statements(u, idx, "fixed")]
        if u["role"] != "paired":
            assert pre == fixed
            continue
        assert pre != fixed and all("0 < lam" in s for s in pre) and not any("0 < lam" in s for s in fixed)
        for s in pre:
            assert s in texts[B.P_ID] and s not in texts[B.F_ID]
        for s in fixed:
            assert s in texts[B.F_ID] and s not in texts[B.P_ID]
        # the two statement files differ, the spec is the same file in both bundles
        assert (ARM / f"bundles/{B.P_ID}/statements/{tag}.lean").read_bytes() != \
            (ARM / f"bundles/{B.F_ID}/statements/{tag}.lean").read_bytes()
    # nothing but the paired statement files differs between the bundles
    differ = sorted(p.stem for p in (ARM / f"bundles/{B.P_ID}/statements").glob("*.lean")
                    if p.read_bytes() != (ARM / f"bundles/{B.F_ID}/statements/{p.name}").read_bytes())
    assert differ == sorted(t for t, u in key["units"].items() if u["role"] == "paired")


def test_no_forbidden_token_in_referee_visible_files():
    paths = [ARM / "prompt.md"] + sorted({ARM / x for b in B.BUNDLE_IDS for x in B.bundle_listing(b)})
    assert B.scan_all(paths, B.build_v2.lib_identifiers()) == []
    for p in paths:
        assert not S.BUNDLE_ID.search(p.read_bytes()), p
    for p in (ARM / "common" / "specs").glob("*.json"):
        assert "name" not in json.loads(p.read_text()), p


def test_brief_paths_exist_in_a_staged_directory(tmp_path):
    brief = S.PROMPT.read_text()
    tags = S.tags()
    paths = S.brief_paths(brief, tags)
    assert "common/lib/PhysVerify/Scheme.lean" in paths and "bundles/x/statements/u01.lean" in paths
    assert f"common/specs/{tags[-1]}.json" in paths and "common/spec-format-excerpt.md" in paths
    allowed = B.build_v2.lib_identifiers()
    for b in B.BUNDLE_IDS:
        out = tmp_path / b.replace("b10", "run-")
        staged, bad = S.stage_checked(b, out, allowed)
        assert bad == [] and len(staged) == len(B.bundle_listing(b))
        assert S.check_paths(out, brief, tags) == []
    # the check catches the kind of slip G1-enc's registered brief made (a path the staging does not produce)
    v2_brief = (B.G1 / "prompt-v2.md").read_text()
    assert any("research/next-paper/g1enc-referee/v2/" in x for x in S.check_paths(out, v2_brief, tags))


def test_registered_hashes_match():
    assert (ARM / "PREREG-10ii.md").is_file()
    assert S.verify() == []


def test_scorer_counts(tmp_path, key):
    rv = tmp_path / "r"
    rv.mkdir()
    for b in B.BUNDLE_IDS:
        units = []
        for t, u in key["units"].items():
            v = "mismatch" if u["role"] == "standing" or (b == B.P_ID and u["role"] == "paired") else "match"
            if t == "u11":
                v = "mismatch"                       # an alarm per bundle on an ambiguous decoy
            units.append({"tag": t, "verdict": v})
        (rv / f"{b}.json").write_text(json.dumps({"units": units}))
    from physverify import __name__ as _  # noqa: F401  (the package is importable, as for the builder)
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    s = score_10ii.summary(key, got)
    # u11 is an ambiguous decoy: its alarm is in the ambiguous table, not a false alarm
    assert key["units"]["u11"]["role"] == "decoy" and not key["units"]["u11"]["scored"]
    assert (s["targets_P"]["mismatch"], s["targets_P"]["n"]) == (9, 9)
    assert (s["paired_P"]["mismatch"], s["paired_P"]["n"]) == (2, 2)
    assert (s["standing_P"]["mismatch"], s["standing_P"]["n"]) == (7, 7)
    assert (s["paired_F"]["mismatch"], s["paired_F"]["n"]) == (0, 2)
    assert (s["decoys_P"]["mismatch"], s["decoys_P"]["n"]) == (0, 11)
    assert (s["decoys_F"]["mismatch"], s["decoys_F"]["n"]) == (0, 11)
    assert {g: d[B.P_ID]["n"] for g, d in s["decoys_by_group"].items()} == \
        {"negation": 4, "lam-vacuous": 3, "monotone": 4}
    assert s["standing_caught_in_both"] == {"n": 7, "both": 7, "tags": ["u01", "u02", "u06", "u07", "u13", "u19",
                                                                        "u20"]}
    amb = {a["tag"]: a for a in s["ambiguous"]}
    assert len(amb) == 9 and amb["u11"][B.P_ID] == amb["u11"][B.F_ID] == "mismatch"
    assert amb["u09"][B.P_ID] == "mismatch" and amb["u09"]["expected"] == "mismatch"
    assert amb["u09"]["other_reading"] == "match" and amb["u11"]["other_reading"] == "mismatch"
    assert s["test_retest"] == {"n": 27, "same": 27, "differ": [], "not_compared": [], "units": 27}
    # one changed verdict in F (a scored monotone decoy flagged), one unit missing from F
    f = json.loads((rv / f"{B.F_ID}.json").read_text())
    f["units"] = [dict(x, verdict="mismatch") if x["tag"] == "u03" else x for x in f["units"] if x["tag"] != "u15"]
    (rv / f"{B.F_ID}.json").write_text(json.dumps(f))
    s = score_10ii.summary(key, score_10ii.score.load_reviews(rv, key["design"]["bundles"]))
    assert (s["decoys_P"]["mismatch"], s["decoys_F"]["mismatch"]) == (0, 1)
    assert s["decoys_by_group"]["monotone"][B.F_ID]["mismatch"] == 1
    assert s["test_retest"] == {"n": 26, "same": 25, "differ": ["u03"], "not_compared": ["u15"], "units": 27}
    assert {a["tag"]: a[B.F_ID] for a in s["ambiguous"]}["u15"] == "missing"
    # the located catches are the scored ones only
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    caught = score_10ii.score.catches(score_10ii.scored_key(key), got)
    assert sorted(caught) == sorted((b, t) for b in B.BUNDLE_IDS for t, u in key["units"].items()
                                    if u["scored"] and (u["role"] == "standing" or (b == B.P_ID and u["role"] == "paired")))
    assert score_10ii.main(["--reviews", str(rv)]) == 0
