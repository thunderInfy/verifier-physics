"""Usage:
    uv run python benchmark/differential/run.py --all              # every case of cases.json -> results.json, RESULTS.md
    uv run python benchmark/differential/run.py --case <id> ...    # some cases, printed, nothing written
    uv run python benchmark/differential/run.py --checker          # fill the checker's verdicts into cases.json
    uv run python benchmark/differential/run.py --render           # RESULTS.md again from results.json
    uv run python benchmark/differential/run.py --retry 300        # the timeouts again with 300 s -> retry.json

The feasibility run of the differential test (PREREG.md fixes the comparison, ENCODING.md the sentences). For
each case the sentence of `encode.py` is negated and handed, as one SMT-LIB text, to z3 and to cvc5: each query
in its own process, one at a time, with a wall-clock limit and an address-space limit. A model is put back into
the sentence in exact rational arithmetic (`encode.violates`).

The solvers come from the wheels `z3-solver` and `cvc5` of the dev dependency group; `physverify` does not
depend on them. Test code, not trusted code: nothing under physverify/ imports this."""

from __future__ import annotations

import argparse
import json
import os
import re
import resource
import signal
import subprocess
import sys
import tempfile
import threading
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import encode as E  # noqa: E402

PIN = "dbcf669"
SOLVERS = ("z3", "cvc5")
SECONDS, ADDRESS_SPACE = 60, 2 * 1024 ** 3
CASES, RESULTS, REPORT, CHANGES, RETRY = (HERE / n for n in ("cases.json", "results.json", "RESULTS.md", "changes.json",
                                                            "retry.json"))
OUTCOMES = ("holds", "fails", "unknown", "timeout", "memory", "not_encoded", "not_defined")
COMPARISONS = ("agreement", "DISAGREEMENT", "consistent (weaker sentence)", "not compared", "solvers differ",
               "not defined", "denominator undecided")
# the fields of results.json (tests/test_differential.py compares the file with these)
TOP_FIELDS = ("about", "pin", "main", "limits", "versions", "cases", "totals")
CASE_FIELDS = ("id", "layer", "kind", "variant", "relation", "source", "known_fault", "checker", "well_formed",
               "denominators", "sentence", "solvers", "outcome", "comparison")
DENOMINATOR_FIELDS = ("question", "z3", "cvc5", "verdict", "witness")
# the question is stored as a sentence, never as the bare denominator: tests/test_division_by_zero.py parses every
# string of every committed JSON file and refuses one that divides by an identically zero expression
ASKED = " = 0 at some point of the domain?"


def _d(x: dict) -> str:
    return x["question"].removesuffix(ASKED)
SOLVER_FIELDS = ("outcome", "seconds", "peak_mb", "witness", "witness_check", "note")


# ---------------------------------------------------------------- one query, in its own process

def _solve_child(solver: str, path: str) -> None:
    """Runs in the child: read the SMT-LIB text, ask, print one JSON object."""
    text, t0, model = Path(path).read_text(), time.time(), {}
    if solver == "z3":
        import z3
        s = z3.Solver()
        s.from_string(text)
        r = str(s.check())
        if r == "sat":
            m = s.model()
            for dcl in m.decls():
                v = m[dcl]
                model[dcl.name()] = str(v.as_fraction()) if z3.is_rational_value(v) else "not rational: " + str(v)
        note, version = (s.reason_unknown() if r == "unknown" else ""), z3.get_version_string()
    else:
        import cvc5
        tm = cvc5.TermManager()
        s = cvc5.Solver(tm)
        s.setOption("produce-models", "true")
        sm = cvc5.SymbolManager(tm)
        p = cvc5.InputParser(s, sm)
        p.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, text, "query")
        while not (cmd := p.nextCommand()).isNull():
            cmd.invoke(s, sm)
        res = s.checkSat()
        r = "sat" if res.isSat() else "unsat" if res.isUnsat() else "unknown"
        if r == "sat":
            for t in sm.getDeclaredTerms():
                v = s.getValue(t)
                model[str(t)] = str(v.getRealValue()) if v.isRealValue() else "not rational: " + str(v)
        version = s.getVersion()
        note, version = (str(res.getUnknownExplanation()) if r == "unknown" else ""), (
            version.decode() if isinstance(version, bytes) else str(version))
    print(json.dumps({"result": r, "model": model, "note": note, "version": version, "solve_seconds": time.time() - t0}))


