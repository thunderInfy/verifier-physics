"""The record of `research/lagrangian-to-code/lean/check_c_reader.py` (link 7a: Lean reads the generated C back as the
program of link 6), compared with the files, and the comparison of bytes. No Lean here: that is the script itself."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

from physverify import kernel_c, pipeline

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
RECORD = json.loads((DIR / "check_c_reader.json").read_text())
CC = shutil.which("cc")
CASES = ("Harmonic", "Quartic")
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
def pair(check, derived, texts, tmp_path):
    """The harmonic Lean file and step.c, as the script writes them."""
    lean_file, step_c = tmp_path / "Harmonic.lean", tmp_path / "Harmonic-step.c"
    lean_file.write_text(check.theorem_file("Harmonic", derived["Harmonic"], texts["Harmonic"]), encoding="utf-8")
    step_c.write_bytes(texts["Harmonic"].encode())
    return lean_file, step_c


# ---------------------------------------------------------------- the record is about these files

def test_the_record_is_about_the_files_in_the_repository(check):
    assert RECORD["sources"] == check.hashes(), AGAIN
    assert RECORD["check_py_sha256"] == check.sha256(DIR / "check_c_reader.py"), AGAIN
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip(), AGAIN
    assert RECORD["lake_manifest_sha256"] == check.sha256(ROOT / "lean/lake-manifest.json"), AGAIN


def test_the_record_is_about_the_c_the_pipeline_prints_now(check, derived, texts):
    assert RECORD["texts"] == check.text_hashes(texts), AGAIN
    assert RECORD["modules"] == check.module_hashes(check.modules(derived, texts)), AGAIN


def test_the_composed_statement_is_link_6_of_the_pipeline(check, derived):
    for case, prog, module in (("Harmonic", "midpointProg", check.pipeline),
                               ("Quartic", "(quarticProg 18)", check.pipeline_quartic)):
        link6 = next(i.statement for i in module.lean_items(derived[case]) if i.name == "link6")
        says, K = RECORD["statements"][case], derived[case].kernel()
        read = f"readStep {K.n} {len(K.params())} source"
        inner = prog.strip("()")
        assert says["reads_back"] == f"{read} = some ({inner})"
        assert says["text_to_bound"] == (f"(∃ P, {read} = some P) ∧ ∀ P, {read} = some P → "
                                         + link6.replace(f"Link6 {prog}", "Link6 P", 1))


def test_only_the_three_axioms_and_no_failed_run():
    assert set(RECORD["axioms"]) == {f"PhysVerify.LagrangianToCode.CReader.{c}.{t}"
                                     for c in CASES for t in ("reads_back", "text_to_bound")}
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    assert all(set(ax) <= allowed for ax in RECORD["axioms"].values())
    assert set(RECORD["axioms_of_the_changed_texts"]) <= allowed
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())


def test_every_changed_text_is_recorded(check):
    assert RECORD["changed_texts"] == {n: {"file": c, "result": e} for n, (c, _, e) in check.MUTANTS.items()}


# ---------------------------------------------------------------- the bytes

def test_the_lean_literal_gives_the_text_back(check, texts):
    for text in (*texts.values(), 'a "quoted" \\n \\\\ ??/\n', "tab\t cr\r\n \u00e9"):
        assert check.decode(f"{check.SOURCE}{check.literal(text)}\n") == text


@pytest.mark.parametrize("lean", ['def source : String := "a\\nb"\n', 'def source : String := "a" ++ "b"\n',
                                  'def source : String := "a"\ndef source : String := "a"\n', "def source := 1\n"])
def test_the_decoder_refuses_what_it_does_not_know(check, lean):
    with pytest.raises(ValueError):
        check.decode(lean)


def test_equal_bytes_pass(check, pair, texts):
    assert check.same_bytes(*pair) == texts["Harmonic"]


# One character in either file: a digit, one in the comment, a newline more or less at the end, CR LF.
CHANGES = {"digit": lambda t: t.replace("t_qn = (((((4.0", "t_qn = (((((5.0"),
           "comment": lambda t: t.replace("harmonic oscillator:", "harmonic oscillator;"),
           "newline added": lambda t: t.replace("    z[0] = t_qn;\n}\n", "    z[0] = t_qn;\n}\n\n"),
           "newline removed": lambda t: t.replace("    z[0] = t_qn;\n}\n", "    z[0] = t_qn;\n}"),
           "carriage return": lambda t: t.replace("z[0] = t_qn;\n", "z[0] = t_qn;\r\n")}


@pytest.mark.parametrize("change", CHANGES)
@pytest.mark.parametrize("side", ["step.c", "lean"])
def test_one_different_character_stops_before_the_compiler(check, derived, pair, monkeypatch, change, side):
    monkeypatch.setattr(check.pipeline, "c_test", lambda *a: pytest.fail("the C was compiled"))
    path = pair[side == "step.c"]
    old = path.read_bytes().decode()
    new = CHANGES[change](old)
    assert abs(len(new) - len(old)) <= 1 and new != old
    path.write_bytes(new.encode())
    with pytest.raises(SystemExit) as stop:
        check.compile_and_test("Harmonic", derived["Harmonic"].kernel(), *pair)
    assert str(stop.value).startswith("NOT CHECKED: the text in Harmonic.lean is not the text of")   # exit code 1


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
@pytest.mark.parametrize("case", CASES)
def test_the_compiled_text_is_run_float_bit_for_bit(check, derived, texts, tmp_path, case):
    lean_file, step_c = tmp_path / f"{case}.lean", tmp_path / "step.c"
    lean_file.write_text(f"{check.SOURCE}{check.literal(texts[case])}\n")
    step_c.write_bytes(texts[case].encode())
    message = check.compile_and_test(case, derived[case].kernel(), lean_file, step_c)
    assert message == RECORD["c_test"]["results"][case]
    assert RECORD["c_test"]["flags"] == pipeline.CFLAGS


def test_the_note_gives_the_length_of_the_reader():
    lines = len((DIR / "CReader.lean").read_text().splitlines())
    assert f"{lines} lines" in (DIR.parent / "C_READER.md").read_text()
