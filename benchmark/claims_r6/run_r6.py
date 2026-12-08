"""Round 6 stage B on the ROUND 5 claims: the step-map probe of the 23 claims of REACH_BASELINE.json after the round 6
pipeline (benchmark/claims_r6/PREREG_R6_SAMPLE.md, "Measures" M3 and the 2026-12-08 entries "probe-ran", "LSRK
wrapper convention" and its clarification). The measures (M3, M3p, the gate) are computed by m3_r6.py from the RUN
state this driver writes.

Round 5's driver is reused by import and never edited (benchmark/claims_r5/run_r5.py): `probe_entry` (harvest's
`_probe_config` under sb.sh with its 600 s / 300 s budgets, then harvest_r4's `probe_coverage`), `outcome_of`, the
13.5 soundness gate (`gate` / `gate_result`: 195 items, 0 verdict changes), `env_check`, `check_pins`,
`require_driver_pin` and `_start` (the restart refusal). Nothing here reads the round 6 sample.

Commands (repository root; RUN is a scratch directory outside the repository, as round 5's was):
  manifest [--check]   build MANIFEST_R6_RUN.json from the committed records (--check: compare, write nothing)
  gate RUN             round 5's 13.5 gate in RUN (run_r5.gate), then RUN/gate_r6.json; any difference = STOP
  run RUN              probe every READY entry of the committed manifest; resumable through RUN/state.json
  archive RUN [DEST]   copy RUN to DEST (default benchmark/claims_r6/run_r6) with MANIFEST.txt, as round 5 archived

THE MANIFEST. One entry per round 6 key of benchmark/adapters_r6/REPLAY_R5.json that holds any of the 23 claims.
The keys the replay classes 'would be reached (upper bound)' are READY with their adapter:
* kept round 5 adapter (queue_r6.writer_groups KEEP; 3 keys): the frozen round 5 file, its sha256 equal in
  manifest_r5.json, SMOKE_R5_FROZEN.json and on disk;
* fresh round 6 adapter (writer_groups FRESH; 7 keys): the adapter of benchmark/adapters_r6/SMOKE_R6.json, overall
  PASS, its sha256 equal there and on disk.
Every other key keeps its replay status and reason and is not probed: 'still not reached' -> its round 5 status
(NOT REACHED), 'removed by the compiled pre-check' -> 'NO ADAPTER: compiled' (outcome_of: OUT OF DOMAIN, no probe).
Anything else stops the build (closed world). The manifest is committed before the first probe; `run` refuses an
uncommitted or modified manifest, adapter or driver, and a manifest that differs from a fresh build.

GUARDS of `run`, in order: round 5's driver pin (run_r5.py, report_r5.py, verdict_r5.py and the round 4 adapter
manifest equal to their pinned sha256, so the probe code is round 5's); the frozen manifest; the probe environment
present (harvest's Julia and venv Python); the restart refusal (`run_r5._start` over KIND_FILES: this driver, run_r5,
harvest, harvest_r4, sb.sh, run_probe.jl, the manifest and every READY adapter); round 5's pins (`check_pins`); the 13.5
gate run in this RUN under this driver; the environment check of every READY repository.
ENVIRONMENT NOT OK. Round 5 records an environment failure at run time as a reached UNKNOWN with no probe. Here a
failed environment check REFUSES the start instead (nothing recorded): the brief asks for round 5's sandbox, and a run
whose READY keys all end 'NOT RUN (environment)' would measure the machine, not the pipeline. A start that is refused
leaves state.json untouched, so the run can start once the environment is back.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
A6 = os.path.join(ROOT, "benchmark", "adapters_r6")
for _p in (R5,):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_r5 as R  # noqa: E402


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


Q6 = _load("queue_r6_for_run_r6", os.path.join(A6, "queue_r6.py"))
MF, H, R4 = R.MF, R.H, R.R4
ME = os.path.abspath(__file__)
STOP = R.STOP
sha256 = R.sha256
now = R.now

MANIFEST_RUN = os.path.join(HERE, "MANIFEST_R6_RUN.json")
ARCHIVE = os.path.join(HERE, "run_r6")
SCRATCH = "/tmp/r6_run_r5claims"
REPLAY = os.path.join(A6, "REPLAY_R5.json")
SMOKE_R6 = os.path.join(A6, "SMOKE_R6.json")
SMOKE_FROZEN = os.path.join(A6, "SMOKE_R5_FROZEN.json")
BASELINE = os.path.join(HERE, "REACH_BASELINE.json")
PREREG_R6 = os.path.join(HERE, "PREREG_R6_SAMPLE.md")
MANIFEST_R5 = R.MANIFEST
SCHEMA = "claims_r6/run manifest v1"
KEPT, FRESH, NONE = "kept r5", "fresh r6", "none"
# the four LowStorageRungeKutta2N claims of the LSRK wrapper convention entry
LSRK_CLAIMS = ("CliMA/ClimaTimeSteppers.jl#0", "CliMA/ClimaTimeSteppers.jl#1", "CliMA/ClimaTimeSteppers.jl#45",
               "CliMA/ClimaTimeSteppers.jl#82")
INPUT_FILES = (REPLAY, BASELINE, SMOKE_R6, SMOKE_FROZEN, MANIFEST_R5)


def _rel(p, root=ROOT):
    return os.path.relpath(os.path.abspath(p), root)


def canonical(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def _dump(path, doc):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + ".tmp", "w") as fh:
        fh.write(canonical(doc))
    os.replace(path + ".tmp", path)


# ================================================================ 1. the manifest

def _default_config(res):
    """manifest_r5's rule: a RESOLVED resolution with a 'default method/order' choice."""
    return bool([c for c in res.get("choices") or [] if c.get("what") == MF.PACK.DEFAULT_CONFIG_WHAT]) \
        and res.get("status") == "RESOLVED"


