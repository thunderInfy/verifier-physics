"""research/next-paper/roe-limit-lean: the recorded Lean run belongs to these files, and RESULTS.md quotes them.

Lean is not run here."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/next-paper/roe-limit-lean"
RECORD = json.loads((DIR / "check.json").read_text())
RESULTS = (DIR / "RESULTS.md").read_text()
CUBIC = "864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343"


def ask(expression: str):
    """The value of an expression about check.py, in a process of its own: another directory has a `check` too."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            f"print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["check_py_sha256"] == ask("check.sha256(check.HERE / 'check.py')")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")


def test_the_byte_check_accepts_the_files_and_rejects_a_changed_byte():
    ours = "check.has_bytes(check.text_of('RoeProblem')"
    raw = "check.PROBLEM.read_bytes()"
    assert ask(f"[{ours}, {raw}), {ours}, {raw}.replace(b'positive', b'positivf', 1)), {ours}, {raw} + b' '),"
               f" check.has_bytes('', {raw})]") == [True, False, False, False]


def test_every_module_compiled_and_only_the_standard_axioms_are_used():
    assert list(RECORD["runs"]) == ask("list(check.SOURCES)")
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert {f"{m}.lean" for m in ask("check.OWN")} == {p.name for p in DIR.glob("*.lean")}
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert all(axioms == ["Classical.choice", "Quot.sound", "propext"] for axioms in RECORD["axioms"].values())


def test_no_module_skips_a_proof():
    assert ask("[m for m in check.SOURCES if check.FORBIDDEN.search(check.text_of(m))]") == []
    assert ask("[bool(check.FORBIDDEN.search(s)) for s in ('by sorry', 'by native_decide', 'axiom a : 1 = 2')]") == [
        True, True, True]


def test_lean_rejected_every_mutant():
    """The changes still apply to the sources: check.mutate counts the text it replaces."""
    changed = ask("{n: [check.mutate(n)[0], check.mutate(n)[1] != check.text_of(m[0]), m[4]]"
                  " for n, m in check.MUTANTS.items()}")
    assert len(changed) == 4 and list(changed) == list(RECORD["mutants"])
    for name, (module, differs, must_fail) in changed.items():
        run = RECORD["mutants"][name]
        assert differs and run["module"] == module and run["exit"] != 0 and must_fail in run["errors_in"]
        assert f"| {name} | {', '.join(f'`{t}`' for t in run['errors_in'])} |" in RESULTS


def test_the_results_file_quotes_the_sources():
    block = re.search(r"```lean\n(.*?)```", RESULTS, re.S)[1].strip()
    quoted = [q.removesuffix(":=").rstrip() for q in block.split("\n\n")]
    source = "\n".join((DIR / f"{m}.lean").read_text() for m in ask("check.OWN"))
    assert [re.match(r"(?:theorem|noncomputable def) (\w+)", q)[1] for q in quoted] == ["T", *ask("check.THEOREMS")]
    for text in quoted:
        assert f"\n{text} :=" in source or f"\n{text}\n" in source, text
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_final_theorem_states_the_limit_without_a_hypothesis():
    """A `variable` could add one unseen, so it may stand only in a section that is closed before the eight theorems."""
    source = "\n".join((DIR / f"{m}.lean").read_text() for m in ask("check.OWN"))
    text = re.sub(r"^section (\w+)\n.*?^end \1\n", "", source, flags=re.M | re.S)
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    assert all(f"\ntheorem {t} " in text for t in ask("check.THEOREMS"))
    statement = re.search(r"^theorem result : (.*?) :=\n", text, re.M | re.S)[1]
    assert statement.startswith("∃ p, readProblem bytes = some p ∧\n")
    assert f"p.LowerBound c ↔ {CUBIC} ≤ 0" in statement and f"p.FailingCase c ↔ 0 < {CUBIC}" in statement
