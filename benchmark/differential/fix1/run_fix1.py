"""Usage (PREREG_FIX1.md fixes the run):
    uv run --directory /tmp/<base> python benchmark/differential/fix1/run_fix1.py --solvers --base /tmp/<base>
        # every case of gen.cases(20261202): the checker at e91b53f (the tree /tmp/<base>), the denominator
        # questions and the sentence asked of z3 and cvc5 (run.run_case), resumable -> rows_fix1.jsonl
    uv run python benchmark/differential/fix1/run_fix1.py --retry       # the timeouts at 300 s, 60 min -> retry_fix1.jsonl
    uv run python benchmark/differential/fix1/run_fix1.py --after       # the checker of this tree -> after_fix1.jsonl
    uv run python benchmark/differential/fix1/run_fix1.py --power       # the 16 instances of power.json, this tree
    uv run python benchmark/differential/fix1/run_fix1.py --render      # results_fix1.json, RESULTS_FIX1.md

The judged run of the key-path batch. `full.py` is not edited; its logic is called (run.run_case, run.compare,
full.prediction) and the per-case row is the same with two checker columns. The solvers do not depend on the
checker, so each sentence is asked once. The checker is run in a child process per case from a given tree, and
its answer is kept with the claim's detail, so an UNKNOWN can be put in a class by its stated reason."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

FIX1 = Path(__file__).resolve().parent
HERE = FIX1.parent
sys.path.insert(0, str(HERE))
import encode as E  # noqa: E402
import full as FU  # noqa: E402
import gen as G  # noqa: E402
import run as R  # noqa: E402

SEED = 20261202                                   # fixed by the leads (PREREG_FIX1.md, section 1)
BASE = "e91b53f"
ROWS, RETRY, AFTER, POWER_AFTER = (FIX1 / n for n in ("rows_fix1.jsonl", "retry_fix1.jsonl", "after_fix1.jsonl",
                                                       "power_after_fix1.json"))
OUT, REPORT = FIX1 / "results_fix1.json", FIX1 / "RESULTS_FIX1.md"
PARTIAL = FIX1 / "partial_domain.json"           # partial_domain.py: the spellings the later rule moves (in-sample)
BASE_DETAILS = FIX1 / "base_details_fix1.jsonl"
ROOT = HERE.parents[1]                            # the tree this file is in: the checker after the fix


def cases() -> list:
    return G.cases(SEED)


# ---------------------------------------------------------------- the checker, with its reason

def _checker_child(root: str) -> None:
    """In the child: the verdict and detail of the case's claim, from the package under `root`."""
    sys.path[:] = [root] + [p for p in sys.path if Path(p).resolve() not in (HERE, FIX1, ROOT)]
    for name in [m for m in sys.modules if m.split(".")[0] == "physverify"]:
        del sys.modules[name]
    case = json.load(sys.stdin)
    try:
        from physverify import schemes as layer
        assert Path(layer.__file__).resolve().is_relative_to(Path(root).resolve()), layer.__file__
        rep = layer.check({**case["spec"], "named_claims": [case["kind"]]})
        v = next(c for c in rep["claims"])
        used = {e["check"] for e in v.get("evidence", [])}
        rows = [f"{r['check']} {r['status']}: {r['detail']}"[:600] for r in rep["checks"] if r["check"] in used]
        out = {"verdict": v["verdict"], "detail": " || ".join([str(v.get("detail", ""))[:1000]] + rows)[:3000],
               "with_rows": True}
    except Exception as ex:  # noqa: BLE001  (an exception of the checker is its answer to the spec)
        out = {"verdict": f"raises {type(ex).__name__}: {ex}"[:120], "detail": ""}
    print(json.dumps(out))


def checker(root: Path, case: dict) -> dict:
    t0 = time.time()
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--checker-child", str(root)],
                       input=json.dumps(case), capture_output=True, text=True, timeout=600)
    got = (json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip()
           else {"verdict": f"failed: {p.stderr[-200:]}", "detail": ""})
    return {**got, "seconds": round(time.time() - t0, 2)}


