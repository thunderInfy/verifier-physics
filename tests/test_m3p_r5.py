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


CALLED = {"trace": True, "pairs": 3, "pairs_with_calls": 1}       # trace facts: a right-hand-side call recorded
NO_CALL = {"trace": True, "pairs": 1, "pairs_with_calls": 0}      # a trace, no recorded call
NO_TRACE = {"trace": False}                                       # the probe process left no trace

# (record, trace facts, expected row, reached by outcome_of, probe-ran reached)
CASES = [
    (_ready("ACCEPTED"), None, "accepted", True, True),
    # the probe ran and the checker says the claim is wrong (not seen in round 5)
    (_ready("REJECTED", **{"class": "branch on opaque value", "site": "src/x.jl:3"}), None, "rejected", True, True),
    # the probe completed and was inconclusive: AFFINE-BUT-INCONSISTENT, no cause (not seen in round 5)
    (_ready("AFFINE-BUT-INCONSISTENT", flag=None), None, "inconclusive", True, True),
    (_ready("UNKNOWN", "adapter construction failed: AdapterConstructionFailed: MethodError: x"), None, "construction",
     True, False),
    (_ready("UNKNOWN", "crash", detail="analyse: pair error"), CALLED, "crash after a call", True, True),
    (_ready("UNKNOWN", "crash", detail="segfault"), NO_CALL, "crash before a call", True, False),
    (_ready("UNKNOWN", "crash", detail="exit 1"), NO_TRACE, "crash before a call", True, False),
    (_ready("UNKNOWN", "timeout", detail="analyse: pair timed out"), CALLED, "timeout after a call", True, True),
    # a timeout before the repository's step is called (precompilation, adapter construction) is not probe-ran
    (_ready("UNKNOWN", "timeout", detail="precompile"), NO_CALL, "timeout before a call", True, False),
    (_ready("UNKNOWN", "timeout", detail="no trace"), NO_TRACE, "timeout before a call", True, False),
    (_ready("UNKNOWN", "other", detail="rejection (x) without a raise site in repository code: None"), None, "other",
     True, False),
    (_ready("UNKNOWN", "probe coverage", probe_cause="crash"), None, "probe coverage", True, False),
    (_ready("UNKNOWN", "NOT RUN (environment): no venv"), None, "env at run", True, False),
    (_status(MF.NO_FIXED_DT), None, "no fixed dt", True, False),
    (_status(MF.UNKNOWN_ADAPTER), None, "unknown adapter", True, False),
    (_status(MF.NOT_RUN), None, "not run env", True, False),
    (_status(MF.NOT_REACHED), None, "not reached", False, False),
    (_status(MF.NOT_REACHED_EXCLUDED), None, "not reached excluded", False, False),
    (_status(MF.COMPILED), None, "compiled", False, False),
]


@pytest.mark.parametrize("rec,facts,row,reached,pr", CASES,
                         ids=[f"{c[2]}-{i}" for i, c in enumerate(CASES)])
def test_each_cause_class(rec, facts, row, reached, pr):
    got_reached, got_row, got_pr = M.probe_ran_reached(rec, facts=facts)
    assert (got_row["id"], got_reached, got_pr) == (row, reached, pr)


def test_every_table_row_has_a_case():
    assert {r["id"] for r in M.CAUSE_TABLE} == {c[2] for c in CASES}


def test_probe_ran_column():
    t = {r["id"]: r["probe_ran"] for r in M.CAUSE_TABLE}
    assert {k for k, v in t.items() if v} == {"accepted", "rejected", "inconclusive", "crash after a call",
                                                 "timeout after a call"}


def test_seen_in_round_5_column():
    t = {r["id"]: r["seen_in_r5"] for r in M.CAUSE_TABLE}
    assert {k for k, v in t.items() if v} == {"accepted", "construction", "not reached", "compiled"}
    assert all(isinstance(v, bool) for v in t.values())


@pytest.mark.parametrize("cause", ["crash", "timeout"])
def test_crash_and_timeout_need_the_trace(cause):
    """'crash' and 'timeout' are decided by the trace; without trace facts they match no row and stop."""
    with pytest.raises(M.UnmappedCause):
        M.classify(_ready("UNKNOWN", cause))
    with pytest.raises(M.UnmappedCause):
        M.probe_ran_reached(_ready("UNKNOWN", cause))


