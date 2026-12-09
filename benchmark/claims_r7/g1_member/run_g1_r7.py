"""Round 7, G1: the probe run of Trixi.jl #0 and #1 on the frozen writer adapters (PREREG_R7.md, entries "Round 7, G1"
of 2026-12-08 and "Round 7, G1: adapter writers ..." of 2026-12-09).

    uv run python benchmark/claims_r7/g1_member/run_g1_r7.py run RUN        # RUN: a directory outside the worktree
    uv run python benchmark/claims_r7/g1_member/run_g1_r7.py archive RUN [--dest DIR]
    uv run python benchmark/claims_r7/g1_member/run_g1_r7.py outcomes [DIR]

`run`, in order: (1) the freeze check (smoke_g1_r7.py `freeze --check`: FREEZE_G1_R7.json equals a fresh build, so the
smoke record and the sha256 of every probe code file are the frozen ones); (2) every key of the freeze must be PASS and
its adapter must hash to the freeze's sha256 (refused otherwise, before anything runs); (3) the environment check of
the G1 smoke (smoke_g1_r7.g1_env_check: the round 7 tree's markers and record commit); (4) per key, in key order,
probe_g1_r7.probe_entry (round 5's probe_entry with the G1 member channel and launch) on the entry built from the
freeze as run_r6._ready builds a fresh-writer entry (READY, language from resolution.json, default_config by
run_r6._default_config). RUN/state.json is resumable (a key already recorded is not probed again) and refuses a restart
after a driver, freeze or probe-code file changed. Wall time per key in state.json and run.log.

`outcomes`: probe_g1_r7.outcome_of per key of the archived state.json. No grade is computed here; report_g1_r7.py
grades with report_r5's verdict path.

No rerun after an outcome: a NOT REACHED (member ...) is final (2026-12-09 entry, item 1).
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
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R7 = os.path.dirname(HERE)
ME = os.path.abspath(__file__)


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("probe_g1_r7_for_run_g1", os.path.join(HERE, "probe_g1_r7.py"))
SG = _load("smoke_g1_r7_for_run_g1", os.path.join(R7, "g1_writers", "smoke_g1_r7.py"))
D6 = _load("run_r6_for_run_g1", os.path.join(ROOT, "benchmark", "claims_r6", "run_r6.py"))
R, MF = P.R, P.MF

FREEZE = os.path.join(R7, "g1_writers", "FREEZE_G1_R7.json")
ARCHIVE = os.path.join(HERE, "run_g1_r7")
SCHEMA = "claims_r7/g1 run v1"
WT_PREFIX = ROOT + os.sep            # the run's absolute paths into the worktree (the adapter file in the trace)
NOT_ARCHIVED = (
    (lambda parts: "depot" in parts, "Julia depot written by the probe sandbox (compile caches)"),
    (lambda parts: ".config" in parts or ".mpl" in parts, "user config written by the probe sandbox"),
    (lambda parts: "__pycache__" in parts, "Python bytecode cache"),
)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _dump(path, doc):
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    os.replace(path + ".tmp", path)


# ---------------------------------------------------------------- the frozen adapters

def freeze_check(freeze_path=FREEZE):
    """smoke_g1_r7.py `freeze --check`: the committed freeze equals a fresh build (smoke record, probe code sha256)."""
    fresh = SG._dump(SG.freeze_doc(json.loads(SG.SMOKE_JSON.read_text())))
    with open(freeze_path, encoding="utf-8") as fh:
        if fh.read() != fresh:
            raise SystemExit("REFUSED: FREEZE_G1_R7.json differs from a fresh build (smoke record or probe code "
                             "changed since the freeze); no probe")


def entries(freeze=None, root=ROOT):
    """{key: manifest-style entry} from the freeze. Refuses a key that is not PASS, not a G1 key, or whose adapter does
    not hash to the freeze's sha256."""
    freeze = freeze if freeze is not None else json.load(open(FREEZE, encoding="utf-8"))
    out = {}
    for k in freeze["keys"]:
        key = k["key"]
        if not P.is_g1(key) or P.G1_KEYS[key]["claim"] != k["claim"]:
            raise SystemExit(f"REFUSED: {key} ({k['claim']}) is not a G1 key of probe_g1_r7")
        if k["final"] != "PASS":
            raise SystemExit(f"REFUSED: {key}: freeze final {k['final']!r}, no adapter to probe")
        path = os.path.join(root, k["adapter"])
        got = sha256(path)
        if got != k["adapter_sha256"]:
            raise SystemExit(f"REFUSED: {k['adapter']} sha256 {got} is not the frozen {k['adapter_sha256']}")
        res = json.load(open(os.path.join(os.path.dirname(path), "resolution.json"), encoding="utf-8"))
        if res.get("status") != "RESOLVED" or not res.get("language"):
            raise SystemExit(f"{key}: resolution.json is not RESOLVED with a language")
        out[key] = {"key": key, "repo": P.REPO, "claims": [k["claim"]], "status": MF.READY,
                    "adapter": k["adapter"], "adapter_sha256": got, "language": res["language"],
                    "default_config": D6._default_config(res), "origin": "G1 writer (FREEZE_G1_R7.json)"}
    if set(out) != set(P.G1_KEYS):
        raise SystemExit(f"REFUSED: the freeze has keys {sorted(out)}, the G1 keys are {sorted(P.G1_KEYS)}")
    return out