def _done(path: Path) -> dict:
    return FU._done(path)


# ---------------------------------------------------------------- the run

def run_solvers(base: Path) -> None:
    done, cs = _done(ROWS), cases()
    print(f"{len(done)} of {len(cs)} cases already in {ROWS.name}", flush=True)
    for c in cs:
        if c["id"] in done:
            continue
        t0 = time.time()
        old = checker(base, c)
        r = R.run_case({**c, "checker": {"pin": "not run", "main": old["verdict"]}}, R.SECONDS,
                       lambda s: print(s, flush=True))
        row = {"id": c["id"], "kind": c["kind"], "variant": c["variant"], "purpose": c["purpose"], "axes": c["axes"],
               "perturbed": c["perturbed"], "expected": c["expected"], **FU.describe(c),
               "checker_base": old, "relation": r["relation"], "well_formed": r["well_formed"],
               "denominators": r["denominators"], "sentence": r["sentence"], "solvers": r["solvers"],
               "outcome": r["outcome"], "comparison_base": r["comparison"]["main"],
               "prediction": FU.prediction(c, r["outcome"]), "wall_seconds": round(time.time() - t0, 2)}
        with ROWS.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{row['id']:52s} checker {old['verdict']:10s} outcome {row['outcome']:16s} "
              f"{row['comparison_base']:28s} {row['wall_seconds']:7.1f} s", flush=True)


def retry() -> None:
    """full.py's retry on these rows: the solver(s) that timed out, once more at 300 s, in case order, until the
    60 minutes are spent. Reported apart; no count of the main table changes."""
    rows, done, by_id = _done(ROWS), _done(RETRY), {c["id"]: c for c in cases()}
    t0 = time.time() - sum(r.get("wall_seconds", 0) for r in done.values())
    for i, r in rows.items():
        slow = [n for n in R.SOLVERS if r["solvers"][n]["outcome"] == "timeout"]
        if not slow or i in done:
            continue
        if time.time() - t0 > FU.RETRY_BUDGET:
            out = {"id": i, "retried": False, "why": f"the {FU.RETRY_BUDGET} s budget was spent"}
        else:
            s, t1 = E.encode(by_id[i]["spec"], r["kind"], **r["variant"]), time.time()
            text = E.smt(s)
            got = {n: R.judge(s, R.ask(n, text, FU.RETRY_SECONDS)) for n in slow}
            out = {"id": i, "retried": True, "solvers": got, "wall_seconds": round(time.time() - t1, 2)}
            for n in slow:
                print(f"{i:52s} {n:5s} {got[n]['outcome']:8s} {got[n]['seconds']:7.1f} s", flush=True)
        with RETRY.open("a") as f:
            f.write(json.dumps(out) + "\n")


def run_after() -> None:
    done, cs = _done(AFTER), cases()
    for c in cs:
        if c["id"] in done:
            continue
        got = checker(ROOT, c)
        with AFTER.open("a") as f:
            f.write(json.dumps({"id": c["id"], "checker_after": got}) + "\n")
        print(f"{c['id']:52s} {got['verdict']:12s} {got['seconds']:6.1f} s", flush=True)


def refresh_base(base: Path) -> None:
    """The rows written before the checker child returned the evidence rows' details (the first cases of the
    run): the e91b53f checker asked again for its detail only (deterministic), into base_details_fix1.jsonl.
    `build` checks that the verdict is the same and takes the detail from there."""
    rows, done, by_id = _done(ROWS), _done(BASE_DETAILS), {c["id"]: c for c in cases()}
    for i, r in rows.items():
        if r["checker_base"].get("with_rows") or i in done:
            continue
        got = checker(base, by_id[i])
        with BASE_DETAILS.open("a") as f:
            f.write(json.dumps({"id": i, "checker_base": got}) + "\n")
        print(f"{i:52s} {got['verdict']}", flush=True)