@pytest.mark.parametrize("rec", [
    _ready("UNKNOWN", "probe coverage: x"),                   # 'probe coverage' is matched exactly
    _ready("UNKNOWN", "others"),                              # 'other' is matched exactly
    _ready("UNKNOWN"),                                        # UNKNOWN with no cause
    _ready("REJECTED", "ValueError"),                         # REJECTED with a cause
    _ready("AFFINE-BUT-INCONSISTENT", "x"),                   # ABI with a cause
    _ready("INCONCLUSIVE"),                                   # a verdict not in the table
    _ready("ACCEPTED", "something"),                          # ACCEPTED with a cause
    _ready("UNKNOWN", "crashed"),                             # 'crash' is matched exactly
    _ready("UNKNOWN", "timeout: 600 s"),                      # 'timeout' is matched exactly
    _status("PENDING SMOKE"),
    _status("SOMETHING NEW"),
], ids=["probe coverage prefix", "others", "unknown no cause", "rejected with cause", "abi with cause",
        "inconclusive verdict", "accepted with cause", "crashed", "timeout suffix", "pending", "new status"])
def test_unmapped_cause_raises(rec):
    with pytest.raises(M.UnmappedCause):
        M.classify(rec, facts=CALLED)


def test_two_matching_rows_raise():
    dup = M.CAUSE_TABLE + (dict(M.CAUSE_TABLE[3], id="dup"),)
    with pytest.raises(M.UnmappedCause):
        M.classify(_ready("UNKNOWN", "adapter construction failed: x"), dup)


def test_seen_in_r5_flags_checked_against_records():
    state = {"keys": {"k": _ready("ACCEPTED")}}
    with pytest.raises(SystemExit):           # rows marked seen_in_r5 (construction, not reached, compiled) are absent
        M.records_table(state)


def test_other_is_listed_with_its_raw_cause_and_counted():
    """A synthetic 'other' record appears in the listing by claim, key and raw cause; the count line reads 1."""
    keys = {"o__r__F__0": _ready("UNKNOWN", "other", detail="rejection (c) without a raise site: Base.x"),
            "o__r__G__0": _ready("ACCEPTED")}
    by_key = M.records_table({"keys": keys}, check_seen=False)
    lst = M.other_listing(keys, by_key, {"o__r__F__0": ["o/r#5"], "o__r__G__0": ["o/r#6"]})
    assert lst["count"] == 1
    assert lst["records"] == [{"r5_key": "o__r__F__0", "claims": ["o/r#5"], "raw_cause": "other",
                               "detail": "rejection (c) without a raise site: Base.x"}]
    lines = M.render_other(lst)
    assert lines[0] == "Records mapped to `other`: 1"
    assert any("o/r#5" in x and "`o__r__F__0`" in x and "raw cause `other`" in x for x in lines[1:])


# ------------------------------------------------------------------------------------------------ trace_facts on disk

def _trace_dir(run, key, content):
    w = Path(M.work_dir(str(run), key))
    w.mkdir(parents=True)
    if content is not None:
        (w / "trace.jsonl").write_text(content, encoding="utf-8")
    return w


@pytest.mark.parametrize("cause,row", [("timeout", "timeout before a call"), ("crash", "crash before a call")])
def test_empty_trace_is_no_call(tmp_path, cause, row):
    """run_probe.jl opens trace.jsonl before collecting: a probe killed during collection leaves it empty. That reads
    as no trace, so 'timeout' / 'crash' map to the before-a-call row: not probe-ran."""
    _trace_dir(tmp_path, "o__r__F__0", "")
    f = M.trace_facts(str(tmp_path), "o__r__F__0")
    assert f["trace"] is False and "pairs" not in f
    reached, got, pr = M.probe_ran_reached(_ready("UNKNOWN", cause), facts=f)
    assert (got["id"], reached, pr) == (row, True, False)


def test_whitespace_only_trace_is_no_call(tmp_path):
    _trace_dir(tmp_path, "o__r__F__0", "\n  \n\t\n")
    f = M.trace_facts(str(tmp_path), "o__r__F__0")
    assert f["trace"] is False
    assert M.probe_ran_reached(_ready("UNKNOWN", "timeout"), facts=f)[2] is False


