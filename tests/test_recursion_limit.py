"""The fixture of conftest.py that reports a test which leaves Python's recursion limit changed."""
import os
import subprocess
import sys
from pathlib import Path

INNER = '''
import sys
import pytest

@pytest.fixture(autouse=True)
def raised():
    """As in test_derived_cfl_check.py: another limit for the tests of one file, put back after each."""
    old = sys.getrecursionlimit()
    assert old == 1000
    if RAISE:
        sys.setrecursionlimit(20000)
    yield
    if RAISE:
        sys.setrecursionlimit(old)

def test_a():
    sys.setrecursionlimit(5000)

def test_b():
    sys.setrecursionlimit(6000)
    assert False

def test_c():
    pass
'''


def test_a_test_that_leaves_the_limit_changed_is_an_error(tmp_path):
    (tmp_path / "test_leaks.py").write_text(INNER.replace("RAISE", "False"))
    (tmp_path / "test_restores.py").write_text(INNER.replace("RAISE", "True"))
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "conftest", "-p", "no:cacheprovider", "."],
                          cwd=tmp_path, env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
                          capture_output=True, text=True)
    out = done.stdout
    assert done.returncode == 1, out + done.stderr
    assert "2 failed, 4 passed, 2 errors" in out, out             # each test starts at 1000, also after a leak
    assert "test_leaks.py::test_a changed the recursion limit from 1000 to 5000" in out
    assert "test_leaks.py::test_b changed the recursion limit from 1000 to 6000" in out
    assert "test_restores.py::test_a changed" not in out
