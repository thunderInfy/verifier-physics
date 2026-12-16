"""The Lean batch prover for `rewrite.fixpoint` (RULES.md section 5, this directory): `make_prove` returns the
`prove(obligations) -> {name: bool}` that section 6's loop calls at execution.

Section 5's route, as implemented here:
  1. all obligations of a call in ONE batch through `../harness/leanrun.py` `run` at `maxHeartbeats` 4000000;
  2. the rejected ones whose error lines hold a heartbeat error (HEARTBEAT_ERROR or KERNEL_TIMEOUT, reading a)
     once more, as ONE batch, at 8000000; whatever that batch says is final;
  3. a batch that raises `leanrun.BatchFailed` on the wall-clock guard (or on another harness failure, reading d):
     each of its obligations alone, at the same budget (an obligation that fails alone at 4000000 with a heartbeat
     error still goes to step 2); one that hits the guard alone has failed, reason `timeout`.
Nothing else is retried; the tactic texts are `rewrite.py`'s, passed through unchanged.

Every decided obligation gets a record: name, item, base, site_key, statement, result, reason (`proved`, `proved at
8000000`, `rejected`, `heartbeat`, `timeout`), `silent` (reading f), the budget it was decided at, its error lines,
every Lean attempt and the pin. With `log_dir`, records go to `log_dir/decisions.jsonl`, one line per runner call to
`log_dir/batches.jsonl` (budget, size, outcome, seconds) and each call's error file (leanrun's `log=`) to
`log_dir/errors/`. With `cache_path`, the pin and the decided results (`{"pin": ..., "results": {statement: bool}}`)
are written atomically (temp file + rename) after every runner call; a crashed run resumes with
`fixpoint(bases, make_prove(...), cache=load_cache(path))`.

Reading of RULES.md section 5 (the points the text leaves open; the rule file is not changed). READINGS.md (this
directory) is the reference: each reading with the section 5 text it reads, verbatim, and the run-record counter
(`path_counts`) that shows whether it was used. The letters and content here are the same:
  a. "An obligation not proved with a heartbeat error": an obligation counts as a heartbeat failure if ANY of its
     error lines (leanrun's `{name: [error lines]}`, at most three per theorem, each the first line of Lean's message)
     contains HEARTBEAT_ERROR (the elaborator's) or KERNEL_TIMEOUT (the kernel's: its budget is the same
     `maxHeartbeats` option, so the 8000000 preamble raises it too; widened 2026-12-16, READINGS.md). Its other
     lines do not matter; the match is on each line's text, not on its `error:` prefix. Why it went to 8000000 is
     recorded (`retry_cause`, TO_8M or KERNEL_RETRY, see `retry_cause()`): both lines on one obligation count as
     TO_8M only.
  b. The 8000000 run is one batch of all heartbeat failures of the call, whether they failed in the 4000000 batch or
     alone after a BatchFailed. A BatchFailed of the 8000000 batch sends each of its obligations alone at 8000000;
     alone + BatchFailed at 8000000 is `timeout`. A heartbeat failure at 8000000 is final (reason `heartbeat`).
  c. A batch of ONE obligation that raises BatchFailed counts as that obligation run alone: it is `timeout` at once,
     not run a second time.
  d. "Fails on the wall-clock guard (BatchFailed)": leanrun raises BatchFailed with the message `timeout` for the
     guard (lean_backend's subprocess timeout); that is section 5's case. Its other messages are of two kinds:
     - the toolchain is missing (`Lean not available`, `Mathlib not built`, ENVIRONMENT): no Lean ran, so no proof
       failed. Nothing is recorded, the exception propagates and ends the call; the cache file keeps what was decided,
       and the run resumes after the fix. (Read as proof failures, a missing toolchain would fail every site.)
     - Lean ran but leanrun could not attribute a theorem (`Lean did not reach ...`, `Lean stopped before ...`; for
       instance an error printed with a code, `error(lean.xxx):`, which leanrun's per-theorem regex does not read,
       and no axiom report). The batch is handled like a wall-clock BatchFailed (each obligation alone, same budget);
       alone, the obligation has failed with reason `rejected` and the message as its error line, since section 5's
       last point says a proof that fails "for a reason of form ... fails like any other proof". `timeout` stays the
       wall-clock reason only.
  e. The wall-clock limit is leanrun's own default (900 s + 5 s per obligation of the batch); section 5 sets none.
  f. Silent rejections. If Lean dies without output (out of memory, a signal), lean_backend sees a non-zero exit
     with no error line, rejects every theorem, and leanrun reports each as rejected with no error line of its own
     (its `log=` file then holds only LEANRUN_NO_ERROR for it). Read as proofs, that would fail a whole batch for a
     machine fault. So a batch of MORE than one obligation in which EVERY obligation is rejected and NONE has an
     error line (is_silent) is handled like a non-wall-clock harness BatchFailed (reading d): each obligation alone,
     at the same budget. Alone, a rejection with no error line stays `rejected` (section 5's last point: it fails
     like any other proof). Every `rejected` record with no error line (alone, or in a batch where something else
     was proved or had an error line) has `"silent": true`; the CLI counts silent rejections per family, so a
     machine fault shows at execution. Honest rejections can also be silent (an error printed with a code,
     `error(lean.xxx):`, which leanrun's regex does not read, on a theorem that still has an axiom report; an
     error in the preamble, which lies outside every theorem; a statement that elaborates with `sorryAx`). A batch
     made only of those goes solo too: costly, not wrong, each comes back silent and rejected. So the `silent`
     flag and the `silent_solo` counter count those honest rejections together with a Lean that died without
     output: a nonzero count is a flag to read the error files, not proof of a crash. Verdicts are unaffected.

Run records and per-path counters. Every line of `batches.jsonl` has a `kind`: `run_start` (the CLI, at each start:
pin, time, argv), `call` (one runner call: `trigger`, the reason it was sent, see TRIGGERS; `heartbeats`, `names`,
`site_keys`, `outcome`, ...; a call at 8000000 also has `retry_causes`, one RETRY_CAUSES entry per obligation, in
`names` order) or `env_abort` (reading d's missing toolchain, written before the exception is raised again). Every
decision record has `trigger` and `batch` (the call that decided it), `batch_size`, `decided_by` (`verdict`: the
runner returned a verdict for it; `solo_wall_clock` / `solo_not_reached`: alone, the call raised BatchFailed, reading
c / d) and `retry_cause` (why it went to 8000000; null if decided at 4000000). `path_counts(log_dir)` counts each
path per family from those fields, over every run on the log directory (a resumed run appends), and the CLI writes
it into `--out`. Counters count sends: an obligation
sent again after a resume counts again. A kill between `_settle` and `_flush` leaves decision lines whose results
never reached the cache file; on resume those obligations are decided again, so a statement can have two decision
lines (decision-based counters count both; verdicts are unaffected). `duplicate_decisions` counts such statements.

Caching is all-or-nothing per runner call: an obligation reaches the cache file or `decisions.jsonl` only through
`_settle`, which runs only after the runner returned for the call that decides it (or raised a non-environment
BatchFailed on it alone); `_flush` runs after that. A call that raises (an environment BatchFailed, any other error)
settles nothing. On resume, obligations that were mid-way through the solo runs of a batch when an environment abort
hit are sent again as a fresh batch, not alone; only the wall-clock guard depends on the batch size (900 s + 5 s
per obligation), so that can change a `timeout` outcome only. The `resumes` counter shows that it happened.

The pin. A verdict holds only for the Lean toolchain, the Mathlib rev, the harness preamble and the sources it was
made with. `pin()` reads them from the repository: `toolchain` (`lean/lean-toolchain`, stripped), `mathlib` (the
`rev` of the `mathlib` package in `lean/lake-manifest.json`), `preamble_sha256`, the sha256 of `leanrun.preamble(N)`
for both budgets, keyed by N as a string, and `sources_sha256`, the sha256 of the Lean modules every batch imports
(`leanrun.MODULE`, `PhysVerify.Scheme`) and of every `PhysVerify.*` module they import, followed transitively through
the files' import lines (today `lean/PhysVerify/Scheme.lean` and `lean/PhysVerify/Harten.lean`), of
`physverify/lean_backend.py` (theorem template, deny list, error check), of the harness's `leanrun.py` and of this
file, `prover.py` (its logic decides verdicts: which errors go to 8000000, the solo fallbacks), keyed by
repository-relative path (`sources()`; found through `lean_backend.LEAN_DIR`, `lean_backend.__file__`,
`leanrun.__file__` and `__file__`; prover.py joined the pin on 16 Dec 2026, before any study obligation ran). This is
deliberately conservative: any edit to those files, even a comment, invalidates a cache and the run is redone. `lean/` is `physverify.lean_backend.LEAN_DIR`, the directory
every Lean run uses. Both
preamble texts are hashed as Lean sees them rather than one hash of a heartbeat-free part: cutting the
`set_option maxHeartbeats` line out would be our own transformation, and both texts are what verdicts depend on.
The cache file is `{"pin": pin, "results": {statement: bool}}`; `load_cache` returns the results only if the file's
pin equals the current pin exactly, and raises PinMismatch otherwise (naming the differing fields), also for a file in
the old bare `{statement: bool}` format. Nothing is dropped or partly reused. `make_prove` loads the cache when it is
built, so a mismatch raises before any Lean call. Every decision record carries the full pin (`"pin"`), so each line
of `decisions.jsonl` stands alone; the pin is small next to a record's attempts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.dont_write_bytecode = True          # importing rewrite / the harness must not write into them
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SR / "harness"))
import leanrun  # noqa: E402  (the study harness's batch runner, frozen)

HEARTBEATS = 4_000_000                  # RULES.md section 5's budget (= leanrun.HEARTBEATS)
RETRY_HEARTBEATS = 8_000_000            # the one retry, for heartbeat errors only
HEARTBEAT_ERROR = "maximum number of heartbeats"   # in Lean's message "(deterministic) timeout at `...`, maximum
                                                   # number of heartbeats (N) has been reached" (PROVER_SMOKE.md)
KERNEL_TIMEOUT = "(kernel) deterministic timeout"  # the kernel's heartbeat error (Lean/Message.lean l.810); its
                                                   # budget is maxHeartbeats too (reading a, widened 2026-12-16)
WALL_CLOCK = "timeout"                  # leanrun's BatchFailed message for the wall-clock guard
ENVIRONMENT = ("Lean not available", "Mathlib not built")      # BatchFailed messages: no Lean ran (reading d)
REASONS = ("proved", f"proved at {RETRY_HEARTBEATS}", "rejected", "heartbeat", "timeout")
LEANRUN_NO_ERROR = "no error inside the declaration (rejected for its axioms)"   # leanrun's log= line for a
                                                   # rejected theorem with no error line of its own (reading f)
ALL_SILENT = "every obligation rejected, none with an error line (reading f)"
PIN_FIELDS = ("toolchain", "mathlib", "preamble_sha256", "sources_sha256")
HARNESS_MODULES = (leanrun.MODULE,)                 # the module(s) every batch file imports (PhysVerify.Scheme)
_IMPORT = re.compile(r"(?:(?:public|private|meta)\s+)*import\s+(?:all\s+)?(.+)")
# why a runner call was sent (`trigger` on every call line and decision record)
FIRST = "batch4M"                                   # a prove call's batch at 4000000
TO_8M = "heartbeat_to_8M"                           # the heartbeat failures at 8000000 (reading b)
KERNEL_RETRY = "kernel_heartbeat_retry"             # retry cause: the kernel line only (TO_8M as a cause: the
                                                    # elaborator phrase, with or without the kernel line)
RETRY_CAUSES = (TO_8M, KERNEL_RETRY)                # `retry_causes` on 8000000 call lines, `retry_cause` on records
SOLO_TRIGGERS = ("batchfailed_to_solo",             # alone at 4000000 after the batch hit the wall-clock guard
                 "batch8M_batchfailed_to_solo",     # alone at 8000000 after the 8000000 batch hit it (reading b)
                 "not_reached_to_solo",             # alone after another harness BatchFailed, either budget (d)
                 "silent_to_solo")                  # alone after an all-silent batch, either budget (f)
TRIGGERS = (FIRST, TO_8M) + SOLO_TRIGGERS
DECIDED_BY = ("verdict", "solo_wall_clock", "solo_not_reached")
# path_counts' counters: per family, then whole-run
FAMILY_COUNTERS = (TO_8M, KERNEL_RETRY, "batch8M_batchfailed_to_solo", "batchfailed_to_solo", "solo_timeout",
                   "not_reached_to_solo", "not_reached_solo_rejected", "silent_to_solo", "silent_solo")
RUN_COUNTERS = ("env_aborts", "resumes", "duplicate_decisions")


def retry_cause(lines: list[str]) -> str | None:
    """Reading a: TO_8M if an error line contains HEARTBEAT_ERROR (the elaborator's phrase; a kernel line beside it
    changes nothing), KERNEL_RETRY if none does but one contains KERNEL_TIMEOUT, None if neither (not a heartbeat
    error). Matched on each line's message text, whatever its prefix."""
    if any(HEARTBEAT_ERROR in ln for ln in lines):
        return TO_8M
    if any(KERNEL_TIMEOUT in ln for ln in lines):
        return KERNEL_RETRY
    return None


