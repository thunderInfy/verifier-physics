"""The differential test of the scheme checker against two decision procedures (benchmark/differential/):
the encoder imports nothing of the checker but the parser, three tiny sentences are what a hand writes, the
results file has the fields the runner declares, and one live query of each solver on the smallest case (skipped
where the wheel is not installed)."""

import ast
import importlib.util
import json
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIFF = ROOT / "benchmark" / "differential"


def _load(name):
    sys.path.insert(0, str(DIFF))
    try:
        spec = importlib.util.spec_from_file_location(f"differential_{name}", DIFF / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(DIFF))


E, R = _load("encode"), _load("run")
UPWIND = {"pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}}


def _text(spec, kind, **variant):
    s = E.encode(spec, kind, **variant)
    return [E.show(h) for h in s["hyp"]], E.show(s["concl"])


def test_the_encoder_imports_only_the_parser_from_the_package():
    """ENCODING.md: the parser is the one shared step. Every import of encode.py, wherever it stands."""
    tree, seen = ast.parse((DIFF / "encode.py").read_text()), []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            seen += [(a.name, None) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            seen += [(node.module, a.name) for a in node.names]
            assert node.level == 0
    assert sorted(seen) == [("fractions", "Fraction"), ("physverify.expr", "parse")]
    src = (DIFF / "encode.py").read_text()
    assert "__import__" not in src and "importlib" not in src


def test_three_sentences_written_out_by_hand():
    # 1. upwind, positive for nu in [0, 1]: H = u0 - lam*(a*u0 - a*um1), a = 1
    hyp, concl = _text({**UPWIND, "claims": {"positive_cfl": ["0", "1"]}}, "positive_under_cfl")
    assert hyp == ["(0 <= nu)", "(nu <= 1)", "(nu = (1 * lam))", "(0 <= um1)", "(0 <= u0)"]
    assert concl == "((0 <= (u0 - (lam * ((1 * u0) - (1 * um1))))) and ((1 * w) = (1 * w)))"
    # 2. the same scheme as an update, the local maximum principle on [0, 1/2]
    spec = {"pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"update": "u0 - a*lam*(u0 - um1)"},
            "claims": {"tvd_cfl": ["0", "1/2"]}}
    hyp, concl = _text(spec, "local_max_principle_under_cfl")
    assert hyp == ["(0 <= nu)", "(nu <= 1/2)", "(nu = (1 * lam))", "(m <= um1)", "(um1 <= M)", "(m <= u0)", "(u0 <= M)"]
    assert concl == ("((m <= (u0 - ((1 * lam) * (u0 - um1)))) and ((u0 - ((1 * lam) * (u0 - um1))) <= M)"
                     " and ((1 * w) = (1 * w)))")
    # 3. Burgers, upwind update, monotone under lam*abs(f'(u)) <= 1/2, f'(u) = u written by the product rule
    spec = {"pde": {"flux": "u^2/2"}, "scheme": {"update": "u0 - lam*(u0^2/2 - um1^2/2)"}, "claims": {"monotone_cfl": "1/2"}}
    hyp, concl = _text(spec, "monotone_under_cfl")
    df = lambda x: f"(((1 * {x}) + ({x} * 1)) / 2)"
    assert hyp == ["(0 < lam)"] + [f"((lam * abs({df(x)})) <= 1/2)" for x in ("um1", "u0", "t")]
    H = lambda m, z: f"({z} - (lam * ((({z} * {z}) / 2) - (({m} * {m}) / 2))))"
    assert concl == (f"(((t < um1) or ({H('um1', 'u0')} <= {H('t', 'u0')}))"
                     f" and ((t < u0) or ({H('um1', 'u0')} <= {H('um1', 't')})))")


def test_the_three_readers_agree_on_a_small_sentence():
    """`truth` at exact points against the hand-written sentence 1 above, and the SMT-LIB text of its negation."""
    s = E.encode({**UPWIND, "claims": {"positive_cfl": ["0", "101/100"]}}, "positive_under_cfl")
    pt = dict(nu=Q(101, 100), lam=Q(101, 100), w=Q(0), um1=Q(0), u0=Q(1))
    assert E.violates(s, pt)                                   # u0 - lam*(u0 - um1) = -1/100
    assert not E.violates(s, {**pt, "nu": Q(1), "lam": Q(1)})
    assert not E.violates(s, {**pt, "lam": Q(1)})              # nu != a*lam: outside the domain
    assert E.smt(s).splitlines() == [
        "(set-logic QF_NRA)", "(declare-const nu Real)", "(declare-const lam Real)", "(declare-const w Real)",
        "(declare-const um1 Real)", "(declare-const u0 Real)", "(assert (<= 0 nu))", "(assert (<= nu (/ 101 100)))",
        "(assert (= nu (* 1 lam)))", "(assert (<= 0 um1))", "(assert (<= 0 u0))",
        "(assert (not (and (<= 0 (- u0 (* lam (- (* 1 u0) (* 1 um1))))) (= (* 1 w) (* 1 w)))))"]


def test_abs_and_division_become_case_splits_and_defining_equations():
    s = {"vars": ["x", "y"], "hyp": [], "concl": ("<=", ("abs", "x"), ("/", "x", "y"))}
    assert E.smt(s).splitlines()[1:] == [
        "(declare-const x Real)", "(declare-const y Real)", "(declare-const aux0 Real)", "(declare-const aux1 Real)",
        "(assert (or (and (>= x 0) (= aux0 x)) (and (<= x 0) (= aux0 (- x)))))",
        "(assert (and (distinct y 0) (= (* aux1 y) x)))", "(assert (not (<= aux0 aux1)))"]
    assert E.violates(s, {"x": Q(-1), "y": Q(2)}) and not E.violates(s, {"x": Q(1), "y": Q(1)})
    assert not E.violates(s, {"x": Q(1), "y": Q(0)})           # no value at y = 0: not a point of the domain


def test_well_formedness_is_decided_without_a_solver_and_names_the_empty_domain():
    wf = lambda claims, kind: E.well_formed(E.encode({**UPWIND, "claims": claims}, kind))
    assert wf({"positive_cfl": ["0", "1"]}, "positive_under_cfl")["well_formed"] == "yes"
    assert wf({"positive_cfl": ["1", "0"]}, "positive_under_cfl") == {
        "well_formed": "no", "why": "the range [1, 0] of claims.positive_cfl has lo > hi: no nu"}
    assert wf({"monotone_cfl": "-1"}, "monotone_under_cfl")["well_formed"] == "no"
    assert wf({"monotone_cfl": "1"}, "monotone_under_cfl")["well_formed"] == "yes"
    # the witness is a member: it satisfies every hypothesis, exactly
    s = E.encode({**UPWIND, "claims": {"monotone_cfl": "1/3"}}, "monotone_under_cfl")
    assert E.member(s, {k: Q(v) for k, v in E.well_formed(s)["witness"].items()})


def test_a_denominator_in_a_state_is_a_well_formedness_question_and_one_in_lam_alone_narrows():
    """ENCODING.md, convention 1 (2026-12-01): which denominators are asked, the existential text, the exact
    check of a witness. Two tiny specs: upwind times uR/uR (uR = 0 is a state of the domain) and upwind plus
    (uR - uL)/(1 + uR^2) (the denominator is >= 1)."""
    claims = {"positive_cfl": ["0", "1"]}
    vanish = E.encode({**UPWIND, "scheme": {"numerical_flux": "a*uL*(uR/uR)"}, "claims": claims}, "positive_under_cfl")
    assert [E.show(d) for d in E.denominators(vanish)] == ["up1", "u0"]
    assert E.smt_zero(vanish, "u0").splitlines()[-1] == "(assert (= u0 0))"
    pt = dict(nu=Q(1, 2), lam=Q(1, 2), w=Q(0), um1=Q(1), u0=Q(0), up1=Q(2))
    assert E.zero_at(vanish, "u0", pt) and not E.zero_at(vanish, "u0", {**pt, "u0": Q(1)})
    assert not E.zero_at(vanish, "u0", {**pt, "um1": Q(-1)})            # um1 < 0: not a point of the domain
    never = E.encode({**UPWIND, "scheme": {"numerical_flux": "a*uL + (uR - uL)/(1 + uR^2)"}, "claims": claims},
                     "positive_under_cfl")
    assert [E.show(d) for d in E.denominators(never)] == ["(1 + (up1 * up1))", "(1 + (u0 * u0))"]
    lf = E.encode({**UPWIND, "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"}, "claims": claims},
                  "positive_under_cfl")
    assert E.denominators(lf) == []                                      # 2*lam: the step ratio, narrowed
    # the combination: a vanishing denominator makes the claim malformed with the witness; an open one, undecided
    hit = {"question": "u0" + R.ASKED, "z3": {"outcome": "vanishes"}, "cvc5": {"outcome": "timeout"}, "verdict": "vanishes",
           "witness": {"u0": "0"}}
    assert R.well_formed(vanish, [hit]) == {"well_formed": "no", "why": "a denominator vanishes: u0 = 0 at u0 = 0"}
    open_ = {**hit, "z3": {"outcome": "unknown"}, "verdict": "undecided", "witness": None}
    assert R.well_formed(vanish, [open_])["well_formed"] == "undecided"
    assert R.well_formed(never, [{**open_, "verdict": "fine"}])["well_formed"] == "yes"


def test_the_harten_sentence_quantifies_the_upwind_side_also_when_the_update_does_not_read_it():
    """Found by the full run (case g224): an update that does not read u_{i-1} left um1 free in D = u0 - um1."""
    s = E.encode({**UPWIND, "scheme": {"numerical_flux": "a*uR"}, "claims": {"tvd_cfl": ["0", "1"]}}, "tvd_under_cfl",
                 sentence="harten_upwind")
    assert s["vars"] == ["nu", "lam", "w", "um1", "u0", "up1"]
    assert E.violates(s, dict(nu=Q(1, 2), lam=Q(1, 2), w=Q(0), um1=Q(0), u0=Q(0), up1=Q(1)))   # D = 0, G != 0


def test_what_is_not_encoded_says_so():
    for spec, kind in (({**UPWIND, "claims": {}}, "converges_order_p"),
                       ({**UPWIND, "scheme": {"numerical_flux": "a*uL + sin(uL)"}, "claims": {"positive_cfl": ["0", "1"]}}, "positive_under_cfl"),
                       ({**UPWIND, "claims": {}}, "positive_under_cfl")):
        with pytest.raises(E.NotEncoded):
            E.encode(spec, kind)


def test_the_comparison_table_of_the_preregistration():
    c = R.compare
    assert [c("equivalent", v, o) for v, o in (("VERIFIED", "holds"), ("REFUTED", "fails"), ("VERIFIED", "fails"),
                                               ("REFUTED", "holds"))] == ["agreement", "agreement", "DISAGREEMENT", "DISAGREEMENT"]
    assert [c("necessary", v, o) for v, o in (("VERIFIED", "fails"), ("REFUTED", "fails"), ("VERIFIED", "holds"),
                                              ("REFUTED", "holds"))] == ["DISAGREEMENT", "agreement", "consistent (weaker sentence)", "not compared"]
    assert [c("sufficient", v, o) for v, o in (("VERIFIED", "holds"), ("REFUTED", "holds"), ("VERIFIED", "fails"),
                                               ("REFUTED", "fails"))] == ["agreement", "DISAGREEMENT", "not compared", "not compared"]
    for o in ("unknown", "timeout", "memory", "not_encoded"):
        assert c("equivalent", "VERIFIED", o) == "not compared"
    assert c("equivalent", "UNKNOWN", "holds") == "not compared"


def test_the_results_file_has_the_declared_fields_and_the_cases_of_the_case_file():
    res, cases = json.loads(R.RESULTS.read_text()), R.load_cases()
    assert tuple(res) == R.TOP_FIELDS and res["pin"] == R.PIN
    assert [r["id"] for r in res["cases"]] == [c["id"] for c in cases] and len({c["id"] for c in cases}) == len(cases)
    for r, c in zip(res["cases"], cases):
        assert sorted(k for k in r if k != "before_fix") == sorted(R.CASE_FIELDS), r["id"]
        assert r["checker"] == c["checker"] and r["kind"] == c["kind"]
        assert set(r["solvers"]) == set(R.SOLVERS)
        for x in r["solvers"].values():
            assert tuple(x) == R.SOLVER_FIELDS and x["outcome"] in R.OUTCOMES
        assert set(r["comparison"]) == {"pin", "main"} and set(r["comparison"].values()) <= set(R.COMPARISONS)
        if r["sentence"]:                                       # the stored sentence is the one the encoder gives now
            assert r["sentence"] == R.text_of(E.encode(c["spec"], c["kind"], **c["variant"])), r["id"]
            s = E.encode(c["spec"], c["kind"], **c["variant"])
            assert [R._d(x) for x in r["denominators"]] == [E.show(d) for d in E.denominators(s)], r["id"]
            assert r["well_formed"] == R.well_formed(s, r["denominators"]), r["id"]
            for x in r["denominators"]:
                assert tuple(x) == R.DENOMINATOR_FIELDS
    assert res["totals"] == R.totals(res["cases"])
    assert R.REPORT.read_text() == R.render(res)


def test_no_case_comes_from_the_outside_sets():
    assert "outside_v" not in R.CASES.read_text()


def test_the_fault_making_values_are_held_back_as_text_and_put_back_on_loading():
    """cases.json keeps no reversed range, negative bound, empty list or zero denominator inside a spec (the
    scans of tests/test_empty_set_sweep.py and tests/test_division_by_zero.py read every committed JSON file);
    `load_cases` gives the whole spec."""
    stored = {c["id"]: c for c in json.loads(R.CASES.read_text())["cases"]}
    full = {c["id"]: c for c in R.load_cases()}
    assert "positive_cfl" not in stored["fault-positive-cfl-reversed"]["spec"]["claims"]
    assert full["fault-positive-cfl-reversed"]["spec"]["claims"]["positive_cfl"] == ["1", "0"]
    assert full["fault-hypotheses-empty"]["spec"]["reconstruction"]["hypotheses"] == []
    assert "(uL - uL)^(-1)" in full["fault-division-by-zero-flux"]["spec"]["scheme"]["numerical_flux"]
    assert sorted(i for i, c in stored.items() if c.get("held_back")) == sorted(
        [i for i, c in stored.items() if c["known_fault"] and i != "fault-denominator-in-a-state"] + ["one-point-monotone-cfl-zero"])


@pytest.mark.parametrize("solver, wheel", (("z3", "z3"), ("cvc5", "cvc5")))
def test_one_live_denominator_question(solver, wheel):
    """uR/uR on upwind: the denominator vanishes in the domain, the witness passes the exact check."""
    if importlib.util.find_spec(wheel) is None:
        pytest.skip(f"the wheel of {solver} is not installed here (dev dependency group: z3-solver, cvc5)")
    s = E.encode({**UPWIND, "scheme": {"numerical_flux": "a*uL*(uR/uR)"}, "claims": {"positive_cfl": ["0", "1"]}},
                 "positive_under_cfl")
    got = R.judge_zero(s, "u0", R.ask(solver, E.smt_zero(s, "u0")))
    assert got["outcome"] == "vanishes" and Q(got["witness"]["u0"]) == 0, got


@pytest.mark.parametrize("solver, wheel", (("z3", "z3"), ("cvc5", "cvc5")))
def test_one_live_query_on_the_smallest_case(solver, wheel):
    """Upwind is positive for nu in [0, 1] and not for nu in [0, 101/100]; the witness is checked exactly."""
    if importlib.util.find_spec(wheel) is None:
        pytest.skip(f"the wheel of {solver} is not installed here (dev dependency group: z3-solver, cvc5)")
    for hi, want in (("1", "holds"), ("101/100", "fails")):
        s = E.encode({**UPWIND, "claims": {"positive_cfl": ["0", hi]}}, "positive_under_cfl")
        got = R.judge(s, R.ask(solver, E.smt(s)))
        assert got["outcome"] == want, got
        if want == "fails":
            assert got["witness_check"] == "violates the sentence (exact substitution)"
            assert Q(got["witness"]["nu"]) > 1


# ---------------------------------------------------------------- the full run (PREREG_FULL.md)

G = _load("gen")


def test_the_generator_is_deterministic_from_the_seed_and_has_the_preregistered_counts():
    a, b = G.cases(), G.cases()
    assert json.dumps(a, default=str) == json.dumps(b, default=str)
    assert len(a) == 516 and len({c["id"] for c in a}) == 516
    tab = G.counts(a)
    assert {k: v["cases"] for k, v in tab.items()} == {
        "consistent": 40, "positive_under_cfl": 80, "local_max_principle_under_cfl": 70,
        "tvd_under_cfl, harten_upwind": 40, "tvd_under_cfl, grid": 16, "von_neumann_stable_under_cfl": 70,
        "consistent_order_p": 40, "monotone_under_cfl": 70, "entropy_stable_tadmor": 60, "emptying": 30}
    comp = [c for c in a if c["purpose"] == "compare"]
    for k, v in tab.items():                                # 2/5 perturbed in every kind, at least a third overall
        if k != "emptying":
            assert v["perturbed"] == -(-v["cases"] * 2 // 5), k
    assert sum(c["perturbed"] for c in comp) == 195 and 195 * 3 >= len(comp)
    pred = [c for c in comp if c["expected"]]
    assert (len(pred), sum(c["expected"] == "fails" for c in pred)) == (457, 285)   # PREREG_FULL.md 3.5
    assert {c["axes"]["a"] for c in comp if c["axes"].get("family") == "viscosity"} == {"-1", "2", "1/3"}
    assert {c["axes"]["range_end"] for c in comp if "range_end" in c["axes"]} == {"99/100", "1", "101/100"}


def test_the_full_results_file_has_its_fields_and_its_tables_are_its_rows():
    RP = _load("report")
    res = json.loads((DIFF / "results_full.json").read_text())
    assert list(res) == ["about", "start", "physverify_tree", "model", "seed", "limits", "versions", "prereg_order",
                         "cases_planned", "cases_run", "wall_seconds", "retry_wall_seconds", "summary",
                         "table", "shares", "well_formed", "checker", "seconds_per_query", "cases", "retry"]
    rows = res["cases"]
    assert res["cases_run"] == len(rows) == res["cases_planned"] == 516 and res["seed"] == G.SEED
    assert "Opus 5.5" in res["model"] and "Fable 5.2" in res["model"]
    for r in rows:
        assert {"id", "kind", "variant", "purpose", "axes", "perturbed", "expected", "scheme", "claim", "checker",
                "relation", "well_formed", "denominators", "sentence", "solvers", "outcome", "comparison",
                "prediction", "wall_seconds"} <= set(r), r["id"]
        assert r["comparison"] in R.COMPARISONS and set(r["solvers"]) == set(R.SOLVERS)
        assert all(x["outcome"] in R.OUTCOMES for x in r["solvers"].values())
    assert res["table"] == RP.table(rows) and res["shares"] == RP.shares(rows)
    assert res["prereg_order"] == RP.ORDER and RP.ORDER_TEST.endswith(
        test_the_full_preregistration_is_added_before_the_first_full_results.__name__)
    # the summary counts the registry's scheme kinds: the record has the registry at the run's commit, not today's
    RP.KINDS = _kinds_at(RUN_COMMIT)
    assert res["summary"] == RP.summary(rows, res["retry"], json.loads((DIFF / "power.json").read_text()))
    # no stored commit hash: the merge gate rebases the branch, so a hash of the branch would not exist on main
    assert not ({"prereg_commit", "first_results_commit"} & set(res))


# Commits that modified PREREG_FULL.md after the first results commit, each with its reason. Empty: none did.
PREREG_FULL_LATER_EDITS: dict = {}


def test_the_full_preregistration_is_added_before_the_first_full_results():
    """Found by path in the history, so the check survives any rebase (CI fetches the full history)."""
    import subprocess

    def git(*a):
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()

    prereg = git("log", "--diff-filter=A", "--format=%H", "--", "benchmark/differential/PREREG_FULL.md")
    first = git("log", "--diff-filter=A", "--format=%H", "--", "benchmark/differential/full_rows.jsonl")
    if not prereg or not first:
        pytest.skip("shallow history: the commits that add the files are not here")
    prereg, first = prereg[-1], first[-1]                  # the last line is the first add
    assert prereg != first
    assert subprocess.run(["git", "merge-base", "--is-ancestor", prereg, first], cwd=ROOT).returncode == 0
    later = git("log", "--format=%H", f"{first}..", "--", "benchmark/differential/PREREG_FULL.md")
    assert set(later) <= set(PREREG_FULL_LATER_EDITS), later


RUN_COMMIT = "e91b53f"          # the checker of the full run (RESULTS_FULL.md: "the checker's give-up point at e91b53f")


def _kinds_at(commit: str) -> dict:
    """KINDS of physverify/claimkinds.py as the file was at `commit` (read from the git history, run in a fresh
    namespace; the registry imports nothing of the package)."""
    src = subprocess.run(["git", "show", f"{commit}:physverify/claimkinds.py"], cwd=ROOT, capture_output=True,
                         text=True)
    if src.returncode != 0:
        pytest.skip(f"shallow history: commit {commit} is not here")
    ns = {"__name__": "claimkinds_at_" + commit, "__file__": str(ROOT / "physverify" / "claimkinds.py")}
    exec(compile(src.stdout, f"{commit}:physverify/claimkinds.py", "exec"), ns)
    return ns["KINDS"]


def test_the_printable_sentences_have_the_numbers_of_the_data_files():
    """Each number of 'Sentences we can print' in RESULTS_FULL.md, counted again here from full_rows.jsonl,
    full_retry.jsonl and power.json (not from report.py)."""
    import re
    from collections import Counter
    rows = [json.loads(x) for x in (DIFF / "full_rows.jsonl").read_text().splitlines() if x.strip()]
    retry = [json.loads(x) for x in (DIFF / "full_retry.jsonl").read_text().splitlines() if x.strip()]
    power = json.loads((DIFF / "power.json").read_text())
    md = (DIFF / "RESULTS_FULL.md").read_text()
    comp = [r for r in rows if r["purpose"] == "compare"]
    emp = [r for r in rows if r["purpose"] != "compare"]
    c = Counter(r["comparison"] for r in comp)
    assert len(comp) + len(emp) == 516 and sum(c.values()) == len(comp)
    sufficient = sum(r["comparison"] == "not compared" and r["relation"] == "sufficient" for r in comp)
    unknown = sum(r["comparison"] == "not compared" and r["checker"] == "UNKNOWN" for r in comp)
    both = sum(r["comparison"] == "not compared" and r["outcome"] == "timeout" for r in comp)
    assert sufficient + unknown + both == c["not compared"]
    # The record keeps the count of scheme kinds AT the run's commit (the registry then, not the registry now: kinds
    # added later, as the class kinds of 2026-12-01, are not part of the run and the record is never edited).
    scheme_kinds = sum("schemes" in v["layers"] for v in _kinds_at(RUN_COMMIT).values())
    s1 = (f"> Checked against two SMT solvers on {len(comp)} generated cases in {len({r['kind'] for r in comp})} of "
          f"{scheme_kinds} scheme kinds: {c['agreement']} agreed with the checker, "
          f"{c['consistent (weaker sentence)']} was consistent with it on a weaker sentence, none disagreed, "
          f"{c['not compared']} could not be compared ({sufficient} the sentence is only sufficient, {unknown} the "
          f"checker said UNKNOWN, {both} both solvers timed out).")
    assert c["DISAGREEMENT"] == 0 and s1 in md, s1
    assert (len(comp), c["agreement"], c["not compared"], scheme_kinds) == (486, 428, 57, 27)
    eq = (f"{c['agreement']} agreement + 0 disagreement + {c['consistent (weaker sentence)']} consistent (weaker "
          f"sentence) + {c['not compared']} not compared + 0 solvers differ + 0 not defined + 0 denominator "
          f"undecided = {len(comp)}, the compared cases")
    assert eq in md
    tmo = [r for r in comp if any(x["outcome"] == "timeout" for x in r["solvers"].values())]
    dec = sum(r["outcome"] in ("holds", "fails") for r in tmo)
    assert (f"{len(tmo)} compared cases had AT LEAST ONE solver time out at 60 s; {dec} of them were decided by the "
            f"other solver and compared as above, {len(tmo) - dec} were undecided by both") in md
    assert len(tmo) - dec == both
    inst = [e for e in power["entries"] if e["instance"]]
    w = Counter(e["outcome_word"] for e in inst)
    wrong = {re.sub(r", lam \[[^\]]*\]", "", e["input"]) for e in inst}
    assert set(w) <= {"caught by well-formedness only", "caught by holds (and by well-formedness)"}
    s2 = (f"> Of {len(inst)} instances of {len(wrong)} known wrong answers, run at the commit before each fix, "
          f"{w['caught by well-formedness only']} are caught only by the well-formedness rule and "
          f"{w['caught by holds (and by well-formedness)']} by the solvers' answer as well; none is missed.")
    assert s2 in md and (len(inst), len(wrong)) == (16, 5), s2
    agree = sum(r["comparison"] == "agreement" and r["checker"] == "VERIFIED" for r in emp)
    assert all(r["well_formed"]["well_formed"] == "no" for r in emp)
    s3 = (f"> On {agree} of {len(emp)} spellings that empty a domain, the solvers agree with the checker's wrong "
          f"VERIFIED; the well-formedness rule flags all {len(emp)}.")
    assert s3 in md and (agree, len(emp)) == (12, 30), s3
    retried = [t for t in retry if t.get("retried")]
    assert (len(retried), len(retry) - len(retried)) == (11, 10)
    assert f"Of the 21 cases with a timeout, 11 were retried and 10 were not" in md
    assert "So the retry changes the outcome of no case." in md
    by_id = {r["id"]: r for r in rows}
    assert all(x["outcome"] == by_id[t["id"]]["outcome"] for t in retried for x in t["solvers"].values()
               if x["outcome"] in ("holds", "fails"))
    # the clauses the sentences do not ship without
    for clause in ("What agreement means: the solvers decide OUR encoding", "In-sample: ",
                   "it is not an estimate of the power against faults we do not know",
                   "a coverage loss of the checker; the solvers did better there",
                   "8 of the 27 claim kinds of the scheme layer", "the run stopped at case g224"):
        assert clause in md, clause
    # the old mixed total is gone
    assert "| **all** | 516" not in md and "440" not in md.split("## Per kind")[0]


def test_a_reversed_tvd_cfl_on_a_viscosity_flux_is_answered_not_raised():
    """Found by the full run (benchmark/differential/RESULTS_FULL.md, the emptying spellings, 4 cases): with
    tvd_cfl written [hi, lo], hi > lo, on the viscosity-form flux, schemes.check raised ValueError('empty
    interval') from harten.certify -> univariate.nonneg_on instead of answering (docs/FAULTS.md, 2026-12-01).
    Fixed with the key-path batch: `limiters.tvd_harten` answers the reversed range as ill-posed first."""
    from physverify import schemes
    spec = {"pde": {"flux": "a*u"}, "params": {"a": "2", "q": "1/2"},
            "scheme": {"numerical_flux": "a*(uL + uR)/2 - q*(uR - uL)/(2*lam)"},
            "claims": {"tvd_cfl": ["1/2", "0"]}, "named_claims": ["local_max_principle_under_cfl"]}
    rep = schemes.check(spec)
    verdict = next(v for v in rep["claims"] if v["claim"] == "local_max_principle_under_cfl")
    assert verdict["verdict"] == "MALFORMED"
    row = next(r for r in rep["checks"] if r["check"] == "tvd_harten")
    assert row["status"] == "MALFORMED" and row["detail"].startswith("ill-posed: empty CFL range"), row


def test_the_predictions_of_two_hand_derivations():
    """Upwind (a = 2) is positive on [0, 1] and not on [0, 101/100]; the viscosity form with q = 1/4 is von
    Neumann stable for |nu| <= 1/2 and not beyond; the u0-weighted update is not."""
    up = G.linear("upwind", None, "none", "flux", G.Q(2))[1]
    assert G.predict_linear(up, "positive_under_cfl", G.Q(0), G.Q(1))
    assert not G.predict_linear(up, "positive_under_cfl", G.Q(0), G.Q(101, 100))
    v = G.linear("viscosity", G.Q(1, 4), "none", "update", G.Q(-1))[1]
    assert G.predict_linear(v, "von_neumann_stable_under_cfl", G.Q(-1, 2), G.Q(1, 2))
    assert not G.predict_linear(v, "von_neumann_stable_under_cfl", G.Q(-51, 100), G.Q(0))
    w = G.linear("viscosity", G.Q(1, 4), "u0-weight", "update", G.Q(-1))[1]
    assert not G.predict_linear(w, "von_neumann_stable_under_cfl", G.Q(-1, 2), G.Q(0))
