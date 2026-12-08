"""Round 5 M3p: PROBE-RAN reach of the 23 in-domain round 5 claims, counted from the committed stage B records.

    uv run python benchmark/claims_r6/m3p_r5.py [OUT_DIR]

writes OUT_DIR/M3P_R5.json and OUT_DIR/M3P_R5.md (default: this directory) and prints the list claim by claim. No
network, no Julia, no adapter is run; nothing under benchmark/claims_r5/ is written.

DEFINITION. A claim is PROBE-RAN reached iff run_r5.outcome_of, applied to the stage B record of its round 5 key,
gives reached = True AND the checker outcome came from a probe that ran. Whether the probe ran is read from the
stage B record (state.json `keys[<round 5 key>]`): its `status`, and for a READY record its `result.verdict` and
`result.cause` (the harvest's cause string, which outcome_of passes on as the checker cause). That triple is looked
up in CAUSE_TABLE below. The rule is CLOSED-WORLD: a record that matches no row, or more than one, stops the script
(UnmappedCause); nothing falls through to a default. A cause that appears in a later round and is not in the table is
resolved by a new dated preregistration entry, never by a default here.

The traces (RUN/w/<sha256(key)[:16]>/0/trace.jsonl and the template's adapter_construction_errors.txt) are read as
a cross-check only: for every READY record the script states what the trace holds (pairs, their status, whether any
repository call was recorded, the construction log) and stops if it contradicts the table's reading.

POPULATION. The 23 claims of benchmark/claims_r6/REACH_BASELINE.json `claims` (the claims in domain after round 5
adapter-stage resolution), read from that file with their round 5 keys; not recomputed. The script checks that
outcome_of's `reached` agrees with REACH_BASELINE's per claim.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
if R5 not in sys.path:
    sys.path.insert(0, R5)

import run_r5 as R  # noqa: E402

RUN = os.path.join(R5, "runs", "stage_b_20261208")
STATE = os.path.join(RUN, "state.json")
BASELINE = os.path.join(HERE, "REACH_BASELINE.json")
ME = os.path.abspath(__file__)
MF = R.MF
READY, ACCEPTED, UNKNOWN = MF.READY, R.ACCEPTED, R.UNKNOWN
CONSTRUCTION_LOG = "adapter_construction_errors.txt"      # harvest.CONSTRUCTION_LOG
CONSTRUCTION_FAILED = "AdapterConstructionFailed"         # harvest.CONSTRUCTION_FAILED


class UnmappedCause(Exception):
    """A stage B record whose (status, verdict, cause) matches no row of CAUSE_TABLE, or more than one."""


REJECTED, ABI = R.H.REJECTED, R.H.ABI
OTHER = "other"                                           # harvest._probe_config's cause for a rejection off-repo
PROBE_COVERAGE = "probe coverage"                         # harvest_r4.PROBE_COVERAGE

# The closed table. One row per cause class: status of the stage B record; for READY records the result's verdict
# and its cause, matched exactly ('exact') or by prefix ('prefix'), or required absent (None); and for the two crash
# rows and the two timeout rows, `calls`: whether the key's trace records a right-hand-side call in some pair (True), or there is no trace or
# none of its pairs records one (False). `seen_in_r5` says whether the class occurs in the round 5 stage B records
# (checked by the script; a row marked True that occurs nowhere, or a row marked False that occurs, stops it). Rows
# not seen in round 5 are fixed here so that round 6 reads them the same way: every cause string the harvest code
# that run_r5.probe_entry calls can write (benchmark/stepmap/harvest.py _timed_sb lines 466-484 and _probe_config
# lines 520-576; benchmark/stepmap/harvest_r4.py probe_coverage lines 199-219; run_r5.probe_entry lines 445-470) and
# the fixed statuses run_r5.outcome_of knows (lines 482-513). Where a cause does not say whether a step of the
# repository's code was probed, the row says no: we prefer an undercount to a silent overcount.
CAUSE_TABLE = (
    {"id": "accepted", "status": READY, "verdict": ACCEPTED, "cause": None, "probe_ran": True, "seen_in_r5": True,
     "reason": "the probe ran on every (t, h) pair and the checker decided from its trace"},
    {"id": "rejected", "status": READY, "verdict": REJECTED, "cause": None, "probe_ran": True, "seen_in_r5": False,
     "reason": "harvest.py 549-552: the probe ran and stopped on a probe raise whose site is in repository code; the "
               "checker says the claim is wrong"},
    {"id": "inconclusive", "status": READY, "verdict": ABI, "cause": None, "probe_ran": True, "seen_in_r5": False,
     "reason": "harvest.py 544-546, 556-564: the probe completed on every pair and the state reading is affine but "
               "not consistent, so the checker cannot decide (verdict_r5 reports it INCONCLUSIVE); it ran"},
    {"id": "construction", "status": READY, "verdict": UNKNOWN, "cause": ("prefix", "adapter construction failed: "),
     "probe_ran": False, "seen_in_r5": True,
     "reason": "the adapter's own building of the repository objects failed inside step, before the repository's "
               "step was called; the outcome says the adapter was built far enough to fail, not that a step was "
               "probed"},
    {"id": "crash after a call", "status": READY, "verdict": UNKNOWN, "cause": ("exact", "crash"), "calls": True,
     "probe_ran": True, "seen_in_r5": False,
     "reason": "harvest.py 484, 534-537, 547-548: the probe crashed (non-zero exit, no trace, or an UNKNOWN state "
               "reading), and the trace records a right-hand-side call, so the repository's step was running"},
    {"id": "crash before a call", "status": READY, "verdict": UNKNOWN, "cause": ("exact", "crash"), "calls": False,
     "probe_ran": False, "seen_in_r5": False,
     "reason": "the same causes, but no trace or no recorded right-hand-side call: nothing shows a step of the "
               "repository's code ran (a crash inside it before its first call also lands here: an undercount)"},
    {"id": "timeout after a call", "status": READY, "verdict": UNKNOWN, "cause": ("exact", "timeout"),
     "calls": True, "probe_ran": True, "seen_in_r5": False,
     "reason": "harvest.py 477-483: the probe run hit its time limit, and the trace records a right-hand-side call, "
               "so the repository's step was running"},
    {"id": "timeout before a call", "status": READY, "verdict": UNKNOWN, "cause": ("exact", "timeout"),
     "calls": False, "probe_ran": False, "seen_in_r5": False,
     "reason": "the same time limit, but no trace or no recorded right-hand-side call: the limit may have been "
               "spent before the repository's step was called (Julia precompilation, adapter construction); a "
               "timeout inside the step before its first call also lands here: an undercount"},
    {"id": "other", "status": READY, "verdict": UNKNOWN, "cause": ("exact", OTHER), "probe_ran": False,
     "seen_in_r5": False,
     "reason": "harvest.py 553-555: a rejection whose raise site is not in repository code; the raise may be in the "
               "adapter before any repository call or in a dependency the step called, so whether the step was "
               "probed is ambiguous: no. Every such record is listed with its raw cause"},
    {"id": "probe coverage", "status": READY, "verdict": UNKNOWN, "cause": ("exact", PROBE_COVERAGE),
     "probe_ran": False, "seen_in_r5": False,
     "reason": "harvest_r4.py 199-219: a Trixi.jl UNKNOWN whose cause or detail holds a MethodError on a probe type, "
               "relabelled; it replaces any earlier cause, construction failures included (round 5's were such "
               "MethodErrors), so whether the step was probed is ambiguous: no"},
    {"id": "env at run", "status": READY, "verdict": UNKNOWN, "cause": ("prefix", R.NOT_RUN_ENV + ": "),
     "probe_ran": False, "seen_in_r5": False,
     "reason": "environment not OK at run time: run_r5.probe_entry records UNKNOWN and starts no probe"},
    {"id": "no fixed dt", "status": MF.NO_FIXED_DT, "verdict": None, "cause": None, "probe_ran": False,
     "seen_in_r5": False, "reason": "outcome_of: reached, UNKNOWN 'adapter: no fixed-dt entry'; no probe"},
    {"id": "unknown adapter", "status": MF.UNKNOWN_ADAPTER, "verdict": None, "cause": None, "probe_ran": False,
     "seen_in_r5": False, "reason": "outcome_of: reached, UNKNOWN 'adapter: second smoke failure'; no probe"},
    {"id": "not run env", "status": MF.NOT_RUN, "verdict": None, "cause": None, "probe_ran": False,
     "seen_in_r5": False, "reason": "outcome_of: reached, UNKNOWN 'NOT RUN (environment) (at smoke time)'; no probe"},
    {"id": "not reached", "status": MF.NOT_REACHED, "verdict": None, "cause": None, "probe_ran": False,
     "seen_in_r5": True,
     "reason": "outcome_of: not reached (the writer found no step for the function string); no probe"},
    {"id": "not reached excluded", "status": MF.NOT_REACHED_EXCLUDED, "verdict": None, "cause": None,
     "probe_ran": False, "seen_in_r5": False, "reason": "outcome_of: not reached (excluded directory); no probe"},
    {"id": "compiled", "status": MF.COMPILED, "verdict": None, "cause": None, "probe_ran": False, "seen_in_r5": True,
     "reason": "outcome_of: OUT OF DOMAIN 'compiled'; no probe (not in the 23)"},
)


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _rel(p):
    return os.path.relpath(p, ROOT)


def _cause_matches(spec, cause):
    if spec is None:
        return cause is None
    how, text = spec
    if not isinstance(cause, str):
        return False
    return cause == text if how == "exact" else cause.startswith(text)


def has_call(facts):
    """Does the trace (trace_facts) record a right-hand-side call in some pair? None if no facts were given."""
    if facts is None:
        return None
    return bool(facts.get("trace")) and (facts.get("pairs_with_calls") or 0) > 0


def row_matches(row, rec, facts=None):
    if rec.get("status") != row["status"]:
        return False
    if row["status"] != READY:
        return True
    res = rec.get("result") or {}
    if not (res.get("verdict") == row["verdict"] and _cause_matches(row["cause"], res.get("cause"))):
        return False
    # a row that reads the trace matches nothing when the trace facts were not given
    return "calls" not in row or (facts is not None and has_call(facts) == row["calls"])


def classify(rec, table=CAUSE_TABLE, facts=None):
    """The one CAUSE_TABLE row a stage B record matches (facts: trace_facts of its key, needed for 'crash'
    and 'timeout'); UnmappedCause if none or several."""
    hits = [r for r in table if row_matches(r, rec, facts)]
    if len(hits) != 1:
        res = rec.get("result") or {}
        raise UnmappedCause(f"{rec.get('key')}: status {rec.get('status')!r}, verdict {res.get('verdict')!r}, cause "
                            f"{res.get('cause')!r} (trace facts {'given' if facts is not None else 'not given'}) "
                            f"matches {len(hits)} rows of the cause table ({[r['id'] for r in hits]}); add a row by a "
                            "dated preregistration entry")
    return hits[0]


def probe_ran_reached(rec, table=CAUSE_TABLE, facts=None):
    """(reached by outcome_of, cause row, probe-ran reached). A reached outcome on a row with probe_ran False is not
    probe-ran reached; a not-reached outcome on a row with probe_ran True stops (the table and outcome_of disagree)."""
    row = classify(rec, table, facts)
    o = R.outcome_of(rec)
    reached = bool(o.get("reached"))
    if row["probe_ran"] and not reached:
        raise UnmappedCause(f"{rec.get('key')}: row {row['id']!r} says the probe ran but outcome_of says not reached")
    return reached, row, reached and row["probe_ran"]


# ---------------------------------------------------------------- traces (cross-check)

def work_dir(run, key):
    """harvest._probe_config's working directory for configuration 0 of a key."""
    return os.path.join(run, "w", hashlib.sha256(key.encode()).hexdigest()[:16], "0")