def run_power() -> None:
    """Bar (d): each fault instance of power.json, its input rebuilt by power.faults(), asked of the checker of
    this tree; compared with the solver outcome stored in power.json."""
    import power as PW
    stored = json.loads((HERE / "power.json").read_text())["entries"]
    by = {(e["row"], e["fix"], e["input"], e["kind"], json.dumps(e["variant"], sort_keys=True)): e for e in stored}
    out = []
    for f in PW.faults():
        for label, spec in f["inputs"]:
            spec = spec(f["fix"] + "^") if callable(spec) else spec
            rec = "reconstruction" in spec
            for kind, variant in ([("cell_average_max_principle", {})] if rec else PW.SCHEME_KINDS):
                e = by.get((f["row"], f["fix"], label, kind, json.dumps(variant, sort_keys=True)))
                if e is None or not e.get("instance"):
                    continue
                case = {"layer": "reconstruction" if rec else "schemes", "kind": kind, "variant": variant,
                        "spec": spec}
                now = R.checker(ROOT, case)
                comp = (R.compare(e["relation"], now, e["outcome"]) if e["outcome"] in ("holds", "fails")
                        else "not compared")
                out.append({"row": f["row"][:80], "fix": f["fix"], "input": label, "kind": kind, "variant": variant,
                            "before_fix": e["checker"]["before_fix"], "main_e91b53f": e["checker"]["main"],
                            "after": now, "solvers": e["outcome"],
                            "well_formed": (e["well_formed"] or {}).get("well_formed"),
                            "outcome_word": e["outcome_word"], "after_against_solvers": comp})
                print(f"{f['fix']} {kind:32s} before {e['checker']['before_fix']:10s} after {now:10s} {comp}",
                      flush=True)
    POWER_AFTER.write_text(json.dumps({"about": "run_fix1.py --power: the fault instances of power.json, with the "
                                                "checker of this branch (never edited by hand)", "entries": out},
                                      indent=1) + "\n")


# ---------------------------------------------------------------- classes and comparisons

def comparison(row: dict, verdict: str) -> str:
    """run.run_case's comparison for a given checker verdict."""
    if row["outcome"] == "solvers differ":
        return "solvers differ"
    if row["outcome"] == "not_defined":
        return "not defined"
    if (row["well_formed"] or {}).get("well_formed") == "undecided":
        return "denominator undecided"
    if row["relation"] is None:
        return "not compared"
    return R.compare(row["relation"], verdict, row["outcome"])


C_MARKS = ("witness not confirmed by replay", "not counted as a refutation: the spec divides by")
PAIR_MARKS = ("not an entropy pair", "eta'' >= 0", "ill-posed: entropy pair")


def unknown_class(row: dict, ans: dict) -> str:
    """PREREG_FIX1.md (b): the class of an UNKNOWN by its stated reason."""
    d = ans["detail"]
    if any(m in d for m in C_MARKS):
        return "C"
    if any(m in d for m in PAIR_MARKS):
        return "pair-invalid"
    if row["kind"] == "entropy_stable_tadmor":
        return "A"
    return "other"


def solvers_did_better(row: dict, verdict: str) -> bool:
    """report.py's group 'the checker said UNKNOWN': compared, not compared, checker undecided, solvers decided
    an equivalent sentence. MALFORMED (ill-posed input, with a witness: a well-formedness no) is not in this group:
    the checker did not fail to decide, it said the input breaks the contract; it is counted under (c)."""
    return (row["purpose"] == "compare" and comparison(row, verdict) == "not compared"
            and verdict not in ("VERIFIED", "REFUTED", MALFORMED) and row["outcome"] in ("holds", "fails")
            and row["relation"] == "equivalent")


MALFORMED = "MALFORMED"   # physverify/core.py: "input violates the contract; not a verdict on physics"


def ill_posed_pair(ans: dict) -> bool:
    return ans["verdict"] == MALFORMED and "ill-posed: entropy pair" in ans["detail"] and "witness" in ans["detail"]


