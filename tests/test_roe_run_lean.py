"""research/next-paper/roe-run-lean: the recorded Lean run belongs to these files, and RESULTS.md quotes them.

Lean is not run here."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/next-paper/roe-run-lean"
RECORD = json.loads((DIR / "check.json").read_text())
RESULTS = (DIR / "RESULTS.md").read_text()
FINAL = "no_cfl_limit_for_a_run"
LONG = "no_cfl_limit_on_a_row"


def ask(expression: str):
    """The value of an expression about check.py, in a process of its own: another directory has a `check` too."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            f"print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def own_source() -> str:
    return "\n".join((DIR / f"{m}.lean").read_text() for m in ask("check.OWN"))


def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["check_py_sha256"] == ask("check.sha256(check.HERE / 'check.py')")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")


def test_the_bytes_in_lean_are_the_problem_file():
    ours = "check.has_bytes(check.text_of('RoeProblem')"
    raw = "check.PROBLEM.read_bytes()"
    assert ask(f"[{ours}, {raw}), {ours}, {raw}.replace(b'positive', b'positivf', 1))]") == [True, False]


def test_every_module_compiled_and_only_the_standard_axioms_are_used():
    assert list(RECORD["runs"]) == ask("list(check.SOURCES)")
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert {f"{m}.lean" for m in ask("check.OWN")} == {p.name for p in DIR.glob("*.lean")}
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert set(RECORD["axioms"][FINAL]) == {"Classical.choice", "Quot.sound", "propext"}
    assert all(set(axioms) <= set(RECORD["axioms"][FINAL]) for axioms in RECORD["axioms"].values())


def test_no_module_skips_a_proof():
    assert ask("[m for m in check.SOURCES if check.FORBIDDEN.search(check.text_of(m))]") == []
    assert ask("[bool(check.FORBIDDEN.search(s)) for s in ('by sorry', 'by native_decide', 'axiom a : 1 = 2')]") == [
        True, True, True]


def test_lean_rejected_every_mutant():
    """The changes still apply to the sources: check.mutate counts the text it replaces."""
    changed = ask("{n: [check.mutate(n)[0], check.mutate(n)[1] != check.text_of(m[0]), m[4]]"
                  " for n, m in check.MUTANTS.items()}")
    assert len(changed) == 3 and list(changed) == list(RECORD["mutants"])
    for name, (module, differs, must_fail) in changed.items():
        run = RECORD["mutants"][name]
        assert differs and run["module"] == module and run["exit"] != 0 and must_fail in run["errors_in"]
        assert f"| {name} | {', '.join(f'`{t}`' for t in run['errors_in'])} |" in RESULTS


def test_the_results_file_quotes_the_sources():
    source = own_source()
    blocks = re.findall(r"```lean\n(.*?)```", RESULTS, re.S)
    quoted = [q for block in blocks for q in block.strip().split("\n\n")]
    for text in quoted:
        assert f"\n{text}\n" in source or f"\n{text} := by\n" in source, text
    names = [re.match(r"(?:theorem|noncomputable def|def|abbrev) (\w+)", q)[1] for q in quoted]
    assert {"Grid", "update", "gridStep", "run", "gridSpeed", "PositiveGrid", "DefinedGrid", "PairGrid", "run_ends",
            FINAL, "Row", "leftOf", "rightOf", "rowStep", "rowRun", "PositiveRow", "DefinedRow", "PairRow", "rowStart",
            "long_run_ends", LONG} <= set(names)
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_final_theorem_states_the_run_without_a_hypothesis():
    """A `variable` could add one unseen, so it may stand only in a section that is closed before the theorem."""
    text = (DIR / "Run.lean").read_text()
    text = re.sub(r"^section (\w+)\n.*?^end \1\n", "", text, flags=re.M | re.S)
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    statement = re.search(rf"^theorem {FINAL} : (.*?) := by\n", text, re.M | re.S)[1]
    start, claim = statement.split("∀ C : ℝ, 0 < C → ")
    assert start.startswith("∃ (p : Problem) (W : Grid), readProblem bytes = some p ∧\n")
    assert "W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧" in start
    for part in ("∃ (n : ℕ) (lam : ℕ → ℝ),", "∀ k ≤ n, 0 < lam k ∧", "lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ C ∧",
                 "p.DefinedGrid 1 (p.run 1 lam W k)) ∧", "(p.run 1 lam W (n + 1)).1.1 < 0"):
        assert part in claim


def test_the_theorem_on_longer_rows_has_no_hypothesis_and_one_start():
    text = (DIR / "LongRun.lean").read_text()
    text = re.sub(r"^namespace (\w+)\nvariable .*?^end \1\n", "", text, flags=re.M | re.S)
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    statement = re.search(rf"^theorem {LONG} : (.*?) := by\n", text, re.M | re.S)[1]
    start, claim = statement.split("∀ C : ℝ, 0 < C → ")
    assert start.startswith("∃ p : Problem, readProblem bytes = some p ∧ ∀ a b : ℕ,\n")
    assert "p.PairRow 1 (a + b + 2) (rowStart a) ∧" in start
    for part in ("∃ (n : ℕ) (lam : ℕ → ℝ),", "∀ k ≤ n, 0 < lam k ∧", "∀ i < a + b + 2, lam k * p.speedAt 1 (",
                 "(rowStart a) (n + 1) a).1 < 0"):
        assert part in claim


def test_the_comment_in_the_statement_file_is_the_theorem():
    comment = (DIR / "RunStatement.lean").read_text().split("namespace OneStep")[0]
    statement = re.search(rf"^theorem {FINAL} : .*?(?= := by\n)", (DIR / "Run.lean").read_text(), re.M | re.S)[0]
    assert " ".join(statement.split()) in " ".join(comment.split())
