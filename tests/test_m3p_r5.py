"""Round 5 M3p (benchmark/claims_r6/m3p_r5.py): the closed cause table on synthetic stage B records, one per cause
class; an unmapped cause stops; the real count from the committed round 5 records."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
C6 = ROOT / "benchmark" / "claims_r6"


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = _load("m3p_r5_for_tests", C6 / "m3p_r5.py")
MF = M.MF


def _ready(verdict, cause=None, **kw):
    res = {"verdict": verdict, "config": "c", "adapter": "a.jl", **kw}
    if cause is not None:
        res["cause"] = cause
    return {"key": "o__r__F__0", "repo": "o/r", "status": MF.READY, "default_config": False, "config": "c",
            "result": res}


def _status(st):
    return {"key": "o__r__F__0", "repo": "o/r", "status": st, "default_config": False}


# (record, expected row, reached by outcome_of, probe-ran reached)
CASES = [
    (_ready("ACCEPTED"), "accepted", True, True),
    (_ready("UNKNOWN", "adapter construction failed: AdapterConstructionFailed: MethodError: x"), "construction",
     True, False),
    (_ready("UNKNOWN", "crash", detail="segfault"), "crash", True, True),
    (_ready("UNKNOWN", "timeout"), "timeout", True, True),
    (_ready("UNKNOWN", "NOT RUN (environment): no venv"), "env at run", True, False),
    (_status(MF.NO_FIXED_DT), "no fixed dt", True, False),
    (_status(MF.UNKNOWN_ADAPTER), "unknown adapter", True, False),
    (_status(MF.NOT_RUN), "not run env", True, False),
    (_status(MF.NOT_REACHED), "not reached", False, False),
    (_status(MF.NOT_REACHED_EXCLUDED), "not reached excluded", False, False),
    (_status(MF.COMPILED), "compiled", False, False),
]


@pytest.mark.parametrize("rec,row,reached,pr", CASES, ids=[c[1] for c in CASES])
def test_each_cause_class(rec, row, reached, pr):
    got_reached, got_row, got_pr = M.probe_ran_reached(rec)
    assert (got_row["id"], got_reached, got_pr) == (row, reached, pr)


def test_every_table_row_has_a_case():
    assert {r["id"] for r in M.CAUSE_TABLE} == {c[1] for c in CASES}


def test_construction_is_no_crash_and_timeout_are_yes_on_their_own_rows():
    t = {r["id"]: r for r in M.CAUSE_TABLE}
    assert t["construction"]["probe_ran"] is False
    assert t["crash"]["probe_ran"] is True and t["timeout"]["probe_ran"] is True


@pytest.mark.parametrize("rec", [
    _ready("UNKNOWN", "probe coverage"),                      # a harvest_r4 cause not in the table
    _ready("UNKNOWN", "other"),
    _ready("UNKNOWN"),                                        # UNKNOWN with no cause
    _ready("REJECTED", "ValueError"),                         # a verdict not in the table
    _ready("ACCEPTED", "something"),                          # ACCEPTED with a cause
    _ready("UNKNOWN", "crashed"),                             # 'crash' is matched exactly
    _status("PENDING SMOKE"),
    _status("SOMETHING NEW"),
], ids=["probe coverage", "other", "unknown no cause", "rejected", "accepted with cause", "crashed", "pending",
        "new status"])
def test_unmapped_cause_raises(rec):
    with pytest.raises(M.UnmappedCause):
        M.classify(rec)


def test_two_matching_rows_raise():
    dup = M.CAUSE_TABLE + (dict(M.CAUSE_TABLE[1], id="dup"),)
    with pytest.raises(M.UnmappedCause):
        M.classify(_ready("UNKNOWN", "adapter construction failed: x"), dup)


def test_in_r5_flags_checked_against_records():
    state = {"keys": {"k": _ready("ACCEPTED")}}
    with pytest.raises(SystemExit):           # rows marked in_r5 (construction, not reached, compiled) are absent
        M.records_table(state)


# ------------------------------------------------------------------------------------------------ the real records

@pytest.fixture(scope="module")
def doc():
    return json.loads((C6 / "M3P_R5.json").read_text())


def test_regenerates_byte_identical(tmp_path):
    M.write(str(tmp_path))
    for name in ("M3P_R5.json", "M3P_R5.md"):
        assert (tmp_path / name).read_bytes() == (C6 / name).read_bytes(), name


def test_md_pins_json():
    sha = hashlib.sha256((C6 / "M3P_R5.json").read_bytes()).hexdigest()
    assert f"sha256 of `M3P_R5.json` = `{sha}`" in (C6 / "M3P_R5.md").read_text()


def test_real_count(doc):
    assert doc["m3p"] == {"k": 3, "n": 23, "r5_keys": 3}
    assert doc["reached_outcome_of"] == {"k": 7, "n": 23, "r5_keys": 6}
    assert [c["claim"] for c in doc["claims"] if c["probe_ran_reached"]] == [
        "CliMA/ClimaTimeSteppers.jl#79", "CliMA/ClimaTimeSteppers.jl#80", "CliMA/ClimaTimeSteppers.jl#81"]
    assert doc["reached_not_probe_ran"]["claims"] == [
        "CliMA/ClimaTimeSteppers.jl#0", "CliMA/ClimaTimeSteppers.jl#1", "CliMA/ClimaTimeSteppers.jl#45",
        "CliMA/ClimaTimeSteppers.jl#82"]
    assert {c["cause_row"] for c in doc["claims"] if c["reached"] and not c["probe_ran_reached"]} == {"construction"}


def test_population_is_reach_baselines(doc):
    base = json.loads((C6 / "REACH_BASELINE.json").read_text())
    assert [(c["claim"], c["r5_key"]) for c in doc["claims"]] == [(r["claim"], r["r5_key"]) for r in base["claims"]]
    assert doc["inputs"]["benchmark/claims_r6/REACH_BASELINE.json"] == \
        hashlib.sha256((C6 / "REACH_BASELINE.json").read_bytes()).hexdigest()


def test_prereg_entry_pins_the_current_files():
    """The 2026-12-08 probe-ran entry of PREREG_R6_SAMPLE.md pins m3p_r5.py, M3P_R5.json and the files item 4 reads."""
    text = (C6 / "PREREG_R6_SAMPLE.md").read_text()
    entry = text.split("addition: probe-ran measures and the M3 gate", 1)[1]
    for p in (C6 / "m3p_r5.py", C6 / "M3P_R5.json", C6 / "REACH_BASELINE.json",
              ROOT / "benchmark/adapters_r6/REPLAY_R5.json", ROOT / "benchmark/adapters_r6/SMOKE_R5_FROZEN.json",
              ROOT / "benchmark/adapters_r6/INPUTS_R6.json"):
        assert hashlib.sha256(p.read_bytes()).hexdigest() in entry, p.name
    assert "**3 of 23**" in entry


def test_no_json_string_ends_in_a_zero_path_segment(doc):
    """tests/test_division_by_zero.py parses every JSON string; a path ending in '/0' reads as a division by 0."""
    def strings(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, (dict, list)):
            for v in (x.values() if isinstance(x, dict) else x):
                yield from strings(v)
    assert not [s for s in strings(doc) if s.endswith("/0")]


def test_traces_agree(doc):
    assert len(doc["traces"]) == 6 and all(f["agrees"] for f in doc["traces"].values())
    for k, f in doc["traces"].items():
        if doc["records"][k] == "construction":
            assert f["pairs_with_calls"] == 0 and f["construction_log"]
