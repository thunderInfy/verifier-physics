"""Shared, session-scoped results of the expensive checks, so a report several tests read is computed
once per session. Each fixture returns what the uncached call would; callers get their own copy."""
import copy
import functools
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from physverify.schemes import check

ROOT = Path(__file__).resolve().parent.parent
# Round 2 of the reading-policy measurement: the commit of main the scorer ran at, and its child, which committed
# the record (tests/test_policy_dev_round2.py says how we know).
SCORED_COMMIT = "693daff646066e1f9e8b208f79104b32bbd37dd9"
SCORE_COMMIT = "369ed42c494468b629f8e319c7f9ba71dfd9feab"


def pytest_configure(config):
    # Registered here, not in pyproject.toml: pyproject.toml is an input of paper_numbers.py's lean_replay hash.
    config.addinivalue_line("markers", "slow: tests that take about a minute (deselect with -m 'not slow')")


@pytest.fixture(autouse=True)
def recursion_limit_kept(request):
    """An error for a test that leaves Python's recursion limit changed; the limit is put back for the next test.
    A sum that is too deep is refused by that limit, so a later test may see no refusal. Not covered: a change made
    while a file is collected or by a fixture with a wider scope than one test."""
    before = sys.getrecursionlimit()
    yield
    after = sys.getrecursionlimit()
    if after != before:
        sys.setrecursionlimit(before)
        pytest.fail(f"{request.node.nodeid} changed the recursion limit from {before} to {after}", pytrace=False)


@pytest.fixture
def limit_1000():
    """Python's default recursion limit, whatever it was before. Yields a function that sets it again."""
    before = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    yield lambda: sys.setrecursionlimit(1000)
    sys.setrecursionlimit(before)


def _git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)