def build_manifest(replay, baseline, smoke_r6, smoke_frozen, manifest_r5, root=ROOT, inputs=None):
    """The round 6 stage B manifest of the round 5 claims (module docstring). Pure apart from reading the adapter
    files (sha256) and the fresh adapters' resolution.json under root. SystemExit on any mismatch."""
    population = [r["claim"] for r in baseline["claims"]]
    if len(population) != baseline["headline"]["in_domain_claims"] or len(set(population)) != len(population):
        raise SystemExit("REACH_BASELINE.json: claims list and headline count differ")
    rows = {r["claim"]: r for r in replay["claims"]}
    missing = sorted(set(population) - set(rows))
    if missing:
        raise SystemExit(f"REPLAY_R5.json has no row for {missing}")
    groups = Q6.writer_groups(replay["claims"], smoke_frozen)
    kept = {g["r6_key"]: g for g in groups[Q6.KEEP]}
    fresh = {g["r6_key"]: g for g in groups[Q6.FRESH]}
    smoke_rows = {r["r6_key"]: r for r in smoke_r6["rows"]}
    if set(smoke_rows) != set(fresh):
        raise SystemExit(f"SMOKE_R6.json keys {sorted(smoke_rows)} are not the fresh-writer keys {sorted(fresh)}")
    entries = {}
    for ck in population:
        r = rows[ck]
        folder = r["r6_folder"]
        e = entries.get(folder)
        if e is None:
            e = entries[folder] = {"key": folder, "r6_key": r["r6_key"], "r5_key": r["r5_key"],
                                   "repo": r["r6_key"].split("|", 1)[0], "claims": [],
                                   "r6_key_claims": sorted(r["r6_key_claims"], key=Q6.claim_sort),
                                   "replay_class": r["class"], "reason": r["cause"]}
        elif (e["r6_key"], e["replay_class"]) != (r["r6_key"], r["class"]):
            raise SystemExit(f"{folder}: claims of one key with different replay keys or classes")
        e["claims"].append(ck)
    for folder, e in entries.items():
        e["claims"].sort(key=Q6.claim_sort)
        cls = e["replay_class"]
        if cls == Q6.REACHED:
            e.update(_ready(e, kept, fresh, smoke_rows, manifest_r5, root))
        elif cls == Q6.NOT_REACHED:
            st = rows[e["claims"][0]]["r5_cause"]
            if st not in (MF.NOT_REACHED, MF.NOT_REACHED_EXCLUDED):
                raise SystemExit(f"{folder}: still not reached, but round 5 status {st!r}")
            e.update({"status": st, "origin": NONE, "adapter": None, "adapter_sha256": None})
        elif cls == Q6.REMOVED:
            e.update({"status": MF.COMPILED, "origin": NONE, "adapter": None, "adapter_sha256": None})
        else:
            raise SystemExit(f"{folder}: replay class {cls!r} is not one the manifest knows")
    counts = {}
    for e in entries.values():
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    by_origin = {o: sorted(k for k, e in entries.items() if e["origin"] == o) for o in (KEPT, FRESH)}
    return {"schema": SCHEMA,
            "what": "round 6 stage B manifest of the 23 round 5 claims of REACH_BASELINE.json "
                    "(benchmark/claims_r6/run_r6.py build_manifest); READY = the 10 would-be-reached round 6 keys "
                    "with their adapter, every other key carried with its replay status and reason, not probed",
            "claims": len(population), "counts": counts, "origin": by_origin,
            "entries": entries, "inputs": inputs or {}}


