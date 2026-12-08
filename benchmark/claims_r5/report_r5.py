"""Round 5 report skeleton (benchmark/ARTIFACT_PREREG.md s15, 15.A4-15.A6, 15.B4-15.B6; ANSWERS Q1, Q2, Q8-Q10, Q13,
Q14, Q16, P1', CONTROL CONFIGURATIONS ADD; s14 RECORD round-4 hand check errata 1-3). Driven by synthetic inputs
until stage A and stage B exist; nothing here reads a claim file, runs an adapter or probes a map.

build(repos, outcomes, ...) -> report dict; render_md(report) -> markdown.

repos: [{"repo": owner/name, "writer_a": [claims_v0.Claim] or None (void), "writer_b": ... }], one per repository.
outcomes: {claim key: {"reached": True, "map": map id, "config": configuration, "result": verdict_r5.CheckerResult}
           or {"reached": False, "cause": text}}, for every IN DOMAIN claim (claim key = claim_key(repo, i), i the
           position in that repository's resolved claims). A reached outcome may carry "default_config": True (the
           adapter manifest's flag, s15 ADAPTER RULES); a NOT REACHED cause is the manifest status, so
           'NOT REACHED (excluded_dir)' is counted apart from 'NOT REACHED (resolution)'.
hand_checked (build): claim keys of DEFAULT-CONFIG disagreements with a hand-check record; default empty.
adapter_compiled (build): {claim key: record} of the claims whose adapter-stage resolution is 'NO ADAPTER: compiled'
           and cites a compiled file (s15 CLARIFICATION, LANGUAGE: the language is that of the file the resolution
           cites). The caller derives it from the committed adapter-stage records only (manifest_r5.json and the
           resolution.json files it lists; run_r5.adapter_compiled_keys); report_r5 reads nothing itself. Each key
           must be IN DOMAIN under domain.classify (the queue-time classification); it is moved to OUT OF DOMAIN, row
           ADAPTER_COMPILED only: not stage A's 'compiled' (repository class) row and not NOT REACHED. domain.py is
           neither changed nor replaced. Default: none.

Rules carried into every table:
* per repository, never pooled across repositories for a headline (15.B6); the one pooled figure is the coverage of
  documented time-stepping claims over all 26 (headline) and over the 19 (second), as ANSWERS P1' asks, labelled;
* n and a Wilson 95% interval on every proportion (report_r4.wilson_of, round 4's Wilson code);
* IN DOMAIN reported once with sub-rows reached / NOT REACHED (Q8); OUT OF DOMAIN by reason code;
* two IN DOMAIN denominators, both counted from the data: at queue time (domain.classify, before adapter-stage
  resolution) and after adapter-stage resolution (queue time minus the adapter_compiled claims); every rate uses the
  post-resolution one, and the queue-time figure is printed once beside it;
* 'order via closed list' counted separately in every table (R5-2);
* ACCEPTED split table-exact first, old-state-exact second (errata 2); COMPUTED-WITHIN-BOUND never called certified
  (errata 1); Rosenbrock J = 0 / IMEX without implicit part named only EXPLICIT_AS_RUN (errata 3);
* pyGIMLi-excluded figures beside every cross-repository count.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stepmap"))

import domain as D  # noqa: E402
import report_r4  # noqa: E402
import resolve as RS  # noqa: E402
import verdict_r5 as V  # noqa: E402
from claims_v0 import TableauSource  # noqa: E402

PYGIMLI = "gimli-org/pyGIMLi"
CTS = "CliMA/ClimaTimeSteppers.jl"
TRIXI = "trixi-framework/Trixi.jl"
JUTUL = "sintefmath/Jutul.jl"
CODE_SATURNE = "code-saturne/code_saturne"
CONTROL_FILE = os.path.join(HERE, "control_claim_pygimli_o3.json")
CONTROL_LABEL = "control claim, not docs-derived"
O3_CONFIG = "pyGIMLi RungeKutta.step order=3"
# 15.B5 NEGATIVE: the round-4 ACCEPTED maps. Which map id each one is, is the stage B driver's input.
NEGATIVE_CONTROLS = ("CTS step_u!", "Trixi 2N", "Trixi SSP", "Trixi 3Sstar", "Trixi PERK2", "moose",
                     "pyGIMLi order=1", "pyGIMLi order=2")
CTS_CONTROL_CONFIGS = ("SSP333", "ARK2GKC")
REPOS_VS_P1 = ("REPOS.md 'in-scope' means the repository has Python/Julia step-map candidates (e.g. code_saturne, "
               "anuga glue code); P1' is about docs claims; both hold at once.")
VERDICTS = (V.ACCEPTED, V.CANDIDATE, V.UNKNOWN, V.INCONCLUSIVE)
STOP = "STOP"
LANGUAGE_LABEL = "language from resolution, not docs"
# the OUT OF DOMAIN row of claims whose adapter-stage resolution cites a compiled file; not one of domain.REASON_CODES
ADAPTER_COMPILED = f"compiled, resolved to compiled at adapter stage ({LANGUAGE_LABEL})"
OOD_ROWS = D.REASON_CODES + (ADAPTER_COMPILED,)
DENOMINATOR_RULE = ("every rate uses the IN DOMAIN count after adapter-stage resolution (queue time minus the claims "
                    "resolved to compiled at adapter stage) as its denominator; the figure on the queue-time count is "
                    "printed once beside it")


def claim_key(repo, i):
    return f"{repo}#{i}"


def rate(k, n):
    return report_r4.wilson_of(k, n)


def rate_md(x):
    return report_r4._rate_md(x)


def _split(claims):
    """{'n', 'docs_stated', 'via_list'}: every count is given with its 'order via closed list' part (R5-2)."""
    via = sum(c.order_source == RS.ORDER_VIA_LIST for c in claims)
    return {"n": len(claims), "via_list": via, "not_via_list": len(claims) - via}


# ---------------------------------------------------------------- the control claim (Q1)

def control_claim():
    """The positive-control claim template as a resolve.ResolvedClaim, labelled CONTROL_LABEL (outside every rate)."""
    d = json.load(open(CONTROL_FILE, encoding="utf-8"))
    assert d["label"] == CONTROL_LABEL and d["outside_every_rate"] is True
    c = d["claim"]
    return RS.ResolvedClaim(
        repo=c["repo"], function=c["function"], scheme=c["scheme"],
        tableau_source=TableauSource(c["tableau_source"]["kind"], c["tableau_source"]["text"]), order=c["order"],
        contract=c["contract"], eltype=c["eltype"], time_dependence=c["time_dependence"],
        method_class=c["method_class"], provenance=CONTROL_LABEL, writers=(), order_source=RS.ORDER_STATED,
        notes=(CONTROL_LABEL,))


def _is_order_below_candidate(v):
    return v is not None and v.verdict == V.CANDIDATE and V.ORDER_BELOW in v.classes


def positive_control(docs, founder_verdict):
    """15.B5 POSITIVE with ANSWERS Q1/Q2. docs: [(resolved claim, Verdict)] of stage B claims that reached the
    pyGIMLi order=3 configuration. founder_verdict: the control claim's Verdict, or None if not run."""
    out = {"docs": [], "stop": False, "founder_needed": False}
    if not docs:
        out["docs_status"] = "NOT REACHED: no docs claim reaches the configuration (reach failure, reported)"
        out["founder_needed"] = True
    for c, v in docs:
        row = {"scheme": c.scheme, "time_dependence": c.time_dependence, "order": c.order, "verdict": v.verdict,
               "classes": list(v.classes)}
        # S15-OPEN: 'reached and not CANDIDATE = STOP' is applied literally to every non-autonomous / unstated docs
        # claim that reaches the configuration, whatever order it states (a stated order <= 1 would fire STOP).
        if c.time_dependence == "autonomous":
            row["status"] = ("autonomous with doc_evidence: autonomous order 3 is correct, no CANDIDATE due (Q2); "
                             "the control claim runs as in Q1")
            out["founder_needed"] = True
        elif _is_order_below_candidate(v):
            row["status"] = "CANDIDATE ORDER-BELOW, as expected"
        elif v is not None and v.dc_unchecked:
            # S15-OPEN: a DEFAULT-CONFIG disagreement on the control is neither the expected CANDIDATE nor a STOP
            # until its hand check (s15 ADAPTER RULES)
            row["status"] = f"{V.DC_UNCHECKED}: the control is decided after the hand check"
            out["pending_hand_check"] = True
        else:
            row["status"] = f"{STOP} (soundness): reached, {c.time_dependence}, and not CANDIDATE ORDER-BELOW"
            out["stop"] = True
        out["docs"].append(row)
    if out["founder_needed"]:
        if founder_verdict is None:
            out["founder_status"] = f"{CONTROL_LABEL}: to run once (Q1), outside every rate"
        elif _is_order_below_candidate(founder_verdict):
            out["founder_status"] = f"{CONTROL_LABEL}: CANDIDATE ORDER-BELOW, as expected (outside every rate)"
        else:
            out["founder_status"] = f"{STOP} (soundness): {CONTROL_LABEL} is {founder_verdict.verdict}, not " \
                                    "CANDIDATE ORDER-BELOW"
            out["stop"] = True
    return out


