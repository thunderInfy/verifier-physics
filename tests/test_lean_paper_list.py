"""The list of Lean files behind papers/exact-step-limits, its runner and its workflow. No Lean is run here."""
import importlib.util
import json
import re
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers/exact-step-limits"
WORKFLOW = (ROOT / ".github/workflows/lean-paper.yml").read_text()
spec = importlib.util.spec_from_file_location("exact_step_limits_check_lean", PAPER / "check_lean.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

DATA = json.loads((PAPER / "lean_files.json").read_text())
ENTRIES = DATA["files"]
FILES = [e["file"] for e in ENTRIES]
SOURCES = [*sorted(PAPER.glob("*.tex")), PAPER / "SOURCES.md"]
DECLARATION = re.compile(r"^(?:@\[[^\]]*\] *)?(?:(?:private|protected|noncomputable) )*(?:theorem|lemma) (\S+)", re.M)
GOOD = """'A.t' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'A.u' does not depend on any axioms
DECLARED A.t IN File AS theorem
DECLARED A.u IN File AS theorem
"""


def paper_text() -> str:
    return "\n".join(p.read_text() for p in SOURCES).replace(r"\_", "_")


def test_every_lean_path_in_the_paper_is_listed():
    paths = set(re.findall(r"[\w./-]+\.lean(?:\.in)?(?!\w)", paper_text()))
    assert len(paths) > 40
    excluded = {x["name"] for x in DATA["excluded"]}
    bare = {Path(f).name for f in FILES}
    missing = {p for p in paths if not {p, f"research/{p}"} & set(FILES) and p not in excluded | bare}
    assert not missing


def test_every_theorem_the_paper_names_is_listed():
    """A name in code type that a listed file declares as a theorem must be listed for some file."""
    named = set(re.findall(r"(?:`|\\texttt\{|\\lean\{)([\w.]+)[`}]", paper_text()))
    declared = {n for f in FILES for n in DECLARATION.findall((ROOT / f).read_text())}
    listed = [n for e in ENTRIES for n in e["theorems"]]
    assert len(named & declared) > 50
    assert not {n for n in named & declared if not any(x == n or x.endswith("." + n) for x in listed)}


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda e: e["file"])
def test_listed_file_exists_and_has_the_names(entry):
    text = (ROOT / entry["file"]).read_text()
    for name in runner.names_of(entry):
        parts = name.split(".")
        assert any(re.search(rf"^(?:[\w@\[\]]+ )*(?:theorem|lemma|def|structure|abbrev) {re.escape('.'.join(parts[i:]))}"
                             r"(?![\w.'])", text, re.M) for i in range(1, len(parts))), name


def test_every_excluded_item_has_a_reason():
    assert all(x["name"] and x["where"] and len(x["reason"]) > 20 for x in DATA["excluded"])


@pytest.mark.parametrize("chain", runner.CHAINS)
def test_the_compiled_text_is_the_listed_file(chain):
    texts = runner.CHAINS[chain]()
    entries = [e for e in ENTRIES if e["chain"] == chain]
    assert entries
    for e in entries:
        text = (ROOT / e["file"]).read_text()
        if e["file"].endswith(".lean.in"):    # the bytes of the spec go in at one place
            parts = [p for p in re.split(r"\n\n", text) if len(p) > 200]
            assert parts and sum(p in texts[e["module"]] for p in parts) >= len(parts) - 1
        else:
            assert text in texts[e["module"]]


def test_the_parser_accepts_a_good_output():
    assert runner.parse(GOOD, "File", ["A.t", "A.u"]) == {
        "A.t": ["propext", "Classical.choice", "Quot.sound"], "A.u": []}


