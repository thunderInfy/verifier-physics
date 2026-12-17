"""The B1 run briefs of the seeded-referee study (research/next-paper/seeded-referee/b1/briefs/).

Every B1 clean-room manifest (`b1/b1.clean.json` and `b1-ref/b1.clean.json` under main/ and pilot/) records the
sha256 of the brief it was given as `brief_sha256`. Plain runs must match briefs/plain.md, reference-access runs
briefs/reference.md. Only the manifests are read, never a run's output.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
BRIEFS = SR / "b1" / "briefs"
MODE_BRIEF = {"b1": BRIEFS / "plain.md", "b1-ref": BRIEFS / "reference.md"}
# shas the staged briefs had when they were copied in
BRIEF_SHA = {
    "b1": "c2702901da451268e0bb07c74ab4d59254b20cb7dd8ab3b83da5b9472ebe27e2",
    "b1-ref": "e0f7a1b28e82dc76c4e631b5967b4cb1b5abdadebf06ce6aeefb2699190e9904",
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifests() -> list[Path]:
    return sorted(
        p for stage in ("main", "pilot") for mode in MODE_BRIEF for p in (SR / stage).glob(f"*/{mode}/*.clean.json")
    )


def test_briefs_have_the_recorded_shas():
    for mode, path in MODE_BRIEF.items():
        assert _sha(path) == BRIEF_SHA[mode], path


def test_every_b1_manifest_is_found():
    found = _manifests()
    main = [p for p in found if p.relative_to(SR).parts[0] == "main"]
    pilot = [p for p in found if p.relative_to(SR).parts[0] == "pilot"]
    assert len(main) == 18  # 9 bundles x {b1, b1-ref}
    assert len(pilot) == 2  # 2 pilot bundles, plain B1 only


@pytest.mark.parametrize("manifest", _manifests(), ids=lambda p: str(p.relative_to(SR)))
def test_manifest_brief_sha_matches_the_committed_brief(manifest: Path):
    mode = manifest.parent.name
    recorded = json.loads(manifest.read_text())["brief_sha256"]
    assert recorded == _sha(MODE_BRIEF[mode])