def negative_controls(per_map, ids):
    """15.B5 NEGATIVE with Q14. per_map: {map id: [(repo, claim, Verdict)]}; ids: {control label: map id}."""
    rows = []
    for lab in NEGATIVE_CONTROLS:
        mid = ids.get(lab)
        hits = per_map.get(mid, []) if mid else []
        if not hits:
            rows.append({"control": lab, "map": mid, "status": "not named"})
            continue
        below = [h for h in hits if V.ORDER_BELOW in h[2].classes]
        rows.append({"control": lab, "map": mid, "claims": len(hits),
                     "status": (f"ORDER-BELOW on {len(below)} claim(s): traced before anything else is reported"
                                if below else "no ORDER-BELOW, as expected"),
                     "trace_first": bool(below)})
    return rows


def cts_control_configs(results):
    """CONTROL CONFIGURATIONS ADD: SSP333 and ARK2GKC expected ACCEPTED; non-ACCEPTED -> traced CANDIDATE, not STOP,
    not a round-5 discovery unless traced. results: {name: CheckerResult or None (not run)}."""
    rows = []
    for n in CTS_CONTROL_CONFIGS:
        r = results.get(n)
        if r is None:
            st = "not run"
        elif r.verdict == V.ACCEPTED:
            st = "ACCEPTED, as expected"
        else:
            st = (f"{r.verdict}: traced as a CANDIDATE under the usual rules (not STOP; not counted as a round-5 "
                  "discovery unless traced)")
        rows.append({"config": n, "status": st})
    return rows


