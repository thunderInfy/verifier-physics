"""benchmark/imex_s1/results.json (the IMEX stage-1 ladder run) is reproduced by rerunning run_ladder.py, and the
run's transcription is the entry's text.

Transcription check (the simple one): every string run_ladder.py builds a table, constant, perturbation or expected
verdict from is a verbatim substring of the prereg entry. Reproduction: the FULL ladder is rerun (under a second)
and every recorded row must come out the same; the timestamps and run time are not compared. Nothing here asserts
zero misses: the recorded misses must reproduce, like everything else.

Two runs. Run 1 (results.json, RESULTS.md) is pinned to its stored bytes and its one miss; a rerun with today's
checker equals it in every other row (see RUN1_SHA256). Run 2 (results_run2.json, RESULTS_run2.md), the second run
after the IMEX order cap, is rerun in full and must reproduce row by row.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

from order_output_before_failing_all import older_form  # tests/ helper

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "imex_s1"
ENTRY = ROOT / "benchmark" / "prereg" / "20261209T084957Z-prereg-imex-s1-ladder.md"


def _load():
    spec = importlib.util.spec_from_file_location("imex_s1_run_ladder", DIR / "run_ladder.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_transcribed_string_is_in_the_entry():
    rl, text = _load(), ENTRY.read_text(encoding="utf-8")
    quotes = list(rl.CONSTANTS.values()) + list(rl.POSITIVES.values()) + [rl.G3_TAIL, rl.R3_TAIL, rl.ARS443_TAIL]
    for t in rl.TABLES.values():
        quotes += [t["quote"]] + t.get("defs", [])
    for c in rl.all_claims():
        quotes += [c["quote"]] + ([c["mutation"]] if c["mutation"] else [])
    quotes += [q for q, _, _ in rl.N7.values()]
    missing = [q for q in quotes if q not in text]
    assert not missing, missing


def test_run_does_not_import_the_oracle():
    src = (DIR / "run_ladder.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from)\s+\S*expected_oracle", src, re.M)


# Run 1 is pinned to its stored files: since physverify/irk_imex.py was capped at IMEX order 3 (erratum entry
# benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md), a rerun no longer gives run 1's ARS443 IMEX order 4
# row (REFUTED, the miss); it gives the expected UNKNOWN / LIMIT. Every other row of a rerun must still equal run 1's.
RUN1_SHA256 = {"results.json": "a89ea9ef638a6ad2a80730c87ca88b8f0eadf987d6b0997aebff2699e173f4ed",
               "RESULTS.md": "454e962594c2194aeced6764f8a812fbe2fa76f38e7cef9a2a17bb97ef002e40"}
RUN1_MISS = "ARS443 IMEX order 4"


def _json(name):
    return json.loads((DIR / name).read_text(encoding="utf-8"))


def test_first_run_files_are_the_stored_ones():
    for name, h in RUN1_SHA256.items():
        assert hashlib.sha256((DIR / name).read_bytes()).hexdigest() == h, name
    rec = _json("results.json")
    assert rec["miss_count"] == 1 == sum(r["result"] == "MISS" for r in rec["rows"])
    (miss,) = [r for r in rec["rows"] if r["result"] == "MISS"]
    assert (miss["label"], miss["actual"], miss["actual_name"]) == (RUN1_MISS, "REFUTED", "E[E,E,E]")
    # RESULTS.md's table (written by hand) is the table of results.json
    rl, md = _load(), (DIR / "RESULTS.md").read_text(encoding="utf-8")
    assert [ln for ln in md.splitlines() if re.match(r"\| \d+ \|", ln)] == rl.table_rows(rec)


def test_first_run_is_never_rewritten():
    """run 1 is a stored record: run(write=True, label=1) (the default invocation) exits before writing anything."""
    rl = _load()
    with pytest.raises(SystemExit, match="run 1 is a stored record.*--run 2 or --stdout"):
        rl.run()
    with pytest.raises(SystemExit, match="run 1 is a stored record"):
        rl.run(write=True, label=1)
    for name, h in RUN1_SHA256.items():
        assert hashlib.sha256((DIR / name).read_bytes()).hexdigest() == h, name


def test_results_reproduce(monkeypatch):
    """Run 1 rerun with today's checker: every row as recorded except the one the cap changed. The failing-tree
    list added to order / imex_order on 2026-12-10 is checked and removed first (order_output_before_failing_all)."""
    older_form(monkeypatch)
    rl = _load()
    recorded = _json("results.json")
    fresh = json.loads(json.dumps(rl.run(write=False)))
    assert [g["group"] for g in fresh["groups"]] == [g["group"] for g in recorded["groups"]]
    assert [r["label"] for r in fresh["rows"]] == [r["label"] for r in recorded["rows"]]
    for new, old in zip(fresh["rows"], recorded["rows"]):
        if new["label"] != RUN1_MISS:
            assert new == old
        else:
            assert (new["actual"], new["actual_name"], new["code"], new["result"]) == \
                ("UNKNOWN", "LIMIT", "LIMIT", "MATCH")
    assert set(fresh) == set(recorded)        # the default run carries no run-2 label


def test_second_run_reproduces(monkeypatch):
    """Run 2 (a second run after a fix) reproduces row by row; nothing here asserts zero misses. As in
    test_results_reproduce, the 2026-12-10 failing-tree list is checked and removed first."""
    older_form(monkeypatch)
    rl = _load()
    recorded = _json("results_run2.json")
    fresh = json.loads(json.dumps(rl.run(write=False, label=2)))
    assert fresh["rows"] == recorded["rows"]
    assert fresh["miss_count"] == recorded["miss_count"] == sum(r["result"] == "MISS" for r in recorded["rows"])
    assert recorded["row_count"] == len(recorded["rows"]) == _json("results.json")["row_count"]
    assert [g["group"] for g in fresh["groups"]] == [g["group"] for g in recorded["groups"]]
    assert (recorded["run"], recorded["erratum"]) == (2, rl.RUN2_ERRATUM)
    assert recorded["label"] == "second run after a fix (not a fresh blind test)"
    assert (ROOT / rl.RUN2_ERRATUM).is_file()
    # every row that differs from run 1 is listed, and those are exactly the cap's
    changed = rl.changed_rows(recorded, _json("results.json"))
    assert [r["label"] for _, r in changed] == [RUN1_MISS]


def test_second_run_report_is_generated_from_its_json():
    rl = _load()
    rec = _json("results_run2.json")
    md = (DIR / "RESULTS_run2.md").read_text(encoding="utf-8")
    assert md == rl.render_md(rec)
    assert md.splitlines()[2] == ("Second run, after the checker was capped at IMEX order 3 (erratum entry "
                                  f"{rl.RUN2_ERRATUM}). The first run's 1 miss stands in RESULTS.md.")
    assert f"**Result: {rec['miss_count']} miss" in md


@pytest.mark.parametrize("name", ["results.json", "results_run2.json"])
def test_recorded_run_order_and_rechecks(name):
    rec = _json(name)
    groups = [r["group"] for r in rec["rows"]]
    assert groups.index("P") > max(i for i, g in enumerate(groups) if g in "NMC")
    assert max(i for i, g in enumerate(groups) if g == "N") < groups.index("M")
    g = rec["groups"]
    assert g[0]["finished"] <= g[1]["started"] and g[1]["finished"] <= g[2]["started"]
    for r in rec["rows"]:
        assert r["recheck"] == ("passed" if r["actual"] in ("VERIFIED", "REFUTED") else "not run (UNKNOWN)"), r
