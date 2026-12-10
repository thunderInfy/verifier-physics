"""benchmark/imex_s1/irk_recheck_agreement.{json,md} are what the script gives now (about 2 s, so it runs in CI)."""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "benchmark" / "imex_s1"


def _script():
    spec = importlib.util.spec_from_file_location("irk_recheck_agreement", HERE / "irk_recheck_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AG = _script()
DATA = AG.build()


def test_committed_files_equal_a_rerun():
    assert (HERE / "irk_recheck_agreement.json").read_text(encoding="utf-8") == json.dumps(DATA, indent=1) + "\n"
    assert (HERE / "irk_recheck_agreement.md").read_text(encoding="utf-8") == AG.render_md(DATA)


def test_every_recorded_stability_verdict_is_listed():
    for src, path in AG.IMEX_S1:
        rec = json.loads(path.read_text(encoding="utf-8"))
        want = {r["label"] for r in rec["rows"] if r["claim"].split()[0] in ("a_stable", "l_stable")
                and r["actual"] in ("VERIFIED", "REFUTED")}
        assert want == {r["row"] for r in DATA["rows"] if r["source"] == src} and len(want) == 48
    rec = json.loads(AG.IKRAW[1].read_text(encoding="utf-8"))
    want = {r["id"] for r in rec["claims"] if r["call"] == "stable" and r["verdict"]["verdict"] in ("VERIFIED",
                                                                                                     "REFUTED")}
    assert want == {r["row"] for r in DATA["rows"] if r["source"] == AG.IKRAW[0]}


def test_old_and_new_agree_and_pass_on_every_recorded_verdict():
    via = [r for r in DATA["rows"] if r["via_irk_recheck"]]
    assert len(via) == 104 and DATA["totals"]["differ"] == 0
    assert all(r["old_recheck"] == r["new_recheck"] == "passed" for r in via)
    assert all(r["new_verdict"] == r["recorded_verdict"] for r in via)


def test_planted_bugs():
    always, nonlinear = DATA["planted"]
    assert always["irk_verdict"] == nonlinear["irk_verdict"] == "VERIFIED"
    assert always["correct_verdict"] == "REFUTED (AXIS)"
    assert always["new_caught"] and always["old_caught"]          # old: only through its field construction
    assert nonlinear["new_caught"] and not nonlinear["old_caught"]


def test_old_copy_is_the_file_on_main_before_the_change():
    try:
        old = subprocess.run(["git", "show", "f0dd9557:physverify/irk_recheck.py"], cwd=ROOT, capture_output=True,
                             check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("history not available (shallow clone); the script checks the copy's sha256 instead")
    assert (HERE / AG.OLD_FILE.name).read_bytes() == old
