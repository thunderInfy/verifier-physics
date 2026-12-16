"""Amendment 2's load control (PREREG.md, Amendment 2, "Load control"; not a draw record, no rule change).

The label call of each closed base's closing site (four calls, one per base) is rerun once with the same text, harness
tree and 8,000,000 heartbeats, at twice leanrun's wall-clock guard, two jobs at a time. leanrun passes
`timeout or 900 + 5 * len(items)` from `leanrun._one` to lean_backend, which kills the Lean process at that timeout plus
120 s: for the 19-obligation label batches of these sites, 995 + 120 = 1,115 s. equiv.run passes no timeout, so this
script wraps `_one` in its own process to pass 2 * (900 + 5 * len(items) + 120) - 120 instead, which puts the kill at
twice the original (2 x 1,115 = 2,230 s). harness/ is not edited, and the harness tree stays Amendment 1's. The records go to `a2-control/` (never to the draw cache) and enter neither the draw nor any label.

  uv run python research/next-paper/seeded-referee/draw/a2_control.py --guards     # guard per call, no Lean
  uv run python research/next-paper/seeded-referee/draw/a2_control.py --run --jobs 2
  uv run python research/next-paper/seeded-referee/draw/a2_control.py --report     # writes CONTROL.md, SHA256SUMS
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_check as A  # noqa: E402  (loads draw.py)

D = A.D
OUTDIR = HERE / "a2-control"
LOAD = OUTDIR / "load-samples.txt"
HB = D.N2
CALLS: list[dict] = []


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


SLACK = 120                                 # lean_backend._run kills the Lean process at timeout + 120 s


def guard(n: int) -> int:
    return 900 + 5 * n                      # leanrun._one's default timeout


def doubled(n: int) -> int:
    """The timeout to pass so that Lean is killed at twice the original limit: 2 * (guard + 120) - 120."""
    return 2 * (guard(n) + SLACK) - SLACK


def closing_sites() -> list[dict]:
    """The four closing sites, in the order of Amendment 2's list of bases."""
    book = D.Book(D.load_records() if all((D.LEAN / f"{k}.json").is_file() for k in D.KINDS) else D.load_cache())
    out = []
    for atom, b in A.FOUR:
        _, cut, close = A.closed_lists(book, atom)
        i = close[b]
        st = book.sites[(atom, b, cut[b][i])]
        r8 = book.recs["label-8M"][st["key"]]
        out.append({"atom": atom, "base": b, "site": i + 1, "key": st["key"], "unit": st["unit"],
                    "rule": st["plant"].rule, "text": st["plant"].planted,
                    "original_8M": {"start": r8["run"]["start"], "seconds": r8["run"]["seconds"],
                                    "batch_failed": r8["out"]["batch_failed"], "jobs": r8["run"]["jobs"],
                                    "harness_tree": r8["run"]["harness_tree"]}})
    return out


def _patch(double: bool, stub: bool = False) -> None:
    lr = sys.modules["leanrun"]
    assert D.leanrun is lr and D.E.leanrun is lr, "equiv does not use the leanrun module this script patches"
    orig = lr._one

    def one(items, heartbeats, timeout):
        t = timeout or (doubled(len(items)) if double else guard(len(items)))
        CALLS.append({"items": len(items), "timeout": t, "heartbeats": heartbeats})
        if stub:
            raise lr.BatchFailed("stub: no Lean")
        return orig(items, heartbeats, t)
    lr._one = one


def guards_only(sites: list[dict]) -> list[dict]:
    """Each call's batch size and guard, with Lean stubbed out (the first batch file is the one the guard ended)."""
    orig = sys.modules["leanrun"]._one
    _patch(double=False, stub=True)
    out = []
    try:
        for s in sites:
            CALLS.clear()
            with tempfile.TemporaryDirectory() as td:
                try:
                    D.E.run({s["key"]: {"statement": s["text"], "ref": s["unit"]}}, D._refs(), HB,
                            Path(td) / "e.json", spec_of=D._specs())
                except D.leanrun.BatchFailed:
                    pass
            assert len(CALLS) == 1, CALLS
            n = CALLS[0]["items"]
            out.append({**s, "items": n, "guard": guard(n), "limit": guard(n) + SLACK, "timeout": doubled(n),
                        "control_limit": doubled(n) + SLACK})
    finally:
        sys.modules["leanrun"]._one = orig          # the stub must not outlive the guard listing (the preflight runs next)
    return out


