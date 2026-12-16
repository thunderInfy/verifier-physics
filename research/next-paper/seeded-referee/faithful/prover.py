"""The Lean batch prover for `rewrite.fixpoint` (RULES.md section 5, this directory): `make_prove` returns the
`prove(obligations) -> {name: bool}` that section 6's loop calls at execution.

Section 5's route, as implemented here:
  1. all obligations of a call in ONE batch through `../harness/leanrun.py` `run` at `maxHeartbeats` 4000000;
  2. the rejected ones whose error lines hold a heartbeat error (HEARTBEAT_ERROR) once more, as ONE batch, at
     8000000; whatever that batch says is final;
  3. a batch that raises `leanrun.BatchFailed` on the wall-clock guard (or on another harness failure, reading d):
     each of its obligations alone, at the same budget (an obligation that fails alone at 4000000 with a heartbeat
     error still goes to step 2); one that hits the guard alone has failed, reason `timeout`.
Nothing else is retried; the tactic texts are `rewrite.py`'s, passed through unchanged.

Every decided obligation gets a record: name, item, base, site_key, statement, result, reason (`proved`, `proved at
8000000`, `rejected`, `heartbeat`, `timeout`), the budget it was decided at, its error lines and every Lean attempt.
With `log_dir`, records go to `log_dir/decisions.jsonl`, one line per runner call to `log_dir/batches.jsonl` (budget,
size, outcome, seconds) and each call's error file (leanrun's `log=`) to `log_dir/errors/`. With `cache_path`, the
decided results `{statement: bool}` are written atomically (temp file + rename) after every runner call; a crashed run
resumes with `fixpoint(bases, make_prove(...), cache=load_cache(path))`.

Reading of RULES.md section 5 (the points the text leaves open; the rule file is not changed):
  a. "An obligation not proved with a heartbeat error": an obligation counts as a heartbeat failure if ANY of its
     error lines (leanrun's `{name: [error lines]}`, at most three per theorem, each the first line of Lean's message)
     contains HEARTBEAT_ERROR. Its other lines do not matter.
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
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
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
WALL_CLOCK = "timeout"                  # leanrun's BatchFailed message for the wall-clock guard
ENVIRONMENT = ("Lean not available", "Mathlib not built")      # BatchFailed messages: no Lean ran (reading d)
REASONS = ("proved", f"proved at {RETRY_HEARTBEATS}", "rejected", "heartbeat", "timeout")


def is_heartbeat_error(lines: list[str]) -> bool:
    return any(HEARTBEAT_ERROR in ln for ln in lines)


def load_cache(path: Path | None) -> dict[str, bool]:
    """The `{statement: bool}` cache a previous run wrote ({} if there is none yet)."""
    if path is None or not Path(path).exists():
        return {}
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, bool) for k, v in data.items()):
        raise ValueError(f"{path}: not a {{statement: bool}} cache")
    return data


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


class Prover:
    """`prove(obligations) -> {name: bool}` for `rewrite.fixpoint`; see the module docstring. `records` holds every
    decided obligation's record, `calls` every runner call, over the prover's life."""

    def __init__(self, cache_path: Path | None = None, runner=leanrun.run, log_dir: Path | None = None):
        self.cache_path = Path(cache_path) if cache_path is not None else None
        self.runner = runner
        self.log_dir = Path(log_dir) if log_dir is not None else None
        self.disk = load_cache(self.cache_path)       # what the cache file holds; grows with every decision
        self.records: list[dict] = []
        self.calls: list[dict] = []
        self._decided: dict[str, dict] = {}            # this call's decisions, by name
        self._tmp = None
        if self.log_dir is not None:
            (self.log_dir / "errors").mkdir(parents=True, exist_ok=True)
            bl = self.log_dir / "batches.jsonl"
            self._n0 = len(bl.read_text().splitlines()) if bl.exists() else 0   # a resumed run keeps numbering
        else:
            self._tmp = tempfile.TemporaryDirectory(prefix="sr-prover-")
            self._n0 = 0

    # ------------------------------------------------------------ one runner call
    def _call(self, obl: list[dict], heartbeats: int, alone: bool) -> dict[str, tuple[str, list[str]]] | str:
        """{name: ("ok" | "rejected", error lines)} of one batch, or the BatchFailed message (reading d: raised
        again if it is an ENVIRONMENT one)."""
        idx = self._n0 + len(self.calls) + 1
        errdir = self.log_dir / "errors" if self.log_dir is not None else Path(self._tmp.name)
        log = errdir / f"batch{idx:05d}-{heartbeats}.json"
        items = [(o["name"], o["statement"], o["proof"]) for o in obl]
        stats: dict = {}
        t0 = time.monotonic()
        call = {"batch": idx, "heartbeats": heartbeats, "n": len(items), "alone": alone,
                "names": [o["name"] for o in obl]}
        try:
            got = self.runner(items, heartbeats, log=log, stats=stats)
        except leanrun.BatchFailed as ex:
            call |= {"outcome": "BatchFailed", "detail": str(ex)[:500], "seconds": round(time.monotonic() - t0, 1)}
            self._note_call(call)
            if str(ex).startswith(ENVIRONMENT):
                raise                                  # reading d: no Lean ran, not a proof result
            return str(ex)
        call |= {"outcome": "ran", "seconds": round(time.monotonic() - t0, 1), "lean_files": stats.get("lean_files")}
        if set(got) != set(call["names"]) or not all(isinstance(v, bool) for v in got.values()):
            call["outcome"] = "bad answer"
            self._note_call(call)
            raise ValueError(f"runner answered {sorted(set(got) ^ set(call['names']))[:5]} not as sent")
        errors = json.loads(log.read_text()) if log.exists() else {}
        call["rejected"] = sum(not v for v in got.values())
        self._note_call(call)
        return {n: ("ok", []) if ok else ("rejected", list(errors.get(n, []))) for n, ok in got.items()}

    def _note_call(self, call: dict) -> None:
        self.calls.append(call)
        if self.log_dir is not None:
            with (self.log_dir / "batches.jsonl").open("a") as f:
                f.write(json.dumps(call, ensure_ascii=False, sort_keys=True) + "\n")

    def _run(self, obl: list[dict], heartbeats: int, attempts: dict) -> bool:
        """One runner call; settles what it decides and rewrites the cache file. False on a BatchFailed (nothing
        settled), except for a batch of one, which is then decided: `timeout` on the wall-clock guard (reading c),
        `rejected` on another harness BatchFailed (reading d)."""
        res = self._call(obl, heartbeats, alone=len(obl) == 1)
        if isinstance(res, str):
            if len(obl) > 1:
                return False
            res = {obl[0]["name"]: ("timeout" if res == WALL_CLOCK else "rejected",
                                    [f"leanrun BatchFailed, run alone: {res[:300]}"])}
        for o in obl:
            status, errs = res[o["name"]]
            attempts[o["name"]].append({"heartbeats": heartbeats, "batch_size": len(obl), "outcome": status,
                                        "errors": errs})
            self._settle(o, status, errs, heartbeats, attempts)
        self._flush()
        return True

    def _stage(self, obl: list[dict], heartbeats: int, attempts: dict) -> None:
        """One budget: the batch, then each obligation alone if the batch raised BatchFailed."""
        if not self._run(obl, heartbeats, attempts):
            for o in obl:
                self._run([o], heartbeats, attempts)

    # ------------------------------------------------------------ decisions
    def _settle(self, o: dict, status: str, errs: list[str], heartbeats: int, attempts: dict) -> None:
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
               "statement": o["statement"], "result": status == "ok", "reason": reason, "heartbeats": heartbeats,
               "errors": errs, "attempts": attempts[o["name"]]}
        self._decided[o["name"]] = rec
        self.records.append(rec)
        self.disk[o["statement"]] = rec["result"]
        if self.log_dir is not None:
            with (self.log_dir / "decisions.jsonl").open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")

    def _flush(self) -> None:
        if self.cache_path is not None:
            write_json_atomic(self.cache_path, self.disk)

    def __call__(self, obligations: list[dict]) -> dict[str, bool]:
        names = [o["name"] for o in obligations]
        if len(set(names)) != len(names):
            raise ValueError("obligation names must be unique within a call")
        if not obligations:
            return {}
        self._decided = {}
        attempts: dict[str, list] = {n: [] for n in names}
        self._stage(obligations, HEARTBEATS, attempts)
        retry = [o for o in obligations if o["name"] not in self._decided]     # heartbeat failures at 4000000
        if retry:
            self._stage(retry, RETRY_HEARTBEATS, attempts)
        missing = set(names) - set(self._decided)
        if missing:
            raise RuntimeError(f"undecided obligations {sorted(missing)[:5]}")
        return {n: self._decided[n]["result"] for n in names}


def make_prove(cache_path: Path | None, runner=leanrun.run, log_dir: Path | None = None) -> Prover:
    """`prove(obligations) -> {name: bool}` for `rewrite.fixpoint`, by RULES.md section 5 (module docstring)."""
    return Prover(cache_path, runner, log_dir)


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


def main(argv: list[str] | None = None, runner=leanrun.run) -> int:
    import rewrite as RW
    ap = argparse.ArgumentParser(description="RULES.md section 6's fixpoint with section 5's Lean prover")
    ap.add_argument("--bases", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True, help="{statement: bool}; resumed from if it exists")
    ap.add_argument("--log-dir", type=Path, required=True)
    args = ap.parse_args(argv)
    if runner is leanrun.run and Path(leanrun.__file__).resolve() != SR / "harness" / "leanrun.py":
        ap.error(f"leanrun imported from {leanrun.__file__}, not the study harness")
    bases = json.loads(args.bases.read_text())
    prove = make_prove(args.cache, runner=runner, log_dir=args.log_dir)
    res, failed, cache = RW.fixpoint(bases, prove, cache=load_cache(args.cache))
    write_json_atomic(args.out, {"selection": res, "failed": failed, "per_family": family_counts(res),
                                 "lean_calls": len(prove.calls), "decided_this_run": len(prove.records)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
