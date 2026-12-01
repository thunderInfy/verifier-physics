"""results_full.json and RESULTS_FULL.md from the working files of full.py and power.py (`full.py --render`).
Never edit the two outputs by hand."""

from __future__ import annotations

import json
import re
import statistics
import subprocess
from collections import Counter

from physverify.claimkinds import KINDS  # read only: the number of claim kinds of the scheme layer

import full as F
import gen as G
import run as R

# changes to the encoding during the run (PREREG.md, "No retuning": an encoding ERROR only), with what they touched
CHANGES = [
    "2026-12-01, during the run, an encoding ERROR: the Harten sentence of `tvd_under_cfl` writes D = u0 - um1 but "
    "quantified only the stencil names the update reads, so for an update that does not read u_{i-1} (the upwind "
    "flux on the wrong side, `a*uR` with a > 0, and its spellings) um1 was a free name; ENCODING.md's sentence "
    "quantifies it. Found when case g224 stopped the run (the exact well-formedness rule raised KeyError 'um1'); "
    "no solver had been asked about such a sentence, and none of the 224 rows written before it changes (their "
    "stored sentences are equal to the corrected encoder's). Old: `for all nu, lam, w, u0, up1: ...` (um1 free); "
    "new: `for all nu, lam, w, um1, u0, up1: ...`. Outcome before: none (the run stopped); after: as in the table. "
    "The feasibility cases all read u_{i-1} and are unchanged.",
]
KIND_ORDER = ["consistent", "positive_under_cfl", "local_max_principle_under_cfl", "tvd_under_cfl, harten_upwind",
              "tvd_under_cfl, grid", "von_neumann_stable_under_cfl", "consistent_order_p", "monotone_under_cfl",
              "entropy_stable_tadmor", "emptying"]


def kind_of(r: dict) -> str:
    if r["purpose"] != "compare":
        return "emptying"
    return r["kind"] + (", " + r["variant"]["sentence"] if r["variant"] else "")


def _git(*a) -> str:
    return subprocess.run(["git", *a], cwd=R.ROOT, capture_output=True, text=True).stdout.strip()


COMPARED, EMPTYING = "compared cases", "emptying spellings"      # the two total rows; never summed
ORDER_TEST = ("tests/test_differential.py::"
              "test_the_full_preregistration_is_added_before_the_first_full_results")
ORDER = ("PREREG_FULL.md is added by a commit that is an ancestor of the commit adding full_rows.jsonl (the first "
         "generated-case results), and is not modified after it; checked from the git history by " + ORDER_TEST +
         ". No commit hash is stored: a rebase changes them.")


def table(rows: list) -> list:
    """One row per compared kind, the total of the compared cases, then the emptying spellings on their own: an
    `agreement` among those is an agreement with a wrong VERIFIED over an empty set, so the two are never added."""
    out = []
    for k in KIND_ORDER[:-1] + [COMPARED, EMPTYING]:
        rs = [r for r in rows if (r["purpose"] == "compare" if k == COMPARED else
                                  kind_of(r) == "emptying" if k == EMPTYING else kind_of(r) == k)]
        if not rs:
            continue
        c = Counter(r["comparison"] for r in rs)
        dec = {n: sum(r["solvers"][n]["outcome"] in ("holds", "fails") for r in rs) for n in R.SOLVERS}
        out.append({"kind": k, "cases": len(rs), "decided_z3": dec["z3"], "decided_cvc5": dec["cvc5"],
                    "agreement": c["agreement"], "DISAGREEMENT": c["DISAGREEMENT"],
                    "consistent": c["consistent (weaker sentence)"], "not_compared": c["not compared"],
                    "solvers_differ": c["solvers differ"],
                    "timeout_any": sum(any(x["outcome"] == "timeout" for x in r["solvers"].values()) for r in rs),
                    "not_defined": c["not defined"], "denominator_undecided": c["denominator undecided"]})
    return out


def shares(rows: list) -> list:
    out = []
    for k in KIND_ORDER[:-1] + ["all"]:
        rs = [r for r in rows if r["purpose"] == "compare" and (k == "all" or kind_of(r) == k)]
        if not rs:
            continue
        dec = [r for r in rs if r["outcome"] in ("holds", "fails")]
        pred = [r for r in rs if r["expected"]]
        p = Counter(r["prediction"] for r in rs)
        out.append({"kind": k, "decided": len(dec), "fails_seen": sum(r["outcome"] == "fails" for r in dec),
                    "predicted": len(pred), "fails_predicted": sum(r["expected"] == "fails" for r in pred),
                    "as_predicted": p["as predicted"], "CONTRADICTED": p["CONTRADICTED"],
                    "prediction_not_decided": p["not decided"], "not_predicted": p["not predicted"]})
    return out


def _decided(o: str) -> bool:
    return o in ("holds", "fails")


