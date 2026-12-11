"""tools/spec_answer.py: does the pin's parser answer on each spec of a bundle within a time limit (detect only).

The synthetic sets are those of tests/test_run_later.py (imported, not copied). Every subprocess here has its own
timeout. Also two facts about the frozen runner that the rule of replacing a bundle rests on: (a) a first draft
with no repair bundle is accepted and its invalid specs are never run (`spec-invalid`); (b) the empty object as a
spec body passes `validate` for a scheme kind."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "spec_answer.py"


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


T = _load("test_run_later_for_spec_answer", ROOT / "tests" / "test_run_later.py")
L, SET, needs_pin = T.L, T.SET, T.needs_pin
_pin_commit = T._pin_commit                       # the fixture `needs_pin` names
HUGE = "70e7408073140154"            # a number literal the pin's parser reads exactly: no answer (docs/FAULTS.md)


def tool(root: Path, bundle: Path, tmp: Path, *more: str, limit: float = 5, timeout: float = 240):
    """Run the tool as a user does; its scratch directory goes under tmp/scratch (TMPDIR), so that what it leaves
    behind (files, processes) can be looked for."""
    scratch = tmp / "scratch"
    scratch.mkdir(exist_ok=True)
    out = tmp / "report.json"
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, str(TOOL), "--set", str(root / SET / "LATER_PIN.json"), "--bundle", str(bundle),
                        "--limit", str(limit), "--out", str(out), *more], capture_output=True, text=True,
                       timeout=timeout, env={**os.environ, "TMPDIR": str(scratch)})
    wall = time.monotonic() - t0
    rep = json.loads(out.read_text()) if out.is_file() else None
    return p, rep, wall


def left_behind(tmp: Path) -> list:
    """Processes whose command line names tmp (the tool's scratch directory is under it), and files there."""
    procs = []
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                if str(tmp).encode() in (d / "cmdline").read_bytes():
                    procs.append(d.name)
            except OSError:
                pass
    return procs + [str(p) for p in (tmp / "scratch").iterdir()]


def worktrees(tmp: Path) -> list:
    """The worktrees of the repository under tmp (the list is shared with other checkouts, which move on their own)."""
    out = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=ROOT, capture_output=True, text=True,
                         timeout=60).stdout
    return [line for line in out.splitlines() if line.startswith("worktree ") and str(tmp) in line]


def write(path: Path, value) -> Path:
    path.write_text(value if isinstance(value, str) else json.dumps(value))
    return path


def one_spec(name: str, body: dict, kind: str = T.STABLE) -> dict:
    return {"entries": [{"id": "x", "claim": 0, "kind": kind, "spec": name}], "specs": {name: body}}


# ---------------------------------------------------------------- the tool

@needs_pin
def test_a_spec_with_a_huge_exponent_has_no_answer_twice_and_nothing_is_left(tmp_path):
    root = T.new_repo(tmp_path / "r")
    huge = {**T.UPWIND, "pde": {**T.UPWIND["pde"], "flux": f"{HUGE}*u"}, "claims": T.ONLY_STABLE}
    p, rep, wall = tool(root, write(tmp_path / "b.json", one_spec("huge", huge)), tmp_path, limit=5)
    assert p.returncode == 3, p.stdout + p.stderr
    row = rep["specs"]["huge"]
    assert row["status"] == "no answer" and len(row["seconds"]) == 2 and all(5 <= s < 8 for s in row["seconds"])
    assert wall < 2 * 5 + 60                                      # two limits and the start-up, not an open end
    assert left_behind(tmp_path) == [] and worktrees(tmp_path) == []
    assert rep["limit_seconds"] == 5 and rep["checker_commit"] == T.PIN and rep["part"] is None
    assert rep["bundle_sha256"] == T.sha((tmp_path / "b.json").read_bytes())
    assert rep["tool_sha256"] == T.sha(TOOL.read_bytes()) and rep["run_later_sha256"] == T.sha(
        (ROOT / "benchmark" / "run_later.py").read_bytes())
    assert row["spec_sha256"] == T.sha(json.dumps(huge, sort_keys=True, separators=(",", ":"),
                                                  ensure_ascii=False).encode())