def overlap() -> dict:
    """Cases of this seed whose spec, kind and variant the full run (seed 20261201) also drew, and how many of
    those are among the full run's UNKNOWN cases where the solvers decided an equivalent sentence."""
    key = lambda c: json.dumps([c["kind"], c["variant"], c["spec"]], sort_keys=True)  # noqa: E731
    full = {key(c): c["id"] for c in G.cases(G.SEED)}
    full_rows = FU._done(HERE / "full_rows.jsonl")
    the20 = {i for i, r in full_rows.items() if r["purpose"] == "compare" and r["comparison"] == "not compared"
             and r["checker"] not in ("VERIFIED", "REFUTED") and r["outcome"] in ("holds", "fails")
             and r["relation"] == "equivalent"}
    ours = [c for c in cases() if c["purpose"] == "compare"]
    same = [c for c in ours if key(c) in full]
    return {"the_20": len(the20), "compared_cases_also_in_the_full_run": len(same),
            "also_in_the_full_run": sorted(c["id"] for c in same),
            "of_which_among_the_20": sorted(c["id"] for c in same if full[key(c)] in the20)}


def build() -> dict:
    rows, after, rt, details = _done(ROWS), _done(AFTER), _done(RETRY), _done(BASE_DETAILS)
    cs = cases()
    missing = [c["id"] for c in cs if c["id"] not in rows or c["id"] not in after]
    missing += [i for i, r in rows.items() if not r["checker_base"].get("with_rows") and i not in details]
    if missing:
        raise SystemExit(f"{len(missing)} cases have no row (or no e91b53f detail) yet: {missing[:5]}")
    out = []
    for c in cs:
        r = {**rows[c["id"]], "checker_after": after[c["id"]]["checker_after"]}
        if not r["checker_base"].get("with_rows"):
            again = details[c["id"]]["checker_base"]
            assert again["verdict"] == r["checker_base"]["verdict"], c["id"]
            r["checker_base"] = {**r["checker_base"], "detail": again["detail"], "with_rows": True}
        r["comparison_after"] = comparison(r, r["checker_after"]["verdict"])
        assert r["comparison_base"] == comparison(r, r["checker_base"]["verdict"]), c["id"]
        for col in ("base", "after"):
            ans = r[f"checker_{col}"]
            r[f"class_{col}"] = unknown_class(r, ans) if solvers_did_better(r, ans["verdict"]) else None
        out.append(r)
    ov = overlap()
    seen = set(ov["also_in_the_full_run"])
    for r in out:
        r["in_the_full_run"] = r["id"] in seen
    return {"rows": out, "retry": [rt[i] for i in sorted(rt)], "totals": totals(out, rt), "overlap": ov}