# ---------------------------------------------------------------- one repository

def _verdict_of(key, c, o, hand_checked):
    """s15 ADAPTER RULES, DEFAULT-CONFIG: o['default_config'] comes from the adapter manifest (manifest_r5.py);
    hand_checked is the set of claim keys with a hand-check record ('model-session review, founder-recorded')."""
    dc = bool(o.get("default_config"))
    if key in hand_checked:
        if not dc or not V.verdict(c, o["result"], default_config=True).dc_unchecked:
            raise ValueError(f"hand-check record for {key}, which is not a DEFAULT-CONFIG disagreement")
        return V.verdict(c, o["result"], default_config=True, hand_checked=True)
    return V.verdict(c, o["result"], default_config=dc)


def _counted_classes(v):
    """Disagreement classes counted in the main table: a DEFAULT-CONFIG disagreement not yet hand-checked is counted
    apart (default_config.unchecked_classes), never as a CANDIDATE class."""
    return tuple(f.cls for f in v.findings if f.status != V.DC_UNCHECKED)


def default_config_counts(vs):
    """DEFAULT-CONFIG results counted apart: agreement (ACCEPTED, counts), unchecked disagreements (not CANDIDATE),
    hand-checked CANDIDATEs, and the rest (UNKNOWN / INCONCLUSIVE for other reasons)."""
    d = [v for v in vs if v.default_config]
    un = [v for v in d if v.dc_unchecked]
    return {"n": len(d), "agree": sum(v.verdict == V.ACCEPTED for v in d), "unchecked": len(un),
            "unchecked_classes": {k: sum(f.cls == k and f.status == V.DC_UNCHECKED for v in un for f in v.findings)
                                  for k in (V.ORDER_BELOW, V.TABLEAU_MISMATCH)},
            "hand_checked_candidate": sum(v.hand_checked for v in d),
            "other": sum(v.verdict in (V.UNKNOWN, V.INCONCLUSIVE) and not v.dc_unchecked for v in d)}