def env_check():
    ok, why = SG.g1_env_check(P.REPO)
    return {P.REPO: {"status": "OK" if ok else "FAILED", "reason": why}}


def kind_files():
    return {os.path.relpath(p, ROOT): p for p in [ME, FREEZE, *map(str, SG.PROBE_CODE)]}


# ---------------------------------------------------------------- the run

def run(run_dir, *, probe=None, freeze_path=FREEZE, env=None):
    run_dir = os.path.abspath(run_dir)
    if run_dir == ROOT or run_dir.startswith(ROOT + os.sep):
        raise SystemExit("REFUSED: RUN must be outside the worktree (the sandbox mounts the worktree read-only)")
    freeze_check(freeze_path)
    es = entries(json.load(open(freeze_path, encoding="utf-8")))
    os.makedirs(run_dir, exist_ok=True)
    statef = os.path.join(run_dir, "state.json")
    hashes = {k: sha256(p) for k, p in kind_files().items()}
    state = json.load(open(statef)) if os.path.exists(statef) else {"schema": SCHEMA, "starts": [], "keys": {},
                                                                     "wall_s": {}}
    with open(os.path.join(run_dir, "run.log"), "a") as log:
        if state["starts"] and state["starts"][0]["sha256"] != hashes:
            log.write(f"REFUSED restart {now()}: a driver, freeze or probe-code file changed since the first start\n")
            raise SystemExit("REFUSED: code changed since the first start: not the same run")
        env = env if env is not None else env_check()
        state["starts"].append({"at": now(), "sha256": hashes, "env": env, "done_before": sorted(state["keys"])})
        _dump(statef, state)
        log.write(f"start {now()} env {env[P.REPO]['status']}; {len(state['keys'])} keys already done\n")
        log.flush()
        probe = probe or P.probe_entry
        for key in sorted(es):
            if key in state["keys"]:
                continue
            log.write(f"key {key} {now()}\n")
            log.flush()
            t0 = time.monotonic()
            rec = probe(run_dir, es[key], env, log, ROOT)
            wall = round(time.monotonic() - t0, 1)
            log.write(f"  -> {rec['status']} {(rec.get('result') or {}).get('verdict') or ''} wall {wall} s "
                      f"{now()}\n")
            log.flush()
            state["keys"][key] = rec
            state["wall_s"][key] = wall
            _dump(statef, state)
        log.write(f"run done {now()}\n")
    return state


def archive(run_dir, dest=ARCHIVE):
    """Copy RUN into dest except NOT_ARCHIVED, and write dest/MANIFEST.txt (size and sha256 of every RUN file)."""
    run_dir = os.path.abspath(run_dir)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    kept, skipped = [], []
    for base, dirs, files in os.walk(run_dir):
        dirs.sort()
        for n in sorted(files):
            p = os.path.join(base, n)
            if os.path.islink(p):
                continue
            rel = os.path.relpath(p, run_dir)
            why = next((w for test, w in NOT_ARCHIVED if test(rel.split(os.sep))), None)
            row = (rel, os.path.getsize(p), sha256(p))
            if why:
                skipped.append(row + (why,))
                continue
            q = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(q), exist_ok=True)
            data = open(p, "rb").read()
            if WT_PREFIX.encode() in data:
                data = data.replace(WT_PREFIX.encode(), b"")
                row += ("worktree prefix removed",)
            with open(q, "wb") as fh:
                fh.write(data)
            kept.append(row)
    lines = ["Archived (size bytes, sha256 of the RUN file; 'worktree prefix removed': the copy has the absolute "
             "worktree path prefix of the run replaced by nothing, so its paths are repository-relative):"]
    lines += ["  " + "\t".join(map(str, r)) for r in kept]
    lines += [f"Not archived: {len(skipped)} files, by reason:"]
    for w in dict.fromkeys(x[3] for x in skipped):
        rows = [x for x in skipped if x[3] == w]
        lines.append(f"  {w}: {len(rows)} files, {sum(x[1] for x in rows)} bytes")
    with open(os.path.join(dest, "MANIFEST.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"archived": len(kept), "not_archived": len(skipped)}


def outcomes(state):
    """{claim: probe_g1_r7.outcome_of(record)} (the result of a reached record stays the raw dict; grading is the
    report's)."""
    out = {}
    for key, rec in sorted(state["keys"].items()):
        o = P.outcome_of(rec)
        out[P.G1_KEYS[key]["claim"]] = {"key": key, **o}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("run")
    a = sub.add_parser("archive")
    a.add_argument("run")
    a.add_argument("--dest", default=ARCHIVE)
    o = sub.add_parser("outcomes")
    o.add_argument("dir", nargs="?", default=ARCHIVE)
    args = ap.parse_args(argv)
    if args.cmd == "run":
        st = run(args.run)
        print(json.dumps({k: v["status"] for k, v in st["keys"].items()}, indent=1))
    elif args.cmd == "archive":
        print(json.dumps(archive(args.run, args.dest)))
    else:
        st = json.load(open(os.path.join(args.dir, "state.json")))
        print(json.dumps(outcomes(st), indent=1, default=repr))
    return 0


if __name__ == "__main__":
    sys.exit(main())