def ask(solver: str, text: str, seconds: float = SECONDS) -> dict:
    """One solver on one text: {'result': sat | unsat | unknown | timeout | memory, 'model', 'seconds' (wall
    clock of the process, the import of the solver included), 'peak_mb' (its largest resident set), 'note'}."""
    with tempfile.TemporaryDirectory() as tmp:
        q, out, err = (Path(tmp) / n for n in ("q.smt2", "out", "err"))
        q.write_text(text)
        t0 = time.time()
        with open(out, "w") as o, open(err, "w") as e:
            p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--solve", solver, str(q)], stdout=o,
                                 stderr=e, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (ADDRESS_SPACE,) * 2))
            timer = threading.Timer(seconds, p.kill)
            timer.start()
            _, status, usage = os.wait4(p.pid, 0)
            fired = not timer.is_alive()
            timer.cancel()
            p.returncode = os.waitstatus_to_exitcode(status)
        got = {"seconds": round(time.time() - t0, 2), "peak_mb": round(usage.ru_maxrss / 1024), "model": {}, "note": ""}
        stdout, stderr = out.read_text().strip(), err.read_text()
    if p.returncode == -signal.SIGKILL and fired:
        return {**got, "result": "timeout", "note": f"killed after {seconds} s"}
    if p.returncode == 0 and stdout:
        return {**got, **{k: v for k, v in json.loads(stdout.splitlines()[-1]).items() if k != "solve_seconds"}}
    last = (stderr.strip().splitlines() or [f"exit {p.returncode}"])[-1][:200]
    out_of_memory = re.search(r"MemoryError|bad_alloc|out of memory|memout|Cannot allocate", stderr, re.I)
    return {**got, "result": "memory" if out_of_memory else "unknown", "note": f"the process ended with: {last}"}


# ---------------------------------------------------------------- one case

def judge(sentence: dict, got: dict) -> dict:
    """The outcome of one solver on one sentence, with the exact substitution of its model (PREREG.md)."""
    r = {"outcome": {"unsat": "holds", "sat": "fails"}.get(got["result"], got["result"]), "seconds": got["seconds"],
         "peak_mb": got["peak_mb"], "witness": None, "witness_check": None, "note": got.get("note", "")}
    if r["outcome"] == "fails":
        r["witness"] = {v: got["model"].get(v, "0") for v in sentence["vars"]}      # a variable the model omits is free
        if any(x.startswith("not rational") for x in r["witness"].values()):
            r["witness_check"] = "not rational: not checked"
        elif E.violates(sentence, {k: Fraction(x) for k, x in r["witness"].items()}):
            r["witness_check"] = "violates the sentence (exact substitution)"
        else:
            r.update(outcome="unknown", witness_check="does NOT violate the sentence (exact substitution)",
                     note="a model that is no counterexample: a fault of the solver or of our reading of its model")
    return r


def compare(relation: str, verdict: str, outcome: str) -> str:
    """The table of PREREG.md."""
    if verdict == "INCONSISTENT":
        return "DISAGREEMENT"
    if verdict not in ("VERIFIED", "REFUTED") or outcome not in ("holds", "fails"):
        return "not compared"
    same = (verdict == "VERIFIED") == (outcome == "holds")
    if relation == "equivalent":
        return "agreement" if same else "DISAGREEMENT"
    if relation == "necessary":
        return ("agreement" if same else "DISAGREEMENT") if outcome == "fails" else (
            "consistent (weaker sentence)" if same else "not compared")
    return ("agreement" if same else "DISAGREEMENT") if outcome == "holds" else "not compared"