@needs_pin
def test_on_a_bundle_where_every_spec_answers_the_unchanged_runner_accepts_exactly_as_before(tmp_path):
    """The delivered bundle of the synthetic set holds a scheme spec, a class spec, a reconstruction spec, one
    with a parse error at the pin (`upwind-wide`) and one with two validation errors: every one is an answer. The
    runner's checks and its validation give what they gave before the tool ran, and the tool wrote nothing."""
    root = T.with_specs(tmp_path / "r")
    rel = f"{SET}/specs_r1_validation.json"
    seen = T.check(root)
    validation = (root / L.validate_specs(root, root / SET, "r1")).read_bytes()
    (root / rel).unlink()                                          # not committed: as if it had never been written
    status = T.sh(root, "status", "--porcelain", "--ignored")
    p, rep, wall = tool(root, root / SET / "specs_r1.json", tmp_path, limit=60)
    assert p.returncode == 0, p.stdout + p.stderr
    assert {n: r["status"] for n, r in rep["specs"].items()} == {n: "answered" for n in T.SPECS}
    assert rep["specs"]["weno3"]["kinds"] == [T.ORDER] and rep["specs"]["upwind"]["kinds"] == [T.STABLE]
    assert all(len(r["seconds"]) == 1 for r in rep["specs"].values())
    # (the runner's own checks leave __pycache__ of the files they load; the tool adds nothing)
    assert T.sh(root, "status", "--porcelain", "--ignored") == status and worktrees(tmp_path) == []
    assert left_behind(tmp_path) == []
    assert T.check(root) == seen
    assert (root / L.validate_specs(root, root / SET, "r1")).read_bytes() == validation


@needs_pin
def test_a_repair_bundle_takes_the_kinds_of_the_first_bundle(tmp_path):
    root = T.with_specs(tmp_path / "r")
    rep_path = write(tmp_path / "repair.json", {"reader": "r1", "specs": {"upwind-wide": T.WIDE_REPAIRED}})
    p, rep, _ = tool(root, rep_path, tmp_path, "--first", str(root / SET / "specs_r1.json"), limit=60)
    assert p.returncode == 0, p.stdout + p.stderr
    assert rep["specs"] == {"upwind-wide": {**rep["specs"]["upwind-wide"], "status": "answered", "kinds": [T.STABLE]}}
    assert rep["first_sha256"] == T.sha((root / SET / "specs_r1.json").read_bytes())
    # without --first a repair bundle is no bundle (no `entries`)
    p, _, _ = tool(root, rep_path, tmp_path)
    assert p.returncode == 2 and p.stdout.startswith("ERROR: ") and "`entries`" in p.stdout


@pytest.mark.parametrize("text, message", [
    ("{not json", "not JSON"),
    ("[]", "not an object with `entries` and `specs`"),
    (json.dumps({"specs": {}}), "not an object with `entries` and `specs`"),
    (json.dumps({"entries": [{"id": "x", "claim": 0, "kind": T.STABLE, "spec": "gone"}], "specs": {}}),
     "the entries cannot be read as the runner reads them")])
def test_a_bundle_that_cannot_be_read_is_an_error_with_one_line(tmp_path, text, message):
    root = T.new_repo(tmp_path / "r")
    p, rep, _ = tool(root, write(tmp_path / "b.json", text), tmp_path, timeout=60)
    assert p.returncode == 2 and rep is None
    assert p.stdout.count("\n") == 1 and p.stdout.startswith("ERROR: ") and message in p.stdout


def test_a_repair_bundle_with_a_spec_the_first_does_not_hold_is_an_error(tmp_path):
    root = T.with_specs(tmp_path / "r")
    rep_path = write(tmp_path / "repair.json", {"specs": {"new-name": T.WIDE_REPAIRED}})
    p, _, _ = tool(root, rep_path, tmp_path, "--first", str(root / SET / "specs_r1.json"), timeout=60)
    assert p.returncode == 2 and "`new-name`, no spec of the first bundle" in p.stdout


