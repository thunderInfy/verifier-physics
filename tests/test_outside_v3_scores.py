"""Outside benchmark v3, phase B (benchmark/outside_v3/run_v3.py): the freeze assertions, the two pins' import
isolation, the spec translation commit and its order, determinism, the override merge, the rule-5 scoring cases
(one per polarity branch) and that V3_RESULTS.md is rendered from the verdict files. The checker is not re-run here
(the pins ran from throwaway worktrees, removed afterwards); the freeze is asserted at the commit that wrote the
verdict files, so later work on main does not break the record."""
import copy
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

D = Path(__file__).resolve().parent.parent / "benchmark" / "outside_v3"


def _load(name):
    s = importlib.util.spec_from_file_location(f"{name}_under_test", D / f"{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


R = _load("run_v3")


def verdicts(pin):
    return json.loads((D / f"verdicts_{pin}.json").read_text())


def verdict_commit() -> str:
    return R.git("log", "-1", "--format=%H", "HEAD", "--", "benchmark/outside_v3/verdicts_new.json").decode().strip()


def first_verdicts_commit() -> str:
    paths = [f"benchmark/outside_v3/{f}" for f in R.VERDICT_FILES]
    return R.git("log", "--reverse", "--format=%H", "HEAD", "--", *paths).decode().split()[0]


# ---------------------------------------------------------------- freeze (rules 1, 3b)

def test_freeze_holds_at_the_commit_that_wrote_the_verdicts_and_at_head():
    assert R.frozen_errors(at=verdict_commit(), worktree=False) == []
    assert R.frozen_errors() == []


def test_readings_and_items_on_disk_are_frozen():
    for name, commit in R.READINGS_COMMITS.items():
        assert R.git("show", f"{commit}:benchmark/outside_v3/{name}") == (D / name).read_bytes()
        assert commit in (D / "V3_PIN.md").read_text()
    assert R.git("show", f"{R.FROZEN}:benchmark/outside_v3/items.jsonl") == (D / "items.jsonl").read_bytes()


def test_freeze_check_catches_a_changed_readings_file(tmp_path, monkeypatch):
    for name in ("items.jsonl", *R.READINGS_COMMITS):
        (tmp_path / name).write_bytes((D / name).read_bytes())
    monkeypatch.setattr(R, "HERE", tmp_path)
    (tmp_path / "readings_a2.json").write_bytes((D / "readings_a2.json").read_bytes() + b"\n")
    errs = R.frozen_errors(at=verdict_commit())
    assert errs == ["readings_a2.json on disk is not byte-identical to its readings commit 8eeef01"]


def test_specs_and_sensitivity_equal_the_translation_commit_which_precedes_the_first_run():
    """The verdict files name the translation commit by its hash before the rebase onto main (V3_PIN.md); a rebase
    keeps trees, so the commit found on this history is matched to the recorded one by the tree ids of its paths."""
    prov = json.loads((D / "V3_PROVENANCE.json").read_text())["translation_commit"]
    tc = R.translation_commit()
    assert tc
    for p, tree in prov["trees"].items():
        assert R.full(f"{tc}:{p}") == tree
        assert R.full(f"HEAD:{p}") == tree
        assert not R.git("diff", "--name-only", tc, "HEAD", "--", p).strip()
    # SENSITIVITY.json first appears in the translation commit
    assert R.git("log", "--reverse", "--format=%H", "HEAD", "--", "benchmark/outside_v3/SENSITIVITY.json").split()[0].decode() == tc
    first = first_verdicts_commit()
    R.git("merge-base", "--is-ancestor", tc, first)          # raises if not an ancestor
    assert tc != first
    # no verdicts file exists at the translation commit
    assert not R.git("ls-tree", "--name-only", tc, "benchmark/outside_v3/").decode().count("verdicts_")
    assert prov["recorded"] in (D / "V3_PIN.md").read_text()
    for name in R.VERDICT_FILES:
        assert json.loads((D / name).read_text())["translation_commit"] in (tc, prov["recorded"]), name
    if _exists(prov["recorded"]):
        # the pre-rebase commit is still in this clone (a fresh clone of main lacks it): its trees are the recorded ones
        for p, tree in prov["trees"].items():
            assert R.full(f"{prov['recorded']}:{p}") == tree


def _exists(rev: str) -> bool:
    try:
        R.git("cat-file", "-e", f"{rev}^{{commit}}")
        return True
    except subprocess.CalledProcessError:
        return False


def test_translated_spec_is_the_draft_verbatim():
    drafts = json.loads((D / "readings.json").read_text())["specs"]
    for path, draft in drafts.items():
        assert (D.parent / path).read_text() == json.dumps(draft, indent=1, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- the two pins (rule 2)

def test_each_pin_imported_its_own_checker():
    new, old = verdicts("new"), verdicts("old")
    assert (new["pin"], new["checker_commit"]) == ("NEW", R.NEW)
    assert (old["pin"], old["checker_commit"]) == ("OLD", R.OLD)
    assert new["physverify_file"] != old["physverify_file"]
    assert new["checker_root"] != old["checker_root"]
    for v in (new, old):
        for f in ("physverify_file", "narrowing_file"):
            assert Path(v[f]).is_relative_to(v["checker_root"]), (v["pin"], f)
        assert not Path(v["checker_root"]).is_relative_to(R.ROOT)      # outside the repository, never this tree
        assert not Path(v["checker_root"]).exists()                    # the throwaway worktree was removed
    assert (new["lean_store"], old["lean_store"]) == (R.STORES["NEW"], R.STORES["OLD"])


def test_pins_score_the_same_readings_and_the_class_kind_is_not_statable_at_old():
    new, old = verdicts("new"), verdicts("old")
    assert [(r["id"], r["index"]) for r in new["a1"]["readings"]] == [(r["id"], r["index"]) for r in old["a1"]["readings"]]
    assert set(new["a1"]["groups"]) == set(old["a1"]["groups"])
    for g in old["a1"]["groups"].values():
        assert g["tvd_monotone_class"]["verdict"] == R.NOT_STATABLE


def test_every_old_new_difference_is_attributed():
    d = R.pin_diff(verdicts("old")["a1"], verdicts("new")["a1"])
    assert d["readings"] and all(x["cause"] != "unattributed" for x in d["components"] + d["readings"])


# ---------------------------------------------------------------- timeout and determinism (rules 3c, 3d)

def test_new_twice_gives_identical_verdict_files_and_seeds_are_recorded():
    assert (D / "verdicts_new.json").read_bytes() == (D / "verdicts_new_rerun.json").read_bytes()
    for v in (verdicts("new"), verdicts("old")):
        assert v["seed"] == R.SEED and v["timeout"] == R.TIMEOUT
    assert R.clean_env(Path("/x"))["PYTHONHASHSEED"] == R.SEED["PYTHONHASHSEED"]


def test_a_timeout_is_unknown_with_reason_and_counted_apart(monkeypatch):
    monkeypatch.setattr(R, "TIMEOUT", 1)

    def slow():
        while True:
            pass
    with pytest.raises(R._Timeout):
        R._with_timeout(slow)
    run = {"readings": [{"id": "x", "index": 0, "fields": ["alone", "with_hypotheses"], "verdict": R.UNKNOWN,
                         "sentence_verdict": R.UNKNOWN, "timeout": True, "states_sentence": True, "components": []}]}
    rows = R.evaluate({"items": [{"id": "x", "readings": [{"states_sentence": True}]}]}, run,
                      {"x": {"source_id": "s", "property": "tvd"}}, {"x": {"alone": "TRUE", "with_hypotheses": "TRUE"}})
    t = R.tally(rows)
    assert (t["timeout"], t["gap"]) == (2, 2)


# ---------------------------------------------------------------- overrides (rule 4)

def test_override_is_deep_merged_and_changes_the_check():
    from physverify import schemes
    from physverify.schemes import bench
    c = R.OVERRIDE_DEMO
    base = json.loads((R.ROOT / c["spec"]).read_text())
    merged = R.deep_merge(base, c["override"])
    assert merged["claims"] == {**base["claims"], "von_neumann_cfl": ["0", "2"]}   # positive_cfl kept
    run = lambda ov: schemes.check(bench._spec(R.ROOT, c["spec"], ov, [c["claim"]]))["claims"][0]["verdict"]  # noqa: E731
    assert run({"claims": merged["claims"]}) == "REFUTED"
    assert run({}) == "VERIFIED"
    demo = verdicts("new")["override_demo"]
    assert (demo["merged"], demo["base"]) == ("REFUTED", "VERIFIED")
    for x in demo["a2_merged_claims"]:
        assert x["merged_claims"] == {**base["claims"], **x["override"]["claims"]}


def test_deep_merge_replaces_lists_and_recurses_dicts():
    assert R.deep_merge({"a": {"b": 1, "c": [1]}}, {"a": {"c": [2]}}) == {"a": {"b": 1, "c": [2]}}


# ---------------------------------------------------------------- the scoring rule (rule 5)

def _reading(states, quantifiers, negated=False):
    return {"states_sentence": states, "narrowing": None if states else "narrowed to one instance",
            "narrowed": [{"param": p, "quantifier": q} for p, q in quantifiers],
            "formalization": [{"claim": "tvd_monotone_class", **({"negated": True} if negated else {})}]}


@pytest.fixture
def narrowing(monkeypatch):
    from physverify.schemes import narrowing
    monkeypatch.setattr(R, "PARAM_MATCH", {("x", "scheme"): ("scheme", ""), ("x", "flux"): (None, ""),
                                           ("x", "cfl"): ("scheme", "")})
    return narrowing


@pytest.mark.parametrize("qk, params, instance, sentence", [
    ("universal", [("scheme", "universal")], "REFUTED", "REFUTED"),           # NECESSARY: an instance refutes
    ("universal", [("scheme", "universal")], "VERIFIED", "NOT_REFUTED"),      # NECESSARY: never VERIFIED
    ("existential", [("scheme", "existential")], "VERIFIED", "VERIFIED"),     # SUFFICIENT: an instance verifies
    ("existential", [("scheme", "existential")], "REFUTED", "UNKNOWN"),       # SUFFICIENT: a failing instance says nothing
    ("none", [("scheme", "universal")], "VERIFIED", "UNKNOWN"),               # no quantifier from the collector
    ("universal", [("scheme", "universal"), ("flux", "universal")], "REFUTED", "UNKNOWN"),   # not that parameter
])
def test_rule5_polarity_branches(narrowing, qk, params, instance, sentence):
    assert R.rule5(_reading(False, params), "x", qk, instance, narrowing) == sentence


def test_rule5_takes_the_collectors_quantifier_over_the_readers(narrowing):
    # the reader wrote existential, the item's quantifier_kind is universal: the item's wins (NECESSARY)
    assert R.rule5(_reading(False, [("scheme", "existential")]), "x", "universal", "VERIFIED", narrowing) == "NOT_REFUTED"


def test_rule5_mixed_is_unknown(narrowing, monkeypatch):
    monkeypatch.setattr(R, "rule5_narrowed", lambda r, i, q: [{"param": "a", "quantifier": "universal"},
                                                               {"param": "b", "quantifier": "existential"}])
    assert R.rule5(_reading(False, [("scheme", "universal")]), "x", "universal", "REFUTED", narrowing) == "UNKNOWN"


def test_rule5_states_sentence_passes_through(narrowing):
    for v in ("VERIFIED", "REFUTED", "UNKNOWN"):
        assert R.rule5(_reading(True, []), "x", "universal", v, narrowing) == v


def test_param_match_covers_every_narrowed_parameter_and_names_quantified_over():
    its = R.items()
    for name in ("readings.json", "readings_a2.json"):
        for e in R.load(name)["items"]:
            for r in e["readings"]:
                for p in r.get("narrowed") or []:
                    m, why = R.PARAM_MATCH[e["id"], p["param"]]
                    assert why and (m is None or m in its[e["id"]]["quantified_over"])


def test_stored_sentence_verdicts_are_rule5_of_the_instance_verdicts():
    """NEW's stored rule-5 verdicts equal rule5() through this tree's narrowing.py, whose file equals NEW's."""
    from physverify.schemes import narrowing
    assert not R.git("diff", "--name-only", R.NEW, "--", "physverify/schemes/narrowing.py").strip()
    data = {e["id"]: e for e in R.load("readings.json")["items"]}
    for r in verdicts("new")["a1"]["readings"]:
        rd = data[r["id"]]["readings"][r["index"]]
        assert r["sentence_verdict"] == R.rule5(rd, r["id"], r["quantifier_kind"], r["verdict"], narrowing)


# ---------------------------------------------------------------- sensitivity rows (fixed in the translation commit)

def test_sensitivity_rules_hit_the_teams_counts():
    v = R.compute()
    h = v["sensitivity_hits"]
    assert h["nontrivial"]["items"] == h["nontrivial"]["team_count"] == 5
    assert h["yee_apart"]["items"] == h["yee_apart"]["team_count"] == 10
    assert h["without_oc"]["items"] == h["without_oc"]["team_count"] == 13


# ---------------------------------------------------------------- the record (V3_RESULTS.md)

def test_results_md_is_the_rendering_of_the_verdict_files():
    assert (D / "V3_RESULTS.md").read_text() == R.render()


def test_results_md_numbers_move_with_the_verdict_files(monkeypatch):
    """Every row is computed from the verdict files: flipping one stored sentence verdict changes the headline."""
    V = R.verdict_files()
    W = copy.deepcopy(V)
    for r in W["NEW"]["a1"]["readings"]:
        if r["id"] == "shu_am257_notes:09":
            r["sentence_verdict"] = "VERIFIED"
    monkeypatch.setattr(R, "verdict_files", lambda: W)
    t = R.compute()["t"]["NEW"]["all"]
    assert (t["decided_fields"], t["match"]) == (2, 2)
    assert R.render() != (D / "V3_RESULTS.md").read_text()


def test_headline_rows_in_rule7_order():
    rows = R.result_rows(R.compute())
    names = [(r[0], r[1], r[2]) for r in rows]
    assert names[:3] == [("HEADLINE", "NEW", "all 69"), ("HEADLINE", "NEW", f"without {R.YEE}"),
                         ("HEADLINE", "NEW", f"without {R.OC}")]
    assert names[3][:2] == ("OLD pin", "OLD")
    assert names[-1][0].startswith("instance level")


# ---------------------------------------------------------------- the row added after scoring (rendering only)

# git blob ids of the verdict files at 3d4a8a3 (on main before the row was added): the row reads these very bytes
VERDICT_BLOBS = {"verdicts_new.json": "81c95ee5b7e178a903b5559a1b1b387b60c17150",
                 "verdicts_old.json": "1bada0f926f1e5ea44d4b5fb13f05c4148e14f16",
                 "verdicts_new_rerun.json": "81c95ee5b7e178a903b5559a1b1b387b60c17150"}


def test_verdict_files_are_byte_unchanged_since_the_first_run():
    """The three verdict files are the blobs main had at 3d4a8a3 (a git blob id is the sha1 of a 'blob <size>'
    header, a zero byte and the file's bytes), so the row added after scoring renders the first run's verdicts."""
    import hashlib
    assert set(VERDICT_BLOBS) == set(R.VERDICT_FILES)
    for name, blob in VERDICT_BLOBS.items():
        data = (D / name).read_bytes()
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob, name
        assert R.git("rev-parse", f"3d4a8a3:benchmark/outside_v3/{name}").decode().strip() == blob, name


def test_added_instance_row_without_oc_is_last_labelled_and_from_the_same_verdicts():
    v = R.compute()
    rows = R.result_rows(v)
    added = [r for r in rows if r[0] == R.ADDED_ROW]
    assert rows[-2:] == added and [r[1] for r in added] == ["NEW", "OLD"]
    assert "row added after scoring; same verdict files" in R.ADDED_ROW and R.OC in R.ADDED_ROW
    assert R.ADDED_ROW.startswith("instance level (pre-rule, secondary), without ")
    assert all(r[2] == f"without {R.OC}" and r[3] == "instance" for r in added)
    H = R.HEAD
    full = {r[1]: r for r in rows if r[0] == "instance level (pre-rule, secondary)"}
    for pin, r in zip(("NEW", "OLD"), added):
        # the instance-level rows of the first rendering, minus the O-C items
        inst = [x for x in v["rows"][f"{pin}/instance"] if x["source"] != R.OC]
        assert r == R._line(R.ADDED_ROW, pin, f"without {R.OC}", "instance", "P", R.tally(inst))
        assert r[H.index("items")] == len(inst) == (v["t"][pin]["all"]["items"]
                                                    - v["sensitivity_hits"]["without_oc"]["items"])
        # no O-C item has a reading, so stated, decided, MATCH and WRONG are those of the all-items instance row
        for col in ("stated", "decided fields", "MATCH", "WRONG"):
            assert str(r[H.index(col)]).split("/")[0] == str(full[pin][H.index(col)]).split("/")[0], (pin, col)
    text = (D / "V3_RESULTS.md").read_text()
    assert text.count("[row added after scoring; same verdict files]") == 2
    # every line of the first rendering (main at 3d4a8a3) is still there, in order: the row only adds lines
    before = R.git("show", "3d4a8a3:benchmark/outside_v3/V3_RESULTS.md").decode().splitlines()
    now = iter(text.splitlines())
    assert all(line in now for line in before)
