"""benchmark/artifact_harvest/agreement_round2_excl.py on small synthetic records with hand-computed answers."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
spec = importlib.util.spec_from_file_location("agreement_round2_excl", HARVEST / "agreement_round2_excl.py")
ax = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ax)


def E(pos, text, line):
    return {"pos": pos, "text": text, "file": "f.f90", "line": line, "via_name": None, "computed": False,
            "outside": False}


def ART(aid, entries, lines, type_T=True):
    return {"artifact_id": aid, "form": "butcher", "type_T": type_T, "step_code": False, "inactive": False,
            "name_in_code": None, "file": "f.f90", "lines": lines, "entries": entries}


def REC(*arts, **extra):
    return {"repository": "o/r", "commit": "0" * 40,
            "regions": [{"id": "T0001", "outcome": "artifacts", "reason": None, "note": "", "artifacts": list(arts)}],
            **extra}


A1_ENTRIES = [E("A[2][1]", "1/2", 10), E("b[1]", "0", 11), E("b[1]", "0", 12), E("b[2]", "1", 12)]
A1 = ART("T0001.1", A1_ENTRIES, [10, 12])                                  # repeated b[1]: EXCLUDED
A2 = ART("T0001.2", [E("b[1]", "1/2", 20), E("b[2]", "1/2", 21)], [20, 21])
A3 = ART("T0001.3", [E("x", "1", 30), E("x", "1", 30)], [30, 30], type_T=False)  # repeated, but not type T
ROW = lambda aid: {"artifact_id": aid, "P_id": aid, "Q_id": aid, "L_id": aid}  # noqa: E731


def write_chunk(d: Path, name: str, adj, p, q, l, readj=None):
    c = d / name
    c.mkdir(parents=True)
    for fn, rec in (("adjudicated", adj), ("record_P", p), ("record_Q", q), ("record_L", l), ("readj", readj)):
        if rec is not None:
            (c / f"{fn}.json").write_text(json.dumps(rec))


@pytest.fixture
def staged(tmp_path):
    src = tmp_path / "agree_input"
    adj = REC(A1, A2, A3, matching=[ROW("T0001.1"), ROW("T0001.2"), ROW("T0001.3")],
              unmatched={"P": [], "Q": [], "L": []})
    a1_short = ART("T0001.1", A1_ENTRIES[:2], [10, 12])
    q_a2 = ART("T0001.2", [E("b[1]", "1/2", 20), E("b[2]", "1", 21)], [20, 21])     # mismatch at b[2]
    r_a2 = ART("T0001.2", [E("b[1]", "1/2", 20)], [20, 21])                          # missing b[2]
    write_chunk(src, "o__r__c1of2", adj, REC(a1_short, A2, A3), REC(a1_short, q_a2, A3), REC(a1_short, A2, A3),
                REC(ART("T9.1", A1_ENTRIES, [10, 12]), r_a2, A3))
    # a second chunk with nothing repeated, copied untouched
    a5 = ART("T0005.1", [E("b[1]", "1", 50)], [50, 50])
    adj2 = REC(a5, matching=[ROW("T0005.1")], unmatched={"P": [], "Q": [], "L": []})
    write_chunk(src, "o__r__c2of2", adj2, REC(a5), REC(a5), REC(a5))
    return src


def test_find_excluded_only_type_T_with_repeated_pos(staged):
    ex = ax.find_excluded(staged)
    assert [(x["chunk"], x["artifact_id"]) for x in ex] == [("o__r__c1of2", "T0001.1")]
    assert ex[0]["repeated_positions"] == {"b[1]": 2}
    assert (ex[0]["entries"], ex[0]["distinct_positions"], ex[0]["readj_chunk"]) == (4, 3, True)


def test_build_excl_removes_matched_artifacts_and_row(staged, tmp_path):
    dst = tmp_path / "agree_excl"
    removed = ax.build_excl(staged, dst, ax.find_excluded(staged))
    assert {(r["record"], r["removed_id"]) for r in removed} == {("P", "T0001.1"), ("Q", "T0001.1"),
                                                                  ("L", "T0001.1"), ("R", "T9.1")}
    c = dst / "o__r__c1of2"
    ids = lambda f: set(ax.EA.artifacts(json.loads((c / f).read_text()), "x"))  # noqa: E731
    assert ids("adjudicated.json") == {"T0001.2", "T0001.3"}
    for f in ("record_P.json", "record_Q.json", "record_L.json"):
        assert ids(f) == {"T0001.2", "T0001.3"}
    assert ids("readj.json") == {"T0001.2", "T0001.3"}
    adj = json.loads((c / "adjudicated.json").read_text())
    assert [m["artifact_id"] for m in adj["matching"]] == ["T0001.2", "T0001.3"]
    for f in ("adjudicated.json", "record_P.json"):
        assert (dst / "o__r__c2of2" / f).read_bytes() == (staged / "o__r__c2of2" / f).read_bytes()
    # the strict pinned script refuses the original and accepts the copy
    with pytest.raises(ax.EA.RecordError):
        ax.EA.analyse(staged)
    ax.EA.analyse(dst)


def test_refuses_when_mechanical_match_differs_from_matching_row(staged, tmp_path):
    c = staged / "o__r__c1of2"
    adj = json.loads((c / "adjudicated.json").read_text())
    adj["matching"][0]["P_id"], adj["matching"][1]["P_id"] = "T0001.2", "T0001.1"
    (c / "adjudicated.json").write_text(json.dumps(adj))
    with pytest.raises(ax.Refused):
        ax.build_excl(staged, tmp_path / "x", ax.find_excluded(staged))


def test_figures_i_and_ii(staged, tmp_path):
    out = ax.compute(staged, tmp_path / "agree_excl", tmp_path / "agreement_excl")
    t = out["total"]
    num_den = lambda r: (r["num"], r["den"])  # noqa: E731
    # (i): A2 (2 positions) and T0005.1 (1 position) remain
    assert t["i"]["entry_positions"] == 3
    assert num_den(t["i"]["entry_pq_raw_agreement"]) == (2, 3)
    assert num_den(t["i"]["entry_P_error"]) == (0, 3)
    assert num_den(t["i"]["entry_Q_error"]) == (1, 3) and t["i"]["entry_Q_error"]["mismatch"] == 1
    assert num_den(t["i_readj"]["entry_R_error"]) == (1, 2) and t["i_readj"]["entry_R_error"]["missing"] == 1
    # (ii): + 3 distinct positions of T0001.1, missing for P, Q, R; both missing for P vs Q
    assert t["ii"]["entry_positions"] == 6
    assert num_den(t["ii"]["entry_pq_raw_agreement"]) == (2, 6)
    assert t["ii"]["entry_pq_both_missing"] == t["i"]["entry_pq_both_missing"] + 3
    assert num_den(t["ii"]["entry_P_error"]) == (3, 6) and t["ii"]["entry_P_error"]["missing"] == 3
    assert num_den(t["ii"]["entry_Q_error"]) == (4, 6)
    assert num_den(t["ii_readj"]["entry_R_error"]) == (4, 5)
    # artifact level, type T: (i) A2 and T0005.1; (ii) + T0001.1, wrong for all
    assert num_den(t["i"]["artifact_type_T_pq_raw_agreement"]) == (1, 2)
    assert num_den(t["ii"]["artifact_type_T_pq_raw_agreement"]) == (1, 3)
    assert num_den(t["ii"]["artifact_type_T_P_error"]) == (t["i"]["artifact_type_T_P_error"]["num"] + 1, 3)
    assert num_den(t["ii"]["artifact_all_Q_error"]) == (t["i"]["artifact_all_Q_error"]["num"] + 1,
                                                        t["i"]["artifact_all_Q_error"]["den"] + 1)
    assert num_den(t["ii_readj"]["artifact_type_T_R_error"]) == (2, 2)
    # (i) equals the pinned entry point's own rates
    assert t["i"]["entry_pq_raw_agreement"]["rate"] == out["pinned_pooled_rates"]["entry_pq_raw_agreement"]
    assert t["i_readj"]["entry_R_error"]["rate"] == out["pinned_pooled_rates"]["readj_entry_R_error_rate"]
    # per chunk: the untouched chunk has (ii) = (i)
    assert out["per_chunk"]["o__r__c2of2"]["ii"] == out["per_chunk"]["o__r__c2of2"]["i"]
    assert out["N"] == 1
    md = ax.markdown(out)
    assert "EXCLUDED (N = 1)" in md and "T0001.1" in md and "0.297" in md


def test_pinned_script_sha256_unchanged():
    assert hashlib.sha256((HARVEST / "extraction_agreement.py").read_bytes()).hexdigest() == ax.PINNED_SHA256
    assert ax.PINNED_SHA256 == "db416946a3e08d3215368aa5f95188eb6f5fbe688fb42ed328fae58e86d50e90"


def test_run_pinned_refuses_on_changed_hash(staged, tmp_path, monkeypatch):
    monkeypatch.setattr(ax, "PINNED_SHA256", "0" * 64)
    with pytest.raises(ax.Refused):
        ax.run_pinned(staged, tmp_path / "a.json", tmp_path / "a.md")