def not_compared_groups(rows: list) -> list:
    """The compared cases with comparison `not compared`, in groups by their reason. Every case falls in exactly
    one group; a case none of the named reasons fits gets a group of its own, keyed by what the row says."""
    groups: dict = {}
    for r in rows:
        if r["purpose"] != "compare" or r["comparison"] != "not compared":
            continue
        key = _group_of(r)
        g = groups.setdefault(key[0], {"group": key[0], "short": key[1], "reason": key[2], "count": 0,
                                       "by": Counter()})
        g["count"] += 1
        g["by"][f"`{kind_of(r)}`, checker {r['checker']}, solvers {r['outcome']}"] += 1
    return [{**g, "by": dict(sorted(g["by"].items()))} for g in sorted(groups.values(), key=lambda g: -g["count"])]


def _group_of(r: dict) -> tuple:
    """(group, short, reason) of a compared case that is `not compared`."""
    if r["relation"] == "sufficient" and r["outcome"] == "fails" and r["checker"] in ("VERIFIED", "REFUTED"):
        key = ("sufficient", "the sentence is only sufficient",
               "the solvers answer `fails` on a SUFFICIENT sentence (the Harten sentence of `tvd_under_cfl`); a "
               "sufficient sentence that fails says nothing of the claim, so no comparison with the checker "
               "exists, whatever it answered")
    elif r["checker"] not in ("VERIFIED", "REFUTED") and _decided(r["outcome"]) and r["relation"] == "equivalent":
        key = ("checker_undecided", "the checker said UNKNOWN",
               "the checker answered UNKNOWN and both solvers (or one, the other timing out) decided an "
               "EQUIVALENT sentence: a coverage loss of the checker; the solvers did better there")
    elif all(x["outcome"] == "timeout" for x in r["solvers"].values()):
        key = ("both_timeout", "both solvers timed out",
               "both solvers timed out at the 60 s limit, so there is no solver answer to compare")
    else:
        key = (f"other: checker {r['checker']}, solvers {r['outcome']}, {r['relation']}",
               f"checker {r['checker']}, solvers {r['outcome']}", f"checker {r['checker']}, solvers "
               f"{r['outcome']}, the sentence {r['relation']}")
    return key


# The 20 cases of the group `checker_undecided`, split after the run by the investigation
# (UNKNOWN_INVESTIGATION.md) into the classes of unknown_classes.json. Added to RESULTS_FULL.md under sentence (i);
# the run's rows, results_full.json and sentence (i) itself are not changed.
UNKNOWN_CLASSES = F.HERE / "unknown_classes.json"
CLASS_ORDER = ("A", "C", "B-pair", "B-convexity")
COVERAGE, INVALID_PAIR = "coverage loss", "invalid entropy pair"
GROUP_OF_CLASS = {"A": COVERAGE, "C": COVERAGE, "B-pair": INVALID_PAIR, "B-convexity": INVALID_PAIR}


def unknown_split(rows: list, classes: dict) -> dict:
    """The cases of the group `checker_undecided` counted by the class unknown_classes.json gives each. Raises
    unless the ids of the file are exactly the ids of the group and each entry has its row's kind, checker
    verdict and solvers' answer, and its class's group."""
    group = {r["id"]: r for r in rows if r["purpose"] == "compare" and r["comparison"] == "not compared"
             and _group_of(r)[0] == "checker_undecided"}
    cases = classes["cases"]
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)) or set(ids) != set(group):
        raise ValueError(f"unknown_classes.json does not list the cases of the group: {sorted(set(ids) ^ set(group))}")
    for c in cases:
        r = group[c["id"]]
        if (c["kind"], c["checker"], c["solvers"]) != (r["kind"], r["checker"], r["outcome"]):
            raise ValueError(f"{c['id']}: the entry is not its row")
        if c["class"] not in GROUP_OF_CLASS or c["group"] != GROUP_OF_CLASS[c["class"]]:
            raise ValueError(f"{c['id']}: class {c['class']!r}, group {c['group']!r}")
    by = Counter(c["class"] for c in cases)
    return {"cases": len(cases), "by_class": {k: by[k] for k in CLASS_ORDER},
            "ids": {k: sorted(c["id"].split("-")[0] for c in cases if c["class"] == k) for k in CLASS_ORDER},
            COVERAGE: by["A"] + by["C"], INVALID_PAIR: by["B-pair"] + by["B-convexity"]}


def split_clause(n: int, u: dict) -> str:
    """The clause of sentence (i) for the group `checker_undecided`, with the split."""
    b = u["by_class"]
    return (f"{n} the checker said UNKNOWN: in {u[COVERAGE]} a coverage loss of the checker ({b['A']} a missing "
            f"procedure, {b['C']} a witness search started where a denominator vanishes), where the solvers did "
            f"better, and in {u[INVALID_PAIR]} the declared entropy pair is invalid, which the checker leaves UNKNOWN "
            "and our encoding counts as fails, and both should have called ill-posed")