def trace_facts(run, key):
    """What the trace of a READY key holds: pairs with their status, whether any call was recorded, the first error,
    and the template's construction log (first line)."""
    w = work_dir(run, key)
    tp = os.path.join(w, "trace.jsonl")
    # the key's directory and the configuration index apart: a path ending in '/0' parses as a division by zero
    # (tests/test_division_by_zero.py reads every JSON string)
    text = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
    # run_probe.jl opens the trace before collecting, so a probe that died during collection leaves it empty: an empty
    # or whitespace-only trace is read as no trace (no recorded call)
    out = {"dir": _rel(os.path.dirname(w)), "config_index": int(os.path.basename(w)), "trace": bool(text.strip())}
    if out["trace"]:
        # a non-empty trace whose first line is not JSON raises: a corrupt trace must be loud, never a silent no
        tr = json.loads(text.splitlines()[0])["trace"]
        pairs = tr.get("pairs", [])
        out.update({"pairs": len(pairs), "pair_status": [p.get("status") for p in pairs],
                    "pairs_with_calls": sum(bool(p.get("calls")) for p in pairs),
                    "first_error": next((p.get("error") for p in pairs if p.get("error")), None)})
    lp = os.path.join(w, CONSTRUCTION_LOG)
    lines = [x for x in open(lp, errors="replace").read().splitlines() if x] if os.path.exists(lp) else []
    out["construction_log"] = lines[0] if lines else None
    return out


