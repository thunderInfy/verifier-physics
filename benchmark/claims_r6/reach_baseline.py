"""Round 6 reach baseline: replay the round 5 stage B queue under (function, scheme) keying and a compiled-language
pre-check, from committed round 5 records only.

No network, no Julia, no adapter is imported or run, nothing under benchmark/claims_r5/ is written. Inputs (sha256
recorded in the output): benchmark/adapters_r5/QUEUE.json, benchmark/adapters_r5/manifest_r5.json and every final
attempt's resolution.json it names (sha256-checked against the manifest), the stage B run state
benchmark/claims_r5/runs/stage_b_20261208/state.json, the PRIMARY claim files (through run_r5.load_repos), and
benchmark/claims_r5/REPORT_R5_STAGE_B.json (cross-check only).

    uv run python benchmark/claims_r6/reach_baseline.py [OUT_DIR]

writes OUT_DIR/REACH_BASELINE.json and OUT_DIR/REACH_BASELINE.md (default: this directory). The measure's definition
is DEFINITION below; it is printed verbatim into the .md.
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
REPORT = os.path.join(R5, "REPORT_R5_STAGE_B.json")
# benchmark/adapters_r5/CONTRACT.md "What the adapter must not choose": the fixed reason text an adapter session
# writes when the step needs a method/order the function string does not name and the code has no default
MEMBER_NOT_NAMED = "step needs a method/order the function string does not name"
PROBED_LANGS = ("python", "julia")

REACHED, WOULD_REACH, REMOVED, NOT_REACHED = ("reached", "would be reached (upper bound)",
                                              "removed by the compiled pre-check", "still not reached")

DEFINITION = """\
MEASURED from the records: "reached in round 5". A claim is reached in round 5 iff run_r5.outcome_of, applied to the
stage B state.json record of its round 5 queue key, returns reached = True. The code is wider than "got a probe
outcome ACCEPTED, CANDIDATE or UNKNOWN": outcome_of also gives reached = True, with an UNKNOWN and no probe, to the
manifest statuses NO ADAPTER: no fixed dt, UNKNOWN (adapter) and NOT RUN (environment). The code wins. In these
records no key has any of those three statuses, so here every reached claim had a probe.

The population is the 23 claims IN DOMAIN after adapter-stage resolution: the claim keys of QUEUE.json (the 36
IN DOMAIN at queue time) whose outcome_of is not OUT OF DOMAIN 'compiled'.

OUR DEFINITIONS (design choices, not measurements):
D1. Round 6 key = (repository, function, scheme) of the resolved claim, exact strings, null scheme a value
    (resolve.ResolvedClaim.id). Two claims share a round 6 key iff they share all three.
D2. Cited files of a claim = the step_site path and every call_path path of the final-attempt resolution.json of
    its ROUND 5 key (manifest_r5.json names it, with its sha256). A replay has no round 6 resolution; the round 5
    one stands in for it.
D3. Compiled pre-check: the claim is REMOVED iff some cited file's extension maps, in pack_output.EXT_LANGS, only
    to languages in pack_output.COMPILED (.c, .h, .C, .pyx, .cpp, .f90, ...). Extensions are lower-cased as
    run_r5.cited_languages does, so '.C' counts as C/C++. Variant D3s (reported beside it): the step_site path
    alone, as run_r5.adapter_compiled_keys reads it.
D4. A claim not removed is WOULD BE REACHED (upper bound) iff either
    (a) it was reached in round 5 (same function string, same round 5 resolution naming a non-compiled step site);
    or (b) all of: its round 5 cause is NOT REACHED (resolution); its round 5 resolution's reason starts with the
        CONTRACT.md text "step needs a method/order the function string does not name" (cause class 'member not
        named'); its round 6 key holds a different set of claims than its round 5 key (keying changes
        membership); its scheme is non-null; and at least one cited file is in a probed language (.py, .jl).
D5. Every other claim is STILL NOT REACHED, with the first failing condition of D4(b) as its cause.

"Reached", "removed" and "still not reached" partition the 23 claims. "Would be reached" is an UPPER BOUND on round
6 reach under these two changes. It is not a prediction of any verdict, and not a prediction that an adapter will
resolve the key: D4(b) only says the one recorded obstacle (the function string did not name a member) is removed by
the new key.
"""

NOTES = """\
## Where the records differ from what we expected

