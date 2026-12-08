"""Round 7 report plumbing for the two classifications of PREREG_R7.md (2026-12-08 entry).

`build` takes
  * the preregistered population: the 23 in-domain claim ids of benchmark/claims_r6/REACH_BASELINE.json;
  * the UNDER-SPECIFIED decisions: {claim id: link_chain_r7.under_specified(record)} (link_chain_r7.classify_all);
  * the no-injectable-RHS rows: rhs_r7.decide(...) (one row per claim, with both call paths or the reason kept);
and returns both denominators, the moved claims by key, and the two separate lines. `render_md` prints them.

What the report always contains (entry: status paragraph, items 1, 2(b), 3):
  * the preregistered denominator (23) and the one after the entry, with every moved claim listed by key;
  * a separate UNDER-SPECIFIED line (count, keys, why) and a separate no-injectable-RHS line (count, keys, both call
    paths per key), with LIMITATION printed next to the latter, verbatim, whatever the count;
  * the claims item 2 considered but kept NOT REACHED, with the reason;
  * in the first paragraph, a note when the moved set is not exactly EXPECTED (item 3), listing the difference.
No claim is moved here: the moved set is exactly what the two rules returned.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASELINE = os.path.join(ROOT, "benchmark", "claims_r6", "REACH_BASELINE.json")

UNDER_SPECIFIED = "UNDER-SPECIFIED"
MOVED_RHS = "OUT OF DOMAIN: no injectable right-hand side"
LIMITATION = ("two blind sessions of the same model; errors may be correlated; agreement is weaker than independent "
              "review")
EXPECTED = frozenset(["trixi-framework/Trixi.jl#2"] + [f"mberto79/XCALibre.jl#{i}" for i in range(3, 10)])


def baseline_ids(path: str = BASELINE) -> list[str]:
    with open(path) as fh:
        return [c["claim"] for c in json.load(fh)["claims"]]


def _order(ids, pre):
    return sorted(ids, key=lambda c: (pre.index(c) if c in pre else len(pre), c))


def build(pre: list[str], under_specified: dict, rhs_rows: list[dict], expected=EXPECTED) -> dict:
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
        "no_injectable_rhs": {"count": len(rhs), "limitation": LIMITATION,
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
                                                   if u["claims"] else "") + ".", ""]
    r = rep["no_injectable_rhs"]
    lines += [f"OUT OF DOMAIN, no injectable right-hand side: {r['count']} ({r['limitation']})"
              + (": " + "; ".join(f"{c['claim']} [{c['method']}]: {_paths(c['call_paths'])}" for c in r["claims"])
                 if r["claims"] else "") + ".", ""]
    if rep["kept_not_reached"]:
        lines += ["Considered under item 2 and kept NOT REACHED:", ""]
        lines += [f"- {k['claim']} [{k['method']}]: {k['reason']}" for k in rep["kept_not_reached"]]
        lines += [""]
    if rep["ignored_not_in_population"]:
        lines += ["Not in the preregistered population, ignored: " + ", ".join(rep["ignored_not_in_population"]) + ".",
                  ""]
    return "\n".join(lines)
