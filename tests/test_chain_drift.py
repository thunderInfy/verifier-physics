"""The record of `research/lagrangian-to-code/chain_drift.py` (MEASURED changes of the energy of the chain over long runs of the
compiled C), compared with the sources, and a short part of it run again. Nothing here is a proof."""
from __future__ import annotations

import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "chain_drift.json").read_text())
CC = shutil.which("cc")
AGAIN = "run chain_drift.py --full --state DIR --write again"
SMALL = (2, 2, 35)


@pytest.fixture(scope="module")
def drift():
    """The script as a module, without leaving compiled files, modules or a search path behind."""
    flag, path, had = sys.dont_write_bytecode, list(sys.path), "coupled_chain" in sys.modules
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(DIR))
    try:
        spec = importlib.util.spec_from_file_location("chain_drift", DIR / "chain_drift.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.dont_write_bytecode, sys.path[:] = flag, path
        if not had:
            sys.modules.pop("coupled_chain", None)


def test_the_record_is_about_these_sources(drift):
    assert RECORD["sources"] == drift.sources(), AGAIN


def test_the_record_has_every_job_and_its_own_summary(drift):
    for mode in ("small", "full"):
        assert list(RECORD[mode]) == list(drift.jobs(mode))
    assert {tuple(r["case"]) for r in RECORD["summary"]} == {(n, level, J) for n in drift.FULL for level in (2, 1) for J in (35, 20, 8)}
    for r in RECORD["summary"]:
        rows = RECORD["full"][f"long {tuple(r['case'])}"]["rows"]
        assert abs(r["largest"]) == max(abs(x["largest"]) for x in rows)
        assert r["growth"] == drift.verdict([x["exponent"] for x in rows], r["walk"])


def test_no_recorded_change_is_above_a_proved_bound(drift):
    """The bound is only compared where a theorem applies: not for J = 20 at H = 2, not for J = 8."""
    for r in RECORD["summary"]:
        n, level, J = r["case"]
        proved = J == 35 or (J == 20 and level == 1)
        assert (r["bound"] is not None) == proved
        if proved:
            assert math.isclose(r["bound"], drift.bound(n, level, J), rel_tol=1e-5)
            assert max(r["one_step"], r["searched"] or 0) < r["bound"] and r["ratio_run"] < 1


def test_the_bounds_are_the_ones_of_the_note(drift):
    assert [round(drift.bound(n, 1, 20), 1) for n in (2, 3, 32)] == [100.4, 128.7, 697.0]
    assert [round(drift.bound(n, 2, 35), 1) for n in (2, 3, 32)] == [473.6, 606.4, 3217.0]


def test_eight_rounds_and_wrong_programs_are_seen_in_the_record():
    rows = {tuple(r["case"]): r for r in RECORD["summary"]}
    for (n, level, J), r in rows.items():
        if J == 8:
            assert r["one_step"] > 500 * rows[n, level, 35]["one_step"]
    for name, c in RECORD["full"].items():
        if name.startswith("wrong"):
            n, level, _ = c["case"]
            assert all(x["least"] > 1000 * rows[n, level, 35]["one_step"] for x in c["changes"].values()), name


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_a_short_run_gives_the_recorded_numbers(drift, tmp_path):
    """From the recorded doubles, so that it does not depend on the sine and the logarithm that made the starts."""
    exe = drift.build(drift.chain_c.chain(SMALL[0], SMALL[2], drift.SLOPE), SMALL[0], tmp_path)
    for row in RECORD["small"][f"long {SMALL}"]["rows"]:
        again = drift.follow(exe, SMALL, row["kind"], row["index"], drift.unhexed(row["start"]), drift.SMALL[SMALL[0]][1:])
        for key, x in drift.rounded(again).items():
            assert x == (pytest.approx(row[key], rel=1e-5) if key in ("exponent", "z") else row[key]), key


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_a_wrong_program_is_seen(drift):
    for x in drift.wrong_programs(3, 2)["changes"].values():
        assert x["least"] > 1e6


def test_the_exponent_tells_a_drift_from_a_random_walk(drift):
    assert drift.growth([3.0 * k for k in range(257)])[0] == pytest.approx(1)
    low, high = drift.random_walk_range(256, 200)
    assert 0.2 < low < 0.5 < high < 0.85
    assert drift.verdict([0.5] * 10, [low, high]) == "sqrt(j)" and drift.verdict([1.0] * 10, [low, high]) == "j"
    assert drift.verdict([0.5] * 5 + [1.0] * 5, [low, high]) == "not clear"


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_after_enough_rounds_only_even_or_odd_matters(drift, monkeypatch):
    """`chain_parity.json`, and one case of it again: J = 36 and 50 give the doubles of J = 20, J = 35 and 51 those of J = 21."""
    monkeypatch.setitem(sys.modules, "chain_drift", drift)
    spec = importlib.util.spec_from_file_location("chain_parity", DIR / "chain_parity.py")
    parity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parity)
    rows = {tuple(r["case"]): r for r in json.loads((DIR / "chain_parity.json").read_text())["rows"]}
    assert list(rows) == [(n, level) for n in parity.STEPS for level in drift.LEVELS]
    for (n, _), r in rows.items():
        assert set(r["same_state"].values()) == ({5} if n <= 3 else {4}) and 0 < r["differ"] <= r["singles"]
    monkeypatch.setitem(parity.STEPS, 2, 2 ** 12)
    again = parity.compare(2, 2)
    assert set(again["same_state"].values()) == {5} and again["differ"] > 0
