"""The P1 evaluation tables, from a rerun directory's rerun.json (`p1.py render` writes it).

    uv run python benchmark/differential/p1.py tables [--dir D]

Writes D/TABLES.md (every set, per kind: claims, V / R / U / other in the original preregistered run and in the
rerun, check() seconds, z3 and cvc5 seconds, Lean replay seconds) and papers/workshop-exact-checker/p1_eval_table.tex,
a table for the workshop paper that prints every number through \\rv{KEY}; the keys are those of
papers/scheme-claims/paper_numbers.py::p1_eval (KIND_IDS is the same map there; a test compares them). After a new
rerun: point paper_numbers.P1_RERUN at it, regenerate the long paper's numbers.tex, then run
papers/workshop-exact-checker/sync_numbers.py. main.tex is not edited by this script.

The Lean column (lean_cover, lean_stats) is joined from benchmark/sign_cover/lean_results.json through
tools/sign_cover.py's whole_by_kind: per claim kind, the whole-domain Lean theorems of the verdicts of that kind in
the paper's store (MAIN_STORE), not of the cases of these sets; it runs the checks behind the theorem texts (~15 s)."""

from __future__ import annotations

import importlib.util
import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TEX = ROOT / "papers" / "workshop-exact-checker" / "p1_eval_table.tex"
SIGN_COVER = ROOT / "tools" / "sign_cover.py"
# The main commit whose physverify/ tree the rerun ran (named by the P1 prereg entry). meta.json's "commit" is the
# work-branch commit the run started from; the merge gate rebases the branch, so that id is not on main afterwards,
# and the rendered text (here and in p1.py's report) names the code by this commit and the tree instead
# (tests/test_p1_rerun.py checks that the tree is this commit's physverify/).
MAIN_COMMIT = "87ee4735"

# kind label (as p1.kind_label writes it) -> the short id used in the numbers keys p1.full.<id>.*
KIND_IDS = {
    "consistent": "cons",
    "positive_under_cfl": "pos",
    "local_max_principle_under_cfl": "lmp",
    "tvd_under_cfl (harten_upwind)": "tvdh",
    "tvd_under_cfl (grid)": "tvdg",
    "von_neumann_stable_under_cfl": "vn",
    "consistent_order_p": "ord",
    "monotone_under_cfl": "mono",
    "entropy_stable_tadmor": "ent",
    "emptying spellings (well-formedness only)": "empty",
}
TEX_NAMES = {
    "cons": r"\code{consistent}", "pos": r"\code{positive\_\allowbreak{}under\_\allowbreak{}cfl}",
    "lmp": r"\code{local\_\allowbreak{}max\_\allowbreak{}principle\_\allowbreak{}under\_\allowbreak{}cfl}",
    "tvdh": r"\code{tvd\_\allowbreak{}under\_\allowbreak{}cfl} (Harten)", "tvdg": r"\code{tvd\_\allowbreak{}under\_\allowbreak{}cfl} (grid)",
    "vn": r"\code{von\_\allowbreak{}neumann\_\allowbreak{}stable\_\allowbreak{}under\_\allowbreak{}cfl}",
    "ord": r"\code{consistent\_\allowbreak{}order\_\allowbreak{}p}", "mono": r"\code{monotone\_\allowbreak{}under\_\allowbreak{}cfl}",
    "ent": r"\code{entropy\_\allowbreak{}stable\_\allowbreak{}tadmor}", "empty": r"well-formedness tests",
}


def _fmt(s: dict) -> str:
    return "-" if not s["n"] else f"{s['median']:.3g} / {s['max']:.3g}"


_LEAN: dict = {}
_S: list = []


def sign_cover():
    """tools/sign_cover.py, loaded once per process."""
    if not _S:
        spec = importlib.util.spec_from_file_location("sign_cover_p1", SIGN_COVER)
        S = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(S)
        _S.append(S)
    return _S[0]


