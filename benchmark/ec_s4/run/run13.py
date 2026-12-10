"""EC stage 4, M7 step 4: the frozen reader on the 13 in-stage keys, primary and S readings.

Order (fixed by the task brief, and the point of it):
  1. reader tree-hash guard (tripwire.check_reader_tree); if it raises, nothing else runs and no key is read;
  2. the clone is at the KEYS.md commit with a clean working tree;
  3. the package tripwire (A2 + A2.1) over every *.jl under src/ and ext/ of the clone;
  4. check_key for each in-stage key, reading PRIMARY then S, each in its own subprocess with a wall-clock limit of
     TIMEOUT_S (fixed here before the first key runs; a key that hits it is UNKNOWN 'timeout');
  5. the M4 finding (source cons2entropy vs the M3 v) for each equations file of the keys, through ec_m4, same limit.
Outputs go to benchmark/ec_s4/run/out/: one JSON per key per reading, tripwire.json, m4_*.json, SUMMARY.json and
SUMMARY.md. The reader, the tripwire, the guard, the prereg files and KEYS.* are only read.

Usage: uv run python benchmark/ec_s4/run/run13.py [--clone PATH] [--out DIR]
       (internal) run13.py --one KEYJSON --reading R --result FILE
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
READER_DIR = ROOT / "benchmark" / "ec_s4" / "reader"
KEYS_JSON = ROOT / "benchmark" / "ec_s4" / "keys" / "KEYS.json"
DEFAULT_CLONE = Path("/home/quetictech/office-persist/structure_grep_clones/trixi-framework__Trixi.jl")
CLONE_COMMIT = "bf8b8f74d37311527e0cd5a83a212543689bb077"     # KEYS.md line 199
REPO = "trixi-framework/Trixi.jl"

TIMEOUT_S = 20 * 60          # wall clock per key per reading; fixed before the first key runs, never changed
READINGS = ("PRIMARY", "S")
DIRECTION = {"integer orientation": "orientation", "normal vector": "normal"}

for p in (str(READER_DIR), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)


def load_src_tree(clone: Path) -> dict:
    """The reader's file set: every *.jl under the clone's src/, keyed by repo-relative path (as KEYS.json's path)."""
    return {str(p.relative_to(clone)): p.read_text(encoding="utf-8", errors="replace")
            for p in sorted((clone / "src").rglob("*.jl"))}


def in_stage_keys() -> list:
    keys = json.loads(KEYS_JSON.read_text())["keys"]
    return [k for k in keys if k.get("status") == "in"]


def safe_name(key: dict) -> str:
    return f"{Path(key['path']).stem}_L{key['line']}_{key['name']}"


# ------------------------------------------------------------------------------------------- one run (subprocess)

def _one(key: dict, reading: str, clone: Path) -> dict:
    import ec_check as C
    t0 = time.monotonic()
    files = load_src_tree(clone)
    t_load = time.monotonic() - t0
    r = C.check_key(files, key["path"], key["system"], line=key["line"], name=key["name"], reading=reading,
                    direction=DIRECTION.get(key["direction"]), key_id=key["key_id"])
    r["harness"] = {"files_given": len(files), "load_s": round(t_load, 3)}
    return r


def _m4(path: str, system: str, reading: str, clone: Path) -> dict:
    import ec_m4 as M
    files = load_src_tree(clone)
    v, why, kr = M.read_function(files, path, system, "cons2entropy", reading=reading)
    out = {"path": path, "system": system, "reading": reading, "function": "cons2entropy", "reason": why}
    if why is None:
        m3 = [x.rf for x in M.m3_entropy_vars(kr)]
        out["comparison"] = M.compare_entropy_vars([x.rf for x in v], m3)
        out["v_source"] = [repr(x.rf) for x in v]
    return out


def run_sub(args: list, result: Path, timeout: int) -> tuple[dict | None, float, str | None]:
    """Run this script with `args` in a subprocess under `timeout` seconds of wall clock. Returns (result or None,
    wall seconds, error text or None)."""
    t0 = time.monotonic()
    cmd = [sys.executable, str(Path(__file__).resolve())] + args + ["--result", str(result)]
    try:
        cp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, round(time.monotonic() - t0, 3), "timeout"
    wall = round(time.monotonic() - t0, 3)
    if cp.returncode != 0 or not result.exists():
        return None, wall, f"exit {cp.returncode}: {cp.stderr[-4000:]}"
    return json.loads(result.read_text()), wall, None


# ---------------------------------------------------------------------------------------------------- main run

def git(*a, cwd=None) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=cwd, check=True).stdout.strip()