# ---------------------------------------------------------------- two facts about the frozen runner

def test_fact_a_a_first_draft_without_a_repair_bundle_is_accepted_at_check_and_run(tmp_path):
    """(a), the half `checks` decides: with the validation file committed and no repair bundle, both bundles pass
    `checks` at the stages check and run, and nothing is taken as repaired. The other half (an invalid spec is
    never run; its entries get `spec-invalid`) is the next test, at the pin."""
    root = T.validated(T.with_specs(tmp_path / "r"))
    assert not (root / SET / "specs_r1_repaired.json").exists()
    for stage in ("check", "run"):
        got = T.check(root, stage)
        assert set(got["bundles"]) == {"r1", "r2"} and got["repaired"] == {}, stage


@needs_pin
def test_fact_a_at_the_run_a_spec_with_a_validation_error_and_no_repair_is_never_run(tmp_path):
    """run_later.py `pin_run` (the spec that runs: the first draft if valid, else a valid repair, else none; and an
    entry whose spec is not run: NOT_STATED, reason `spec-invalid`), with no repair bundle at all."""
    root = T.with_specs(tmp_path / "r")
    for r in ("r1", "r2"):
        L.validate_specs(root, root / SET, r)
    T.commit(root, "validation")
    L.run(root, root / SET)
    v = json.loads((root / SET / "verdicts_r1.json").read_text())
    assert v["specs"]["invalid"] == ["broken", "upwind-wide"] and v["specs"]["repaired"] == []
    assert "broken" not in v["groups"] and "upwind-wide" not in v["groups"]
    by = {(k["id"], k["claim"]): k for k in v["claims"]}
    for key in ((T.G, 0), (T.C, 0)):                               # the entries that name the two invalid specs
        assert (by[key]["named"], by[key]["reason"]) == (L.NOT_STATED, "spec-invalid"), key
        assert "printed" not in by[key]


@needs_pin
def test_fact_b_the_empty_object_passes_validate_for_a_scheme_kind(tmp_path):
    """(b): `validate(P, K, name, {}, [kind])` at the pin is `ok` for a kind of the scheme layer, so an empty spec
    is no invalid spec (it gets no repair; at the run it is checked like any other). Run in the runner's own
    isolation: the pin checked out, `python -S`, RV3.clean_env, L.at_pin, with the pin's own key file
    (spec_keys_49ecde2.json; spec_keys.json also has kinds added after the pin, line of 2026-12-02)."""
    pin = L.load_pin(L.BENCH / "later_readings" / "V4_PIN.md")
    wt = tmp_path / "checker"
    subprocess.run(["git", "worktree", "add", "--detach", str(wt), pin["checker_commit"]], cwd=L.ROOT, check=True,
                   capture_output=True, timeout=300)
    try:
        script = write(tmp_path / "b.py", f"""
import importlib.util, json, sys
from pathlib import Path
s = importlib.util.spec_from_file_location("rl", {str(L.BENCH / "run_later.py")!r})
L = importlib.util.module_from_spec(s); s.loader.exec_module(L)
pin = L.load_pin(L.BENCH / "later_readings" / "V4_PIN.md")
P = L.at_pin(Path({str(wt)!r}), pin)
K = json.loads((L.BENCH / "later_readings" / "spec_keys_49ecde2.json").read_text())
kinds = [k for k, v in K["kinds"].items() if v["layer"] == "schemes"]
print(json.dumps({{k: L.validate(P, K, "empty", {{}}, [k]) for k in kinds}}))
""")
        p = subprocess.run([sys.executable, "-S", str(script)], env=L.RV3.clean_env(wt), cwd="/tmp",
                           capture_output=True, text=True, timeout=120)
        assert p.returncode == 0, p.stderr[-2000:]
        got = json.loads(p.stdout.strip().splitlines()[-1])
        assert got and got == {k: L.OK for k in got}
        assert T.STABLE in got and T.TVD_CLASS in got
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=L.ROOT, capture_output=True, timeout=120)


