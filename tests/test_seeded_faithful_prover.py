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


# Lean prints a kernel timeout as `<file>:L:C: error: (kernel) deterministic timeout` (Lean/Message.lean l.810, no
# error name), on the theorem's first line; leanrun's _own_errors turns that into this line (READINGS.md, reading a).
KERNEL_LINE = "line 1: (kernel) deterministic timeout"


class FakeLean:
    """leanrun.run's interface. verdict(statement, heartbeats) -> "ok" | "reject" | "heartbeat" | "silent";
    batch_fails(names,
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
            self.cache_seen.append(json.loads(self.cache_path.read_text())["results"] if self.cache_path.exists()
                                   else None)
        f = self.batch_fails(names, heartbeats)
        if f:
            raise PR.leanrun.BatchFailed(f if isinstance(f, str) else "timeout")
        out, errs = {}, {}
        for n, st, _ in items:
            v = self.verdict(st, heartbeats)
            out[n] = v == "ok"
            if v == "heartbeat":
                errs[n] = [hb_line(heartbeats)]
            elif v == "kernel":                        # the kernel's heartbeat error (reading a, widened)
                errs[n] = [KERNEL_LINE]
            elif v == "both":                          # the elaborator's phrase and the kernel line
                errs[n] = [KERNEL_LINE, hb_line(heartbeats)]
            elif v == "reject":
                errs[n] = ["line 2: unsolved goals"]
            elif v == "silent":                        # rejected, no error line: leanrun's placeholder only
                errs[n] = [PR.LEANRUN_NO_ERROR]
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
    assert PR.is_heartbeat_error(["line 3: unsolved goals", KERNEL_LINE])
    assert not PR.is_heartbeat_error(["line 3: unsolved goals", "line 1: (kernel) deep recursion detected"])
    assert not PR.is_heartbeat_error(["line 1: (kernel) excessive memory consumption detected"])
    assert not PR.is_heartbeat_error([])
    assert PR.retry_cause([KERNEL_LINE]) == PR.KERNEL_RETRY
    assert PR.retry_cause([hb_line(M4)]) == PR.retry_cause([KERNEL_LINE, hb_line(M4)]) == PR.TO_8M
    assert PR.retry_cause(["line 2: unsolved goals"]) is None


def test_kernel_line_as_leanrun_parses_it():
    """The line Lean prints for a kernel timeout (Message.lean l.810, plain `error:`, on the theorem's first line),
    read by the harness's own _own_errors, is KERNEL_LINE, and counts as a heartbeat error; the check reads the
    message text, so a coded prefix would match too."""
    log = "/tmp/batch.lean:41:8: error: (kernel) deterministic timeout\n"
    assert PR.leanrun._own_errors(log, 41, 45) == [KERNEL_LINE]
    assert PR.retry_cause(PR.leanrun._own_errors(log, 41, 45)) == PR.KERNEL_RETRY
    assert PR.retry_cause(["line 1: error(lean.x): (kernel) deterministic timeout"]) == PR.KERNEL_RETRY


def test_kernel_timeout_retried_once_at_8m(tmp_path):
    """Reading a, widened 2026-12-16: a kernel timeout at 4M goes to the 8M batch with the elaborator's heartbeat
    failures; proved there -> proved at 8M; a kernel timeout again at 8M is final (`heartbeat`); both lines on one
    obligation count under heartbeat_to_8M only. The cause is on the call line and the decision records."""
    lean = FakeLean(table(a=("kernel", "ok"), b=("kernel", "kernel"), c=("both", "ok"), d="reject", e="ok"))
    log = tmp_path / "log"
    pr = PR.make_prove(None, runner=lean, log_dir=log)
    assert pr(fobl(a="F1@0>lhs", b="F1@1>rhs", c="F2-swap@1", d="F3-name@1", e="F4@0")) == \
        {"a": True, "b": False, "c": True, "d": False, "e": True}
    assert lean.calls == [(M4, ["a", "b", "c", "d", "e"]), (M8, ["a", "b", "c"])]        # one batch, once
    r = by_name(pr)
    assert (r["a"]["reason"], r["a"]["heartbeats"], r["a"]["retry_cause"]) == ("proved at 8000000", M8,
                                                                                 PR.KERNEL_RETRY)
    assert (r["b"]["reason"], r["b"]["heartbeats"], r["b"]["result"]) == ("heartbeat", M8, False)
    assert r["b"]["errors"] == [KERNEL_LINE] and [a["heartbeats"] for a in r["b"]["attempts"]] == [M4, M8]
    assert (r["c"]["reason"], r["c"]["retry_cause"]) == ("proved at 8000000", PR.TO_8M)
    assert (r["d"]["reason"], r["d"]["retry_cause"], r["e"]["retry_cause"]) == ("rejected", None, None)
    bat = PR.read_jsonl(log / "batches.jsonl")
    assert "retry_causes" not in bat[0]
    assert (bat[1]["trigger"], bat[1]["retry_causes"]) == (PR.TO_8M, [PR.KERNEL_RETRY, PR.KERNEL_RETRY, PR.TO_8M])
    assert PR.path_counts(log)["per_family"] == _want(F1__kernel_heartbeat_retry=2, F2__heartbeat_to_8M=1)


def test_kernel_timeout_single_counters(tmp_path):
    """One kernel timeout: kernel_heartbeat_retry 1, heartbeat_to_8M 0; then one obligation with both lines:
    heartbeat_to_8M 1, kernel_heartbeat_retry 0."""
    PR.make_prove(None, runner=FakeLean(table(a=("kernel", "ok"))), log_dir=tmp_path / "k")(fobl(a="F5-and@1.0"))
    assert PR.path_counts(tmp_path / "k")["per_family"] == _want(F5__kernel_heartbeat_retry=1)
    PR.make_prove(None, runner=FakeLean(table(a=("both", "both"))), log_dir=tmp_path / "b")(fobl(a="F5-and@1.0"))
    assert PR.path_counts(tmp_path / "b")["per_family"] == _want(F5__heartbeat_to_8M=1)


def test_kernel_timeout_alone_after_batchfailed_goes_to_8m(tmp_path):
    """Reading b's fallbacks hold for the kernel line: the 4M batch hits the guard, a alone times out in the kernel
    and goes to the 8M batch; the 8M batch of one hits the guard: timeout (reading c)."""
    lean = FakeLean(table(a=("kernel", "ok")), batch_fails=lambda ns, hb: len(ns) > 1 or hb == M8)
    pr = PR.make_prove(None, runner=lean, log_dir=tmp_path / "log")
    assert pr(fobl(a="F6-negate@1.0", b="F6-negate@2.0")) == {"a": False, "b": True}
    assert lean.calls == [(M4, ["a", "b"]), (M4, ["a"]), (M4, ["b"]), (M8, ["a"])]
    r = by_name(pr)["a"]
    assert (r["reason"], r["heartbeats"], r["retry_cause"]) == ("timeout", M8, PR.KERNEL_RETRY)
    assert PR.path_counts(tmp_path / "log")["per_family"] == _want(F6__batchfailed_to_solo=2,
                                                                   F6__kernel_heartbeat_retry=1, F6__solo_timeout=1)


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
    assert all(d["pin"] == PR.pin() and d["silent"] is False for d in dec)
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
    (tmp_path / "bad.json").write_text(json.dumps({"pin": PR.pin(), "results": {"x": 1}}))
    with pytest.raises(ValueError):
        PR.load_cache(tmp_path / "bad.json")


# ---------------------------------------------------------------- the pin

SCHEME_KEY = "lean/PhysVerify/Scheme.lean"
HARTEN_KEY = "lean/PhysVerify/Harten.lean"
BACKEND_KEY = "physverify/lean_backend.py"
LEANRUN_KEY = "research/next-paper/seeded-referee/harness/leanrun.py"
PROVER_KEY = "research/next-paper/seeded-referee/faithful/prover.py"


def _lean_fixture(d: Path, toolchain="leanprover/lean4:v9.9.9", rev="abc123", scheme="-- a module\n") -> Path:
    d.mkdir(parents=True, exist_ok=True)
    (d / "lean-toolchain").write_text(toolchain + "\n")
    (d / "lake-manifest.json").write_text(json.dumps(
        {"version": "1.1.0", "packages": [{"name": "plausible", "rev": "fff"}, {"name": "mathlib", "rev": rev},
                                          {"name": "aesop", "rev": "eee"}]}))
    (d / "PhysVerify").mkdir(exist_ok=True)
    (d / "PhysVerify" / "Scheme.lean").write_text(scheme)
    return d


def _pre_sha(hb: int) -> str:
    return hashlib.sha256(PR.leanrun.preamble(hb).encode()).hexdigest()


def _file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_pin_reads_the_lean_files(tmp_path):
    lean = _lean_fixture(tmp_path / "lean")
    p = PR.pin(lean)
    assert p == {"toolchain": "leanprover/lean4:v9.9.9", "mathlib": "abc123",
                 "preamble_sha256": {"4000000": _pre_sha(M4), "8000000": _pre_sha(M8)},
                 "sources_sha256": {SCHEME_KEY: hashlib.sha256(b"-- a module\n").hexdigest(),
                                    BACKEND_KEY: _file_sha(ROOT / BACKEND_KEY),
                                    LEANRUN_KEY: _file_sha(ROOT / LEANRUN_KEY),
                                    PROVER_KEY: _file_sha(ROOT / PROVER_KEY)}}
    assert set(p) == set(PR.PIN_FIELDS) and p["preamble_sha256"]["4000000"] != p["preamble_sha256"]["8000000"]
    (lean / "lake-manifest.json").write_text(json.dumps({"packages": [{"name": "aesop", "rev": "eee"}]}))
    with pytest.raises(ValueError, match="mathlib"):
        PR.pin(lean)


def test_pin_default_dir_is_lean_backends(tmp_path, monkeypatch):
    from physverify import lean_backend
    assert PR.lean_dir() == Path(lean_backend.LEAN_DIR)
    monkeypatch.setattr(lean_backend, "LEAN_DIR", _lean_fixture(tmp_path / "lean", rev="def456"))
    assert PR.pin()["mathlib"] == "def456"


def test_pin_on_the_repo_is_lemmas_checks():
    """pin() on this repository gives the toolchain and Mathlib rev that LEMMAS_CHECK.md records."""
    text = (FAITHFUL / "LEMMAS_CHECK.md").read_text()
    tc = re.search(r"^- Lean toolchain \(`lean/lean-toolchain`\): `([^`]+)`", text, flags=re.M)
    mr = re.search(r"^- Mathlib rev \(`lean/lake-manifest.json`\): `([0-9a-f]{40})`", text, flags=re.M)
    assert tc and mr
    p = PR.pin()
    assert (p["toolchain"], p["mathlib"]) == (tc.group(1), mr.group(1))
    assert p["preamble_sha256"] == {"4000000": _pre_sha(M4), "8000000": _pre_sha(M8)}


def test_pin_sources_on_the_repo():
    """sources_sha256 on this repository: the five files, keyed by repository-relative path, found through
    lean_backend.LEAN_DIR, lean_backend.__file__, leanrun.__file__ and prover.__file__. (PROVER_SMOKE.md records them
    for its tree; not compared here, so that a later edit of lean_backend.py or prover.py fails no test, only the old
    caches.)"""
    from physverify import lean_backend
    p = PR.pin()
    assert PR.HARNESS_MODULES == (PR.leanrun.MODULE,) == ("PhysVerify.Scheme",)
    assert set(p["sources_sha256"]) == {SCHEME_KEY, HARTEN_KEY, BACKEND_KEY, LEANRUN_KEY,    # Scheme imports Harten
                                        PROVER_KEY}
    assert all(p["sources_sha256"][k] == _file_sha(ROOT / k) for k in p["sources_sha256"])
    src = PR.sources()
    assert src[SCHEME_KEY] == Path(lean_backend.LEAN_DIR) / "PhysVerify" / "Scheme.lean"
    assert src[HARTEN_KEY] == Path(lean_backend.LEAN_DIR) / "PhysVerify" / "Harten.lean"
    assert src[BACKEND_KEY] == Path(lean_backend.__file__).resolve()
    assert src[LEANRUN_KEY] == Path(PR.leanrun.__file__).resolve()
    assert src[PROVER_KEY] == Path(PR.__file__).resolve() == FAITHFUL / "prover.py"
    assert not any(k.startswith("/") or ".." in k for k in src)


def test_pin_follows_imports_transitively(tmp_path):
    """Scheme imports A (after comments and Mathlib imports), A imports Sub.B; Mathlib imports, a commented-out
    import and an `import` after the header are not followed. All three local files are pinned; editing B, two
    imports away, refuses the cache. A followed import with no file is an error."""
    lean = _lean_fixture(tmp_path / "lean", scheme="import Mathlib.Data.Real.Basic\n-- local\nimport PhysVerify.A\n"
                         "/- import PhysVerify.Gone -/\n-- import PhysVerify.Gone\n\n/-! doc -/\nnamespace X\n"
                         "import PhysVerify.Gone\n")
    (lean / "PhysVerify" / "A.lean").write_text("module\n\npublic import PhysVerify.Sub.B\nimport Mathlib.Tactic.Ring\n"
                                               "theorem t : True := trivial\n")
    (lean / "PhysVerify" / "Sub").mkdir()
    (lean / "PhysVerify" / "Sub" / "B.lean").write_text("import PhysVerify.A\n-- B\n")     # a cycle is fine
    a_key, b_key = "lean/PhysVerify/A.lean", "lean/PhysVerify/Sub/B.lean"
    assert set(PR.lean_modules(lean)) == {SCHEME_KEY, a_key, b_key}
    p = PR.pin(lean)
    assert {k: v for k, v in p["sources_sha256"].items() if k.startswith("lean/")} == \
        {k: _file_sha(tmp_path / k) for k in (SCHEME_KEY, a_key, b_key)}
    cache = tmp_path / "cache.json"
    PR.make_prove(cache, runner=FakeLean(), pin=p)(obl("a"))
    (lean / "PhysVerify" / "Sub" / "B.lean").write_text("import PhysVerify.A\n-- B, edited\n")
    now = PR.pin(lean)
    assert PR.pin_diff(p, now) == ["sources_sha256"]
    with pytest.raises(PR.PinMismatch, match="sources_sha256"):
        PR.make_prove(cache, runner=FakeLean(), pin=now)
    (lean / "PhysVerify" / "Sub" / "B.lean").write_text("import PhysVerify.Missing\n")
    with pytest.raises(ValueError, match="PhysVerify.Missing"):
        PR.pin(lean)


def test_cache_round_trip_same_pin_resumes(tmp_path):
    lean = _lean_fixture(tmp_path / "lean")
    p = PR.pin(lean)
    cache = tmp_path / "cache.json"
    bases = TF._mixed_bases()
    first = FakeLean(_verdict)
    res, failed, out = RW.fixpoint(bases, PR.make_prove(cache, runner=first, pin=p))
    data = json.loads(cache.read_text())
    assert set(data) == {"pin", "results"} and data["pin"] == p and data["results"] == out
    assert PR.load_cache(cache, p) == out
    again = FakeLean(_verdict)
    res2, failed2, out2 = RW.fixpoint(bases, PR.make_prove(cache, runner=again, pin=PR.pin(lean)),
                                      cache=PR.load_cache(cache, PR.pin(lean)))
    assert again.calls == [] and (TF._dump(res2), failed2, out2) == (TF._dump(res), failed, out)


@pytest.mark.parametrize("change", ["toolchain", "mathlib", "preamble", "scheme", "lean_backend", "leanrun",
                                    "prover"])
def test_changed_pin_refused(tmp_path, monkeypatch, change):
    lean = _lean_fixture(tmp_path / "lean")
    cache = tmp_path / "cache.json"
    PR.make_prove(cache, runner=FakeLean(), pin=PR.pin(lean))(obl("a", "b"))
    before = cache.read_text()
    if change == "toolchain":
        _lean_fixture(lean, toolchain="leanprover/lean4:v9.9.10")
    elif change == "mathlib":
        _lean_fixture(lean, rev="abc124")
    elif change == "preamble":
        real = PR.leanrun.preamble
        monkeypatch.setattr(PR.leanrun, "preamble", lambda hb: real(hb) + "theorem extra : True := trivial\n")
    elif change == "scheme":
        _lean_fixture(lean, scheme="-- a module, one comment more\n")
    else:                                  # the same file read with one byte more, as an edit would leave it
        key = {"lean_backend": BACKEND_KEY, "leanrun": LEANRUN_KEY, "prover": PROVER_KEY}[change]
        real_sha = PR._sha256_file
        monkeypatch.setattr(PR, "_sha256_file", lambda p: real_sha(p) if not str(p).endswith(key)
                            else hashlib.sha256(Path(p).read_bytes() + b"\n").hexdigest())
    field = {"preamble": "preamble_sha256"}.get(change, change)
    if change in ("scheme", "lean_backend", "leanrun", "prover"):
        field = "sources_sha256"
    now = PR.pin(lean)
    assert PR.pin_diff(json.loads(before)["pin"], now) == [field]
    with pytest.raises(PR.PinMismatch, match=field) as ex:
        PR.load_cache(cache, now)
    assert str(ex.value).count("file ") == 1                    # names that one field only
    lean_calls = FakeLean()
    with pytest.raises(PR.PinMismatch, match=field):
        PR.make_prove(cache, runner=lean_calls, pin=now)        # at construction, before any Lean call
    assert lean_calls.calls == [] and cache.read_text() == before


def test_pinless_old_format_refused(tmp_path, capsys):
    cache = tmp_path / "cache.json"
    cache.write_text(json.dumps({"st_a": True, "st_b": False}))
    with pytest.raises(PR.PinMismatch, match="no pin"):
        PR.load_cache(cache)
    with pytest.raises(PR.PinMismatch, match="no pin"):
        PR.make_prove(cache, runner=FakeLean())
    cache.write_text(json.dumps({"pin": PR.pin(), "results": {}, "st_a": True}))   # extra keys: not the format
    with pytest.raises(PR.PinMismatch):
        PR.load_cache(cache)
    # the CLI exits non-zero with the message, before any Lean call
    cache.write_text(json.dumps({"st_a": True}))
    (tmp_path / "bases.json").write_text(json.dumps(TF._mixed_bases(), ensure_ascii=False))
    lean = FakeLean()
    argv = ["--bases", str(tmp_path / "bases.json"), "--out", str(tmp_path / "items.json"), "--cache", str(cache),
            "--log-dir", str(tmp_path / "log")]
    assert PR.main(argv, runner=lean) != 0
    assert "no pin" in capsys.readouterr().err and lean.calls == [] and not (tmp_path / "items.json").exists()
    other = dict(PR.pin(), mathlib="0" * 40)
    cache.write_text(json.dumps({"pin": other, "results": {}}))
    assert PR.main(argv, runner=lean) != 0
    assert "mathlib" in capsys.readouterr().err and lean.calls == []


def test_log_records_carry_the_pin(tmp_path):
    p = PR.pin(_lean_fixture(tmp_path / "lean"))
    pr = PR.make_prove(None, runner=FakeLean(table(b="reject")), log_dir=tmp_path / "log", pin=p)
    pr(obl("a", "b"))
    dec = [json.loads(x) for x in (tmp_path / "log" / "decisions.jsonl").read_text().splitlines()]
    assert len(dec) == 2 and all(d["pin"] == p for d in dec) and all(r["pin"] == p for r in pr.records)


# ---------------------------------------------------------------- silent rejections (reading f)

def test_all_silent_batch_goes_solo():
    """Every obligation rejected, none with an error line: each alone at the same budget; alone, a silent one is
    `rejected` with silent true, the others are decided normally."""
    lean = FakeLean(lambda st, hb: "silent" if lean.calls[-1][1] != ["b"] and len(lean.calls[-1][1]) > 1
                    or st == "st_a" else "ok")
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a", "b", "c")) == {"a": False, "b": True, "c": True}
    assert lean.calls == [(M4, ["a", "b", "c"]), (M4, ["a"]), (M4, ["b"]), (M4, ["c"])]
    r = by_name(pr)
    assert (r["a"]["reason"], r["a"]["silent"], r["a"]["heartbeats"]) == ("rejected", True, M4)
    assert r["a"]["errors"] == [PR.LEANRUN_NO_ERROR]
    assert not r["b"]["silent"] and not r["c"]["silent"]
    assert [a["batch_size"] for a in r["a"]["attempts"]] == [1]       # the silent batch settled nothing


def test_all_silent_batch_at_8m_goes_solo_at_8m(tmp_path):
    lean = FakeLean(lambda st, hb: "heartbeat" if hb == M4 else ("silent" if len(lean.calls[-1][1]) > 1 else "ok"))
    pr = PR.make_prove(None, runner=lean, log_dir=tmp_path / "log")
    assert pr(obl("a", "b")) == {"a": True, "b": True}
    assert lean.calls == [(M4, ["a", "b"]), (M8, ["a", "b"]), (M8, ["a"]), (M8, ["b"])]
    bat = [json.loads(x) for x in (tmp_path / "log" / "batches.jsonl").read_text().splitlines()]
    assert [b["outcome"] for b in bat] == ["ran", "all silent", "ran", "ran"]


@pytest.mark.parametrize("other", ["reject", "heartbeat", "ok"])
def test_batch_with_one_error_line_or_proof_is_not_silent(other):
    """One obligation with a real error line (or proved): the batch stands; its silent rejections are decided there,
    rejected and marked silent."""
    lean = FakeLean(table(a="silent", b="silent", c=(other, "ok") if other == "heartbeat" else other))
    pr = PR.make_prove(None, runner=lean)
    got = pr(obl("a", "b", "c"))
    assert got["a"] is False and got["b"] is False and got["c"] is (other != "reject")
    assert lean.calls == [(M4, ["a", "b", "c"])] + ([(M8, ["c"])] if other == "heartbeat" else [])
    r = by_name(pr)
    assert all((r[n]["reason"], r[n]["silent"], r[n]["heartbeats"]) == ("rejected", True, M4) for n in "ab")
    assert r["c"]["silent"] is False


def test_silent_solo_recorded_silent():
    """A batch of one: no solo rerun; a silent rejection stays rejected (section 5), marked silent."""
    lean = FakeLean(table(a="silent"))
    pr = PR.make_prove(None, runner=lean)
    assert pr(obl("a")) == {"a": False}
    assert lean.calls == [(M4, ["a"])]
    r = by_name(pr)["a"]
    assert (r["reason"], r["silent"], r["result"]) == ("rejected", True, False)


def test_silent_lines():
    assert PR.is_silent([]) and PR.is_silent([PR.LEANRUN_NO_ERROR])
    assert not PR.is_silent(["line 2: unsolved goals"]) and not PR.is_silent([PR.LEANRUN_NO_ERROR, hb_line(M4)])


def test_leanrun_reports_a_dead_lean_as_silent_rejections(tmp_path, monkeypatch):
    """The real leanrun.run, with lean_backend's answer for a Lean killed before any output (non-zero exit, empty
    log: every theorem rejected, no log of its own): every name rejected, and its log= file holds only
    LEANRUN_NO_ERROR, which is what reading f reads as silent."""
    from physverify import lean_backend

    def dead(items, heartbeats, timeout):
        return {n: lean_backend.LeanResult(False, set(), "") for n, _, _ in items}, ""
    monkeypatch.setattr(PR.leanrun, "_one", dead)
    items = [(o["name"], o["statement"], o["proof"]) for o in obl("a", "b", "c")]
    log = tmp_path / "err.json"
    assert PR.leanrun.run(items, M4, log=log) == {"a": False, "b": False, "c": False}
    errs = json.loads(log.read_text())
    assert errs == {n: [PR.LEANRUN_NO_ERROR] for n in "abc"} and all(PR.is_silent(e) for e in errs.values())
    # and through the prover: the batch goes solo, each solo is silent
    pr = PR.make_prove(None, runner=PR.leanrun.run)
    assert pr(obl("a", "b")) == {"a": False, "b": False}
    assert [c["n"] for c in pr.calls] == [2, 1, 1] and all(r["silent"] for r in pr.records)


def test_cli_counts_silent_per_family(tmp_path, capsys):
    bases = TF._mixed_bases()
    (tmp_path / "bases.json").write_text(json.dumps(bases, ensure_ascii=False))
    argv = ["--bases", str(tmp_path / "bases.json"), "--out", str(tmp_path / "items.json"), "--cache",
            str(tmp_path / "cache.json"), "--log-dir", str(tmp_path / "log")]
    lean = FakeLean(lambda st, hb: "silent" if _fails(st) == "reject" else _verdict(st, hb))
    assert PR.main(argv, runner=lean) == 0
    out = json.loads((tmp_path / "items.json").read_text())
    dec = [json.loads(x) for x in (tmp_path / "log" / "decisions.jsonl").read_text().splitlines()]
    want = {f: sum(d["silent"] and PR.family_of(d["site_key"]) == f for d in dec) for f in RW.FAMILIES}
    assert out["silent_rejections"] == want and sum(want.values()) > 0 and out["pin"] == PR.pin()
    assert f"(total {sum(want.values())})" in capsys.readouterr().out
    # resumed: the counts still cover the first run's decisions
    assert PR.main(argv, runner=FakeLean(_verdict)) == 0
    assert json.loads((tmp_path / "items.json").read_text())["silent_rejections"] == want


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


# ---------------------------------------------------------------- per-path counters (READINGS.md)

ENV = "Lean not available: [Errno 2] lake"
NOT_REACHED = "Lean did not reach b (no error of its own, no axiom report)"


def fobl(**site_keys: str) -> list[dict]:
    """Obligations named by the keywords, each with its site key (its family)."""
    return [{"name": n, "item": n.upper(), "base": "b", "site_key": sk, "statement": f"st_{n}",
             "proof": "first | rfl"} for n, sk in site_keys.items()]


def _zero() -> dict:
    return {f: dict.fromkeys(PR.FAMILY_COUNTERS, 0) for f in RW.FAMILIES}


def _want(**nonzero) -> dict:
    """{family: {counter: n}} with every other counter 0; keys like F1__heartbeat_to_8M=1."""
    out = _zero()
    for k, v in nonzero.items():
        f, c = k.split("__")
        out[f][c] = v
    return out


def _silent_or_ok(lean, silent_alone):
    """All silent while more than one obligation is sent; alone, silent for `silent_alone`, else ok."""
    return lambda st, hb: "silent" if len(lean.calls[-1][1]) > 1 or st.removeprefix("st_") in silent_alone else "ok"


COUNTER_SCENARIOS = {
    # 4M: a heartbeat; the 8M batch proves it
    "heartbeat_to_8M": (dict(a="F1@0>lhs", b="F2-swap@1.1"), dict(a=("heartbeat", "ok")), lambda ns, hb: False,
                        _want(F1__heartbeat_to_8M=1)),
    # 4M: a kernel timeout (reading a, widened); the 8M batch proves it
    "kernel_heartbeat_retry": (dict(a="F2-swap@1.1", b="F1@0>lhs"), dict(a=("kernel", "ok")), lambda ns, hb: False,
                               _want(F2__kernel_heartbeat_retry=1)),
    # the 4M batch hits the guard; each alone; b alone hits it again: timeout
    "batchfailed_to_solo + solo_timeout": (
        dict(a="F3-name@1", b="F4@0"), {}, lambda ns, hb: hb == M4 and (len(ns) > 1 or ns == ["b"]),
        _want(F3__batchfailed_to_solo=1, F4__batchfailed_to_solo=1, F4__solo_timeout=1)),
    # both heartbeat at 4M; the 8M batch hits the guard; each alone at 8M is proved
    "batch8M_batchfailed_to_solo": (
        dict(a="F1@0>lhs", b="F2-swap@1"), dict(a=("heartbeat", "ok"), b=("heartbeat", "ok")),
        lambda ns, hb: hb == M8 and len(ns) > 1,
        _want(F1__heartbeat_to_8M=1, F2__heartbeat_to_8M=1, F1__batch8M_batchfailed_to_solo=1,
              F2__batch8M_batchfailed_to_solo=1)),
    # leanrun could not attribute b: each alone; b alone again: rejected (reading d)
    "not_reached": (dict(a="F2-swap@1", b="F6-negate@1.0"), {}, lambda ns, hb: "b" in ns and NOT_REACHED,
                    _want(F2__not_reached_to_solo=1, F6__not_reached_to_solo=1,
                          F6__not_reached_solo_rejected=1)),
    # all silent: each alone; a alone silent again (reading f)
    "silent": (dict(a="F5-and@1.0", b="F1@2>rhs"), ("silent alone", "a"), lambda ns, hb: False,
               _want(F5__silent_to_solo=1, F1__silent_to_solo=1, F5__silent_solo=1)),
}


@pytest.mark.parametrize("scenario", list(COUNTER_SCENARIOS))
def test_each_path_counted_once_in_its_family(tmp_path, scenario):
    sks, verdicts, fails, want = COUNTER_SCENARIOS[scenario]
    lean = FakeLean(batch_fails=fails)
    lean.verdict = _silent_or_ok(lean, verdicts[1:]) if isinstance(verdicts, tuple) else table(**verdicts)
    pr = PR.make_prove(None, runner=lean, log_dir=tmp_path / "log")
    pr(fobl(**sks))
    pc = PR.path_counts(tmp_path / "log")
    assert pc["per_family"] == want
    assert (pc["env_aborts"], pc["resumes"], pc["run_starts"]) == (0, 0, 0)
    # every call line names its trigger and the obligations' site keys; every decision its deciding call
    bat = PR.read_jsonl(tmp_path / "log" / "batches.jsonl")
    assert all(b["kind"] == "call" and b["trigger"] in PR.TRIGGERS and len(b["site_keys"]) == b["n"] for b in bat)
    dec = PR.read_jsonl(tmp_path / "log" / "decisions.jsonl")
    calls = {b["batch"]: b for b in bat}
    assert all(d["decided_by"] in PR.DECIDED_BY and calls[d["batch"]]["trigger"] == d["trigger"]
               and calls[d["batch"]]["n"] == d["batch_size"] and d["name"] in calls[d["batch"]]["names"]
               for d in dec)


def test_counters_count_sends_not_obligations(tmp_path):
    """Two prove calls on one log dir, each sending a heartbeat failure to 8M: the counter is 2."""
    for _ in range(2):
        PR.make_prove(None, runner=FakeLean(table(a=("heartbeat", "ok"))), log_dir=tmp_path / "log")(
            fobl(a="F1@0>lhs"))
    assert PR.path_counts(tmp_path / "log")["per_family"] == _want(F1__heartbeat_to_8M=2)


def test_env_abort_line_and_all_or_nothing_cache(tmp_path):
    """The 4M batch is decided, the 8M batch raises an environment BatchFailed: an env_abort line is written, the
    cache and decisions.jsonl hold exactly the 4M-decided statements (the heartbeat ones are absent), and a resumed
    prover sends only the undecided ones."""
    cache, log = tmp_path / "cache.json", tmp_path / "log"
    obls = fobl(a="F1@0>lhs", b="F2-swap@1", c="F5-and@1.0", d="F6-negate@1.0")
    verdicts = table(b=("heartbeat", "ok"), c="reject", d=("heartbeat", "heartbeat"))
    lean = FakeLean(verdicts, batch_fails=lambda ns, hb: hb == M8 and ENV)
    with pytest.raises(PR.leanrun.BatchFailed, match="Lean not available"):
        PR.make_prove(cache, runner=lean, log_dir=log)(obls)
    assert lean.calls == [(M4, ["a", "b", "c", "d"]), (M8, ["b", "d"])]
    assert PR.load_cache(cache) == {"st_a": True, "st_c": False}
    assert [d["statement"] for d in PR.read_jsonl(log / "decisions.jsonl")] == ["st_a", "st_c"]
    bat = PR.read_jsonl(log / "batches.jsonl")
    assert [b["kind"] for b in bat] == ["call", "call", "env_abort"]
    assert bat[2]["batch"] == bat[1]["batch"] == 2 and bat[2]["detail"].startswith("Lean not available")
    pc = PR.path_counts(log)
    assert pc["env_aborts"] == 1 and pc["per_family"] == _want(F2__heartbeat_to_8M=1, F6__heartbeat_to_8M=1)
    # resumed (as rewrite.fixpoint does: statements in the cache are not sent): only b and d, numbering continues
    done = PR.load_cache(cache)
    again = FakeLean(verdicts)
    pr2 = PR.make_prove(cache, runner=again, log_dir=log)
    assert pr2([o for o in obls if o["statement"] not in done]) == {"b": True, "d": False}
    assert again.calls == [(M4, ["b", "d"]), (M8, ["b", "d"])]
    assert PR.load_cache(cache) == {"st_a": True, "st_b": True, "st_c": False, "st_d": False}
    assert [c["batch"] for c in pr2.calls] == [3, 4]
    assert PR.path_counts(log)["per_family"] == _want(F2__heartbeat_to_8M=2, F6__heartbeat_to_8M=2)


def test_env_abort_mid_solo_leaves_solo_decisions_only(tmp_path):
    """The 4M batch hits the guard; a alone is decided, b alone meets a missing toolchain: only a is cached."""
    cache = tmp_path / "cache.json"
    lean = FakeLean(batch_fails=lambda ns, hb: len(ns) > 1 or (ns == ["b"] and ENV))
    with pytest.raises(PR.leanrun.BatchFailed):
        PR.make_prove(cache, runner=lean, log_dir=tmp_path / "log")(fobl(a="F1@0>lhs", b="F2-swap@1", c="F3-name@1"))
    assert lean.calls == [(M4, ["a", "b", "c"]), (M4, ["a"]), (M4, ["b"])]
    assert PR.load_cache(cache) == {"st_a": True}
    pc = PR.path_counts(tmp_path / "log")
    assert pc["env_aborts"] == 1
    assert pc["per_family"] == _want(F1__batchfailed_to_solo=1, F2__batchfailed_to_solo=1)   # c never sent alone


def test_kill_between_settle_and_flush_duplicates_decisions(tmp_path, monkeypatch):
    """The 4M batch hits the guard; a alone is proved and flushed; b alone times out and the process dies after
    `_settle` wrote its decision line, before `_flush`. On resume b is decided again: two decision lines for st_b,
    solo_timeout counts it twice, duplicate_decisions is 1, and the cache holds the last line's verdict."""
    cache, log = tmp_path / "cache.json", tmp_path / "log"
    fails = lambda ns, hb: hb == M4 and (len(ns) > 1 or ns == ["b"])
    real_flush, flushes = PR.Prover._flush, []

    def dying_flush(self):
        flushes.append(1)
        if len(flushes) == 2:
            raise KeyboardInterrupt("killed")
        real_flush(self)

    monkeypatch.setattr(PR.Prover, "_flush", dying_flush)
    obls = fobl(a="F1@0>lhs", b="F3-name@1")
    with pytest.raises(KeyboardInterrupt):
        PR.make_prove(cache, runner=FakeLean(batch_fails=fails), log_dir=log)(obls)
    monkeypatch.setattr(PR.Prover, "_flush", real_flush)
    assert PR.load_cache(cache) == {"st_a": True}
    assert [d["statement"] for d in PR.read_jsonl(log / "decisions.jsonl")] == ["st_a", "st_b"]
    assert PR.path_counts(log)["duplicate_decisions"] == 0
    done = PR.load_cache(cache)
    again = FakeLean(batch_fails=fails)
    assert PR.make_prove(cache, runner=again, log_dir=log)([o for o in obls if o["statement"] not in done]) == \
        {"b": False}
    assert again.calls == [(M4, ["b"])]
    dec = PR.read_jsonl(log / "decisions.jsonl")
    assert [d["statement"] for d in dec] == ["st_a", "st_b", "st_b"]
    pc = PR.path_counts(log)
    assert pc["duplicate_decisions"] == 1
    assert pc["per_family"]["F3"]["solo_timeout"] == 2                  # counters count sends
    last = {d["statement"]: d["result"] for d in dec}
    assert PR.load_cache(cache) == last == {"st_a": True, "st_b": False}