def is_heartbeat_error(lines: list[str]) -> bool:
    """A heartbeat error in section 5's sense (reading a): the elaborator's phrase or the kernel's timeout line."""
    return retry_cause(lines) is not None


def is_silent(lines: list[str]) -> bool:
    """No error line of its own: nothing, or only leanrun's LEANRUN_NO_ERROR placeholder."""
    return all(ln == LEANRUN_NO_ERROR for ln in lines)


# ---------------------------------------------------------------- the pin

class PinMismatch(Exception):
    """A cache file made under another toolchain / Mathlib / preamble, or with no pin at all."""


def lean_dir() -> Path:
    """The `lean/` directory every Lean run uses (lean_backend's)."""
    from physverify import lean_backend
    return Path(lean_backend.LEAN_DIR)


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def lean_imports(text: str) -> list[str]:
    """The modules a Lean file's header imports: its `import` commands (with the `public` / `private` / `meta` /
    `all` modifiers), read up to the first command that is not `module`, `prelude` or an import. Comments are
    skipped (block comments taken as not nested)."""
    text = re.sub(r"/-.*?-/", " ", text, flags=re.S)
    out = []
    for ln in text.splitlines():
        ln = ln.split("--", 1)[0].strip()
        if not ln or ln in ("module", "prelude"):
            continue
        m = _IMPORT.fullmatch(ln)
        if not m:
            break
        out += m.group(1).split()
    return out