def lean_cover() -> dict:
    """{"host": the host block of lean_results.json, "kinds": {claim kind: [theorem entry, ...]}}: tools/sign_cover.py's
    whole_by_kind over the paper's store and lean_results.json, each entry its whole_theorems record plus "unit" and
    "verdicts". Computed once per process."""
    if not _LEAN:
        S = sign_cover()
        _, store = S.main_store()
        results = json.loads(S.RESULTS.read_text())
        # monotonicity theorems only (claims=False): the column is their seconds on lean_results.json's host; the
        # claim theorems that lift other kinds (sign_cover.CLAIM_LIFTS) are timed on other hosts, in other files
        kinds = {k: [{"unit": u, **e} for u, e in us.items()]
                 for k, us in S.whole_by_kind(store, results, claims=False).items()}
        used = {e["name"] for es in kinds.values() for e in es}
        _LEAN.update(host=results["host"], kinds=kinds,
                     unused=sorted((t["name"], t["unit"], t["status"]) for t in results["theorems"].values()
                                   if t["name"] not in used))
    return _LEAN


def lean_stats(entries: list) -> dict:
    """Median / max of the Lean seconds over the ACCEPTED theorems, n of them, and every other theorem by its status
    ("rejected", "not run", "not stated"): a theorem Lean did not accept is never counted as a time."""
    acc = sorted(e["seconds"] for e in entries if e["status"] == "accepted")
    return {"n": len(acc), "median": statistics.median(acc) if acc else None, "max": acc[-1] if acc else None,
            "not accepted": [(e["unit"], e["status"]) for e in entries if e["status"] != "accepted"]}


def lean_cell(kind: str, lean: dict) -> str:
    """The Lean column of a row: "–" if no whole-domain theorem serves the kind; else median / max (n theorems),
    then the theorems not accepted, by status."""
    if kind not in lean["kinds"]:
        return "–"
    st = lean_stats(lean["kinds"][kind])
    cell = f"{st['median']:.3g} / {st['max']:.3g} ({st['n']})" if st["n"] else "no accepted theorem"
    bad = {}
    for _, status in st["not accepted"]:
        bad[status] = bad.get(status, 0) + 1
    return cell + "".join(f"; {n} {status}" for status, n in bad.items())


def _theorem_line(e: dict) -> str:
    """unit (theorem name, cells + whole, the verdict(s)): seconds if accepted, else the status and no time."""
    th = "" if e["theorems"] is None else f", {e['theorems'] - 1} cell + 1 whole-domain"
    secs = f"{e['seconds']} s" if e["status"] == "accepted" else e["status"]
    return f"`{e['unit']}` ({e['name'] or 'no theorem'}{th}; {'/'.join(e['verdicts'])}): {secs}"


