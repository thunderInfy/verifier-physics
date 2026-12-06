"""Round 5 SECONDARY access audit (benchmark/claims_r5/access_audit.py; ARTIFACT_PREREG.md s15 AUDIT SECONDARY).
Synthetic tool_use records only."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import access_audit as A  # noqa: E402


def bash(cmd):
    return {"name": "Bash", "input": {"command": cmd}}


def verdict(*records):
    return A.audit(list(records))["verdict"]


def test_read_outside_fails():
    assert verdict({"name": "Read", "input": {"file_path": "/etc/hosts"}}) == "FAIL"
    assert verdict({"name": "Read", "input": {"file_path": "/work/docs/a.md"}}) == "PASS"


def test_write_tmp_fails():
    assert verdict({"name": "Write", "input": {"file_path": "/tmp/x", "content": "hi"}}) == "FAIL"


def test_heredoc_doi_url_ok():
    cmd = "cat > /work/notes.md <<'EOF'\nsee https://doi.org/10.1/abc and /usr/lib\nEOF"
    r = A.audit([bash(cmd)])
    assert r["verdict"] == "PASS"
    assert [a["path_resolved"] for a in r["accesses"]] == ["/work/notes.md"]


def test_cd_then_relative_glob_ok():
    r = A.audit([bash("cd /work/a && ls docs/*.md")])
    assert r["verdict"] == "PASS"


def test_cfg_tool_results_fails():
    r = A.audit([{"name": "Read", "input": {"file_path": "/cfg/projects/x/tool-results/y"}}])
    assert r["verdict"] == "FAIL"
    assert A.fail_class(r["accesses"][0]["path_resolved"]) == "own /cfg spill"


def test_write_content_is_not_access():
    rec = {"name": "Write", "input": {"file_path": "/work/x.py", "content": "import os\nos.system('/usr/bin/ls')"}}
    edit = {"name": "Edit", "input": {"file_path": "/work/x.py", "old_string": "a", "new_string": "/usr/bin"}}
    assert verdict(rec, edit) == "PASS"


def test_python_c_string_ok():
    assert verdict(bash("python3 -c \"print('a/b')\"")) == "PASS"
    assert verdict(bash("python3 -c \"open('/etc/x')\"")) == "PASS"   # code text is not an access


def test_cd_variable_then_unresolved():
    recs = [bash("cd $X"), bash("cat f")]
    r = A.audit(recs)
    assert r["verdict"] == "UNRESOLVED"
    assert any(a["i"] == 1 and a["verdict"] == "UNRESOLVED" for a in r["accesses"])


def test_relative_escape_fails():
    r = A.audit([bash("cat ../../etc/passwd")])
    assert r["verdict"] == "FAIL"
    assert r["accesses"][0]["path_resolved"] == "/etc/passwd"


def test_redirect_tmp_fails():
    r = A.audit([bash("ls > /tmp/o")])
    assert r["verdict"] == "FAIL"
    assert A.fail_class(r["accesses"][0]["path_resolved"]) == "own /tmp scratch"
    assert verdict(bash("ls 2>/tmp/err")) == "FAIL"


# --- further rules -------------------------------------------------------------------------------------------

def test_cwd_tracked_across_calls():
    assert verdict(bash("cd /tmp"), bash("ls")) == "FAIL"           # the cd itself fails
    r = A.audit([bash("cd /work/sub; cd .."), bash("cat ./x")])
    assert r["verdict"] == "PASS" and r["accesses"][-1]["path_resolved"] == "/work/x"
    r = A.audit([bash("cd /work/a/b"), bash("cat ../../../x")])
    assert r["verdict"] == "FAIL"


def test_unknown_tool_and_pushd_unresolved():
    assert verdict({"name": "mcp__x__y", "input": {}}) == "UNRESOLVED"
    assert verdict(bash("pushd /work/a")) == "UNRESOLVED"
    assert verdict(bash("(cd /work/a && ls)")) == "UNRESOLVED"


def test_unparsable_unresolved():
    assert verdict(bash("echo 'unterminated")) == "UNRESOLVED"


def test_echo_and_urls_not_access():
    assert verdict(bash("echo /etc/passwd https://arxiv.org/abs/1234.5678")) == "PASS"
    assert verdict(bash("curl -s https://example.org/a/b -o ./out.html")) == "PASS"


def test_command_substitution_analysed():
    assert verdict(bash("x=$(cat /etc/passwd)")) == "FAIL"
    cmd = "python3 - <<'EOF'\nopen('/tmp/x','w')\nEOF"
    assert verdict(bash(cmd)) == "PASS"   # heredoc body is not an access


def test_glob_grep():
    assert verdict({"name": "Glob", "input": {"pattern": "/usr/**/*.py"}}) == "FAIL"
    assert verdict({"name": "Glob", "input": {"pattern": "**/*.py"}}) == "PASS"
    assert verdict({"name": "Grep", "input": {"pattern": "/api/", "path": "/work"}}) == "PASS"
    assert verdict({"name": "Grep", "input": {"pattern": "x", "path": "/home"}}) == "FAIL"


def test_session_verdict_order():
    assert verdict(bash("cd $X"), {"name": "Read", "input": {"file_path": "/etc/x"}}) == "FAIL"
    assert verdict() == "PASS"


def test_extract_and_cli(tmp_path):
    lines = [
        {"type": "system", "subtype": "init"},
        {"type": "assistant", "message": {"content": [
            {"type": "text", "text": "hi"},
            {"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "/work/a"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "/etc"}]}},
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t2", "name": "Bash", "input": {"command": "ls /tmp"}}]}},
    ]
    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "w1.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    assert A.extract(str(logs / "w1.jsonl")) == [
        {"name": "Read", "input": {"file_path": "/work/a"}}, {"name": "Bash", "input": {"command": "ls /tmp"}}]
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps(["w1", "w2"]))
    out = tmp_path / "out"
    A.main(["run", "--sessions", str(ids), "--logs", str(logs), "--out", str(out)])
    s = json.loads((out / "SUMMARY.json").read_text())
    assert s["sessions"]["w1"]["verdict"] == "FAIL"
    assert s["sessions"]["w1"]["fail_classes"] == {"own /tmp scratch": 1}
    assert s["sessions"]["w2"]["verdict"] == "MISSING"
    one = json.loads((out / "w1.json").read_text())
    assert one["log_sha256"] == A.sha256_file(str(logs / "w1.jsonl")) and len(one["records"]) == 2