def is_shallow() -> bool:
    return _git("rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true"


def fail_unless_shallow(why: str) -> None:
    """For a test that found nothing in the history: skips in a shallow clone (where that proves nothing), fails in a
    full one (CI fetches the full history, so there it is a real failure). See tests/SKIPS.md."""
    if is_shallow():
        pytest.skip(f"shallow clone: {why}")
    pytest.fail(f"{why}, and this clone has the full history")


def assert_on_history(rev: str) -> str:
    """`rev` (a commit a test reads with git) is an ancestor of HEAD; returns its full id. A commit of a work branch
    that was rebased before its merge is in no clone but the one it was made in (CI clones main), so a test that
    reads it fails there and nowhere else. Fails if the commit is here and not an ancestor of HEAD, or if it is
    missing from a full clone; skips only in a shallow clone, where it cannot be told."""
    full = _git("rev-parse", "--verify", "--quiet", rev + "^{commit}")
    if full.returncode:
        fail_unless_shallow(f"commit {rev} is not in this clone: a test may read only a commit of main's history")
    full = full.stdout.decode().strip()
    assert _git("merge-base", "--is-ancestor", full, "HEAD").returncode == 0, \
        f"commit {rev} is not an ancestor of HEAD: a test may read only a commit of main's history"
    return full


def show_on_history(rev: str, rel: str) -> bytes:
    """`git show <rev>:<rel>`, after `assert_on_history(rev)`; `rev` may end in `^`, `~n` (checked as written)."""
    assert_on_history(rev)
    got = _git("show", f"{rev}:{rel}")
    assert got.returncode == 0, got.stderr.decode()
    return got.stdout


def assert_moved_under_entry(rel: str, before: str, entry_name: str) -> None:
    """A file that earlier entries pin by sha256 `before` was changed under the later prereg entry `entry_name`
    (benchmark/prereg/): the entry names `before` and the file's sha256 now, and at the commit that added the entry
    (found with git log) the file still had `before`, so the entry was committed before the change."""
    import hashlib
    entry = ROOT / "benchmark" / "prereg" / entry_name
    text = entry.read_text(encoding="utf-8")
    now = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    assert before in text, f"{entry_name} does not name {rel}'s sha256 before ({before})"
    assert now in text, f"{entry_name} does not name {rel}'s sha256 now ({now})"
    added = _git("log", "--no-renames", "--diff-filter=A", "--format=%H", "--",
                 str(entry.relative_to(ROOT))).stdout.decode().split()
    if not added:
        fail_unless_shallow(f"no commit adds {entry_name}")
    assert len(added) == 1, added
    assert hashlib.sha256(show_on_history(added[0], rel)).hexdigest() == before, \
        f"{rel} had already changed when {entry_name} was committed"


def prereg_index():
    """benchmark/prereg/index.py as a module: `entries()`, `lines()` and `text()` give the dated entries of the
    preregistration in order (the frozen ARTIFACT_PREREG.md's dated lines, then the files of benchmark/prereg/)."""
    import importlib.util
    if "prereg_index" not in sys.modules:
        spec = importlib.util.spec_from_file_location("prereg_index", ROOT / "benchmark" / "prereg" / "index.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        sys.modules["prereg_index"] = mod
    return sys.modules["prereg_index"]


@functools.cache
def _scheme_rows() -> tuple:
    import importlib.util
    spec = importlib.util.spec_from_file_location("_scheme_rows_measure_lean",
                                                  ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return tuple(mod.scheme_units())


def scheme_rows() -> list[tuple[str, Path]]:
    """(id, file) of every example scheme row: papers/scheme-claims/measure_lean.py's scheme_units(). The eight
    Burgers rows are files generated from specs/burgers.json (measure_lean.REPLACED) and keep their schemes/ id."""
    return list(_scheme_rows())


def scheme_file(name: str) -> Path:
    """The file of the example scheme row schemes/<name>.json (for a replaced Burgers row: its generated file)."""
    return dict(_scheme_rows())[f"schemes/{name}.json"]


@pytest.fixture(scope="session")
def scored_tree(tmp_path_factory):
    """The repository as it was at SCORED_COMMIT, exported with `git archive` into a temporary directory: the
    round-2 scorer and every file it reads, as they were when round 2 was scored. Tests of the round-2 record run
    there, so they do not follow the working tree. Checked first: SCORED_COMMIT is the parent of SCORE_COMMIT.
    Skips only in a shallow clone; fails in a full clone that lacks the commit (CI fetches the full history)."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    assert_on_history(SCORED_COMMIT)
    assert git("rev-parse", f"{SCORE_COMMIT}^").stdout.decode().strip() == SCORED_COMMIT
    archive = git("archive", "--format=tar", SCORED_COMMIT)
    assert archive.returncode == 0, archive.stderr.decode()
    out = tmp_path_factory.mktemp("scored_commit")
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        tar.extractall(out, filter="data")
    return out


@pytest.fixture(scope="session")
def checked():
    """check(spec, *grids), memoized on its arguments for the session (a deep copy per call, so one
    test cannot change what another sees)."""
    cache = {}

    def run(spec, *args):
        key = json.dumps([spec, args], sort_keys=True, default=repr)
        if key not in cache:
            cache[key] = check(spec, *args)
        return copy.deepcopy(cache[key])
    return run


STD_AXIOMS = ["Classical.choice", "Quot.sound", "propext"]


def fake_lean_store(monkeypatch, tmp_path, citations: dict | None, name: str = "lean_measured_fake001.json") -> Path:
    """A measured Lean store for physverify/schemes/lean_cite.py to read, in a temporary root: a paper_numbers.py
    with only its MAIN_STORE line and the store, whose registry citations are `citations` (short name -> entry;
    None: a registry without a citations block, as the stores before it had). lean_cite.ROOT points there."""
    from physverify.schemes import lean_cite
    root = tmp_path / "fake-root"
    (root / "papers" / "scheme-claims").mkdir(parents=True, exist_ok=True)
    (root / "papers" / "scheme-claims" / "paper_numbers.py").write_text(f'MAIN_STORE = HERE / "{name}"\n')
    reg = {"theorems": {}} if citations is None else {"theorems": {}, "citations": citations}
    (root / "papers" / "scheme-claims" / name).write_text(json.dumps({"registry": reg}))
    monkeypatch.setattr(lean_cite, "ROOT", root)
    monkeypatch.setattr(lean_cite, "_cache", {})
    return root / "papers" / "scheme-claims" / name


def accepted(*names, full=lambda n: n, axioms=STD_AXIOMS) -> dict:
    """Registry citations holding each name accepted under full(name) (the bare name: a file with no namespace)."""
    return {n: {"theorem": full(n), "axioms": list(axioms), "status": "accepted"} for n in names}
