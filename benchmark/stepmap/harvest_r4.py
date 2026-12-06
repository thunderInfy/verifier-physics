"""Round 4 scored-run driver (benchmark/ARTIFACT_PREREG.md s14; s13 AMENDMENT C and D still apply).

It calls the round-3 driver harvest.py (the AMENDMENT C contract rule `decide`, the per-configuration probe
`_probe_config` with its sb.sh sandbox and timeouts, `_aggregate`, the 13.5 gate `gate` / `gate_score`) and does not
change it: harvest.py and every round-3 output stay byte-identical. What is round-4 specific lives here:

* WHICH MAPS. Exactly the 59 kept maps of population_r4.json (PIN R4 population line): DIRECT 14, DELEGATE 45
  (delegate_sample_r4.json lists all 45). Sorted id order. No other map is run.
* ADAPTERS. adapters/harvest_r4/manifest.json (harvest_adapters_r4.py), committed before the first probe; the run
  refuses to start if any adapter, template or instance file differs from the manifest, or any file of the run
  record (RUN_RECORD) differs.
* PINS. Before the first map and after the last: every file listed in PIN_CANDIDATE_R4.md, PIN_POPULATION_R4.md and
  PIN_POPULATION.md (and the three list files themselves, sha256 from their PREREG PIN lines) must match. Any
  mismatch = STOP. (Round 3's PIN_CANDIDATE.md is superseded for the probe by PIN_CANDIDATE_R4.md: StepProbe.jl
  changed under R4-(ii)/(ii-b).)
* ENVIRONMENTS. The round-3 installs (install_harvest_envs.sh, /tmp/w0708/h3, status in out/harvest_env/status.json,
  reused): a repository is OK iff its status is OK there AND its checkout is still at the record commit (re-checked
  by `env-check`). A repository that is not OK gives all its maps UNKNOWN 'environment'.
* PROBE COVERAGE (s14 R4-(ii-b) (5)). A Trixi.jl configuration whose failure is a MethodError on the probe's types
  (ExactNum, LinearForm) is UNKNOWN 'probe coverage'; its stack trace is recovered by running the unchanged
  r4_exactnum_diag.jl on the same adapter file under sb.sh and saved as stacktrace.txt in its working directory.
  No further probe extension.
* Everything else (verdict per configuration and per map, raise sites, INCREMENT-ONLY, layer 2 for Python, timeouts
  600 s probe / 300 s layer 2 = 300 s per contract) is harvest.py's, unchanged.

Commands:
  gate RUN / gate-score RUN OUT_JSON   Step 0 traces and score (harvest.py's, unchanged), then compare
  step0 RUN OUT_JSON                   the full Step-0 check (items 1-3 of the round-4 brief)
  check-pins [OUT_JSON]                the pinned files
  env-check OUT_JSON                   the environments of the 8 repositories of the 59 maps
  run-record                           write out/harvest_r4_run/RUN_RECORD.json (committed before the run)
  run RUN                              the scored run, resumable through RUN/state.json
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


H = _load("harvest_for_r4_driver", os.path.join(HERE, "harvest.py"))
ME = os.path.abspath(__file__)
sha256, now = H.sha256, H.now
ACCEPTED, UNKNOWN = H.ACCEPTED, H.UNKNOWN

MANIFEST = os.path.join(HERE, "adapters", "harvest_r4", "manifest.json")
ENV_STATUS = H.ENV_STATUS            # round-3 status, reused
RUN_DIR_COMMITTED = os.path.join(HERE, "out", "harvest_r4_run")
RUN_RECORD = os.path.join(RUN_DIR_COMMITTED, "RUN_RECORD.json")
ENV_CHECK = os.path.join(RUN_DIR_COMMITTED, "env_check.json")
DIAG = os.path.join(HERE, "r4_exactnum_diag.jl")
GATE_REFS = ("harvest_gate_r4_ii", "harvest_gate_r4_iib")
TRIXI_REPO = "trixi-framework/Trixi.jl"
PROBE_TYPES = ("ExactNum", "LinearForm")
PROBE_COVERAGE = "probe coverage"

# The three pin lists and their own sha256 (s14 PIN R4 Julia probe, s13 PIN 13.2, s14 PIN R4 population).
PIN_LISTS = (("benchmark/stepmap/PIN_CANDIDATE_R4.md",
              "c3955b29e9b2bd11f7d56b910b2229bd67fdbe56a6d6aaab5caede0d8649c492"),
             ("benchmark/stepmap/PIN_POPULATION.md",
              "64196e02effa8a8a89416f900b2fc4c47e828605e92d4275ac5a5f3518310437"),
             ("benchmark/stepmap/PIN_POPULATION_R4.md",
              "50dba3d23125a4ab25602d270306e37f85f08f14b8576fe0d98d0f261e8d429a"))
# the sampler files of the PIN 13.2 line (round 3), as harvest.pinned_files checks them
PIN_EXTRA = (("benchmark/stepmap/sample_delegate.py",
              "ca5767fe7f605283def8ba3d10e170246bc7346d821840e2b3496e3c1e1e308e"),
             ("benchmark/stepmap/delegate_sample.json",
              "ac1372983f5e5a6eb6a1920f348bb8f4b4e0346b729aada08bcefe7267dd6a75"))


# ---------------------------------------------------------------- pins

def pinned_files():
    out = list(PIN_LISTS) + list(PIN_EXTRA)
    for path, _ in PIN_LISTS:
        text = open(os.path.join(ROOT, path), encoding="utf-8").read()
        out += re.findall(r"^\| (\S+) \| ([0-9a-f]{64}) \|", text, re.M)
        out += re.findall(r"^- `(\S+)` sha256 `([0-9a-f]{64})`", text, re.M)
    seen, uniq = set(), []
    for p, h in out:
        if (p, h) not in seen:
            seen.add((p, h))
            uniq.append((p, h))
    return uniq


def check_pins(out_json=None):
    rows = [{"path": p, "want": w, "got": sha256(os.path.join(ROOT, p))} for p, w in pinned_files()]
    bad = [r for r in rows if r["want"] != r["got"]]
    doc = {"at": now(), "files": len(rows), "lists": [p for p, _ in PIN_LISTS], "mismatches": bad, "ok": not bad,
           "rows": rows}
    if out_json:
        with open(out_json, "w") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    return doc


# ---------------------------------------------------------------- the 59 maps

def population_maps():
    pop = json.load(open(os.path.join(HERE, "population_r4.json")))
    kept = sorted((c for c in pop["candidates"] if c["kept"]), key=lambda c: c["id"])
    ds = json.load(open(os.path.join(HERE, "delegate_sample_r4.json")))
    deleg = sorted(c["id"] for c in kept if c["stratum"] == "DELEGATE")
    assert len(kept) == 59 and len(deleg) == 45 and deleg == sorted(ds["ids"]), "population differs from the PIN"
    return kept


# ---------------------------------------------------------------- environments

def env_check(out_json):
    """Per repository of the 59 maps: round-3 status OK, done marker present, no failed marker, checkout at the
    record commit. Writes out_json."""
    st = json.load(open(ENV_STATUS))["repositories"]
    repos = sorted({c["repo"] for c in population_maps()})
    rows = {}
    for repo in repos:
        d = H.repo_dir(repo)
        s = st.get(repo, {"status": "FAILED", "reason": "no environment recorded", "record_commit": None})
        co = f"{H.H3}/src/{d}/.h3_commit"
        checked = open(co).read().strip() if os.path.exists(co) else None
        ok = (s["status"] == "OK" and os.path.exists(f"{H.H3}/done.{d}") and not os.path.exists(f"{H.H3}/failed.{d}")
              and checked == s.get("record_commit"))
        rows[repo] = {"status": "OK" if ok else "FAILED", "round3_status": s["status"],
                      "record_commit": s.get("record_commit"), "checked_out": checked,
                      "reason": None if ok else (s.get("reason") or "checkout or marker differs from round 3")}
    doc = {"what": "round 4 environment check: the round-3 installs (out/harvest_env/status.json) re-checked for the "
                   f"{len(rows)} repositories of the 59 maps", "at": now(), "status_json_sha256": sha256(ENV_STATUS),
           "repositories": rows,
           "counts": {"OK": sum(v["status"] == "OK" for v in rows.values()),
                      "FAILED": sum(v["status"] != "OK" for v in rows.values())}}
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    return doc


# ---------------------------------------------------------------- run record

def run_record_files():
    man = json.load(open(MANIFEST))
    paths = {os.path.relpath(p, ROOT) for p in (MANIFEST, ENV_STATUS, ENV_CHECK, ME, DIAG,
                                                 os.path.join(HERE, "harvest.py"),
                                                 os.path.join(HERE, "harvest_adapters_r4.py"),
                                                 os.path.join(HERE, "report_r4.py"))}
    paths |= {"benchmark/stepmap/run_layer2.py", "benchmark/stepmap/julia/run_probe.jl",
              "benchmark/stepmap/julia/StepProbe.jl", "benchmark/stepmap/sb.sh"}
    for m in man["maps"].values():
        for cfg in m.get("configs", []):
            paths.add(cfg["adapter"])
            if "template" in cfg:
                paths.add(cfg["template"])
    return {p: sha256(os.path.join(ROOT, p)) for p in sorted(paths)}


def write_run_record():
    doc = {"what": "round 4 scored run: the hashes recorded before the first map is called; harvest_r4.py run "
                   "refuses to start or restart if any file differs",
           "manifest_sha256": sha256(MANIFEST), "files": run_record_files(),
           "timeouts_s": {"probe": H.T_PROBE, "layer2": H.T_LAYER2}}
    os.makedirs(RUN_DIR_COMMITTED, exist_ok=True)
    with open(RUN_RECORD, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    return doc


def check_run_record():
    rec = json.load(open(RUN_RECORD))
    got = run_record_files()
    return sorted(p for p in set(rec["files"]) | set(got) if rec["files"].get(p) != got.get(p))


# ---------------------------------------------------------------- probe coverage (Trixi.jl)

def _is_probe_type_method_error(text):
    return isinstance(text, str) and "MethodError" in text and any(t in text for t in PROBE_TYPES)


def probe_coverage(run, mid, k, m, cfg, res, log):
    """s14 R4-(ii-b) (5): a Trixi.jl configuration failing with a MethodError on a probe type -> UNKNOWN 'probe
    coverage' with its stack trace (r4_exactnum_diag.jl, unchanged, under sb.sh)."""
    if m["repo"] != TRIXI_REPO or res.get("verdict") != UNKNOWN:
        return res
    text = " ".join(str(res.get(f, "")) for f in ("cause", "detail"))
    if not _is_probe_type_method_error(text):
        return res
    w = os.path.join(run, "w", hashlib.sha256(mid.encode()).hexdigest()[:16], str(k), "diag")
    os.makedirs(w, exist_ok=True)
    cmd = (H.JL, "--startup-file=no", f"--project={H.H3}/jl/{H.repo_dir(m['repo'])}", DIAG,
           os.path.join(ROOT, cfg["adapter"]))
    st, _ = H._timed_sb(w, H.T_PROBE, cmd, log)
    out = open(os.path.join(w, "stderr.txt"), errors="replace").read()
    with open(os.path.join(w, "stacktrace.txt"), "w") as fh:
        fh.write(out)
    res = dict(res)
    res.update({"verdict": UNKNOWN, "cause": PROBE_COVERAGE, "probe_cause": res.get("cause"),
                "detail": text[:300], "stacktrace": os.path.relpath(os.path.join(w, "stacktrace.txt"), run),
                "stacktrace_run": st})
    return res