def _ready(e, kept, fresh, smoke_rows, manifest_r5, root):
    k = e["r6_key"]
    if k in kept:
        g = kept[k]
        m5 = manifest_r5["entries"].get(g["r5_key"])
        if m5 is None or m5["status"] != MF.READY:
            raise SystemExit(f"{e['key']}: round 5 key {g['r5_key']} is not READY in manifest_r5.json")
        if (m5["adapter"], m5["adapter_sha256"]) != (g["r5_adapter"], g["r5_adapter_sha256"]):
            raise SystemExit(f"{e['key']}: SMOKE_R5_FROZEN.json and manifest_r5.json name different adapters")
        got = sha256(os.path.join(root, m5["adapter"]))
        if got != m5["adapter_sha256"]:
            raise SystemExit(f"REFUSED: {m5['adapter']} sha256 {got} is not the frozen round 5 file's "
                             f"{m5['adapter_sha256']}")
        return {"status": MF.READY, "origin": KEPT, "adapter": m5["adapter"], "adapter_sha256": got,
                "language": m5["language"], "default_config": bool(m5.get("default_config")),
                "smoke": "SMOKE_R5_FROZEN.json: typed smoke pass"}
    if k in fresh:
        s = smoke_rows[k]
        if s["key"] != e["key"]:
            raise SystemExit(f"{e['key']}: SMOKE_R6.json row is folder {s['key']}")
        if s["overall"] != "PASS":
            raise SystemExit(f"{e['key']}: SMOKE_R6.json overall {s['overall']}: no READY adapter")
        got = sha256(os.path.join(root, s["adapter"]))
        if got != s["adapter_sha256"]:
            raise SystemExit(f"REFUSED: {s['adapter']} sha256 {got} is not SMOKE_R6.json's {s['adapter_sha256']}")
        res = json.load(open(os.path.join(root, os.path.dirname(s["adapter"]), "resolution.json"), encoding="utf-8"))
        if res.get("status") != "RESOLVED" or not res.get("language"):
            raise SystemExit(f"{e['key']}: resolution.json is not RESOLVED with a language")
        return {"status": MF.READY, "origin": FRESH, "adapter": s["adapter"], "adapter_sha256": got,
                "language": res["language"], "default_config": _default_config(res),
                "smoke": "SMOKE_R6.json: PASS"}
    raise SystemExit(f"{e['key']}: would be reached but in neither writer group")


def manifest_inputs(root=ROOT):
    return {_rel(p, root): sha256(p) for p in INPUT_FILES}


def fresh_manifest(root=ROOT):
    ld = lambda p: json.load(open(p, encoding="utf-8"))  # noqa: E731
    return build_manifest(ld(REPLAY), ld(BASELINE), ld(SMOKE_R6), ld(SMOKE_FROZEN), ld(MANIFEST_R5), root,
                          inputs=manifest_inputs(root))


def ready_entries(manifest):
    return {k: e for k, e in manifest["entries"].items() if e["status"] == MF.READY}


# ================================================================ 2. freeze, environment, gate

def _git_clean(paths, root=ROOT):
    """[reason] for every path that is untracked or modified in the working tree."""
    bad = []
    for p in paths:
        rel = _rel(p, root)
        if subprocess.run(["git", "-C", root, "ls-files", "--error-unmatch", rel], capture_output=True).returncode:
            bad.append(f"{rel}: not committed")
        elif subprocess.run(["git", "-C", root, "status", "--porcelain", "--", rel], capture_output=True,
                            text=True).stdout.strip():
            bad.append(f"{rel}: uncommitted changes")
    return bad


def require_frozen(manifest_path=MANIFEST_RUN, root=ROOT, check_git=True, fresh=None):
    """The committed manifest: equal (canonical text) to a fresh build, and, with check_git, it, this driver and every
    READY adapter committed and unmodified. Returns the parsed manifest."""
    if not os.path.exists(manifest_path):
        raise SystemExit(f"REFUSED: no {manifest_path}: run `manifest` and commit it before any probe")
    text = open(manifest_path, encoding="utf-8").read()
    want = canonical(fresh if fresh is not None else fresh_manifest(root))
    if text != want:
        raise SystemExit(f"REFUSED: {_rel(manifest_path, root)} differs from a fresh build of the committed records")
    man = json.loads(text)
    if check_git:
        bad = _git_clean([manifest_path, ME] + [os.path.join(root, e["adapter"])
                                                for e in ready_entries(man).values()], root)
        if bad:
            raise SystemExit("REFUSED: the freeze is not committed:\n  " + "\n  ".join(bad))
    return man