- The task and the design note (`DESIGN_FAMILY_CLAIMS.md` 4.2, branch work/w0903) treat moose #11/#12/#13 as becoming
  single-member keys under (function, scheme). They do not: all three resolved claims have the same scheme string,
  'explicit Strong Stability Preserving (SSP) Runge-Kutta', and differ only in `order` (1, 2, 3). Under D1 they stay
  one 3-claim key, so keying alone changes nothing for them. Only CTS #42/#43/#44 become single-member keys among the
  six. (They are removed by the D3 pre-check anyway, because the round 5 resolution's call path cites
  `ExplicitSSPRungeKutta.C`; this matches the design note's caveat in 4.2.)
- (function, scheme) also splits keys the task did not name: CTS `LSRKEulerMethod` (#45, #82; both reached in round
  5) and XCALibre `RK3`, `RK4`, `RK5` (#4/#7, #5/#8, #6/#9; the split does not lift their cause).
- REPORT_R5_STAGE_B.json agrees with the replay on every round 5 count it states (36, 13, 23, 7, 16; cross-check
  above). Its per-repository 'reclassified' figures count claims; over keys the 13 claims are 10 round 5 keys (4
  anuga_core, 6 moose).

## Open questions (not decided here)

1. D2: in round 6 the pre-check runs before queueing. Which resolution does it read? The replay uses the round 5
   adapter-stage resolution, so "the pre-check catches 13 of 13 reclassified claims" is close to circular: it shows
   the pre-check agrees with the adapter-stage rule on the same records, not that a pre-queue resolution would cite
   the same files.
2. D3 against D3s: does a file cited only in the call path count as "cites"? It moves 3 claims (moose #11-#13)
   between "removed" and "still not reached"; the reach count (10 of 23 claims) is the same under both.
3. Does the round 6 adapter see the scheme string even where the key's claims do not change? If it does, Trixi
   #0/#1/#2 could move. Their scheme strings equal the function's last name ('PairedExplicitRK2' etc.), so they add
   no text, but whether that blocks resolution is a judgement; D4(b) counts them not reached.
4. moose #11-#13 name their member only through `order`. Keying on (function, scheme, order) would split them, but
   the adapter is blind to the claim's numerics (15.B3), so that is a contract question, not a keying one.
5. Split keys of claims reached in round 5 (CTS #45/#82) need two adapter sessions in round 6. D4(a) assumes both
   resolve as the one round 5 session did.
6. "Reached" says nothing about verdicts: 4 of the 7 claims reached in round 5 ended UNKNOWN (adapter construction
   failed); see the per-claim table.
"""


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _rel(p):
    return os.path.relpath(p, ROOT)


def _claim_sort(ck):
    repo, i = ck.rsplit("#", 1)
    return repo, int(i)


def _compiled(path):
    langs = R.cited_languages(path)
    return bool(langs) and all(x in R.PO.COMPILED for x in langs)


def _probed(path):
    langs = R.cited_languages(path)
    return bool(langs) and all(x in PROBED_LANGS for x in langs)


def load_resolutions(manifest, root=ROOT):
    """{round 5 key: parsed final-attempt resolution.json}, each checked against the sha256 manifest_r5.json records."""
    out = {}
    for key, e in sorted(manifest["entries"].items()):
        att = e["attempts"][e["final_attempt"] - 1]
        p = os.path.join(root, att["resolution"])
        if _sha(p) != att["resolution_sha256"]:
            raise SystemExit(f"{key}: {att['resolution']} differs from the sha256 manifest_r5.json records")
        out[key] = json.load(open(p, encoding="utf-8"))
    return out


def cited_files(res):
    """D2: the step_site path, then every call_path path, in record order, without repeats."""
    seen = []
    for p in [(res.get("step_site") or {}).get("path")] + [c.get("path") for c in res.get("call_path") or []]:
        if p and p not in seen:
            seen.append(p)
    return seen


def precheck(res):
    """D3 and D3s on one resolution: (compiled cited files, compiled step site or None)."""
    files = cited_files(res)
    site = (res.get("step_site") or {}).get("path")
    return [f for f in files if _compiled(f)], (site if site and _compiled(site) else None)


def resolved_claims(repos):
    """{claim key: ResolvedClaim} through resolve.resolve_repo, keyed as report_r5 keys claims."""
    out = {}
    for e in repos:
        rr = R.RS.resolve_repo(e["repo"], e.get("writer_a"), e.get("writer_b"))
        for i, c in enumerate(rr.claims):
            out[R.RP.claim_key(e["repo"], i)] = c
    return out


def _r5_status(o, claim):
    if o.get("out_of_domain"):
        return {"reached": False, "out_of_domain": o["out_of_domain"], "cause": o["cause"]}
    if not o["reached"]:
        return {"reached": False, "cause": o["cause"]}
    res = o["result"]
    v = R.V.verdict(claim, res) if claim.order is not None else None
    return {"reached": True, "checker": res.verdict, "checker_cause": res.cause,
            "claim_verdict": v.verdict if v else None}


def replay_row(ck, claim, r5key, outcome, res, r5_members, r6_members, step_site_only=False):
    """One claim's replay under D1-D5 (or D3s when step_site_only)."""
    comp, site_comp = precheck(res)
    removed_by = ([site_comp] if site_comp else []) if step_site_only else comp
    st = _r5_status(outcome, claim)
    row = {"claim": ck, "r5_key": r5key, "r5": st, "r6_key": claim.id, "scheme": claim.scheme,
           "function": claim.function, "r5_key_claims": r5_members, "r6_key_claims": r6_members,
           "cited_files": cited_files(res), "precheck": {"removed": bool(removed_by), "compiled_files": removed_by}}
    if removed_by:
        row["replay"], row["cause"] = REMOVED, "compiled: " + ", ".join(removed_by)
        return row
    if st["reached"]:
        row["replay"], row["cause"] = WOULD_REACH, "reached in round 5"
        return row
    reason = res.get("reason") or ""
    row["r5_reason"] = reason
    checks = [
        (st["cause"] == R.MF.NOT_REACHED, f"round 5 cause {st['cause']!r} is not NOT REACHED (resolution)"),
        (reason.startswith(MEMBER_NOT_NAMED), "NOT REACHED (resolution), reason other than member not named"),
        (r5_members != r6_members, "NOT REACHED (resolution), member not named; (function, scheme) keying leaves "
                                   "the key's claims unchanged"),
        (claim.scheme is not None, "NOT REACHED (resolution), member not named; null scheme"),
        (any(_probed(f) for f in row["cited_files"]), "no cited file in a probed language"),
    ]
    fail = next((why for ok, why in checks if not ok), None)
    row["replay"], row["cause"] = ((NOT_REACHED, fail) if fail else
                                   (WOULD_REACH, "member not named in round 5; the (function, scheme) key names it"))
    return row


def _members(groups, key):
    return sorted(groups[key], key=_claim_sort)


def replay(queue, manifest, state, repos, resolutions, step_site_only=False):
    """(rows for the 23, rows for the 13 adapter-stage reclassified claims). Pure: parsed records in, plain data out."""
    claims = resolved_claims(repos)
    outcomes = R.outcomes_of(queue, state["keys"])
    r5_of = {ck: e["key"] for e in queue["entries"] for ck in e["claim_keys"]}
    r5_groups, r6_groups = {}, {}
    for ck, k in r5_of.items():
        r5_groups.setdefault(k, []).append(ck)
        r6_groups.setdefault(claims[ck].id, []).append(ck)
    rows = []
    for ck in sorted(r5_of, key=_claim_sort):
        k = r5_of[ck]
        rows.append(replay_row(ck, claims[ck], k, outcomes[ck], resolutions[k], _members(r5_groups, k),
                               _members(r6_groups, claims[ck].id), step_site_only))
    return ([r for r in rows if not r["r5"].get("out_of_domain")],
            [r for r in rows if r["r5"].get("out_of_domain") == "compiled"])


def _count(rows, field="claim"):
    return len({r[field] for r in rows})


def _keys(rows, field):
    return sorted({r[field] for r in rows})


def headline(rows):
    n = len(rows)
    r5 = [r for r in rows if r["r5"]["reached"]]
    by = {s: [r for r in rows if r["replay"] == s] for s in (WOULD_REACH, REMOVED, NOT_REACHED)}
    causes = {}
    for r in by[NOT_REACHED]:
        causes.setdefault(r["cause"], []).append(r["claim"])
    return {
        "in_domain_claims": n,
        "reached_r5": {"claims": len(r5), "of": n, "r5_keys": _count(r5, "r5_key")},
        "would_be_reached": {"claims": len(by[WOULD_REACH]), "of": n, "r6_keys": _count(by[WOULD_REACH], "r6_key"),
                             "of_which_reached_r5": sum(r["r5"]["reached"] for r in by[WOULD_REACH])},
        "removed_by_precheck": {"claims": len(by[REMOVED]), "of": n, "r6_keys": _count(by[REMOVED], "r6_key")},
        "still_not_reached": {"claims": len(by[NOT_REACHED]), "of": n,
                              "r6_keys": _count(by[NOT_REACHED], "r6_key"),
                              "by_cause": {c: {"claims": len(v), "ids": sorted(v, key=_claim_sort)}
                                           for c, v in sorted(causes.items())}},
        "keys": {"r5": _count(rows, "r5_key"), "r6": _count(rows, "r6_key")},
    }


def lists(rows, recl):
    by_r5 = {}
    for r in rows:
        by_r5.setdefault(r["r5_key"], []).append(r)
    keying = []
    for r in rows:
        if r["r5_key_claims"] != r["r6_key_claims"] or r["claim"] in NAMED_SIX:
            keying.append({"claim": r["claim"], "r5_key": r["r5_key"], "r5_key_claims": r["r5_key_claims"],
                           "r6_key": r["r6_key"], "r6_key_claims": r["r6_key_claims"],
                           "change": ("split: own key" if len(r["r6_key_claims"]) == 1 else "split")
                           if r["r5_key_claims"] != r["r6_key_claims"] else
                           "none: every claim of the round 5 key has this same scheme string",
                           "replay": r["replay"]})
    return {
        "keying_changes": keying,
        "named_six": [k for k in keying if k["claim"] in NAMED_SIX],
        "precheck_removed": [{"claim": r["claim"], "r5_key": r["r5_key"], "r6_key": r["r6_key"],
                              "files": r["precheck"]["compiled_files"]} for r in rows if r["replay"] == REMOVED],
        "precheck_removed_reclassified": [{"claim": r["claim"], "r5_key": r["r5_key"], "r6_key": r["r6_key"],
                                           "files": r["precheck"]["compiled_files"]} for r in recl],
        "still_not_reached": [{"claim": r["claim"], "r5_key": r["r5_key"], "r6_key": r["r6_key"],
                               "cause": r["cause"], "r5_reason": r.get("r5_reason")}
                              for r in rows if r["replay"] == NOT_REACHED],
    }


# the six claims the task names as becoming single-member keys (CTS ExplicitAlgorithm, moose ExplicitSSPRungeKutta)
NAMED_SIX = ("CliMA/ClimaTimeSteppers.jl#42", "CliMA/ClimaTimeSteppers.jl#43", "CliMA/ClimaTimeSteppers.jl#44",
             "idaholab/moose#11", "idaholab/moose#12", "idaholab/moose#13")


def reclassified_check(recl):
    """Would the pre-check (D3, and D3s) have caught the 13 round 5 adapter-stage reclassifications?"""
    caught = [r for r in recl if r["precheck"]["removed"]]
    return {"claims": len(recl), "caught_claims": len(caught), "r5_keys": _count(recl, "r5_key"),
            "caught_r5_keys": _count(caught, "r5_key"), "r6_keys": _count(recl, "r6_key"),
            "caught_r6_keys": _count(caught, "r6_key"),
            "missed": sorted(r["claim"] for r in recl if not r["precheck"]["removed"])}


def report_crosscheck(rep, rows, recl):
    """The replay's round 5 counts against REPORT_R5_STAGE_B.json totals and denominators."""
    t = rep["totals"]["all"]
    mine = {"in_domain_queue_time": len(rows) + len(recl), "reclassified_at_adapter_stage": len(recl),
            "in_domain": len(rows), "reached": sum(r["r5"]["reached"] for r in rows),
            "not_reached": sum(not r["r5"]["reached"] for r in rows)}
    theirs = {k: t.get(k) for k in mine}
    return {"replay": mine, "report": theirs, "agree": mine == theirs}


def inputs():
    m = json.load(open(R.MANIFEST))
    files = [R.QUEUE, R.MANIFEST, STATE, REPORT] + [os.path.join(ROOT, e["attempts"][e["final_attempt"] - 1]
                                                                ["resolution"]) for e in m["entries"].values()]
    return {_rel(p): _sha(p) for p in sorted(files)}


def build():
    queue = R.QR.load_queue(R.QUEUE)
    manifest = json.load(open(R.MANIFEST))
    state = json.load(open(STATE))
    repos = R.load_repos()
    res = load_resolutions(manifest)
    rows, recl = replay(queue, manifest, state, repos, res)
    rows_s, recl_s = replay(queue, manifest, state, repos, res, step_site_only=True)
    return {
        "what": "round 6 reach baseline: replay of the round 5 stage B queue under (function, scheme) keying and a "
                "compiled-language pre-check (benchmark/claims_r6/reach_baseline.py)",
        "definition": DEFINITION,
        "inputs": inputs(),
        "headline": headline(rows),
        "reclassified_check": reclassified_check(recl),
        "lists": lists(rows, recl),
        "variant_step_site_only": {"headline": headline(rows_s), "reclassified_check": reclassified_check(recl_s)},
        "report_crosscheck": report_crosscheck(json.load(open(REPORT)), rows, recl),
        "claims": rows,
        "reclassified_claims": recl,
    }


# ---------------------------------------------------------------- output

def _md_cell(x):
    return str(x).replace("|", "\\|")


def _short_key(k):
    return k.rsplit("__", 1)[0]


def render_md(doc, json_sha):
    h, rc, L = doc["headline"], doc["reclassified_check"], doc["lists"]
    vs = doc["variant_step_site_only"]
    n = h["in_domain_claims"]
    out = ["# Round 6 reach baseline (replay of the round 5 queue)", "",
           "Generated by `benchmark/claims_r6/reach_baseline.py` from committed round 5 records; do not edit by hand.",
           f"PIN: sha256 of `REACH_BASELINE.json` = `{json_sha}`.", "",
           "Labels: [measured] = counted from the round 5 records; [definition] = depends on our D1-D5 below.", "",
           "## Definition of the measure", "", "```", doc["definition"].rstrip(), "```", "",
           "## Headline (counts)", "",
           f"- [measured] {h['reached_r5']['claims']} of {n} in-domain round-5 claims reached in round 5 (as "
           f"recorded), on {h['reached_r5']['r5_keys']} round 5 keys.",
           f"- [definition] {h['would_be_reached']['claims']} of {n} in-domain round-5 claims would be reached under "
           f"the replay (upper bound), on {h['would_be_reached']['r6_keys']} round 6 keys "
           f"({h['would_be_reached']['of_which_reached_r5']} of them reached in round 5).",
           f"- [definition] {h['removed_by_precheck']['claims']} of {n} in-domain round-5 claims removed by the "
           f"compiled pre-check, on {h['removed_by_precheck']['r6_keys']} round 6 keys.",
           f"- [definition] {h['still_not_reached']['claims']} of {n} in-domain round-5 claims still not reached, "
           f"on {h['still_not_reached']['r6_keys']} round 6 keys, by cause:"]
    for c, v in h["still_not_reached"]["by_cause"].items():
        out.append(f"  - {v['claims']} claims: {c} ({', '.join(v['ids'])})")
    out += [f"- [measured] keys over the {n} claims: {h['keys']['r5']} round 5 keys, {h['keys']['r6']} round 6 keys.",
            f"- [definition] the pre-check on the round 5 adapter-stage reclassifications: caught "
            f"{rc['caught_claims']} of {rc['claims']} claims, {rc['caught_r5_keys']} of {rc['r5_keys']} round 5 keys "
            f"({rc['caught_r6_keys']} of {rc['r6_keys']} round 6 keys); missed: {rc['missed'] or 'none'}. This is "
            "read from the same round 5 resolutions the adapter-stage rule read, so agreement is expected; it does "
            "not show that a pre-queue resolution would cite the same files.",
            "",
            "Variant D3s (pre-check on the step_site path only, as `adapter_compiled_keys` reads it): "
            f"{vs['headline']['would_be_reached']['claims']} of {n} claims would be reached, "
            f"{vs['headline']['removed_by_precheck']['claims']} of {n} removed, "
            f"{vs['headline']['still_not_reached']['claims']} of {n} still not reached "
            f"(reclassifications caught: {vs['reclassified_check']['caught_claims']} of "
            f"{vs['reclassified_check']['claims']} claims, {vs['reclassified_check']['caught_r5_keys']} of "
            f"{vs['reclassified_check']['r5_keys']} round 5 keys).", ""]
    x = doc["report_crosscheck"]
    out += [f"Cross-check with `REPORT_R5_STAGE_B.json` (all repositories): replay {x['replay']}, report "
            f"{x['report']}: {'agree' if x['agree'] else 'DISAGREE'}.", "",
            "## Per-claim table (the 23 in-domain claims)", "",
            "| claim | round 5 key | round 5 status | round 6 key (repo\\|function\\|scheme) | compiled pre-check "
            "| replay |", "|---|---|---|---|---|---|"]
    for r in doc["claims"]:
        s = r["r5"]
        st = (f"reached (checker {s['checker']}, claim {s['claim_verdict']})" if s["reached"]
              else f"not reached: {s['cause']}")
        pc = ("removed: " + ", ".join(r["precheck"]["compiled_files"])) if r["precheck"]["removed"] else "kept"
        out.append("| " + " | ".join(_md_cell(v) for v in (r["claim"], _short_key(r["r5_key"]), st, r["r6_key"], pc,
                                                           f"{r['replay']}: {r['cause']}")) + " |")
    out += ["", "## Lists by key", "",
            "### The six claims named as single-member under (function, scheme)", "",
            "| claim | round 5 key (claims) | round 6 key (claims) | what keying changes | replay |",
            "|---|---|---|---|---|"]
    for k in L["named_six"]:
        out.append("| " + " | ".join(_md_cell(v) for v in (
            k["claim"], f"{_short_key(k['r5_key'])} ({len(k['r5_key_claims'])})",
            f"{k['r6_key']} ({len(k['r6_key_claims'])})", k["change"], k["replay"])) + " |")
    out += ["", "### Every claim whose key membership changes under (function, scheme)", "",
            "| claim | round 5 key (claims) | round 6 key (claims) | replay |", "|---|---|---|---|"]
    for k in L["keying_changes"]:
        if k["r5_key_claims"] != k["r6_key_claims"]:
            out.append("| " + " | ".join(_md_cell(v) for v in (
                k["claim"], f"{_short_key(k['r5_key'])} ({len(k['r5_key_claims'])})",
                f"{k['r6_key']} ({len(k['r6_key_claims'])})", k["replay"])) + " |")
    out += ["", "### Removed by the compiled pre-check (of the 23)", "",
            "| claim | round 5 key | round 6 key | compiled cited files |", "|---|---|---|---|"]
    for k in L["precheck_removed"]:
        out.append("| " + " | ".join(_md_cell(v) for v in (k["claim"], _short_key(k["r5_key"]), k["r6_key"],
                                                           ", ".join(k["files"]))) + " |")
    out += ["", "### Removed by the compiled pre-check (the 13 round 5 adapter-stage reclassifications)", "",
            "| claim | round 5 key | round 6 key | compiled cited files |", "|---|---|---|---|"]
    for k in L["precheck_removed_reclassified"]:
        out.append("| " + " | ".join(_md_cell(v) for v in (k["claim"], _short_key(k["r5_key"]), k["r6_key"],
                                                           ", ".join(k["files"]) or "none")) + " |")
    out += ["", "### Still not reached under the replay", "",
            "| claim | round 5 key | round 6 key | cause | round 5 resolution reason (first 120 characters) |",
            "|---|---|---|---|---|"]
    for k in L["still_not_reached"]:
        out.append("| " + " | ".join(_md_cell(v) for v in (k["claim"], _short_key(k["r5_key"]), k["r6_key"],
                                                           k["cause"], (k["r5_reason"] or "")[:120])) + " |")
    out += ["", NOTES.rstrip()]
    out += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in doc["inputs"].items()]
    return "\n".join(out) + "\n"


def write(out_dir=HERE):
    doc = build()
    text = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    jp = os.path.join(out_dir, "REACH_BASELINE.json")
    with open(jp, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(os.path.join(out_dir, "REACH_BASELINE.md"), "w", encoding="utf-8") as fh:
        fh.write(render_md(doc, _sha(jp)))
    return doc


if __name__ == "__main__":
    d = write(sys.argv[1] if len(sys.argv) > 1 else HERE)
    print(json.dumps(d["headline"], indent=1))