def main(clone: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    print(f"TIMEOUT_S = {TIMEOUT_S} (wall clock per key per reading)", flush=True)
    import tripwire as T
    # 1. guard
    try:
        tree = T.check_reader_tree()
    except T.ReaderTreeMismatch as e:
        (out / "GUARD_FAILED.txt").write_text(f"{e}\n")
        print(f"GUARD FAILED: {e}; no key read", flush=True)
        return 2
    pin = T.enforced_pin()
    # 2. clone state
    head = git("-C", str(clone), "rev-parse", "HEAD")
    dirty = git("-C", str(clone), "status", "--porcelain")
    if head != CLONE_COMMIT or dirty:
        (out / "CLONE_MISMATCH.txt").write_text(f"HEAD {head}, porcelain {dirty!r}\n")
        print("clone not at the KEYS commit or not clean; no key read", flush=True)
        return 3
    # 3. tripwire
    tw_files = [str(p.relative_to(clone)) for d in ("src", "ext") for p in sorted((clone / d).rglob("*.jl"))]
    t0 = time.monotonic()
    hits = T.scan_package((f, (clone / f).read_text(encoding="utf-8", errors="replace")) for f in tw_files)
    tw = {"files": tw_files, "count": len(tw_files), "fired": bool(hits),
          "hits": [{"name": h.name, "where": h.where, "form": h.form, "why": h.why} for h in hits],
          "wall_s": round(time.monotonic() - t0, 3)}
    (out / "tripwire.json").write_text(json.dumps(tw, indent=1) + "\n")
    print(f"tripwire: {len(tw_files)} files, fired={tw['fired']}, {len(hits)} hits", flush=True)
    # 4. keys
    keys = in_stage_keys()
    assert len(keys) == 13, len(keys)
    rows = []
    tmp = out / ".tmp"
    tmp.mkdir(exist_ok=True)
    for i, key in enumerate(keys, 1):
        for reading in READINGS:
            res_file = tmp / f"{i}_{reading}.json"
            if res_file.exists():
                res_file.unlink()
            r, wall, err = run_sub(["--one", json.dumps(key), "--reading", reading, "--clone", str(clone)],
                                   res_file, TIMEOUT_S)
            rec = {"n": i, "key_id": key["key_id"], "reading": reading, "wall_s": wall, "harness_error": err}
            if r is None:
                verdict = "UNKNOWN"
                reason = "timeout" if err == "timeout" else "harness error"
                rec.update(verdict=verdict, reason=reason, reason_code=reason, tags=[], result=None)
            else:
                verdict, reason = r["verdict"], r["reason"]
                rec.update(verdict=verdict, reason=reason, reason_code=r["certificate"].get("reason_code"),
                           tags=r["tags"], result=r)
            if tw["fired"]:
                rec["tripwire"] = {"verdict": "UNKNOWN", "reason": "package-level overload", "hits": tw["hits"],
                                   "counted": False}
            (out / f"{i:02d}_{safe_name(key)}_{reading}.json").write_text(json.dumps(rec, indent=1, default=str)
                                                                          + "\n")
            rows.append({k: rec[k] for k in ("n", "key_id", "reading", "verdict", "reason", "reason_code", "tags",
                                             "wall_s", "harness_error")})
            print(f"[{i:2d} {reading:7s}] {verdict:8s} {reason} ({wall} s)", flush=True)
    # 5. M4 finding, per equations file (cons2entropy), both readings
    m4 = []
    for path, system in dict.fromkeys((k["path"], k["system"]) for k in keys):
        for reading in READINGS:
            res_file = tmp / f"m4_{Path(path).stem}_{reading}.json"
            if res_file.exists():
                res_file.unlink()
            r, wall, err = run_sub(["--m4", path, "--system", system, "--reading", reading, "--clone", str(clone)],
                                   res_file, TIMEOUT_S)
            rec = r if r is not None else {"path": path, "system": system, "reading": reading, "reason": err}
            rec["wall_s"], rec["harness_error"] = wall, err
            (out / f"m4_{Path(path).stem}_{reading}.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
            m4.append({k: rec.get(k) for k in ("path", "reading", "reason", "wall_s", "harness_error")}
                      | {"equivalent": (rec.get("comparison") or {}).get("equivalent")})
            print(f"[M4 {Path(path).name} {reading}] {m4[-1]['equivalent']} {rec.get('reason')} ({wall} s)",
                  flush=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    summary = {
        "main_commit": git("rev-parse", "HEAD", cwd=ROOT),
        "main_commit_note": "HEAD of the worktree branch when the run started (branched from main)",
        "reader_tree": tree, "guard_pin": pin.describe(),
        "clone": str(clone), "clone_commit": head, "clone_clean": not dirty,
        "python": sys.version.split()[0], "python_impl": platform.python_implementation(),
        "timeout_s": TIMEOUT_S, "reader_limit_s": "600 per check (ec_check.LIMIT_SECONDS, N6)",
        "file_set": "every *.jl under the clone's src/, keyed by repo-relative path",
        "tripwire": {k: tw[k] for k in ("count", "fired", "hits", "wall_s")},
        "runs": rows, "m4": m4,
    }
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "SUMMARY.md").write_text(summary_md(summary, keys))
    print("done", flush=True)
    return 0


def summary_md(s: dict, keys: list) -> str:
    L = ["# EC s4 run on the 13 in-stage keys: raw outputs (no interpretation)", "",
         f"- main commit (worktree HEAD at start): `{s['main_commit']}`",
         f"- reader tree: `{s['reader_tree']}`", f"- guard: {s['guard_pin']}",
         f"- clone: `{REPO}` at `{s['clone_commit']}`, clean = {s['clone_clean']}",
         f"- Python {s['python']} ({s['python_impl']})",
         f"- TIMEOUT: {s['timeout_s']} s wall clock per key per reading (fixed before the first key ran); "
         f"reader's own limit {s['reader_limit_s']}",
         f"- file set given to check_key: {s['file_set']}",
         f"- tripwire (A2 + A2.1): {s['tripwire']['count']} files (src/ and ext/, list in tripwire.json), "
         f"fired = {s['tripwire']['fired']}, hits = {len(s['tripwire']['hits'])}", ""]
    for h in s["tripwire"]["hits"]:
        L.append(f"  - {h['name']} at {h['where']} ({h['form']}): {h['why']}")
    L += ["", "| # | key | reading | verdict | reason code | reason | tags | wall s |", "|---|---|---|---|---|---|---|---|"]
    for r in s["runs"]:
        k = keys[r["n"] - 1]
        L.append(f"| {r['n']} | {Path(k['path']).name}:{k['line']} {k['name']} ({k['direction']}) | {r['reading']} | "
                 f"{r['verdict']} | {r['reason_code']} | {r['reason']} | {' '.join(r['tags'])} | {r['wall_s']} |")
    L += ["", "## M4 (cons2entropy vs M3 v), raw", "", "| file | reading | equivalent | reason | wall s |",
          "|---|---|---|---|---|"]
    for m in s["m4"]:
        L.append(f"| {m['path']} | {m['reading']} | {m['equivalent']} | {m['reason']} | {m['wall_s']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", default=str(DEFAULT_CLONE))
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--one")
    ap.add_argument("--m4")
    ap.add_argument("--system")
    ap.add_argument("--reading")
    ap.add_argument("--result")
    a = ap.parse_args()
    if a.one:
        res = _one(json.loads(a.one), a.reading, Path(a.clone))
        Path(a.result).write_text(json.dumps(res, default=str))
    elif a.m4:
        res = _m4(a.m4, a.system, a.reading, Path(a.clone))
        Path(a.result).write_text(json.dumps(res, default=str))
    else:
        sys.exit(main(Path(a.clone), Path(a.out)))