def lean_modules(lean: Path, roots=HARNESS_MODULES) -> dict[str, Path]:
    """{path relative to the parent of `lean`: file} of the modules `roots` reach through import lines, roots
    included: every import whose first component is a root's (`PhysVerify`) is followed, recursively; the others
    (Mathlib) are pinned by the Mathlib rev. A followed module with no file under `lean` is a ValueError."""
    pkgs = {r.split(".")[0] for r in roots}
    out: dict[str, Path] = {}
    todo = list(roots)
    while todo:
        mod = todo.pop()
        f = lean.joinpath(*mod.split(".")[:-1], mod.split(".")[-1] + ".lean")
        key = Path(lean.name, f.relative_to(lean)).as_posix()
        if key in out:
            continue
        if not f.is_file():
            raise ValueError(f"module {mod}: no file {f}")
        out[key] = f
        todo += [m for m in lean_imports(f.read_text()) if m.split(".")[0] in pkgs]
    return out


def sources(lean: Path | None = None) -> dict[str, Path]:
    """{repository-relative path: file} of the sources a verdict depends on: the Lean modules the harness imports
    (HARNESS_MODULES = leanrun.MODULE) and every local module they import, transitively (`lean_modules`; keyed
    relative to the parent of `lean`, i.e. the repository root for lean_backend.LEAN_DIR), lean_backend.py,
    leanrun.py and this file, prover.py (keyed relative to lean_backend.ROOT, the repository root)."""
    from physverify import lean_backend
    lean = Path(lean) if lean is not None else lean_dir()
    root = Path(lean_backend.ROOT).resolve()
    out = lean_modules(lean)
    for f in (lean_backend.__file__, leanrun.__file__, __file__):
        f = Path(f).resolve()
        try:
            out[f.relative_to(root).as_posix()] = f
        except ValueError:
            raise ValueError(f"{f} is not inside the repository {root}") from None
    return out


