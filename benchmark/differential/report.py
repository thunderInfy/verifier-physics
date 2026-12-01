"""results_full.json and RESULTS_FULL.md from the working files of full.py and power.py (`full.py --render`).
Never edit the two outputs by hand."""

from __future__ import annotations

import json
import statistics
import subprocess
from collections import Counter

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


def table(rows: list) -> list:
    out = []
    for k in KIND_ORDER + ["all"]:
        rs = [r for r in rows if k == "all" or kind_of(r) == k]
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


def write() -> None:
    rows_by_id, retry = F._done(F.ROWS), F._done(F.RETRY)
    order = [c["id"] for c in G.cases()]
    rows = [rows_by_id[i] for i in order if i in rows_by_id]
    power = json.loads(F.POWER.read_text()) if F.POWER.exists() else None
    qsec = {n: [r["solvers"][n]["seconds"] for r in rows if r["solvers"][n]["outcome"] != "not_defined"]
            + [x[n]["seconds"] for r in rows for x in r["denominators"]] for n in R.SOLVERS}
    prereg = _git("log", "--format=%h", "--diff-filter=A", "--", "benchmark/differential/PREREG_FULL.md")
    first = _git("log", "--format=%h", "--reverse", "--diff-filter=A", "--", "benchmark/differential/full_rows.jsonl")
    res = {"about": "The full run of the differential test (benchmark/differential/full.py; never edited by hand). "
                    "PREREG_FULL.md fixes the cases (gen.py, from the seed), the comparison and the predictions.",
           "start": F.START, "physverify_tree": _git("rev-parse", "--short", "HEAD:physverify"), "model": F.MODEL,
           "seed": G.SEED, "limits": {"seconds": R.SECONDS, "address_space_gb": R.ADDRESS_SPACE // 1024 ** 3,
                                      "retry_seconds": F.RETRY_SECONDS, "retry_budget_seconds": F.RETRY_BUDGET},
           "versions": R.versions(), "prereg_commit": prereg, "first_results_commit": first.splitlines()[0] if first else None,
           "cases_planned": len(order), "cases_run": len(rows),
           "wall_seconds": round(sum(r["wall_seconds"] for r in rows), 1),
           "retry_wall_seconds": round(sum(r.get("wall_seconds", 0) for r in retry.values()), 1),
           "table": table(rows), "shares": shares(rows),
           "well_formed": {k: dict(Counter((r["well_formed"] or {}).get("well_formed", "not_encoded") for r in rows
                                           if (kind_of(r) == "emptying") == (k == "emptying")))
                           for k in ("compared cases", "emptying")},
           "checker": dict(Counter(r["checker"] for r in rows)),
           "seconds_per_query": {n: {"queries": len(v), "median": statistics.median(v) if v else None,
                                     "mean": round(statistics.mean(v), 2) if v else None, "max": max(v) if v else None}
                                 for n, v in qsec.items()},
           "cases": rows, "retry": [retry[i] for i in order if i in retry]}
    F.OUT.write_text(json.dumps(res, indent=1) + "\n")
    F.REPORT.write_text(render(res, power))


def _row(cells) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def render(res: dict, power: dict | None) -> str:
    rows = res["cases"]
    L = ["# Full run: the checker against z3 and cvc5 on generated cases", "",
         "Generated by `benchmark/differential/full.py --render` from `full_rows.jsonl`, `full_retry.jsonl` and",
         "`power.json`; never edited by hand. Fixed in advance by [PREREG_FULL.md](PREREG_FULL.md) (commit "
         f"`{res['prereg_commit']}`; the first commit with generated-case results is `{res['first_results_commit']}`).", "",
         f"- Checker: `physverify/` of main at `{res['start']}` (git tree `{res['physverify_tree']}`), the column Checker.",
         f"- Solvers: z3 {res['versions']['z3']}, cvc5 {res['versions']['cvc5']}; each query in its own process, limits "
         f"{res['limits']['seconds']} s and {res['limits']['address_space_gb']} GB; one retry at "
         f"{res['limits']['retry_seconds']} s for a timeout, within {res['limits']['retry_budget_seconds']} s of wall time.",
         f"- Cases: {res['cases_run']} of {res['cases_planned']} from `gen.py`, seed {res['seed']}.",
         f"- Wall time: {res['wall_seconds']} s for the run (checker and every query), {res['retry_wall_seconds']} s for "
         "the retries.",
         f"- Made by: {res['model']}.", "",
         "## Per kind", "",
         "Comparison with the checker on main (PREREG.md's table; `not defined` and `denominator undecided` are the "
         "rows PREREG_FULL.md adds). Timeouts: cases where at least one solver timed out.", "",
         _row(["Kind", "cases", "decided z3", "decided cvc5", "agreement", "DISAGREEMENT", "consistent (weaker)",
               "not compared", "solvers differ", "timeout", "not defined", "denominator undecided"]),
         "|---" * 12 + "|"]
    L += [_row([f"**{t['kind']}**" if t["kind"] == "all" else f"`{t['kind']}`", t["cases"], t["decided_z3"],
                t["decided_cvc5"], t["agreement"], t["DISAGREEMENT"], t["consistent"], t["not_compared"],
                t["solvers_differ"], t["timeout_any"], t["not_defined"], t["denominator_undecided"]]) for t in res["table"]]
    L += ["", f"Checker verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(res["checker"].items())) + ".", "",
          "Why a case is not compared (checker verdict, solver outcome, relation of the sentence to the claim):", ""]
    nc = Counter((r["checker"], r["outcome"], r["relation"]) for r in rows if r["comparison"] == "not compared")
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
