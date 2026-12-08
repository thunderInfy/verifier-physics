"""Round 6 smoke check of one adapter: round 5's Float64 smoke call (benchmark/adapters_r5/smoke.py, reused as is),
then one PROBE-TYPED call with the element and state types the stage B probe passes (smoke_typed_run.jl / .py:
StepProbe.probe_once / physverify.stepmap.probe.probe_once at the probe's first (t, h) pair), under the same sandbox
(benchmark/stepmap/sb.sh), environments and timeout. PASS iff both pass. A construction failure that round 5 saw only
at probe time (UNKNOWN, 'adapter construction failed') now fails the smoke check, so the one-rewrite rule applies.

    uv run python benchmark/adapters_r6/smoke_r6.py one --adapter A.py|A.jl (--repo owner/name | --fixture [--src D])
        --out SMOKE.json
    uv run python benchmark/adapters_r6/smoke_r6.py frozen [--out-dir DIR]

`frozen` runs the check on every adapter of the frozen round 5 manifest (read only; work directories under /tmp) and
writes SMOKE_R5_FROZEN.json / .md: per key, the result, and the keys whose stage B record says the adapter
construction failed with 'LinearForm(::Int64)', counted from benchmark/claims_r5/runs/stage_b_20261208/state.json.

The log keeps round 5's top-level `result` (status, traceback), so make_adapter_inputs.traceback_of reads a failed
round 6 log as it reads a round 5 one: the traceback is the typed call's when the Float64 call passed. Nothing numeric
is recorded (ADAPTER BLINDNESS), as in round 5.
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
A5 = os.path.join(ROOT, "benchmark", "adapters_r5")
RUN_PY = os.path.join(HERE, "smoke_typed_run.py")
RUN_JL = os.path.join(HERE, "smoke_typed_run.jl")
PROBE_JL = os.path.join(ROOT, "benchmark", "stepmap", "julia", "StepProbe.jl")
SCHEMA = "adapters_r6/smoke v1"
STATE = os.path.join(ROOT, "benchmark", "claims_r5", "runs", "stage_b_20261208", "state.json")
LINEARFORM_FAILURE = ("adapter construction failed", "LinearForm(::Int64)")


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S5 = _load("smoke_r5_for_r6", os.path.join(A5, "smoke.py"))


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def typed_command(lang, adapter_copy, out_json, repo=None, src=None, H=None):
    """Round 5's command line (smoke.command) with the typed runner in place of the Float64 one."""
    H = H or S5._harvest()
    cmd = list(S5.command(lang, adapter_copy, out_json, repo=repo, src=src, H=H))
    cmd[cmd.index(S5.RUN_PY if lang == "python" else S5.RUN_JL)] = RUN_PY if lang == "python" else RUN_JL
    return tuple(cmd)


def typed_call(adapter, lang, work, repo=None, src=None, timeout=None, H=None):
    """The probe-typed call in its own work directory (a fresh construction log). -> result dict."""
    H = H or S5._harvest()
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    copy = os.path.join(work, os.path.basename(adapter))
    shutil.copyfile(adapter, copy)
    res_json = os.path.join(work, "smoke_typed_result.json")
    cmd = typed_command(lang, copy, res_json, repo=repo, src=os.path.abspath(src) if src else src, H=H)
    t = time.monotonic()
    with open(os.path.join(work, "sandbox.log"), "a") as lf:
        st, tail = H._timed_sb(work, timeout or H.T_PROBE, cmd, lf)
    inner = json.load(open(res_json)) if os.path.exists(res_json) else None
    r = {"wall_s": round(time.monotonic() - t, 2), "sandbox_exit": st}
    if inner is None:
        r.update(status="fail", stage=None, traceback=(f"timeout after {timeout or H.T_PROBE} s\n" if st == "timeout"
                                                       else "the runner wrote no result; sandbox stderr tail:\n" + tail))
        return r
    r.update({k: inner.get(k) for k in ("stage", "called", "probe_stopped", "construction_logged", "traceback")})
    r["status"] = "pass" if inner.get("ok") is True and st == "ok" else "fail"
    if r["status"] == "fail" and not r["traceback"]:
        r["traceback"] = f"sandbox exit '{st}'; stderr tail:\n{tail}"
    return r


