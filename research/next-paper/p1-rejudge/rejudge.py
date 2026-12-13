"""Rejudge, on the current tree, the specs of the pinned Lean run that the workshop paper reports.

Usage: uv run python research/next-paper/p1-rejudge/rejudge.py run [--limit N] [--jobs J] [--no-lean]
       uv run python research/next-paper/p1-rejudge/rejudge.py status

The pinned store is papers/scheme-claims/lean_measured_b2cafbe.json (PAPER_STORE of measure_lean.py: collected at
1d73a80, 107 specs, 278 claim verdicts). Its specs were produced by `measure_lean.collect`, which runs
`measure_lean.units()` (every spec the paper counts, through the checker's own path: `schemes.check` +
`lean_cert.certify`, `variational.judge_file`) with Lean answered from the store (`measure_lean.Replay`).

Here the same `units()` is run at HEAD, for the unit ids of the pinned store only. No Lean is run: `Replay` answers
every Lean call from the store measured for HEAD's Lean key (lean_measured_key_<digest>.json, found by
`measure_lean.key_digest(lean_key())`), keyed by the sha of the exact theorem file. A theorem file HEAD writes that
is in no store is answered "not measured" (a failure, so it can only lower a Lean label, never a verdict to
VERIFIED) and counted as pending. Each unit's result is written to out/units/<sha of the unit id>.json as soon as
it is done, and a unit with a file is skipped on restart. Units whose pinned claims include a VERIFIED go first.
--no-lean answers every Lean call as failed (pure Python verdicts; Lean labels can only fall), into out/units_nolean/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "papers" / "scheme-claims"))
import measure_lean as M  # noqa: E402

OUT = HERE / "out" / "units"
NO_LEAN = False         # --no-lean: every Lean call answered "not measured" (failed), out/units_nolean/
PIN = M.PAPER_STORE


def uid_file(uid: str) -> Path:
    return (OUT.parent / "units_nolean" if NO_LEAN else OUT) / f"{hashlib.sha256(uid.encode()).hexdigest()[:16]}.json"


def head_store_path() -> Path:
    return M.carried_path(M.lean_key())


def order(pinned: dict) -> list[str]:
    def nver(uid):
        return sum(c["verdict"] == "VERIFIED" for c in pinned["specs"][uid]["claims"])
    return sorted(pinned["specs"], key=lambda u: (-nver(u), u))


_UNITS = None
_STORE = None


def _init():
    global _UNITS, _STORE
    _UNITS = {uid: (kind, go) for uid, kind, go in M.units()}
    p = head_store_path()
    _STORE = M.load_store(p) if p.is_file() and not NO_LEAN else {"theorems": {}, "specs": {}}


def judge(uid: str, no_lean: bool = False) -> dict:
    global NO_LEAN
    NO_LEAN = no_lean
    if _UNITS is None:
        _init()
    pinned_theorems = set(json.loads(PIN.read_text())["theorems"])
    if uid not in _UNITS:
        rec = {"uid": uid, "present_at_head": False}
    else:
        kind, go = _UNITS[uid]
        t = time.time()
        err = None
        with M.Replay(_STORE) as rp:
            try:
                decided = go()
            except Exception as e:          # an exception is a result, recorded as such
                decided, err = {"claims": []}, f"{type(e).__name__}: {e}"
        rec = {"uid": uid, "present_at_head": True, "kind": kind, "seconds": round(time.time() - t, 2),
               "error": err, "theorems": rp.used, "pending": sorted(rp.pending),
               "theorems_in_pin": sum(h in pinned_theorems for _, h in rp.used), **decided}
    uid_file(uid).write_text(json.dumps(rec, indent=1, ensure_ascii=False, default=str))
    return rec


def run(limit: int | None, jobs: int) -> None:
    uid_file("x").parent.mkdir(parents=True, exist_ok=True)
    pinned = json.loads(PIN.read_text())
    todo = [u for u in order(pinned) if not uid_file(u).is_file()]
    if limit:
        todo = todo[:limit]
    hp = head_store_path()
    print(f"HEAD {M._git('rev-parse', 'HEAD')}; Lean answers from {hp.name if hp.is_file() else 'NO STORE'}; "
          f"{'NO LEAN (every Lean call fails); ' if NO_LEAN else ''}{len(todo)} units to do", flush=True)
    t0 = time.time()
    if jobs <= 1:
        for u in todo:
            r = judge(u, NO_LEAN)
            print(f"{r.get('seconds', '-')} s  pending {len(r.get('pending', []))}  {u}", flush=True)
    else:
        with ProcessPoolExecutor(jobs) as ex:
            futs = {ex.submit(judge, u, NO_LEAN): u for u in todo}
            for f in as_completed(futs):
                r = f.result()
                print(f"{r.get('seconds', '-')} s  pending {len(r.get('pending', []))}  {futs[f]}", flush=True)
    print(f"done {len(todo)} units in {time.time() - t0:.0f} s wall", flush=True)


def status() -> None:
    pinned = json.loads(PIN.read_text())
    done = [u for u in pinned["specs"] if uid_file(u).is_file()]
    print(f"{len(done)} of {len(pinned['specs'])} units done")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "status"))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--no-lean", action="store_true")
    a = ap.parse_args()
    NO_LEAN = a.no_lean
    run(a.limit, a.jobs) if a.cmd == "run" else status()
