"""The P1 rerun of the workshop paper's preregistered differential sets on head (benchmark/differential/p1.py,
benchmark/prereg/20261212T170451Z-p1-rerun-on-head.md): the stored summary, report and tables are what the scripts
make from the committed row files; the preregistration was committed before the script; every changed verdict has a
cause entry or is listed as unexplained; the original records are not touched. No checker or solver runs here."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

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