def pin(lean: Path | None = None) -> dict:
    """{toolchain, mathlib, preamble_sha256, sources_sha256} read from the repository (module docstring)."""
    lean = Path(lean) if lean is not None else lean_dir()
    manifest = json.loads((lean / "lake-manifest.json").read_text())
    revs = [p.get("rev") for p in manifest.get("packages", []) if p.get("name") == "mathlib"]
    if len(revs) != 1 or not isinstance(revs[0], str) or not revs[0]:
        raise ValueError(f"{lean / 'lake-manifest.json'}: no single mathlib rev")
    return {"toolchain": (lean / "lean-toolchain").read_text().strip(),
            "mathlib": revs[0],
            "preamble_sha256": {str(hb): hashlib.sha256(leanrun.preamble(hb).encode()).hexdigest()
                                for hb in (HEARTBEATS, RETRY_HEARTBEATS)},
            "sources_sha256": {k: _sha256_file(f) for k, f in sorted(sources(lean).items())}}


_pin = pin                                          # `pin` is shadowed by load_cache's argument


def pin_diff(have, want: dict) -> list[str]:
    """The fields in which two pins differ (all of PIN_FIELDS and any extra key)."""
    if not isinstance(have, dict):
        return sorted(set(want) | set(PIN_FIELDS))
    return sorted(k for k in set(have) | set(want) | set(PIN_FIELDS) if have.get(k) != want.get(k))