def test_cli_resume_counts_cumulatively(tmp_path, capsys):
    """A CLI run that ends on an environment abort at its first 8M batch, then a resumed run: one run_start line per
    start (pin, time, argv), resumes 1, env_aborts 1, and the counters cover both runs' sends."""
    bases = TF._mixed_bases()
    (tmp_path / "bases.json").write_text(json.dumps(bases, ensure_ascii=False))
    log = tmp_path / "log"
    argv = ["--bases", str(tmp_path / "bases.json"), "--out", str(tmp_path / "items.json"), "--cache",
            str(tmp_path / "cache.json"), "--log-dir", str(log)]
    first = FakeLean(_verdict, batch_fails=lambda ns, hb: hb == M8 and ENV)
    with pytest.raises(PR.leanrun.BatchFailed):
        PR.main(argv, runner=first)
    pc1 = PR.path_counts(log)
    assert (pc1["run_starts"], pc1["resumes"], pc1["env_aborts"]) == (1, 0, 1)
    sent8_first = sum(len(ns) for hb, ns in first.calls if hb == M8)
    assert sent8_first > 0 and sum(c[PR.TO_8M] for c in pc1["per_family"].values()) == sent8_first
    second = FakeLean(_verdict)
    assert PR.main(argv, runner=second) == 0
    out = json.loads((tmp_path / "items.json").read_text())
    pc = out["path_counts"]
    assert pc == PR.path_counts(log)
    assert (pc["run_starts"], pc["resumes"], pc["env_aborts"], pc["distinct_pins"]) == (2, 1, 1, 1)
    sent8 = sum(len(ns) for hb, ns in first.calls + second.calls if hb == M8)     # no solo runs here: all batches
    assert sum(c[PR.TO_8M] for c in pc["per_family"].values()) == sent8 > sent8_first
    assert all(pc["per_family"][f][PR.TO_8M] >= pc1["per_family"][f][PR.TO_8M] for f in RW.FAMILIES)
    starts = [b for b in PR.read_jsonl(log / "batches.jsonl") if b["kind"] == "run_start"]
    assert len(starts) == 2 and all(s["pin"] == PR.pin() and s["argv"] == argv and s["time"] for s in starts)
    printed = capsys.readouterr().out
    assert "env_aborts 1, resumes 1" in printed and "heartbeat_to_8M" in printed
    assert "kernel_heartbeat_retry per family" in printed and "kernel_heartbeat_retry 0" in printed
    # the selection equals the uninterrupted run's
    ref, ref_failed, _ = RW.fixpoint(bases, PR.make_prove(None, runner=FakeLean(_verdict)))
    assert (TF._dump(out["selection"]), out["failed"]) == (TF._dump(ref), ref_failed)