def split_sentence(s: dict, u: dict) -> str:
    """Sentence (i) with the 20 split: every number of sentence (i) kept, the groups joined by ';'."""
    cm = s["compared"]
    p = cm["parts"]
    num = lambda n: "none" if n == 0 else str(n)
    if u["cases"] != next(g["count"] for g in cm["not_compared_groups"] if g["group"] == "checker_undecided"):
        raise ValueError("the split does not count the group")
    why = "; ".join(split_clause(g["count"], u) if g["group"] == "checker_undecided" else f"{g['count']} {g['short']}"
                    for g in cm["not_compared_groups"])
    extra = "".join(f", {p[k]} {k}" for k in ("solvers differ", "not defined", "denominator undecided") if p[k])
    return (f"Checked against two SMT solvers on {cm['cases']} generated cases in {cm['kinds_run']} of "
            f"{cm['scheme_kinds']} scheme kinds: {p['agreement']} agreed with the checker, "
            + (f"{p['consistent (weaker sentence)']} was consistent with it on a weaker sentence, "
               if p["consistent (weaker sentence)"] else "")
            + f"{num(p['DISAGREEMENT'])} disagreed, {p['not compared']} could not be compared ({why}){extra}.")


def split_section(s: dict, u: dict) -> list:
    ids = lambda k: ", ".join(f"`{i}`" for i in u["ids"][k])
    b = u["by_class"]
    return ["### (i), with the cases the checker left UNKNOWN split (added after the run)", "",
            f"> {split_sentence(s, u)}", "",
            "- Added after the run from `unknown_classes.json` (one entry per case, with the checker's give-up point "
            "at e91b53f, from UNKNOWN_INVESTIGATION.md); `tests/test_differential_unknowns.py` recounts it from "
            "`full_rows.jsonl`. Sentence (i) above, the rows and `results_full.json` are the record of the run and "
            "are not changed; every number of (i) is kept, and only the group of the cases the checker left "
            "UNKNOWN is split. It ships with every clause of (i) and with these.",
            f"- By class: A, a missing procedure (the checker builds F* = [psi]/[v] and `poly.inverse` refuses a "
            f"division by a sum, though Q is a polynomial), {b['A']}: {ids('A')}; C, a witness search started at "
            f"nu = 0, where the flux divides by lam (replay finds no value there and the refutation is withdrawn), "
            f"{b['C']}: {ids('C')}; B-pair, the declared pair is not an entropy pair (q' != eta' f', decided exactly by "
            f"the checker), {b['B-pair']}: {ids('B-pair')}; B-convexity, eta'' >= 0 is false, {b['B-convexity']}: "
            f"{ids('B-convexity')}.",
            f"- 'The solvers did better' is said of the {u[COVERAGE]} only. The {u[INVALID_PAIR]} are a fault of our "
            "encoding, not of the checker (docs/FAULTS.md, the row of our test harness, 2026-12-01): the Tadmor "
            "sentence of `encode.py` puts the pair conditions q' = eta' f' and eta'' >= 0 into the conclusion, "
            "against ENCODING.md convention 1 (an ill-posed input is a well-formedness no, not a false claim). "
            "PREREG_FULL.md (line 114) fixed this reading before the run, so the record stands; `encode.py` is not "
            "changed (a preregistered harness; any change goes with a run on a fresh seed). In `g465` the solvers' "
            "fails rests on eta'' >= 0 alone: Q = 8 lam (uR - uL)^2 >= 0 at every state (lam > 0).", ""]


def wrong_answer_of(e: dict) -> str:
    """A known wrong answer: the input of a power.json entry with its step-ratio range left out (the cell-average
    input is run at two ranges of lam; it is one wrong answer)."""
    return re.sub(r", lam \[[^\]]*\]", "", e["input"])