def load_cache(path: Path | None, pin: dict | None = None) -> dict[str, bool]:
    """The `{statement: bool}` results a previous run wrote ({} if there is no file yet), only if the file's pin is
    `pin` (default `pin()`) exactly; PinMismatch otherwise, and for a file with no pin (the old bare format)."""
    if path is None or not Path(path).exists():
        return {}
    want = _pin() if pin is None else pin
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict) or "pin" not in data or set(data) != {"pin", "results"}:
        raise PinMismatch(f"{path}: no pin (not a {{\"pin\": ..., \"results\": ...}} cache; an old bare "
                          f"{{statement: bool}} file is refused, its verdicts are tied to no Lean/Mathlib)")
    diff = pin_diff(data["pin"], want)
    if diff:
        have = data["pin"] if isinstance(data["pin"], dict) else {}
        detail = "; ".join(f"{k}: file {have.get(k)!r}, current {want.get(k)!r}" for k in diff)
        raise PinMismatch(f"{path}: made under another pin, differing in {', '.join(diff)} ({detail})")
    res = data["results"]
    if not isinstance(res, dict) or not all(isinstance(k, str) and isinstance(v, bool) for k, v in res.items()):
        raise ValueError(f"{path}: results are not {{statement: bool}}")
    return res


def write_json_atomic(path: Path, data) -> None:
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def read_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()] if path.exists() else []