@pytest.mark.parametrize("old, new, message", [
    ("Quot.sound", "sorryAx", "axioms not allowed"),
    ("Quot.sound", "Lean.ofReduceBool", "axioms not allowed"),
    ("'A.u' does not depend on any axioms\n", "", "0 axiom lines"),
    ("'A.u' does", "'B.A.u' does", "0 axiom lines"),
    ("'A.u' does", "'A.t' does not depend on any axioms\n'A.u' does", "2 axiom lines"),
    ("A.u IN File", "A.u IN Other", "not declared once"),
    ("A.u IN File AS theorem", "A.u IN File AS other", "not declared once"),
])
def test_the_parser_rejects(old, new, message):
    assert old in GOOD
    with pytest.raises(runner.Failure, match=message):
        runner.parse(GOOD.replace(old, new), "File", ["A.t", "A.u"])


def test_nothing_to_check_fails(tmp_path):
    with pytest.raises(runner.Failure, match="nothing to check"):
        runner.parse(GOOD, "File", [])
    path = tmp_path / "list.json"
    for change, message in (([], "empty"), ([ENTRIES[0] | {"theorems": [], "definitions": []}], "no theorem"),
                            ([ENTRIES[0] | {"file": "lean/None.lean"}], "no such file"),
                            ([ENTRIES[0], ENTRIES[0]], "twice")):
        path.write_text(json.dumps({"files": change}))
        with pytest.raises(runner.Failure, match=message):
            runner.read_list(path)


def test_the_groups_are_the_whole_list():
    groups = runner.groups(ENTRIES)
    assert sorted(f["file"] for g in groups for f in runner.select(ENTRIES, g)) == sorted(FILES)
    runner.covers(ENTRIES, groups)
    for bad in (groups[1:], [*groups, groups[0]], [*groups, "none"], []):
        with pytest.raises(runner.Failure):
            runner.covers(ENTRIES, bad)
    with pytest.raises(runner.Failure, match="unknown or empty group"):
        runner.select(ENTRIES, "none")


def fake_lean(monkeypatch, tmp_path, body: str) -> Path:
    tool = tmp_path / "bin/lean"
    tool.parent.mkdir()
    tool.write_text("#!/bin/sh\n" + body)
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tool.parent}:/usr/bin:/bin")
    monkeypatch.setitem(runner.CHAINS, "fake", lambda: {"File": "text"})
    return tmp_path


@pytest.mark.parametrize("body, message", [
    ("echo wrong; exit 1", "File: Lean exited 1"),
    ("exit 0", "wrote no compiled file"),
    ('while [ "$1" != -o ]; do shift; done; echo > "$2"', "0 axiom lines"),
])
def test_a_run_fails_when_lean_fails_or_says_nothing(monkeypatch, tmp_path, body, message):
    packages = fake_lean(monkeypatch, tmp_path, body)
    entry = {"file": "File.lean", "group": "g", "chain": "fake", "module": "File", "theorems": ["A.t"]}
    with pytest.raises(runner.Failure, match=message):
        runner.run_chain("fake", [entry], packages)


def test_the_workflow_runs_every_group_and_hides_no_failure():
    assert "continue-on-error" not in WORKFLOW
    assert "shell: bash" in WORKFLOW    # GitHub then runs each step with -e and -o pipefail
    assert "check_lean.py --matrix" in WORKFLOW and "fromJSON(needs.list.outputs.groups)" in WORKFLOW
    assert '--group "${{ matrix.group }}"' in WORKFLOW and "--covers" in WORKFLOW
    assert "contents: read" in WORKFLOW and "secrets." not in WORKFLOW
    assert set(re.findall(r"uses: (\S+)", WORKFLOW)) == {"actions/checkout@v4", "astral-sh/setup-uv@v6"}
    assert WORKFLOW.count("timeout-minutes:") == WORKFLOW.count("runs-on:")


def test_a_change_of_a_listed_file_starts_the_workflow():
    paths = re.findall(r'^      - "([^"]+)"$', WORKFLOW.split("paths:")[1].split("\npermissions:")[0], re.M)
    ours = ["papers/exact-step-limits/check_lean.py", "papers/exact-step-limits/lean_files.json",
            ".github/workflows/lean-paper.yml", "specs/burgers.json", "papers/sclit-2027/local.json",
            "tools/sharp_bound.py", "pyproject.toml", "uv.lock"]
    assert not [f for f in FILES + ours if not any(fnmatchcase(f, p.replace("**", "*")) for p in paths)]
