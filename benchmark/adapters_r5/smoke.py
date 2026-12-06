"""Round 5 smoke check of one adapter (benchmark/ARTIFACT_PREREG.md s15 CLARIFICATION, ADAPTER BLINDNESS): under
the round-4 sandbox (benchmark/stepmap/sb.sh), construct the state and make ONE call with a ZERO right-hand side at
a fixed dt; record pass or fail, the traceback, and the wall time. Nothing numeric beyond 'output finite and
shape-correct' is recorded (no value of the state or the output is written anywhere).

    uv run python benchmark/adapters_r5/smoke.py --adapter A.py|A.jl --repo owner/name --out SMOKE.json [--work D]
    uv run python benchmark/adapters_r5/smoke.py --adapter A.py|A.jl --fixture [--src DIR] --out SMOKE.json

ENVIRONMENTS, exactly as benchmark/stepmap/harvest_r4.py and harvest.py use them: a repository's Python adapter runs
with /tmp/w0708/h3/py/<owner>__<name>/bin/python -I and src = /tmp/w0708/h3/src/<owner>__<name>; a Julia adapter with
/tmp/w0708/julia/bin/julia --startup-file=no --project=/tmp/w0708/h3/jl/<owner>__<name>; both through harvest.py's
_timed_sb (sb.sh: no network, read-only file system, only the work directory writable), timeout 600 s (harvest.py
T_PROBE). The environment is OK iff, as harvest_r4.env_check: the round-3 status (out/harvest_env/status.json) is
OK, the done marker is present, no failed marker, and the checkout's .h3_commit equals the record commit, which must
also equal population_archives.json's commit. A repository whose environment is not OK is 'not run (environment)':
neither a pass nor an adapter failure, and no rewrite follows.  # S15-OPEN: environment not OK at smoke time
--fixture (development and tests only; never for a population repository): the worktree's .venv Python
(harvest.py PY) with src = --src, or Julia with no --project; same sandbox and timeout.

The adapter is copied into the work directory (sb.sh hides the rest of /tmp) and run from there; the log names the
original path and its sha256 (the manifest check compares it with the frozen adapter). Status: 'pass' iff the
runner reports the state built, one call returned, and the output shape-correct and finite; 'fail' otherwise, with
the traceback (the runner's, or the sandbox's stderr tail when the runner wrote nothing, or 'timeout').
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STEPMAP = os.path.join(ROOT, "benchmark", "stepmap")
RUN_PY = os.path.join(HERE, "smoke_run.py")
RUN_JL = os.path.join(HERE, "smoke_run.jl")
SCHEMA = "adapters_r5/smoke v1"
FIXTURE = "FIXTURE (no repository; development and tests only)"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _harvest():
    if STEPMAP not in sys.path:
        sys.path.insert(0, STEPMAP)
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    return sys.modules.get("harvest_for_r5_smoke") or _load("harvest_for_r5_smoke", os.path.join(STEPMAP,
                                                                                                  "harvest.py"))


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def language_of(adapter):
    ext = os.path.splitext(adapter)[1]
    if ext == ".py":
        return "python"
    if ext == ".jl":
        return "julia"
    raise SystemExit(f"an adapter is a .py or .jl file: {adapter}")


def env_check(repo, H=None):
    """-> (ok, reason) for a population repository's round-3 environment (harvest_r4.env_check's conditions)."""
    H = H or _harvest()
    arch = json.load(open(os.path.join(STEPMAP, "population_archives.json")))["archives"].get(repo)
    if arch is None:
        return False, "not in population_archives.json"
    st = json.load(open(H.ENV_STATUS))["repositories"].get(repo)
    if st is None:
        return False, "no environment recorded"
    d = H.repo_dir(repo)
    co = f"{H.H3}/src/{d}/.h3_commit"
    checked = open(co).read().strip() if os.path.exists(co) else None
    if st["status"] != "OK":
        return False, st.get("reason") or f"round-3 status {st['status']}"
    if not os.path.exists(f"{H.H3}/done.{d}") or os.path.exists(f"{H.H3}/failed.{d}"):
        return False, "install markers differ from round 3"
    if checked != st.get("record_commit") or checked != arch["commit"]:
        return False, f"checkout {checked} is not the record commit {arch['commit']}"
    return True, None


def command(lang, adapter_copy, out_json, repo=None, src=None, H=None):
    H = H or _harvest()
    if lang == "python":
        if repo is None:
            return (H.PY, "-I", RUN_PY, adapter_copy, src or "", out_json)
        return (H._env_python(repo), "-I", RUN_PY, adapter_copy, f"{H.H3}/src/{H.repo_dir(repo)}", out_json)
    if repo is None:
        return (H.JL, "--startup-file=no", RUN_JL, adapter_copy, out_json)
    return (H.JL, "--startup-file=no", f"--project={H.H3}/jl/{H.repo_dir(repo)}", RUN_JL, adapter_copy, out_json)


def _rel(path):
    a = os.path.abspath(path)
    return os.path.relpath(a, ROOT) if a.startswith(ROOT + os.sep) else os.path.basename(a)


def smoke(adapter, out, repo=None, fixture=False, src=None, work=None, timeout=None):
    """Run the smoke check and write the log to out. Returns the log."""
    H = _harvest()
    if (repo is None) == (not fixture):
        raise SystemExit("give exactly one of --repo or --fixture")
    lang = language_of(adapter)
    log = {"schema": SCHEMA, "repo": repo if repo else FIXTURE, "language": lang, "adapter": _rel(adapter),
           "adapter_sha256": sha256(adapter), "t0": "0.0", "dt": "0.125", "rhs": "zero",
           "state": "Float64: 1.0 for a scalar SHAPE, else ones(SHAPE)",
           "runner_sha256": {_rel(p): sha256(p) for p in (os.path.abspath(__file__), RUN_PY, RUN_JL, H.SB)}}
    if repo is not None:
        ok, why = env_check(repo, H)
        log["env"] = {"kind": "repository", "ok": ok, "reason": why}
        if not ok:
            log["result"] = {"status": "not run", "reason": f"environment: {why}", "traceback": None}
            log["wall_s"] = None
            _write(out, log)
            return log
    else:
        log["env"] = {"kind": "fixture", "ok": True, "reason": None, "src": _rel(src) if src else None}
    work = work or os.path.join("/tmp/adapters_r5_smoke", log["adapter_sha256"][:16])
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    copy = os.path.join(work, os.path.basename(adapter))
    shutil.copyfile(adapter, copy)
    res_json = os.path.join(work, "smoke_result.json")
    # the runner's cwd is the work directory, so a relative fixture --src must be made absolute here (the log keeps
    # it relative, above); a population repository's src is already absolute
    cmd = command(lang, copy, res_json, repo=repo, src=os.path.abspath(src) if src else src, H=H)
    t = time.monotonic()
    with open(os.path.join(work, "sandbox.log"), "a") as lf:
        st, tail = H._timed_sb(work, timeout or H.T_PROBE, cmd, lf)
    log["wall_s"] = round(time.monotonic() - t, 2)
    log["sandbox_exit"] = st
    inner = json.load(open(res_json)) if os.path.exists(res_json) else None
    if inner is None:
        tb = f"timeout after {timeout or H.T_PROBE} s\n" if st == "timeout" else \
            "the runner wrote no result; sandbox stderr tail:\n" + tail
        log["result"] = {"status": "fail", "stage": None, "traceback": tb}
    else:
        r = {k: inner.get(k) for k in ("stage", "constructs", "called", "returned", "shape_ok", "finite",
                                       "contract_declared", "traceback")}
        r["status"] = "pass" if inner.get("ok") is True and st == "ok" else "fail"
        if r["status"] == "fail" and not r["traceback"]:
            r["traceback"] = f"sandbox exit '{st}'; stderr tail:\n{tail}"
        log["result"] = r
    log["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    _write(out, log)
    return log


def _write(out, log):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(log, fh, indent=1, sort_keys=True)
        fh.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo")
    ap.add_argument("--fixture", action="store_true")
    ap.add_argument("--src")
    ap.add_argument("--work")
    a = ap.parse_args(argv)
    log = smoke(a.adapter, a.out, repo=a.repo, fixture=a.fixture, src=a.src, work=a.work)
    print(json.dumps({"status": log["result"]["status"], "wall_s": log.get("wall_s")}))
    return 0 if log["result"]["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
