"""benchmark/artifact_harvest/extraction_agreement.py on small synthetic records with hand-computed answers."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("extraction_agreement",
                                              ROOT / "benchmark" / "artifact_harvest" / "extraction_agreement.py")
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)


def E(pos, text, line, file="f.jl"):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False}


def ART(aid, entries, lines, form="butcher", type_T=True, inactive=False, **kw):
    return {"artifact_id": aid, "form": form, "type_T": type_T, "step_code": False, "inactive": inactive,
            "name_in_code": None, "file": "f.jl", "lines": lines, "entries": entries, **kw}


def ARTS(rid, *arts):
    return {"id": rid, "outcome": "artifacts", "reason": None, "note": "", "artifacts": list(arts)}


def PASS(rid, reason):
    return {"id": rid, "outcome": "passover", "reason": reason, "note": "", "artifacts": []}


def REC(*regions, **extra):
    return {"repository": "o/r", "commit": "0" * 40, "regions": list(regions), **extra}


OOT, DUP = "out of type", "duplicate"
T6 = lambda aid: ART(aid, [E("b[1]", "1", 60)], [60, 60])  # noqa: E731
LS = lambda aid, inactive=False: ART(aid, [], [50, 52], form="low_storage", type_T=False,  # noqa: E731
                                     inactive=inactive)

ADJ = REC(
    ARTS("T0001", ART("T0001.1", [E("A[2][1]", "1/2", 10), E("b[1]", "0", 11), E("b[2]", "1", 11)], [10, 11])),
    PASS("T0002", OOT),
    ARTS("T0003", ART("T0003.1", [E("b[1]", "1", 30)], [30, 30], found_by_adjudicator=True)),
    PASS("T0004", DUP),
    ARTS("T0005", LS("T0005.1")),
    ARTS("T0006", T6("T0006.1")),
    matching=[{"artifact_id": "T0001.1", "P_id": "T0001.1", "Q_id": "T0001.1", "L_id": None},
              {"artifact_id": "T0003.1", "P_id": None, "Q_id": None, "L_id": None},
              {"artifact_id": "T0005.1", "P_id": "T0005.1", "Q_id": "T0005.1", "L_id": None},
              {"artifact_id": "T0006.1", "P_id": "T0006.1", "Q_id": "T0006.1", "L_id": None}],
    unmatched={"P": [], "Q": ["T0004.1"], "L": []},
)
# P: all of T0001 right plus an EXTRA entry c[2]; misses the artifact of T0003.
P = REC(
    ARTS("T0001", ART("T0001.1", [E("A[2][1]", "1/2", 10), E("b[1]", "0", 11), E("b[2]", "1", 11),
                                  E("c[2]", "1/2", 9)], [9, 11])),
    PASS("T0002", OOT), PASS("T0003", OOT), PASS("T0004", DUP),
    ARTS("T0005", LS("T0005.1")), ARTS("T0006", T6("T0006.1")),
)
# Q: A[2][1] with equal text on the WRONG line, b[1] MISSING; an UNMATCHED artifact in T0004; T0005 marked inactive.
Q = REC(
    ARTS("T0001", ART("T0001.1", [E("A[2][1]", "1/2", 12), E("b[2]", "1", 11)], [10, 12])),
    PASS("T0002", OOT), PASS("T0003", OOT),
    ARTS("T0004", ART("T0004.1", [E("b[1]", "1", 40)], [40, 40])),
    ARTS("T0005", LS("T0005.1", inactive=True)), ARTS("T0006", T6("T0006.1")),
)


def write_chunk(root: Path, name: str, adj=ADJ, p=P, q=Q, readj=None):
    d = root / name
    d.mkdir(parents=True)
    for fn, rec in (("adjudicated.json", adj), ("record_P.json", p), ("record_Q.json", q), ("readj.json", readj)):
        if rec is not None:
            (d / fn).write_text(json.dumps(rec))
    return d


def test_kappa_on_a_known_table():
    pairs = [("y", "y")] * 20 + [("y", "n")] * 5 + [("n", "y")] * 10 + [("n", "n")] * 15
    k = ea.kappa(pairs)
    assert k["table"] == {"n": {"n": 15, "y": 10}, "y": {"n": 5, "y": 20}}
    assert k["raw_agreement"] == pytest.approx(0.7)
    assert k["kappa"] == pytest.approx(0.4)  # p_e = (25*30 + 25*20) / 2500 = 0.5
    assert ea.kappa([("a", "a")] * 3)["kappa"] is None  # p_e = 1


def test_hand_computed_chunk(tmp_path):
    write_chunk(tmp_path, "o__r__c1of1")
    res = ea.analyse(tmp_path)
    e = res["pooled"]["entry"]
    c = e["counts"]
    # universe: 3 + 1 + 1 = 5 adjudicated type-T entries
    assert c["positions"] == 5
    assert (c["P_missing"], c["P_mismatch"], c["P_extra"]) == (1, 0, 1)
    assert (c["Q_missing"], c["Q_mismatch"], c["Q_extra"]) == (2, 1, 0)
    assert c["Q_text_equal_line_differs"] == 1 and c["pq_text_equal_line_differs"] == 1
    assert e["P_error_rate"] == pytest.approx(1 / 5) and e["Q_error_rate"] == pytest.approx(3 / 5)
    assert c["pq_agree"] == 2 and c["pq_both_missing"] == 1  # b[2] of T0001 and T0006; T0003 both missing
    assert e["pq_raw_agreement"] == pytest.approx(2 / 5)

    a = res["pooled"]["artifact"]
    ac = a["counts"]
    assert ac["all"] == {"artifacts": 4, "pq_agree": 1, "P_wrong": 2, "Q_wrong": 3}
    assert ac["type_T"] == {"artifacts": 3, "pq_agree": 1, "P_wrong": 2, "Q_wrong": 2}
    assert ac["found_only_by_adjudicator"] == 1 and ac["found_by_adjudicator_flag"] == 1
    assert (ac["P_extra_artifacts"], ac["Q_extra_artifacts"]) == (0, 1)
    assert a["all_P_error_rate"] == pytest.approx(0.5) and a["all_Q_error_rate"] == pytest.approx(0.75)

    r = res["pooled"]["region"]
    pq = r["P_vs_Q"]
    assert pq["n"] == 6 and pq["raw_agreement"] == pytest.approx(5 / 6)
    # P margins: artifacts 3, out of type 2, duplicate 1; Q: artifacts 4, out of type 2; p_e = 16/36
    assert pq["kappa"] == pytest.approx(0.7)
    assert pq["table"]["duplicate"]["artifacts"] == 1
    assert r["P_vs_adjudicated"]["raw_agreement"] == pytest.approx(5 / 6)  # T0003
    assert r["Q_vs_adjudicated"]["raw_agreement"] == pytest.approx(4 / 6)  # T0003, T0004
    assert res["readj"] is None
    assert "| entry (adjudicated type-T entries) | 5 | 0.400 |" in ea.markdown(res)


def test_readj_row(tmp_path):
    readj = REC(
        ARTS("T0001", ART("R1", [E("A[2][1]", "1/2", 10), E("b[1]", "0", 11), E("b[2]", "1", 11)], [10, 11])),
        PASS("T0002", OOT),
        ARTS("T0003", ART("R3", [E("b[1]", "1", 31)], [30, 31])),  # overlaps T0003.1; entry on the wrong line
        PASS("T0004", DUP),
        PASS("T0005", OOT),  # misses the low-storage artifact
        ARTS("T0006", T6("R6"), ART("R7", [], [70, 70])),  # R7 overlaps nothing: extra
    )
    write_chunk(tmp_path, "o__r__c1of1", readj=readj)
    write_chunk(tmp_path, "o__r2__c1of1")
    res = ea.analyse(tmp_path)
    assert res["readj_chunks"] == ["o__r__c1of1"]
    q = res["readj"]
    assert q["entry"]["counts"]["positions"] == 5
    assert q["entry"]["counts"]["R_mismatch"] == 1 and q["entry"]["counts"]["R_missing"] == 0
    assert q["entry"]["R_error_rate"] == pytest.approx(1 / 5)
    assert q["artifact"]["counts"]["all"] == {"artifacts": 4, "R_wrong": 2}  # T0003 (line), T0005 (missing)
    assert q["artifact"]["counts"]["R_extra_artifacts"] == 1
    rr = q["region"]["R_vs_adjudicated"]
    assert rr["raw_agreement"] == pytest.approx(5 / 6)
    assert "P_vs_Q" not in q["region"]
    assert res["pooled"]["entry"]["counts"]["positions"] == 10  # two chunks pooled


def test_mechanical_matching_prefers_identical_lines():
    adj = {"a": {"file": "f", "lines": [1, 10]}, "b": {"file": "f", "lines": [5, 6]}}
    x = {"x": {"file": "f", "lines": [5, 6]}, "y": {"file": "f", "lines": [1, 9]}, "z": {"file": "g", "lines": [1, 9]}}
    assert ea.mechanical_matching(adj, x) == {"a": "y", "b": "x"}


def _with(rec, **kw):
    out = json.loads(json.dumps(rec))
    out.update(kw)
    return out


@pytest.mark.parametrize("adj, msg", [
    (_with(ADJ, unmatched={"P": [], "Q": [], "L": []}), "not placed ['T0004.1']"),
    (_with(ADJ, unmatched={"P": ["T9999.1"], "Q": ["T0004.1"], "L": []}), "unknown ['T9999.1']"),
    (_with(ADJ, unmatched={"P": ["T0001.1"], "Q": ["T0004.1"], "L": []}), "placed twice ['T0001.1']"),
    (_with(ADJ, matching=ADJ["matching"][:-1]), "missing ['T0006.1']"),
])
def test_refuses_an_inconsistent_matching(tmp_path, adj, msg):
    write_chunk(tmp_path, "o__r__c1of1", adj=adj)
    with pytest.raises(ea.RecordError, match=msg.replace("[", r"\[").replace("]", r"\]")):
        ea.analyse(tmp_path)


def test_refuses_a_region_the_adjudicator_lacks(tmp_path):
    p = _with(P, regions=P["regions"] + [PASS("T0099", OOT)])
    write_chunk(tmp_path, "o__r__c1of1", p=p)
    with pytest.raises(ea.RecordError, match="T0099"):
        ea.analyse(tmp_path)
    assert ea.main([str(tmp_path)]) == 2


def test_cli_writes_json_and_md(tmp_path):
    write_chunk(tmp_path / "in", "o__r__c1of1")
    assert ea.main([str(tmp_path / "in"), "--json", str(tmp_path / "a.json"), "--md", str(tmp_path / "a.md")]) == 0
    assert json.loads((tmp_path / "a.json").read_text())["chunks"] == ["o__r__c1of1"]
    assert (tmp_path / "a.md").read_text().startswith("# Extraction agreement (1 chunks)")
