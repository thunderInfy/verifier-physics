"""Fast tests of the seeded-referee faithful prover (research/next-paper/seeded-referee/faithful/prover.py): RULES.md
section 5's route (one batch at 4000000, heartbeat failures once more at 8000000, solo runs after a wall-clock
BatchFailed, `timeout` for a solo one), the records, the cache file and its resume, and `rewrite.fixpoint` driven by
the prover. No Lean: a fake runner with leanrun.run's interface (it writes the `log=` error file and raises
leanrun.BatchFailed on chosen batches). The one real Lean run is PROVER_SMOKE.md, not a test.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FAITHFUL = ROOT / "research" / "next-paper" / "seeded-referee" / "faithful"


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


PR = _load("sr_faithful_prover", FAITHFUL / "prover.py")
TF = _load("sr_faithful_rules_tests", Path(__file__).resolve().parent / "test_seeded_faithful.py")
RW = TF.RW
M4, M8 = 4_000_000, 8_000_000


def hb_line(hb: int) -> str:
    return f"line 1: (deterministic) timeout at `whnf`, maximum number of heartbeats ({hb // 1000}) has been reached"


class FakeLean:
    """leanrun.run's interface. verdict(statement, heartbeats) -> "ok" | "reject" | "heartbeat"; batch_fails(names,
    heartbeats) -> False, True (the wall-clock guard) or a BatchFailed message. Records (heartbeats, names) per call
    and, at each call's start, what the cache file holds."""

    def __init__(self, verdict=lambda st, hb: "ok", batch_fails=lambda names, hb: False, cache_path=None):
        self.verdict, self.batch_fails, self.cache_path = verdict, batch_fails, cache_path
        self.calls: list[tuple[int, list[str]]] = []
        self.statements: list[str] = []
        self.cache_seen: list[dict | None] = []

    def __call__(self, items, heartbeats, timeout=None, log=None, stats=None):
        names = [n for n, _, _ in items]
        self.calls.append((heartbeats, names))
        self.statements += [st for _, st, _ in items]
        if self.cache_path is not None:
            self.cache_seen.append(json.loads(self.cache_path.read_text()) if self.cache_path.exists() else None)
        f = self.batch_fails(names, heartbeats)
        if f:
            raise PR.leanrun.BatchFailed(f if isinstance(f, str) else "timeout")
        out, errs = {}, {}
        for n, st, _ in items:
            v = self.verdict(st, heartbeats)
            out[n] = v == "ok"
            if v == "heartbeat":
                errs[n] = [hb_line(heartbeats)]
            elif v == "reject":
                errs[n] = ["line 2: unsolved goals"]
        if log is not None:
            log.write_text(json.dumps(errs))
        if stats is not None:
            stats["lean_files"] = 1
        return out


def obl(*names: str) -> list[dict]:
    return [{"name": n, "item": n.upper(), "base": "b", "site_key": f"F6-negate@{i}", "statement": f"st_{n}",
             "proof": "first | rfl"} for i, n in enumerate(names)]


def table(**v):
    """verdict from {name: verdict at 4M} or {name: (at 4M, at 8M)}; default ok."""
    def verdict(st, hb):
        x = v.get(st.removeprefix("st_"), "ok")
        return x if isinstance(x, str) else x[0 if hb == M4 else 1]
    return verdict


def by_name(pr) -> dict:
    return {r["name"]: r for r in pr.records}


# ---------------------------------------------------------------- section 5's route

def test_all_pass_is_one_call_at_4m():
    lean = FakeLean()
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c")) == {"a": True, "b": True, "c": True}
    assert lean.calls == [(M4, ["a", "b", "c"])]
    assert {(r["reason"], r["heartbeats"], tuple(r["errors"])) for r in pr.records} == {("proved", M4, ())}


def test_heartbeat_failure_retried_once_at_8m():
    lean = FakeLean(table(a=("heartbeat", "ok"), b=("heartbeat", "heartbeat"), c="ok", d=("heartbeat", "reject")))
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c", "d")) == {"a": True, "b": False, "c": True, "d": False}
    assert lean.calls == [(M4, ["a", "b", "c", "d"]), (M8, ["a", "b", "d"])]      # one batch, once
    r = by_name(pr)
    assert (r["a"]["reason"], r["a"]["heartbeats"]) == ("proved at 8000000", M8)
    assert (r["b"]["reason"], r["b"]["heartbeats"]) == ("heartbeat", M8)
    assert PR.is_heartbeat_error(r["b"]["errors"])
    assert (r["c"]["reason"], r["c"]["heartbeats"]) == ("proved", M4)
    assert (r["d"]["reason"], r["d"]["errors"]) == ("rejected", ["line 2: unsolved goals"])
    assert [a["heartbeats"] for a in r["b"]["attempts"]] == [M4, M8]