def smoke(adapter, out, repo=None, fixture=False, src=None, work=None, timeout=None):
    """Round 5's Float64 smoke call, then the probe-typed call; writes the round 6 log to out and returns it."""
    H = S5._harvest()
    lang = S5.language_of(adapter)
    base = work or os.path.join("/tmp/adapters_r6_smoke", S5.sha256(adapter)[:16])
    os.makedirs(base, exist_ok=True)
    f_log = S5.smoke(adapter, os.path.join(base, "float_log.json"), repo=repo, fixture=fixture, src=src,
                     work=os.path.join(base, "float"), timeout=timeout)
    log = {"schema": SCHEMA, "repo": f_log["repo"], "language": lang, "adapter": f_log["adapter"],
           "adapter_sha256": f_log["adapter_sha256"], "env": f_log["env"],
           "runner_sha256": dict(f_log["runner_sha256"], **{S5._rel(p): _sha(p) for p in (__file__, RUN_PY, RUN_JL,
                                                                                          PROBE_JL)}),
           "float": {k: v for k, v in f_log.items() if k in ("t0", "dt", "rhs", "state", "result", "wall_s",
                                                              "sandbox_exit")},
           "typed": None}
    fr = f_log["result"]
    if fr["status"] == "not run":
        log["result"] = dict(fr)
    else:
        tr = typed_call(adapter, lang, os.path.join(base, "typed"), repo=repo, src=src if fixture else None,
                        timeout=timeout, H=H)
        log["typed"] = dict(tr, state="the probe's: LinearForm (Vector of them for SHAPE (n,)); t, h exact (Float64 "
                                      "if AS_FLOAT)", t_h="the probe's first (t, h) pair", rhs="the probe's tagging f")
        if fr["status"] != "pass":
            log["result"] = {"status": "fail", "failed_call": "float", "traceback": fr.get("traceback")}
        elif tr["status"] != "pass":
            log["result"] = {"status": "fail", "failed_call": "typed", "traceback": tr["traceback"]}
        else:
            log["result"] = {"status": "pass", "failed_call": None, "traceback": None}
    log["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    S5._write(out, log)
    return log


# ------------------------------------------------------------------------------------------------ frozen round 5

def linearform_failures(state_path=STATE) -> list[str]:
    """Round 5 keys whose stage B record's result cause says the adapter construction failed with
    LinearForm(::Int64)."""
    st = json.load(open(state_path))
    return sorted(k for k, r in st["keys"].items()
                  if all(x in ((r.get("result") or {}).get("cause") or "") for x in LINEARFORM_FAILURE))


def frozen_adapters(root=ROOT) -> list[dict]:
    """Every adapter file of the frozen manifest_r5.json's final attempts (sha256-checked), in key order."""
    MF = _load("manifest_r5_for_r6_smoke", os.path.join(A5, "manifest_r5.py"))
    man = json.load(open(os.path.join(root, MF.MANIFEST_REL)))
    out = []
    for key, e in sorted(man["entries"].items()):
        att = e["attempts"][e["final_attempt"] - 1]
        if not att.get("adapter"):
            continue
        p = os.path.join(root, att["adapter"])
        if _sha(p) != att["adapter_sha256"]:
            raise SystemExit(f"{key}: {att['adapter']} differs from the sha256 the manifest records")
        out.append({"key": key, "repo": e["repo"], "status": e["status"], "adapter": att["adapter"],
                    "adapter_sha256": att["adapter_sha256"]})
    return out


def first_line(tb):
    if not tb:
        return None
    lines = [x for x in tb.splitlines() if x.strip()]
    return lines[0][:300] if lines else None


def run_frozen(out_dir=HERE, smoke_fn=smoke, log=print) -> dict:
    expected = linearform_failures()
    rows = []
    for a in frozen_adapters():
        lg = smoke_fn(os.path.join(ROOT, a["adapter"]), os.path.join("/tmp/adapters_r6_frozen", a["key"] + ".json"),
                      repo=a["repo"], work=os.path.join("/tmp/adapters_r6_frozen", a["key"]))
        r = lg["result"]
        rows.append(dict(a, smoke=r["status"], failed_call=r.get("failed_call"),
                         float_status=lg["float"]["result"]["status"],
                         typed_status=(lg["typed"] or {}).get("status"),
                         traceback_first_line=first_line(r.get("traceback")),
                         traceback_sha256=hashlib.sha256(r["traceback"].encode()).hexdigest()
                         if r.get("traceback") else None))
        log(f"{a['key']}: {r['status']} ({r.get('failed_call')})")
    flagged = sorted(r["key"] for r in rows if r["smoke"] == "fail")
    doc = {"schema": "adapters_r6/smoke frozen r5 v1",
           "what": "smoke_r6.py (Float64 call + probe-typed call) on every adapter of the frozen round 5 manifest",
           "inputs": {os.path.relpath(p, ROOT): _sha(p) for p in (STATE, os.path.join(A5, "manifest_r5.json"))},
           "records_linearform_failures": {"count": len(expected), "keys": expected},
           "flagged": {"count": len(flagged), "keys": flagged},
           "agree_with_records": flagged == expected,
           "flagged_not_in_records": sorted(set(flagged) - set(expected)),
           "in_records_not_flagged": sorted(set(expected) - set(flagged)),
           "adapters": rows}
    with open(os.path.join(out_dir, "SMOKE_R5_FROZEN.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    with open(os.path.join(out_dir, "SMOKE_R5_FROZEN.md"), "w", encoding="utf-8") as fh:
        fh.write(render_md(doc))
    return doc


def render_md(doc):
    L = ["# Round 6 smoke check on the frozen round 5 adapters", "",
         "Generated by `benchmark/adapters_r6/smoke_r6.py frozen`; do not edit by hand. Each adapter of the frozen "
         "round 5 manifest gets round 5's Float64 smoke call and the round 6 probe-typed call (the probe's state and "
         "number types), under benchmark/stepmap/sb.sh in the round-4 environments. Adapters are read only.", "",
         f"- Stage B records with 'adapter construction failed ... LinearForm(::Int64)': "
         f"{doc['records_linearform_failures']['count']} keys: "
         + ", ".join(f"`{k}`" for k in doc["records_linearform_failures"]["keys"]),
         f"- Flagged by the round 6 smoke check: {doc['flagged']['count']} keys: "
         + (", ".join(f"`{k}`" for k in doc["flagged"]["keys"]) or "none"),
         f"- Same set: {'yes' if doc['agree_with_records'] else 'NO'}; flagged, not in the records: "
         f"{doc['flagged_not_in_records'] or 'none'}; in the records, not flagged: "
         f"{doc['in_records_not_flagged'] or 'none'}.", "",
         "| round 5 key | manifest status | Float64 call | typed call | smoke | first traceback line |",
         "|---|---|---|---|---|---|"]
    for r in doc["adapters"]:
        L.append("| " + " | ".join(str(x).replace("|", "\\|") for x in (
            r["key"], r["status"], r["float_status"], r["typed_status"], r["smoke"],
            r["traceback_first_line"] or "")) + " |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("one")
    o.add_argument("--adapter", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--repo")
    o.add_argument("--fixture", action="store_true")
    o.add_argument("--src")
    o.add_argument("--work")
    f = sub.add_parser("frozen")
    f.add_argument("--out-dir", default=HERE)
    a = ap.parse_args(argv)
    if a.cmd == "one":
        lg = smoke(a.adapter, a.out, repo=a.repo, fixture=a.fixture, src=a.src, work=a.work)
        print(json.dumps({"status": lg["result"]["status"], "failed_call": lg["result"].get("failed_call")}))
        return 0 if lg["result"]["status"] == "pass" else 1
    doc = run_frozen(a.out_dir, log=lambda m: print(m, file=sys.stderr))
    print(json.dumps({"flagged": doc["flagged"], "records": doc["records_linearform_failures"],
                      "agree": doc["agree_with_records"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
