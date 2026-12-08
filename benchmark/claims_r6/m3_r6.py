"""Round 6 M3 / M3p and the gate on the 23 round 5 claims, from the RUN state run_r6.py wrote.

    uv run python benchmark/claims_r6/m3_r6.py [RUN] [--out DIR]

RUN defaults to benchmark/claims_r6/run_r6 (the archived, committed run); writes DIR/REPORT_R6_M3.{json,md}
(default: this directory). No network, no Julia, no probe.

* M3  = k of 23 reached by run_r5.outcome_of (the preregistered measure), on the record of each claim's round 6 key
  (MANIFEST_R6_RUN.json).
* M3p = k of 23 probe-ran reached through m3p_r5's closed cause table (`classify`, `probe_ran_reached`, with
  `trace_facts` of the round 6 RUN for every READY key). A record that matches no row raises (closed world); the
  trace must agree with the row (m3p_r5.trace_agrees). Every record on the catch-all row 'other' is listed.
* M3p twice: (a) under the LSRK wrapper convention entry, as measured; (b) with claims #0, #1, #45 and #82 (the
  LowStorageRungeKutta2N keys) counted as not probe-ran.
* Gate: gate_r6.gate(M3, M3p (a)); gate_r6.gate(M3, M3p (b)) for reference. If (a) passes and (b) fails, the
  report's first paragraph says the pass relies on the four LSRK keys.
No verdict rates and nothing about the round 6 sample.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = _load("m3p_r5_for_m3_r6", os.path.join(HERE, "m3p_r5.py"))
G = _load("gate_r6_for_m3_r6", os.path.join(HERE, "gate_r6.py"))
D = _load("run_r6_for_m3_r6", os.path.join(HERE, "run_r6.py"))
R = M.R
READY = M.READY
ME = os.path.abspath(__file__)
LSRK_CLAIMS = D.LSRK_CLAIMS

NOTE_WRAPPER = ("The LSRK wrapper-text comparison normalised whitespace runs and a trailing argument-list comma, as "
                "implemented in queue_r6.py; the strict comparison's mismatches were on those only "
                "(PREREG_R6_SAMPLE.md, clarification of 2026-12-08).")
NOTE_AB = ("The (α, β) check has teeth only for #0 (LSRK54CarpenterKennedy, 5 stages) and #1 "
           "(LSRK144NiegemannDiehlBusch, 14 stages). For #45 and #82 (LSRKEulerMethod, one stage, A = 0) it checks "
           "the single pair (1, 0//1): true, but close to empty.")
DEVIATION = ("Recorded contract deviation (PREREG_R6_SAMPLE.md, 2026-12-08 addition 'LSRK wrapper convention'): the "
             "LSRK adapters' right-hand-side wrapper does arithmetic, α f + β du "
             "(`du .= α .* f(τ, u) .+ β .* du`), the one form that entry permits, on the keys of claims #0, #1, #45 "
             "and #82.")


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def claim_keys(manifest, population):
    """{claim: manifest key}; every claim of the population on exactly one entry."""
    out = {}
    for k, e in manifest["entries"].items():
        for ck in e["claims"]:
            if ck in out:
                raise SystemExit(f"{ck} on two manifest entries ({out[ck]}, {k})")
            out[ck] = k
    missing = [c for c in population if c not in out]
    extra = sorted(set(out) - set(population))
    if missing or extra:
        raise SystemExit(f"manifest claims and the population differ: missing {missing}, extra {extra}")
    return out


def build(state, manifest, baseline, run, facts=None):
    """The measures (module docstring). facts: {key: trace_facts} (default: read from run for every READY record)."""
    keys = state["keys"]
    population = [r["claim"] for r in baseline["claims"]]
    if len(population) != G.N:
        raise SystemExit(f"population of {len(population)} claims, the gate is defined on {G.N}")
    where = claim_keys(manifest, population)
    absent = sorted(set(manifest["entries"]) - set(keys))
    if absent:
        raise SystemExit(f"state.json has no record for {absent}: the run is not finished")
    for k, rec in keys.items():
        if rec["status"] != manifest["entries"][k]["status"]:
            raise SystemExit(f"{k}: state status {rec['status']!r}, manifest {manifest['entries'][k]['status']!r}")
    if facts is None:
        facts = {k: M.trace_facts(run, k) for k in sorted(keys) if keys[k]["status"] == READY}
    by_key = M.records_table(state, facts=facts, check_seen=False)
    for k, f in facts.items():
        f["agrees"] = M.trace_agrees(by_key[k], f)
        if not f["agrees"]:
            raise SystemExit(f"{k}: the trace contradicts the cause table's reading ({by_key[k]})")
    claims = []
    for ck in population:
        k = where[ck]
        rec, e = keys[k], manifest["entries"][k]
        reached, row, pr = M.probe_ran_reached(rec, facts=facts.get(k))
        res = rec.get("result") or {}
        claims.append({"claim": ck, "key": k, "origin": e["origin"], "status": rec["status"],
                       "verdict": res.get("verdict"), "cause": res.get("cause"), "cause_row": row["id"],
                       "reached": reached, "probe_ran_reached": pr,
                       "probe_ran_reached_b": pr and ck not in LSRK_CLAIMS})
    n = len(claims)
    m3 = sum(c["reached"] for c in claims)
    m3p_a = sum(c["probe_ran_reached"] for c in claims)
    m3p_b = sum(c["probe_ran_reached_b"] for c in claims)
    ga, gb = G.gate(m3, m3p_a), G.gate(m3, m3p_b)
    claims_of = {}
    for c in claims:
        claims_of.setdefault(c["key"], []).append(c["claim"])
    return {
        "what": "round 6 M3 / M3p and the gate on the 23 round 5 claims (benchmark/claims_r6/m3_r6.py)",
        "m3": {"k": m3, "n": n}, "m3p_a": {"k": m3p_a, "n": n}, "m3p_b": {"k": m3p_b, "n": n,
                                                                        "not_probe_ran": list(LSRK_CLAIMS)},
        "gate_a": {"passes": ga[0], "reason": ga[1]}, "gate_b": {"passes": gb[0], "reason": gb[1]},
        "relies_on_lsrk": ga[0] and not gb[0],
        "claims": claims,
        "other": M.other_listing(keys, by_key, claims_of),
        "records": by_key,
        "traces": facts,
    }


# ---------------------------------------------------------------- output

def _cell(x):
    return "" if x is None else str(x).replace("|", "\\|")


def first_paragraph(doc):
    m3, a, b = doc["m3"], doc["m3p_a"], doc["m3p_b"]
    ga, gb = doc["gate_a"], doc["gate_b"]
    s = (f"Gate (on M3p (a)): {'PASSES' if ga['passes'] else 'FAILS'} ({ga['reason']}). "
         f"M3 = {m3['k']} of {m3['n']} reached by `run_r5.outcome_of`. "
         f"M3p (a), under the LSRK wrapper convention entry, as measured = {a['k']} of {a['n']} probe-ran reached. "
         f"M3p (b), with claims #0, #1, #45 and #82 counted as not probe-ran = {b['k']} of {b['n']}; "
         f"gate on (b), for reference: {'passes' if gb['passes'] else 'fails'} ({gb['reason']}).")
    if doc["relies_on_lsrk"]:
        s = ("The pass relies on the four LSRK keys (claims #0, #1, #45, #82): with their claims counted as not "
             f"probe-ran, M3p is {b['k']} of {b['n']} and the gate fails. " + s)
    return s


def render_md(doc, json_sha, run_note=()):
    out = ["# Round 6 M3 / M3p on the round 5 claims", "",
           "Generated by `benchmark/claims_r6/m3_r6.py`; do not edit by hand.",
           f"PIN: sha256 of `REPORT_R6_M3.json` = `{json_sha}`.", "",
           first_paragraph(doc), "",
           f"- M3 = {doc['m3']['k']} of {doc['m3']['n']}",
           f"- M3p (a) = {doc['m3p_a']['k']} of {doc['m3p_a']['n']}",
           f"- M3p (b) = {doc['m3p_b']['k']} of {doc['m3p_b']['n']}",
           f"- gate_r6.gate(M3, M3p (a)): {doc['gate_a']['reason']}",
           f"- gate_r6.gate(M3, M3p (b)) (reference): {doc['gate_b']['reason']}", "",
           "## Claim by claim (the 23 of REACH_BASELINE.json)", "",
           "| claim | key | adapter origin | manifest status | verdict | cause | cause-table row | reached "
           "(outcome_of) | probe-ran reached |",
           "|---|---|---|---|---|---|---|---|---|"]
    for c in doc["claims"]:
        out.append("| " + " | ".join(_cell(v) for v in (
            c["claim"], c["key"], c["origin"], c["status"], c["verdict"] or "-", c["cause"] or "-", c["cause_row"],
            "yes" if c["reached"] else "no", "yes" if c["probe_ran_reached"] else "no")) + " |")
    out += ["", "## The catch-all row `other`", ""] + M.render_other(doc["other"])
    out += ["", "## Notes", "", f"- {NOTE_WRAPPER}", f"- {NOTE_AB}", f"- {DEVIATION}"]
    if run_note:
        out += ["", "## Run", ""] + [f"- {x}" for x in run_note]
    out += ["", "## Traces of the READY records (cross-check)", "",
            "| key | trace | pairs | pair status | pairs with a recorded call | construction log | agrees |",
            "|---|---|---|---|---|---|---|"]
    for k, f in doc["traces"].items():
        out.append("| " + " | ".join(_cell(v) for v in (
            k, "yes" if f["trace"] else "no", f.get("pairs"), ", ".join(f.get("pair_status") or []),
            f.get("pairs_with_calls"), f.get("construction_log") or "-", "yes" if f["agrees"] else "NO")) + " |")
    out += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in doc.get("inputs", {}).items()]
    return "\n".join(out) + "\n"


def write(run=D.ARCHIVE, out_dir=HERE):
    state = json.load(open(os.path.join(run, "state.json")))
    manifest = json.load(open(D.MANIFEST_RUN))
    baseline = json.load(open(D.BASELINE))
    doc = build(state, manifest, baseline, run)
    g = json.load(open(os.path.join(run, "gate_r6.json")))
    doc["soundness_gate"] = {k: g.get(k) for k in ("ok", "items", "verdict_changes", "differences")}
    inputs = [os.path.join(run, "state.json"), os.path.join(run, "gate_r6.json"), D.MANIFEST_RUN, D.BASELINE, ME,
              D.ME, M.ME, os.path.join(HERE, "gate_r6.py")]
    doc["inputs"] = {os.path.relpath(p, ROOT): _sha(p) for p in sorted(inputs)}
    jp = os.path.join(out_dir, "REPORT_R6_M3.json")
    with open(jp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    sg = doc["soundness_gate"]
    note = [f"13.5 soundness gate (run_r5.gate in the round 6 RUN, before any probe): "
            f"{'ok' if sg['ok'] else 'DIFFERENCES'}, {sg['items']} items, {sg['verdict_changes']} verdict changes",
            f"RUN: `{os.path.relpath(run, ROOT)}` (MANIFEST.txt lists every file of the scratch RUN)"]
    with open(os.path.join(out_dir, "REPORT_R6_M3.md"), "w", encoding="utf-8") as fh:
        fh.write(render_md(doc, _sha(jp), note))
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run", nargs="?", default=D.ARCHIVE)
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args(argv)
    d = write(a.run, a.out)
    print(first_paragraph(d))
    for c in d["claims"]:
        print(f"{c['claim']}\t{c['origin']}\t{c['verdict'] or c['status']}\t{c['cause_row']}\t"
              f"{'REACHED' if c['reached'] else ''}\t{'PROBE-RAN' if c['probe_ran_reached'] else ''}")
    print("\n".join(M.render_other(d["other"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