def repo_block(entry, repo_class, outcomes, spike_lines=None, hand_checked=frozenset(), excluded_counts=None,
               adapter_compiled=None):
    adapter_compiled = adapter_compiled or {}
    rr = RS.resolve_repo(entry["repo"], entry.get("writer_a"), entry.get("writer_b"))
    blk = {"repo": rr.repo, "class": repo_class, "status": rr.status,
           "agreement": rate(rr.agreeing, rr.union) if rr.status == RS.BOTH else None,
           "claims": _split(rr.claims),
           "single_writer_claims": sum(c.provenance == RS.SINGLE_WRITER for c in rr.claims)}
    doms = [D.classify(c, repo_class, spike_lines) for c in rr.claims]
    queue_ind = [(i, c) for i, (c, d) in enumerate(zip(rr.claims, doms)) if d.status == D.IN_DOMAIN]
    # s15 CLARIFICATION, LANGUAGE: IN DOMAIN at queue time, resolved to a compiled file at the adapter stage
    moved = [(i, c) for i, c in queue_ind if claim_key(rr.repo, i) in adapter_compiled]
    ind = [(i, c) for i, c in queue_ind if claim_key(rr.repo, i) not in adapter_compiled]
    out = [(c, d) for c, d in zip(rr.claims, doms) if d.status == D.OUT_OF_DOMAIN]
    for i, _ in moved:
        o = outcomes.get(claim_key(rr.repo, i))
        if o is not None and "out_of_domain" not in o:
            raise ValueError(f"{claim_key(rr.repo, i)}: resolved to compiled at adapter stage, but its stage B "
                             f"outcome is {o}")
    reached, not_reached, nr_causes = [], [], Counter()
    for i, c in ind:
        o = outcomes.get(claim_key(rr.repo, i))
        if o is None:
            raise KeyError(f"no stage B outcome for IN DOMAIN claim {claim_key(rr.repo, i)} ({c.scheme})")
        if "out_of_domain" in o:
            raise ValueError(f"{claim_key(rr.repo, i)}: outcome {o}, but no adapter-stage compiled record for it")
        if o["reached"]:
            reached.append((i, c, o))
        else:
            not_reached.append(c)
            nr_causes[o["cause"]] += 1
    blk["in_domain"] = {**_split([c for _, c in ind]), "reached": _split([c for _, c, _ in reached]),
                        "not_reached": _split(not_reached), "not_reached_causes": dict(nr_causes),
                        "share_of_claims": rate(len(ind), len(rr.claims)),
                        "reached_share": rate(len(reached), len(ind)),
                        "queue_time": {**_split([c for _, c in queue_ind]),
                                       "share_of_claims": rate(len(queue_ind), len(rr.claims)),
                                       "reached_share": rate(len(reached), len(queue_ind))},
                        "reclassified_at_adapter_stage": len(moved)}
    by_reason = {}
    for code in D.REASON_CODES:
        cs = [c for c, d in out if d.reason == code]
        by_reason[code] = {**_split(cs), "method_class_disagreement": sum(d.text is not None for c, d in out
                                                                          if d.reason == code)}
    by_reason[ADAPTER_COMPILED] = {**_split([c for _, c in moved]), "method_class_disagreement": 0,
                                   "label": LANGUAGE_LABEL, "claim_keys": [claim_key(rr.repo, i) for i, _ in moved],
                                   "manifest_keys": sorted({adapter_compiled[claim_key(rr.repo, i)]["key"]
                                                            for i, _ in moved})}
    blk["out_of_domain"] = {**_split([c for c, _ in out] + [c for _, c in moved]), "by_reason": by_reason}
    blk["q17"] = D.q17_figure(rr.claims, repo_class, spike_lines)
    stage_b = [(i, c, o) for i, c, o in reached if c.order is not None]
    blk["stage_b_population"] = _split([c for _, c in ind if c.order is not None])
    blk["stage_b_population_queue_time"] = _split([c for _, c in queue_ind if c.order is not None])
    rows, per_map = [], {}
    for src in (RS.ORDER_STATED, RS.ORDER_VIA_LIST):
        sub = [(i, c, o) for i, c, o in stage_b if c.order_source == src]
        vs = [(i, c, o, _verdict_of(claim_key(rr.repo, i), c, o, hand_checked)) for i, c, o in sub]
        acc = [(o["result"], v) for _, _, o, v in vs if o["result"].verdict == V.ACCEPTED and (
            v.verdict in (V.ACCEPTED, V.CANDIDATE) or v.dc_unchecked)]
        blk.setdefault("verdicts", {})[src] = {
            "n": len(vs), **{k: sum(v.verdict == k for *_, v in vs) for k in VERDICTS},
            "map_accepted_table_exact": sum(r.table_exact is True for r, _ in acc),
            "map_accepted_old_state_exact": sum(r.old_state_exact is True for r, _ in acc),
            "map_accepted": len(acc),
            "classes": {k: sum(k in _counted_classes(v) for *_, v in vs) for k in V.CLASSES},
            "default_config": default_config_counts([v for *_, v in vs]),
            "candidate_rate": rate(sum(v.verdict == V.CANDIDATE for *_, v in vs), len(vs))}
        for i, c, o, v in vs:
            rows.append({"key": claim_key(rr.repo, i), "order_source": src, "provenance": c.provenance,
                         "map": o.get("map"), "config": o.get("config"), "verdict": v.verdict,
                         "classes": list(v.classes), "default_config": v.default_config,
                         "dc_unchecked": v.dc_unchecked, "lines": V.render(v)})
            # once per distinct id: a map id equal to its config id would otherwise count the claim twice
            for k in dict.fromkeys((o.get("map"), o.get("config"))):
                per_map.setdefault(k, []).append((rr.repo, c, v))
    blk["rows"] = rows
    # s15 ADAPTER RULES, EXCLUDED DIRECTORY: population candidates inside excluded directories (manifest_r5.py
    # excluded_counts, from SUBTREE_SIZES.json); None when not given
    blk["excluded_dir_candidates"] = (excluded_counts or {}).get(rr.repo)
    return blk, rr, per_map