def trace_agrees(row_id, f):
    """Does the trace read the way the table row says? (accepted: every pair ok, each with recorded calls, no
    construction log; construction: a construction log or AdapterConstructionFailed in a pair error.)"""
    if row_id == "accepted":
        return (f["trace"] and f["pairs"] > 0 and all(s == "ok" for s in f["pair_status"])
                and f["pairs_with_calls"] == f["pairs"] and f["construction_log"] is None)
    if row_id == "construction":
        return bool(f["construction_log"]) or CONSTRUCTION_FAILED in (f.get("first_error") or "")
    return True


# ---------------------------------------------------------------- build

def records_table(state, table=CAUSE_TABLE, facts=None, check_seen=True):
    """Every stage B record through the table: {key: row id}; stops on an unmapped record or (check_seen) on a
    `seen_in_r5` flag the records contradict. facts: {key: trace_facts} for the READY keys."""
    facts = facts or {}
    got = {k: classify(rec, table, facts.get(k))["id"] for k, rec in sorted(state["keys"].items())}
    seen = set(got.values())
    bad = [r["id"] for r in table if r["seen_in_r5"] != (r["id"] in seen)]
    if check_seen and bad:
        raise SystemExit(f"cause table rows whose seen_in_r5 flag the records contradict: {bad}")
    return got