def _call_lines(lines: list[dict]) -> list[dict]:
    """The runner-call lines of batches.jsonl (`kind` "call"; a line with no `kind` is an older call line)."""
    return [x for x in lines if x.get("kind", "call") == "call"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Prover:
    """`prove(obligations) -> {name: bool}` for `rewrite.fixpoint`; see the module docstring. `records` holds every
    decided obligation's record, `calls` every runner call, over the prover's life."""

    def __init__(self, cache_path: Path | None = None, runner=leanrun.run, log_dir: Path | None = None,
                 pin: dict | None = None):
        self.cache_path = Path(cache_path) if cache_path is not None else None
        self.runner = runner
        self.log_dir = Path(log_dir) if log_dir is not None else None
        self.pin = _pin() if pin is None else pin
        self.disk = load_cache(self.cache_path, self.pin)   # what the cache file holds (PinMismatch here, before any
                                                            # Lean call); grows with every decision
        self.records: list[dict] = []
        self.calls: list[dict] = []
        self._decided: dict[str, dict] = {}            # this call's decisions, by name
        self._causes: dict[str, str] = {}              # this call's 8000000 obligations: name -> RETRY_CAUSES entry
        self._batch = (0, FIRST, 0)                     # (index, trigger, size) of the runner call being settled
        self._tmp = None
        if self.log_dir is not None:
            (self.log_dir / "errors").mkdir(parents=True, exist_ok=True)
            self._n0 = max((c["batch"] for c in _call_lines(read_jsonl(self.log_dir / "batches.jsonl"))),
                           default=0)                  # a resumed run keeps numbering
        else:
            self._tmp = tempfile.TemporaryDirectory(prefix="sr-prover-")
            self._n0 = 0

    # ------------------------------------------------------------ one runner call
    def _call(self, obl: list[dict], heartbeats: int, trigger: str) -> dict[str, tuple[str, list[str]]] | str:
        """{name: ("ok" | "rejected", error lines)} of one batch, or the BatchFailed message (reading d: raised
        again if it is an ENVIRONMENT one, after an `env_abort` line), or ALL_SILENT for a batch of more than one
        that is all silent rejections (reading f)."""
        assert trigger in TRIGGERS, trigger
        idx = self._n0 + len(self.calls) + 1
        errdir = self.log_dir / "errors" if self.log_dir is not None else Path(self._tmp.name)
        log = errdir / f"batch{idx:05d}-{heartbeats}.json"
        items = [(o["name"], o["statement"], o["proof"]) for o in obl]
        stats: dict = {}
        t0 = time.monotonic()
        call = {"kind": "call", "batch": idx, "trigger": trigger, "heartbeats": heartbeats, "n": len(items),
                "alone": len(items) == 1, "names": [o["name"] for o in obl],
                "site_keys": [o.get("site_key") for o in obl]}
        if heartbeats == RETRY_HEARTBEATS:                          # why each was sent to 8000000 (reading a)
            call["retry_causes"] = [self._causes[o["name"]] for o in obl]
        self._batch = (idx, trigger, len(items))
        try:
            got = self.runner(items, heartbeats, log=log, stats=stats)
        except leanrun.BatchFailed as ex:
            call |= {"outcome": "BatchFailed", "detail": str(ex)[:500], "seconds": round(time.monotonic() - t0, 1)}
            self._note_call(call)
            if str(ex).startswith(ENVIRONMENT):
                self._log_line({"kind": "env_abort", "batch": idx, "trigger": trigger, "heartbeats": heartbeats,
                                "detail": str(ex)[:500], "time": _now()})
                raise                                  # reading d: no Lean ran, not a proof result
            return str(ex)
        call |= {"outcome": "ran", "seconds": round(time.monotonic() - t0, 1), "lean_files": stats.get("lean_files")}
        if set(got) != set(call["names"]) or not all(isinstance(v, bool) for v in got.values()):
            call["outcome"] = "bad answer"
            self._note_call(call)
            raise ValueError(f"runner answered {sorted(set(got) ^ set(call['names']))[:5]} not as sent")
        errors = json.loads(log.read_text()) if log.exists() else {}
        call["rejected"] = sum(not v for v in got.values())
        out = {n: ("ok", []) if ok else ("rejected", list(errors.get(n, []))) for n, ok in got.items()}
        if len(out) > 1 and all(s == "rejected" and is_silent(e) for s, e in out.values()):
            call["outcome"] = "all silent"                          # reading f: like a harness BatchFailed
            self._note_call(call)
            return ALL_SILENT
        self._note_call(call)
        return out

    def _note_call(self, call: dict) -> None:
        self.calls.append(call)
        self._log_line(call)

    def _log_line(self, line: dict) -> None:
        if self.log_dir is not None:
            with (self.log_dir / "batches.jsonl").open("a") as f:
                f.write(json.dumps(line, ensure_ascii=False, sort_keys=True) + "\n")

    def _run(self, obl: list[dict], heartbeats: int, attempts: dict, trigger: str) -> str | None:
        """One runner call; settles what it decides and rewrites the cache file. Returns None, or the BatchFailed
        message / ALL_SILENT of a batch of more than one (nothing settled). A batch of one is always decided:
        `timeout` on the wall-clock guard (reading c), `rejected` on another harness BatchFailed (reading d)."""
        res = self._call(obl, heartbeats, trigger)
        decided_by = "verdict"
        if isinstance(res, str):
            if len(obl) > 1:
                return res
            decided_by = "solo_wall_clock" if res == WALL_CLOCK else "solo_not_reached"
            res = {obl[0]["name"]: ("timeout" if res == WALL_CLOCK else "rejected",
                                    [f"leanrun BatchFailed, run alone: {res[:300]}"])}
        for o in obl:
            status, errs = res[o["name"]]
            attempts[o["name"]].append({"heartbeats": heartbeats, "batch_size": len(obl), "outcome": status,
                                        "errors": errs})
            self._settle(o, status, errs, heartbeats, attempts, decided_by)
        self._flush()
        return None

    def _stage(self, obl: list[dict], heartbeats: int, attempts: dict, trigger: str) -> None:
        """One budget: the batch, then each obligation alone if the batch raised BatchFailed or was all silent."""
        failed = self._run(obl, heartbeats, attempts, trigger)
        if failed is None:
            return
        if failed == WALL_CLOCK:
            solo = "batchfailed_to_solo" if heartbeats == HEARTBEATS else "batch8M_batchfailed_to_solo"
        elif failed == ALL_SILENT:
            solo = "silent_to_solo"
        else:
            solo = "not_reached_to_solo"
        for o in obl:
            self._run([o], heartbeats, attempts, solo)

    # ------------------------------------------------------------ decisions
    def _settle(self, o: dict, status: str, errs: list[str], heartbeats: int, attempts: dict,
                decided_by: str) -> None:
        """Record the obligation if this attempt decides it (everything except a heartbeat failure at 4000000)."""
        if status == "rejected" and heartbeats == HEARTBEATS and is_heartbeat_error(errs):
            return                                                  # goes to the 8000000 batch
        if status == "ok":
            reason = "proved" if heartbeats == HEARTBEATS else f"proved at {RETRY_HEARTBEATS}"
        elif status == "timeout":
            reason = "timeout"
        else:
            reason = "heartbeat" if is_heartbeat_error(errs) else "rejected"
        rec = {"name": o["name"], "item": o.get("item"), "base": o.get("base"), "site_key": o.get("site_key"),
               "statement": o["statement"], "result": status == "ok", "reason": reason,
               "silent": reason == "rejected" and is_silent(errs), "heartbeats": heartbeats,
               "batch": self._batch[0], "trigger": self._batch[1], "batch_size": self._batch[2],
               "decided_by": decided_by, "retry_cause": self._causes.get(o["name"]), "errors": errs,
               "attempts": attempts[o["name"]], "pin": self.pin}
        self._decided[o["name"]] = rec
        self.records.append(rec)
        self.disk[o["statement"]] = rec["result"]
        if self.log_dir is not None:
            with (self.log_dir / "decisions.jsonl").open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")

    def _flush(self) -> None:
        if self.cache_path is not None:
            write_json_atomic(self.cache_path, {"pin": self.pin, "results": self.disk})

    def __call__(self, obligations: list[dict]) -> dict[str, bool]:
        names = [o["name"] for o in obligations]
        if len(set(names)) != len(names):
            raise ValueError("obligation names must be unique within a call")
        if not obligations:
            return {}
        self._decided, self._causes = {}, {}
        attempts: dict[str, list] = {n: [] for n in names}
        self._stage(obligations, HEARTBEATS, attempts, FIRST)
        retry = [o for o in obligations if o["name"] not in self._decided]     # heartbeat failures at 4000000
        self._causes = {o["name"]: retry_cause(attempts[o["name"]][-1]["errors"]) for o in retry}
        if retry:
            self._stage(retry, RETRY_HEARTBEATS, attempts, TO_8M)
        missing = set(names) - set(self._decided)
        if missing:
            raise RuntimeError(f"undecided obligations {sorted(missing)[:5]}")
        return {n: self._decided[n]["result"] for n in names}


def make_prove(cache_path: Path | None, runner=leanrun.run, log_dir: Path | None = None,
               pin: dict | None = None) -> Prover:
    """`prove(obligations) -> {name: bool}` for `rewrite.fixpoint`, by RULES.md section 5 (module docstring). `pin`
    defaults to `pin()`; the cache file is loaded here, so a PinMismatch comes before any Lean call."""
    return Prover(cache_path, runner, log_dir, pin)


# ---------------------------------------------------------------- command line

def family_counts(res: dict) -> dict[str, dict[str, int]]:
    """Per family: the selected rewrites (main and pilot; every one proved) and the sites whose proof failed."""
    import rewrite as RW
    out = {f: {"proved": 0, "failed": 0} for f in RW.FAMILIES}
    for it in res["items"] + res["pilot"]:
        if it["kind"] == "rewrite":
            out[it["family"]]["proved"] += 1
    for x in res["listed"]:
        if x["reason"] == "proof failed":
            out[x["family"]]["failed"] += 1
    return out


def family_of(site_key: str) -> str:
    """`F6-negate@1.0` -> `F6`, `F1@0>lhs` -> `F1` (rewrite.arms' keys: arm, then `@`)."""
    return site_key.split("@")[0].split("-")[0]


def silent_counts(decisions: Path, pin: dict) -> dict[str, int]:
    """Per family, the silent rejections (reading f) that `decisions.jsonl` holds under `pin`: every run on this log
    directory, a resumed one included."""
    import rewrite as RW
    out = {f: 0 for f in RW.FAMILIES}
    if decisions.exists():
        for ln in decisions.read_text().splitlines():
            r = json.loads(ln)
            if r.get("silent") and r.get("pin") == pin:
                out[family_of(r["site_key"])] += 1
    return out


def path_counts(log_dir: Path) -> dict:
    """The per-path counters (READINGS.md) over every run on `log_dir`, from its files only (a resumed run appends to
    them, so the counts are cumulative):
      per family, from the `call` lines of batches.jsonl (one per obligation sent, by the line's `trigger` and the
      obligation's `site_keys` entry): batchfailed_to_solo, batch8M_batchfailed_to_solo, not_reached_to_solo,
      silent_to_solo; and, from the `heartbeat_to_8M` lines, by the obligation's `retry_causes` entry:
      heartbeat_to_8M (the elaborator's phrase, with or without the kernel line; also every entry of a line with no
      `retry_causes`, written before reading a was widened) and kernel_heartbeat_retry (the kernel line only);
      per family, from decisions.jsonl: solo_timeout (`decided_by` solo_wall_clock), not_reached_solo_rejected
      (`decided_by` solo_not_reached), silent_solo (`silent` and `batch_size` 1);
      whole run, from batches.jsonl: env_aborts (`env_abort` lines), resumes (`run_start` lines minus one),
      run_starts, distinct_pins (over the `run_start` lines; more than one means the log directory mixes pins);
      whole run, from decisions.jsonl: duplicate_decisions (statements with more than one decision line: decided
      again after a kill between `_settle` and `_flush`; the decision-based counters above count them twice).
    A site_key of None counts under family "?"."""
    import rewrite as RW
    fam = {f: dict.fromkeys(FAMILY_COUNTERS, 0) for f in RW.FAMILIES}

    def bump(site_key, counter: str) -> None:
        f = family_of(site_key) if site_key else "?"
        fam.setdefault(f, dict.fromkeys(FAMILY_COUNTERS, 0))[counter] += 1

    lines = read_jsonl(Path(log_dir) / "batches.jsonl")
    for c in _call_lines(lines):
        if c.get("trigger") == TO_8M:                  # split by each obligation's recorded cause (reading a); a
            causes = c.get("retry_causes") or [TO_8M] * len(c["site_keys"])   # line from before the widening: TO_8M
            for sk, cause in zip(c["site_keys"], causes, strict=True):
                bump(sk, cause)
        elif c.get("trigger") in SOLO_TRIGGERS:
            for sk in c["site_keys"]:
                bump(sk, c["trigger"])
    decisions = read_jsonl(Path(log_dir) / "decisions.jsonl")
    for r in decisions:
        if r.get("decided_by") == "solo_wall_clock":
            bump(r["site_key"], "solo_timeout")
        elif r.get("decided_by") == "solo_not_reached":
            bump(r["site_key"], "not_reached_solo_rejected")
        if r.get("silent") and r.get("batch_size") == 1:
            bump(r["site_key"], "silent_solo")
    starts = [x for x in lines if x.get("kind") == "run_start"]
    per_statement = Counter(r["statement"] for r in decisions)
    return {"per_family": fam,
            "env_aborts": sum(x.get("kind") == "env_abort" for x in lines),
            "resumes": max(len(starts) - 1, 0),
            "duplicate_decisions": sum(n > 1 for n in per_statement.values()),
            "run_starts": len(starts),
            "distinct_pins": len({json.dumps(x.get("pin"), sort_keys=True) for x in starts})}


def main(argv: list[str] | None = None, runner=leanrun.run, pin: dict | None = None) -> int:
    import rewrite as RW
    ap = argparse.ArgumentParser(description="RULES.md section 6's fixpoint with section 5's Lean prover")
    ap.add_argument("--bases", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True,
                    help='{"pin": ..., "results": {statement: bool}}; resumed from if it exists and its pin is ours')
    ap.add_argument("--log-dir", type=Path, required=True)
    args = ap.parse_args(argv)
    if runner is leanrun.run and Path(leanrun.__file__).resolve() != SR / "harness" / "leanrun.py":
        ap.error(f"leanrun imported from {leanrun.__file__}, not the study harness")
    bases = json.loads(args.bases.read_text())
    try:
        prove = make_prove(args.cache, runner=runner, log_dir=args.log_dir, pin=pin)
    except PinMismatch as ex:
        print(f"prover: {ex}", file=sys.stderr)
        return 2
    prove._log_line({"kind": "run_start", "pin": prove.pin, "time": _now(),
                     "argv": list(sys.argv[1:] if argv is None else argv)})
    res, failed, cache = RW.fixpoint(bases, prove, cache=load_cache(args.cache, prove.pin))
    silent = silent_counts(args.log_dir / "decisions.jsonl", prove.pin)
    paths = path_counts(args.log_dir)
    write_json_atomic(args.out, {"selection": res, "failed": failed, "per_family": family_counts(res),
                                 "silent_rejections": silent, "path_counts": paths, "pin": prove.pin,
                                 "lean_calls": len(prove.calls), "decided_this_run": len(prove.records)})
    print(f"silent rejections per family: {json.dumps(silent)} (total {sum(silent.values())})")
    kernel = {f: cs[KERNEL_RETRY] for f, cs in paths["per_family"].items()}
    print(f"{KERNEL_RETRY} per family (sent to {RETRY_HEARTBEATS} on a kernel timeout line only): "
          f"{json.dumps(kernel)} (total {sum(kernel.values())})")
    print("paths per family (cumulative over this log dir):")
    for f, cs in paths["per_family"].items():
        print(f"  {f}: " + ", ".join(f"{k} {v}" for k, v in cs.items()))
    print(f"env_aborts {paths['env_aborts']}, resumes {paths['resumes']}, "
          f"duplicate_decisions {paths['duplicate_decisions']}")
    if paths["distinct_pins"] > 1:
        print(f"prover: warning: {args.log_dir} holds runs under {paths['distinct_pins']} pins", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
