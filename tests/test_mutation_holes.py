"""The real holes found by the mutation run (benchmark/mutation/): survivors that were read post hoc (by an automated language-model session), and
classed as a wrong checker that no fast test catches. One test per hole, marked xfail(strict=True): it runs one
fast test file (the cheapest one that executes the mutated statement; for a statement no test executes, the
module's own test file) in a child process in which the one module is imported with the mutant's token
replaced, and asserts that a test there fails. Today none does, so the test fails as expected. When a test
that catches the mutant is added to that file (or the checker is changed so that an existing test catches
it), the test here passes, strict xfail turns that into an error, and the entry gets a `closed_since` naming
the test: the hole is closed, and from then on `test_closed_hole` asserts that it stays caught. (The run was
made on an older commit than the one these tests were written on; one hole was already caught by a test
added in between.)

The checkers are not changed by these tests and no mutant is written into the repository's files: the mutated
source exists only in pytest's temporary directory, and an import hook in the child process compiles it in
place of the module's own source (the module keeps its real path, so files it finds relative to itself are
found). A module that a test loads by file path instead of by import is not replaced."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark" / "mutation"
ROWS = {r["id"]: r for r in map(json.loads, (OUT / "results.jsonl").read_text().splitlines()[1:])}
HOLES = {i: h for i, h in json.loads((OUT / "survivors_posthoc.json").read_text()).items() if h["class"] == "hole"}
OPEN = {i: h for i, h in HOLES.items() if "closed_since" not in h}      # the run was made on an older commit:
CLOSED = {i: h for i, h in HOLES.items() if "closed_since" in h}        # a test added since may catch a mutant
RUNNER = """
import importlib.abc, importlib.machinery, importlib.util, sys, pytest
name, path, mutated = sys.argv[1:4]

class Loader(importlib.machinery.SourceFileLoader):
    def get_source(self, fullname):
        return open(mutated).read()
    def get_code(self, fullname):                    # never the cached bytecode of the real source
        return compile(open(mutated).read(), path, "exec")

class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, search, target=None):
        if fullname == name:
            return importlib.util.spec_from_file_location(fullname, path, loader=Loader(fullname, path))

sys.meta_path.insert(0, Finder())
sys.exit(pytest.main(sys.argv[4:]))
"""


class StillOpen(Exception):
    """No test of the named file fails with the mutant applied."""


def suite_fails_with(ident: str, target: str, tmp_path: Path, mutate: bool = True) -> bool:
    """Whether `target` (a file of tests/, or one test of it as `tests/<file>::<test>`) fails when the module of the
    mutant `ident` is imported with the mutant's line (with `mutate=False`: with its own source, through the same
    hook). The line is found by its text (the file may have changed since the sample was drawn); the test is
    skipped if that text is no longer there exactly once."""
    path, rec = ident.rsplit(":", 3)[0], ROWS[ident]
    lines = (ROOT / path).read_text().split("\n")
    at = [n for n, line in enumerate(lines) if line.strip() == rec["orig"]]
    if len(at) != 1:
        pytest.skip(f"the mutated line of {ident} is not in {path} exactly once any more")
    if mutate:
        line = lines[at[0]]
        lines[at[0]] = line[:len(line) - len(line.lstrip())] + rec["mut"]
    (tmp_path / "mutant.py").write_text("\n".join(lines))
    run = subprocess.run([sys.executable, "-c", RUNNER, path[:-3].replace("/", "."), str(ROOT / path), str(tmp_path / "mutant.py"),
                          "-x", "-q", "-p", "no:cacheprovider", target if "::" in target else f"tests/{target}"],
                         cwd=ROOT, capture_output=True, text=True, timeout=1800,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
    if run.returncode not in (0, 1, 2):          # 1: a test failed; 2: a test file failed at collection
        raise RuntimeError(f"pytest exit {run.returncode}:\n" + run.stdout[-2000:] + run.stderr[-2000:])
    return run.returncode != 0


def test_the_mechanism_sees_a_killed_mutant_and_passes_without_one(tmp_path):
    """Not vacuous in either direction: a mutant the run recorded as KILLED by tests/test_harten_class.py makes that
    file fail here, and the same file passes through the same hook when the line is left as it is."""
    ident = "physverify/schemes/exactlp.py:59:22:arith_add_sub"
    assert ROWS[ident]["outcome"] == "KILLED" and ROWS[ident]["first_fail"].startswith("tests/test_harten_class.py::")
    assert suite_fails_with(ident, "test_harten_class.py", tmp_path)
    assert not suite_fails_with(ident, "test_harten_class.py", tmp_path, mutate=False)


# Holes whose mutated line is no longer in its file exactly once: the code was rewritten since the mutation run, so
# the mutant cannot be applied and `suite_fails_with` skips them. Listed so a new drift fails here instead of
# turning one more hole into a silent skip (tests/SKIPS.md). Found 2026-12-11.
DRIFTED = {
    "physverify/schemes/checks.py:428:87:const_plus1",
    "physverify/schemes/limiters.py:619:60:cmp_ge_gt",
    "physverify/schemes/ssp.py:628:12:cmp_eq_ne",
}


def test_the_holes_whose_line_moved_are_the_listed_ones():
    def count(ident):
        path = ident.rsplit(":", 3)[0]
        return sum(line.strip() == ROWS[ident]["orig"] for line in (ROOT / path).read_text().split("\n"))
    assert {i for i in HOLES if count(i) != 1} == DRIFTED


def test_every_hole_has_its_test_here():
    names = {f"tests/test_mutation_holes.py::test_{'closed_' * (i in CLOSED)}hole[{h['slug']}]" for i, h in HOLES.items()}
    assert names == {h["test"] for h in HOLES.values()} and len(names) == len(HOLES)
    assert all(ROWS[i]["outcome"] == "SURVIVED" and (ROOT / "tests" / h["test_file"]).is_file() for i, h in HOLES.items())


@pytest.mark.parametrize("ident", [pytest.param(i, id=h["slug"]) for i, h in CLOSED.items()])
def test_closed_hole(ident, tmp_path):
    """A hole of the run's commit that a test added to the named file since then catches: it stays caught. Only
    that one test (`closed_since`) is run with the mutant applied, not its whole file: it is the test that closes
    the hole, and running one test keeps this file fast. `test_closing_tests_pass_on_the_real_code` is the other
    half: the same tests pass without a mutant, so a failure here is the mutant's doing."""
    assert (ROOT / CLOSED[ident]["closed_since"].split("::")[0]).name == CLOSED[ident]["test_file"]
    assert suite_fails_with(ident, CLOSED[ident]["closed_since"], tmp_path)


def test_closing_tests_pass_on_the_real_code():
    """Every `closed_since` test exists and passes on the unmutated code (one child process for all of them), so
    `test_closed_hole` cannot pass because a closing test is broken or was renamed away (pytest exits 4 on an id
    that matches nothing, which fails here)."""
    ids = sorted({h["closed_since"] for h in CLOSED.values()})
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *ids], cwd=ROOT, capture_output=True,
                         text=True, timeout=1800, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"})
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-2000:]


@pytest.mark.parametrize("ident", [pytest.param(i, id=h["slug"]) for i, h in OPEN.items()])
@pytest.mark.xfail(strict=True, raises=StillOpen,
                   reason="mutation hole: no test of the named file fails with this mutant applied (see survivors_posthoc.json)")
def test_hole(ident, tmp_path):
    """Only StillOpen is the expected failure: an error of the mechanism itself fails the test for real."""
    if not suite_fails_with(ident, OPEN[ident]["test_file"], tmp_path):
        raise StillOpen(OPEN[ident]["why"])
