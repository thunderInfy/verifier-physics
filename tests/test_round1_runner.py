"""benchmark/artifact_harvest/run_round1.py end to end on three synthetic typed records (an exact point, a decimal box,
a Shu-Osher table) in a temporary git repository: both checkers, blinding, resumability, the stop rule, the refusal
on a missing commit, and the report. No network; the second method runs as a subprocess, as in the real run."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))

import run_round1 as RR                                   # noqa: E402

FILES = {
    "exact.py": "A = [[0, 0],\n     [1/2, 0]]\nb = [0, 1]\n",
    "box.py": "A = [[0.0, 0.0],\n     [0.6666666666666667, 0.0]]\nb = [0.25, 0.75]\n",
    "so.py": "alpha = [[1], [3/4, 1/4], [1/3, 0, 2/3]]\nbeta = [[1], [0, 1/4], [0, 0, 2/3]]\n",
}


def _e(pos, text, file, line):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False}


def _a(aid, file, lines, form, stages, entries):
    return {"artifact_id": aid, "form": form, "type_T": True, "step_code": False, "inactive": False,
            "name_in_code": None, "file": file, "lines": lines, "stages": stages, "embedded_pair": False,
            "entries": entries, "implicit_zeros": None, "attached_text": [], "remarks": "",
            "found_by_adjudicator": False, "ambiguous": False, "note": "", "doc_code_mismatch": None}


def _butcher(aid, f, zeros, a21, b):
    return _a(aid, f, [1, 3], "butcher", 2,
              [_e("A[1][1]", zeros, f, 1), _e("A[1][2]", zeros, f, 1), _e("A[2][1]", a21, f, 2),
               _e("A[2][2]", zeros, f, 2), _e("b[1]", b[0], f, 3), _e("b[2]", b[1], f, 3)])


def _so():
    al = {(1, 0): "1", (2, 0): "3/4", (2, 1): "1/4", (3, 0): "1/3", (3, 1): "0", (3, 2): "2/3"}
    be = {(1, 0): "1", (2, 0): "0", (2, 1): "1/4", (3, 0): "0", (3, 1): "0", (3, 2): "2/3"}
    ents = [_e(f"alpha[{i}][{k}]", t, "so.py", 1) for (i, k), t in al.items()]
    ents += [_e(f"beta[{i}][{k}]", t, "so.py", 2) for (i, k), t in be.items()]
    return _a("T0003.1", "so.py", [1, 2], "shu_osher", 3, ents)


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                           "-c", "core.hooksPath=/dev/null", *args], check=True, capture_output=True, text=True)


@pytest.fixture(scope="module")
def setup(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("round1")
    repo = tmp / "clones" / "syn__repo"
    repo.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    for name, text in FILES.items():
        (repo / name).write_text(text)
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "synthetic")
    sha = _git(repo, "rev-parse", "HEAD").stdout.strip()
    rec = {"repository": "syn/repo", "commit": sha, "regions": [
        {"id": "T0001", "outcome": "artifacts", "reason": None, "note": "",
         "artifacts": [_butcher("T0001.1", "exact.py", "0", "1/2", ["0", "1"])]},
        {"id": "T0002", "outcome": "artifacts", "reason": None, "note": "",
         "artifacts": [_butcher("T0002.1", "box.py", "0.0", "0.6666666666666667", ["0.25", "0.75"])]},
        {"id": "T0003", "outcome": "artifacts", "reason": None, "note": "", "artifacts": [_so()]},
        {"id": "T0004", "outcome": "passover", "reason": "out of type", "note": "", "artifacts": []}]}
    records = tmp / "records" / "syn__repo__c1of1"
    records.mkdir(parents=True)
    (records / "adjudicated.json").write_text(json.dumps(rec))
    out = tmp / "out"
    args = ["run", "--records", str(tmp / "records"), "--clones", str(tmp / "clones"), "--out", str(out),
            "--jobs", "1"]
    code = RR.main(args)
    return {"tmp": tmp, "out": out, "args": args, "code": code, "sha": sha, "rec": rec}


def _results(out):
    return [json.loads(x) for x in (out / "results_S6.jsonl").read_text().splitlines() if x.strip()]


def test_runs_end_to_end(setup):
    assert setup["code"] == 0
    loaded = [json.loads(x) for x in (setup["out"] / "loader_S6.jsonl").read_text().splitlines()]
    assert [a["row"] for a in loaded] == ["typed"] * 3, [a["guards"] for a in loaded]
    res = _results(setup["out"])
    assert len(res) == 3
    idmap = json.loads((setup["out"] / "id_map.json").read_text())
    by = {idmap[r["id"]]["artifact"]: r for r in res}
    v = lambda r, p, who: r["orders"][str(p)][who]["verdict"]          # noqa: E731
    ex, bx, so = by["T0001.1"], by["T0002.1"], by["T0003.1"]
    for r, k in ((ex, 2), (bx, 2), (so, 3)):
        for p in RR.ORDERS:
            want = "VERIFIED" if p <= k else "REFUTED"
            assert v(r, p, "ours") == want and v(r, p, "second") == want, (p, r["orders"][str(p)])
    assert ex["orders"]["2"]["label"] == "VERIFIED (exact as written)"
    assert bx["orders"]["2"]["label"].startswith("VERIFIED: a method in the box has order 2")
    assert bx["typed"]["A"][1][0] == "0.6666666666666667" and bx["max_half_width"] != "0"
    # SSP: exact inputs compared with the second method; box -> KERNEL-REACH
    assert so["ssp"]["ours"]["C"] == "1/1" and so["ssp"]["second"]["verdict"] == "VERIFIED"
    assert ex["ssp"]["second"]["verdict"] in ("VERIFIED", "REFUTED") and ex["ssp"]["row"] == "decided"
    assert bx["ssp"]["row"] == "KERNEL-REACH"
    assert ex["tags"]["seen"] is True and so["tags"]["seen"] is True
    assert all(r["stop"] is None for r in res)


def test_blinding(setup):
    res = _results(setup["out"])
    idmap = json.loads((setup["out"] / "id_map.json").read_text())
    text = (setup["out"] / "results_S6.jsonl").read_text()
    for oid, m in idmap.items():
        assert oid == RR.opaque(m["item"]) and len(oid) == 16
        assert m["artifact"] not in text
    order = [r["id"] for r in res]
    ids = sorted(idmap)
    import random
    random.Random(RR.ORDER_SEED).shuffle(ids)
    assert order == ids


def test_resumable(setup):
    before = (setup["out"] / "results_S6.jsonl").read_text()
    assert RR.main(setup["args"]) == 0
    assert (setup["out"] / "results_S6.jsonl").read_text() == before


def test_missing_commit_refuses_to_start(setup, tmp_path):
    rec = dict(setup["rec"], commit="0" * 40)
    (tmp_path / "records").mkdir()
    (tmp_path / "records" / "c.json").write_text(json.dumps(rec))
    code = RR.main(["run", "--records", str(tmp_path / "records"), "--clones", str(setup["tmp"] / "clones"),
                    "--out", str(tmp_path / "out"), "--jobs", "1"])
    assert code == 2 and not (tmp_path / "out" / "loader_S6.jsonl").exists()


def test_jobs_capped_at_two(setup, tmp_path):
    a = list(setup["args"])
    a[a.index("--out") + 1] = str(tmp_path / "o")
    a[a.index("--jobs") + 1] = "3"
    assert RR.main(a) == 2


def test_stop_rule_on_disagreement(setup, tmp_path, monkeypatch):
    real = RR.RUN.run_second

    def flipped(form, raw, prop):
        res, full = real(form, raw, prop)
        if "order" in prop and res["verdict"] == "VERIFIED":
            res = dict(res, verdict="REFUTED")
        return res, full
    monkeypatch.setattr(RR.RUN, "run_second", flipped)
    a = list(setup["args"])
    a[a.index("--out") + 1] = str(tmp_path / "o")
    assert RR.main(a) == 3
    stop = json.loads((tmp_path / "o" / "STOP_S6.json").read_text())
    assert "DISAGREEMENT: ours VERIFIED, second REFUTED" in stop["why"]
    assert len(_results(tmp_path / "o")) == 1           # the stopping item's line is written, nothing after it


def test_report(setup):
    text = RR.report(setup["out"], 6)
    assert (setup["out"] / "report_S6.md").read_text() == text
    for heading in ("Loader rows by repository", "T in tables vs T in step code", "active vs inactive",
                    "refused by it ALONE", "G11 literal coverage", "hits (ii) LHS subscripts",
                    RR.INTEGER_QUOTIENT_HEADING, "G12", "T in tables, active: 3 items",
                    "TIMEOUT, KERNEL-REACH, UNKNOWN"):
        assert heading in text, heading
    assert "| typed | 3 | 3 |" in text
    out = ROOT / "tests" / "fixtures" / "round1_loader" / "synthetic_report_S6.md"
    # the committed copy of this report (tests/fixtures): same tables (wall seconds are not in the report)
    assert out.read_text() == text


def test_stop_rule_on_ssp_disagreement(setup, tmp_path, monkeypatch):
    real = RR.RUN.run_second

    def flipped(form, raw, prop):
        res, full = real(form, raw, prop)
        if "ssp_coefficient" in prop:
            res = dict(res, verdict="REFUTED")
        return res, full
    monkeypatch.setattr(RR.RUN, "run_second", flipped)
    a = list(setup["args"])
    a[a.index("--out") + 1] = str(tmp_path / "o")
    assert RR.main(a) == 3
    assert "SSP coefficient: DISAGREEMENT" in json.loads((tmp_path / "o" / "STOP_S6.json").read_text())["why"]


def test_zero_boxes(tmp_path):
    item = {"id": "Z.1", "form": "butcher", "stages": 3, "known_order": None, "variant": "original",
            "raw": {"A": [["0", "0", "0"], ["1/3", "0", "0"], ["0.000000", "2/3", "0"]],
                    "b": ["1/4", "0.000000", "3/4"]}}
    oid = RR.opaque(item["id"])
    _, rec, why = RR.run_one((oid, item, {"step_code": False, "inactive": False}, 6))
    assert why is None and rec["orders"]["3"]["ours"]["verdict"] == "VERIFIED"
    (tmp_path / "results_S6.jsonl").write_text(json.dumps(rec) + "\n")
    zb = RR.zero_boxes([(oid, item, {})], 6, tmp_path)
    assert zb["items_with_any"] == 1 and zb["entries_boxed"] == 2
    assert set(zb["runs"][oid]["orders"]) == {1, 2, 3, 4, 5}
    assert json.loads((tmp_path / "zero_boxes_S6.json").read_text())["entries_boxed"] == 2