def test_path_counts_reads_older_call_lines(tmp_path):
    """A call line without `kind` (the format before run_start/env_abort lines) still numbers batches; with no
    `trigger` it counts towards no path."""
    log = tmp_path / "log"
    log.mkdir()
    (log / "batches.jsonl").write_text(json.dumps({"batch": 7, "heartbeats": M4, "n": 1, "names": ["x"]}) + "\n")
    assert PR.path_counts(log)["per_family"] == _zero()
    pr = PR.make_prove(None, runner=FakeLean(), log_dir=log)
    pr(fobl(a="F1@0>lhs"))
    assert pr.calls[0]["batch"] == 8
    # an 8M call line from before reading a was widened has no `retry_causes`: every entry is heartbeat_to_8M
    with (log / "batches.jsonl").open("a") as f:
        f.write(json.dumps({"kind": "call", "batch": 9, "trigger": PR.TO_8M, "heartbeats": M8, "n": 2,
                            "names": ["x", "y"], "site_keys": ["F1@0>lhs", "F2-swap@1"]}) + "\n")
    assert PR.path_counts(log)["per_family"] == _want(F1__heartbeat_to_8M=1, F2__heartbeat_to_8M=1)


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


# ---------------------------------------------------------------- READINGS.md

def _norm(s: str) -> str:
    return " ".join(s.split())