# ---------------------------------------------------------------- predictions (15.A6 with ANSWERS P1', Q9, Q10)

def p1_prime(blocks, spike_lines=None):
    rows, ok = [], True
    for b in blocks:
        if b["class"] != D.COMPILED_ONLY and b["repo"] != CODE_SATURNE:
            continue
        if (spike_lines or {}).get(b["repo"]):
            st = "excepted (compiled spike line, Q18)"
        elif b["status"] == RS.EXCLUDED_REPO:
            # S15-OPEN: an excluded repository (both writers void twice) has no claims; recorded, not evaluated.
            st = "not evaluated (repository excluded)"
        else:
            st = "MET" if b["in_domain"]["n"] == 0 else "MISSED"
            ok &= st == "MET"
        rows.append({"repo": b["repo"], "class": b["class"], "in_domain": b["in_domain"]["n"], "status": st})
    return {"status": "MET" if ok else "MISSED", "per_repo": rows, "note": REPOS_VS_P1}


def p2(blocks):
    """S15-OPEN: 'the majority of claims OUT OF DOMAIN (implicit)' read as: more than half of Jutul's resolved claims
    are OUT OF DOMAIN with reason implicit."""
    b = next((x for x in blocks if x["repo"] == JUTUL), None)
    if b is None:
        return {"status": "not evaluated (no Jutul block)"}
    k, n = b["out_of_domain"]["by_reason"]["implicit"]["n"], b["claims"]["n"]
    return {"status": "MET" if 2 * k > n else "MISSED", "implicit_out": rate(k, n)}


def p3(repos, rrs, names_o3_stepper=None):
    """Q10: MET only on a docs-stated order 3 (a raw writer claim); a list-filled match is reported 'P3 met only via
    closed list' and counts as MISSED. S15-OPEN: which claim 'names the order-3 SSP RK stepper' is a predicate the
    team gives (names_o3_stepper(claim) -> bool); without it P3 is not evaluated."""
    if names_o3_stepper is None:
        return {"status": "not evaluated (no predicate for 'names the order-3 SSP RK stepper' given)"}
    e = next((x for x in repos if x["repo"] == PYGIMLI), None)
    raw = [c for w in ("writer_a", "writer_b") for c in ((e or {}).get(w) or ())]
    if any(c.order == 3 and names_o3_stepper(c) for c in raw):
        return {"status": "MET"}
    rr = rrs.get(PYGIMLI)
    if rr and any(c.order == 3 and c.order_source == RS.ORDER_VIA_LIST and names_o3_stepper(c) for c in rr.claims):
        return {"status": "MISSED", "note": "P3 met only via closed list"}
    return {"status": "MISSED"}


def p4(blocks):
    """Q9: >= 5 in-domain scorable claims each for ClimaTimeSteppers and Trixi; evaluated without and with list-filled
    orders; MET only without."""
    rows = {}
    for repo in (CTS, TRIXI):
        b = next((x for x in blocks if x["repo"] == repo), None)
        sb = b["stage_b_population"] if b else {"n": 0, "via_list": 0, "not_via_list": 0}
        rows[repo] = {"without_list": sb["not_via_list"], "with_list": sb["n"]}
    met = all(r["without_list"] >= 5 for r in rows.values())
    with_list = all(r["with_list"] >= 5 for r in rows.values())
    return {"status": "MET" if met else "MISSED", "per_repo": rows,
            "with_list_fill": "met" if with_list else "not met"}


def p5(blocks):
    """S15-OPEN: 'below 0.8 in at least half the repos' is read over the repositories that have an agreement figure
    (two writers, at least one claim)."""
    figs = [b["agreement"] for b in blocks if b["agreement"] and b["agreement"]["n"]]
    k = sum(f["share"] < 0.8 for f in figs)
    return {"status": "MET" if figs and 2 * k >= len(figs) else "MISSED", "below_0_8": rate(k, len(figs))}


# ---------------------------------------------------------------- the report

def coverage(blocks, only_in_scope=False, exclude=(), queue_time=False):
    sel = [b for b in blocks if (not only_in_scope or b["class"] == D.IN_SCOPE) and b["repo"] not in exclude]
    ind = [b["in_domain"]["queue_time"]["n"] if queue_time else b["in_domain"]["n"] for b in sel]
    return rate(sum(ind), sum(b["claims"]["n"] for b in sel))


