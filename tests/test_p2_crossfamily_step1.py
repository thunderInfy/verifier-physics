"""Paper 2 cross-family reader, STEP 1: the dev pilot's output and manifest as recorded, the staging frozen after it,
the eval briefs and prompts fixed before the eval sessions, and the STEP 1 prereg entry that states all of this."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from conftest import prereg_index

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "crossfamily"))
import measures as M  # noqa: E402
import staging as S  # noqa: E402

PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T144559Z-p2-cross-family-reader-step1-pilot.md"
ENTRY_SHA256 = "547efb9bd4c7fd2ee3daf90b3943c5979552314e276b227ff12e28a0f7699faf"

PILOT = "benchmark/crossfamily/out/dev/readings.json"
PILOT_SHA256 = "a4314d18a0ba5b0575ba2e35e178cc08dfd9baedbeee9a9ab6c9faf32050ba4e"
PILOT_MANIFEST_SHA256 = "bb3a2e2828e0b7188783a43c934dc79c5239675737504f1168e8f430e754a759"

# The staging as frozen by the entry (each equal to its STEP 0 pin).
FROZEN = {
    "benchmark/READING_POLICY.md": "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0",
    "benchmark/reading_schema.py": "6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5",
    "benchmark/crossfamily/clean_room_prompt.md": "07c8103c4b0d921ca4cd302bc302348d021e399a438a7dbe95534048e489141c",
    "benchmark/crossfamily/staging.py": "7a53d0bbc0d5c6cde96af17b12241d420094b0bdee775cb864ecc2394bb396fe",
    "benchmark/crossfamily/reader_brief_dev.md": "2c7d70b3d975eb59ddb53f322c4276342d5d892aed56dc5bee6b971f7227c808",
    "benchmark/crossfamily/reader_brief_s1.md": "29d985edf132e03dc6b8e6c4b185634472ef30b0c45472959b4809f5f717b7c6",
    "benchmark/crossfamily/reader_brief_s2.md": "3291f53eff8e93f2421fdd348402c4dceb46bd188a5abe3a8f8c9860f40f5edc",
    "benchmark/later_readings/reader_brief_v3.md": "b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a",
    "benchmark/later_readings/reader_brief_v4.md": "849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6",
    "benchmark/later_readings/view_dev.jsonl": "fa924d5e3d78b4350146ff8bf2e2ed7eff3deede58b86a06a608aa213cf05985",
    "benchmark/later_readings/view_s1.jsonl": "4ff7361a5624b48a6d2e15651a7fa1be3887050ec53f8bcda3503154c5b12ee7",
    "benchmark/later_readings/view_s2.jsonl": "6de46df526a7d5cd2775700731b8f28553ff3ac44406b0c52d10d2a3acf1819f",
    "benchmark/later_readings/view_v3.jsonl": "87b2dc3347a79f11a8d16e13c6477236d866ba143b2de64984d6f59ff6507aeb",
    "benchmark/later_readings/view_v4.jsonl": "cf46be48b4776f97ce960b01cb6f7dda990634fb566e01de946fb73001b61dcd",
    "benchmark/policy_dev/stripped_all.jsonl": "d2769fd7dd204ddc55a99ae4df2abcb00483bedfcedd19bf0f241d6314c5c128",
}

# The brief each eval set's --task-file passes, and the prompt sha256 its manifest must show.
EVAL_BRIEFS = {
    "1": ("benchmark/crossfamily/reader_brief_s1.md", "29d985edf132e03dc6b8e6c4b185634472ef30b0c45472959b4809f5f717b7c6"),
    "2": ("benchmark/crossfamily/reader_brief_s2.md", "3291f53eff8e93f2421fdd348402c4dceb46bd188a5abe3a8f8c9860f40f5edc"),
    "3": ("benchmark/later_readings/reader_brief_v3.md", "b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a"),
    "4": ("benchmark/later_readings/reader_brief_v4.md", "849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6"),
}
EVAL_PROMPTS = {
    "1": "ec97a91e37e6e943c11ca5d2867d3f80646043d3c3638b664dc7bf3bcf4bd9b9",
    "2": "94ca1ee9207ec35bf63aa4f7968bf60ce460e5140e1fb6b21e6457379734f965",
    "3": "77b7a38ca60446e3d565368e113cb0c829d36968a65004f3248961e0bfec1f61",
    "4": "1c709c1285fcf1bbc3d9f08e9307f69e578315950edf8f182fd8d24a690c99ae",
}


def _text() -> str:
    return ENTRY.read_text(encoding="utf-8")


def test_entry_is_pinned_and_indexed():
    assert S.sha256_bytes(ENTRY.read_bytes()) == ENTRY_SHA256
    first = _text().split("\n", 1)[0]
    assert first.startswith("- 2026-12-11 STEP 1 ENTRY PAPER 2 CROSS-FAMILY READER, PILOT RESULT + STAGING FROZEN")
    assert "BEFORE any eval-set session" in first
    assert f"| `{ENTRY.name}` | {first} |" in prereg_index().render()
    assert "`20261211T125431Z-p2-cross-family-reader-step2-predictions.md`" in first
    assert "`20261211T110633Z-p2-cross-family-reader-step0.md`" in first


def test_pilot_files_and_manifest_fields():
    assert S.file_sha(PILOT) == PILOT_SHA256 and S.file_sha(PILOT + ".clean.json") == PILOT_MANIFEST_SHA256
    m = json.loads(S.read_text(PILOT + ".clean.json"))
    assert m["engine"] == "codex" and m["codex_model"] == "gpt-6.2-sol" == S.MODEL
    assert m["effort"] == "high" == S.EFFORT and m["codex_version"] == "codex-cli 0.177.0"
    assert m["session_ok"] is True and m["tool_calls"] == 22 and m["tool_calls_naming_outside_paths"] == 0
    assert m["output"] == "readings.json" and m["save_as"] == PILOT and m["output_sha256"] == PILOT_SHA256
    assert m["brief_sha256"] == S.file_sha(S.SETS["dev"]["brief"]) == FROZEN[S.SETS["dev"]["brief"]]
    assert m["prompt_sha256"] == S.sha256_text(S.prompt("dev")) == \
        "5ac0a5aa6586ebac4c321a58b948c0e0c7face8791bef937b9f0bc86f63a2cfd"
    assert [(f["path"], f["sha256"]) for f in m["files"]] == [("/work/" + p, FROZEN[p]) for p in S.files("dev")]
    assert M.manifest_errors("dev") == []
    text = _text()
    for v in (PILOT_SHA256, PILOT_MANIFEST_SHA256, m["prompt_sha256"], m["brief_sha256"], m["repo_main"],
              "codex-cli 0.177.0", "gpt-6.2-sol", "22 tool calls"):
        assert v in text, v


def test_pilot_mechanics_as_the_entry_states():
    o = M.load_output("dev")
    assert o["path"] == PILOT and not o["rerun"] and o["parse_error"] is None
    assert o["counts"] == {"valid": 138, "invalid": 0, "missing": 0}
    assert o["duplicate"] == [] and o["extra"] == [] and o["file_errors"] == []
    assert o["kept_not_measured"] == {"void": [], "limit": []}
    row = M.dev_pilot_row()
    assert row["label"] == "dev pilot, plumbing only; not a measure" and row["manifest_errors"] == []
    text = _text()
    assert "138 valid, 0 invalid, 0 missing, 0 duplicate, 0 extra" in text and M.DEV_LABEL in text


def test_staging_is_frozen_at_the_step0_pins():
    for rel, sha in FROZEN.items():
        assert S.file_sha(rel) == sha, rel
        assert {**S.PINS, **S.DERIVED_PINS}.get(rel, sha) == sha, rel
        assert f"`{rel}` {sha}" in _text(), rel
    assert S.errors() == []


def test_set_1_2_briefs_differ_from_the_dev_brief_only_in_the_view_path():
    dev, vdev = S.read_text(S.SETS["dev"]["brief"]), S.SETS["dev"]["view"]
    for s in ("1", "2"):
        b, v = S.read_text(S.SETS[s]["brief"]), S.SETS[s]["view"]
        assert dev.count(vdev) == 2 and b.count(v) == 2
        assert dev.replace(vdev, v) == b and b.replace(v, vdev) == dev


def test_eval_briefs_and_prompts_are_fixed_before_the_run():
    for s, (brief, sha) in EVAL_BRIEFS.items():
        assert S.SETS[s]["brief"] == brief and S.file_sha(brief) == sha
        assert f"`{brief}` {sha}" in _text()
        assert S.sha256_text(S.prompt(s)) == EVAL_PROMPTS[s] and EVAL_PROMPTS[s] in _text()
    # sets 3-4: the primary readers' own briefs and prompts, byte-identical (not derived from the dev brief)
    for s in ("3", "4"):
        m = json.loads(S.read_text(S.SETS[s]["manifest"]))
        assert m["brief_sha256"] == EVAL_BRIEFS[s][1] and m["prompt_sha256"] == EVAL_PROMPTS[s]
        assert S.read_text(EVAL_BRIEFS[s][0]) != S.read_text(S.SETS["dev"]["brief"])


def test_entry_states_the_rules_cost_and_code():
    text = _text()
    for s in ("NOT a mechanical failure", "does not spend the set's one re-run", "out/set<N>/limit/",
              "never used in a measure", "room for all four", "Nobody on the team read them for content",
              "NEW pilot and a new entry", "5-hour 4% / weekly 9% (read 13:11 UTC", "5-hour 11% / weekly 10% (read 14:15 UTC)",
              "coarse", "not an estimate", "`cost` table", "205bf25", "test_no_reader_output_yet",
              "test_out_holds_only_the_dev_pilot_until_the_eval_sessions"):
        assert s in text, s
    assert f"`benchmark/crossfamily/measures.py` {S.file_sha('benchmark/crossfamily/measures.py')}" in text
    assert f"`benchmark/crossfamily/staging.py` {S.file_sha('benchmark/crossfamily/staging.py')}" in text