def test_readings_md_quotes_section_5_verbatim():
    """READINGS.md: RULES.md's sha256 as in SHA256SUMS; readings a-f, each quoting RULES.md section 5 verbatim (line
    breaks as spaces) and naming its counters; the same letters as prover.py's docstring; every counter documented."""
    text = (FAITHFUL / "READINGS.md").read_text()
    rules = (FAITHFUL / "RULES.md").read_bytes()
    sha = hashlib.sha256(rules).hexdigest()
    sums = dict(ln.split()[::-1] for ln in (FAITHFUL / "SHA256SUMS").read_text().splitlines() if ln.strip())
    assert sums["RULES.md"] == sha and f"RULES.md sha256 `{sha}`" in text
    sec5 = rules.decode().split("## 5. Lean proof route", 1)[1].split("\n## 6.", 1)[0]
    heads = re.findall(r"^## ([a-z])\. ", text, flags=re.M)
    assert heads == list("abcdef")
    parts = re.split(r"^## [a-z]\. .*$", text, flags=re.M)[1:7]
    for letter, part in zip(heads, parts):
        quotes = re.findall(r"^> (.+)$", part, flags=re.M)
        assert quotes, letter
        assert all(_norm(q) in _norm(sec5) for q in quotes), letter
        assert re.search(r"\(iii\).*`(" + "|".join(PR.FAMILY_COUNTERS + PR.RUN_COUNTERS) + ")`", part, flags=re.S)
    doc = PR.__doc__
    assert re.findall(r"^  ([a-z])\. ", doc, flags=re.M) == list("abcdef") and "READINGS.md" in doc
    assert all(f"`{c}`" in text for c in PR.FAMILY_COUNTERS + PR.RUN_COUNTERS)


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