# ---------------------------------------------------------------- the scored run

def harvest_run(run):
    os.makedirs(run, exist_ok=True)
    bad = check_run_record()
    if bad:
        raise SystemExit(f"files differ from the committed run record {RUN_RECORD}: {bad}")
    statef = os.path.join(run, "state.json")
    state = json.load(open(statef)) if os.path.exists(statef) else {"starts": [], "maps": {}}
    me, man = sha256(ME), sha256(MANIFEST)
    log = open(os.path.join(run, "run.log"), "a")
    if state["starts"] and (state["starts"][0]["harvest_r4_py"], state["starts"][0]["manifest"]) != (me, man):
        log.write(f"REFUSED restart {now()}: harvest_r4.py or manifest changed since the first start\n")
        raise SystemExit("code or manifest changed since the first start: not the same scored run")
    pins = check_pins(os.path.join(run, f"pins_start{len(state['starts'])}.json"))
    if not pins["ok"]:
        log.write(f"STOP {now()}: pinned file mismatch {pins['mismatches']}\n")
        raise SystemExit("pinned file mismatch")
    manifest = json.load(open(MANIFEST))
    for mid, m in manifest["maps"].items():
        for cfg in m.get("configs", []):
            if sha256(os.path.join(ROOT, cfg["adapter"])) != cfg["sha256"]:
                raise SystemExit(f"adapter hash differs from the manifest: {cfg['adapter']}")
            if "template" in cfg and sha256(os.path.join(ROOT, cfg["template"])) != cfg["template_sha256"]:
                raise SystemExit(f"template hash differs from the manifest: {cfg['template']}")
    env = json.load(open(ENV_CHECK))["repositories"]
    kind = "start" if not state["starts"] else f"restart {len(state['starts'])}"
    state["starts"].append({"at": now(), "harvest_r4_py": me, "harvest_py": sha256(H.ME), "manifest": man,
                            "done_before": len(state["maps"])})
    log.write(f"{kind} {now()} harvest_r4.py {me} harvest.py {sha256(H.ME)} manifest {man} pins ok "
              f"({pins['files']} files); {len(state['maps'])} maps already done\n")
    log.flush()
    for c in population_maps():
        mid = c["id"]
        if mid in state["maps"]:
            continue
        m = manifest["maps"][mid]
        r = {"id": mid, "stratum": c["stratum"], "repo": m["repo"], "language": m["language"],
             "adapter_kind": m["adapter_kind"], "passed_on": c["passed_on"], "seen_in_round3": c["seen_in_round3"],
             "adapter_source": m["source"]}
        e = env.get(m["repo"], {"status": "FAILED", "reason": "no environment recorded"})
        if e["status"] != "OK":
            r.update({"verdict": UNKNOWN, "cause": "environment", "detail": e.get("reason")})
        elif not m["adapter"]:
            assert m["reason"] in H.NO_ADAPTER_REASONS
            r.update({"verdict": UNKNOWN, "cause": f"no adapter: {m['reason']}",
                      "detail": f"{m['rule']}: {m['cite']}: {m['why']}"})
        else:
            log.write(f"map {mid} {now()}\n")
            log.flush()
            cfgs = []
            for k, cfg in enumerate(m["configs"]):
                res = H._probe_config(run, mid, k, m, cfg, log)
                cfgs.append(probe_coverage(run, mid, k, m, cfg, res, log))
                log.write(f"  [{k}] {cfg['config']}: {cfgs[-1]['verdict']}"
                          f"{' ' + cfgs[-1]['flag'] if cfgs[-1].get('flag') else ''}"
                          f"{' (' + cfgs[-1]['cause'] + ')' if cfgs[-1].get('cause') else ''} {now()}\n")
                log.flush()
            r["configs"] = cfgs
            r["choices"] = m.get("choices", [])
            r["adapter_rule"] = m["rule"]
            r["adapter_mediated"] = bool(m.get("adapter_mediated"))
            r.update(H._aggregate(cfgs))
            log.write(f"  -> {r['verdict']}{' ' + r['flag'] if r.get('flag') else ''} {now()}\n")
        state["maps"][mid] = r
        with open(statef + ".tmp", "w") as fh:
            json.dump(state, fh, indent=1, default=str)
        os.replace(statef + ".tmp", statef)
    pins2 = check_pins(os.path.join(run, "pins_after_last_map.json"))
    log.write(f"run done {now()} ({len(state['maps'])} maps); pins after the last map: "
              f"{'ok' if pins2['ok'] else 'MISMATCH ' + str(pins2['mismatches'])}\n")
    log.close()