def coverages(blocks, queue_time=False):
    return {"all_26_headline": coverage(blocks, queue_time=queue_time),
            "in_scope_19_second": coverage(blocks, True, queue_time=queue_time),
            "all_excluding_pygimli": coverage(blocks, exclude=(PYGIMLI,), queue_time=queue_time),
            "in_scope_excluding_pygimli": coverage(blocks, True, exclude=(PYGIMLI,), queue_time=queue_time)}


DENOMINATOR_KEYS = ("in_domain_queue_time", "reclassified_at_adapter_stage", "in_domain_after_resolution",
                    "stage_b_population_queue_time", "stage_b_population_after_resolution")


def denominators(blocks):
    """The IN DOMAIN count at queue time and after adapter-stage resolution, overall and per repository (those with
    any IN DOMAIN claim at queue time), both counted from the blocks, never constants. Refuses if after != queue
    time - reclassified anywhere."""
    per = {}
    for b in blocks:
        ind = b["in_domain"]
        q, k, n = ind["queue_time"]["n"], ind["reclassified_at_adapter_stage"], ind["n"]
        if n != q - k:
            raise ValueError(f"{b['repo']}: IN DOMAIN {n} != queue time {q} - reclassified {k}")
        if q:
            per[b["repo"]] = dict(zip(DENOMINATOR_KEYS, (q, k, n, b["stage_b_population_queue_time"]["n"],
                                                         b["stage_b_population"]["n"])))

    def tot(excl=()):
        return {k: sum(v[k] for r, v in per.items() if r not in excl) for k in DENOMINATOR_KEYS}
    return {"rule": DENOMINATOR_RULE, "all": tot(), "excluding_pygimli": tot((PYGIMLI,)), "per_repo": per}


def totals(blocks, exclude=()):
    """Counts only (no rate, no headline) summed over repositories."""
    sel = [b for b in blocks if b["repo"] not in exclude]
    return {"repos": len(sel), "claims": sum(b["claims"]["n"] for b in sel),
            "in_domain": sum(b["in_domain"]["n"] for b in sel),
            "in_domain_queue_time": sum(b["in_domain"]["queue_time"]["n"] for b in sel),
            "reclassified_at_adapter_stage": sum(b["in_domain"]["reclassified_at_adapter_stage"] for b in sel),
            "reached": sum(b["in_domain"]["reached"]["n"] for b in sel),
            "not_reached": sum(b["in_domain"]["not_reached"]["n"] for b in sel),
            "out_of_domain": {code: sum(b["out_of_domain"]["by_reason"][code]["n"] for b in sel)
                              for code in OOD_ROWS},
            "via_list": sum(b["claims"]["via_list"] for b in sel)}


def build(repos, outcomes, *, classes=None, spike_lines=None, negative_ids=None, founder_verdict=None,
          cts_controls=None, gate_differences=(), names_o3_stepper=None, hand_checked=(), excluded_counts=None,
          adapter_compiled=None):
    """hand_checked: claim keys whose DEFAULT-CONFIG disagreement has a hand-check record (default none);
    excluded_counts: {repo: {'outside', 'in_scope'}} (manifest_r5.py excluded_counts) or None;
    adapter_compiled: {claim key: adapter-stage record with its manifest 'key'} (module docstring) or None."""
    classes = classes or D.repo_classes()
    adapter_compiled = dict(adapter_compiled or {})
    hand_checked = frozenset(hand_checked)
    stray = {k for k in hand_checked if k not in outcomes}
    if stray:
        raise ValueError(f"hand-check records for claim keys with no stage B outcome: {sorted(stray)}")
    blocks, rrs, per_map = [], {}, {}
    for e in repos:
        b, rr, pm = repo_block(e, classes[e["repo"]], outcomes, spike_lines, hand_checked, excluded_counts,
                               adapter_compiled)
        blocks.append(b)
        rrs[e["repo"]] = rr
        for k, v in pm.items():
            per_map.setdefault(k, []).extend(v)
    moved = {k for b in blocks for k in b["out_of_domain"]["by_reason"][ADAPTER_COMPILED]["claim_keys"]}
    if set(adapter_compiled) != moved:
        raise ValueError("adapter-stage compiled records for claims that are not IN DOMAIN at queue time: "
                         f"{sorted(set(adapter_compiled) - moved)}")
    docs_o3 = [(c, v) for _, c, v in per_map.get(O3_CONFIG, [])]
    pos = positive_control(docs_o3, founder_verdict)
    stop = ["13.5 gate: a difference (Q13)"] if gate_differences else []
    if pos["stop"]:
        stop.append("positive control")
    return {"what": "round 5 report (benchmark/ARTIFACT_PREREG.md s15), skeleton", "stop": stop,
            "gate": {"differences": list(gate_differences), "status": STOP if gate_differences else "identical"},
            "repos": blocks,
            "denominators": denominators(blocks),
            "language_from_resolution": {
                "rule": "s15 CLARIFICATION, LANGUAGE: a claim whose adapter-stage resolution cites a compiled file is "
                        "OUT OF DOMAIN 'compiled'; counted on its own row, not in stage A's 'compiled' (repository "
                        "class) and not in NOT REACHED", "label": LANGUAGE_LABEL, "row": ADAPTER_COMPILED,
                "claim_keys": sorted(moved)},
            "coverage": {**coverages(blocks), "queue_time": coverages(blocks, queue_time=True),
                         "note": "pooled over repositories as ANSWERS P1'/Q16 ask for the coverage of documented "
                                 "time-stepping claims; not a stage B rate. " + REPOS_VS_P1},
            "totals": {"all": totals(blocks), "excluding_pygimli": totals(blocks, exclude=(PYGIMLI,))},
            "predictions": {"P1'": p1_prime(blocks, spike_lines), "P2": p2(blocks),
                            "P3": p3(repos, rrs, names_o3_stepper), "P4": p4(blocks), "P5": p5(blocks)},
            "controls": {"positive": pos,
                         "negative": negative_controls(per_map, negative_ids or {}),
                         "cts_configurations": cts_control_configs(cts_controls or {})}}


