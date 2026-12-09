"""benchmark/imex_s1/results.json (the IMEX stage-1 ladder run) is reproduced by rerunning run_ladder.py, and the
run's transcription is the entry's text.

Transcription check (the simple one): every string run_ladder.py builds a table, constant, perturbation or expected
verdict from is a verbatim substring of the prereg entry. Reproduction: the FULL ladder is rerun (under a second)
and every recorded row must come out the same; the timestamps and run time are not compared. Nothing here asserts
zero misses: the recorded misses must reproduce, like everything else.
"""
import importlib.util
import json
import re
from pathlib import Path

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


def test_results_reproduce():
    rl = _load()
    recorded = json.loads((DIR / "results.json").read_text(encoding="utf-8"))
    fresh = json.loads(json.dumps(rl.run(write=False)))
    assert fresh["rows"] == recorded["rows"]
    assert fresh["miss_count"] == recorded["miss_count"] == sum(r["result"] == "MISS" for r in recorded["rows"])
    assert [g["group"] for g in fresh["groups"]] == [g["group"] for g in recorded["groups"]]


def test_recorded_run_order_and_rechecks():
    rec = json.loads((DIR / "results.json").read_text(encoding="utf-8"))
    groups = [r["group"] for r in rec["rows"]]
    assert groups.index("P") > max(i for i, g in enumerate(groups) if g in "NMC")
    assert max(i for i, g in enumerate(groups) if g == "N") < groups.index("M")
    g = rec["groups"]
    assert g[0]["finished"] <= g[1]["started"] and g[1]["finished"] <= g[2]["started"]
    for r in rec["rows"]:
        assert r["recheck"] == ("passed" if r["actual"] in ("VERIFIED", "REFUTED") else "not run (UNKNOWN)"), r