def test_other_rejection_never_retried():
    lean = FakeLean(table(a="reject"))
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b")) == {"a": False, "b": True}
    assert lean.calls == [(M4, ["a", "b"])]
    r = by_name(pr)["a"]
    assert (r["reason"], r["heartbeats"], r["errors"]) == ("rejected", M4, ["line 2: unsolved goals"])


def test_heartbeat_check_reads_every_error_line():
    assert PR.is_heartbeat_error(["line 3: unsolved goals", hb_line(M4)])
    assert not PR.is_heartbeat_error(["line 3: unsolved goals", "line 1: (kernel) deep recursion detected"])
    assert not PR.is_heartbeat_error([])


def test_batch_failed_goes_solo_then_timeout():
    """4M batch hits the guard: each alone at 4M; b alone hits it again (timeout); c alone fails with a heartbeat
    error and goes to the 8M batch."""
    lean = FakeLean(table(c=("heartbeat", "ok"), d="reject"),
                    batch_fails=lambda names, hb: len(names) > 1 and hb == M4 or names == ["b"])
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c", "d")) == {"a": True, "b": False, "c": True, "d": False}
    assert lean.calls == [(M4, ["a", "b", "c", "d"]), (M4, ["a"]), (M4, ["b"]), (M4, ["c"]), (M4, ["d"]),
                          (M8, ["c"])]
    r = by_name(pr)
    assert (r["b"]["reason"], r["b"]["heartbeats"], r["b"]["result"]) == ("timeout", M4, False)
    assert (r["c"]["reason"], r["c"]["heartbeats"]) == ("proved at 8000000", M8)
    assert (r["d"]["reason"], r["a"]["reason"]) == ("rejected", "proved")


def test_8m_batch_failed_goes_solo_at_8m():
    lean = FakeLean(table(a=("heartbeat", "ok"), b=("heartbeat", "heartbeat"), c=("heartbeat", "ok")),
                    batch_fails=lambda names, hb: hb == M8 and (len(names) > 1 or names == ["c"]))
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c")) == {"a": True, "b": False, "c": False}
    assert lean.calls == [(M4, ["a", "b", "c"]), (M8, ["a", "b", "c"]), (M8, ["a"]), (M8, ["b"]), (M8, ["c"])]
    r = by_name(pr)
    assert (r["c"]["reason"], r["c"]["heartbeats"]) == ("timeout", M8)
    assert (r["b"]["reason"], r["a"]["reason"]) == ("heartbeat", "proved at 8000000")


def test_single_obligation_batch_failed_is_timeout_at_once():
    lean = FakeLean(batch_fails=lambda names, hb: True)
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a")) == {"a": False}
    assert lean.calls == [(M4, ["a"])]
    assert by_name(pr)["a"]["reason"] == "timeout"


@pytest.mark.parametrize("msg", ["Lean not available: [Errno 2] lake", "Mathlib not built: run `lake exe cache get`"])
def test_missing_toolchain_is_no_result(tmp_path, msg):
    """No Lean ran: the call ends with the BatchFailed, nothing is recorded or cached (reading d)."""
    cache = tmp_path / "cache.json"
    lean = FakeLean(batch_fails=lambda names, hb: msg)
    pr = PR.make_prove(cache, runner=lean)
    with pytest.raises(PR.leanrun.BatchFailed, match=msg.split(":")[0]):
        pr(obl("a", "b"))
    assert pr.records == [] and PR.load_cache(cache) == {} and len(lean.calls) == 1


def test_unattributed_theorem_goes_solo_then_rejected():
    """Lean ran but leanrun could not attribute a theorem: solo runs; alone, the culprit is `rejected` with the
    message (reading d), the others are decided normally."""
    lean = FakeLean(batch_fails=lambda names, hb: "b" in names and "Lean did not reach b (no error of its own, "
                                                                     "no axiom report)")
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c")) == {"a": True, "b": False, "c": True}
    assert lean.calls == [(M4, ["a", "b", "c"]), (M4, ["a"]), (M4, ["b"]), (M4, ["c"])]
    r = by_name(pr)["b"]
    assert (r["reason"], r["heartbeats"]) == ("rejected", M4) and "Lean did not reach b" in r["errors"][0]