def other_listing(keys, by_key, claims_of):
    """Every record that maps to the catch-all row 'other', with its claims, key and RAW cause and detail. keys:
    {key: stage B record}; by_key: {key: row id}; claims_of: {key: [claim, ...]} (claims of the population)."""
    rows = []
    for k in sorted(by_key):
        if by_key[k] == "other":
            res = keys[k].get("result") or {}
            rows.append({"r5_key": k, "claims": sorted(claims_of.get(k, [])), "raw_cause": res.get("cause"),
                         "detail": res.get("detail")})
    return {"count": len(rows), "records": rows}


def render_other(listing):
    """The markdown lines of the 'other' listing: the count on its own line, then one line per record."""
    out = [f"Records mapped to `other`: {listing['count']}"] + ([""] if listing["records"] else [])
    for r in listing["records"]:
        out.append(f"- claims {', '.join(r['claims']) or '(none of the population)'}; key `{r['r5_key']}`; raw cause "
                   f"`{r['raw_cause']}`; detail: {_cell(r['detail'])}")
    return out


def population(baseline):
    rows = baseline["claims"]
    if len(rows) != baseline["headline"]["in_domain_claims"]:
        raise SystemExit("REACH_BASELINE.json: claims list and headline count differ")
    return [(r["claim"], r["r5_key"], r["r5"]["reached"]) for r in rows]


