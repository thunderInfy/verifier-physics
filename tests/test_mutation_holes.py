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
found). A module that a test loads by file path instead of by import is not replaced.

Mutated lines are found by their text, never by the line number in a mutant's id: lines added or removed above
one (line drift) change nothing here. A hole re-derived on rewritten code (`resited`) is resolved by
`resolve_resited`, which fails with the record named if its line's text is not in the file exactly once."""

import functools
import importlib.util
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
RESITED = {i: h["resited"] for i, h in HOLES.items() if "resited" in h}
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


@functools.cache
def _mutate_tool():
    """tools/mutate.py, loaded by path: `import mutate` would shadow another tool's module."""
    spec = importlib.util.spec_from_file_location("_holes_mutate", ROOT / "tools" / "mutate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def resolve_resited(ident: str) -> tuple[str, str, dict]:
    """The site of the `resited` record of hole `ident` in the current file: (path, source, site), the site being
    one of `tools/mutate.py`'s `sites` (1-based `line`). The record's `id` (`path:line:col:op`) is the historical
    record of where the mutant was re-derived; the line is found by its text instead (`.strip()` equal to `orig`),
    so lines added or removed above it do not matter. That text must be in the file exactly once, and on that line
    the site must be the one `sites` draws at the recorded column with the recorded operator; anything else fails
    here with the record named (a rewritten line needs its record re-derived by hand)."""
    rec = RESITED[ident]
    path, line, col, op = rec["id"].rsplit(":", 3)
    src = (ROOT / path).read_text()
    at = [n for n, text in enumerate(src.split("\n"), 1) if text.strip() == rec["orig"]]
    assert len(at) == 1, (
        f"resited record {rec['id']} of hole {ident}: its line ({rec['orig']!r}) is in {path} {len(at)} times, not once"
        + (": the line was rewritten, so the record in benchmark/mutation/survivors_posthoc.json needs re-deriving by "
           "hand on the current code" if not at else ": the text no longer names one line"))
    site = next((s for s in _mutate_tool().sites(src) if (s["line"], s["col"], s["op"]) == (at[0], int(col), op)), None)
    assert site is not None, (f"resited record {rec['id']} of hole {ident}: tools/mutate.py draws no {op} site at column "
                              f"{col} of {path}:{at[0]} (the line found by its text; recorded at line {line})")
    return path, src, site


def suite_fails_with(ident: str, target: str, tmp_path: Path, mutate: bool = True) -> bool:
    """Whether `target` (a file of tests/, or one test of it as `tests/<file>::<test>`) fails when the module of the
    mutant `ident` is imported with the mutant's line (with `mutate=False`: with its own source, through the same
    hook). The line is found by its text (the file may have changed since the sample was drawn); the test is
    skipped if that text is no longer there exactly once. A hole whose line was rewritten since the run carries a
    `resited` record: the same operator applied to the line that now carries the same logic, re-derived by hand
    (see `test_resited_mutants_are_the_run_s_operator_on_the_current_line`); that mutant is applied instead, at the
    site `resolve_resited` finds by the line's text (a resited line that is not there exactly once fails, it is
    not skipped)."""
    if ident in RESITED:
        path, src, site = resolve_resited(ident)
        mutated = _mutate_tool().apply(src, site) if mutate else src
    else:
        rec = ROWS[ident]
        path = rec["id"].rsplit(":", 3)[0]
        lines = (ROOT / path).read_text().split("\n")
        at = [n for n, line in enumerate(lines) if line.strip() == rec["orig"]]
        if len(at) != 1:
            pytest.skip(f"the mutated line of {ident} is not in {path} exactly once any more")
        if mutate:
            line = lines[at[0]]
            lines[at[0]] = line[:len(line) - len(line.lstrip())] + rec["mut"]
        mutated = "\n".join(lines)
    (tmp_path / "mutant.py").write_text(mutated)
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


# Holes whose mutated line (the `resited` one if there is one) is no longer in its file exactly once: the code was
# rewritten, so the mutant cannot be applied and `suite_fails_with` skips them. Listed so a new drift fails here
# instead of turning one more hole into a silent skip (tests/SKIPS.md). On 2026-12-11 three closed holes were found
# drifted (checks.py:428, limiters.py:619, ssp.py:628); each was re-derived on the current code as a `resited`
# mutant in survivors_posthoc.json and is killed there by its closing test, so none is drifted now.
DRIFTED: set[str] = set()


def _current(ident: str) -> dict:
    return HOLES.get(ident, {}).get("resited") or ROWS[ident]


def test_the_holes_whose_line_moved_are_the_listed_ones():
    def count(ident):
        rec = _current(ident)
        return sum(line.strip() == rec["orig"] for line in (ROOT / rec["id"].rsplit(":", 3)[0]).read_text().split("\n"))
    assert {i for i in HOLES if count(i) != 1} == DRIFTED


def _changed(a: str, b: str) -> tuple[str, str]:
    """The parts of `a` and `b` between their common prefix and common suffix: the token a mutant replaced."""
    p = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    s = 0
    while s < min(len(a), len(b)) - p and a[-1 - s] == b[-1 - s]:
        s += 1
    return a[p:len(a) - s], b[p:len(b) - s]


def test_resited_mutants_are_the_run_s_operator_on_the_current_line():
    """A `resited` mutant is a site that tools/mutate.py itself draws in the current file, on the line whose text is
    the record's `orig` (found by `resolve_resited`; the recorded line number may have drifted, which is not a
    failure) at the recorded column, with the run's operator, and it makes the same token change as the run's
    mutant (e.g. `>=` -> `>`). That the line carries the same logic as the run's line is a reading (its `how` and
    `rewritten_in`), not something this test can decide."""
    assert len(RESITED) == 3
    for ident, r in RESITED.items():
        op = r["id"].rsplit(":", 1)[1]
        assert op == ident.rsplit(":", 1)[1]
        path, src, site = resolve_resited(ident)
        assert src.split("\n")[site["line"] - 1].strip() == r["orig"]
        assert _mutate_tool().apply(src, site).split("\n")[site["line"] - 1].strip() == r["mut"]
        assert _changed(r["orig"], r["mut"]) == _changed(ROWS[ident]["orig"], ROWS[ident]["mut"])


@pytest.mark.parametrize("ident", [pytest.param(i, id=HOLES[i]["slug"]) for i in RESITED])
def test_resited_closing_test_passes_through_the_hook_without_the_mutant(ident, tmp_path):
    """The other half of `test_closed_hole` for a resited hole: with the module at its new path imported through
    the same hook but unmutated, the closing test passes, so the kill is the mutant's doing."""
    assert not suite_fails_with(ident, CLOSED[ident]["closed_since"], tmp_path, mutate=False)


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