# ---------------------------------------------------------------- --part: the development pin of sets 3 and 4

LATER = L.BENCH / "later_readings"
SA = _load("spec_answer_under_test", TOOL)


@pytest.mark.parametrize("part", ["v3", "v4"])
def test_the_dev_pin_with_part_resolves_that_set_as_the_runner_does(part):
    """DEV_PIN.md --part v3|v4: the pin the tool runs is the runner's `load_pin(DEV_PIN.md, part)`, the set of that
    part (its readings, its layer-B files, its key file), and the key file passes at its recorded sha256. Only the
    pin file, the protocol and the key file are read (no set contents, no checkout)."""
    RL = SA._load_runner()
    pin, root = SA.resolve_pin(RL, LATER / "DEV_PIN.md", part)
    assert root == ROOT and pin == RL.load_pin(LATER / "DEV_PIN.md", part)
    other = {"v3": "v4", "v4": "v3"}[part]
    assert pin["set"] == f"dev_{part}" and pin["dev"] is True
    assert pin["readers"] == {r: f"benchmark/later_readings/readings_{part}_{r}.json" for r in ("r1", "r2")}
    assert pin["layer_b"] == {r: f"benchmark/later_readings/layer_b_dev_{part}_{r}.json" for r in ("r1", "r2")}
    assert all(other not in v for k in ("readers", "layer_b", "specs") for v in pin[k].values())
    assert RL.spec_keys_file(pin) == "benchmark/later_readings/spec_keys.json"          # the pin's own, both parts


def cli(*args: str) -> subprocess.CompletedProcess:
    """The tool as a user runs it, on a pin it refuses before any bundle is read or any checkout made."""
    return subprocess.run([sys.executable, str(TOOL), *args, "--bundle", "/nonexistent/b.json"],
                          capture_output=True, text=True, timeout=120)


def test_the_dev_pin_without_part_refuses_as_the_runner_does():
    p = cli("--set", str(LATER / "DEV_PIN.md"))
    assert p.returncode == 2 and p.stdout.startswith("ERROR: ")
    assert "name the set with --part, one of ['v3', 'v4']" in p.stdout
    p = cli("--set", str(LATER / "DEV_PIN.md"), "--part", "v5")
    assert p.returncode == 2 and "name the set with --part" in p.stdout


def test_a_single_set_pin_is_unchanged_and_refuses_part():
    RL = SA._load_runner()
    pin, root = SA.resolve_pin(RL, LATER / "V4_PIN.md")
    assert root == ROOT and pin == RL.load_pin(LATER / "V4_PIN.md") and "sets" not in pin
    assert RL.spec_keys_file(pin) == "benchmark/later_readings/spec_keys_49ecde2.json"
    p = cli("--set", str(LATER / "V4_PIN.md"), "--part", "v4")
    assert p.returncode == 2 and p.stdout.startswith("ERROR: ") and "--part is for a pin file of several sets" in p.stdout
    # without --part it gets past the pin and fails only on the (missing) bundle
    p = cli("--set", str(LATER / "V4_PIN.md"))
    assert p.returncode == 2 and "/nonexistent/b.json: cannot be read" in p.stdout


def test_the_tool_is_the_file_the_protocol_last_records():
    """Section 11 of the protocol records each change of this tool, the latest last ("`tools/spec_answer.py`
    changes from sha256 `old` to `new`"); the tool is the file of that last record."""
    import re
    text = " ".join((L.BENCH / "READING_POLICY_PREREG.md").read_text().split())
    got = re.findall(r"`tools/spec_answer\.py` changes from sha256 `([0-9a-f]{64})` to `([0-9a-f]{64})`", text)
    assert got and got[-1][1] == T.sha(TOOL.read_bytes())
    assert got[0][0] == "261565a0504f3e275e45adba9ccc014047a8ff9ef2d924ed8fdf2d60eb2d4bac"   # the 2026-12-02 frozen-pin line
