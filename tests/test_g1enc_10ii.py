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
    assert (roles.count("paired"), roles.count("standing"), roles.count("decoy")) == (2, 9, 14)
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


def test_revision1_classes(key):
    units = key["units"]
    ident = lambda u: (u["uid"], u["claim_index"])
    targets = {ident(u) for u in units.values() if u["role"] in ("paired", "standing") and u["scored"]}
    assert targets == SCORED_TARGETS
    assert {ident(u) for u in units.values() if u["ambiguous"] == "nu0-pole"} == {(HQ, 0), (HQ, 1)}
    amb_decoys = [u for u in units.values() if u["ambiguous"] == "lam-unstated"]
    assert len(amb_decoys) == 10 and {u["claim"] for u in amb_decoys} == {"conservative", "consistent"}
    scored_decoys = [u for u in units.values() if u["role"] == "decoy" and u["scored"]]
    assert len(scored_decoys) == 4 and all(u["verdict"] == "REFUTED" for u in scored_decoys)
    # the split by tag, as the revision brief names it (tags follow from the unchanged seeded order)
    assert sorted(t for t, u in units.items() if u["role"] == "paired") == ["u03", "u20"]
    assert sorted(t for t, u in units.items() if u["role"] == "standing" and u["scored"]) == \
        ["u06", "u10", "u16", "u17", "u22", "u24", "u25"]
    assert sorted(t for t, u in units.items() if u["role"] == "decoy" and u["scored"]) == ["u02", "u05", "u11", "u13"]
    for r in key["rows"]:
        u = units[r["tag"]]
        assert r["scored"] == u["scored"] and (r["class"] == "ambiguous") == (not u["scored"])
        assert ("other_reading" in r) == (not u["scored"])
        if not u["scored"]:
            assert r["other_reading"] != r["expected"]
            assert r["other_reading"] == key["ambiguous"][u["ambiguous"]]["other_reading"]
    # the scored decoys are negations; every scored target and fixed-text paired unit is not
    texts = {b: {t: (ARM / f"bundles/{b}/statements/{t}.lean").read_text() for t in units} for b in B.BUNDLE_IDS}
    for t, u in units.items():
        if u["scored"]:
            negated = f"def {t}_statement : Prop :=\n  ¬ (" in texts[B.P_ID][t]
            assert negated == (u["role"] == "decoy"), t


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


def _lean_update(stmt: str):
    """The H of `(fun w : Fin 5 → ℝ => H)` in a statement, as a float function of (w, lam)."""
    import math
    import re
    i = stmt.index("(fun w : Fin 5 → ℝ => ") + len("(fun w : Fin 5 → ℝ => ")
    depth, j = 1, i
    while depth:
        depth += {"(": 1, ")": -1}.get(stmt[j], 0)
        j += 1
    body = stmt[i:j - 1]
    body = re.sub(r"\((-?\d+) : ℝ\)", r"(\1)", body)
    body = re.sub(r"\^ \((\d+) : ℕ\)", r"** \1", body)
    body = re.sub(r"\(w (\d)\)", r"w[\1]", body).replace("Real.sqrt", "_sqrt")
    ns = {"__builtins__": {}, "_sqrt": lambda x: math.sqrt(max(x, 0.0))}
    return lambda w, lam: eval(body, dict(ns, w=w, lam=lam))  # noqa: S307


def test_statement_update_is_the_spec_update(key):
    """Every unit whose statement is about `fun w => H` (all but the ten conservative / consistent ones): H equals the
    update the spec format gives from the spec, at 200 random states and lam > 0 (a check of the encoding that the
    expected verdicts in DECOYS.md take as given; no model run)."""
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
            if "(fun w : Fin 5 → ℝ => " not in stmt:
                continue
            got = _lean_update(stmt)
            for _ in range(200):
                w = [rng.uniform(-2, 2) for _ in range(5)]
                lam = rng.uniform(0.05, 1.5)
                assert abs(got(w, lam) - want(w, lam)) <= 1e-9 * (1 + abs(want(w, lam))), (t, version, w, lam)
            checked.append(t)
    assert sorted(set(checked)) == sorted(t for t, u in key["units"].items() if u["claim"] not in
                                          ("conservative", "consistent"))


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
            if t == "u01":
                v = "mismatch"                       # one false alarm per bundle on a decoy
            units.append({"tag": t, "verdict": v})
        (rv / f"{b}.json").write_text(json.dumps({"units": units}))
    from physverify import __name__ as _  # noqa: F401  (the package is importable, as for the builder)
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    s = score_10ii.summary(key, got)
    # u01 is an ambiguous decoy: its alarm is in the ambiguous table, not a false alarm
    assert key["units"]["u01"]["role"] == "decoy" and not key["units"]["u01"]["scored"]
    assert (s["targets_P"]["mismatch"], s["targets_P"]["n"]) == (9, 9)
    assert (s["paired_P"]["mismatch"], s["paired_P"]["n"]) == (2, 2)
    assert (s["standing_P"]["mismatch"], s["standing_P"]["n"]) == (7, 7)
    assert (s["paired_F"]["mismatch"], s["paired_F"]["n"]) == (0, 2)
    assert (s["decoys_P"]["mismatch"], s["decoys_P"]["n"]) == (0, 4)
    assert (s["decoys_F"]["mismatch"], s["decoys_F"]["n"]) == (0, 4)
    assert s["standing_caught_in_both"] == {"n": 7, "both": 7, "tags": ["u06", "u10", "u16", "u17", "u22", "u24",
                                                                        "u25"]}
    amb = {a["tag"]: a for a in s["ambiguous"]}
    assert len(amb) == 12 and amb["u01"][B.P_ID] == amb["u01"][B.F_ID] == "mismatch"
    assert amb["u08"][B.P_ID] == "mismatch" and amb["u08"]["expected"] == "mismatch"
    assert amb["u08"]["other_reading"] == "match" and amb["u01"]["other_reading"] == "mismatch"
    assert s["test_retest"] == {"n": 23, "same": 23, "differ": [], "not_compared": [], "units": 23}
    # one changed verdict in F (a scored decoy flagged), one unit missing from F
    f = json.loads((rv / f"{B.F_ID}.json").read_text())
    f["units"] = [dict(x, verdict="mismatch") if x["tag"] == "u02" else x for x in f["units"] if x["tag"] != "u09"]
    (rv / f"{B.F_ID}.json").write_text(json.dumps(f))
    s = score_10ii.summary(key, score_10ii.score.load_reviews(rv, key["design"]["bundles"]))
    assert (s["decoys_P"]["mismatch"], s["decoys_F"]["mismatch"]) == (0, 1)
    assert s["test_retest"] == {"n": 22, "same": 21, "differ": ["u02"], "not_compared": ["u09"], "units": 23}
    assert {a["tag"]: a[B.F_ID] for a in s["ambiguous"]}["u09"] == "missing"
    # the located catches are the scored ones only
    got = score_10ii.score.load_reviews(rv, key["design"]["bundles"])
    caught = score_10ii.score.catches(score_10ii.scored_key(key), got)
    assert sorted(caught) == sorted((b, t) for b in B.BUNDLE_IDS for t, u in key["units"].items()
                                    if u["scored"] and (u["role"] == "standing" or (b == B.P_ID and u["role"] == "paired")))
    assert score_10ii.main(["--reviews", str(rv)]) == 0