def _vrow(x):
    return (f"{x['n']} scored: ACCEPTED {x['ACCEPTED']}, CANDIDATE {x['CANDIDATE']}, UNKNOWN {x['UNKNOWN']}, "
            f"INCONCLUSIVE {x['INCONCLUSIVE']}; map ACCEPTED {x['map_accepted']} (table-exact "
            f"{x['map_accepted_table_exact']}, old-state-exact {x['map_accepted_old_state_exact']}); classes "
            + ", ".join(f"{k} {v}" for k, v in x["classes"].items()) + f"; CANDIDATE rate {rate_md(x['candidate_rate'])}"
            + _dc_md(x["default_config"]))


def _dc_md(d):
    if not d["n"]:
        return f"; {V.DEFAULT_CONFIG} 0"
    return (f"; {V.DEFAULT_CONFIG} (counted apart) {d['n']}: agree {d['agree']}, '{V.DC_UNCHECKED}' {d['unchecked']} ("
            + ", ".join(f"{k} {n}" for k, n in d["unchecked_classes"].items())
            + f"), CANDIDATE after hand check ({V.HAND_CHECK_LABEL}) {d['hand_checked_candidate']}, "
              f"other {d['other']}")


def _n(x):
    return f"{x['n']} ({x['via_list']} order via closed list)"


