"""research/muscl-hancock/blind: the judge passes the committed answer, refuses spoiled copies, and the README's hashes hold."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "research" / "muscl-hancock" / "blind"
UNEDITED = {"answer.json", "answer.json.clean.json", "brief.md", "scheme.py", "judge.py"}


def judge(path):
    """Own process: judge.py changes sys.path and imports a module called scheme."""
    return subprocess.run([sys.executable, "-B", str(HERE / "judge.py"), str(path)], capture_output=True, text=True, timeout=120)


def spoiled(tmp_path, change):
    answer = json.loads((HERE / "answer.json").read_text(encoding="utf-8"))
    change(answer)
    path = tmp_path / "answer.json"
    path.write_text(json.dumps(answer), encoding="utf-8")
    return judge(path)


def test_the_answer_passes():
    run = judge(HERE / "answer.json")
    assert run.returncode == 0, run.stdout + run.stderr
    assert run.stdout.count("values within 1e-6 at 9/9") == run.stdout.count("failing data confirmed at 9/9") == 2
    assert "bars 1 and 2: PASS" in run.stdout and "!!!!" not in run.stdout


def test_a_changed_limit_value_is_refused(tmp_path):
    def change(answer):
        answer["flux_B"]["values"]["1.5"] += 1e-5
    run = spoiled(tmp_path, change)
    assert run.returncode == 1 and "wrong: ['1.5']" in run.stdout and "bars 1 and 2: FAIL" in run.stdout


def test_data_that_do_not_fail_are_refused(tmp_path):
    def change(answer):
        assert answer["flux_A"]["failing"][3]["theta"] == "7/5"
        answer["flux_A"]["failing"][3]["data"] = ["1/2"] * 5
    run = spoiled(tmp_path, change)
    assert run.returncode == 1 and "missing: ['1.4']" in run.stdout and "bars 1 and 2: FAIL" in run.stdout


def test_hashes_in_the_readme():
    text = (HERE / "README.md").read_text(encoding="utf-8")
    listed = dict(re.findall(r"^\| `([^`]+)`[^|]*\| `([0-9a-f]{64})` \|$", text, re.M))
    assert set(listed) == UNEDITED
    for name, digest in listed.items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