def run_one(s: dict, meta: dict) -> dict:
    """One control call, in a worker process: draw.py's label call (run_job) with leanrun's guard doubled."""
    _patch(double=True)
    CALLS.clear()
    l0, t0, start = os.getloadavg(), time.time(), now()
    r = D.run_job("label-8M", s["key"], s["text"], s["unit"], meta)
    l1, end = os.getloadavg(), now()
    o = r["out"]
    if o["batch_failed"] is not None:
        outcome = "BatchFailed at the doubled wall-clock guard" if o["batch_failed"] == D.WALL else \
            f"BatchFailed ({o['batch_failed'][:200]})"
    else:
        outcome = f"finished: {o['equiv']['units'][s['key']]['outcome']}"
    return {"control": "PREREG.md Amendment 2, load control", "atom": s["atom"], "base": s["base"],
            "site": s["site"], "key": s["key"], "unit": s["unit"], "rule": s["rule"], "heartbeats": HB,
            "items": s["items"], "guard": s["guard"], "limit": s["limit"], "timeout": s["timeout"],
            "control_limit": s["control_limit"], "lean_batches": CALLS,
            "start": start, "end": end, "seconds": round(time.time() - t0, 1), "cpu_count": os.cpu_count(),
            "loadavg_start": [round(x, 2) for x in l0], "loadavg_end": [round(x, 2) for x in l1],
            "outcome": outcome, "input_sha256": r["input_sha256"], "statement_sha256": r["statement_sha256"],
            "out": o, "run": r["run"], "original_8M": s["original_8M"]}


def run(jobs: int) -> int:
    D.guards()
    sites = guards_only(closing_sites())
    try:                                    # Lean preflight: one trivially provable theorem through the harness
        ok = D.leanrun.run([("sr_a2_control_preflight", "(1 : Nat) + 1 = 2", "rfl")], heartbeats=D.N)
    except D.leanrun.BatchFailed as ex:
        ok = {"error": str(ex)[:200]}
    if ok != {"sr_a2_control_preflight": True}:
        sys.exit(f"refused: the Lean preflight did not reach Lean ({ok})")
    meta = {**D.run_meta(), "jobs": jobs}
    print(f"{now()} run meta: {json.dumps(meta, ensure_ascii=False)}", flush=True)
    OUTDIR.mkdir(exist_ok=True)
    todo = [s for s in sites if not (OUTDIR / f"{s['key']}.json").is_file()]
    with LOAD.open("a") as lf, ProcessPoolExecutor(max_workers=jobs) as ex:
        futs = {}
        for s in todo:
            futs[ex.submit(run_one, s, meta)] = s
            print(f"{now()} start {s['atom']} {s['base']} site {s['site']} {s['key']} Lean killed at {s['control_limit']} s",
                  flush=True)
        while futs:
            done, _ = wait(list(futs), timeout=60, return_when=FIRST_COMPLETED)
            la = os.getloadavg()
            lf.write(f"{now()} loadavg {la[0]:.2f} {la[1]:.2f} {la[2]:.2f} running {len(futs) - len(done)}\n")
            lf.flush()
            for f in done:
                s = futs.pop(f)
                r = f.result()
                (OUTDIR / f"{s['key']}.json").write_text(D.dump(r))
                print(f"{now()} done  {s['key']} {r['seconds']} s: {r['outcome']}; load {r['loadavg_start']} -> "
                      f"{r['loadavg_end']}", flush=True)
    print(f"{now()} control finished", flush=True)
    return 0