def lean_notes(res: dict, lean: dict) -> list:
    """The header bullets of the Lean column (what it is, what "–" means, the host, the theorems per kind slowest
    first, the outliers, and the kinds that have theorems but no row)."""
    labels = {k["kind"] for s in res["sets"].values() for k in s["per_kind"]}
    h = lean["host"]
    L = ["- *Lean s*: seconds of `lake env lean` on the whole-domain monotonicity theorem of each unit (one file per "
         "unit: the generic split-tree lemmas, one theorem per sign cell and the whole-domain theorem citing them; "
         "import included), from `benchmark/sign_cover/lean_results.json`, for the verdicts of the row's claim kind in "
         "the paper's store (MAIN_STORE) that the theorem lifts to `Lean, whole domain`, joined through "
         "`tools/sign_cover.py` (`whole_by_kind`). Median / max over the accepted theorems (n theorems); a theorem "
         "Lean rejected or that has no record for its current text is counted by its status, never as a time. These "
         "theorems are about the store's scheme units, not about the cases of these sets, so the column is the same "
         "in every set.",
         "- *–* in *Lean s*: no whole-domain Lean theorem for that kind. Per-statement Lean checks (the judge's "
         "theorems for single claims, e.g. the identities behind a refutation) exist for other verdicts and are timed "
         "in the paper's measured Lean stores (`paper_numbers.lean_replay`, `lean_replay_all`), but only as sums and "
         "medians over all theorems, not per claim kind, so no column is joined from them here.",
         f"- The Lean times are from another machine: {h['name']} ({h['machine']}, {h['cpus']} CPUs), not the VM of "
         "the check() and solver columns (shared, above). The columns are not comparable as a speed ratio."]
    for kind, entries in lean["kinds"].items():
        es = sorted(entries, key=lambda e: (e["status"] != "accepted", -(e["seconds"] or 0)))
        no_row = ""
        if kind not in labels:
            shared = {k: sum(e["name"] in {x["name"] for x in lean["kinds"][k]} for e in entries)
                      for k in lean["kinds"] if k in labels}
            no_row = (f" (no row: not a kind of these sets, so its verdicts are not in the table"
                      + "".join(f"; {n} of its {len(entries)} theorems also serve the {k} verdicts of that row"
                                for k, n in shared.items() if n) + ")")
        L.append(f"- Theorems of {kind}{no_row}, slowest first: " + "; ".join(_theorem_line(e) for e in es) + ".")
        st = lean_stats(entries)
        slow = [e for e in es if st["n"] and e["status"] == "accepted" and e["seconds"] > 10 * st["median"]]
        if kind in labels and slow:
            L.append(f"- Outliers of {kind} (over 10 times its median {st['median']:.3g} s): the {kind} verdicts "
                     + "; ".join(_theorem_line(e) for e in slow) + ".")
    if lean["unused"]:
        L.append("- Records of lean_results.json that serve no verdict (no row): " + "; ".join(
            f"{n} (`{u}`): {s}" for n, u, s in lean["unused"]) + ". A unit named \"without cell k\" is one of "
            "tools/sign_cover.py's NEGATIVE checks (the theorem with one sign cell left out, which Lean must reject).")
    return L + [""]


def _vru(c: dict) -> str:
    return f"{c['V']} / {c['R']} / {c['U']} / {c['other']}"


def markdown(res: dict, out: Path, lean: dict | None = None) -> str:
    m, lean = res["meta"], lean or lean_cover()
    L = [f"# P1 evaluation tables ({out.name})", "",
         "Generated by `benchmark/differential/p1.py tables` from `rerun.json`; never edited by hand.", "",
         "- *original*: the verdict stored by the set's preregistered run (the primary result, unedited); *head*: the "
         f"rerun on physverify/ tree {m['physverify_tree']}, the tree of main at {MAIN_COMMIT} ({m['commit']} in "
         "rerun.json is the work-branch commit the run started from, not on main after the merge's rebase). "
         "V / R / U / other = VERIFIED / "
         "REFUTED / UNKNOWN / anything else (MALFORMED for ill-posed input, NOT_APPLICABLE, an exception).",
         "- *check() s*: seconds of the checker's `check()` call for the claim in the rerun, median / max over the "
         "kind's cases, in a fresh process per case; interpreter start and imports excluded (with them: "
         "`checker_process_seconds` in rerun.json).",
         f"- *z3 s*, *cvc5 s*: the solver's own seconds (parsing and solving, the import excluded) in the rerun, median / "
         f"max over the queries it decided (holds or fails); (decided / asked). z3 {m['versions']['z3']}, cvc5 "
         f"{m['versions']['cvc5']}, {m['limits']['seconds']} s wall clock and {m['limits']['address_space_gb']} GB per "
         "query; a timed-out query is counted in *asked*, not in the times.",
         f"- Machine: {m['machine']['cpu']}, {m['machine']['cpus']} CPUs, {m['machine']['memory']}. The VM was shared "
         "with other office jobs during the rerun (the load average per set is in RERUN.md), so the times are "
         "upper-side wall-clock figures, not clean single-job measurements.",
         *lean_notes(res, lean)]
    for name, s in res["sets"].items():
        L += [f"## {name} ({s['cases']} cases; original: {s['original']})", "",
              "| kind | claims | original V / R / U / other | head V / R / U / other | changed | check() s | z3 s | cvc5 s "
              "| Lean s |", "|---|---|---|---|---|---|---|---|---|"]
        for k in s["per_kind"]:
            L.append(f"| {k['kind']} | {k['claims']} | {_vru(k['original'])} | {_vru(k['head'])} | {k['changed']} | "
                     f"{_fmt(k['checker_seconds'])} | {_fmt(k['z3']['solve_seconds'])} ({k['z3']['decided']} / "
                     f"{k['z3']['asked']}) | {_fmt(k['cvc5']['solve_seconds'])} ({k['cvc5']['decided']} / "
                     f"{k['cvc5']['asked']}) | {lean_cell(k['kind'], lean)} |")
        L.append("")
    return "\n".join(L)


