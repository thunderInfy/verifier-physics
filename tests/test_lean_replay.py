"""papers/exact-step-limits/replay: how a run of the second kernel is classified, and whether its results cover the group.

Neither Lean nor the second kernel runs here. Small shell scripts stand in for the exporter and the checker."""
import argparse
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "papers/exact-step-limits/replay"
spec = importlib.util.spec_from_file_location("exact_step_limits_replay", FOLDER / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)

GOOD = "Checked 7 declarations with no errors\n"
ENTRIES = json.loads((FOLDER.parent / "lean_files.json").read_text())["files"]
RUN_GROUPS = ["milestone-burgers"]    # the pilot; README.md says that the other groups were not run
CONTROLS = 10
EXPORT = """{"meta":{"format":{"version":"3.1.0"}}}
{"in":1,"str":{"pre":0,"str":"A"}}
{"in":2,"str":{"pre":1,"str":"t"}}
{"in":3,"num":{"i":3,"pre":2}}
{"in":4,"str":{"pre":0,"str":"propext"}}
{"ie":0,"sort":0}
{"axiom":{"isUnsafe":false,"levelParams":[],"name":4,"type":0}}
{"def":{"all":[1],"levelParams":[],"name":1,"type":0,"value":0}}
{"thm":{"all":[3],"levelParams":[],"name":3,"type":0,"value":8}}
{"thm":{"all":[2],"levelParams":[],"name":2,"type":0,"value":9}}
"""


def test_only_the_exact_sentence_is_accepted():
    assert replay.classify(0, GOOD, False, 7)[0] == "accepted"


@pytest.mark.parametrize("code, output, timed_out, outcome", [
    (0, GOOD, True, "ran out"),
    (-9, "", True, "ran out"),
    (-9, "", False, "ran out"),
    (-9, GOOD, False, "ran out"),
    (-6, "memory allocation of 4096 bytes failed", False, "ran out"),
    (-6, "thread 'thread_0' has overflowed its stack\nfatal runtime error: stack overflow", False, "ran out"),
    (101, "thread 'main' panicked at src/tc.rs:177:29:\nfailed to spawn checking thread 0", False, "ran out"),
    (0, GOOD + "memory allocation of 4096 bytes failed", False, "ran out"),
    (-11, "", False, "not run"),
    (-6, GOOD, False, "not run"),
    (1, GOOD, False, "not run"),
    (2, "unsupported export format", False, "not run"),
    (101, "thread 'main' panicked at src/parser.rs:10:5:\nbad line", False, "not run"),
    (101, "", False, "not run"),
    (0, "", False, "not run"),
    (0, "Checked 6 declarations with no errors", False, "not run"),
    (0, "Checked 7 declarations with no errors, skipping exported but unpermitted axioms [sorryAx]", False, "not run"),
    (0, "Checked 7 declarations with no typechecker errors, 1 pretty printer errors: []", False, "not run"),
    (101, "thread 'thread_0' panicked at src/tc.rs:1006:70:\nassertion failed: self.def_eq(u, v)", False, "rejected"),
    (1, 'Error: export file declares unpermitted axiom "sorryAx"', False, "rejected"),
])
def test_nothing_else_is_accepted(code, output, timed_out, outcome):
    assert replay.classify(code, output, timed_out, 7)[0] == outcome


def test_an_export_without_declarations_is_not_accepted():
    assert replay.classify(0, "Checked 0 declarations with no errors", False, 0)[0] == "not run"


