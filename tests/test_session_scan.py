"""tools/session_scan.py on synthetic logs and a synthetic repository root. Every id here is made up; no file of
the real outside sets is opened."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parent.parent / "tools" / "session_scan.py"

ITEMS = {
    "outside": [("alpha01:1", "the first made-up sentence of set one"), ("alpha01:2", "x"), ("beta02:1", "y")],
    "outside_v2": [("gamma03:1", "z"), ("gamma03:2", "z")],
    "outside_v3": [("delta04:1", "w"), ("epsilon05:1", "w")],
    "outside_v4": [("zeta06:1", "a secret sentence that nobody may ever print here"), ("zeta06:2", "q"),
                   ("eta07:1", "short secret formula")],
}
V4_IDS = ("zeta06:1", "zeta06:2", "eta07:1", "zeta06", "eta07")


@pytest.fixture
def repo(tmp_path):
    for d, items in ITEMS.items():
        (tmp_path / "benchmark" / d).mkdir(parents=True)
        (tmp_path / "benchmark" / d / "items.jsonl").write_text(
            "".join(json.dumps({"id": i, "sentence": s, "expected": "true"}) + "\n" for i, s in items))
    return tmp_path


def call(use_id, name, **inp):
    return {"message": {"content": [{"type": "tool_use", "id": use_id, "name": name, "input": inp}]}}


def result(use_id, content):
    return {"message": {"content": [{"type": "tool_result", "tool_use_id": use_id, "content": content}]}}


def write_log(path, entries):
    path.write_text("".join((e if isinstance(e, str) else json.dumps(e)) + "\n" for e in entries))
    return path


def run(repo, *args):
    p = subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args), "--repo", str(repo)],
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def test_first_line_gives_set_sizes_and_overlap(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [])
    code, out, _ = run(repo, log)
    assert code == 0
    first = out.splitlines()[0]
    assert "v1 (3, 2), v2 (2, 1), v3 (2, 2), v4 (3, 2)" in first
    assert first.endswith("also occur in an earlier set: 0")
    # a source id of set 4 that is in an earlier set too is counted, not named
    with open(repo / "benchmark" / "outside_v2" / "items.jsonl", "a") as f:
        f.write(json.dumps({"id": "eta07:9"}) + "\n")
    code, out, _ = run(repo, log, "--show-ids", "v2")
    assert out.splitlines()[0].endswith("also occur in an earlier set: 1")
    assert "eta07" not in out


def test_a_named_path_is_found_and_written_text_is_not(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [
        {"type": "system", "note": "no message here"},
        call("c1", "Bash", command="wc -l benchmark/outside_v2/stripped.jsonl benchmark/outside/README.md"),
        call("c2", "Read", file_path="/repo/benchmark/outside_v2/stripped.jsonl"),
        call("c3", "Write", file_path="/repo/docs/x.md", content="see benchmark/outside_v3/FROZEN.md for the freeze"),
        call("c4", "Grep", pattern="freeze", path="benchmark/outside_v4"),
        call("c5", "Bash", command="ls benchmark/outside_things outside_v9/x"),
    ])
    code, out, _ = run(repo, log)
    assert code == 0
    assert "== s.jsonl: 5 tool calls" in out
    assert "benchmark/outside_v2/stripped.jsonl  2, first at line 2" in out
    assert "benchmark/outside/README.md  1, first at line 2" in out
    assert "benchmark/outside_v4  1, first at line 5" in out
    assert "FROZEN.md" not in out and "outside_v3/" not in out
    assert "outside_things" not in out and "outside_v9" not in out
    assert "named by a call: 3" in out


def test_an_id_in_a_result_is_counted_and_attributed_to_its_call(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [
        call("c1", "Bash", command="head -2 benchmark/outside_v3/items.jsonl"),
        result("c1", [{"type": "text", "text": '{"id": "delta04:1", "sentence": "w"}'}]),
        call("c2", "Bash", command="echo nothing"),
        result("c2", "nothing"),
        result("gone", "a line with epsilon05:1 in it"),
    ])
    code, out, _ = run(repo, log)
    assert code == 0
    assert "results with an item id: 2, at lines 2, 5" in out
    assert "result at line 2 answers the call at line 1, Bash: " in out
    assert "head -2 benchmark/outside_v3/items.jsonl" in out
    assert "result at line 5 answers a call that is not in this log" in out
    assert "v1: no id in any call or result" in out and "v4: no id in any call or result" in out
    # no id of any set by default
    assert "delta04" not in out and "epsilon05" not in out
    code, out, _ = run(repo, log, "--show-ids", "v3")
    assert "ids found: delta04:1, epsilon05:1" in out


def test_a_source_id_alone_is_counted_as_such(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [
        call("c1", "Bash", command="grep -c gamma03 notes.txt"),
        result("c1", "3 lines mention gamma03"),
        call("c2", "Bash", command="grep gamma03:2 notes.txt"),
    ])
    code, out, _ = run(repo, log, "--show-ids", "v2")
    assert "calls with an item id: 1, at lines 3" in out
    assert "calls with a source id only: 1, at lines 1" in out
    assert "results with a source id only: 1, at lines 2" in out
    assert "results with an item id" not in out
    assert "grep -c gamma03 notes.txt" in out
    code, out, _ = run(repo, log)
    assert "gamma03" not in out and "grep -c <id:v2> notes.txt" in out


@pytest.mark.parametrize("extra", [[], ["--show-ids", "v1", "v2", "v3"]])
def test_nothing_of_set_4_is_ever_printed(repo, tmp_path, extra):
    log = write_log(tmp_path / "zeta06-session.jsonl", [
        call("c1", "Bash", command="grep -n 'zeta06:1' benchmark/outside_v4/items.jsonl"),
        result("c1", '1:{"id": "zeta06:1", "sentence": "a secret sentence that nobody may ever print here"}'),
        call("c2", "Read", file_path="benchmark/outside_v4/notes/eta07-page.md"),
        result("c2", "about eta07 and alpha01:1"),
        # the id sits across the 300-character cut of the excerpt
        call("c3", "Bash", command="echo " + "p" * 276 + " zeta06:2"),
        result("c3", "zeta06:2"),
        # item text of set 4 in a call, without its id
        call("c4", "Bash", command="grep 'A secret sentence that nobody may ever print' -r . # alpha01:2"),
        result("c4", "alpha01:2 zeta06:1"),
        call("c5", "Bash", command="grep 'short secret formula' x # beta02:1"),
        result("c5", "beta02:1"),
    ])
    code, out, err = run(repo, log, *extra)
    assert code == 0
    for i in V4_IDS:
        assert i not in out + err, i
    for part in ("zeta0", "secret", "nobody may"):
        assert part not in out + err, part
    assert "== <id:v4>-session.jsonl: 5 tool calls" in out
    assert "benchmark/outside_v4/items.jsonl  1, first at line 1" in out
    assert "benchmark/outside_v4/notes/<id:v4>-page.md  1, first at line 3" in out
    v4 = out[out.index("   v4:"):]
    assert "calls with an item id: 2, at lines 1, 5" in v4
    assert "calls with a source id only: 1, at lines 3" in v4
    assert "results with an item id: 3, at lines 2, 6, 8" in v4
    assert "results with a source id only: 1, at lines 4" in v4
    assert "grep -n '<id:v4>' benchmark/outside_v4/items.jsonl" in v4
    assert "ids found" not in v4
    # the result of c4 is a hit of sets 1 and 4, that of c5 of set 1: three rows, each with the input withheld
    assert out.count("(input withheld: it holds text of set 4)") == 3
    if extra:
        assert "ids found: alpha01:1, alpha01:2, beta02:1" in out


def test_show_ids_of_set_4_is_refused(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [result("c1", "zeta06:1")])
    for name in ("v4", "outside_v4"):
        code, out, err = run(repo, log, "--show-ids", "v3", name)
        assert code == 2 and out == ""
        assert "refused" in err and "never printed" in err
    code, out, err = run(repo, log, "--show-ids", "v7")
    assert code == 2 and out == "" and "refused" in err


def test_a_malformed_line_is_skipped_and_the_limits_are_said(repo, tmp_path):
    log = write_log(tmp_path / "s.jsonl", [
        '{"message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "ls benchmark/outside"',
        "not json at all",
        "[1, 2, 3]",
        json.dumps({"message": "a string"}),
        json.dumps({"message": {"content": "text"}}),
        json.dumps({"message": {"content": ["text", {"type": "text", "text": "alpha01:1"}]}}),
        call("c1", "Bash", command="ls benchmark/outside_v2"),
        call("c2", "Odd"),
    ])
    code, out, _ = run(repo, log, tmp_path / "absent.jsonl")
    assert code == 1
    assert "== s.jsonl: 2 tool calls" in out
    assert "benchmark/outside_v2  1, first at line 7" in out
    assert "v1: no id in any call or result" in out
    assert "== absent.jsonl: cannot be read" in out
    last = out.splitlines()[-1]
    for words in ("a paraphrase", "quoted without its id", "read without printing"):
        assert words in last