def build(state, baseline, run=RUN):
    keys = state["keys"]
    traces = {k: trace_facts(run, k) for k in sorted(keys) if keys[k]["status"] == READY}
    by_key = records_table(state, facts=traces)
    for k, f in traces.items():
        f["agrees"] = trace_agrees(by_key[k], f)
        if not f["agrees"]:
            raise SystemExit(f"{k}: the trace contradicts the cause table's reading ({by_key[k]})")
    claims = []
    for ck, key, base_reached in population(baseline):
        rec = keys[key]
        reached, row, pr = probe_ran_reached(rec, facts=traces.get(key))
        if reached != base_reached:
            raise SystemExit(f"{ck}: outcome_of reached {reached}, REACH_BASELINE {base_reached}")
        res = rec.get("result") or {}
        claims.append({"claim": ck, "r5_key": key, "status": rec["status"], "reached": reached,
                       "checker": res.get("verdict"), "cause": res.get("cause"), "cause_row": row["id"],
                       "probe_ran": row["probe_ran"], "probe_ran_reached": pr})
    k = sum(c["probe_ran_reached"] for c in claims)
    n = len(claims)
    rr = [c for c in claims if c["reached"]]
    return {
        "what": "round 5 M3p: probe-ran reach of the 23 in-domain round 5 claims, from the stage B records "
                "(benchmark/claims_r6/m3p_r5.py)",
        "definition": __doc__.split("DEFINITION. ", 1)[1].split("\n\nThe traces", 1)[0].replace("\n", " "),
        "field": "state.json keys[<round 5 key>]: status; for READY, result.verdict and result.cause",
        "cause_table": [dict(r, cause=list(r["cause"]) if r["cause"] else None) for r in CAUSE_TABLE],
        "m3p": {"k": k, "n": n, "r5_keys": len({c["r5_key"] for c in claims if c["probe_ran_reached"]})},
        "reached_outcome_of": {"k": len(rr), "n": n, "r5_keys": len({c["r5_key"] for c in rr})},
        "reached_not_probe_ran": {
            "claims": [c["claim"] for c in rr if not c["probe_ran_reached"]],
            "r5_keys": sorted({c["r5_key"] for c in rr if not c["probe_ran_reached"]})},
        "claims": claims,
        "other": other_listing(keys, by_key, {c["r5_key"]: [x["claim"] for x in claims if x["r5_key"] == c["r5_key"]]
                                              for c in claims}),
        "records": by_key,
        "traces": traces,
        "inputs": {_rel(p): _sha(p) for p in sorted([STATE, BASELINE, os.path.join(R5, "run_r5.py")]
                                                    + [os.path.join(ROOT, f["dir"], str(f["config_index"]), n_)
                                                       for f in traces.values()
                                                       for n_ in ("trace.jsonl", CONSTRUCTION_LOG)
                                                       if os.path.exists(os.path.join(ROOT, f["dir"],
                                                                                      str(f["config_index"]), n_))])},
    }


# ---------------------------------------------------------------- output

NOTES = """\
## Where a count of 3 or 4 can come from

- 3 is this count: the three ACCEPTED claims (ClimaTimeSteppers #79, #80, #81), one key each. Their traces hold
  three probed pairs each, every pair with recorded repository calls.
- The other four reached claims (#0, #1, #45, #82) ended UNKNOWN 'adapter construction failed'. They sit on three
  round 5 keys (#45 and #82 share LSRKEulerMethod), so "4" is the claim count of the construction failures and "3"
  is their key count. In each of their traces the probe process started but its first pair stopped with the
  template's AdapterConstructionFailed and no recorded call of repository code, and the run stopped there. Read
  as 'the probe process was started', they would count and M3p would be 7, equal to M3; read as 'a step of the
  repository's code was probed' (the table's reading), they do not.
- No reached claim in these records has a cause other than ACCEPTED or a construction failure, so no other cause
  class moves the count.
"""

def _cell(x):
    return "" if x is None else str(x).replace("|", "\\|")


def _cause_text(c):
    return c["cause"] or ("none (status READY)" if c["status"] == READY else c["status"])


def lines_by_claim(doc):
    return [f"{c['claim']}\t{c['r5_key']}\t{c['checker'] or '-'}\t{_cause_text(c)}\t"
            f"probe-ran {'yes' if c['probe_ran'] else 'no'}\t{'PROBE-RAN REACHED' if c['probe_ran_reached'] else ''}"
            for c in doc["claims"]]