def report() -> str:
    recs = [json.loads((OUTDIR / f"{s['key']}.json").read_text()) for s in closing_sites()]
    fin = [r for r in recs if r["out"]["batch_failed"] is None]
    samples = LOAD.read_text().splitlines() if LOAD.is_file() else []
    one = [float(ln.split()[2]) for ln in samples]
    L = ["# Amendment 2: the load control", "",
         "Written by `../a2_control.py --report` from the records in this directory; do not edit. Not a draw record: "
         "these calls enter neither the draw nor any label (PREREG.md, Amendment 2, \"Load control\").", "",
         "Each closed base's closing-site label call was rerun once with the same text, harness tree and 8,000,000 "
         "heartbeats, with leanrun's wall-clock guard doubled, two jobs at a time. leanrun passes 900 + 5 x items "
         "seconds to lean_backend, which kills Lean 120 s later; this script passed 2 x (900 + 5 x items + 120) - 120 "
         "through `leanrun._one`, so Lean is killed at twice the original limit (harness/ not edited).", "",
         "| atom | base | site | entry key | items | Lean killed at, original (s) | in the control (s) | control wall (s) "
         "| outcome | load 1/5/15 min at start | at end | CPUs | original 8M call (s, outcome) |",
         "|---|---|---:|---|---:|---:|---:|---:|---|---|---|---:|---|"]
    for r in recs:
        o8 = r["original_8M"]
        L.append(f"| {r['atom']} | {r['base']} | {r['site']} | {r['key']} | {r['items']} | {r['limit']} | "
                 f"{r['control_limit']} | {r['seconds']} | {r['outcome']} | {' / '.join(map(str, r['loadavg_start']))} | "
                 f"{' / '.join(map(str, r['loadavg_end']))} | {r['cpu_count']} | {o8['seconds']}, "
                 f"{'wall-clock guard' if o8['batch_failed'] == D.WALL else o8['batch_failed']} |")
    L += ["", f"Finished within twice the guard: {len(fin)} of {len(recs)}.", "",
          "Heartbeats used are not exposed by the harness for a batch the guard ends; the cap was 8,000,000 on "
          "every call.", "",
          f"System load (1-minute average) sampled every 60 s during the control ({len(samples)} samples, "
          "`load-samples.txt`): " + (f"{min(one):.2f}-{max(one):.2f}, mean {sum(one) / len(one):.2f}." if one
                                     else "none recorded."), "",
          "Run meta (the work-branch HEAD is recorded as data in the records; the merge rebases it, so this page does "
          "not print it): " + D.md_lean(json.dumps({k: v for k, v in recs[0]["run"].items() if k != "head"},
                                                  ensure_ascii=False)) if recs else "", ""]
    if not fin:
        L += ["Reading (fixed in Amendment 2 before the run): the timeouts persist at twice the guard on 4/4 closing "
              "sites.", ""]
    else:
        L += [f"Reading (fixed in Amendment 2 before the run): the closure is load-sensitive in practice "
              f"({len(fin)} of {len(recs)} finished within twice the guard).", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--guards" in argv:
        for s in guards_only(closing_sites()):
            print(f"{s['atom']} {s['base']} site {s['site']} {s['key']}: items {s['items']}, guard {s['guard']} s "
                  f"(Lean killed at {s['limit']} s); the control passes {s['timeout']} s (killed at "
                  f"{s['control_limit']} s)")
        return 0
    if "--run" in argv:
        jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 2
        return run(jobs)
    if "--report" in argv:
        (OUTDIR / "CONTROL.md").write_text(report())
        names = sorted([f"{s['key']}.json" for s in closing_sites()] + [LOAD.name, "CONTROL.md"], key=str.encode)
        (OUTDIR / "SHA256SUMS").write_text("".join(
            f"{hashlib.sha256((OUTDIR / n).read_bytes()).hexdigest()}  {n}\n" for n in names))
        print("wrote a2-control/CONTROL.md and a2-control/SHA256SUMS")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
