"""The record of `research/lagrangian-to-code/lean/check_c_reader.py` (link 7a: Lean reads the generated C back as the
program of link 6), compared with the files, and the comparison of bytes. No Lean here: that is the script itself."""
from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

from physverify import kernel_c, pipeline

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
RECORD = json.loads((DIR / "check_c_reader.json").read_text())
CC = shutil.which("cc")
CASES = ("Harmonic", "Quartic", "Sextic")
AGAIN = "run check_c_reader.py --write again"


@pytest.fixture(scope="module")
def check():
    """The check script as a module, without leaving compiled files or modules behind."""
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location("check_c_reader", DIR / "check_c_reader.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.dont_write_bytecode = old


@pytest.fixture(scope="module")
def derived(check):
    return {case: check.derive(case) for case in CASES}


@pytest.fixture(scope="module")
def texts(derived):
    return {case: kernel_c.emit(d.kernel()) for case, d in derived.items()}


@pytest.fixture
def files(check, derived, tmp_path):
    """case: (Chain.lean, step.c, the text of that Chain.lean), as the pipeline writes them."""
    def written(case):
        chain, step_c = check.write(case, derived[case], tmp_path / case)
        return chain, step_c, chain.read_bytes().decode()
    return written


# ---------------------------------------------------------------- the record is about these files

def test_the_record_is_about_the_files_in_the_repository(check):
    assert RECORD["sources"] == check.hashes(), AGAIN
    assert RECORD["check_py_sha256"] == check.sha256(DIR / "check_c_reader.py"), AGAIN
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip(), AGAIN
    assert RECORD["lake_manifest_sha256"] == check.sha256(ROOT / "lean/lake-manifest.json"), AGAIN


def test_the_record_is_about_the_c_the_pipeline_prints_now(check, derived, texts, tmp_path):
    assert RECORD["texts"] == check.text_hashes(texts), AGAIN
    assert RECORD["modules"] == check.module_hashes(check.modules(derived, tmp_path)), AGAIN


def test_the_statements_are_the_ones_of_the_pipeline_and_carry_link_6(check, derived):
    """The program and the statement come from the item link6; the numbers from the program: h is 2 in the sextic one,
    and 3 and 4 are not used there, so its temporaries start at 5."""
    for case, prog, sizes in (("Harmonic", "midpointProg", "2 2 4"), ("Quartic", "(quarticProg 18)", "2 3 5"),
                              ("Sextic", "cProgram", "2 1 5")):
        link6, says = check.item(case, derived[case], "link6"), RECORD["statements"][case]
        read = f"readStep {sizes} source"
        assert link6.startswith(f"Link6 {prog} ")
        assert says == {"reads_back": f"{read} = some {prog}",
                        "text_to_bound": f"(∃ P, {read} = some P) ∧ ∀ P, {read} = some P → "
                                         + link6.replace(f"Link6 {prog}", "Link6 P", 1)}
        assert says == {t: check.item(case, derived[case], t) for t in check.THEOREMS}


def test_only_the_three_axioms_and_no_failed_run(check):
    assert {c: set(of) for c, of in RECORD["axioms"].items()} == {c: set(check.THEOREMS) for c in CASES}
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    assert all(set(ax) <= allowed for of in RECORD["axioms"].values() for ax in of.values())
    assert set(RECORD["axioms_of_the_rest"]) <= allowed
    assert set(RECORD["runs"]) == {m for c in CASES for m in (c, f"{c}Changed")}
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())


def test_every_changed_text_and_number_is_recorded(check):
    assert RECORD["changed"] == check.changes()
    assert len(RECORD["changed"]) == len(check.MUTANTS) + len(check.BASES)


@pytest.mark.parametrize("case", CASES)
def test_every_change_is_one_theorem_about_the_changed_text(check, derived, texts, case):
    """`readStep ... = none`, or a program that is not the one of link 6. No proof has to fail, so none can fail by
    accident."""
    lean = check.mutant_file(case, derived[case], texts[case])
    prog = pipeline.link6_parts(check.CASES[case][0].lean_items(derived[case]))[0]
    for name, (_, _, expected) in check.changed(case).items():
        says = lean.split(f"theorem {name} : ")[1].split(" := by")[0]
        assert says.endswith(" = none") if expected == check.REFUSED else says.endswith(f"= some P ∧ P ≠ {prog}")


# ---------------------------------------------------------------- the bytes

def test_the_lean_literal_gives_the_text_back(texts):
    for text in (*texts.values(), 'a "quoted" \\n \\\\ ??/\n', "tab\t cr\r\n \u00e9"):
        assert pipeline.decode(f"{pipeline.SOURCE}{pipeline.literal(text)}\n") == text


@pytest.mark.parametrize("lean", ['def source : String := "a\\nb"\n', 'def source : String := "a" ++ "b"\n',
                                  'def source : String := "a"\ndef source : String := "a"\n', "def source := 1\n"])
def test_the_decoder_refuses_what_it_does_not_know(lean):
    with pytest.raises(ValueError):
        pipeline.decode(lean)


@pytest.mark.parametrize("case", CASES)
def test_equal_bytes_pass(files, texts, case):
    assert pipeline.same_text(*files(case)) == texts[case]


# One character in either file: a digit, one in the comment, a newline more or less at the end, CR LF.
END = re.compile(r"(;\n}\n)(\Z|\"\n)")           # the end of step.c, in the file or in the literal
CHANGES = {"digit": lambda t: t.replace(" / 1.0)", " / 3.0)", 1),
           "comment": lambda t: t.replace("one statement per", "one-statement per", 1),
           "newline added": lambda t: END.sub(r"\1\n\2", t, count=1),
           "newline removed": lambda t: END.sub(lambda m: m[1][:-1] + m[2], t, count=1),
           "carriage return": lambda t: END.sub(lambda m: m[1][:-3] + "\r" + m[1][-3:] + m[2], t, count=1)}


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("side", ["step.c", "Chain.lean"])
@pytest.mark.parametrize("case", CASES)
def test_one_different_character_stops_before_the_compiler(check, derived, files, monkeypatch, change, side, case):
    monkeypatch.setattr(check.pipeline, "c_test", lambda *a: pytest.fail("the C was compiled"))
    chain, step_c, checked = files(case)
    path = step_c if side == "step.c" else chain
    old = path.read_bytes().decode()
    k = 0 if path == step_c else old.index(pipeline.SOURCE)
    new = old[:k] + CHANGES[change](old[k:])
    assert abs(len(new) - len(old)) <= 1 and new != old
    path.write_bytes(new.encode())
    with pytest.raises(SystemExit) as stop:
        check.compile_and_test(case, derived[case].kernel(), chain, step_c, checked)
    assert str(stop.value) == "NOT CHECKED: the text in Chain.lean is not the text of step.c"        # exit code 1


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
@pytest.mark.parametrize("case", CASES)
def test_the_compiled_text_is_run_float_bit_for_bit(check, derived, files, case):
    message = check.compile_and_test(case, derived[case].kernel(), *files(case))
    assert message == RECORD["c_test"]["results"][case]
    assert " ".join(pipeline.CFLAGS) in RECORD["c_test"]["compiler"]


def test_the_note_gives_the_length_of_the_reader():
    lines = len((DIR / "CReader.lean").read_text().splitlines())
    assert f"{lines} lines" in (DIR.parent / "C_READER.md").read_text()
