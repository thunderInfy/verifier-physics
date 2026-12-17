"""The committed B0 floor run on the 9 main bundles (research/next-paper/seeded-referee/b0/runs/main/).

Re-reads PROVENANCE.json and checks it against the committed files: each output's sha256, b0.py's sha256 (B0_SHA in
b0/README.md), the pinned REFS.SHA256SUMS sha, the two runs' agreement and the bundle ids (exactly the 9 main ones,
no pilot bundle). B0 is not re-run here (b0/run_main.py does that), and no unit content of an output is read.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B0 = ROOT / "research" / "next-paper" / "seeded-referee" / "b0"
RUN = B0 / "runs" / "main"
PROV = RUN / "PROVENANCE.json"

MAIN = {"r496990", "r681579", "r305801", "r602703", "r827362", "r326891", "r337196", "r976563", "r394155"}
PILOT = {"r523051", "r727260"}
REFS_SUMS_SHA = "d84e6660373227955af2f66f0c752d1e35928d42dc21005e10e6f9fb85f938ee"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prov() -> dict:
    return json.loads(PROV.read_text(encoding="utf-8"))


def test_bundles_are_exactly_the_main_ones():
    p = prov()
    assert set(p["bundles"]) == MAIN
    assert {f.name for f in RUN.iterdir()} == {f"{b}.json" for b in MAIN} | {"PROVENANCE.json"}
    assert not PILOT & set(p["bundles"])


def test_output_shas():
    for bid, b in prov()["bundles"].items():
        assert b["output"] == f"{bid}.json"
        assert sha(RUN / b["output"]) == b["output_sha256"] == b["run1_sha256"]


def test_two_runs_byte_identical():
    p = prov()
    assert p["determinism"] == "two runs byte-identical"
    assert all(b["run1_sha256"] == b["run2_sha256"] for b in p["bundles"].values())


def test_b0_sha():
    m = re.search(r"^B0_SHA = `([0-9a-f]{64})`", (B0 / "README.md").read_text(encoding="utf-8"), re.M)
    assert m and sha(B0 / "b0.py") == m[1] == prov()["b0_sha256"]


def test_pins_and_structural_count():
    p = prov()
    assert p["refs_sha256sums_sha256"] == REFS_SUMS_SHA
    assert re.fullmatch(r"[0-9a-f]{40}", p["commit"])
    assert p["one_sided_side_definition_units"] == 0
    assert p["side_definition_files"] == {"reference": 0, "statement": 0}
    for b in p["bundles"].values():
        assert re.fullmatch(r"[0-9a-f]{64}", b["staged_digest"]) and re.fullmatch(r"[0-9a-f]{64}", b["ref_digest"])