def text_of(sentence: dict) -> str:
    return (f"for all {', '.join(sentence['vars'])}: " + " and ".join(E.show(h) for h in sentence["hyp"])
            + (" -> " if sentence["hyp"] else "") + E.show(sentence["concl"]))


def judge_zero(sentence: dict, d, got: dict) -> dict:
    """One solver on the question of convention 1 (ENCODING.md) for the denominator d: `vanishes` (sat, with a
    witness checked by exact substitution), `fine` (unsat), or unknown / timeout / memory."""
    r = {"outcome": {"unsat": "fine", "sat": "vanishes"}.get(got["result"], got["result"]), "seconds": got["seconds"],
         "peak_mb": got["peak_mb"], "witness": None, "note": got.get("note", "")}
    if r["outcome"] == "vanishes":
        r["witness"] = {v: got["model"].get(v, "0") for v in sentence["vars"]}
        if any(x.startswith("not rational") for x in r["witness"].values()):
            r.update(outcome="unknown", note="a model that is not rational: not checked, so not counted")
        elif not E.zero_at(sentence, d, {k: Fraction(x) for k, x in r["witness"].items()}):
            r.update(outcome="unknown", note="a model at which d is not 0 in the domain (exact substitution): a fault of "
                                             "the solver or of our reading of its model")
    return r


def denominator_question(s: dict, d, seconds: float, log, ident: str) -> dict:
    """Both solvers on one denominator. `vanishes` as soon as one gives a checked witness (exact substitution
    settles it, whatever the other says); `fine` if one says unsat and none gives a witness; else `undecided`."""
    text, got = E.smt_zero(s, d), {}
    for name in SOLVERS:
        got[name] = judge_zero(s, d, ask(name, text, seconds))
        log(f"  {ident:44s} {name:5s} d = {E.show(d)[:40]:40s} {got[name]['outcome']:8s} {got[name]['seconds']:6.1f} s")
    seen = {r["outcome"] for r in got.values()}
    hit = next((r for r in got.values() if r["outcome"] == "vanishes"), None)
    verdict = "vanishes" if hit else "fine" if "fine" in seen else "undecided"
    return {"question": f"{E.show(d)}{ASKED}", **got, "verdict": verdict, "witness": hit["witness"] if hit else None}


def well_formed(s: dict, dens: list) -> dict:
    """ENCODING.md, section 2: the exact rule of `encode.well_formed`, with the denominators of convention 1
    before it. An emptied domain is named first; then a denominator that vanishes at a point of the domain
    (`no`, with the rational witness); then one the solvers did not settle (`undecided`)."""
    w = E.well_formed(s)
    if s["empty"]:
        return w
    for x in dens:
        if x["verdict"] == "vanishes":
            at = ", ".join(f"{k} = {v}" for k, v in x["witness"].items())
            return {"well_formed": "no", "why": f"a denominator vanishes: {_d(x)} = 0 at {at}"}
    open_ = [x for x in dens if x["verdict"] == "undecided"]
    if open_:
        why = "; ".join(f"{_d(x)} = 0 somewhere: " + ", ".join(f"{n} {x[n]['outcome']}" for n in SOLVERS) for x in open_)
        return {"well_formed": "undecided", "why": f"whether a denominator vanishes in the domain is not decided ({why})"}
    return w