def summary(rows: list, retry: list, power: dict | None) -> dict:
    """Every number the printable sentences use, from the rows, the retry and power.json."""
    comp = [r for r in rows if r["purpose"] == "compare"]
    emp = [r for r in rows if r["purpose"] != "compare"]
    c = Counter(r["comparison"] for r in comp)
    parts = {"agreement": c["agreement"], "DISAGREEMENT": c["DISAGREEMENT"],
             "consistent (weaker sentence)": c["consistent (weaker sentence)"], "not compared": c["not compared"],
             "solvers differ": c["solvers differ"], "not defined": c["not defined"],
             "denominator undecided": c["denominator undecided"]}
    assert sum(parts.values()) == len(comp) and set(c) <= set(parts), (c, len(comp))
    tmo = [r for r in comp if any(x["outcome"] == "timeout" for x in r["solvers"].values())]
    by_id = {r["id"]: r for r in rows}
    changed, same, again, other = [], [], [], []
    for t in retry:
        if not t.get("retried"):
            continue
        for n, x in t["solvers"].items():
            item = f"`{t['id']}` {n} {x['outcome']}"
            if _decided(x["outcome"]):
                (same if x["outcome"] == by_id[t["id"]]["outcome"] else changed).append(item)
            elif x["outcome"] == "timeout":
                again.append(item)
            else:
                other.append(item)
    ec = Counter(r["comparison"] for r in emp)
    out = {"compared": {"cases": len(comp), "kinds_run": len({r["kind"] for r in comp}),
                        "scheme_kinds": len([k for k, v in KINDS.items() if "schemes" in v["layers"]]),
                        "parts": parts, "not_compared_groups": not_compared_groups(rows),
                        "timeout_any": len(tmo),
                        "timeout_decided_by_the_other": sum(_decided(r["outcome"]) for r in tmo),
                        "timeout_undecided_by_both": sum(not _decided(r["outcome"]) for r in tmo)},
           "emptying": {"cases": len(emp), "agreement_with_a_wrong_verified": sum(
                            r["comparison"] == "agreement" and r["checker"] == "VERIFIED" for r in emp),
                        "agreement": ec["agreement"],
                        "flagged_by_well_formedness": sum((r["well_formed"] or {}).get("well_formed") == "no"
                                                          for r in emp)},
           "retry": {"retried": sum(bool(t.get("retried")) for t in retry),
                     "not_retried": sum(not t.get("retried") for t in retry),
                     "decided_as_the_row_already_was": same, "decided_otherwise": changed,
                     "timeout_again": again, "other": other,
                     "case_outcomes_changed": len(changed)}}
    if power:
        inst = [e for e in power["entries"] if e["instance"]]
        w = Counter(e["outcome_word"] for e in inst)
        out["power"] = {"instances": len(inst), "wrong_answers": len({wrong_answer_of(e) for e in inst}),
                        "inputs": len({e["input"] for e in inst}), "faults_rows": len({e["row"] for e in inst}),
                        "well_formedness_only": w["caught by well-formedness only"],
                        "solvers_too": sum(v for k, v in w.items() if k.startswith("caught by holds")),
                        "missed": sum(v for k, v in w.items() if not k.startswith("caught"))}
    return out