def test_names_are_read_from_the_export(tmp_path):
    path = tmp_path / "e.ndjson"
    path.write_text(EXPORT)
    kinds, axioms = replay.read_export(path)
    assert kinds == {"propext": "axiom", "A": "def", "A.t.3": "thm", "A.t": "thm"} and axioms == ["propext"]
    replay.find(kinds, ["A.t"], ["A"])
    for theorems, definitions, message in ((["A.u"], [], "not in the export"), (["t"], [], "not in the export"),
                                           (["A"], [], "as def"), ([], ["A.t"], "as thm"),
                                           (["propext"], [], "as axiom"), ([], ["propext"], "as axiom"),
                                           ([], [], "nothing")):
        with pytest.raises(replay.Failure, match=message):
            replay.find(kinds, theorems, definitions)
    path.write_text(EXPORT + EXPORT.splitlines()[-1])
    with pytest.raises(replay.Failure, match="twice"):
        replay.read_export(path)


def test_swapping_a_proof_changes_that_theorem_only(tmp_path):
    path = tmp_path / "e.ndjson"
    path.write_text(EXPORT)
    replay.swap_proof(path, "A.t")
    assert path.read_text() == EXPORT.replace('"value":9', '"value":8')
    for name in ("A.t.3", "A.u"):    # the first theorem has none before it; the other does not exist
        with pytest.raises(replay.Failure, match="0 proofs replaced"):
            replay.swap_proof(path, name)


def program(path: Path, body: str) -> Path:
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(0o755)
    return path


def stand_in_run(tmp: Path, exporter: str, checker: str, name: str) -> dict:
    export = tmp / "given"
    export.write_text(EXPORT)
    a = argparse.Namespace(exporter=program(tmp / "exporter", exporter.format(export=export)), packages=tmp,
                           checker=program(tmp / "checker", checker), work=tmp / "work", gib=4, seconds=1)
    return replay.Replay(a).one(tmp, [{"module": "M", "theorems": [name]}], "x")


@pytest.mark.parametrize("exporter, checker, outcome", [
    ("cat {export}", "echo Checked 4 declarations with no errors", "accepted"),
    ("cat {export}", "echo Checked 4 declarations with no errors; exit 3", "not run"),
    ("cat {export}", "echo Checked 4 declarations with no errors; kill -9 $$", "ran out"),
    ("cat {export}", "echo Checked 4 declarations with no errors; exec sleep 20", "ran out"),
    ("cat {export}; exit 1", "echo Checked 4 declarations with no errors", "not run"),
    ("cat {export}; echo out of memory >&2; exit 1", "echo Checked 4 declarations with no errors", "ran out"),
])
def test_one_run_with_stand_ins(tmp_path, exporter, checker, outcome):
    assert stand_in_run(tmp_path, exporter, checker, "A.t")["outcome"] == outcome


def test_a_missing_name_is_an_error_even_if_the_checker_would_accept(tmp_path):
    with pytest.raises(replay.Failure, match="A.none: not in the export"):
        stand_in_run(tmp_path, "cat {export}", "echo Checked 4 declarations with no errors", "A.none")


def test_the_results_cover_the_groups_that_were_run_exactly():
    """Each name that lean_files.json gives for the group has one outcome, and an accepted one comes from a run that was
    accepted. A group that was not run has no entry."""
    data = json.loads((FOLDER / "results.json").read_text())
    assert list(data["groups"]) == RUN_GROUPS
    for group, result in data["groups"].items():
        entries = replay.check_lean.select(ENTRIES, group)
        assert {f: list(n) for f, n in result["names"].items()} == {
            e["file"]: replay.check_lean.names_of(e) for e in entries}
        runs = {r["label"]: r for r in result["runs"]}
        assert len(runs) == len(result["runs"])
        for names in result["names"].values():
            for name, found in names.items():
                assert found["outcome"] in replay.OUTCOMES, name
                if found["outcome"] == "accepted":
                    run = runs[found["label"]]
                    assert run["outcome"] == "accepted" and run["check"]["code"] == 0
                    assert set(run["export"]["axioms"]) <= replay.check_lean.ALLOWED
        for run in runs.values():
            if run["outcome"] == "accepted":
                assert run["reason"] == f"Checked {run['export']['declarations']} declarations with no errors"
    cases = data["controls"]["cases"]
    assert len(cases) == CONTROLS and all(c["as_expected"] for c in cases.values())