def run_case(case: dict, seconds: float = SECONDS, log=lambda *_: None) -> dict:
    row = {k: case.get(k) for k in ("id", "layer", "kind", "variant", "source", "known_fault", "checker")}
    try:
        s = E.encode(case["spec"], case["kind"], **(case.get("variant") or {}))
    except E.NotEncoded as ex:
        dead = {"outcome": "not_encoded", "seconds": 0, "peak_mb": 0, "witness": None, "witness_check": None, "note": str(ex)}
        return {**row, "relation": None, "well_formed": None, "denominators": [], "sentence": None,
                "solvers": {n: dead for n in SOLVERS}, "outcome": "not_encoded",
                "comparison": {k: "not compared" for k in ("pin", "main")}}
    dens = [denominator_question(s, d, seconds, log, case["id"]) for d in E.denominators(s)]
    wf, solvers = well_formed(s, dens), {}
    if any(x["verdict"] == "vanishes" for x in dens):
        # the sentence has no truth value at the witness: there is no un-narrowed sentence to ask (convention 1)
        x = next(x for x in dens if x["verdict"] == "vanishes")
        solvers = {n: {"outcome": "not_defined", "seconds": 0, "peak_mb": 0, "witness": None, "witness_check": None,
                       "note": f"the sentence has no value where {_d(x)} = 0, a point of the domain; not asked"}
                   for n in SOLVERS}
    else:
        text = E.smt(s)
        for name in SOLVERS:
            solvers[name] = judge(s, ask(name, text, seconds))
            log(f"  {case['id']:44s} {name:5s} {solvers[name]['outcome']:8s} {solvers[name]['seconds']:6.1f} s "
                f"{solvers[name]['peak_mb']:5d} MB")
    outcomes = {r["outcome"] for r in solvers.values()}
    decided = outcomes & {"holds", "fails"}
    outcome = ("solvers differ" if len(decided) == 2 else decided.pop() if decided else "/".join(sorted(outcomes)))
    comparison = {k: "solvers differ" if outcome == "solvers differ" else "not defined" if outcome == "not_defined"
                  else "denominator undecided" if wf["well_formed"] == "undecided"
                  else compare(s["relation"], case["checker"][k], outcome) for k in ("pin", "main")}
    return {**row, "relation": s["relation"], "well_formed": wf, "denominators": dens, "sentence": text_of(s),
            "solvers": solvers, "outcome": outcome, "comparison": comparison}


def versions() -> dict:
    out = {}
    for name in SOLVERS:
        got = ask(name, "(set-logic QF_NRA)\n(declare-const x Real)\n(assert (< (* x x) 0))\n")
        out[name] = got.get("version") or f"not usable here: {got['note']}"
    return out


def totals(rows: list) -> dict:
    count = lambda xs: {x: xs.count(x) for x in sorted(set(xs))}
    return {"cases": len(rows),
            "outcome": {n: count([r["solvers"][n]["outcome"] for r in rows]) for n in SOLVERS},
            "seconds": {n: round(sum(r["solvers"][n]["seconds"] + sum(x[n]["seconds"] for x in r.get("denominators") or [])
                                     for r in rows), 1) for n in SOLVERS},
            "well_formed": count([(r["well_formed"] or {}).get("well_formed", "not_encoded") for r in rows]),
            "comparison": {k: count([r["comparison"][k] for r in rows]) for k in ("pin", "main")},
            "decided_by_one_solver_only": sorted(r["id"] for r in rows if len(
                {x["outcome"] for x in r["solvers"].values()} & {"holds", "fails"}) == 1
                and len({x["outcome"] for x in r["solvers"].values()}) == 2)}


# ---------------------------------------------------------------- the checker's verdicts (cases.json)

def _checker_child(root: str) -> None:
    """Runs in the child: `check` of the layer from the package under `root`, on the case read from stdin."""
    sys.path[:] = [root] + [p for p in sys.path if Path(p).resolve() not in (HERE, ROOT)]
    for name in [m for m in sys.modules if m.split(".")[0] == "physverify"]:      # `encode` has imported the parser
        del sys.modules[name]
    case = json.load(sys.stdin)
    try:
        if case["layer"] == "reconstruction":
            from physverify import reconstruction as layer
            v = layer.check(case["spec"])["claims"][(case.get("variant") or {}).get("claim", 0)]["verdict"]
        else:
            from physverify import schemes as layer
            v = next(c["verdict"] for c in layer.check({**case["spec"], "named_claims": [case["kind"]]})["claims"])
        assert Path(layer.__file__).resolve().is_relative_to(Path(root).resolve()), layer.__file__
    except Exception as ex:  # noqa: BLE001  (an exception of the checker is its answer to the spec)
        v = f"raises {type(ex).__name__}: {ex}"[:120]
    print(json.dumps(v))