def require_tools():
    """harvest's Julia and venv Python (the round 4 environments under /tmp/w0708 that sb.sh binds)."""
    missing = [p for p in (H.JL, H.VPY, H.H3) if not os.path.exists(p)]
    if missing:
        raise SystemExit(f"REFUSED: the probe environment is missing ({', '.join(missing)}); round 5's sandbox "
                         "cannot be reproduced without it, so no gate or probe runs")


def gate(run):
    """Round 5's 13.5 gate in RUN (run_r5.gate: harvest.gate, gate_score, gate_result against both round 4 reruns:
    195 items, 0 verdict changes), recorded with this driver's sha256 in RUN/gate_r6.json."""
    require_tools()
    os.makedirs(run, exist_ok=True)
    g = R.gate(run)
    doc = {"what": "round 5's 13.5 soundness gate (run_r5.gate) in the round 6 RUN, before any round 6 probe",
           "at": now(), "run_r6_py_sha256": sha256(ME), "run_r5_py_sha256": sha256(R.ME),
           "harvest_py_sha256": sha256(H.ME), "ok": g["ok"], "differences": g["differences"],
           "items": g["compare"]["items"], "verdict_changes": g["compare"]["verdict_changes"]}
    _dump(os.path.join(run, "gate_r6.json"), doc)
    return doc


def require_gate(run):
    p = os.path.join(run, "gate_r6.json")
    if not os.path.exists(p):
        raise SystemExit(f"REFUSED: no {p}: run `gate RUN` first")
    g = json.load(open(p))
    if g.get("run_r6_py_sha256") != sha256(ME):
        raise SystemExit("REFUSED: the gate ran under another run_r6.py")
    again = R.gate_result(run)
    if not (g.get("ok") and again["ok"]):
        raise SystemExit(f"{STOP}: 13.5 gate differences: {again['differences'] or g.get('differences')}")
    return again


# ================================================================ 3. the run

def kind_files(manifest, manifest_path=MANIFEST_RUN, root=ROOT):
    """The files whose change since the first start makes a restart a different run (run_r5._start)."""
    files = {"run_r6.py": ME, "run_r5.py": R.ME, "harvest.py": H.ME, "harvest_r4.py": R4.__file__,
             "sb.sh": os.path.join(R.STEPMAP, "sb.sh"), "run_probe.jl": os.path.join(R.STEPMAP, "julia",
                                                                                    "run_probe.jl"),
             "manifest": manifest_path}
    for k, e in sorted(ready_entries(manifest).items()):
        files[f"adapter {k}"] = os.path.join(root, e["adapter"])
    return files


def _loop(run, manifest, state, statef, env, probe, log, root):
    """Every manifest entry in key order not yet in state.json; READY ones through probe (run_r5.probe_entry), the
    others recorded as probe_entry records them (no probe)."""
    for key in sorted(manifest["entries"]):
        if key in state["keys"]:
            continue
        e = dict(manifest["entries"][key], key=key)
        log.write(f"key {key} {e['status']} {now()}\n")
        log.flush()
        rec = probe(run, e, env, log, root)
        if "result" in rec:
            log.write(f"  -> {rec['result'].get('verdict')} {rec['result'].get('cause') or ''} {now()}\n")
        state["keys"][key] = rec
        _dump(statef, state)
    _dump(statef, state)
    return state


