"""benchmark/crosscheck_ls/ls_recheck_agreement.{json,md}: the old (schemes/univariate.py) and new (recheck_algebra.py)
phi_box_recheck / stencil_box_recheck on every stored certificate, and planted univariate faults.

Collecting the certificates (ls_recheck_certs.jsonl) takes ~30 min (--collect) and rerunning both re-checks on all of
them ~3 min (--check), so here: the summary and the Markdown are recomputed from the committed rows, both re-checks
are rerun on every test-suite and every stencil certificate and on every 10th crosscheck limiter certificate and must
give the committed outcomes, a sample of the crosscheck certificates is rebuilt from the door, and the planted
faults run live."""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "benchmark" / "crosscheck_ls"


def _script():
    spec = importlib.util.spec_from_file_location("ls_recheck_agreement", HERE / "ls_recheck_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AG = _script()
DATA = json.loads((HERE / "ls_recheck_agreement.json").read_text(encoding="utf-8"))
CERTS = AG.certs()


def test_summary_and_markdown_follow_from_the_rows():
    assert DATA == json.loads(json.dumps(AG.summarise(DATA["rows"], DATA["planted"])))
    assert (HERE / "ls_recheck_agreement.md").read_text(encoding="utf-8") == AG.render_md(DATA)
    assert [(r["source"], r["row"], r["door"]) for r in DATA["rows"]] == [(c["source"], c["row"], c["door"])
                                                                          for c in CERTS]
    assert all(r["certificate_sha256"] == AG._sha(c["certificate"]) for r, c in zip(DATA["rows"], CERTS))


def test_every_decided_crosscheck_item_is_listed():
    rec = [json.loads(x) for x in (HERE / "results.jsonl").read_text().splitlines()]
    want = {r["id"] for r in rec if r["ours"]["verdict"] in ("VERIFIED", "REFUTED")}
    assert want == {r["row"] for r in DATA["rows"] if r["source"] == "crosscheck_ls"} and len(want) == 1434
    assert DATA["crosscheck_verdict_moved_since_results_jsonl"] == []


def test_old_and_new_agree_everywhere():
    t = DATA["totals"]
    assert t["differ"] == 0 and t["certificates"] == t["same_outcome_text"] == len(CERTS) == 1617
    for r in DATA["rows"]:
        if r["source"] == "crosscheck_ls":
            assert r["old_recheck"] == r["new_recheck"] == "passed", r
    assert t["both_fail"] == 24                                        # the tests' damaged certificates


def _rerun_subset():
    phi_cc = [i for i, c in enumerate(CERTS) if c["source"] == "crosscheck_ls" and c["door"] == "phi_box"]
    return [i for i, c in enumerate(CERTS) if c["source"] == "tests" or c["door"] == "stencil_box"] + phi_cc[::10]


def test_both_rechecks_give_the_committed_outcomes_on_a_fixed_part():
    old = AG.old_modules()
    idx = _rerun_subset()
    assert len(idx) > 1100
    for i in idx:
        assert AG.row_of(CERTS[i], old) == DATA["rows"][i], CERTS[i]["row"]


def test_test_certificates_give_the_live_result_on_their_json_copy():
    for c in CERTS:
        if c["source"] == "tests":
            assert list(AG.NEW[c["door"]].recheck(c["certificate"])) == c["live_result"], c["row"]


@pytest.mark.parametrize("k", range(0, 1434, 179))
def test_a_sample_of_stored_certificates_is_what_the_door_gives(k):
    c = [c for c in CERTS if c["source"] == "crosscheck_ls"][k]
    items = {json.loads(x)["id"]: json.loads(x) for x in (HERE / "items.jsonl").read_text().splitlines()}
    got = AG._crosscheck_one(items[c["row"]])
    assert got["door_verdict"] == c["door_verdict"] and got["certificate"] == c["certificate"]


def test_planted_faults_flip_the_door_and_only_the_new_recheck_catches_them():
    assert json.loads(json.dumps(AG.planted_rows(AG.old_modules()))) == DATA["planted"]
    assert len(DATA["planted"]) == 5
    for p in DATA["planted"]:
        assert p["correct_verdict"] == "REFUTED" and p["faulty_door_verdict"] == "VERIFIED", p   # the flip happens
        assert p["old_recheck"] == "passed" and not p["old_caught"], p      # the shared fault passes the old one
        assert p["new_caught"] and p["new_verdict"] == p["printed_with_new_recheck"] == "UNKNOWN", p
    faults = {p["fault"].split()[0] for p in DATA["planted"]}
    assert faults == {"univariate.sturm_sequence", "univariate.roots_open", "univariate.nonneg_on"}


def test_old_copies_are_the_files_on_main_before_the_change():
    for door, (path, _) in AG.OLD.items():
        try:
            old = subprocess.run(["git", "show", f"041ea37a:physverify/{door}_recheck.py"], cwd=ROOT,
                                 capture_output=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            pytest.skip("history not available (shallow clone); the script checks the copies' sha256 instead")
        assert path.read_bytes() == old