# ---------------------------------------------------------------- Step 0

def gate_compare(score_json):
    """Item 1: the fresh gate score against both R4 gate reruns (harvest_gate_r4_ii and _iib): summary and rows
    equal, 195 items, 0 verdict changes, the 4 INCREMENT-ONLY flags, increment_as_state refused."""
    new = json.load(open(score_json))
    out = {}
    for ref in GATE_REFS:
        old = json.load(open(os.path.join(HERE, "out", ref, "gate_score.json")))
        out[ref] = {"summary_equal": old["summary"] == new["summary"], "rows_equal": old["rows"] == new["rows"]}
    s = new["summary"]
    ias = [r for r in new["rows"] if r["item"].endswith("increment_as_state.py")
           or r["item"].endswith("increment_as_state.jl")]
    out["items"] = s["items"]
    out["verdict_changes"] = s["verdict_changes"]
    out["increment_only"] = sorted(x["item"] for x in s["increment_only"])
    out["increment_only_as_expected"] = s["increment_only_as_expected"]
    out["increment_as_state_refused"] = bool(ias) and all(r["rule_decision"] != ACCEPTED for r in ias)
    out["increment_as_state"] = [{k: r[k] for k in ("item", "rule_decision", "flag")} for r in ias]
    out["stop"] = s["stop"]
    out["ok"] = (s["items"] == 195 and s["verdict_changes"] == 0 and s["increment_only_as_expected"]
                 and not s["stop"] and out["increment_as_state_refused"]
                 and all(out[r]["summary_equal"] and out[r]["rows_equal"] for r in GATE_REFS))
    return out