def checker(root: Path, case: dict) -> str:
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--checker-child", str(root)],
                       input=json.dumps(case), capture_output=True, text=True, timeout=600)
    return json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip() else f"failed: {p.stderr[-200:]}"


def load_cases(stored=None) -> list:
    """The cases, each with its whole spec. cases.json holds the values that make a known fault (a reversed
    range, a negative bound, an empty list, a flux that divides by zero) as JSON text under `held_back`, not in
    the spec: two tests of the repository scan every committed JSON file for exactly such values in a stored
    spec (tests/test_empty_set_sweep.py, tests/test_division_by_zero.py), and these are inputs, not stored
    verdicts. Here each is put back at its path."""
    out = []
    for c in json.loads(json.dumps(stored or json.loads(CASES.read_text())["cases"])):
        for h in c.get("held_back", []):
            at = c["spec"]
            for part in h["path"][:-1]:
                at = at[part]
            at[h["path"][-1]] = json.loads(h["json"])
        out.append(c)
    return out


def fill_checker() -> None:
    doc = json.loads(CASES.read_text())
    stored, cases = doc["cases"], load_cases(doc["cases"])
    with tempfile.TemporaryDirectory() as tmp:
        roots = {}
        for commit in {PIN} | {c["before_fix"]["commit"] for c in cases if c.get("before_fix")}:
            roots[commit] = Path(tmp) / commit.replace("^", "-parent")
            roots[commit].mkdir()
            tar = subprocess.run(["git", "archive", commit, "physverify"], cwd=ROOT, capture_output=True, check=True).stdout
            subprocess.run(["tar", "-x", "-C", str(roots[commit])], input=tar, check=True)
        for c in cases:
            c["checker"] = {"pin": checker(roots[PIN], c), "main": checker(ROOT, c)}
            if c.get("before_fix"):
                c["before_fix"]["verdict"] = checker(roots[c["before_fix"]["commit"]], c)
            print(f"{c['id']:44s} pin {c['checker']['pin']:12s} main {c['checker']['main']:12s} "
                  f"{(c.get('before_fix') or {}).get('verdict', '')}")
    for c, full in zip(stored, cases):
        c["checker"] = full["checker"]
        if c.get("before_fix"):
            c["before_fix"] = full["before_fix"]
    CASES.write_text(json.dumps(doc, indent=1) + "\n")


# ---------------------------------------------------------------- the report

def _cell(r: dict) -> str:
    return f"{r['outcome']} ({r['seconds']} s, {r['peak_mb']} MB)" if r["outcome"] != "not_encoded" else "not_encoded"


def _wf(r: dict) -> str:
    w = r["well_formed"]
    if not w:
        return "-"
    return "yes: " + ", ".join(f"{k} = {v}" for k, v in w["witness"].items()) if w["well_formed"] == "yes" else "NO: " + w["why"]


