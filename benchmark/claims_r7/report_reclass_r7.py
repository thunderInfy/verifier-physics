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
  * in the first paragraph, a note when the moved set is not exactly EXPECTED (item 3), listing the difference.
No claim is moved here: the moved set is exactly what the two rules returned.
"""
from __future__ import annotations

import hashlib
import json
import os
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
        "under_specified": {"count": len(us), "claims": [{"claim": c, "why": under_specified[c]["why"]} for c in us]},
        "link_chain": link_chain_provenance(link_chain_path),
        "no_injectable_rhs": {"count": len(rhs), "limitation": LIMITATION, "same_operator": SAME_OPERATOR,
                              "rule": rhs_rule_provenance(rhs_rule_path),
                              "claims": [{"claim": r["claim"], "method": r["method"], "call_paths": r["call_paths"]}
                                         for r in sorted(rhs, key=lambda r: pre.index(r["claim"]))]},
        "kept_not_reached": [{"claim": r["claim"], "method": r["method"], "reason": r["reason_kept"]}
                             for r in sorted(kept, key=lambda r: pre.index(r["claim"]))],
        "ignored_not_in_population": outside,
        "expected": sorted(expected),
        "differs_from_expected": diff,
    }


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
    lines += [f"OUT OF DOMAIN, no injectable right-hand side: {r['count']} ({r['limitation']}; {r['same_operator']})"
              + (": " + "; ".join(f"{c['claim']} [{c['method']}]: {_paths(c['call_paths'])}" for c in r["claims"])
                 if r["claims"] else "") + ".", _rhs_rule_line(r["rule"]), ""]
    if rep["kept_not_reached"]:
        lines += ["Considered under item 2 and kept NOT REACHED:", ""]
        lines += [f"- {k['claim']} [{k['method']}]: {k['reason']}" for k in rep["kept_not_reached"]]
        lines += [""]
    if rep["ignored_not_in_population"]:
        lines += ["Not in the preregistered population, ignored: " + ", ".join(rep["ignored_not_in_population"]) + ".",
                  ""]
    return "\n".join(lines)
