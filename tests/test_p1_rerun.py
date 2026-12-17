"""The P1 rerun of the workshop paper's preregistered differential sets on head (benchmark/differential/p1.py,
benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md): the stored summary, report and tables are what the scripts
make from the committed row files; the preregistration was committed before the script; every changed verdict has a
cause entry or is listed as unexplained; the original records are not touched; the Lean column is
benchmark/sign_cover/lean_results.json joined by claim kind. No solver or Lean runs here; the Lean column's join runs
tools/sign_cover.py's monotonicity checks once (~15 s) to find the theorem texts."""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

from physverify.schemes.claims import CLAIMS

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "benchmark" / "differential"
PREREG = "benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md"


def _load(name: str, path: Path):
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(path.parent))


P1 = _load("p1", D / "p1.py")
TABLES = _load("p1_tables", D / "p1_tables.py")
PN = _load("paper_numbers_p1", ROOT / "papers" / "scheme-claims" / "paper_numbers.py")
OUT = PN.P1_RERUN


def _git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def test_prereg_entry_came_before_the_script():
    first_entry = _git("log", "--diff-filter=A", "--format=%H", "--", PREREG).splitlines()[-1]
    first_script = _git("log", "--diff-filter=A", "--format=%H", "--", "benchmark/differential/p1.py").splitlines()[-1]
    assert subprocess.run(["git", "merge-base", "--is-ancestor", first_entry, first_script], cwd=ROOT).returncode == 0
    assert first_entry != first_script


def test_summary_and_report_are_what_render_makes_from_the_rows():
    res = P1.summarize(OUT)
    assert json.loads((OUT / "rerun.json").read_text()) == json.loads(json.dumps(res))
    assert (OUT / "RERUN.md").read_text() == P1.report(res, OUT)


def test_tables_are_what_p1_tables_makes():
    res = json.loads((OUT / "rerun.json").read_text())
    assert (OUT / "TABLES.md").read_text() == TABLES.markdown(res, OUT) + "\n"
    assert TABLES.TEX.read_text() == TABLES.tex(res)


def test_tree_ids_are_the_physverify_trees_of_the_main_commits_the_record_names():
    """p1.rerun.tree and the original trees are git tree ids, not commits (test_paper_numbers' ancestry rule skips
    them); here they are tied to the history: the rerun's tree is physverify/ of the main commit the prereg names,
    each set's original tree is physverify/ of the commit its record names (feasibility's names none), and those
    commits are ancestors of HEAD. The work-branch commit of meta.json is never printed as the code's id."""
    res = json.loads((OUT / "rerun.json").read_text())
    tree = res["meta"]["physverify_tree"]
    assert f"main at {TABLES.MAIN_COMMIT} (physverify/ tree {tree})" in (ROOT / PREREG).read_text()
    assert P1.MAIN_COMMIT == TABLES.MAIN_COMMIT
    for commit, want in [(TABLES.MAIN_COMMIT, tree)] + [
            (meta["orig_commit"], res["sets"][n]["orig_tree"]) for n, meta in P1.SETS.items() if meta["orig_commit"]]:
        assert _git("cat-file", "-t", want) == "tree", want
        assert _git("rev-parse", f"{commit}:physverify").startswith(want), (commit, want)
        assert subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=ROOT).returncode == 0, commit
    numbers = (ROOT / "papers" / "scheme-claims" / "numbers.tex").read_text()
    assert f"\\pnset{{p1.rerun.tree}}{{{tree}}}" in numbers
    assert f"\\pnset{{p1.full.orig.tree}}{{{res['sets']['full']['orig_tree']}}}" in numbers
    branch = res["meta"]["commit"]
    for p in (ROOT / "papers").rglob("*.tex"):
        assert branch not in p.read_text(), p
    for text in ((OUT / "TABLES.md").read_text(), (OUT / "RERUN.md").read_text()):
        assert f"{branch} in rerun.json is the work-branch commit" in text or \
            f"{branch}, is the work-branch commit the run started from" in text
        assert f"on commit {branch}" not in text