def test_answer_covers_exactly_the_names_sent():
    lean = FakeLean(table(a=("heartbeat", "ok"), b="reject"), batch_fails=lambda names, hb: names == ["c", "a", "b"])
    pr = PR.make_prove(None, runner=lean)
    got = pr(obl("c", "a", "b"))
    assert list(got) == ["c", "a", "b"] and all(isinstance(v, bool) for v in got.values())
    assert pr([]) == {}
    with pytest.raises(ValueError):
        pr(obl("a", "a"))

    def extra(items, heartbeats, timeout=None, log=None, stats=None):
        return {**{n: True for n, _, _ in items}, "zz": True}
    with pytest.raises(ValueError):
        PR.make_prove(None, runner=extra)(obl("a"))


def test_log_dir_records(tmp_path):
    lean = FakeLean(table(a=("heartbeat", "ok"), b="reject", c=("heartbeat", "heartbeat")),
                    batch_fails=lambda names, hb: names == ["d"])
    pr = PR.make_prove(None, runner=lean, log_dir=tmp_path / "log")
    pr(obl("a", "b", "c", "d"))
    dec = [json.loads(x) for x in (tmp_path / "log" / "decisions.jsonl").read_text().splitlines()]
    assert sorted(d["name"] for d in dec) == ["a", "b", "c", "d"]
    assert {d["name"]: d["reason"] for d in dec} == {"a": "proved at 8000000", "b": "rejected", "c": "heartbeat",
                                                     "d": "proved"}
    assert all(d["reason"] in PR.REASONS and d["statement"] == f"st_{d['name']}" for d in dec)
    assert {d["name"]: d["item"] for d in dec}["a"] == "A"
    bat = [json.loads(x) for x in (tmp_path / "log" / "batches.jsonl").read_text().splitlines()]
    assert [(b["heartbeats"], b["n"], b["outcome"]) for b in bat] == [(M4, 4, "ran"), (M8, 2, "ran")]
    assert len(list((tmp_path / "log" / "errors").iterdir())) == 2
    # a second prover on the same log dir continues the batch numbering and appends
    pr2 = PR.make_prove(None, runner=FakeLean(), log_dir=tmp_path / "log")
    pr2(obl("e"))
    bat = [json.loads(x) for x in (tmp_path / "log" / "batches.jsonl").read_text().splitlines()]
    assert [b["batch"] for b in bat] == [1, 2, 3]


# ---------------------------------------------------------------- the cache file

def test_cache_file_rewritten_after_every_batch(tmp_path):
    cache = tmp_path / "cache.json"
    lean = FakeLean(table(a=("heartbeat", "ok"), b="reject", d=("heartbeat", "ok")),
                    batch_fails=lambda names, hb: hb == M4 and len(names) > 1 or names == ["c"],
                    cache_path=cache)
    pr = PR.make_prove(cache, runner=lean)
    assert pr(obl("a", "b", "c", "d")) == {"a": True, "b": False, "c": False, "d": True}
    # calls: 4M batch (guard), a, b, c (guard: timeout), d alone at 4M, then the 8M batch [a, d]
    assert [c for c in lean.calls] == [(M4, ["a", "b", "c", "d"]), (M4, ["a"]), (M4, ["b"]), (M4, ["c"]),
                                       (M4, ["d"]), (M8, ["a", "d"])]
    assert lean.cache_seen == [None, None, {}, {"st_b": False}, {"st_b": False, "st_c": False},
                               {"st_b": False, "st_c": False}]
    assert PR.load_cache(cache) == {"st_a": True, "st_b": False, "st_c": False, "st_d": True}
    assert [p.name for p in tmp_path.iterdir()] == ["cache.json"]          # no temp file left
    # a new prover keeps what the file holds when it writes
    pr2 = PR.make_prove(cache, runner=FakeLean())
    pr2(obl("e"))
    assert PR.load_cache(cache) == {"st_a": True, "st_b": False, "st_c": False, "st_d": True, "st_e": True}


def test_load_cache(tmp_path):
    assert PR.load_cache(None) == {} and PR.load_cache(tmp_path / "none.json") == {}
    (tmp_path / "bad.json").write_text('{"x": 1}')
    with pytest.raises(ValueError):
        PR.load_cache(tmp_path / "bad.json")


def _fails(st: str) -> str:
    """The fake Lean's verdict at 4M by statement hash: ~1/4 rejected, ~1/8 heartbeat then ok, ~1/16 heartbeat at
    both budgets."""
    h = int(hashlib.sha256(st.encode()).hexdigest()[:2], 16)
    if h < 64:
        return "reject"
    if h < 96:
        return "heartbeat-ok"
    if h < 112:
        return "heartbeat"
    return "ok"


def _verdict(st: str, hb: int) -> str:
    v = _fails(st)
    if v == "heartbeat-ok":
        return "heartbeat" if hb == M4 else "ok"
    return v


def _final(st: str) -> bool:
    return _fails(st) in ("ok", "heartbeat-ok")