def replay_checks():
    """Item 2: R4-(i) report rules (report_r4.py, as the scored report uses them) replayed on the committed round-3
    run state (out/harvest_run/state.json)."""
    R = _load("report_r4_for_step0", os.path.join(HERE, "report_r4.py"))
    state = json.load(open(os.path.join(HERE, "out", "harvest_run", "state.json")))
    pyg = "gimli-org/pyGIMLi:pygimli/solver/solver.py:2763:RungeKutta.step"
    cts = "CliMA/ClimaTimeSteppers.jl:src/solvers/lsrk.jl:56:step_u!"

    def lines(mid, cfg):
        return [ln for ln in R.lines_of(state["maps"][mid]) if ln["config"] == cfg]

    def cands(ls):
        return [ln for ln in ls if ln["status"] == R.CANDIDATE]

    def cfgrec(mid, cfg):
        return next(c for c in state["maps"][mid]["configs"] if c["config"] == cfg)

    chk = {}
    c1 = lines(cts, "ClimaTimeSteppers step_u! LSRK144NiegemannDiehlBusch")
    cl = [ln for ln in c1 if ln["kind"] == "CLAIM"]
    chk["C1 INCONCLUSIVE (checker refusal)"] = (not cands(c1) and len(cl) == 1 and cl[0]["status"] == R.INCONCLUSIVE
                                                and "checker refusal" in cl[0]["text"])
    c2 = lines(pyg, "pyGIMLi RungeKutta.step order=5")
    chk["C2 not a CANDIDATE"] = not cands(c2)
    o3 = "pyGIMLi RungeKutta.step order=3"
    c34 = lines(pyg, o3)
    ok34 = not any(ln["kind"] in ("CLAIM", "LAYERS") for ln in cands(c34))
    for prob in ("forced", "riccati"):
        lay = [ln for ln in c34 if ln["kind"] == "LAYERS" and ln["text"].startswith(prob + ":")]
        ok34 = ok34 and len(lay) == 1 and lay[0]["status"] == R.MET
    na = R.nonautonomous_value(cfgrec(pyg, o3))
    ok34 = ok34 and isinstance(na, R.Certified) and na.order == 1 and not na.at_least
    chk["C3/C4 not claim CANDIDATEs (layers agree at order 1, non-autonomous)"] = ok34
    st = [ln for ln in cands(c34) if ln["kind"] == "AUTONOMOUS-VS-NONAUTONOMOUS"
          and "non-autonomous order 1" in ln["text"] and "autonomous order 3" in ln["text"]]
    claims_seen = {}
    for name, alt in (("round 4 table", R.CLAIMS_R4[o3][1]), ("no stated claim", R.NoStatedClaim("step0")),
                      ("stated 3", R.StatedClaim(3, "step0:1", "order 3")),
                      ("stated 1", R.StatedClaim(1, "step0:1", "order 1"))):
        keep = R.CLAIMS_R4[o3]
        R.CLAIMS_R4[o3] = (keep[0], alt)
        try:
            claims_seen[name] = len([ln for ln in cands(lines(pyg, o3))
                                     if ln["kind"] == "AUTONOMOUS-VS-NONAUTONOMOUS"])
        finally:
            R.CLAIMS_R4[o3] = keep
    chk["pyGIMLi order=3 stage-time finding under (e), any claim"] = (len(st) == 1 and
                                                                     set(claims_seen.values()) == {1})
    chk["pyGIMLi order=3 is labelled already known"] = R.KNOWN_R4.get(o3) == R.ALREADY_KNOWN

    def syn(config, labels, layer2=None, ext=None):
        c = {"config": config, "verdict": ACCEPTED, "flag": None, "c": ["0"],
             "rk_round2": {"table_kind": "COMPUTED",
                           "orders": {str(p): {"autonomous": a, "nonautonomous": a} for p, a in enumerate(labels, 1)},
                           "stage_times": ["CONSISTENT"]},
             "layer2": layer2 or {"status": "not run", "detail": "synthetic"}}
        if ext is not None:
            c["rk_round2"]["nonautonomous_exact_order"] = ext
            c["rk_round2"]["nonautonomous_within_bound_order"] = ext
        return c

    R.CLAIMS_R4["step0 syn A"] = ("syn/repo", R.StatedClaim(4, "syn.py:1", "order 4"))
    try:
        ls = R.lines_of({"id": "syn", "configs": [syn("step0 syn A", ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND",
                                                                       "COMPUTED-OUTSIDE-BOUND"])]})
    finally:
        del R.CLAIMS_R4["step0 syn A"]
    chk["synthetic below-claim map is CANDIDATE"] = [ln["status"] for ln in ls if ln["kind"] == "CLAIM"] == \
        [R.CANDIDATE]
    l2 = {"order": 1.0, "spread": 0.01, "verdict_by_p": {str(q): ("CONSISTENT" if q == 1 else "INCONCLUSIVE")
                                                         for q in range(1, 5)}}
    ls = R.lines_of({"id": "syn", "configs": [syn("step0 syn B", ["VERIFIED", "VERIFIED", "COMPUTED-OUTSIDE-BOUND",
                                                                   "COMPUTED-OUTSIDE-BOUND"],
                                                  layer2={"decay": l2}, ext=2)]})
    chk["synthetic two-layer-contradiction map is CANDIDATE"] = [ln["status"] for ln in ls
                                                                if ln["kind"] == "LAYERS"] == [R.CANDIDATE]
    pf = H.population_finding({s: [r["id"] for r in state["maps"].values() if r["stratum"] == s]
                               for s in ("DIRECT", "DELEGATE")})
    b = R.step_map_bounds(pf)
    chk["step-map bounds on the round-3 state are 30 DIRECT / 16 DELEGATE"] = \
        (b["DIRECT"]["at_most"], b["DELEGATE"]["at_most"]) == (30, 16)
    return chk