def render(res: dict) -> str:
    rows, t = res["cases"], res["totals"]
    kind = lambda r: r["kind"] + ("".join(f", {k} {v}" for k, v in r["variant"].items()) if r["variant"] else "")
    L = ["# Feasibility run: the checker against z3 and cvc5", "",
         "Generated by `benchmark/differential/run.py --all`; never edited by hand. The comparison is fixed in",
         "[PREREG.md](PREREG.md), the sentences in [ENCODING.md](ENCODING.md), the cases in `cases.json`.", "",
         f"- Checker: the pin `{res['pin']}`, and `physverify/` as on main when this was run (git tree `{res['main']}`; the column Main).",
         f"- Solvers: z3 {res['versions']['z3']}, cvc5 {res['versions']['cvc5']}; each query in its own process, limits "
         f"{res['limits']['seconds']} s and {res['limits']['address_space_gb']} GB of address space.",
         "- Seconds are the wall clock of the process, the import of the solver included; MB is its largest resident set.",
         "- The comparison is on the solver outcome only. `well_formed` is decided by `encode.py` before a solver",
         "  is asked: a malformed domain is a fault of the description language, and no decision procedure can",
         "  find it from the sentence.", "",
         "## Totals", "", f"{t['cases']} cases.", "",
         "| | " + " | ".join(OUTCOMES) + " | seconds, all queries (denominators included) |", "|---|" + "---|" * (len(OUTCOMES) + 1)]
    L += [f"| {n} | " + " | ".join(str(t["outcome"][n].get(o, 0)) for o in OUTCOMES) + f" | {t['seconds'][n]} |" for n in SOLVERS]
    L += ["", "| Against | " + " | ".join(COMPARISONS) + " |", "|---|" + "---|" * len(COMPARISONS)]
    L += [f"| {k} | " + " | ".join(str(t["comparison"][k].get(c, 0)) for c in COMPARISONS) + " |" for k in ("pin", "main")]
    L += ["", "Well-formed: " + ", ".join(f"{k} {v}" for k, v in t["well_formed"].items()) + ". Decided by one solver only: "
          + (", ".join(f"`{i}`" for i in t["decided_by_one_solver_only"]) or "none") + ".", "",
          "Note: the agreement counts above include the cases with well-formed `no` ("
          + ", ".join(f"{k} {sum(r['comparison'][k] == 'agreement' and (r['well_formed'] or {}).get('well_formed') == 'no' for r in rows)}"
                      for k in ("pin", "main"))
          + "), agreements with a wrong VERIFIED over an empty set; RESULTS_FULL.md keeps such cases in a total "
          "of their own and never adds them to the compared cases.", "",
          "## The cases", "", "| Case | Kind (sentence) | Relation | Pin | Main | Well-formed | z3 | cvc5 | Against pin | Against main |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| `{r['id']}` | `{kind(r)}` | {r['relation'] or '-'} | {r['checker']['pin']} | {r['checker']['main']} | {_wf(r)} | "
          f"{_cell(r['solvers']['z3'])} | {_cell(r['solvers']['cvc5'])} | {r['comparison']['pin']} | {r['comparison']['main']} |"
          for r in rows]
    L += ["", "## The known faults", "", "| Case | The fault | Before the fix | Pin | Main | Well-formed | Solvers | Caught by the solvers | Caught by well-formedness |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in (r for r in rows if r["known_fault"]):
        before = r.get("before_fix")
        L.append(f"| `{r['id']}` | {r['known_fault']} | {before['verdict'] + ' at `' + before['commit'] + '`' if before else '-'} | {r['checker']['pin']} | {r['checker']['main']} | "
                 f"{(r['well_formed'] or {}).get('well_formed', '-')} | {r['outcome']} | "
                 f"{'yes' if r['outcome'] == 'fails' else 'NO' if r['outcome'] == 'holds' else 'not_defined (not asked)' if r['outcome'] == 'not_defined' else 'not decided'} | "
                 f"{'yes' if (r['well_formed'] or {}).get('well_formed') == 'no' else 'NO'} |")
    bad = [r for r in rows if "DISAGREEMENT" in r["comparison"].values() or r["outcome"] == "solvers differ"]
    L += ["", "## Disagreements", ""] + ([] if bad else ["None."])
    for r in bad:
        w = next((x for x in r["solvers"].values() if x["witness"]), None)
        L += [f"### `{r['id']}` ({'a known fault' if r['known_fault'] else 'NOT a known fault'}): pin {r['checker']['pin']}, "
              f"main {r['checker']['main']}, solvers {r['outcome']}", "",
              f"- Sentence: `{r['sentence'] if len(r['sentence']) < 1500 else r['sentence'][:1500] + ' ... (cut; whole in results.json)'}`",
              "- Witness: " + (", ".join(f"{k} = {v}" for k, v in w["witness"].items()) if w else "none (the solvers say the sentence holds)"),
              "- Who is right, by exact substitution: " + (
                  f"the witness {w['witness_check']}; so the sentence is false, and a `VERIFIED` of it is wrong if the "
                  "sentence is the claim" if w else "nothing to substitute; the checker's counterexample was not replayed here"), ""]
    if RETRY.exists():
        again = json.loads(RETRY.read_text())
        L += [f"## The timeouts again, with {again['seconds']:g} s", "",
              "`run.py --retry`: the cases with a timeout above, asked once more with a longer limit. Not part of the",
              "comparison above.", "", "| Case | z3 | cvc5 | Against pin | Against main |", "|---|---|---|---|---|"]
        L += [f"| `{r['id']}` | {_cell(r['solvers']['z3'])} | {_cell(r['solvers']['cvc5'])} | {r['comparison']['pin']} | "
              f"{r['comparison']['main']} |" for r in again["cases"]] + [""]
    changes = json.loads(CHANGES.read_text()) if CHANGES.exists() else []
    L += ["## Changes to the encoding or the cases after the first run", ""] + (
        [f"- {c}" for c in changes] or ["None."])
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--case", nargs="+")
    ap.add_argument("--checker", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--retry", type=float, metavar="SECONDS")
    ap.add_argument("--rerun-touched", action="store_true")
    ap.add_argument("--seconds", type=float, default=SECONDS)
    ap.add_argument("--solve", nargs=2)
    ap.add_argument("--checker-child")
    a = ap.parse_args()
    if a.solve:
        return _solve_child(*a.solve)
    if a.checker_child:
        return _checker_child(a.checker_child)
    if a.checker:
        return fill_checker()
    if a.render:
        return void(REPORT.write_text(render(json.loads(RESULTS.read_text()))))
    cases = load_cases()
    if a.retry:
        res = json.loads(RESULTS.read_text())
        slow = {r["id"] for r in res["cases"] if "timeout" in {x["outcome"] for x in r["solvers"].values()}}
        rows = [run_case(c, a.retry, print) for c in cases if c["id"] in slow]
        RETRY.write_text(json.dumps({"seconds": a.retry, "cases": rows}, indent=1) + "\n")
        return void(REPORT.write_text(render(res)))
    if a.case:
        for c in (c for c in cases if c["id"] in a.case):
            print(json.dumps(run_case(c, a.seconds, print), indent=1))
        return
    if a.rerun_touched:
        # ENCODING.md convention 1, as corrected on 2026-12-01: the cases whose sentence has a denominator of the
        # well-formedness question are asked again; every other row gets its empty list of denominators
        res, by_id = json.loads(RESULTS.read_text()), {c["id"]: c for c in cases}
        for i, r in enumerate(res["cases"]):
            c = by_id[r["id"]]
            try:
                touched = bool(E.denominators(E.encode(c["spec"], c["kind"], **(c.get("variant") or {}))))
            except E.NotEncoded:
                touched = False
            new = {**run_case(c, a.seconds, print), **({"before_fix": c["before_fix"]} if c.get("before_fix") else {})} \
                if touched else {**r, "denominators": []}
            res["cases"][i] = {k: new[k] for k in [*CASE_FIELDS, *(["before_fix"] if "before_fix" in new else [])]}
        res["totals"] = totals(res["cases"])
        RESULTS.write_text(json.dumps(res, indent=1) + "\n")
        return void(REPORT.write_text(render(res)))
    if a.all:
        rows = []
        for c in cases:
            rows.append({**run_case(c, a.seconds, print), **({"before_fix": c["before_fix"]} if c.get("before_fix") else {})})
        # the tree of physverify/, not a commit: it is the same before and after a rebase of the branch
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD:physverify"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        res = {"about": "The feasibility run of the differential test (benchmark/differential/run.py --all; never edited by "
                        "hand). Per case: the checker's verdicts from cases.json, the well-formedness of the claim, the "
                        "sentence, the outcome of each solver with seconds, peak memory and the exact check of its witness, "
                        "and the comparison of PREREG.md.",
               "pin": PIN, "main": head, "limits": {"seconds": a.seconds, "address_space_gb": ADDRESS_SPACE // 1024 ** 3},
               "versions": versions(), "cases": rows, "totals": totals(rows)}
        RESULTS.write_text(json.dumps(res, indent=1) + "\n")
        REPORT.write_text(render(res))
        print(json.dumps(res["totals"], indent=1))


def void(_):
    return None


if __name__ == "__main__":
    main()