def totals(rows: list, rt: dict) -> dict:
    comp = [r for r in rows if r["purpose"] == "compare"]
    emp = [r for r in rows if r["purpose"] != "compare"]
    word = lambda v: v if v.isupper() else v.split(":")[0]  # noqa: E731
    t = {"cases": len(rows), "compared": len(comp), "emptying": len(emp),
         "compared_out_of_sample": sum(not r["in_the_full_run"] for r in comp)}
    for col in ("base", "after"):
        t[col] = {
            "verdicts_compared": dict(sorted(Counter(word(r[f"checker_{col}"]["verdict"]) for r in comp).items())),
            "verdicts_emptying": dict(sorted(Counter(word(r[f"checker_{col}"]["verdict"]) for r in emp).items())),
            "comparison": dict(sorted(Counter(r[f"comparison_{col}"] for r in comp).items())),
            "disagreements": sorted(r["id"] for r in comp if r[f"comparison_{col}"] == "DISAGREEMENT"
                                    or r[f"checker_{col}"]["verdict"] == "INCONSISTENT"),
            "unknown_solvers_decided": dict(sorted(Counter(r[f"class_{col}"] for r in comp if r[f"class_{col}"]).items())),
            # PREREG_FIX1.md (b) on the out-of-sample subset (the leads, after the prereg): the compared cases whose
            # spec, kind and variant the full run (seed 20261201) did not draw
            "unknown_solvers_decided_out_of_sample": dict(sorted(Counter(
                r[f"class_{col}"] for r in comp if r[f"class_{col}"] and not r["in_the_full_run"]).items())),
            "unknown_compared_by_class": dict(sorted(Counter(
                unknown_class(r, r[f"checker_{col}"]) for r in comp
                if r[f"checker_{col}"]["verdict"] not in ("VERIFIED", "REFUTED", MALFORMED)).items())),
            "unknown_compared_by_class_out_of_sample": dict(sorted(Counter(
                unknown_class(r, r[f"checker_{col}"]) for r in comp if not r["in_the_full_run"]
                and r[f"checker_{col}"]["verdict"] not in ("VERIFIED", "REFUTED", MALFORMED)).items())),
            "ill_posed_pair_with_witness": sum(ill_posed_pair(r[f"checker_{col}"]) for r in comp),
            "malformed_compared": sorted(r["id"] for r in comp if r[f"checker_{col}"]["verdict"] == MALFORMED),
            "malformed_emptying": sorted(r["id"] for r in emp if r[f"checker_{col}"]["verdict"] == MALFORMED),
            "checker_seconds": round(sum(r[f"checker_{col}"]["seconds"] for r in rows), 1)}
    t["moved"] = sorted(r["id"] for r in rows if r["checker_base"]["verdict"] != r["checker_after"]["verdict"])
    t["retry"] = {"retried": sum(1 for x in rt.values() if x.get("retried")),
                  "not_retried": sum(1 for x in rt.values() if not x.get("retried"))}
    return t


# ---------------------------------------------------------------- the report

