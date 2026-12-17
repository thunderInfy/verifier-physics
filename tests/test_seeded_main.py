"""The committed main run of the seeded-referee study (research/next-paper/seeded-referee/main/).

Checks the copy-in and the scoring against the committed files: every committed output's sha256 equals the
`output_sha256` of its `.clean.json`; no `.clean.json` keeps the owner, the prompt or a home path; the 45 scored
files are present; re-scoring one bundle per role with scoring/score_items.py (run as a subprocess, as it is used)
reproduces the committed scored file byte for byte; analysis.json and every scored file record the key sha256
pinned in key/SHA256SUMS. The analysis is not re-run here (its bootstrap is slow); MAIN.md records the two
byte-identical runs.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
MAIN = SR / "main"
SCORED = MAIN / "scored"

BUNDLES = ["r305801", "r326891", "r337196", "r394155", "r496990", "r602703", "r681579", "r827362", "r976563"]
RUN_ROLES = {"codex": "review.json", "claude": "review.json", "b1": "b1.json", "b1-ref": "b1.json"}
# scored role dir -> (input of a bundle, --rater label)
SCORED_ROLES = {
    "rater": (lambda b: MAIN / b / "codex" / "review.json", "codex"),
    "descriptive": (lambda b: MAIN / b / "claude" / "review.json", "claude"),
    "b1": (lambda b: MAIN / b / "b1" / "b1.json", "b1"),
    "b1-ref": (lambda b: MAIN / b / "b1-ref" / "b1.json", "b1-ref"),
    "b0": (lambda b: SR / "b0" / "runs" / "main" / f"{b}.json", "b0"),
}
# one bundle per role for the re-score
RESCORE = {"rater": "r827362", "descriptive": "r827362", "b1": "r394155", "b1-ref": "r305801", "b0": "r496990"}
KEY_SHA = "8fefcd55b6935bf6a7055344ac1df0901661362c01e6a4ba12ada396e58c2dca"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_outputs_match_their_manifests():
    n = 0
    for b in BUNDLES:
        for role, out in RUN_ROLES.items():
            d = MAIN / b / role
            stem = out.rsplit(".", 1)[0]
            m = json.loads((d / f"{stem}.clean.json").read_text(encoding="utf-8"))
            assert m["output"] == out
            assert sha(d / out) == m["output_sha256"], (b, role)
            assert {f.name for f in d.iterdir()} == {out, f"{stem}.clean.json", f"{stem}.audit.txt"}
            n += 1
    assert n == 36
    assert {d.name for d in MAIN.iterdir() if d.is_dir()} == set(BUNDLES) | {"scored"}


def test_manifests_are_in_public_form():
    for p in sorted(MAIN.glob("*/*/*.clean.json")) + sorted(MAIN.glob("*/*/*.audit.txt")):
        text = p.read_text(encoding="utf-8")
        assert "/home/" not in text, p
    for p in sorted(MAIN.glob("*/*/*.clean.json")):
        m = json.loads(p.read_text(encoding="utf-8"))
        assert next(iter(m)) == "team"
        assert "owner" not in m and "prompt" not in m
        assert all(f["from"].startswith("local:") for f in m["files"])


def test_45_scored_files():
    got = sorted(p.relative_to(SCORED).as_posix() for p in SCORED.glob("*/*.json"))
    assert got == sorted(f"{r}/{b}.json" for r in SCORED_ROLES for b in BUNDLES)
    assert len(got) == 45


@pytest.mark.parametrize("role", sorted(RESCORE))
def test_rescore_reproduces(role, tmp_path):
    b = RESCORE[role]
    src, label = SCORED_ROLES[role]
    committed = SCORED / role / f"{b}.json"
    assert json.loads(committed.read_text(encoding="utf-8"))["rater"] == label
    out = tmp_path / "scored.json"
    p = subprocess.run([sys.executable, str(SR / "scoring" / "score_items.py"), "--bundle", b, "--review",
                        str(src(b)), "--rater", label, "--out", str(out)], capture_output=True, text=True, cwd=ROOT)
    assert p.returncode == 0, p.stderr
    assert out.read_bytes() == committed.read_bytes()


def test_key_sha_pinned():
    sums = {}
    for ln in (SR / "key" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, name = ln.split(maxsplit=1)
        sums[name.lstrip("*")] = h
    pinned = [h for name, h in sums.items() if name.endswith("key.json")]
    assert pinned == [KEY_SHA]
    a = json.loads((MAIN / "analysis.json").read_text(encoding="utf-8"))
    assert a["key_sha256"] == KEY_SHA
    for p in SCORED.glob("*/*.json"):
        assert json.loads(p.read_text(encoding="utf-8"))["key_sha256"] == KEY_SHA, p
