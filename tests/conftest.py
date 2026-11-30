"""Shared, session-scoped results of the expensive checks, so a report several tests read is computed
once per session. Each fixture returns what the uncached call would; callers get their own copy."""
import copy
import io
import json
import subprocess
import tarfile
from pathlib import Path

import pytest

from physverify.schemes import check

ROOT = Path(__file__).resolve().parent.parent
# Round 2 of the reading-policy measurement: the commit of main the scorer ran at, and its child, which committed
# the record (tests/test_policy_dev_round2.py says how we know).
SCORED_COMMIT = "693daff646066e1f9e8b208f79104b32bbd37dd9"
SCORE_COMMIT = "369ed42c494468b629f8e319c7f9ba71dfd9feab"


@pytest.fixture(scope="session")
def scored_tree(tmp_path_factory):
    """The repository as it was at SCORED_COMMIT, exported with `git archive` into a temporary directory: the
    round-2 scorer and every file it reads, as they were when round 2 was scored. Tests of the round-2 record run
    there, so they do not follow the working tree. Checked first: SCORED_COMMIT is the parent of SCORE_COMMIT.
    Skips, saying why, in a clone that does not hold the commit (a shallow checkout); CI fetches the full
    history."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    try:
        have = git("cat-file", "-e", SCORED_COMMIT + "^{commit}").returncode == 0
    except OSError as e:
        pytest.skip(f"git cannot be run here ({e}): the scored commit cannot be exported")
    if not have:
        pytest.skip(f"commit {SCORED_COMMIT} is not in this clone (a shallow checkout?): the round-2 scorer as it "
                    "was scored cannot be exported; fetch the full history to run this test")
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