def claims_never_change_verdicts(run):
    """Item 3: verdicts are computed by harvest.decide from the trace alone; this recomputes every one of the 195
    gate decisions with the round-4 claims table as it is and with every claim replaced by NO STATED CLAIM, and
    with report_r4 loaded or not, and requires identical decisions and flags."""
    R = _load("report_r4_for_step0_b", os.path.join(HERE, "report_r4.py"))
    rows = []
    for fn in ("py_fixtures.jsonl", "jl_fixtures.jsonl", "py_pygimli.jsonl", "py_moose.jsonl", "py_mutants.jsonl",
               "jl_mutants.jsonl"):
        for t in H._read_jsonl(os.path.join(run, fn)):
            if "trace" in t:
                rows.append((fn, t.get("file") or t.get("map") or t.get("id"), t["trace"]))
    base = [(d["decision"], d["flag"]) for d in (H.decide(tr) for _, _, tr in rows)]
    saved = dict(R.CLAIMS_R4)
    try:
        for k, (repo, _) in list(R.CLAIMS_R4.items()):
            R.CLAIMS_R4[k] = (repo, R.NoStatedClaim("step0: every claim removed"))
        again = [(d["decision"], d["flag"]) for d in (H.decide(tr) for _, _, tr in rows)]
    finally:
        R.CLAIMS_R4.clear()
        R.CLAIMS_R4.update(saved)
    return {"traced_items": len(rows), "identical": base == again,
            "note": "verdicts depend on the trace only (harvest.decide); claims enter report lines, never verdicts"}


