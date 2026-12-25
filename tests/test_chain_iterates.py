"""The record of `research/lagrangian-to-code/chain_iterates.py` (MEASURED last rounds of the iteration in the compiled chain, and what they
do to the energy), compared with the sources, and a small part of it run again. Nothing here is a proof."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "chain_iterates.json").read_text())
CC = shutil.which("cc")
AGAIN = "run chain_iterates.py --full --state DIR --write again"
OURS = ("coupled_chain", "chain_drift")


@pytest.fixture(scope="module")
def iterates():
    """The script as a module, without leaving compiled files, modules or a search path behind."""
    flag, path, had = sys.dont_write_bytecode, list(sys.path), {name: sys.modules.pop(name, None) for name in OURS}
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(DIR))
    try:
        spec = importlib.util.spec_from_file_location("chain_iterates", DIR / "chain_iterates.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.dont_write_bytecode, sys.path[:] = flag, path
        for name, module in had.items():
            sys.modules.pop(name, None)
            if module:
                sys.modules[name] = module


def close(a, b, zero: float = 1e-12) -> bool:
    """Equal up to the 6 digits of the record; `zero` is what a sum of such numbers with both signs can be off."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k], zero) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(close(x, y, zero) for x, y in zip(a, b))
    return a == pytest.approx(b, rel=1e-4, abs=zero) if isinstance(a, float) or isinstance(b, float) else a == b


def test_the_record_is_about_these_sources(iterates):
    assert RECORD["sources"] == json.loads(json.dumps(iterates.sources())), AGAIN


def test_the_record_has_every_job_and_its_own_summary(iterates, monkeypatch):
    """All of the summary but the comparison with simulated random walks, which takes minutes."""
    for mode in ("small", "full"):
        assert list(RECORD[mode]) == list(iterates.jobs(mode))
    monkeypatch.setattr(iterates.cd, "random_walk_range", lambda *_: [0.39, 0.58])
    again, was = json.loads(json.dumps(iterates.summary(RECORD["full"]))), RECORD["summary"]
    assert len(was["P1"]) == len(was["P2"]) == 16 and len(was["drift"]) == 8 * len(iterates.RULES)
    for part in ("P1", "P2", "drift"):
        for a, b in zip(again[part], was[part], strict=True):
            assert a["case"] == b["case"] and a.get(part) == b.get(part)
            for key in {"random", "rate", "average", "share_differ", "least", "most", "exponent", "rounds", "D"} & a.keys():
                assert close(a[key], b[key], 1e-6), (part, a["case"], key)


def test_the_changed_programs_were_compared_first(iterates):
    for n, steps in iterates.CHECK.items():
        c = RECORD["full"][f"check {n}"]
        assert c["same"] is True and c["steps"] == steps and c["J"] == [20, 21, 35, 36] and c["programs"] == ["rounds", "record", "rule"]


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_the_changed_programs_give_the_same_bits(iterates):
    for n, steps in ((1, 300), (3, 300), (32, 20)):
        assert iterates.same_bits(n, steps)["same"]


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_a_small_case_gives_the_recorded_numbers(iterates, monkeypatch):
    """From the recorded doubles, so that it does not depend on the sine and the logarithm that made the starts."""
    starts = [(r["kind"], r["index"], iterates.cd.unhexed(r["start"])) for r in RECORD["small"]["drift 2 2 2008"]["rows"]]
    monkeypatch.setattr(iterates, "distinct", lambda *_: starts)
    for name in ("last 2 2 20", "both 2 2 20", "drift 2 2 20 or 21", "drift 2 2 2008"):
        do, args = iterates.jobs("small")[name]
        again, was = json.loads(json.dumps(do(*args))), dict(RECORD["small"][name])
        was.pop("seconds")
        again.pop("sum_minus_exact", None), was.pop("sum_minus_exact", None)
        assert close(again, was), name


def test_a_replacement_that_does_not_fit_is_an_error(iterates):
    with pytest.raises(AssertionError):
        iterates.replaced("a a", "a", "b")
    with pytest.raises(AssertionError):
        iterates.replaced("a", "c", "b")


def test_periods_are_found(iterates):
    fixed, two = [(k,) for k in (5, 3, 2, 2, 2, 2, 2, 2)], [(k, 7) for k in (9, 5, 1, 2, 1, 2, 1, 2)]
    assert iterates.classify(fixed) == ((1, 2), [(1, 2)])
    assert iterates.classify(two) == ((2, 2), [(2, 2), (1, 0)])
    assert iterates.classify([(k,) for k in range(81)]) == ((None, None), [(None, None)])
    minus = -(1 << 63)
    assert iterates.order(minus) == iterates.order(0) == 0 and iterates.order(minus + 1) == -iterates.order(1) == -1


def test_the_verdict_rules(iterates):
    assert [iterates.judge(a, b) for a, b in ((True, True), (True, False), (False, False))] == ["holds", "not clear", "fails"]
    # 100 blocks of 10 steps, 4 of them different: +1 or -1 in turn where the steps agree, 5 where they differ
    g = iterates.groups([(6, (-1) ** k, 5.0, -5.0) for k in range(100)], 10)
    assert g["same"][0] == 0 and g["same"][1] > 0 and g["share_differ"] == 1 and g["steps_differ"] == 400
    assert g["J"][0] == pytest.approx(0.5) and g["differ J"] == (1.25, 0.0) and g["differ J+1"][0] == -1.25