def render(res: dict) -> str:
    t, rows = res["totals"], res["rows"]
    b, a = t["base"], t["after"]
    pw = json.loads(POWER_AFTER.read_text()) if POWER_AFTER.exists() else {"entries": []}
    cls = ("A", "C", "pair-invalid", "other")
    L = ["# Fix 1: the judged run", "",
         "Generated by `benchmark/differential/fix1/run_fix1.py --render` from `rows_fix1.jsonl`, `after_fix1.jsonl`,",
         "`retry_fix1.jsonl` and `power_after_fix1.json`; never edited by hand. Fixed beforehand by",
         "[PREREG_FIX1.md](PREREG_FIX1.md). The column **e91b53f** is the checker of main when the branch started",
         "(run from a git worktree of that commit); **after** is the checker of the branch's head when the run was",
         "made. Each sentence was asked of the solvers once (60 s, 2 GB per query); both columns are compared with",
         "the same outcome.", "",
         f"{t['cases']} cases of `gen.cases({SEED})`: {t['compared']} compared, {t['emptying']} emptying spellings. "
         f"{res['overlap']['compared_cases_also_in_the_full_run']} of the compared cases are specs (with kind and "
         f"variant) the full run also drew; {len(res['overlap']['of_which_among_the_20'])} of those are among the "
         f"{res['overlap']['the_20']} UNKNOWN cases of the full run where the solvers decided.", "",
         "## The bars", "",
         f"(a) Disagreements after the fix: {len(a['disagreements'])} "
         f"({', '.join(a['disagreements']) or 'none'}); at e91b53f: {len(b['disagreements'])}. "
         f"**{'met' if not a['disagreements'] else 'NOT met'}**.", "",
         "(b) Compared cases where the checker says UNKNOWN (or another undecided answer) and the solvers decide an",
         "equivalent sentence, by class of the checker's stated reason. Twice: on the "
         f"**{t['compared_out_of_sample']} out-of-sample cases** (compared cases whose spec, kind and variant the "
         "full run did not draw; the judgment of the fix) and on all "
         f"{t['compared']} compared cases (context). The {res['overlap']['compared_cases_also_in_the_full_run']} "
         "cases left out of the first table are listed at the end"
         + (f"; {len(res['overlap']['of_which_among_the_20'])} of them ("
            + ", ".join(f"`{i}`" for i in res['overlap']['of_which_among_the_20'])
            + ") are specs of the 20 cases the investigation read (FLAGGED)." if res['overlap']['of_which_among_the_20']
            else "; none of them is a spec of the 20 cases the investigation read."), ""]
    for label, key in (("out of sample", "unknown_solvers_decided_out_of_sample"), ("all compared cases", "unknown_solvers_decided")):
        L += [f"| Class ({label}) | e91b53f | after | change |", "|---|---|---|---|"]
        for k in cls:
            x, y = b[key].get(k, 0), a[key].get(k, 0)
            L.append(f"| {k} | {x} | {y} | {y - x:+d} |")
        sb, sa = sum(b[key].values()), sum(a[key].values())
        L += [f"| all | {sb} | {sa} | {sa - sb:+d} |", ""]
    L += ["Every UNKNOWN (or other undecided answer) of the checker on the compared cases, whatever the solvers "
          "said, by the same classes: out of sample, e91b53f "
          + (", ".join(f"{k} {v}" for k, v in b["unknown_compared_by_class_out_of_sample"].items()) or "none")
          + "; after " + (", ".join(f"{k} {v}" for k, v in a["unknown_compared_by_class_out_of_sample"].items()) or "none")
          + ". All compared cases: e91b53f " + (", ".join(f"{k} {v}" for k, v in b["unknown_compared_by_class"].items()) or "none")
          + "; after " + (", ".join(f"{k} {v}" for k, v in a["unknown_compared_by_class"].items()) or "none") + ".", "",
          f"(c) Compared cases where the checker after the fix answers that the entropy pair is ill-posed, with an "
          f"exact witness: {a['ill_posed_pair_with_witness']} (e91b53f: {b['ill_posed_pair_with_witness']}). The "
          "checker after the fix says MALFORMED (the verdict of physverify/core.py for input that breaks the "
          "contract; never UNKNOWN, which is kept for what it could not decide) on "
          f"{len(a['malformed_compared'])} compared cases and {len(a['malformed_emptying'])} emptying spellings "
          f"(e91b53f: {len(b['malformed_compared'])} and {len(b['malformed_emptying'])}).", "",
          f"(d) The fault instances of power.json asked of the checker after the fix: {len(pw['entries'])}; "
          f"with no disagreement against the solvers' stored outcome: "
          f"{sum(e['after_against_solvers'] != 'DISAGREEMENT' for e in pw['entries'])}. The table's own column "
          "(caught by the solvers or by well-formedness) reads the verdict BEFORE each fix and does not change.", "",
          "(e), (f), (g): not from this run; see the branch report and the tests named there.", "",
          "## Comparison, both columns", "",
          "| | " + " | ".join(R.COMPARISONS) + " |", "|---|" + "---|" * len(R.COMPARISONS)]
    L += [f"| {lab} | " + " | ".join(str(t[col]["comparison"].get(c, 0)) for c in R.COMPARISONS) + " |"
          for lab, col in (("e91b53f", "base"), ("after", "after"))]
    L += ["", "Checker verdicts, compared cases: e91b53f " + ", ".join(f"{k} {v}" for k, v in b["verdicts_compared"].items())
          + "; after " + ", ".join(f"{k} {v}" for k, v in a["verdicts_compared"].items()) + ".",
          "Emptying spellings: e91b53f " + ", ".join(f"{k} {v}" for k, v in b["verdicts_emptying"].items())
          + "; after " + ", ".join(f"{k} {v}" for k, v in a["verdicts_emptying"].items()) + ".",
          f"Checker seconds, all cases: e91b53f {b['checker_seconds']}, after {a['checker_seconds']}.", ""]
    if PARTIAL.exists():
        pd = [x for x in json.loads(PARTIAL.read_text())["b"] if x["run"].startswith("judged run")]
        moved = [x["id"] for x in pd if x["stored"] == "UNKNOWN" and "MALFORMED" in x["after"].values()]
        L += ["## After the run: the partial-domain rule (IN-SAMPLE)", "",
              f"The {len(pd)} emptying spellings `times uR/uR` ({', '.join(f'`{i}`' for i in moved)}) are UNKNOWN in "
              "the column **after** above, which is the checker when the run was made. The partial-domain rule added "
              f"later (2026-12-01; [PARTIAL_DOMAIN.md](PARTIAL_DOMAIN.md)) answers {len(moved)} of them MALFORMED, "
              "with the state uR = 0 as the witness. IN-SAMPLE: the rule was chosen after these cases (and the 6 of "
              "the full run, seed 20261201) were seen, so they are no test of it; the counts above are the run's and "
              "are not changed. None of them is a compared case, so the out-of-sample judgment (bars (a) and (b)) "
              "does not move.", ""]
    L += ["## Every case whose verdict moved", "",
          "| Case | Kind | Solvers | e91b53f | after | Comparison e91b53f -> after | Reason after |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["checker_base"]["verdict"] != r["checker_after"]["verdict"]:
            why = r["checker_after"]["detail"].replace("|", "/").replace("\n", " ")[:160]
            L.append(f"| `{r['id']}` | `{r['kind']}` | {r['outcome']} | {r['checker_base']['verdict']} | "
                     f"{r['checker_after']['verdict']} | {r['comparison_base']} -> {r['comparison_after']} | {why} |")
    L += ["", "## The UNKNOWN cases the solvers decided, after the fix", "",
          "| Case | Class | Solvers | Reason |", "|---|---|---|---|"]
    for r in rows:
        if r["class_after"]:
            L.append(f"| `{r['id']}` | {r['class_after']} | {r['outcome']} | "
                     f"{r['checker_after']['detail'].replace('|', '/').replace(chr(10), ' ')[:200]} |")
    L += ["", "## The compared cases the full run also drew (left out of the out-of-sample table)", "",
          ", ".join(f"`{i}`" + (" (FLAGGED: a spec of the 20)" if i in res["overlap"]["of_which_among_the_20"] else "")
                    for i in res["overlap"]["also_in_the_full_run"]) or "None."]
    rt = res["retry"]
    L += ["", "## The timeouts again, at 300 s (not part of the counts above)", "",
          f"{t['retry']['retried']} cases retried, {t['retry']['not_retried']} not (budget spent)." if rt else "No timeouts."]
    for x in rt:
        if x.get("retried"):
            L.append(f"- `{x['id']}`: " + ", ".join(f"{n} {s['outcome']} ({s['seconds']} s)" for n, s in x["solvers"].items()))
    return "\n".join(L) + "\n"


def write() -> None:
    res = build()
    OUT.write_text(json.dumps({"about": "run_fix1.py --render (never edited by hand): per case the solver outcome "
                                        "and the checker at e91b53f and after the fix", "seed": SEED, "base": BASE,
                               "limits": {"seconds": R.SECONDS, "address_space_gb": R.ADDRESS_SPACE // 1024 ** 3},
                               "totals": res["totals"], "overlap": res["overlap"],
                               "rows": [{k: r[k] for k in ("id", "kind", "variant", "purpose", "perturbed", "expected",
                                                           "relation", "outcome", "checker_base", "checker_after",
                                                           "comparison_base", "comparison_after", "class_base",
                                                           "class_after", "prediction", "in_the_full_run")}
                                        for r in res["rows"]],
                               "retry": res["retry"]}, indent=1) + "\n")
    REPORT.write_text(render(res))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--solvers", action="store_true")
    ap.add_argument("--base")
    ap.add_argument("--retry", action="store_true")
    ap.add_argument("--refresh-base", action="store_true")
    ap.add_argument("--after", action="store_true")
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--checker-child")
    a = ap.parse_args()
    if a.checker_child:
        return _checker_child(a.checker_child)
    if a.solvers:
        run_solvers(Path(a.base))
        return retry()
    if a.retry:
        return retry()
    if a.refresh_base:
        return refresh_base(Path(a.base))
    if a.after:
        return run_after()
    if a.power:
        return run_power()
    if a.render:
        return write()


if __name__ == "__main__":
    main()
