"""The record of `research/lagrangian-to-code/lean/check_c_loop_reader.py` (Lean reads the C with loops of the chain back as
`chainProg n D J`), compared with the files, and a short test of the compiled C. No Lean here: that is the script itself."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

from physverify import chain_c, pipeline

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
RECORD = json.loads((DIR / "check_c_loop_reader.json").read_text())
CC = shutil.which("cc")
AGAIN = "run check_c_loop_reader.py --write again"


@pytest.fixture(scope="module")
def check():
    """The check script as a module, without leaving compiled files or modules behind."""
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location("check_c_loop_reader", DIR / "check_c_loop_reader.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.dont_write_bytecode = old


@pytest.fixture(scope="module")
def texts(check):
    return {case: chain_c.chain(*case) for case in check.INSTANCES}


# ---------------------------------------------------------------- the record is about these files

def test_the_record_is_about_the_files_in_the_repository(check):
    assert RECORD["sources"] == check.hashes(), AGAIN
    assert RECORD["check_py_sha256"] == check.sha256(DIR / "check_c_loop_reader.py"), AGAIN
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip(), AGAIN
    assert RECORD["lake_manifest_sha256"] == check.sha256(ROOT / "lean/lake-manifest.json"), AGAIN


def test_the_record_is_about_the_c_that_is_printed_now(check, texts):
    assert RECORD["texts"] == check.digest({check.name_of(*c): t for c, t in texts.items()}), AGAIN
    assert RECORD["modules"] == check.digest(check.modules(texts)), AGAIN


def test_only_the_three_axioms_and_no_failed_run(check):
    names = {*(f"{check.SPACE}.{t}" for t in check.GENERAL), *(f"{check.name_of(*c)}.reads_back" for c in check.INSTANCES),
             *(f"changed{k}" for k in range(len(check.MUTANTS)))}
    assert set(RECORD["axioms"]) == names
    assert all(set(ax) <= {"propext", "Classical.choice", "Quot.sound"} for ax in RECORD["axioms"].values())
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())


def test_every_instance_says_chainProg_and_every_change_is_one_theorem(check, texts):
    """A change gives `= none`, or a program other than `chainProg`. No proof has to fail, so none can fail by accident."""
    for (n, J, slope), text in texts.items():
        lean = check.instance_file((n, J, slope), text)
        assert f"theorem reads_back : readLoops {2 * n} 1 source = some (chainProg {n} {slope}D {J}) := by" in lean
        assert pipeline.decode(lean) == text
    assert RECORD["changed"] == check.results()
    lean = "".join(check.changed_files(texts[check.CHANGED]).values())
    for k, expected in enumerate(RECORD["changed"].values()):
        says = lean.split(f"theorem changed{k} : ")[1].split(" := by")[0]
        assert says.endswith(" = none" if expected == check.REFUSED else "= some P ∧ P ≠ chainProg 32 sexticD 20")


# ---------------------------------------------------------------- the printer and the compiled C

def test_the_text_grows_only_by_the_digits_of_n(texts):
    assert len(texts[1024, 20, "sextic"].splitlines()) == len(texts[1, 20, "sextic"].splitlines())
    for n, J in ((0, 1), (1, 0)):
        with pytest.raises(ValueError):
            chain_c.chain(n, J, "sextic")


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
@pytest.mark.parametrize("case", [(1, 20, "sextic"), (3, 2, "quartic"), (32, 20, "sextic")])
def test_the_compiled_text_is_the_assignment_list_of_chainProg_bit_for_bit(check, case, tmp_path):
    n = case[0]
    starts = [([0.3 / (i + 1) for i in range(n)], [(-1) ** i * 0.1 for i in range(n)])]
    assert check.same_bits(case, starts, 20, tmp_path, pipeline.CFLAGS)["doubles"] == 40 * n


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_a_changed_text_does_not_give_these_bits(check, tmp_path):
    text = check.MUTANTS["t_d[i + 1] to t_d[i]"][0](chain_c.chain(*check.CHANGED))
    with pytest.raises(AssertionError, match="differ"):
        check.same_bits(check.CHANGED, [([0.3] * 32, [0.1] * 32)], 2, tmp_path, pipeline.CFLAGS, text)


def test_the_note_gives_the_length_of_the_reader():
    lines = len((DIR / "CLoopReader.lean").read_text().splitlines())
    assert f"{lines} lines" in (DIR.parent / "C_LOOP_READER.md").read_text()
