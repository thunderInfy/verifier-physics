"""The memory limits (clock.py) and the record that is written as it comes (records.py).

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_memory.py

The limits here are small: a few MB above what the test process has, or 2 GB of address space in a child process.
"""
import json
import os
import resource
import signal
import subprocess
import sys
import time
import types
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clock  # noqa: E402
import fields_check  # noqa: E402
import hunts  # noqa: E402
import judge  # noqa: E402
import judge_join  # noqa: E402
import mapping  # noqa: E402
import proofs  # noqa: E402
import reals  # noqa: E402
import records  # noqa: E402
import speeds as sp  # noqa: E402
import textbook  # noqa: E402
import wiring  # noqa: E402
sys.path[:] = before
MB = 2**20
MAP = os.path.join(HERE, "examples", "struct", "map.json")


def grow(most=2000):
    """Takes 1 MB after the other. Without a limit it ends at `most` MB."""
    held = []
    while len(held) < most:
        held.append(bytearray(b"x") * MB)
        time.process_time()
        for _ in range(20000):
            pass
    return "done"


def in_judge(f):
    return judge.limited(100, f)


def in_a_path(f):
    r, message = judge.limited(100, lambda: proofs.per_path([{"k": 0}], lambda p: (f(), "")))
    assert message is None
    return (r[0][0], None) if r[0][0] else (None, r[0][1])


def in_a_step(f):
    r, why = sp.timed({}, "x", f, 100)
    assert why is None or why.cause == wiring.MEMORY
    return r, why


def in_a_check(f):
    r = judge_join.attempt(f)
    return (r, None) if r == "done" else (None, r["reason"].removeprefix("the check stopped: ") if r["verdict"] == "UNKNOWN" else r)


ALL = pytest.mark.parametrize("run", [in_judge, in_a_path, in_a_step, in_a_check])


@pytest.fixture
def small():
    """A soft limit of 200 MB above what we have now."""
    with clock.watched(soft=clock.resident() + 200 * MB):
        yield f"memory limit of {clock.size(clock.MEMORY.soft)} reached"
    assert signal.getitimer(clock.TICK[1])[0] == 0


# the limit ------------------------------------------------------------------------------------------------------------
@ALL
def test_growing_is_stopped_and_the_next_one_is_unharmed(run, small):
    first = clock.resident()
    for _ in range(3):                                                       # also the third one starts low
        r, why = run(grow)
        assert r is None and str(why) == small
        assert clock.resident() < first + 60 * MB
        assert run(lambda: "done") == ("done", None)
    assert clock.MEMORY.owner is None and [signal.getitimer(t)[0] for _, t in clock.TIMERS] == [0, 0]


def test_below_the_limit_nothing_happens(small):
    assert in_judge(lambda: grow(50)) == ("done", None)
    assert in_judge(lambda: len([bytearray(b"x") * (50 * MB), signal.raise_signal(clock.TICK[0])])) == (2, None)       # a look for certain


def test_no_stop_outside_a_step(small):
    assert grow(300) == "done"
    look_above_the_limit()                                                   # the growth may end before a look sees it


def test_the_inner_step_is_stopped_and_the_outer_one_goes_on(small):
    got = judge.limited(100, lambda: (sp.timed({}, "x", grow, 100), "went on"))
    assert got == (((None, small), "went on"), None)


def test_a_search_keeps_what_it_found(small):
    def hunt():
        yield 0, {}
        yield 0, {}
        grow()
    found, message = judge.collect(hunt)
    assert message == small == found[0].cut and found[0].seen == 2


def test_a_check_that_met_a_misread_state_blocks(small):
    J = {}

    def check():
        J["misread"] = "our reading is not the C", {"rL": 1.0}
        grow()
    r = judge_join.attempt(check, J)
    assert r["verdict"] == "BLOCKED" and r["reason"].endswith(small)


CHILD = """
import resource, sys
resource.setrlimit(resource.RLIMIT_AS, (2 * 2**30, 2 * 2**30))
sys.path[:0] = [{here!r}, {above!r}]
import clock, judge, speeds, judge_join
clock.cap()
text = b"x"
with clock.watched():
    print(clock.limits())
    for f in (lambda: 1 << 10**12, lambda: text * 10**11):
        print(judge.limited(100, f))
        print(speeds.timed({{}}, "x", f, 100))
        print(judge_join.attempt(f))
        print(clock.resident() < 400 * 2**20)
    print(judge.limited(100, lambda: "next"))
"""