def sentences(s: dict, split: dict | None = None) -> list:
    """The sentences we can print, each with the clauses it does not ship without (generated from `summary`);
    with `split` (unknown_split), sentence (i) with the cases the checker left UNKNOWN split is added under (i)."""
    cm, em = s["compared"], s["emptying"]
    p = cm["parts"]
    num = lambda n: "none" if n == 0 else str(n)
    why = ", ".join(f"{g['count']} {g['short']}" for g in cm["not_compared_groups"])
    extra = "".join(f", {p[k]} {k}" for k in ("solvers differ", "not defined", "denominator undecided") if p[k])
    L = ["## Sentences we can print", "",
         "Generated from the data by `report.py`; `tests/test_differential.py` checks every number against "
         "`full_rows.jsonl`, `full_retry.jsonl` and `power.json`. Each sentence ships only with the clauses under it.",
         "", "### (i) The compared run", "",
         f"> Checked against two SMT solvers on {cm['cases']} generated cases in {cm['kinds_run']} of "
         f"{cm['scheme_kinds']} scheme kinds: {p['agreement']} agreed with the checker, "
         + (f"{p['consistent (weaker sentence)']} was consistent with it on a weaker sentence, "
            if p["consistent (weaker sentence)"] else "")
         + f"{num(p['DISAGREEMENT'])} disagreed, {p['not compared']} could not be compared ({why}){extra}.", "",
         f"- The cases add up: {p['agreement']} agreement + {p['DISAGREEMENT']} disagreement + "
         f"{p['consistent (weaker sentence)']} consistent (weaker sentence) + {p['not compared']} not compared + "
         f"{p['solvers differ']} solvers differ + {p['not defined']} not defined + {p['denominator undecided']} "
         f"denominator undecided = {sum(p.values())}, the compared cases. The {em['cases']} emptying spellings are "
         "not in this sum (sentence iii).",
         f"- What agreement means: the solvers decide OUR encoding of the stated sentence (ENCODING.md), not the "
         "paper's intent; an agreement checks the logic of that sentence, and a misformalization shared by the spec "
         "and the encoding passes.",
         "- Not compared, by reason:"]
    for g in cm["not_compared_groups"]:
        L.append(f"  - {g['count']}: {g['reason']} (" + "; ".join(f"{k}: {v}" for k, v in g["by"].items()) + ").")
    L += [f"- Timeouts: {cm['timeout_any']} compared cases had AT LEAST ONE solver time out at 60 s; "
          f"{cm['timeout_decided_by_the_other']} of them were decided by the other solver and compared as above, "
          f"{cm['timeout_undecided_by_both']} were undecided by both (the group 'both solvers timed out'). The "
          "timeout count overlaps the columns above and is not added to them.",
          f"- Scope: {cm['kinds_run']} of the {cm['scheme_kinds']} claim kinds of the scheme layer "
          "(`physverify/claimkinds.py`, layer `schemes`); the other kinds were not tested.",
          "- Assumptions of the encoding about the step ratio lam = dt/dx: for a spec that divides by an expression "
          "in lam alone the quantifier runs over the lam at which it is non-zero (ENCODING.md convention 1); "
          "`monotone_under_cfl` and `entropy_stable_tadmor` assume lam > 0 (section 1 convention 7, section 4 "
          "item 5); for the ranges of `positive_cfl`, `von_neumann_cfl` and `tvd_cfl` lam > 0 is not assumed "
          "(convention 6).",
          "- The encoding was corrected once during the run (an encoding error, section 'Changes to the encoding "
          "during the run'): the run stopped at case g224 before any solver was asked such a sentence.",
          f"- The generator and the encoding are ours. {ORDER}", ""]
    if split:
        L += split_section(s, split)
    if "power" in s:
        pw = s["power"]
        L += ["### (ii) Power", "",
              f"> Of {pw['instances']} instances of {pw['wrong_answers']} known wrong answers, run at the commit "
              f"before each fix, {pw['well_formedness_only']} are caught only by the well-formedness rule and "
              f"{pw['solvers_too']} by the solvers' answer as well; "
              + ("none is missed." if pw["missed"] == 0 else f"{pw['missed']} are missed.") + "", "",
              f"- In-sample: the {pw['wrong_answers']} wrong answers ({pw['inputs']} inputs, {pw['faults_rows']} rows of "
              "docs/FAULTS.md) were known before the well-formedness rule was written, and the rule was written "
              "with them in view. 'Caught' shows the rule catches what it was built for; it is not an estimate of "
              "the power against faults we do not know. The only out-of-sample part of this work is the "
              f"{cm['cases']} generated cases of sentence (i), whose generator is ours and was fixed in "
              "PREREG_FULL.md before any of them was asked (see the last clause of (i)).", ""]
    L += ["### (iii) The blind spot", "",
          f"> On {em['agreement_with_a_wrong_verified']} of {em['cases']} spellings that empty a domain, the solvers "
          "agree with the checker's wrong VERIFIED; the well-formedness rule flags "
          + (f"all {em['cases']}" if em["flagged_by_well_formedness"] == em["cases"] else
             f"{em['flagged_by_well_formedness']} of them") + ".", "",
          "- A universal sentence over an empty set is true, so a solver answers `holds`; no decision procedure "
          "can see the empty domain from the sentence (ENCODING.md section 2). These agreements are with a known "
          "wrong answer (the empty-set family of docs/FAULTS.md, not fixed on main) and are not counted in (i).", ""]
    return L


def write_report() -> None:
    """RESULTS_FULL.md again from the stored results_full.json and power.json; results_full.json is not written
    (`uv run python benchmark/differential/report.py`). For what was added after the run (unknown_classes.json)."""
    power = json.loads(F.POWER.read_text()) if F.POWER.exists() else None
    F.REPORT.write_text(render(json.loads(F.OUT.read_text()), power))


def write() -> None:
    rows_by_id, retry = F._done(F.ROWS), F._done(F.RETRY)
    order = [c["id"] for c in G.cases()]
    rows = [rows_by_id[i] for i in order if i in rows_by_id]
    power = json.loads(F.POWER.read_text()) if F.POWER.exists() else None
    qsec = {n: [r["solvers"][n]["seconds"] for r in rows if r["solvers"][n]["outcome"] != "not_defined"]
            + [x[n]["seconds"] for r in rows for x in r["denominators"]] for n in R.SOLVERS}
    retry_list = [retry[i] for i in order if i in retry]
    res = {"about": "The full run of the differential test (benchmark/differential/full.py; never edited by hand). "
                    "PREREG_FULL.md fixes the cases (gen.py, from the seed), the comparison and the predictions.",
           "start": F.START, "physverify_tree": _git("rev-parse", "--short", f"{F.START}:physverify"),
           "model": F.MODEL,
           "seed": G.SEED, "limits": {"seconds": R.SECONDS, "address_space_gb": R.ADDRESS_SPACE // 1024 ** 3,
                                      "retry_seconds": F.RETRY_SECONDS, "retry_budget_seconds": F.RETRY_BUDGET},
           "versions": R.versions(), "prereg_order": ORDER,
           "cases_planned": len(order), "cases_run": len(rows),
           "wall_seconds": round(sum(r["wall_seconds"] for r in rows), 1),
           "retry_wall_seconds": round(sum(r.get("wall_seconds", 0) for r in retry.values()), 1),
           "summary": summary(rows, retry_list, power),
           "table": table(rows), "shares": shares(rows),
           "well_formed": {k: dict(Counter((r["well_formed"] or {}).get("well_formed", "not_encoded") for r in rows
                                           if (kind_of(r) == "emptying") == (k == "emptying")))
                           for k in ("compared cases", "emptying")},
           "checker": dict(Counter(r["checker"] for r in rows)),
           "seconds_per_query": {n: {"queries": len(v), "median": statistics.median(v) if v else None,
                                     "mean": round(statistics.mean(v), 2) if v else None, "max": max(v) if v else None}
                                 for n, v in qsec.items()},
           "cases": rows, "retry": retry_list}
    F.OUT.write_text(json.dumps(res, indent=1) + "\n")
    F.REPORT.write_text(render(res, power))