def harvest_run(run, *, root=ROOT, manifest_path=MANIFEST_RUN, check_git=True, fresh=None, env=None, probe=None,
                guards=True):
    """The run (guards in the module docstring). Tests pass guards=False (no driver pin, pins, gate or tools check),
    their own env and probe."""
    os.makedirs(run, exist_ok=True)
    entry = R.require_driver_pin() if guards else None
    manifest = require_frozen(manifest_path, root, check_git, fresh)
    if guards:
        require_tools()
    ready = ready_entries(manifest)
    with open(os.path.join(run, "run.log"), "a") as log:
        files = kind_files(manifest, manifest_path, root)
        statef = os.path.join(run, "state.json")
        state, hashes = R._start(run, statef, log, files)     # restart refusal, round 5's code
        n = len(state["starts"])
        if guards:
            pins = R.check_pins(os.path.join(run, f"pins_start{n}.json"))
            if not pins["ok"]:
                log.write(f"{STOP} {now()}: pinned file mismatch {pins['mismatches']}\n")
                raise SystemExit(f"{STOP}: round 5 pinned file mismatch")
            require_gate(run)
        if env is None:
            env = R.env_check(os.path.join(run, f"env_check{n}.json"),
                              repos=sorted({e["repo"] for e in ready.values()}))["repositories"]
        bad = {r: v for r, v in env.items() if v["status"] != "OK" and r in {e["repo"] for e in ready.values()}}
        bad.update({r: {"reason": "no environment recorded"} for r in {e["repo"] for e in ready.values()}
                    if r not in env})
        if bad:
            log.write(f"REFUSED start {now()}: environment not OK {bad}\n")
            raise SystemExit(f"REFUSED: environment not OK for {sorted(bad)}: {bad}")
        state["starts"].append({"at": now(), "sha256": hashes, "done_before": len(state["keys"]),
                                "driver_entry": entry and _rel(entry["file"]),
                                "driver_entry_sha256": entry and entry["entry_sha256"]})
        log.write(f"start {now()} {len(hashes)} pinned files; {len(state['keys'])} keys already done\n")
        log.flush()
        _dump(statef, state)
        state = _loop(run, manifest, state, statef, env, probe or R.probe_entry, log, root)
        if guards:
            pins2 = R.check_pins(os.path.join(run, "pins_after_last_map.json"))
            log.write(f"run done {now()} ({len(state['keys'])} keys); pins after the last map: "
                      f"{'ok' if pins2['ok'] else 'MISMATCH ' + str(pins2['mismatches'])}\n")
            if not pins2["ok"]:
                raise SystemExit(f"{STOP}: pinned file mismatch after the last map")
        else:
            log.write(f"run done {now()} ({len(state['keys'])} keys)\n")
    return state


# ================================================================ 4. archive (round 5's layout)

# (path test, reason): files of RUN not copied into the repository, listed in MANIFEST.txt with size and sha256
NOT_ARCHIVED = (
    (lambda parts: parts[0] in ("mut_py", "mut_jl"), "gate mutant source files (generated by `gate`)"),
    (lambda parts: ".config" in parts, "user config written by the probe sandbox"),
    (lambda parts: "__pycache__" in parts, "Python bytecode cache"),
)


def archive(run, dest=ARCHIVE):
    """Copy RUN into dest except NOT_ARCHIVED, and write dest/MANIFEST.txt (size and sha256 of every RUN file)."""
    run = os.path.abspath(run)
    kept, skipped = [], []
    for base, dirs, files in os.walk(run):
        dirs.sort()
        for n in sorted(files):
            p = os.path.join(base, n)
            rel = os.path.relpath(p, run)
            why = next((w for test, w in NOT_ARCHIVED if test(rel.split(os.sep))), None)
            row = (rel, os.path.getsize(p), sha256(p))
            if why:
                skipped.append(row + (why,))
                continue
            kept.append(row)
            q = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(q), exist_ok=True)
            shutil.copy2(p, q)
    lines = [f"RUN directory: {run}", "Archived (size bytes, sha256 of the RUN file):"]
    lines += [f"  {r}\t{s}\t{h}" for r, s, h in kept]
    lines += ["Not archived (size bytes, sha256, reason):"] + [f"  {r}\t{s}\t{h}\t{w}" for r, s, h, w in skipped]
    with open(os.path.join(dest, "MANIFEST.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return {"archived": len(kept), "not_archived": len(skipped)}


# ================================================================ CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("--check", action="store_true")
    for name in ("gate", "run"):
        sub.add_parser(name).add_argument("run", nargs="?", default=SCRATCH)
    a_ = sub.add_parser("archive")
    a_.add_argument("run", nargs="?", default=SCRATCH)
    a_.add_argument("dest", nargs="?", default=ARCHIVE)
    a = ap.parse_args(argv)
    if a.cmd == "manifest":
        doc = fresh_manifest()
        if a.check:
            same = os.path.exists(MANIFEST_RUN) and open(MANIFEST_RUN).read() == canonical(doc)
            print(json.dumps({"same": same}))
            return 0 if same else 1
        _dump(MANIFEST_RUN, doc)
        print(json.dumps({"counts": doc["counts"], "origin": doc["origin"], "sha256": sha256(MANIFEST_RUN)},
                         indent=1))
    elif a.cmd == "gate":
        d = gate(a.run)
        print(json.dumps({k: d[k] for k in ("ok", "items", "verdict_changes", "differences")}, indent=1))
        return 0 if d["ok"] else 1
    elif a.cmd == "run":
        st = harvest_run(a.run)
        print(json.dumps({k: (v.get("result") or {}).get("verdict", v["status"]) for k, v in st["keys"].items()},
                         indent=1))
    elif a.cmd == "archive":
        print(json.dumps(archive(a.run, a.dest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
