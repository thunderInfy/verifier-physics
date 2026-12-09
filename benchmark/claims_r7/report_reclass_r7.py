"""Round 7 report plumbing for the two classifications of PREREG_R7.md (2026-12-08 entry).

`build` takes
  * the preregistered population: the 23 in-domain claim ids of benchmark/claims_r6/REACH_BASELINE.json;
  * the UNDER-SPECIFIED decisions: {claim id: link_chain_r7.under_specified(record)} (link_chain_r7.classify_all);
  * the no-injectable-RHS rows: rhs_r7.decide(...) (one row per claim, with both call paths or the reason kept);
and returns both denominators, the moved claims by key, and the two separate lines. `render_md` prints them.

What the report always contains (entry: status paragraph, items 1, 2(b), 3):
  * the preregistered denominator (23) and the one after the entry, with every moved claim listed by key;
  * a separate UNDER-SPECIFIED line (count, keys, why) and a separate no-injectable-RHS line (count, keys, both call
    paths per key), with LIMITATION and SAME_OPERATOR printed next to the latter, verbatim, whatever the count, and on
    the line after it the rule it was decided under (the tightened-rule commit by subject, rhs_r7.py by sha256,
    flagged when the file is no longer the one the committed outputs were decided with: `rhs_rule_provenance`);
  * next to the UNDER-SPECIFIED line, when the link-chain record was built (2026-12-08, after the expected answer was
    known; the commit by subject, the record by sha256) and whether the record agrees with the hand check of
    benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md section 4.3 on the three Trixi.jl claims, computed from the record
    (`link_chain_provenance`), not asserted;
  * the claims item 2 considered but kept NOT REACHED, with the reason;
  * in the first paragraph, a note when the moved set is not exactly EXPECTED (item 3), listing the difference;
  * when `count_chain` has been added (make_reclass_r7 does), one table of every count of round 7: the round 5
    population split into the 23 and the 13 adapter-stage reclassifications, 23 -> 15 with the status of each of the
    15, 13 -> 12 (moose#20, post hoc) with the scope of each of the 12; every subtraction with the PREREG_R7.md entry
    that licenses it, read from the file. It raises (ChainError) when the records disagree or the rows do not add up.
No claim is moved here: the moved set is exactly what the two rules returned.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASELINE = os.path.join(ROOT, "benchmark", "claims_r6", "REACH_BASELINE.json")
LINK_CHAIN = os.path.join(HERE, "LINK_CHAIN_R7.json")

UNDER_SPECIFIED = "UNDER-SPECIFIED"
MOVED_RHS = "OUT OF DOMAIN: no injectable right-hand side"
LIMITATION = ("two blind sessions of the same model; errors may be correlated; agreement is weaker than independent "
              "review")
SAME_OPERATOR = "same operator means same file, same function name and overlapping line span"
# The link-chain record as it was built: on 2026-12-08, after the expected answer (PREREG_R7.md item 3) was known.
LINK_CHAIN_BUILT = "2026-12-08"
LINK_CHAIN_SUBJECT = "R7 UNDER-SPECIFIED rule (PREREG_R7.md item 1), decided from the link-chain record only"
LINK_CHAIN_SHA256 = "ec340b21ec1578d76b10a6665caf09d2b59a69d2458495c0cbbfb9a3878eb6c2"
# The hand check of DESIGN_FAMILY_CLAIMS.md section 4.3: claim -> UNDER-SPECIFIED or not.
HAND_CHECK_4_3 = {"trixi-framework/Trixi.jl#0": False, "trixi-framework/Trixi.jl#1": False,
                  "trixi-framework/Trixi.jl#2": True}
EXPECTED = frozenset(["trixi-framework/Trixi.jl#2"] + [f"mberto79/XCALibre.jl#{i}" for i in range(3, 10)])
# The rule the no-injectable-RHS line was decided under: the tightened same-operator rule, by commit subject, and
# rhs_r7.py by sha256 as it was when the committed writer outputs were decided (REPORT_RECLASS_R7.md).
RHS_RULE = os.path.join(HERE, "rhs_r7.py")
RHS_RULE_SUBJECT = ("R7 same stage operator tightened: two writers' stage operators agree only if they are in the same "
                    "input file AND have equal non-empty function names AND overlapping line spans")
RHS_RULE_SHA256 = "533babd5da8d4d78c74391265352e40ac74d452ee3245c5bae260a7517c56cda"
# Printed next to the no-injectable-RHS count, after LIMITATION and SAME_OPERATOR.
STATED_IN_ADVANCE = ("the expected set was stated in advance (PREREG_R7.md item 3); the two writers per method are "
                     "blind, not independent")

# Count chain (`count_chain`): the records it reads, and the PREREG_R7.md entries, found by the start of their title
# (the heading after the date); the date, heading and item text are read from the file, not typed here.
PREREG = os.path.join(HERE, "PREREG_R7.md")
R6_M3 = os.path.join(ROOT, "benchmark", "claims_r6", "REPORT_R6_M3.json")
SCOPE_COMPILED = os.path.join(HERE, "SCOPE_COMPILED_R7.md")
ENTRY_CLASSIFICATIONS = "Round 7: two classifications applied before queueing"
ENTRY_COMPILED = "Round 7: two evidence grades for compiled code"
ENTRY_G1 = "Round 7, G1: the Trixi.jl PERK member channel"
MOOSE20 = "idaholab/moose#20"


def baseline_ids(path: str = BASELINE) -> list[str]:
    with open(path) as fh:
        return [c["claim"] for c in json.load(fh)["claims"]]


def link_chain_provenance(path: str = LINK_CHAIN) -> dict:
    """The record's sha256 (and whether it is the one built on LINK_CHAIN_BUILT) and, per Trixi.jl claim of
    HAND_CHECK_4_3, what link_chain_r7.under_specified gives on the record against the hand check."""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import link_chain_r7
    with open(path, "rb") as fh:
        raw = fh.read()
    got = link_chain_r7.classify_all(json.loads(raw))
    per = {c: {"hand": hand, "record": c in got and got[c]["class"] == UNDER_SPECIFIED, "in_record": c in got}
           for c, hand in HAND_CHECK_4_3.items()}
    sha = hashlib.sha256(raw).hexdigest()
    return {"sha256": sha, "as_built": sha == LINK_CHAIN_SHA256, "built": LINK_CHAIN_BUILT,
            "subject": LINK_CHAIN_SUBJECT, "hand_check": per,
            "agrees": all(v["in_record"] and v["hand"] == v["record"] for v in per.values())}


def rhs_rule_provenance(path: str = RHS_RULE) -> dict:
    """sha256 of rhs_r7.py now, and whether it is the file the committed outputs were decided with."""
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    return {"subject": RHS_RULE_SUBJECT, "sha256": sha, "as_decided": sha == RHS_RULE_SHA256}


_US_HEAD, _US_TAIL = "open range (", "), no docs-named member, no reachable example names the data"


def why_once(why: str) -> str:
    """link_chain_r7.under_specified's why with each cited 'file:line 'match'' named once. The link-chain record
    keeps the claim quote and the cited line as two open-range entries (they differ in 'where' and 'text'), and the
    why lists both, so a claim whose quote is its cited line (Trixi.jl #2) printed the same citation twice. The rule
    and the record are unchanged (link_chain_r7.py is pinned by the record's builder_sha256); only the printed why
    drops repeats. A why of any other form is returned as is."""
    if not (why.startswith(_US_HEAD) and why.endswith(_US_TAIL)):
        return why
    cited = why[len(_US_HEAD):-len(_US_TAIL)].split("; ")
    return _US_HEAD + "; ".join(dict.fromkeys(cited)) + _US_TAIL


def _order(ids, pre):
    return sorted(ids, key=lambda c: (pre.index(c) if c in pre else len(pre), c))


def build(pre: list[str], under_specified: dict, rhs_rows: list[dict], expected=EXPECTED,
          link_chain_path: str = LINK_CHAIN, rhs_rule_path: str = RHS_RULE) -> dict:
    us = _order([c for c, d in under_specified.items() if d.get("class") == UNDER_SPECIFIED and c in pre], pre)
    rhs = [r for r in rhs_rows if r["decision"] == MOVED_RHS and r["claim"] in pre]
    kept = [r for r in rhs_rows if r["decision"] != MOVED_RHS and r["claim"] in pre]
    outside = sorted({c for c, d in under_specified.items() if d.get("class") == UNDER_SPECIFIED and c not in pre}
                     | {r["claim"] for r in rhs_rows if r["claim"] not in pre})
    moved = _order(set(us) | {r["claim"] for r in rhs}, pre)
    diff = None
    if set(moved) != set(expected):
        diff = {"moved_not_expected": _order(set(moved) - set(expected), pre),
                "expected_not_moved": _order(set(expected) - set(moved), pre)}
    return {
        "denominators": {"preregistered": len(pre), "after_entry": len(pre) - len(moved)},
        "moved": moved,
        "under_specified": {"count": len(us), "claims": [{"claim": c, "why": why_once(under_specified[c]["why"])}
                                                                 for c in us]},
        "link_chain": link_chain_provenance(link_chain_path),
        "no_injectable_rhs": {"count": len(rhs), "limitation": LIMITATION, "same_operator": SAME_OPERATOR,
                              "stated_in_advance": STATED_IN_ADVANCE, "rule":rhs_rule_provenance(rhs_rule_path),
                              "claims": [{"claim": r["claim"], "method": r["method"], "call_paths": r["call_paths"]}
                                         for r in sorted(rhs, key=lambda r: pre.index(r["claim"]))]},
        "kept_not_reached": [{"claim": r["claim"], "method": r["method"], "reason": r["reason_kept"]}
                             for r in sorted(kept, key=lambda r: pre.index(r["claim"]))],
        "ignored_not_in_population": outside,
        "expected": sorted(expected),
        "differs_from_expected": diff,
    }


class ChainError(ValueError):
    """The records, the PREREG_R7.md entries and the report do not give one consistent count chain."""


def _need(ok, why):
    if not ok:
        raise ChainError(why)


def prereg_entries(path: str = PREREG) -> list[dict]:
    """Each '## <date> <title>' entry of PREREG_R7.md: date, title, the heading line, the text before its first
    numbered item ('status') and its numbered items {"1": text, ...}, each with its wrapped lines joined."""
    entries, cur, item = [], None, None
    with open(path) as fh:
        for line in fh.read().splitlines():
            if line.startswith("## "):
                date, _, title = line[3:].partition(" ")
                cur, item = {"date": date, "title": title, "heading": line, "status": "", "items": {}}, None
                entries.append(cur)
                continue
            if cur is None or not line.strip():
                continue
            m = re.match(r"(\d+)\. (.*)", line)
            if m:
                item = m.group(1)
                cur["items"][item] = m.group(2)
            elif line.startswith(" ") and item is not None:
                cur["items"][item] += " " + line.strip()
            elif not cur["items"]:
                cur["status"] = (cur["status"] + " " + line.strip()).strip()
            else:
                item = None          # an unindented line after the items (e.g. "Basis: ...") ends the last item
    return entries


def prereg_entry(prefix: str, path: str = PREREG) -> dict:
    got = [e for e in prereg_entries(path) if e["title"].startswith(prefix)]
    _need(len(got) == 1, f"PREREG_R7.md: {len(got)} entries whose title starts {prefix!r} (need exactly 1)")
    return got[0]


def _licence(entry: dict, item: str, must_say: list[str]) -> str:
    """'<date> "<title>", item <n>' for an arrow, after checking that the item exists and says each of must_say."""
    text = entry["items"].get(item)
    _need(text is not None, f"PREREG_R7.md {entry['heading']!r} has no item {item}")
    for s in must_say:
        _need(s in text, f"PREREG_R7.md {entry['heading']!r} item {item} does not say {s!r}")
    return f"PREREG_R7.md {entry['date']} \"{entry['title']}\", item {item}"


def _keys(ids) -> str:
    """'repo #a, #b; repo2 #c' in the given order, repositories in order of first appearance."""
    by = {}
    for c in ids:
        repo, _, n = c.rpartition("#")
        by.setdefault(repo, []).append("#" + n)
    return "; ".join(f"{r} {', '.join(ns)}" for r, ns in by.items()) or "none"


def _scope_section0(path: str = SCOPE_COMPILED) -> list[str]:
    """The claim column of SCOPE_COMPILED_R7.md section 0 ('anuga_core#3', 'moose#20', ...)."""
    with open(path) as fh:
        text = fh.read()
    sec = text.split("## 0.", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"^\| ([A-Za-z_.]+#\d+) \|", sec, flags=re.M)


def count_chain(rep: dict, baseline_path: str = BASELINE, r6_path: str = R6_M3, prereg_path: str = PREREG,
                scope_path: str = SCOPE_COMPILED) -> dict:
    """The count chain of round 7, from the records: the round 5 population, its split into the 23 in-domain claims
    and the 13 adapter-stage reclassifications; 23 -> 15 with the status of each of the 15; 13 -> 12 with the scope of
    each of the 12. Every subtraction carries the PREREG_R7.md entry (date, title, item) that licenses it, read from
    the file. Rows: label, count, source, licensed_by (None for a row that is not a subtraction), post_hoc.
    Raises ChainError if the records disagree with each other or with `rep`, or if the rows do not add up."""
    with open(baseline_path) as fh:
        base = json.load(fh)
    with open(r6_path) as fh:
        r6 = json.load(fh)
    pre = [c["claim"] for c in base["claims"]]
    recl = {c["claim"]: c for c in base["reclassified_claims"]}
    cross = base["report_crosscheck"]
    queue = cross["replay"]["in_domain_queue_time"]
    other = queue - len(pre) - len(recl)
    _need(cross["agree"] and cross["replay"] == cross["report"],
          "REACH_BASELINE.json: the replay disagrees with REPORT_R5_STAGE_B.json")
    _need(cross["replay"]["in_domain"] == len(pre) and cross["replay"]["reclassified_at_adapter_stage"] == len(recl),
          "REACH_BASELINE.json: report_crosscheck counts differ from its claim lists")
    _need(not set(pre) & set(recl), "a claim is both in domain and reclassified")
    _need(other == 0, f"{other} round 5 claims are neither in domain nor reclassified")
    _need(rep["denominators"]["preregistered"] == len(pre), "the report's preregistered denominator is not the record's")
    short = {f"{c.split('/', 1)[1]}" for c in recl}
    _need(set(_scope_section0(scope_path)) == short and len(_scope_section0(scope_path)) == len(recl),
          "SCOPE_COMPILED_R7.md section 0 does not list the same claims as REACH_BASELINE.json reclassified_claims")

    e1 = prereg_entry(ENTRY_CLASSIFICATIONS, prereg_path)
    e2 = prereg_entry(ENTRY_COMPILED, prereg_path)
    g1 = prereg_entry(ENTRY_G1, prereg_path)

    # 23 -> 15
    us = [c["claim"] for c in rep["under_specified"]["claims"]]
    rhs = [c["claim"] for c in rep["no_injectable_rhs"]["claims"]]
    after = [c for c in pre if c not in set(us) | set(rhs)]
    _need(not set(us) & set(rhs), "a claim is both UNDER-SPECIFIED and without an injectable right-hand side")
    _need(set(us) | set(rhs) <= set(pre) and set(rep["moved"]) == set(us) | set(rhs),
          "the moved claims are not the UNDER-SPECIFIED and no-injectable-RHS claims of the 23")
    _need(len(after) == rep["denominators"]["after_entry"], "the report's denominator after the entry is not 23 - moved")
    lic1 = _licence(e1, "3", [f"The denominator moves from {len(pre)} to {len(after)}"])
    post1 = "a rule made after seeing outcomes" in e1["status"]
    # the 15 by status
    r6_reached = {c["claim"] for c in r6["claims"] if c["reached"]}
    _need({c["claim"] for c in r6["claims"]} == set(pre), "REPORT_R6_M3.json is not on the 23 claims")
    precheck = {c["claim"] for c in base["claims"] if c["precheck"]["removed"]}
    m = re.search(r"\(claims (\S+) ((?:#\d+(?:, | and )?)+)\)", g1["title"])
    _need(m is not None, "the G1 entry's heading names no claims")
    pending = {f"{m.group(1)}{n}" for n in re.findall(r"#\d+", m.group(2))}
    lsrk = [c for c in after if c in r6_reached and c in set(r6["m3p_b"]["not_probe_ran"])]
    status = [("reached in round 6", [c for c in after if c in r6_reached],
               "benchmark/claims_r6/REPORT_R6_M3.json claims, reached = true (run_r5.outcome_of); of these, M3p (b) "
               f"counts {len(lsrk)} as not probe-ran (LSRK wrapper convention: {_keys(lsrk)})"),
              ("removed by the compiled pre-check, still counted", [c for c in after if c in precheck],
               "benchmark/claims_r6/REACH_BASELINE.json claims, precheck.removed = true"),
              ("pending G1 (NOT REACHED in round 6)", [c for c in after if c in pending],
               f"PREREG_R7.md heading \"{g1['heading']}\"")]
    seen = [c for _, ids, _ in status for c in ids]
    _need(len(seen) == len(set(seen)), "a claim of the 15 has two statuses")
    _need(set(seen) == set(after), "claims of the 15 with no status: " + ", ".join(c for c in after if c not in seen))
    _need(not (r6_reached & (set(us) | set(rhs))), "a moved claim was reached in round 6")

    # 13 -> 12
    t2 = e2["items"].get("3", "")
    _need(MOOSE20 in recl and MOOSE20 not in pre, f"{MOOSE20} is not one of the reclassifications outside the 23")
    _need(recl[MOOSE20]["scheme"] is None, f"{MOOSE20}: the record names a scheme")
    m20 = re.search(r"moose #(\d+) states no scheme or order: OUT OF DOMAIN \(nothing to check\)", t2)
    _need(m20 is not None and f"idaholab/moose#{m20.group(1)}" == MOOSE20,
          f"the compiled-grades entry item 3 does not label {MOOSE20} OUT OF DOMAIN (nothing to check)")
    lic2 = _licence(e2, "3", ["post-hoc label", "reported by key and under both denominators"])
    post2 = "post-hoc label" in t2
    rest = [c for c in recl if c != MOOSE20]
    ma = re.search(r"anuga generic RK2/RK3 \(([^)]*)\) by COMPUTED-TRANSCRIBED", t2)
    mm = re.search(r"moose \((\d+) keys, (\d+) claims\) parked", t2)
    _need(ma is not None and mm is not None and "anuga DE1/DE2 stay NOT REACHED (compiled)" in t2,
          "the compiled-grades entry item 3 does not state the three scope decisions")
    anuga = [f"GeoscienceAustralia/anuga_core{n}" for n in re.findall(r"#\d+", ma.group(1))]
    moose = [c for c in recl if c.startswith("idaholab/moose#")]
    _need(len(moose) == int(mm.group(2)) and len({recl[c]["r5_key"] for c in moose}) == int(mm.group(1)),
          "the moose claims of the 13 are not the entry's keys and claims")
    de = [c for c in rest if recl[c]["function"] in ("DE1", "DE2")]
    scope = [("in scope for COMPUTED-TRANSCRIBED, after G1 (anuga generic RK2/RK3)", [c for c in rest if c in anuga],
              "PREREG_R7.md compiled-grades entry item 3 (claim numbers)"),
             (f"parked (moose: the entry's {mm.group(2)} claims on {mm.group(1)} keys, less {MOOSE20})",
              [c for c in rest if c in moose],
              "benchmark/claims_r6/REACH_BASELINE.json reclassified_claims; PREREG_R7.md compiled-grades entry item 3"),
             ("NOT REACHED (compiled) (anuga DE1/DE2)", de,
              "benchmark/claims_r6/REACH_BASELINE.json reclassified_claims, function DE1 or DE2")]
    _need(len(anuga) == len(scope[0][1]), "an anuga claim of the entry is not among the 13")
    seen = [c for _, ids, _ in scope for c in ids]
    _need(len(seen) == len(set(seen)) and set(seen) == set(rest),
          "the 12 do not split into the three scope decisions of the compiled-grades entry")

    B = "benchmark/claims_r6/REACH_BASELINE.json"
    row = lambda label, ids_or_n, source, lic=None, post=False: {  # noqa: E731
        "label": label, "count": ids_or_n if isinstance(ids_or_n, int) else len(ids_or_n), "source": source,
        "licensed_by": lic, "post_hoc": bool(post)}
    rows = [
        row("round 5 claims IN DOMAIN at queue time", queue,
            f"{B} report_crosscheck (agrees with benchmark/claims_r5/REPORT_R5_STAGE_B.json)"),
        row("of these: in domain after adapter-stage resolution (the preregistered population)", pre, f"{B} claims"),
        row("of these: round 5 adapter-stage reclassifications, OUT OF DOMAIN 'compiled' (not among the "
            f"{len(pre)})", list(recl),
            f"{B} reclassified_claims; benchmark/claims_r7/SCOPE_COMPILED_R7.md section 0"),
        row("of these: anything else", other, f"{B}: in_domain_queue_time - claims - reclassified_claims"),
        row("preregistered denominator", pre, f"{B} claims"),
        row(f"minus UNDER-SPECIFIED ({_keys(us)})", us,
            "benchmark/claims_r7/LINK_CHAIN_R7.json, classified by link_chain_r7", lic1, post1),
        row(f"minus OUT OF DOMAIN: no injectable right-hand side ({_keys(rhs)})", rhs,
            "benchmark/claims_r7/writer_rhs/out, decided by rhs_r7.decide", lic1, post1),
        row("denominator after the entry", after, f"{B} claims less the two rows above"),
    ] + [row(f"of the {len(after)}: {lab} ({_keys(ids)})", ids, src) for lab, ids, src in status] + [
        row(f"round 5 adapter-stage reclassifications (not among the {len(pre)})", list(recl),
            f"{B} reclassified_claims"),
        row(f"minus {MOOSE20}: OUT OF DOMAIN (nothing to check; no scheme or order stated)", [MOOSE20],
            f"{B} reclassified_claims (scheme null); PREREG_R7.md compiled-grades entry item 3", lic2, post2),
        row("reclassifications after the entry", rest, f"{B} reclassified_claims less {MOOSE20}"),
    ] + [row(f"of the {len(rest)}: {lab} ({_keys(ids)})", ids, src) for lab, ids, src in scope]
    # Row indices: 0 = 1 + 2 + 3; 4 - 5 - 6 = 7 = 8 + 9 + 10; 11 - 12 = 13 = 14 + 15 + 16; 2 = 11; 1 = 4.
    checks = [{"whole": 0, "parts": [1, 2, 3]}, {"start": 4, "minus": [5, 6], "equals": 7},
              {"whole": 7, "parts": [8, 9, 10]}, {"start": 11, "minus": [12], "equals": 13},
              {"whole": 13, "parts": [14, 15, 16]}, {"whole": 1, "parts": [4]}, {"whole": 2, "parts": [11]}]
    _need(chain_adds_up(rows, checks), "the count chain does not add up")
    return {"rows": rows, "checks": checks,
            "moose20_line": f"moose#20 is not one of the {len(pre)}; it changes the {len(recl)}, not the {len(pre)}."}


def chain_adds_up(rows: list[dict], checks: list[dict]) -> bool:
    n = [r["count"] for r in rows]
    for c in checks:
        if "parts" in c and n[c["whole"]] != sum(n[i] for i in c["parts"]):
            return False
        if "minus" in c and n[c["start"]] - sum(n[i] for i in c["minus"]) != n[c["equals"]]:
            return False
    return True


def _chain_md(ch: dict) -> list[str]:
    out = ["## Count chain", "",
           "Every count of round 7 with its source. A row with a licence is a subtraction; the licence is the "
           "PREREG_R7.md entry (date, title, item) that makes it.", "",
           "| # | count | label | source | licensed by | post hoc |", "|---|---|---|---|---|---|"]
    for i, r in enumerate(ch["rows"]):
        out.append(f"| {i} | {r['count']} | {r['label']} | {r['source']} | {r['licensed_by'] or '-'} | "
                   f"{'post hoc' if r['post_hoc'] else '-'} |")
    sums = []
    for c in ch["checks"]:
        if "parts" in c:
            sums.append(f"row {c['whole']} = " + " + ".join(f"row {i}" for i in c["parts"]))
        else:
            sums.append(f"row {c['start']} - " + " - ".join(f"row {i}" for i in c["minus"]) + f" = row {c['equals']}")
    return out + ["", ch["moose20_line"], "", "Checked (the report is not written if any fails): " + "; ".join(sums)
                  + ".", ""]


def _loc(x):
    if not x:
        return "none"
    s = f"{x.get('path')}:{x.get('line')}"
    if x.get("line_end") not in (None, x.get("line")):
        s += f"-{x['line_end']}"
    return s + (f" ({x['function']})" if x.get("function") else "")


def _paths(cp):
    out = []
    for s in sorted(cp):
        c = cp[s] or {}
        out.append(f"session {s}: step {_loc(c.get('step'))}, stage operator {_loc(c.get('stage_operator'))}")
    return "; ".join(out)


def _short(c):
    return "#" + c.split("#")[-1]


def _link_chain_line(lc: dict) -> str:
    s = (f"The link-chain record benchmark/claims_r7/LINK_CHAIN_R7.json was built on {lc['built']}, after the expected "
         f"answer was known, by the commit whose subject starts \"{lc['subject']}\"; record sha256 {lc['sha256']}")
    s += "." if lc["as_built"] else f", which is NOT the record as built (sha256 {LINK_CHAIN_SHA256})."
    hc = lc["hand_check"]
    no = [_short(c) for c, v in hc.items() if not v["hand"]]
    yes = [_short(c) for c, v in hc.items() if v["hand"]]
    hand = f"{' and '.join(no)} not UNDER-SPECIFIED, {' and '.join(yes)} UNDER-SPECIFIED"
    if lc["agrees"]:
        return (s + " It agrees with the hand check in benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md section 4.3 on all "
                f"three Trixi.jl claims ({hand}).")
    bad = [f"{_short(c)}: record {'UNDER-SPECIFIED' if v['record'] else 'not UNDER-SPECIFIED'}"
           + ("" if v["in_record"] else " (not in the record)") for c, v in hc.items()
           if not v["in_record"] or v["hand"] != v["record"]]
    return (s + " It DISAGREES with the hand check in benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md section 4.3 "
            f"({hand}) on: " + "; ".join(bad) + ".")


def _rhs_rule_line(rule: dict) -> str:
    s = (f"Decided under the rule of the commit whose subject starts \"{rule['subject']}\"; "
         f"benchmark/claims_r7/rhs_r7.py sha256 {rule['sha256']}")
    return s + ("." if rule["as_decided"] else
                f", which is NOT the rhs_r7.py the committed outputs were decided with (sha256 {RHS_RULE_SHA256}).")


def render_md(rep: dict) -> str:
    d = rep["denominators"]
    lines = ["# Round 7: classifications of PREREG_R7.md (UNDER-SPECIFIED; no injectable right-hand side)", ""]
    if rep["differs_from_expected"]:
        x = rep["differs_from_expected"]
        lines += ["**The moved set differs from the set expected in PREREG_R7.md item 3** ("
                  + ", ".join(rep["expected"]) + "). Moved but not expected: "
                  + (", ".join(x["moved_not_expected"]) or "none") + ". Expected but not moved: "
                  + (", ".join(x["expected_not_moved"]) or "none")
                  + f". The result is reported as it falls: {len(rep['moved'])} claims moved, no claim was moved "
                    "by hand.", ""]
    else:
        lines += ["The moved set equals the set expected in PREREG_R7.md item 3.", ""]
    lines += [f"Denominators: preregistered {d['preregistered']} (the in-domain claims of REACH_BASELINE.json); "
              f"after the 2026-12-08 entry {d['after_entry']}. This entry is a rule made after seeing outcomes.", "",
              "Moved claims: " + (", ".join(rep["moved"]) or "none") + ".", ""]
    u = rep["under_specified"]
    lines += [f"UNDER-SPECIFIED: {u['count']}" + (": " + "; ".join(f"{c['claim']} ({c['why']})" for c in u["claims"])
                                                   if u["claims"] else "") + ".", _link_chain_line(rep["link_chain"]),
              ""]
    r = rep["no_injectable_rhs"]
    lines += [f"OUT OF DOMAIN, no injectable right-hand side: {r['count']} ({r['limitation']}; {r['same_operator']}; "
              f"{r['stated_in_advance']})"
              + (": " + "; ".join(f"{c['claim']} [{c['method']}]: {_paths(c['call_paths'])}" for c in r["claims"])
                 if r["claims"] else "") + ".", _rhs_rule_line(r["rule"]), ""]
    if rep["kept_not_reached"]:
        lines += ["Considered under item 2 and kept NOT REACHED:", ""]
        lines += [f"- {k['claim']} [{k['method']}]: {k['reason']}" for k in rep["kept_not_reached"]]
        lines += [""]
    if rep["ignored_not_in_population"]:
        lines += ["Not in the preregistered population, ignored: " + ", ".join(rep["ignored_not_in_population"]) + ".",
                  ""]
    if "count_chain" in rep:
        lines += _chain_md(rep["count_chain"])
    return "\n".join(lines)
