"""research/milestone-order2/blind: the judge confirms the committed answer, not spoiled copies, and the README's hashes hold."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "research" / "milestone-order2" / "blind"
FILES = {"answer.json", "answer.json.clean.json", "brief.md", "scheme.py", "target.md", "judge.py"}


def judge(path):
    """The judge's printed verdicts (it sets no exit code). Own process: it changes sys.path and imports `scheme`."""
    run = subprocess.run([sys.executable, "-B", str(HERE / "judge.py"), str(path)], capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr
    return run.stdout


def spoiled(tmp_path, change):
    answer = json.loads((HERE / "answer.json").read_text(encoding="utf-8"))
    change(answer)
    path = tmp_path / "answer.json"
    path.write_text(json.dumps(answer), encoding="utf-8")
    return judge(path)


def test_the_answer_is_confirmed():
    out = judge(HERE / "answer.json")
    assert "limits agree: True 16 | statuses: {'proved'}" in out
    assert "confirmed 16 of 16 | all 16 covered: True" in out and "NOT CONFIRMED" not in out
    assert out.count("lam 177/200 breaks") == 4 and out.count("lam 19/25 breaks") == 12    # limit + 1/100
    assert "unproved: []" in out and "\n[16] " in out and "\n[17] " not in out


def test_a_changed_limit_does_not_agree(tmp_path):
    def change(answer):
        assert answer["limits"][0]["L"] == "7/8"
        answer["limits"][0]["L"] = "3/4"
    assert "limits agree: False 16" in spoiled(tmp_path, change)


def test_data_that_do_not_fail_are_not_confirmed(tmp_path):
    def change(answer):
        answer["counterexamples"][0]["cells"] = ["1/2"] * 7
    out = spoiled(tmp_path, change)
    assert "('R', 'minmod', False) cells 7 lam 1/2 NOT CONFIRMED" in out and out.count("NOT CONFIRMED") == 1
    assert "confirmed 15 of 16" in out


def test_hashes_in_the_readme():
    text = (HERE / "README.md").read_text(encoding="utf-8")
    listed = dict(re.findall(r"^\| `([^`]+)`[^|]*\| `([0-9a-f]{64})` \|$", text, re.M))
    assert set(listed) == FILES
    for name, digest in listed.items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
