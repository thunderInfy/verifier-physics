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
if not (ARM / "build_10ii.py").is_file():
    pytest.skip("arm 10.ii folder not present", allow_module_level=True)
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
    assert key["units"]["u01"]["role"] == "decoy"
    assert (s["targets_P"]["mismatch"], s["targets_P"]["n"]) == (11, 11)
    assert (s["paired_F"]["mismatch"], s["paired_F"]["n"]) == (0, 2)
    assert (s["decoys_P"]["mismatch"], s["decoys_P"]["n"]) == (1, 14)
    assert (s["decoys_F"]["mismatch"], s["decoys_F"]["n"]) == (1, 14)
    assert s["standing_caught_in_both"]["both"] == 9
