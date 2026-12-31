"""What the record says about the run (runs.py), and that a VERIFIED says what it is about.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -v -rs research/code-audit/hllc/test_runs.py
"""
import os
import subprocess
import sys

import pytest

pytest.importorskip("pycparser")
sympy = pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clock  # noqa: E402
import judge  # noqa: E402
import judge_join  # noqa: E402
import runs  # noqa: E402
import wiring  # noqa: E402
sys.path[:] = before
MAP = os.path.join(HERE, "examples", "struct", "map.json")
SWAPS = "Filename\t\t\t\tType\t\tSize\t\tUsed\t\tPriority\n"


@pytest.fixture(scope="module")
def record():
    os.environ[runs.JOBS] = "2"
    try:
        return judge.judge(MAP)
    finally:
        del os.environ[runs.JOBS]


def test_the_record(record):
    r = record["run"]
    assert r["standard memory limits"] == {"soft": "4 GB", "hard": "6 GB"}
    assert r["limits are the standard ones"] == (record["memory_limits"] == r["standard memory limits"])
    assert r["judges side by side"] == "2" and r["sympy"] == sympy.__version__ and r["ground types"] == "python"
    assert r["swap"] == "not told" or all(set(x) == {"name", "size_kb", "used_kb"} for x in r["swap"])
    text = judge.summary(record)
    assert "judges side by side: 2" in text and f"sympy {sympy.__version__} with python integers" in text


def test_the_order_of_the_proofs(record):
    order = record["order of the proofs"]
    assert len(order) == len(set(order)) and order[0] == "direction 0: joining"
    for r in record["directions"]:
        mine = [x.split(": ")[1] for x in order if x.startswith(f"direction {r['direction']}: ")]
        assert mine[0] == "joining" and set(mine[1:]) == set(r["verdicts"]), r["direction"]


def test_the_paths_of_the_file(record):
    p, each = record["paths in all"], [x for r in record["directions"] for x in r["joining"]["(ii-a)"]["counts"]]
    assert p["in all"] == sum(x["in all"] for x in each) == p["hit"] + p[wiring.NEVER_RUN] + p["neither"] > 0
    assert p["directions without numbers"] == []
    assert f"paths: {p['hit']} hit, {p[wiring.NEVER_RUN]} never run, empty over the reals, {p['neither']} neither" in judge.summary(record)


def test_a_direction_without_numbers_is_named():
    row = {"hit": 2, wiring.NEVER_RUN: 1, "open": 3, "in all": 6}
    p = runs.paths([{"direction": 0, "joining": {"(ii-a)": {"counts": [row, row]}}}, {"direction": 1, "verdicts": {}}])
    assert p == {"hit": 4, wiring.NEVER_RUN: 2, "neither": 6, "in all": 12, "directions without numbers": [1]}
    assert "without numbers: directions [1]" in runs.shown({"paths in all": p})[0]


def test_every_verified_says_that_it_is_over_the_reals(record):
    n = 0
    for r in record["directions"]:
        for v in r["verdicts"].values():
            for x in (v, *v.get("paths", {}).values()):
                n += x["verdict"] == "VERIFIED"
                assert x["verdict"] != "VERIFIED" or x["reason"].startswith(judge_join.REALS), x
        for x in r["joining"].values():
            assert x.get("verdict") != "VERIFIED" or x["reason"].startswith(judge_join.REALS), x
    assert n > 10
    row = judge_join.of_reals({"verdict": "VERIFIED", "reason": "r"})
    assert judge_join.of_reals(row) == row == {"verdict": "VERIFIED", "reason": "over the reals: r"}
    assert judge_join.of_reals({"verdict": "TESTED", "reason": "r"})["reason"] == "r"


def test_swap(tmp_path):
    f = tmp_path / "swaps"
    assert runs.swap(str(f)) == "not told"
    f.write_text(SWAPS)
    assert runs.swap(str(f)) == []
    f.write_text(SWAPS + "/swapfile                               file\t\t4194300\t\t12\t\t-2\n")
    assert runs.swap(str(f)) == [{"name": "/swapfile", "size_kb": 4194300, "used_kb": 12}]
    f.write_text(SWAPS + "/swapfile file\n")
    assert runs.swap(str(f)) == "not told"


def test_a_smaller_limit_is_told(monkeypatch):
    monkeypatch.setattr(clock, "limits", lambda: {"soft": "2.67 GB", "hard": "4 GB"})
    monkeypatch.delenv(runs.JOBS, raising=False)
    r = runs.facts()
    assert r["limits are the standard ones"] is False and r["judges side by side"] == "not told"
    assert "NOT THE STANDARD ONES" in runs.shown({"run": r})[1]


def test_other_integers_are_refused(monkeypatch):
    monkeypatch.setattr(runs, "GROUND_TYPES", "gmpy")
    with pytest.raises(runs.WrongIntegers, match="gmpy, not python"):
        judge.judge(MAP)


@pytest.mark.parametrize("program", ["judge.py", "judge_join.py"])
def test_neither_program_starts_with_other_integers(tmp_path, program):
    """In a child process, where the ground types are said to be gmpy2's."""
    code = (f"import sys, runpy\nsys.path[:0] = [{HERE!r}, {os.path.dirname(HERE)!r}]\nimport sympy.external.gmpy as g\ng.GROUND_TYPES = 'gmpy'\n"
            f"sys.argv = [{program!r}, {MAP!r}]\nrunpy.run_path({os.path.join(HERE, program)!r}, run_name='__main__')\n")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode != 0 and "gmpy, not python" in r.stderr and not r.stdout