def test_missing_trace_is_no_call(tmp_path):
    _trace_dir(tmp_path, "o__r__F__0", None)
    assert M.trace_facts(str(tmp_path), "o__r__F__0")["trace"] is False


def test_garbage_trace_first_line_raises(tmp_path):
    """A non-empty trace whose first line is not JSON is corrupt: it must stop the build, not read as no call."""
    _trace_dir(tmp_path, "o__r__F__0", "not json\n")
    with pytest.raises(json.JSONDecodeError):
        M.trace_facts(str(tmp_path), "o__r__F__0")


def test_trace_with_a_call_is_read(tmp_path):
    line = json.dumps({"trace": {"pairs": [{"status": "ok", "calls": [1]}, {"status": "ok", "calls": []}]}})
    _trace_dir(tmp_path, "o__r__F__0", line + "\n")
    f = M.trace_facts(str(tmp_path), "o__r__F__0")
    assert (f["trace"], f["pairs"], f["pairs_with_calls"]) == (True, 2, 1)
    assert M.probe_ran_reached(_ready("UNKNOWN", "timeout"), facts=f)[1]["id"] == "timeout after a call"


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


def test_round_5_other_count_is_zero(doc):
    assert doc["other"] == {"count": 0, "records": []}
    assert "Records mapped to `other`: 0\n" in (C6 / "M3P_R5.md").read_text()


def test_population_is_reach_baselines(doc):
    base = json.loads((C6 / "REACH_BASELINE.json").read_text())
    assert [(c["claim"], c["r5_key"]) for c in doc["claims"]] == [(r["claim"], r["r5_key"]) for r in base["claims"]]
    assert doc["inputs"]["benchmark/claims_r6/REACH_BASELINE.json"] == \
        hashlib.sha256((C6 / "REACH_BASELINE.json").read_bytes()).hexdigest()


def test_prereg_entry_pins_the_current_files():
    """The 2026-12-08 probe-ran entry of PREREG_R6_SAMPLE.md pins m3p_r5.py, M3P_R5.json and the files item 4 reads."""
    text = (C6 / "PREREG_R6_SAMPLE.md").read_text()
    entry = text.split("addition: probe-ran measures and the M3 gate", 1)[1]
    for p in (C6 / "m3p_r5.py", C6 / "M3P_R5.json", C6 / "gate_r6.py", C6 / "REACH_BASELINE.json",
              ROOT / "benchmark/adapters_r6/REPLAY_R5.json", ROOT / "benchmark/adapters_r6/SMOKE_R5_FROZEN.json",
              ROOT / "benchmark/adapters_r6/INPUTS_R6.json"):
        assert hashlib.sha256(p.read_bytes()).hexdigest() in entry, p.name
    assert "**7 of 23**" in entry and "3 of 23" in entry
    assert "non-zero\n     `other` count must be reviewed" in entry or "non-zero `other` count must be reviewed" in entry


# ------------------------------------------------------------------------------------------------ the gate (item 3)

G = _load("gate_r6_for_tests", C6 / "gate_r6.py")


@pytest.mark.parametrize("m3,m3p,passes", [
    (10, 3, False),     # 3 kept adapters probe + 7 fresh-writer keys fail construction: the empty run FAILS
    (10, 6, False),     # 3 kept + 3 ExplicitAlgorithm keys probe + all 4 LSRK keys fail: FAILS
    (10, 7, True),      # the same with 1 LSRK key fixed: PASSES
    (10, 10, True),     # all 10 probe: PASSES
    (9, 9, False),      # M3 9 with M3p 9: FAILS on M3
], ids=["3 kept + 7 construction failures", "3 kept + 3 ExplicitAlgorithm + 4 LSRK fail", "1 LSRK fixed",
        "all probe", "M3 9 M3p 9"])
def test_gate(m3, m3p, passes):
    ok, why = G.gate(m3, m3p)
    assert ok is passes, why
    assert why.startswith("gate passes" if passes else "gate FAILS")


def test_gate_bars():
    assert (G.N, G.M3_BAR, G.M3P_BAR, G.R5_M3P) == (23, 10, 7, 3)
    with pytest.raises(ValueError):
        G.gate(5, 6)                  # M3p cannot exceed M3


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
