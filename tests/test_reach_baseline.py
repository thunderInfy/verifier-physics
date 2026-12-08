"""Round 6 reach baseline (benchmark/claims_r6/reach_baseline.py): regenerating from the committed round 5 records
gives the committed files byte for byte, the .md pins the JSON's sha256, and the replay partitions the 23 claims."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R6 = ROOT / "benchmark" / "claims_r6"
spec = importlib.util.spec_from_file_location("reach_baseline", R6 / "reach_baseline.py")
RB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RB)


def test_regenerates_byte_identical(tmp_path):
    RB.write(str(tmp_path))
    for name in ("REACH_BASELINE.json", "REACH_BASELINE.md"):
        assert (tmp_path / name).read_bytes() == (R6 / name).read_bytes(), name


def test_md_pins_json_sha256():
    sha = hashlib.sha256((R6 / "REACH_BASELINE.json").read_bytes()).hexdigest()
    assert f"sha256 of `REACH_BASELINE.json` = `{sha}`" in (R6 / "REACH_BASELINE.md").read_text()


def test_counts_partition_the_23():
    doc = json.loads((R6 / "REACH_BASELINE.json").read_text())
    rows, h = doc["claims"], doc["headline"]
    ids = [r["claim"] for r in rows]
    assert len(ids) == len(set(ids)) == h["in_domain_claims"] == 23
    states = {RB.WOULD_REACH: set(), RB.REMOVED: set(), RB.NOT_REACHED: set()}
    for r in rows:
        states[r["replay"]].add(r["claim"])
    assert set().union(*states.values()) == set(ids)
    assert sum(len(s) for s in states.values()) == 23
    assert len(states[RB.WOULD_REACH]) == h["would_be_reached"]["claims"]
    assert len(states[RB.REMOVED]) == h["removed_by_precheck"]["claims"]
    assert len(states[RB.NOT_REACHED]) == h["still_not_reached"]["claims"]
    assert sum(v["claims"] for v in h["still_not_reached"]["by_cause"].values()) == h["still_not_reached"]["claims"]
    # every claim reached in round 5 is reached in the replay, and the round 5 figure is the recorded 7
    r5 = {r["claim"] for r in rows if r["r5"]["reached"]}
    assert len(r5) == h["reached_r5"]["claims"] == 7 and r5 <= states[RB.WOULD_REACH]
    assert doc["report_crosscheck"]["agree"]
    v = doc["variant_step_site_only"]["headline"]
    assert v["would_be_reached"]["claims"] + v["removed_by_precheck"]["claims"] + v["still_not_reached"]["claims"] == 23