def _tex_lean(kind: str, i: str, lean: dict) -> str:
    if kind not in lean["kinds"]:
        return "--"
    key = lambda f: rf"\rv{{p1.lean.{i}.{f}}}"
    bad = lean_stats(lean["kinds"][kind])["not accepted"]
    return f"{key('med')} / {key('max')} ({key('n')})" + (f"; {key('notacc')} not accepted" if bad else "")


def tex(res: dict, lean: dict | None = None) -> str:
    lean, rows = lean or lean_cover(), []
    for k in res["sets"]["full"]["per_kind"]:
        i = KIND_IDS[k["kind"]]
        key = lambda f: rf"\rv{{p1.full.{i}.{f}}}"
        rows.append(f"{TEX_NAMES[i]} & {key('claims')} & {key('orig.V')}/{key('orig.R')}/{key('orig.U')}/{key('orig.O')} & "
                    f"{key('head.V')}/{key('head.R')}/{key('head.U')}/{key('head.O')} & {key('ck.med')} / {key('ck.max')} & "
                    f"{key('z3.med')} / {key('z3.max')} & {key('cvc5.med')} / {key('cvc5.max')} & "
                    f"{_tex_lean(k['kind'], i, lean)} \\\\")
    return "\n".join([
        "% generated by benchmark/differential/p1.py tables (p1_tables.py); do not edit. Every number is a key of",
        "% numbers.tex (papers/scheme-claims/paper_numbers.py::p1_eval). Input by the supplement's main.tex (a copy that",
        "% sync_numbers.py keeps identical); the paper prints a column-width cut of it.",
        r"\begin{table}[t]\footnotesize",
        r"\caption{The full differential run per claim kind (TVD: one kind, two encodings): verdicts \V/\R/\U/other in "
        r"the preregistered run (physverify/ tree \rv{p1.full.orig.tree}; other: an exception, "
        r"\code{ValueError: empty interval}) and rerun on physverify/ tree \rv{p1.rerun.tree} (other: \textsf{MALFORMED}); "
        r"median / max observed wall seconds of "
        r"the checker's \code{check()} alone per claim and of each solver on the property queries it decided (z3 \rv{p1.z3.version}, "
        r"cvc5 \rv{p1.cvc5.version}, limit \rv{p1.solver.limit}\,s), on a shared VM with \rv{p1.cpus} vCPUs (\rv{p1.cpu}) under other load. "
        r"Lean s: median / max seconds (theorems) of the whole-domain Lean theorems of the paper's verdicts of that kind "
        r"(not of these cases), run on another machine (\rv{p1.lean.host}, \rv{p1.lean.cpus} vCPUs), so not comparable "
        r"with the other columns as a speed ratio; -- no whole-domain theorem for the kind.}"
        r"\label{tab:p1kinds}",
        r"\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X r c c c c c c@{}}",
        r"\toprule",
        r"kind & claims & preregistered & rerun & checker s & z3 s & cvc5 s & Lean s \\ \midrule",
        *rows,
        r"\bottomrule",
        r"\end{tabularx}",
        r"\end{table}", ""])


def write(out: Path) -> None:
    res, lean = json.loads((out / "rerun.json").read_text()), lean_cover()
    (out / "TABLES.md").write_text(markdown(res, out, lean) + "\n")
    TEX.write_text(tex(res, lean))
