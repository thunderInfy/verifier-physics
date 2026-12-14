"""tools/ci_shards.py splits CI into shards: every test file must run in exactly one shard, and the workflow must
fail when any shard does."""
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ci_shards", ROOT / "tools" / "ci_shards.py")
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)

WORKFLOW = (ROOT / ".github" / "workflows" / "tests.yml").read_text()


@pytest.mark.parametrize("n", range(1, 7))
def test_real_tests_folder_is_partitioned(n):
    files, times = cs.universe(), cs.load_times()
    shards = cs.partition(files, times, n)
    flat = [f for s in shards for f in s]
    assert len(flat) == len(set(flat))
    assert set(flat) == set(files)
    assert all(shards)
    assert cs.check(files, times, n)


def test_universe_is_the_disk_not_the_json():
    files = cs.universe()
    assert "tests/test_lean.py" not in files
    assert "tests/test_ci_shards.py" in files
    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("test_*.py")} - {"tests/test_lean.py"}
    assert on_disk <= set(files)


def test_lean_excluded_even_if_timed(tmp_path):
    (tmp_path / "tests").mkdir()
    for name in ("test_a.py", "test_lean.py"):
        (tmp_path / "tests" / name).write_text("")
    assert cs.universe(tmp_path / "tests") == ["tests/test_a.py"]


def test_unknown_file_gets_the_median_and_is_included():
    times = {"test_a.py": 10.0, "test_b.py": 1.0, "test_c.py": 3.0}
    files = ["tests/test_a.py", "tests/test_b.py", "tests/test_c.py", "tests/test_new.py"]
    shards = cs.partition(files, times, 2)
    assert sorted(f for s in shards for f in s) == files
    # median 3.0: a (10) | c (3), new (3), b (1); c before new by name
    assert shards == [["tests/test_a.py"], ["tests/test_b.py", "tests/test_c.py", "tests/test_new.py"]]


def test_output_is_deterministic(capsys):
    outs = []
    for _ in range(2):
        for k in range(4):
            assert cs.main(["--shards", "4", "--index", str(k)]) == 0
        outs.append(capsys.readouterr().out)
    assert outs[0] == outs[1]
    files = cs.universe()
    assert cs.partition(list(reversed(files)), cs.load_times(), 4) == cs.partition(files, cs.load_times(), 4)


def test_durations_json_is_sorted():
    times = cs.load_times()
    assert list(times) == sorted(times)
    assert all(isinstance(v, (int, float)) and v >= 0 for v in times.values())


def test_refresh_sums_testcase_times_per_file(tmp_path):
    junit = tmp_path / "junit.xml"
    junit.write_text(
        '<testsuites><testsuite name="pytest">'
        '<testcase classname="tests.test_b" name="t1" time="1.5"/>'
        '<testcase classname="tests.test_b.TestK" name="t2" time="0.25"/>'
        '<testcase classname="tests.test_a" name="t3" time="2"/>'
        "</testsuite></testsuites>")
    out = tmp_path / "d.json"
    assert cs.refresh([junit], out) == {"test_a.py": 2.0, "test_b.py": 1.75}
    assert out.read_text().index("test_a.py") < out.read_text().index("test_b.py")


def test_workflow_runs_four_shards_and_a_blocking_summary():
    assert re.search(r"^name: tests$", WORKFLOW, re.M)
    assert re.search(r"^\s+index: \[0, 1, 2, 3\]$", WORKFLOW, re.M)
    assert "fail-fast: false" in WORKFLOW
    shard_args = re.findall(r"ci_shards\.py --shards (\d+)", WORKFLOW)
    assert shard_args and set(shard_args) == {"4"}
    assert "--index ${{ matrix.index }}" in WORKFLOW
    summary = WORKFLOW.split("\n  all-shards:\n", 1)[1]
    assert re.search(r"^    needs: shard$", summary, re.M)
    assert re.search(r"^    if: always\(\)$", summary, re.M)
    assert 'test "${{ needs.shard.result }}" = "success"' in summary