def test_one_long_call_into_c_ends_at_the_hard_limit():
    """The soft limit cannot stop it. In a child process, which gets 2 GB and keeps them: `cap` does not raise a limit."""
    r = subprocess.run([sys.executable, "-c", CHILD.format(here=HERE, above=os.path.dirname(HERE))], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    text = "memory limit of 2 GB reached: an allocation failed"
    head, *rows, last = r.stdout.splitlines()
    assert head == "{'soft': '1.33 GB', 'hard': '2 GB'}" and last == "('next', None)"
    assert rows == [f"(None, '{text}')", f"(None, '{text}')", f"{{'verdict': 'UNKNOWN', 'reason': 'the check stopped: {text}'}}", "True"] * 2


def test_the_numbers():
    """Four judges in 31 GB."""
    assert 4 * clock.HARD < 31 and clock.SHARE * clock.HARD == 4
    with clock.watched():
        assert clock.size(clock.MEMORY.soft) == "4 GB" or resource.getrlimit(resource.RLIMIT_AS)[0] < 6 * clock.GB


# caches ---------------------------------------------------------------------------------------------------------------
def test_the_caches_are_dropped_whole(small):
    kept, data = clock.Cache(), {"an input": 1}
    kept[1] = 2
    reals.MEMO["x"] = 1
    textbook.root(2, 1, 3)
    assert in_judge(grow) == (None, small)
    assert not kept and not reals.MEMO and textbook.root.cache_info().currsize == 0 and data


def test_the_caches_are_dropped_when_a_step_begins_high(small):
    kept = clock.Cache()
    kept[1] = bytearray(b"x") * (clock.resident() * 2)
    clock.MEMORY.soft = clock.resident() * 1.5
    assert in_judge(lambda: len(kept)) == (0, None)


@ALL
def test_a_proof_near_the_limit_may_depend_on_what_came_before(run, small):
    """It needs 150 of the 200 MB that are left. Caches of earlier steps change nothing. Data of earlier steps do: the proof
    is stopped, which is UNKNOWN and nothing else. PROPERTIES.md has the same on a real proof."""
    def proof():
        held, end = bytearray(b"x") * (150 * MB), time.process_time() + 0.5        # long enough for a look at the memory
        while time.process_time() < end:
            pass
        return "done" if held else None
    assert run(proof) == ("done", None)
    kept, data = clock.Cache(), []
    assert run(lambda: kept.setdefault(1, bytearray(b"x") * (100 * MB)) and "done") == ("done", None)
    assert run(proof) == ("done", None) and not kept
    assert run(lambda: data.append(bytearray(b"x") * (100 * MB)) or "done") == ("done", None)
    r, why = run(proof)
    assert r is None and str(why) == small and data
    data.clear()
    assert run(proof) == ("done", None)


# a real proof, stopped in the middle ----------------------------------------------------------------------------------
def plain(r):
    return {n: {k: v for k, v in x.items() if k not in ("seconds", "peak_memory_mb")} for n, x in r["verdicts"].items()}


def look_above_the_limit():
    """The tick of the timer, now, with a limit below what we have: `_look` raises in the step that called this. No other look sees
    this limit, so how long a step takes does not matter. A tick of the timer itself in here stops at the same place."""
    soft = clock.MEMORY.soft
    try:
        clock.MEMORY.soft = 1
        signal.raise_signal(clock.TICK[0])
    finally:
        clock.MEMORY.soft = soft


def with_a_stop(tmp_path, monkeypatch, module, name, after=False):
    """(the verdicts of a direction, the same with a stop where `name` of the module is first called, the texts of the stops).
    The first call in the proof of H3 counts or, with `after`, the first one when that proof has finished."""
    m, proof, step, stopped, texts, armed = mapping.load(MAP), proofs.h3, getattr(module, name), clock.stopped, [], []
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()

    def h3(S, *extra):
        if extra:                                                # the proof of H1 is this one with a fact more
            return proof(S, *extra)
        armed.extend([1] * (not after))
        r = proof(S)
        armed[:] = [1] * after
        return r

    def first(*args):
        if armed:
            armed.clear()
            look_above_the_limit()
        return step(*args)

    def noted(e):
        texts.append(stopped(e))
        return texts[-1]
    with clock.watched():
        good = judge.judge_direction(m, 0, tmp_path / "a")
        monkeypatch.setattr(proofs, "h3", h3)
        monkeypatch.setattr(module, name, first)
        monkeypatch.setattr(clock, "stopped", noted)
        cut = judge.judge_direction(m, 0, tmp_path / "b")
    return plain(good), plain(cut), [t for t in texts if t]


def test_what_comes_after_a_stopped_proof_is_the_same(tmp_path, monkeypatch):
    good, cut, texts = with_a_stop(tmp_path, monkeypatch, proofs, "outside")         # its first path has its values by then
    assert texts == ["memory limit of 9.31e-10 GB reached"]
    rest_on_it = {n for n in good if good[n] != cut[n]}
    assert "H3" in rest_on_it and rest_on_it <= {"H3", "H4", "H5", "H7", "H9 density", "H9 energy", "H10"}
    assert good["H3"]["verdict"] == good["H4"]["verdict"] == "VERIFIED" and all(cut[n]["verdict"] == "UNKNOWN" for n in rest_on_it)
    assert "memory limit of" in cut["H3"]["reason"]
    assert good["H3"]["paths"].keys() == cut["H3"]["paths"].keys()                    # none is left out
    assert all(x["tested"] == good["H3"]["paths"][k]["tested"] for k, x in cut["H3"]["paths"].items() if "tested" in x)     # the search ran
    assert any(x.get("tested") for x in cut["H3"]["paths"].values())


def test_a_stop_in_the_search_after_a_proof_leaves_the_proof(tmp_path, monkeypatch):
    good, cut, texts = with_a_stop(tmp_path, monkeypatch, hunts, "h3_at", after=True)
    assert texts == ["memory limit of 9.31e-10 GB reached"]
    assert good["H3"]["verdict"] == "VERIFIED" and "notes" not in good["H3"]
    assert cut == {**good, "H3": {**good["H3"], "notes": [f"search for witnesses: {texts[0]}"]}}


def test_a_stop_outside_every_step_ends_the_direction(monkeypatch):
    m = {"sha256": "", "build": None, "notes": [], "directions": [0, 1]}
    monkeypatch.setattr(judge, "mapping", types.SimpleNamespace(load=lambda p: m))
    monkeypatch.setattr(judge.wiring, "audited_flags", lambda m: [])

    def direction(m, d, build, memory):
        if d == 0:
            raise MemoryError
        return {"direction": d, "verdicts": {}}
    monkeypatch.setattr(judge, "judge_direction", direction)
    first, second = judge.judge("x.json")["directions"]
    assert set(first["verdicts"]) == set(judge.TITLES) and second["verdicts"] == {}
    assert all(x["verdict"] == "UNKNOWN" and x["reason"].startswith("memory limit of ") for x in first["verdicts"].values())


# the record -----------------------------------------------------------------------------------------------------------
def keys(x):
    if isinstance(x, dict):
        yield from x
        x = list(x.values())
    for y in x if isinstance(x, list) else ():
        yield from keys(y)


def test_a_judge_that_is_killed_leaves_its_record_so_far(tmp_path):
    out, log = tmp_path / "out.json", tmp_path / "log"
    with open(log, "w") as f:
        p = subprocess.Popen([sys.executable, os.path.join(HERE, "judge.py"), MAP, str(out)], stderr=f, stdout=f)
        try:
            end = time.monotonic() + 1500
            while time.monotonic() < end and p.poll() is None:
                if out.exists() and "provisional verdict" in (text := out.read_text()) and len(json.loads(text)["in progress"]["verdicts"]) > 2:
                    break
                time.sleep(0.05)
        finally:
            p.send_signal(signal.SIGKILL)
            p.wait()
    assert p.returncode == -signal.SIGKILL, log.read_text()[-2000:]
    r = json.loads(out.read_text())
    assert r["complete"] is False and "directions" not in r and "verdict" not in set(keys(r))
    assert {"H8", "H3", "H1"} <= set(r["in progress"]["verdicts"]) and "(ii-a)" in r["in progress"]["joining"]
    assert "direction 0: V5" in r["open"] and "direction 1" in r["open"] and "direction 0: H3" not in r["open"]
    hard = min(clock.HARD * clock.GB, clock.allowed() or 2**60)                # these tests may run under a smaller limit
    assert r["memory_limits"] == {"soft": clock.size(clock.SHARE * hard), "hard": clock.size(hard)}
    assert r["in progress"]["verdicts"]["H3"]["peak_memory_mb"] > 10
    assert "direction 0, H3: " in log.read_text()
    for reader in (records.read, lambda p: fields_check.main([p]), lambda p: judge.summary(json.loads(open(p).read()))):
        with pytest.raises(records.Incomplete, match="not complete"):
            reader(str(out))


def test_who_reads_a_record(tmp_path):
    path = tmp_path / "r.json"
    records.write(path, {"directions": []})
    assert records.read(path) == {"directions": []}                          # an old one, without the key
    records.write(path, {"directions": [], "complete": True})
    assert records.read(path)["complete"]
    for x in (False, None, "yes", 0):
        records.write(path, {"directions": [], "complete": x})
        with pytest.raises(records.Incomplete):
            records.read(path)


def test_a_write_that_fails_leaves_the_old_file(tmp_path):
    class Bad:
        def __str__(self):
            raise ValueError
    path = tmp_path / "r.json"
    records.write(path, {"a": 1})
    with pytest.raises(ValueError):
        records.write(path, {"a": 2, "b": Bad()})
    assert records.read(path) == {"a": 1}


# the cause of the growth we met: the power of a root whose index has 17 digits -----------------------------------------
def test_iroot_is_the_whole_part_of_the_root():
    for k in range(1, 14):
        for n in range(3000):
            r = textbook.iroot(n, k)
            assert r**k <= n < (r + 1) ** k


def test_the_rational_root_is_found_or_there_is_none():
    for q in range(1, 9):
        powers = {k**q: k for k in range(1, 400)}
        for n in range(1, 400):
            assert reals.rational_root(Q(n), q) == powers.get(n)
        assert reals.rational_root(Q(2**q, 3**q), q) == Q(2, 3)


@pytest.mark.parametrize("k", [10**6, 33333333333333334])
def test_no_power_is_computed_for_a_root_with_a_long_index(k):
    """(g-1)/(2g) for g = 1.6666666666666667, read as a decimal number, has such an index."""
    t = time.process_time()
    assert textbook.iroot(5, k) == 1 and textbook.iroot(2**60, k) == 1 and textbook.iroot(0, k) == 0
    assert reals.rational_root(Q(5, 3), k) is None and reals.rational_root(Q(1), k) == 1
    assert abs(textbook.root(Q(5), k // 5, k) - Q(5 ** (k // 5 / k))) < 1e-12
    assert time.process_time() - t < 1


# planted mistakes: the tests above catch them ----------------------------------------------------------------------------
def test_a_limit_that_is_ignored_is_caught(small, monkeypatch):
    monkeypatch.setattr(clock.MEMORY, "soft", 1000 * clock.GB)
    for run in (in_judge, in_a_path, in_a_step, in_a_check):
        with pytest.raises(AssertionError):
            test_growing_is_stopped_and_the_next_one_is_unharmed(run, small)


def test_a_stopped_proof_that_counts_as_proved_is_caught(tmp_path, monkeypatch):
    class Proved(judge.Unproved):
        def __getitem__(self, k):
            return True, ""

        def get(self, k, default=None):
            return True, ""
    monkeypatch.setattr(judge, "Unproved", Proved)
    monkeypatch.setattr(proofs, "per_path", lambda paths, f: {p["k"]: f(p) for p in paths})       # so that the whole proof is stopped
    with pytest.raises(AssertionError):
        test_what_comes_after_a_stopped_proof_is_the_same(tmp_path, monkeypatch)


def test_caches_that_are_kept_are_caught(small, monkeypatch):
    monkeypatch.setattr(clock, "drop", lambda: None)
    with pytest.raises(AssertionError):
        test_the_caches_are_dropped_whole(small)


def test_readers_that_take_every_record_are_caught(tmp_path, monkeypatch):
    monkeypatch.setattr(records, "check", lambda record, name="": record)
    with pytest.raises(pytest.fail.Exception):
        test_who_reads_a_record(tmp_path)


def test_a_record_that_is_written_in_place_is_caught(tmp_path, monkeypatch):
    def write(path, record):
        with open(path, "w") as f:
            json.dump(record, f, default=str)
    monkeypatch.setattr(records, "write", write)
    with pytest.raises(json.JSONDecodeError):
        test_a_write_that_fails_leaves_the_old_file(tmp_path)