def test_lean_column_is_lean_results_json_joined_by_kind():
    """The Lean column regenerates from benchmark/sign_cover/lean_results.json: the monotone_under_cfl cell is the
    median / max over exactly the accepted records there that serve a verdict (today all eight u*_monotonicity_whole
    files; the two n* NEGATIVE records are rejected and serve none), every other row of the full set is "–", and
    the numbers keys of the column print the same values. monotone_under_cfl is the only kind the column joins: the
    selects_entropy_solution verdicts reused the same theorems until the Crandall-Majda row came to need
    flux_lipschitz, which no Lean theorem covers, so they serve no kind with no row any more (the no-row note is
    checked on a synthetic kind in test_a_kind_with_theorems_but_no_row_is_noted)."""
    results = json.loads((ROOT / "benchmark" / "sign_cover" / "lean_results.json").read_text())
    lean = TABLES.lean_cover()
    accepted = {t["name"]: t["seconds"] for t in results["theorems"].values() if t["status"] == "accepted"}
    mono = {e["name"]: e["seconds"] for e in lean["kinds"]["monotone_under_cfl"]}
    assert mono == accepted and len(mono) == 8
    assert {n for n, _, s in lean["unused"]} == {t["name"] for t in results["theorems"].values()
                                                 if t["status"] != "accepted"}
    secs = sorted(accepted.values())
    med = (secs[3] + secs[4]) / 2
    assert TABLES.lean_cell("monotone_under_cfl", lean) == f"{med:.3g} / {secs[-1]:.3g} (8)"
    res = json.loads((OUT / "rerun.json").read_text())
    for k in res["sets"]["full"]["per_kind"]:
        if k["kind"] != "monotone_under_cfl":
            assert k["kind"] not in lean["kinds"] and TABLES.lean_cell(k["kind"], lean) == "–", k["kind"]
    scored = {k["kind"] for s in res["sets"].values() for k in s["per_kind"]}
    assert set(lean["kinds"]) == {"monotone_under_cfl"} <= scored
    assert "selects_entropy_solution" not in lean["kinds"] and "selects_entropy_solution" not in scored
    cm = next(r for r in CLAIMS["selects_entropy_solution"][1] if r[0] == "monotonicity")
    assert "flux_lipschitz" in cm[3]
    assert "no row: not a kind of these sets" not in (OUT / "TABLES.md").read_text()
    numbers = dict(re.findall(r"^\\pnset\{([^}]+)\}\{([^}]*)\}", (ROOT / "papers" / "scheme-claims" / "numbers.tex")
                              .read_text(), re.M))
    assert (numbers["p1.lean.mono.med"], numbers["p1.lean.mono.max"], numbers["p1.lean.mono.n"],
            numbers["p1.lean.mono.notacc"]) == (PN._p1_seconds(med), PN._p1_seconds(secs[-1]), "8", "0")
    assert numbers["p1.lean.host"] == results["host"]["name"] and numbers["p1.lean.cpus"] == str(results["host"]["cpus"])
    assert all(numbers[f"p1.lean.{i}.med"] == "--" and numbers[f"p1.lean.{i}.n"] == "0"
               for i in PN.P1_KIND_IDS.values() if i != "mono")


