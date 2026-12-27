"""research/milestone-order2/exact-limit-lean: the recorded Lean run belongs to these files, and RESULTS.md quotes them.

Lean is not run here. The Python side of the comparison is run again and must give the recorded steps."""
import json
import re
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/milestone-order2/exact-limit-lean"
RECORD = json.loads((DIR / "check.json").read_text())
RESULTS = (DIR / "RESULTS.md").read_text()


def ask(expression: str):
    """The value of an expression about check.py, in a process of its own: other directories have a `check` too."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            f"print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    """The hashes cover the two imported Lean files and the three vendored Python files as well."""
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["check_py_sha256"] == ask("check.sha256(check.HERE / 'check.py')")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")


def test_every_module_compiled_and_only_the_standard_axioms_are_used():
    assert list(RECORD["runs"]) == ask("list(check.SOURCES)")
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert {f"{m}.lean" for m in ask("check.OWN")} == {p.name for p in DIR.glob("*.lean")}
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert all(set(ax) <= {"Classical.choice", "Quot.sound", "propext"} for ax in RECORD["axioms"].values())


def test_no_module_skips_a_proof():
    assert ask("[m for m, p in check.SOURCES.items() if check.FORBIDDEN.search(p.read_text())]") == []
    assert ask("[bool(check.FORBIDDEN.search(s)) for s in ('by sorry', 'by native_decide', 'axiom a : 1 = 2')]") == [
        True, True, True]


def test_the_vendored_code_still_gives_the_steps_that_lean_computed():
    now = ask("(lambda s: [check.digest(check.code_steps(s)), check.features(s)])(check.data_sets())")
    then = RECORD["comparison"]
    assert now[0] == then["steps_sha256"] and now[1].items() <= then.items()
    assert then["sets"] >= 40 and then["cells_different"] == 0
    assert then["cells_compared"] == then["cells"] * len(then["nu"]) * len(then["limiters"]) * len(then["efix"])
    assert min(then["cells_where_the_choice_matters"].values()) > 0
    text = " ".join(RESULTS.split())
    fix, *limiters = then["cells_where_the_choice_matters"].values()
    for words in (f"{then['sets']} periodic sets", f"All {then['cells_compared']} cells agree",
                  f"{then['sets_with_u_j_negative_and_next_positive']} have a cell with u_j < 0 < u_{{j+1}}",
                  f"{then['sets_with_equal_neighbours']} have equal neighbours", f"changes {fix} of these cells",
                  f"differ in at least {min(limiters)}"):
        assert words in text, words


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the sources: check.mutate counts the text it replaces."""
    changed = ask("{n: [check.mutate(n)[0], check.mutate(n)[1] != check.SOURCES[m[0]].read_text(), m[4]]"
                  " for n, m in check.MUTANTS.items()}")
    assert len(changed) == 12 and list(changed) == list(RECORD["changed_statements"])
    for name, (module, differs, must_fail) in changed.items():
        run = RECORD["changed_statements"][name]
        assert differs and run["module"] == module and run["exit"] != 0 and must_fail in run["errors_in"]
        shown = name.replace("|", "\\|")
        assert f"| {shown} | {', '.join(f'`{t}`' for t in run['errors_in'])} |" in RESULTS


def test_the_counterexamples_in_the_results_file():
    """The data and the new cell of each row, recomputed from the formula of the step."""
    from physverify.solvers.order2 import exact_step
    rows = re.findall(r"`(changed_\w+)` \| ([^|]+) \| ([\d/]+) \| \[(.*?)\] \| (.*?) \|", RESULTS)
    assert [r[0] for r in rows] == ["changed_ninth", "changed_slope", "changed_speed", "changed_step"]
    for name, limiter, nu, data, cell in rows:
        u, nu, cell = [Fr(x) for x in data.split(", ")], Fr(nu), sum(Fr(x) for x in cell.split(" + "))
        if limiter == "minmod":
            new = exact_step([u[k % len(u)] for k in range(-3, len(u) + 3)], nu, 1, False)[5]
        else:  # phi = 2: all speeds at the third cell are positive, and the interface on its left has phi = 0
            left, right = nu * (u[1] + u[2]) / 2, nu * (u[2] + u[3]) / 2
            new = u[2] - left * (u[2] - u[1]) - right * (1 - right) / 2 * 2 * (u[3] - u[2])
        assert new == cell > max(u[1:4]), name


def test_the_results_file_quotes_the_sources():
    source = "\n".join((DIR / f"{m}.lean").read_text() for m in ask("check.OWN"))
    quoted = [q for block in re.findall(r"```lean\n(.*?)```", RESULTS, re.S) for q in block.strip().split("\n\n")]
    for text in quoted:
        assert any(f"\n{text}{end}\n" in source for end in ("", " := by", " :=")), text
    names = {re.match(r"(?:theorem|def|structure) ([\w.]+)", q)[1] for q in quoted}
    assert {t for t in ask("list(check.THEOREMS)") if not t.startswith("changed_")} <= names
    assert {"pyclawStep", "burgersStepFix", "InRange", "LimiterClass", "PyClawLimiter.P", "sharpData"} <= names
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_headline_has_no_hidden_hypothesis():
    """A `variable` could add one unseen: the only ones in the file are the ordered field."""
    text = (DIR / "NotAbove.lean").read_text()
    assert re.findall(r"^(?:variable|include|axiom)\b.*", text, re.M) == [
        "variable {α : Type*} [Field α] [LinearOrder α]", "variable [IsStrictOrderedRing α]"]
