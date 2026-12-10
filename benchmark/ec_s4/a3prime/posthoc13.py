"""EC s4, A3' DRAFT on the 13 known keys: POST HOC, NOT A PREDICTION.

The 13 keys of run 13 were read (bodies, tripwire hits, the run report) before A3' was drafted, and A3' was
written with them in view. Nothing this script prints is a prediction or a blind result; every output says so.

It does what run13.py does, in the same order, with the A3' draft in place of the frozen reader and tripwire:
  1. records the draft reader's tree hash (files and git HEAD). There is NO freeze check: A3' is not frozen; the
     frozen reader (benchmark/ec_s4/reader) and its pin are not used and not touched;
  2. the clone is at the KEYS.md commit with a clean working tree;
  3. the A3' package tripwire (tripwire_a3.py: the frozen A2 + A2.1 scan, then A3' discharges) over every *.jl
     under src/ and ext/ of the clone;
  4. check_key (draft) for each in-stage key, PRIMARY then S, each in its own subprocess with run13.py's wall-clock
     limit (TIMEOUT_S = 1200);
  5. the M4 finding (cons2entropy vs the M3 v) per equations file, through the draft ec_m4, same limit.
run13.py and benchmark/ec_s4/run/out are not edited or written. Outputs: benchmark/ec_s4/a3prime/out/posthoc13/.

Usage: uv run python benchmark/ec_s4/a3prime/posthoc13.py [--clone PATH] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DRAFT = HERE / "reader"
KEYS_JSON = ROOT / "benchmark" / "ec_s4" / "keys" / "KEYS.json"
DEFAULT_CLONE = Path("/home/quetictech/office-persist/structure_grep_clones/trixi-framework__Trixi.jl")
CLONE_COMMIT = "bf8b8f74d37311527e0cd5a83a212543689bb077"     # KEYS.md line 199, as run13.py
REPO = "trixi-framework/Trixi.jl"
TIMEOUT_S = 20 * 60          # run13.py's limit
READINGS = ("PRIMARY", "S")
DIRECTION = {"integer orientation": "orientation", "normal vector": "normal"}
LABEL = "post hoc, not a prediction"

sys.path.insert(0, str(HERE))


def load_tree(clone: Path, sub: str) -> dict:
    return {str(p.relative_to(clone)): p.read_text(encoding="utf-8", errors="replace")
            for p in sorted((clone / sub).rglob("*.jl"))}


def in_stage_keys() -> list:
    return [k for k in json.loads(KEYS_JSON.read_text())["keys"] if k.get("status") == "in"]


def safe_name(key: dict) -> str:
    return f"{Path(key['path']).stem}_L{key['line']}_{key['name']}"


def _one(key: dict, reading: str, clone: Path) -> dict:
    import tripwire_a3  # noqa: F401  (draft reader first on sys.path)
    import ec_check as C
    t0 = time.monotonic()
    files = load_tree(clone, "src")
    t_load = time.monotonic() - t0
    r = C.check_key(files, key["path"], key["system"], line=key["line"], name=key["name"], reading=reading,
                    direction=DIRECTION.get(key["direction"]), key_id=key["key_id"])
    r["harness"] = {"files_given": len(files), "load_s": round(t_load, 3)}
    return r


def _m4(path: str, system: str, reading: str, clone: Path) -> dict:
    import tripwire_a3  # noqa: F401
    import ec_m4 as M
    files = load_tree(clone, "src")
    v, why, kr = M.read_function(files, path, system, "cons2entropy", reading=reading)
    out = {"path": path, "system": system, "reading": reading, "function": "cons2entropy", "reason": why}
    if why is None:
        m3 = [x.rf for x in M.m3_entropy_vars(kr)]
        out["comparison"] = M.compare_entropy_vars([x.rf for x in v], m3)
        out["v_source"] = [repr(x.rf) for x in v]
    return out


def run_sub(args: list, result: Path, timeout: int):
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


def git(*a, cwd=None) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=cwd, check=True).stdout.strip()


def main(clone: Path, out: Path) -> int:
    import tripwire_a3 as TW
    out.mkdir(parents=True, exist_ok=True)
    print(f"{LABEL.upper()}; TIMEOUT_S = {TIMEOUT_S}", flush=True)
    tree_files = TW.A2.files_tree_hash(DRAFT)
    tree_head = TW.A2.git_head_tree(ROOT, "benchmark/ec_s4/a3prime/reader")
    head = git("-C", str(clone), "rev-parse", "HEAD")
    dirty = git("-C", str(clone), "status", "--porcelain")
    if head != CLONE_COMMIT or dirty:
        (out / "CLONE_MISMATCH.txt").write_text(f"HEAD {head}, porcelain {dirty!r}\n")
        print("clone not at the KEYS commit or not clean; no key read", flush=True)
        return 3
    t0 = time.monotonic()
    src, ext = load_tree(clone, "src"), load_tree(clone, "ext")
    tw = TW.judge_package(src, ext)
    tw["files"] = sorted(src) + sorted(ext)
    tw["wall_s"] = round(time.monotonic() - t0, 3)
    tw["label"] = LABEL
    (out / "tripwire_a3.json").write_text(json.dumps(tw, indent=1, default=str) + "\n")
    print(f"A3' tripwire: A2 hits {len(tw['a2_hits'])}, discharged {len(tw['discharged'])}, remaining "
          f"{len(tw['remaining'])}, fired={tw['fired']}", flush=True)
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
            rec = {"label": LABEL, "n": i, "key_id": key["key_id"], "reading": reading, "wall_s": wall,
                   "harness_error": err}
            if r is None:
                reason = "timeout" if err == "timeout" else "harness error"
                rec["reader"] = {"verdict": "UNKNOWN", "reason": reason, "reason_code": reason, "tags": []}
                counted = TW.combine(tw, {"verdict": "UNKNOWN", "reason": reason, "tags": [],
                                          "certificate": {"reason_code": reason}})
                rec["result"] = None
            else:
                rec["reader"] = {"verdict": r["verdict"], "reason": r["reason"],
                                 "reason_code": r["certificate"].get("reason_code"), "tags": r["tags"]}
                counted = TW.combine(tw, r)
                rec["result"] = r
            rec["counted"] = counted
            rec["tripwire_a3"] = {k: tw[k] for k in ("fired", "remaining", "scope_line", "preference_settings",
                                                     "tags")}
            (out / f"{i:02d}_{safe_name(key)}_{reading}.json").write_text(json.dumps(rec, indent=1, default=str)
                                                                          + "\n")
            reasons_all = ((r or {}).get("certificate") or {}).get("reasons_all") or []
            rows.append({"n": i, "key_id": key["key_id"], "reading": reading, "verdict": counted["verdict"],
                         "reason": counted["reason"], "reason_code": counted["reason_code"],
                         "tags": counted["tags"], "verdict_text": counted["verdict_text"],
                         "reader_verdict": rec["reader"]["verdict"], "reader_reason": rec["reader"]["reason"],
                         "reasons_all": [f"{x['rank']} {x['code']}: {x['detail']} ({x['loc']})"
                                         for x in reasons_all],
                         "recheck_ok": ((r or {}).get("recheck") or {}).get("ok"),
                         "preference_settings": ((r or {}).get("certificate") or {}).get("preference_settings"),
                         "wall_s": wall, "harness_error": err})
            print(f"[{i:2d} {reading:7s}] {counted['verdict']:8s} {counted['reason']} {counted['tags']} "
                  f"({wall} s)", flush=True)
    m4 = []
    for path, system in dict.fromkeys((k["path"], k["system"]) for k in keys):
        for reading in READINGS:
            res_file = tmp / f"m4_{Path(path).stem}_{reading}.json"
            if res_file.exists():
                res_file.unlink()
            r, wall, err = run_sub(["--m4", path, "--system", system, "--reading", reading, "--clone", str(clone)],
                                   res_file, TIMEOUT_S)
            rec = r if r is not None else {"path": path, "system": system, "reading": reading, "reason": err}
            rec["wall_s"], rec["harness_error"], rec["label"] = wall, err, LABEL
            (out / f"m4_{Path(path).stem}_{reading}.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
            m4.append({k: rec.get(k) for k in ("path", "reading", "reason", "wall_s", "harness_error")}
                      | {"equivalent": (rec.get("comparison") or {}).get("equivalent")})
            print(f"[M4 {Path(path).name} {reading}] {m4[-1]['equivalent']} {rec.get('reason')} ({wall} s)",
                  flush=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    summary = {"label": LABEL, "worktree_head": git("rev-parse", "HEAD", cwd=ROOT),
               "draft_reader_tree": {"files": tree_files, "git HEAD": tree_head},
               "frozen": False, "clone": str(clone), "clone_commit": head, "clone_clean": not dirty,
               "python": sys.version.split()[0], "python_impl": platform.python_implementation(),
               "timeout_s": TIMEOUT_S, "file_set": "every *.jl under the clone's src/ (reader); src/ and ext/ "
                                                   "(A3' tripwire)",
               "tripwire_a3": {k: tw[k] for k in ("a2_fired", "fired", "remaining", "discharged", "scope_line",
                                                  "preference_settings", "wall_s")},
               "runs": rows, "m4": m4}
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=1, default=str) + "\n")
    (out / "SUMMARY.md").write_text(summary_md(summary, keys))
    print("done", flush=True)
    return 0


def summary_md(s: dict, keys: list) -> str:
    tw = s["tripwire_a3"]
    L = ["# EC s4, A3' draft on the 13 known keys: POST HOC, NOT A PREDICTION (raw outputs)", "",
         "Every line below is post hoc, not a prediction: the keys, their tripwire hits and the run-13 report were "
         "read before A3' was drafted, and A3' was written with them in view.", "",
         f"- worktree HEAD: `{s['worktree_head']}`; draft reader tree (NOT frozen): files "
         f"`{s['draft_reader_tree']['files']}`, git HEAD `{s['draft_reader_tree']['git HEAD']}`",
         f"- clone: `{REPO}` at `{s['clone_commit']}`, clean = {s['clone_clean']}",
         f"- Python {s['python']} ({s['python_impl']}); TIMEOUT {s['timeout_s']} s per key per reading",
         f"- A3' tripwire: A2 fired = {tw['a2_fired']}; after A3': fired = {tw['fired']}, "
         f"{len(tw['discharged'])} discharged, {len(tw['remaining'])} remaining", ""]
    for h in tw["discharged"]:
        L.append(f"  - discharged: {h['name']} at {h['where']}: {h['a3']}")
    for h in tw["remaining"]:
        L.append(f"  - REMAINING: {h['name']} at {h['where']}: {h['a3']}")
    if tw["scope_line"]:
        L.append(f"- scope line: {tw['scope_line']}")
    if tw["preference_settings"]:
        L.append("- preference settings (package defaults): " + "; ".join(
            f"{p['setting']} = {p['value']!r} ({p['constant']}, {p['where']})" for p in tw["preference_settings"]))
    L += ["", "| # | key | reading | counted verdict (post hoc) | reason | tags | reader alone | wall s |",
          "|---|---|---|---|---|---|---|---|"]
    for r in s["runs"]:
        k = keys[r["n"] - 1]
        L.append(f"| {r['n']} | {Path(k['path']).name}:{k['line']} {k['name']} ({k['direction']}) | {r['reading']} | "
                 f"{r['verdict']} | {r['reason'] or ''} | {' '.join(r['tags'])} | {r['reader_verdict']} | "
                 f"{r['wall_s']} |")
    L += ["", "## M4 (cons2entropy vs M3 v), post hoc", "", "| file | reading | equivalent | reason | wall s |",
          "|---|---|---|---|---|"]
    for m in s["m4"]:
        L.append(f"| {m['path']} | {m['reading']} | {m['equivalent']} | {m['reason']} | {m['wall_s']} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", default=str(DEFAULT_CLONE))
    ap.add_argument("--out", default=str(HERE / "out" / "posthoc13"))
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
