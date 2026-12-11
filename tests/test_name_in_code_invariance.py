"""name_in_code is a label nothing downstream reads (benchmark/ARTIFACT_PREREG.md section 12, 2026-12-03 AMEND
escape_blocked.py, third): perturbing every name_in_code leaves the output of extraction_agreement.py byte-identical,
and no .py under benchmark/artifact_harvest/ other than escape_blocked.py names the key. This is the justification
for escaping and verifying name_in_code as a prose field; if it fails, that amendment is wrong."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
spec = importlib.util.spec_from_file_location("extraction_agreement", HARVEST / "extraction_agreement.py")
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)

ZZZ, NULL = "zzz", None


def E(pos, text, line, file="m.f90"):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False}


def ART(aid, name, entries, lines, form="butcher", type_T=True):
    return {"artifact_id": aid, "form": form, "type_T": type_T, "step_code": False, "inactive": False,
            "name_in_code": name, "file": "m.f90", "lines": lines, "entries": entries, "remarks": "rows"}


def REC(*regions, **extra):
    return {"repository": "o/r", "commit": "0" * 40, "regions": list(regions), **extra}


def ARTS(rid, *arts):
    return {"id": rid, "outcome": "artifacts", "reason": None, "note": "", "artifacts": list(arts)}


def PASS(rid, reason):
    return {"id": rid, "outcome": "passover", "reason": reason, "note": "", "artifacts": []}


def synthetic_chunk() -> dict[str, dict]:
    """An adjudicated record with two type-T artifacts and one low-storage artifact over four regions, two extractor
    records that disagree in places (and in name_in_code: one joins two names with " / "), a collector record and a
    blind re-adjudication."""
    t1 = [E("A[2][1]", "0.5d0", 10), E("b[1]", "0.0d0", 11), E("b[2]", "1.0d0", 11)]
    t3 = [E("b[1]", "1.0d0", 30)]
    adj = REC(
        ARTS("T0001", ART("T0001.1", "rk_tab", t1, [10, 11])),
        PASS("T0002", "out of type"),
        ARTS("T0003", ART("T0003.1", "beta_rk", t3, [30, 30])),
        ARTS("T0004", ART("T0004.1", "ls_a", [], [40, 42], form="low_storage", type_T=False)),
        matching=[{"artifact_id": "T0001.1", "P_id": "T0001.1", "Q_id": "T0001.1", "L_id": "T0001.1"},
                  {"artifact_id": "T0003.1", "P_id": "T0003.1", "Q_id": None, "L_id": "T0003.1"},
                  {"artifact_id": "T0004.1", "P_id": "T0004.1", "Q_id": "T0004.1", "L_id": None}],
        unmatched={"P": [], "Q": ["T0002.1"], "L": []},
    )
    p = REC(
        ARTS("T0001", ART("T0001.1", "rk_tab / rk_b", t1[:2] + [E("b[2]", "1.0d0", 12)], [10, 12])),
        PASS("T0002", "out of type"),
        ARTS("T0003", ART("T0003.1", None, t3, [30, 30])),
        ARTS("T0004", ART("T0004.1", "ls_a", [], [40, 42], form="low_storage", type_T=False)),
    )
    q = REC(
        ARTS("T0001", ART("T0001.1", "rk_tab", t1, [10, 11])),
        ARTS("T0002", ART("T0002.1", "imex_a", [E("A[1][1]", "0.5d0", 20)], [20, 20])),
        PASS("T0003", "duplicate"),
        ARTS("T0004", ART("T0004.1", "ls_b", [], [40, 42], form="low_storage", type_T=False)),
    )
    col = REC(ARTS("T0001", ART("T0001.1", "rk_tab / rk_b", [], [10, 11])), PASS("T0002", "out of type"),
              ARTS("T0003", ART("T0003.1", "beta_rk", [], [30, 30])), PASS("T0004", "out of type"))
    readj = REC(ARTS("T0001", ART("R1", "rk_tab", t1, [10, 11])), PASS("T0002", "out of type"),
                ARTS("T0003", ART("R3", "x", [E("b[1]", "1.0d0", 31)], [30, 31])), PASS("T0004", "out of type"))
    return {"adjudicated.json": adj, "record_P.json": p, "record_Q.json": q, "record_L.json": col,
            "readj.json": readj}


def chunk_from_collected(rec: dict) -> dict[str, dict]:
    """A chunk built from a committed collector record: it serves as adjudicated, P, Q and collector record, matched
    to itself (collector records hold no entries, so the entry level is empty)."""
    ids = [a["artifact_id"] for r in rec["regions"] for a in r.get("artifacts") or []]
    adj = {**rec, "matching": [{"artifact_id": i, "P_id": i, "Q_id": i, "L_id": i} for i in ids],
           "unmatched": {"P": [], "Q": [], "L": []}}
    return {"adjudicated.json": adj, "record_P.json": rec, "record_Q.json": rec, "record_L.json": rec}


def perturb(obj, value):
    """A copy with every name_in_code, at any depth, set to value."""
    if isinstance(obj, dict):
        return {k: (value if k == "name_in_code" else perturb(v, value)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [perturb(x, value) for x in obj]
    return copy.deepcopy(obj)


def run(tmp: Path, name: str, files: dict[str, dict], capsys) -> tuple[bytes, bytes, str]:
    d = tmp / "in" / name
    d.mkdir(parents=True)
    for fn, rec in files.items():
        (d / fn).write_text(json.dumps(rec, indent=1) + "\n")
    capsys.readouterr()
    assert ea.main([str(tmp / "in"), "--json", str(tmp / "a.json"), "--md", str(tmp / "a.md")]) == 0
    return (tmp / "a.json").read_bytes(), (tmp / "a.md").read_bytes(), capsys.readouterr().out


def n_names(files: dict[str, dict]) -> int:
    return sum(json.dumps(r).count('"name_in_code"') for r in files.values())


def check_invariant(tmp_path, name, files, capsys):
    base = run(tmp_path / "orig", name, files, capsys)
    for value in (ZZZ, NULL):
        everywhere = {fn: perturb(r, value) for fn, r in files.items()}
        assert run(tmp_path / f"all_{value}", name, everywhere, capsys) == base
        # only P's labels change, so P and Q now differ in name_in_code wherever they agreed
        only_p = {**files, "record_P.json": perturb(files["record_P.json"], value)}
        assert run(tmp_path / f"p_{value}", name, only_p, capsys) == base


def test_synthetic_chunk_output_ignores_name_in_code(tmp_path, capsys):
    files = synthetic_chunk()
    assert n_names(files) >= 10
    check_invariant(tmp_path, "o__r__c1of1", files, capsys)


COLLECTED = sorted(p for p in (HARVEST / "collected").glob("*.json")
                   if not p.name.endswith((".clean.json", ".escapes.json")))


def _has_name_in_code(path: Path) -> bool:
    rec = json.loads(path.read_text())
    return any(a.get("name_in_code") for r in rec["regions"] for a in r.get("artifacts") or [])


# Only the records with a name_in_code can show the invariance (the others used to be skipped one by one).
WITH_NAMES = [p for p in COLLECTED if _has_name_in_code(p)]


def test_some_committed_records_have_a_name_in_code():
    assert len(COLLECTED) == 31 and len(WITH_NAMES) == 13, (len(COLLECTED), len(WITH_NAMES))


@pytest.mark.parametrize("path", WITH_NAMES, ids=lambda p: p.stem)
def test_committed_collected_record_output_ignores_name_in_code(tmp_path, capsys, path):
    rec = json.loads(path.read_text())
    files = chunk_from_collected(rec)
    check_invariant(tmp_path, path.stem, files, capsys)


def test_no_other_harvest_script_reads_name_in_code():
    # loader.py (round 1) NAMES the key only to accept it in the G1 schema whitelist (its docstring's field list and
    # ARTIFACT_FIELDS); it never reads the value: tests/test_loader_followup.py::test_h_* checks that its output is
    # byte-identical under any perturbation of the field, with a mutation check, and that those two lines are the
    # only mentions. Any other mention, or any other script, fails here.
    readers = sorted(str(p.relative_to(HARVEST)) for p in HARVEST.rglob("*.py")
                     if "name_in_code" in p.read_text() and p.name != "escape_blocked.py")
    assert readers in ([], ["loader.py"])
    if readers:
        lines = [ln for ln in (HARVEST / "loader.py").read_text().splitlines() if "name_in_code" in ln]
        assert len(lines) == 2 and lines[1].startswith("ARTIFACT_FIELDS = {"), lines