def render_md(rep):
    L = ["# Round 5 report (skeleton)", "",
         "Docs-derived claims are not author-written claims (15.A7). A COMPUTED-WITHIN-BOUND order is written "
         "'within the rounding bound, not certified'; ACCEPTED counts are given table-exact first, old-state-exact second. "
         "Every count carries its 'order via closed list' part.", ""]
    if rep["stop"]:
        L += [f"**{STOP}**: " + "; ".join(rep["stop"]), ""]
    L += [f"13.5 gate: {rep['gate']['status']}", ""]
    dn = rep["denominators"]
    L += ["## Denominators (IN DOMAIN at queue time and after adapter-stage resolution)", "",
          f"- {DENOMINATOR_RULE}.", f"- {rep['language_from_resolution']['rule']}."]
    for name, x in (("all repositories", dn["all"]), ("excluding pyGIMLi", dn["excluding_pygimli"])):
        L.append(f"- {name}: IN DOMAIN at queue time {x['in_domain_queue_time']}, after adapter-stage resolution "
                 f"{x['in_domain_after_resolution']} ({x['reclassified_at_adapter_stage']} resolved to compiled at "
                 f"adapter stage); stage B population (order non-null) at queue time "
                 f"{x['stage_b_population_queue_time']}, after resolution {x['stage_b_population_after_resolution']}")
    for r, x in dn["per_repo"].items():
        L.append(f"  - {r}: IN DOMAIN at queue time {x['in_domain_queue_time']}, after adapter-stage resolution "
                 f"{x['in_domain_after_resolution']} ({x['reclassified_at_adapter_stage']} reclassified)")
    L.append("")
    c, cq = rep["coverage"], rep["coverage"]["queue_time"]

    def cov(k):
        return f"{rate_md(c[k])} (queue-time basis: {rate_md(cq[k])})"
    L += ["## Coverage of documented time-stepping claims (IN DOMAIN after adapter-stage resolution / claims)", "",
          f"- all 26 repositories (headline): {cov('all_26_headline')}",
          f"- the 19 in-scope repositories (second): {cov('in_scope_19_second')}",
          f"- excluding pyGIMLi: all {cov('all_excluding_pygimli')}; in-scope "
          f"{cov('in_scope_excluding_pygimli')}", f"- {c['note']}", ""]
    L += ["## Per repository", ""]
    for b in rep["repos"]:
        ag = rate_md(b["agreement"]) if b["agreement"] else "n/a (" + b["status"] + ")"
        ind = b["in_domain"]
        L += [f"### {b['repo']} ({b['class']}; {b['status']})", "",
              f"- agreement (raw values, before fill and R5-1): {ag}",
              f"- claims: {_n(b['claims'])}; single-writer claims {b['single_writer_claims']}",
              f"- IN DOMAIN at queue time (before adapter-stage resolution): {_n(ind['queue_time'])}; resolved to "
              f"compiled at adapter stage: {ind['reclassified_at_adapter_stage']}",
              f"- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): {_n(ind)}, share "
              f"{rate_md(ind['share_of_claims'])} (queue-time basis: {rate_md(ind['queue_time']['share_of_claims'])})",
              f"  - reached: {_n(ind['reached'])}; reach {rate_md(ind['reached_share'])} (queue-time basis: "
              f"{rate_md(ind['queue_time']['reached_share'])})",
              f"  - NOT REACHED: {_n(ind['not_reached'])}; causes {ind['not_reached_causes']}",
              "  - population candidates inside excluded directories: " + (
                  f"{b['excluded_dir_candidates']['outside']} of {b['excluded_dir_candidates']['in_scope']}"
                  if b["excluded_dir_candidates"] else "n/a"),
              f"- OUT OF DOMAIN: {_n(b['out_of_domain'])}"]
        for code, x in b["out_of_domain"]["by_reason"].items():
            extra = (f"; of which '{RS.METHOD_CLASS_DISAGREE}' {x['method_class_disagreement']}"
                     if x["method_class_disagreement"] else "")
            L.append(f"  - {code}: {_n(x)}{extra}")
        L += [f"- Q17 (non-null function in a probed language): {rate_md(b['q17'])}",
              f"- stage B population: {_n(b['stage_b_population'])} (at queue time "
              f"{_n(b['stage_b_population_queue_time'])})",
              f"- verdicts, docs-stated order: {_vrow(b['verdicts'][RS.ORDER_STATED])}",
              f"- verdicts, {RS.ORDER_VIA_LIST}: {_vrow(b['verdicts'][RS.ORDER_VIA_LIST])}"]
        for r in b["rows"]:
            L += [f"  - {r['key']} [{r['order_source']}; {r['provenance']}] " + r["lines"][0]] + \
                 [f"    {x}" for x in r["lines"][1:]]
        L.append("")
    t = rep["totals"]
    L += ["## Totals (counts only; not a headline)", "", f"- all: {t['all']}", f"- excluding pyGIMLi: "
          f"{t['excluding_pygimli']}", ""]
    p = rep["predictions"]
    p1 = p["P1'"]
    L += ["## Predictions", "", f"- P1': {p1['status']} ({REPOS_VS_P1})"]
    for r in p1["per_repo"]:
        L.append(f"  - {r['repo']} ({r['class']}): IN DOMAIN {r['in_domain']} -> {r['status']}")
    L += [f"- P2: {p['P2']}", f"- P3: {p['P3']}", f"- P4: {p['P4']}", f"- P5: {p['P5']['status']} "
          f"({rate_md(p['P5']['below_0_8'])} of repositories with an agreement figure below 0.8)", ""]
    ctl = rep["controls"]
    L += ["## Controls", "", "- positive (pyGIMLi order=3): " + ctl["positive"].get("docs_status", "reached")]
    for r in ctl["positive"]["docs"]:
        L.append(f"  - {r['scheme']} ({r['time_dependence']}, order {r['order']}): {r['status']}")
    if ctl["positive"].get("founder_status"):
        L.append(f"  - {ctl['positive']['founder_status']}")
    for r in ctl["negative"]:
        L.append(f"- negative {r['control']}: {r['status']}")
    for r in ctl["cts_configurations"]:
        L.append(f"- ClimaTimeSteppers {r['config']} (expected ACCEPTED): {r['status']}")
    return "\n".join(L) + "\n"