def test_fixpoint_resume_from_cache_file(tmp_path):
    """A run that crashes at its third Lean call, resumed with load_cache: no decided statement is sent again, and
    the result is the uninterrupted run's."""
    bases = TF._mixed_bases()
    ref_lean = FakeLean(_verdict)
    ref, ref_failed, ref_cache = RW.fixpoint(bases, PR.make_prove(None, runner=ref_lean))
    cache = tmp_path / "cache.json"
    first = FakeLean(_verdict)

    def crashing(items, heartbeats, timeout=None, log=None, stats=None):
        if len(first.calls) == 2:
            raise RuntimeError("machine went away")
        return first(items, heartbeats, timeout=timeout, log=log, stats=stats)
    with pytest.raises(RuntimeError, match="went away"):
        RW.fixpoint(bases, PR.make_prove(cache, runner=crashing))
    decided = PR.load_cache(cache)
    assert decided and len(first.calls) == 2
    lean = FakeLean(_verdict)
    res, failed, cache_out = RW.fixpoint(bases, PR.make_prove(cache, runner=lean), cache=PR.load_cache(cache))
    assert (TF._dump(res), failed, cache_out) == (TF._dump(ref), ref_failed, ref_cache)
    assert not set(lean.statements) & set(decided)                           # nothing decided is resent
    assert len(lean.calls) < len(ref_lean.calls)
    assert PR.load_cache(cache) == ref_cache


# ---------------------------------------------------------------- end to end with rewrite.fixpoint

def test_fixpoint_with_prover_equals_select_of_its_failed_set(tmp_path):
    bases = TF._mixed_bases()
    lean = FakeLean(_verdict, batch_fails=lambda names, hb: hb == M4 and len(names) > 20)
    pr = PR.make_prove(tmp_path / "c.json", runner=lean, log_dir=tmp_path / "log")
    res, failed, cache = RW.fixpoint(bases, pr)
    assert failed and TF._dump(res) == TF._dump(RW.select(bases, failed=failed))
    assert all(cache[st] == _final(st) for st in cache)
    assert PR.load_cache(tmp_path / "c.json") == cache
    assert {r["reason"] for r in pr.records} == {"proved", "proved at 8000000", "rejected", "heartbeat"}
    assert len(lean.calls[0][1]) > 20 and all(len(ns) == 1 for _, ns in lean.calls[1:len(lean.calls[0][1]) + 1])
    rec = {r["statement"]: r for r in pr.records}
    assert set(rec) == set(cache) and all(rec[st]["result"] == cache[st] for st in cache)
    assert all(cache[o["statement"]] for o in RW.obligations(res, bases))     # every selected rewrite proved


def test_cli_with_fake_runner(tmp_path):
    bases = TF._mixed_bases()
    (tmp_path / "bases.json").write_text(json.dumps(bases, ensure_ascii=False))
    argv = ["--bases", str(tmp_path / "bases.json"), "--out", str(tmp_path / "items.json"), "--cache",
            str(tmp_path / "cache.json"), "--log-dir", str(tmp_path / "log")]
    lean = FakeLean(_verdict)
    assert PR.main(argv, runner=lean) == 0
    out = json.loads((tmp_path / "items.json").read_text())
    assert TF._dump(out["selection"]) == TF._dump(RW.select(bases, failed=out["failed"]))
    pf = out["per_family"]
    assert sum(v["failed"] for v in pf.values()) == len(out["failed"]) > 0
    assert sum(v["proved"] for v in pf.values()) == len(RW.obligations(out["selection"], bases))
    # resumed from its cache: no Lean call at all
    lean2 = FakeLean(_verdict)
    assert PR.main(argv, runner=lean2) == 0 and lean2.calls == []
    assert json.loads((tmp_path / "items.json").read_text())["failed"] == out["failed"]


# ---------------------------------------------------------------- the heartbeat message

def test_heartbeat_constant_matches_the_smoke_run():
    """HEARTBEAT_ERROR is in the heartbeat error line the real Lean run printed (PROVER_SMOKE.md), and the budgets
    are section 5's."""
    assert PR.HEARTBEAT_ERROR == "maximum number of heartbeats"
    assert (PR.HEARTBEATS, PR.RETRY_HEARTBEATS) == (4_000_000, 8_000_000)
    assert PR.HEARTBEATS == PR.leanrun.HEARTBEATS
    smoke = (FAITHFUL / "PROVER_SMOKE.md").read_text()
    lines = re.findall(r"^    (line \d+: .*heartbeats.*)$", smoke, flags=re.M)
    assert lines and all(PR.is_heartbeat_error([ln]) for ln in lines)