def step0(run, out_json):
    score = os.path.join(run, "gate_score.json")
    H.gate_score(run, score)
    doc = {"what": "round-4 Step 0 (brief items 1-3), run with harvest_r4.py and report_r4.py as committed for the "
                   "scored run", "at": now(), "harvest_r4_py_sha256": sha256(ME), "harvest_py_sha256": sha256(H.ME),
           "report_r4_py_sha256": sha256(os.path.join(HERE, "report_r4.py")),
           "item1_gate": gate_compare(score), "item2_replay": replay_checks(),
           "item3_claims_never_change_verdicts": claims_never_change_verdicts(run)}
    doc["ok"] = (doc["item1_gate"]["ok"] and all(doc["item2_replay"].values())
                 and doc["item3_claims_never_change_verdicts"]["identical"])
    with open(out_json, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    return doc


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "gate":
        H.gate(*args)
    elif cmd == "gate-score":
        s = H.gate_score(*args)
        print(json.dumps({k: s[k] for k in ("items", "verdict_changes", "increment_only_as_expected", "stop")}))
    elif cmd == "step0":
        d = step0(*args)
        print(json.dumps({k: d[k] for k in ("item1_gate", "item2_replay", "item3_claims_never_change_verdicts",
                                            "ok")}, indent=1))
        raise SystemExit(0 if d["ok"] else 1)
    elif cmd == "check-pins":
        d = check_pins(*args)
        print(json.dumps({k: d[k] for k in ("files", "mismatches", "ok")}, indent=1))
        raise SystemExit(0 if d["ok"] else 1)
    elif cmd == "env-check":
        print(json.dumps(env_check(*args)["counts"]))
    elif cmd == "run-record":
        d = write_run_record()
        print(json.dumps({"manifest_sha256": d["manifest_sha256"], "files": len(d["files"])}))
    elif cmd == "run":
        harvest_run(*args)
    else:
        raise SystemExit(f"unknown command {cmd}")
