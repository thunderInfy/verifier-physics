"""benchmark/artifact_harvest/run_round2_text.py end to end on a synthetic repository (a throwaway git repo in
tmp_path holding the pyGIMLi-shaped step code of tests/test_loader_v2.py) and synthetic round-1 rows. No harvested
record is read."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_round2_text as RUN                             # noqa: E402
from test_loader_v2 import SSP3, ssp3, ssprk3_step        # noqa: E402

CHUNK = "syn__repo__c1of1"


def _git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c",
                           "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True, check=True)


def _setup(tmp_path, src=SSP3, time_args=("t", "t", "t", "t"), make=None):
    made = None
    if make is not None:
        files, made = make()
        src = files["m.py"]
    repo = tmp_path / "clones" / "syn__repo"
    repo.mkdir(parents=True)
    _git(repo, "init", "-q")
    (repo / "m.py").write_text(src)
    _git(repo, "add", "m.py")
    _git(repo, "commit", "-q", "-m", "x")
    sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    art = made if made is not None else ssp3(time_args=time_args, src=src)[1]
    art["artifact_id"] = "T1.1"
    other = {"artifact_id": "T2.1", "form": "low_storage", "type_T": False, "step_code": False, "inactive": False,
             "name_in_code": None, "file": "m.py", "lines": [5, 5], "stages": 1, "embedded_pair": False,
             "entries": [], "implicit_zeros": None, "attached_text": [], "remarks": "", "found_by_adjudicator": False,
             "ambiguous": False, "doc_code_mismatch": None}
    rec = {"repository": "syn/repo", "commit": sha,
           "regions": [{"id": "T1", "outcome": "artifacts", "reason": None, "note": None, "artifacts": [art]},
                       {"id": "T2", "outcome": "artifacts", "reason": None, "note": None, "artifacts": [other]}]}
    ex = copy.deepcopy(rec)
    adj = {**copy.deepcopy(rec), "matching": [{"artifact_id": "T1.1", "P_id": "T1.1", "Q_id": "T1.1", "L_id": None},
                                              {"artifact_id": "T2.1", "P_id": "T2.1", "Q_id": None, "L_id": None}],
           "unmatched": {"P": [], "Q": [], "L": []}, "passover_notes": [{"region_id": "T2", "note": "n"}]}
    q = copy.deepcopy(ex)
    q["regions"][1]["artifacts"] = []
    q["regions"][0]["artifacts"][0]["entries"][2]["divisor"] = None      # Q misses one divisor
    d = tmp_path / "records" / CHUNK
    d.mkdir(parents=True)
    (d / "adjudicated.json").write_text(json.dumps(adj))
    (d / "e1.json").write_text(json.dumps(ex))
    (d / "e2.json").write_text(json.dumps(q))
    (d / "readj.json").write_text(json.dumps(ex))
    r1 = tmp_path / "round1"
    r1.mkdir()
    rows = [{"chunk": CHUNK, "artifact_id": "T1.1", "repository": "syn/repo", "file": "m.py", "lines": [2, 4],
             "row": "incomplete", "cause": "G8 incomplete"},
            {"chunk": CHUNK, "artifact_id": "T2.1", "repository": "syn/repo", "file": "m.py", "lines": [5, 5],
             "row": "not_type_T", "cause": None}]
    (r1 / "loader_S6.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return tmp_path


def _run(tmp, *extra):
    return RUN.main(["--records", str(tmp / "records"), "--clones", str(tmp / "clones"), "--round1",
                     str(tmp / "round1"), "--out", str(tmp / "out"), *extra])


def test_runner_end_to_end(tmp_path):
    tmp = _setup(tmp_path)
    # e1 is labelled by the seed: find a seed format under which e1 is P, so the matching (P holds T2.1) holds
    seed = next(f"s{i}:{{chunk}}" for i in range(100)
                if RUN.random.Random(f"s{i}:{CHUNK}").choice(["P", "Q"]) == "P")
    assert _run(tmp, "--any-chunks", "--pq-seed", seed) == 0
    out = tmp / "out"
    summary = json.loads((out / "summary.json").read_text())
    assert summary["typed_route_a"] == 1 and summary["round1_type_T"] == 1 and summary["typed_round1"] == 0
    assert summary["unmatched_v2_type_T"] == [] and summary["unmatched_v2_not_type_T"] == 1
    md = (out / "report.md").read_text()
    assert "Text route (a): 1 of 1 typed" in md and "not evaluated here" in md
    (v,) = [json.loads(x) for x in (out / "verdicts.jsonl").read_text().splitlines()]
    assert v["orders"]["3"]["autonomous"]["label"] == "VERIFIED"
    assert v["orders"]["3"]["nonautonomous"]["label"] == "NOT-CERTIFIED"
    assert [r["label"] for r in v["stage_times"]] == ["CONSISTENT", "INCONSISTENT", "INCONSISTENT"]
    assert v["certified_order"] == {"autonomous": 3, "nonautonomous": 0}
    # candidates: NOT-CERTIFIED with rows 2, 3 at p = 1, 2, 3 (autonomous certified there); p = 4, 5 apart
    cand = md.split("## CANDIDATE defects")[1].split("Other negative verdicts")[0]
    assert cand.count("| non-autonomous | NOT-CERTIFIED |") == 3 and "m.py:2-4" in cand
    assert summary["candidates"] == 3
    # agreement: the pinned script ran; the v2 field comparison saw Q's missing divisor
    assert (out / "agreement.json").exists()
    assert "v2 field agreement" in md
    lines = [x for x in md.splitlines() if x.startswith("| Q | divisor |")]
    assert lines and lines[0].split("|")[5].strip() == "1"       # set on one side only: 1


def test_runner_with_a_claim_lists_autonomous_refutations(tmp_path):
    tmp = _setup(tmp_path)
    claims = tmp / "claims.json"
    claims.write_text(json.dumps({f"{CHUNK}:T1.1": 4}))
    assert _run(tmp, "--any-chunks", "--claims", str(claims)) == 0
    md = (tmp / "out" / "report.md").read_text()
    cand = md.split("## CANDIDATE defects")[1].split("Other negative verdicts")[0]
    assert "| 4 | autonomous | REFUTED |" in cand
    assert "agreement skipped" in md or "Not computed" in md   # no --pq-seed and no record_P/Q files


def test_runner_refuses_other_chunk_sets_and_missing_commits(tmp_path, capsys):
    tmp = _setup(tmp_path)
    assert _run(tmp) == 2                                   # not the 13 round-1 chunks with artifacts
    assert "refusing to start" in capsys.readouterr().err
    rec = json.loads((tmp / "records" / CHUNK / "adjudicated.json").read_text())
    rec["commit"] = "0" * 40
    (tmp / "records" / CHUNK / "adjudicated.json").write_text(json.dumps(rec))
    assert _run(tmp, "--any-chunks") == 2
    assert not (tmp / "out").exists()


def test_expected_chunk_set_is_the_13():
    assert len(RUN.round1_chunks_with_artifacts(ROOT / "benchmark" / "artifact_harvest" / "extracted")) == 13


def test_runner_rules_both_writes_primary_and_secondary_side_by_side(tmp_path):
    """SSPRK3 step code with no zero term written: refused by the blind loader (G8), typed under r56 by R5."""
    tmp = _setup(tmp_path, make=ssprk3_step)
    assert _run(tmp, "--any-chunks", "--rules", "both") == 0
    out = tmp / "out"
    blind = json.loads((out / "summary.json").read_text())
    assert blind["rules"] == "blind" and blind["typed_route_a"] == 0
    assert (out / "loader_v2.jsonl").exists() and (out / "r56" / "loader_v2_r56.jsonl").exists()
    s56 = json.loads((out / "r56" / "summary.json").read_text())
    assert s56["rules"] == "r56" and s56["typed_route_a"] == 1
    rep56 = (out / "r56" / "report.md").read_text()
    assert "SECONDARY" in rep56 and "designed after seeing round-2" in rep56
    cmp = json.loads((out / "rules_compare.json").read_text())
    assert cmp["primary"]["typed"] == 0 and cmp["secondary"]["typed"] == 1
    (d,) = cmp["delta"]
    assert d["round1_artifact"] == f"{CHUNK}:T1.1" and d["typed_under"] == "r56 only"
    assert (d["blind_row"], d["blind_cause"], d["r56_row"]) == ("incomplete", "G8 incomplete", "typed")
    assert d["rules"] == ["R5 (4 absent_zero: beta[2][0], beta[3][0], alpha[3][1], beta[3][1])"]
    md = (out / "rules_compare.md").read_text()
    assert "| PRIMARY |" in md and "| SECONDARY |" in md and "not evaluated here" in md
    (v,) = [json.loads(x) for x in (out / "r56" / "verdicts.jsonl").read_text().splitlines()]
    assert v["certified_order"] == {"autonomous": 3, "nonautonomous": 3}


def test_runner_rules_r56_alone(tmp_path):
    tmp = _setup(tmp_path, make=ssprk3_step)
    assert _run(tmp, "--any-chunks", "--rules", "r56") == 0
    out = tmp / "out"
    assert (out / "loader_v2_r56.jsonl").exists() and not (out / "loader_v2.jsonl").exists()
    assert json.loads((out / "summary.json").read_text())["typed_route_a"] == 1