def _row(cells) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def render(res: dict, power: dict | None) -> str:
    rows = res["cases"]
    L = ["# Full run: the checker against z3 and cvc5 on generated cases", "",
         "Generated by `benchmark/differential/full.py --render` from `full_rows.jsonl`, `full_retry.jsonl` and",
         "`power.json`; never edited by hand. Fixed in advance by [PREREG_FULL.md](PREREG_FULL.md). "
         + res["prereg_order"], "",
         f"- Checker: `physverify/` of main at `{res['start']}` (git tree `{res['physverify_tree']}`), the column Checker.",
         f"- Solvers: z3 {res['versions']['z3']}, cvc5 {res['versions']['cvc5']}; each query in its own process, limits "
         f"{res['limits']['seconds']} s and {res['limits']['address_space_gb']} GB; one retry at "
         f"{res['limits']['retry_seconds']} s for a timeout, within {res['limits']['retry_budget_seconds']} s of wall time.",
         f"- Cases: {res['cases_run']} of {res['cases_planned']} from `gen.py`, seed {res['seed']}.",
         f"- Wall time: {res['wall_seconds']} s for the run (checker and every query), {res['retry_wall_seconds']} s for "
         "the retries.",
         f"- Made by: {res['model']}.", ""]
    split = unknown_split(rows, json.loads(UNKNOWN_CLASSES.read_text())) if UNKNOWN_CLASSES.exists() else None
    L += sentences(res["summary"], split)
    L += ["## Per kind", "",
         "Comparison with the checker on main (PREREG.md's table; `not defined` and `denominator undecided` are the "
         "rows PREREG_FULL.md adds). Two total rows, never added: the compared cases, and the emptying spellings "
         "(built to be malformed; see the note under the table).", "",
         _row(["Kind", "cases", "decided z3", "decided cvc5", "agreement", "DISAGREEMENT", "consistent (weaker)",
               "not compared", "solvers differ", "timeout (at least one solver)", "not defined",
               "denominator undecided"]),
         "|---" * 12 + "|"]
    for t in res["table"]:
        total = t["kind"] in (COMPARED, EMPTYING)
        L.append(_row([f"**{t['kind']}**" if total else f"`{t['kind']}`", t["cases"], t["decided_z3"],
                       t["decided_cvc5"], f"{t['agreement']}" + ("*" if t["kind"] == EMPTYING else ""),
                       t["DISAGREEMENT"], t["consistent"], t["not_compared"], t["solvers_differ"], t["timeout_any"],
                       t["not_defined"], t["denominator_undecided"]]))
    s = res["summary"]
    cm, p = s["compared"], s["compared"]["parts"]
    L += ["", f"\\* For the **{EMPTYING}**, `agreement` is an agreement with a wrong VERIFIED over an empty set: "
          "only the well-formedness column catches these. They are not real agreements and are never added to the "
          "compared cases.", "",
          f"The compared cases add up: " + " + ".join(f"{v} {k}" for k, v in p.items()) + f" = {sum(p.values())}.",
          "",
          f"Timeout (at least one solver): a case is counted when one solver or both timed out at "
          f"{res['limits']['seconds']} s; it may still be decided by the other solver and compared. Of the "
          f"{cm['timeout_any']} compared cases with a timeout, {cm['timeout_decided_by_the_other']} were decided by "
          f"the other solver, {cm['timeout_undecided_by_both']} by neither. The column overlaps the others and is "
          "never added to them.", "",
          "Checker verdicts: " + "; ".join(
              f"{k}: " + ", ".join(f"{v} {n}" for v, n in sorted(Counter(
                  r["checker"] for r in rows if (kind_of(r) == "emptying") == (k == EMPTYING)).items()))
              for k in (COMPARED, EMPTYING)) + ".", "",
          "Why a compared case is not compared (checker verdict, solver outcome, relation of the sentence to the "
          "claim; the emptying spellings are in their own table below):", ""]
    nc = Counter((r["checker"], r["outcome"], r["relation"]) for r in rows
                 if r["comparison"] == "not compared" and r["purpose"] == "compare")
    L += [f"- {n}: checker {v}, solvers {o}, {rel}" for (v, o, rel), n in sorted(nc.items(), key=lambda x: -x[1])]
    und = Counter((kind_of(r), r["checker"], r["outcome"]) for r in rows if r["checker"] not in ("VERIFIED", "REFUTED")
                  and r["outcome"] in ("holds", "fails") and r["purpose"] == "compare")
    L += ["", "Where the checker does not decide and the solvers do (compared cases; the sentence is equivalent to the "
          "claim unless the kind says otherwise): " + ("; ".join(f"`{k}`, checker {v}, solvers {o}: {n}"
                                                                  for (k, v, o), n in sorted(und.items())) or "none") + ".",
          ""]
    L += [
          "## The share of `fails`, seen against the prediction", "",
          "Seen: among the compared cases with a decided outcome (`holds` or `fails`, the two solvers agreeing or "
          "one deciding). Predicted: `gen.py`'s hand derivation, made before the run (PREREG_FULL.md section 3).", "",
          _row(["Kind", "decided", "fails seen", "share seen", "predicted", "fails predicted", "share predicted",
                "as predicted", "CONTRADICTED", "predicted, not decided", "not predicted"]), "|---" * 11 + "|"]
    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"
    L += [_row([f"**{s['kind']}**" if s["kind"] == "all" else f"`{s['kind']}`", s["decided"], s["fails_seen"],
                pct(s["fails_seen"], s["decided"]), s["predicted"], s["fails_predicted"],
                pct(s["fails_predicted"], s["predicted"]), s["as_predicted"], s["CONTRADICTED"],
                s["prediction_not_decided"], s["not_predicted"]]) for s in res["shares"]]
    wf = res["well_formed"]
    L += ["", "## Well-formedness", "",
          "Compared cases: " + ", ".join(f"{k} {v}" for k, v in sorted(wf["compared cases"].items())) + ". "
          "Emptying spellings: " + ", ".join(f"{k} {v}" for k, v in sorted(wf["emptying"].items())) + ".", ""]
    odd = [r for r in rows if kind_of(r) == "emptying" and (r["well_formed"] or {}).get("well_formed") != "no"]
    odd += [r for r in rows if kind_of(r) != "emptying" and (r["well_formed"] or {}).get("well_formed") != "yes"]
    L += (["Cases where the column is not what the case was built for (emptying: `no`; compared: `yes`):", ""]
          + [f"- `{r['id']}` ({r['scheme']}; {r['claim']}): {r['well_formed']}" for r in odd] if odd else
          ["Every emptying spelling reads `no` and every compared case reads `yes`."]) + [""]
    emp = Counter((r["kind"], r["axes"].get("emptying"), r["checker"], r["outcome"], r["comparison"])
                  for r in rows if kind_of(r) == "emptying")
    L += ["The emptying spellings, by what the checker and the solvers answer. An `agreement` here is an agreement "
          "with a WRONG `VERIFIED` over an empty set (the empty-set family of docs/FAULTS.md, 2026-11-30, not fixed on "
          "main): the solvers answer `holds` vacuously, and only the well-formedness column catches it.", "",
          _row(["Kind", "emptying", "checker", "solvers", "comparison", "cases"]), "|---" * 6 + "|"]
    L += [_row([f"`{k}`", e, v, o, c, n]) for (k, e, v, o, c), n in sorted(emp.items())] + [""]
    bad = [r for r in rows if r["comparison"] in ("DISAGREEMENT", "solvers differ")]
    L += ["## Disagreements", ""] + ([] if bad else ["None.", ""])
    for r in bad:
        d = r.get("disagreement") or {}
        L += [f"### `{r['id']}`: checker {r['checker']}, solvers {r['outcome']}", "",
              f"- Spec: pde flux `{r['pde_flux']}`, params {json.dumps(r['params'])}, {r['scheme']}; claim {r['claim']}",
              f"- Axes: {json.dumps(r['axes'])}; prediction: {r['expected']}",
              f"- Sentence: `{r['sentence'][:2000]}`",
              f"- Witness: {json.dumps(d.get('witness'))}",
              f"- Exact substitution: {d.get('exact')}", f"- The checker's float evaluation: {d.get('float')}", ""]
    con = [r for r in rows if r["prediction"] == "CONTRADICTED"]
    L += ["## Predictions the solvers contradict", "",
          "A contradicted prediction is a fault of our hand derivation, of `gen.py`, of the sentence or of a solver; "
          "it enters no comparison with the checker.", ""] + ([] if con else ["None."])
    for r in con:
        w = next((x["witness"] for x in r["solvers"].values() if x["witness"]), None)
        L += [f"- `{r['id']}`: predicted {r['expected']}, solvers {r['outcome']}, checker {r['checker']}; "
              f"{r['scheme']}; claim {r['claim']}; axes {json.dumps(r['axes'])}"
              + (f"; witness {json.dumps(w)}" if w else "")]
    q = res["seconds_per_query"]
    L += ["", "## Time per query", "", _row(["Solver", "queries", "median s", "mean s", "max s"]), "|---" * 5 + "|"]
    L += [_row([n, v["queries"], v["median"], v["mean"], v["max"]]) for n, v in q.items()]
    L += ["", "Seconds are the wall clock of the solver's process, the import included.", ""]
    L += [f"## The timeouts again, with {res['limits']['retry_seconds']} s", "",
          "Not part of the tables above. The budget is checked before a case is started, so the last case retried may "
          "end past it.", ""]
    rt = s["retry"]
    lst = lambda xs: ", ".join(xs) if xs else "none"
    L += [f"Of the {rt['retried'] + rt['not_retried']} cases with a timeout, {rt['retried']} were retried and "
          f"{rt['not_retried']} were not: the {res['limits']['retry_budget_seconds']} s budget was spent (it is "
          f"checked before a case starts; the retries took {res['retry_wall_seconds']} s in all). At "
          f"{res['limits']['retry_seconds']} s the solver that had timed out decided: {lst(rt['decided_as_the_row_already_was'])} "
          f"(each as the case already stood from the other solver); decided otherwise than the case stood: "
          f"{lst(rt['decided_otherwise'])}; another answer: {lst(rt['other'])}; timed out again: "
          f"{lst(rt['timeout_again'])}. So the retry changes the outcome of "
          + ("no case." if rt["case_outcomes_changed"] == 0 else f"{rt['case_outcomes_changed']} cases.") + "", ""]
    if res["retry"]:
        L += [_row(["Case", "z3", "cvc5", "against the checker", "prediction"]), "|---" * 5 + "|"]
        for t in res["retry"]:
            if not t.get("retried"):
                L.append(_row([f"`{t['id']}`", "not retried", t["why"], "-", "-"]))
                continue
            s = t["solvers"]
            L.append(_row([f"`{t['id']}`"] + [f"{s[n]['outcome']} ({s[n]['seconds']} s)" if n in s else "not timed out"
                                              for n in R.SOLVERS] + [t.get("comparison", "-"), t.get("prediction", "-")]))
    else:
        L += ["No retry was run."]
    L += ["", "## Changes to the encoding during the run", ""] + [f"- {c}" for c in CHANGES]
    L += [""] + power_section(power)
    return "\n".join(L) + "\n"