def render_md(doc, json_sha):
    m, r = doc["m3p"], doc["reached_outcome_of"]
    out = ["# Round 5 M3p (probe-ran reach), from the stage B records", "",
           "Generated by `benchmark/claims_r6/m3p_r5.py`; do not edit by hand.",
           f"PIN: sha256 of `M3P_R5.json` = `{json_sha}`.", "",
           "## Definition", "", doc["definition"], "",
           f"Field read to decide \"probe ran\": `{doc['field']}`. The traces are a cross-check (table below).", "",
           "## Result", "",
           f"- M3p (round 5) = **{m['k']} of {m['n']}** claims probe-ran reached, on {m['r5_keys']} round 5 keys.",
           f"- Reached by `outcome_of` (the preregistered reading) = {r['k']} of {r['n']}, on {r['r5_keys']} round 5 "
           "keys.",
           f"- Reached but not probe-ran: {len(doc['reached_not_probe_ran']['claims'])} claims "
           f"({', '.join(doc['reached_not_probe_ran']['claims']) or 'none'}) on "
           f"{len(doc['reached_not_probe_ran']['r5_keys'])} round 5 keys.", "",
           "## Claim by claim (the 23 of REACH_BASELINE.json)", "",
           "| claim | round 5 key | checker outcome | cause | cause row | probe ran | probe-ran reached |",
           "|---|---|---|---|---|---|---|"]
    for c in doc["claims"]:
        out.append("| " + " | ".join(_cell(v) for v in (
            c["claim"], c["r5_key"], c["checker"] or "-", _cause_text(c), c["cause_row"],
            "yes" if c["probe_ran"] else "no", "yes" if c["probe_ran_reached"] else "no")) + " |")
    out += ["", NOTES.rstrip()]
    out += ["", "## The closed cause table", "",
            "A record matching no row (or several) stops the script. `seen in round 5` is checked against the "
            "records. `trace call` is read from the key's trace (some pair records a right-hand-side call) and is used "
            "only by the crash and timeout rows.", "",
            "| row | status | verdict | cause | trace call | probe ran | seen in round 5 | reason |",
            "|---|---|---|---|---|---|---|---|"]
    for t in doc["cause_table"]:
        cause = f"{t['cause'][0]} `{t['cause'][1]}`" if t["cause"] else ("none" if t["status"] == READY else "-")
        calls = "-" if "calls" not in t else ("yes" if t["calls"] else "no")
        out.append("| " + " | ".join(_cell(v) for v in (
            t["id"], t["status"], t["verdict"] or "-", cause, calls, "yes" if t["probe_ran"] else "no",
            "yes" if t["seen_in_r5"] else "no", t["reason"])) + " |")
    out += ["", "## The catch-all row `other`", "",
            "Every record that maps to `other`, by claim, key and raw cause. A non-zero count must be reviewed, and "
            "each such cause given its own row by a dated preregistration entry, before the next round starts.", ""]
    out += render_other(doc["other"])
    out += ["", f"## Every stage B record ({len(doc['records'])} keys) by cause row", ""]
    by = {}
    for k, v in doc["records"].items():
        by.setdefault(v, []).append(k)
    out += [f"- {v}: {len(ks)} keys" for v, ks in sorted(by.items())]
    out += ["", "## Traces of the READY records (cross-check)", "",
            "| round 5 key | pairs | pair status | pairs with a recorded call | construction log | agrees |",
            "|---|---|---|---|---|---|"]
    for k, f in doc["traces"].items():
        out.append("| " + " | ".join(_cell(v) for v in (
            k, f.get("pairs"), ", ".join(f.get("pair_status") or []), f.get("pairs_with_calls"),
            f["construction_log"] or "-", "yes" if f["agrees"] else "NO")) + " |")
    out += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in doc["inputs"].items()]
    return "\n".join(out) + "\n"


def write(out_dir=HERE):
    doc = build(json.load(open(STATE)), json.load(open(BASELINE)))
    jp = os.path.join(out_dir, "M3P_R5.json")
    with open(jp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    with open(os.path.join(out_dir, "M3P_R5.md"), "w", encoding="utf-8") as fh:
        fh.write(render_md(doc, _sha(jp)))
    return doc


if __name__ == "__main__":
    d = write(sys.argv[1] if len(sys.argv) > 1 else HERE)
    print("\n".join(lines_by_claim(d)))
    print(f"M3p (round 5) = {d['m3p']['k']} of {d['m3p']['n']}")
    print("\n".join(render_other(d["other"])))