def test_a_theorem_not_accepted_shows_its_status_not_a_time():
    """A rejected theorem keeps its record's seconds, but the column counts it by status; one with no record (not
    run for this text) or no statement has no time at all. Synthetic entries, then the rendered table."""
    e = lambda unit, status, s: {"unit": unit, "status": status, "seconds": s, "name": f"{unit}_whole",
                                 "theorems": 2, "verdicts": ["VERIFIED"]}
    entries = [e("a", "accepted", 3.0), e("b", "rejected", 11.6), e("c", "not run", None), e("d", "not stated", None)]
    st = TABLES.lean_stats(entries)
    assert (st["n"], st["median"], st["max"]) == (1, 3.0, 3.0)
    assert st["not accepted"] == [("b", "rejected"), ("c", "not run"), ("d", "not stated")]
    lean = {"host": {"name": "h", "machine": "m", "cpus": 8}, "unused": [],
            "kinds": {"monotone_under_cfl": entries, "positive_under_cfl": [e("b", "rejected", 11.6)]}}
    assert TABLES.lean_cell("monotone_under_cfl", lean) == "3 / 3 (1); 1 rejected; 1 not run; 1 not stated"
    assert TABLES.lean_cell("positive_under_cfl", lean) == "no accepted theorem; 1 rejected"
    res = json.loads((OUT / "rerun.json").read_text())
    md = TABLES.markdown(res, OUT, lean)
    assert "11.6" not in md and "`b` (b_whole, 1 cell + 1 whole-domain; VERIFIED): rejected" in md
    assert "| no accepted theorem; 1 rejected |" in md
    tex = TABLES.tex(res, lean)
    assert r"(\rv{p1.lean.mono.n}); \rv{p1.lean.mono.notacc} not accepted" in tex


def test_a_kind_with_theorems_but_no_row_is_noted():
    """A kind whose verdicts rest on whole-domain theorems but that no set scores gets a no-row note naming how many
    of its theorems also serve a kind that has a row. Synthetic entries: no real kind is in that state today."""
    e = lambda unit: {"unit": unit, "status": "accepted", "seconds": 2.0, "name": f"{unit}_whole", "theorems": 2,
                      "verdicts": ["VERIFIED"]}
    lean = {"host": {"name": "h", "machine": "m", "cpus": 8}, "unused": [],
            "kinds": {"monotone_under_cfl": [e("a"), e("b")], "a_kind_no_set_scores": [e("a"), e("c")]}}
    res = json.loads((OUT / "rerun.json").read_text())
    notes = "\n".join(TABLES.lean_notes(res, lean))
    assert ("- Theorems of a_kind_no_set_scores (no row: not a kind of these sets, so its verdicts are not in the "
            "table; 1 of its 2 theorems also serve the monotone_under_cfl verdicts of that row), slowest first:") in notes
    assert "Theorems of monotone_under_cfl, slowest first:" in notes


def test_kind_ids_agree():
    assert TABLES.KIND_IDS == PN.P1_KIND_IDS


def test_every_set_is_complete_and_the_original_verdicts_are_the_stored_ones():
    res = json.loads((OUT / "rerun.json").read_text())
    assert list(res["sets"]) == ["feasibility", "full", "fix1"]
    for name, s in res["sets"].items():
        stored = {c["id"]: c["original"] for c in P1.cases(name)}
        assert s["cases"] == len(stored)
        assert s["verdicts_original"] == {v: list(stored.values()).count(v) for v in set(stored.values())}


def test_every_changed_verdict_has_a_cause_or_is_listed_unexplained():
    res = json.loads((OUT / "rerun.json").read_text())
    causes = json.loads((OUT / "CAUSES.json").read_text())
    changed = {f"{n}/{c['id']}" for n, s in res["sets"].items() for c in s["verdict_changed"]}
    assert set(causes) <= changed, sorted(set(causes) - changed)
    for n, s in res["sets"].items():
        for c in s["verdict_changed"]:
            assert c["cause"] == causes.get(f"{n}/{c['id']}", "unexplained")


def test_the_original_records_are_untouched_since_the_prereg():
    entry = _git("log", "--diff-filter=A", "--format=%H", "--", PREREG).splitlines()[-1]
    originals = ["benchmark/differential/" + p for p in (
        "cases.json", "results.json", "RESULTS.md", "full_rows.jsonl", "results_full.json", "RESULTS_FULL.md",
        "fix1/rows_fix1.jsonl", "fix1/after_fix1.jsonl", "fix1/results_fix1.json", "fix1/RESULTS_FIX1.md")]
    assert _git("diff", "--name-only", entry, "HEAD", "--", *originals) == ""