def power_section(power: dict | None) -> list:
    L = ["## Would the test have caught the known wrong answers? (power.py)", ""]
    if not power:
        return L + ["power.json is absent."]
    L += ["Each row of docs/FAULTS.md that is a wrong VERIFIED or REFUTED of the scheme checker in one of the 8 "
          "kinds, or of the cell-average checker, with a fixing commit: its input, the checker at the commit just "
          "before the fix, at the fix and on main, and the input through the encoder and both solvers "
          f"(limit {power['limits']['seconds']} s). An instance is a kind whose verdict before the fix was decided "
          "and is not the same at the fix or on main.", "",
          _row(["Fix", "Input", "Kind", "Before the fix", "At the fix", "Main", "Well-formed", "z3", "cvc5", "Outcome"]),
          "|---" * 10 + "|"]
    for e in power["entries"]:
        if not e["instance"]:
            continue
        kind = e["kind"] + "".join(f", {k} {v}" for k, v in e["variant"].items())
        wf = e["well_formed"] or {}
        L.append(_row([f"`{e['fix']}`", e["input"], f"`{kind}`", e["checker"]["before_fix"], e["checker"]["at_fix"],
                       e["checker"]["main"], wf.get("well_formed", "-") + (f": {wf['why']}" if wf.get("why") else ""),
                       e["solvers"]["z3"]["outcome"], e["solvers"]["cvc5"]["outcome"], f"**{e['outcome_word']}**"]))
    c = Counter(e["outcome_word"] for e in power["entries"] if e["instance"])
    L += ["", "Instances: " + ", ".join(f"{k} {v}" for k, v in c.items()) + ".", "",
          "Pairs of the same inputs that are not an instance (the verdict before the fix was not decided, or did not "
          f"move): {sum(not e['instance'] for e in power['entries'])}; listed in power.json.", "",
          "Rows with a wrong answer outside what encode.py reads (not encodable here):", ""]
    L += [f"- {o['row']}: {o['why']}." for o in power["outside"]]
    L += ["", "Rows with a wrong answer in an encoded kind and no fixing commit (so no `<fix>^` to run):", ""]
    L += [f"- {o['row']}: {o['why']}." for o in power["not_fixed"]]
    return L


if __name__ == "__main__":
    write_report()
