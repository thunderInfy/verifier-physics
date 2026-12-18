"""`measure_lean.py carry`: a measured Lean store is carried to a later commit only when Lean would be handed the
very same theorem files against the same lean/ tree, toolchain and Mathlib; then every theorem keeps its original
measurement record and the store says it was not re-run. On a synthetic store of two specs and three theorems
(no Lean, no git): the checker's own `lean_backend.check_batch` writes the files, `measure_lean.Replay` answers
them from the store, as in `collect`."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

from conftest import assert_on_history

from physverify import lean_backend

PAPER = Path(__file__).resolve().parent.parent / "papers" / "scheme-claims"
OLD_COMMIT, NEW_COMMIT, NEWER_COMMIT = "a" * 40, "b" * 40, "c" * 40
REGISTRY = {"conservative": "PhysVerify.Scheme.conserves_of_telescoping", "del_equations": "PhysVerify.del_verified_meaning"}
STD = ["Classical.choice", "Quot.sound", "propext"]


@pytest.fixture(scope="module")
def ml():
    spec = importlib.util.spec_from_file_location("measure_lean", PAPER / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _key(schemes: str, lean: str = "1" * 40) -> dict:
    return {"lean_toolchain": "leanprover/lean4:v4.30.0-rc1", "mathlib_rev": "f" * 40,
            "trees": {"lean": lean, "physverify/schemes": schemes}}


def _units(proofs: dict | None = None, label: str = "exact") -> list:
    """Two specs: "one" states t_a and t_b, "two" states t_c. A claim is "proven (Lean)" when its theorems are
    accepted, else `label` (the Python label, which a commit may rename without touching a theorem)."""
    proofs = {"t_a": "norm_num", "t_b": "simp", "t_c": "rfl", **(proofs or {})}

    def unit(names):
        def go():
            res = lean_backend.check_batch([(n, f"({i} : Nat) = {i}", proofs[n]) for i, n in enumerate(names)],
                                           preamble="set_option linter.all false")
            ok = all(res[n].ok for n in names)
            return {"claims": [{"claim": "conservative", "verdict": "VERIFIED", "guarantee": "proven (Lean)" if ok else label},
                               {"claim": "consistent", "verdict": "REFUTED", "guarantee": label}]}
        return go
    return [("one", "schemes", unit(["t_a", "t_b"])), ("two", "bench", unit(["t_c"]))]


def _measured(ml, extra_theorem: bool = False) -> dict:
    """The store a real run would leave for `_units()` at OLD_COMMIT: every file `collect` would write, accepted."""
    store = {"theorems": {}, "specs": {}}
    key, host = _key("2" * 40), {"name": "lean-test", "machine": "test", "cpus": 8, "ram_gb": 32}
    for uid, kind, go in _units():
        with ml.Replay(store) as rp:
            go()
        for h, (src, _) in rp.pending.items():
            name = dict((b, a) for a, b in rp.used)[h]
            store["theorems"][h] = {
                "name": name, "status": "accepted", "axioms": STD, "exit": 0, "seconds": 1.5, "peak_rss_mb": 2000,
                "limit_s": 1200, "host": host["name"], "log": f"'{name}' depends on axioms: [propext]",
                "attempts": [{"status": "accepted", "seconds": 1.5, "limit_s": 1200}]}
        with ml.Replay(store) as rp:
            decided = go()
        assert not rp.pending
        store["specs"][uid] = {"kind": kind, "commit": OLD_COMMIT, "key": key, "theorems": [list(x) for x in rp.used],
                               "lean_wall_s": 1.5 * len(rp.used), "statuses": {"accepted": len(rp.used)}, **decided}
    if extra_theorem:      # a theorem the old code stated for a spec that is no longer counted
        store["theorems"]["0" * 20] = {**next(iter(store["theorems"].values())), "name": "t_gone"}
        store["specs"]["gone"] = {"kind": "bench", "commit": OLD_COMMIT, "key": key, "theorems": [["t_gone", "0" * 20]],
                                  "lean_wall_s": 1.5, "statuses": {"accepted": 1}, "claims": []}
    store.update(commit=OLD_COMMIT, file_commit=OLD_COMMIT, key=key, host=host, measured="2026-11-28",
                 limits={"per_theorem_s": 1200, "retry_s": 3600}, runs={"r1": {"host": host["name"], "theorems": 3}},
                 registry={"exit": 0, "seconds": 9.0, "peak_rss_mb": 3000, "host": host["name"], "theorems": {
                     k: {"theorem": v, "axioms": STD, "status": "accepted"} for k, v in REGISTRY.items()}})
    store["summary"] = ml.summary(store)
    return store


def _carry(ml, old, units=None, key=None, commit=NEW_COMMIT, registry=None, name=None, citations=None):
    name = name or f"lean_measured_{old['file_commit'][:7]}.json"
    return ml.carry_store(old, name, key or _key("3" * 40), commit, units or _units(), registry or REGISTRY, "2026-11-29",
                          {} if citations is None else citations)


def test_identical_theorem_texts_carry_with_their_original_records(ml):
    """The schemes tree changed (another key) and a Python label was renamed; the theorem files are the same.
    The new store has every theorem's record untouched, the registry, host, runs and date of the run, the
    claims as HEAD labels them, and says at top level that nothing was re-run."""
    old = _measured(ml)
    frozen = copy.deepcopy(old)
    new, problems = _carry(ml, old, units=_units(label="exact, renamed"))
    assert problems == [] and old == frozen
    assert new["theorems"] == old["theorems"] and len(new["theorems"]) == 3
    assert {k: new[k] for k in ("measured", "host", "limits", "runs", "registry")} == \
        {k: old[k] for k in ("measured", "host", "limits", "runs", "registry")}
    assert new["commit"] == new["file_commit"] == NEW_COMMIT and new["key"] == _key("3" * 40) != old["key"]
    assert all(s["key"] == new["key"] and s["commit"] == NEW_COMMIT for s in new["specs"].values())
    assert {u: s["theorems"] for u, s in new["specs"].items()} == {u: s["theorems"] for u, s in old["specs"].items()}
    c = new["carried"]
    assert (c["from"], c["from_key"], c["from_commit"]) == ("lean_measured_aaaaaaa.json", old["key"], OLD_COMMIT)
    assert (c["theorems_rerun"], c["theorems_carried"], c["theorems_dropped"]) == (0, 3, 0)
    assert c["note"] == "theorem texts identical; not re-run"
    assert (c["measured_commit"], c["measured_store"]) == (OLD_COMMIT, "lean_measured_aaaaaaa.json")
    assert new["summary"]["carried, not re-run"] == {"from": "lean_measured_aaaaaaa.json", "measured at commit": "aaaaaaa",
                                                     "theorems re-run": 0}
    # the labels are HEAD's: the Lean one stays, the Python one is the renamed one; the diff counts exactly that
    assert [x["guarantee"] for x in new["specs"]["one"]["claims"]] == ["proven (Lean)", "exact, renamed"]
    assert c["claims_changed"] == [{"from": ["REFUTED", "exact"], "to": ["REFUTED", "exact, renamed"], "count": 2,
                                    "only_exact_label_reworded": False}]
    assert c["checks_changed"] == []
    assert ml.claims_diff(old, new) == [(u, "consistent", ("REFUTED", "exact"), ("REFUTED", "exact, renamed"))
                                        for u in ("one", "two")]


def test_one_changed_proof_character_refuses_and_names_the_theorem(ml):
    old = _measured(ml)
    new, problems = _carry(ml, old, units=_units({"t_b": "simq"}))
    assert new is None and len(problems) == 1
    assert problems[0].startswith("one: theorem t_b (") and "is not in lean_measured_aaaaaaa.json" in problems[0]
    assert "the text changed" in problems[0] and dict(old["specs"]["one"]["theorems"])["t_b"] in problems[0]


def test_a_changed_lean_tree_toolchain_mathlib_or_registry_refuses(ml):
    old = _measured(ml)
    new, problems = _carry(ml, old, key=_key("3" * 40, lean="9" * 40))
    assert new is None and problems == [f"lean/ tree: {'1' * 40} in lean_measured_aaaaaaa.json, {'9' * 40} now"]
    for field, what in (("lean_toolchain", "Lean toolchain"), ("mathlib_rev", "Mathlib rev")):
        new, problems = _carry(ml, old, key={**_key("3" * 40), field: "other"})
        assert new is None and len(problems) == 1 and problems[0].startswith(what + ": ")
    new, problems = _carry(ml, old, registry={**REGISTRY, "del_equations": "PhysVerify.another_meaning"})
    assert new is None and len(problems) == 1 and "del_equations: PhysVerify.del_verified_meaning in" in problems[0]
    new, problems = _carry(ml, old, registry=dict(reversed(REGISTRY.items())))      # the file's lines in another order
    assert new is None and "order" in problems[0]


CITED = {"tvd_x": "PhysVerify.X.tvd_x", "x_bounds": "PhysVerify.X.x_bounds"}


def _with_citations(store: dict, cited: dict = CITED, status: str = "accepted", axioms=STD) -> dict:
    store = copy.deepcopy(store)
    store["registry"]["citations"] = {k: {"theorem": v, "axioms": list(axioms), "status": status}
                                      for k, v in cited.items()}
    return store


def test_registry_citations_are_carried_only_when_the_cited_names_are_the_same(ml):
    """A store whose registry printed the cited theorems carries them with the registry when HEAD cites the same
    full names. A name HEAD cites that the old registry did not print (a store from before citations, or a newly
    cited theorem), one it no longer cites, or another full name: refused, a real run (registry + ingest-registry)
    is needed, so a citation is never carried into a store that did not measure it."""
    old = _with_citations(_measured(ml))
    new, problems = _carry(ml, old, citations=CITED)
    assert problems == [] and new["registry"]["citations"] == old["registry"]["citations"]
    assert ml.structure_problems(new, "lean_measured_bbbbbbb.json") == []
    for store, now, named in ((_measured(ml), CITED, "tvd_x: absent in"),
                              (old, {**CITED, "y": "PhysVerify.Y.y"}, "y: absent in"),
                              (old, {"tvd_x": CITED["tvd_x"]}, "x_bounds: PhysVerify.X.x_bounds in"),
                              (old, {**CITED, "tvd_x": "PhysVerify.Z.tvd_x"}, "tvd_x: PhysVerify.X.tvd_x in")):
        new, problems = _carry(ml, store, citations=now)
        assert new is None and len(problems) == 1, problems
        assert problems[0].startswith("registry citations (#print axioms of the cited theorems): ") and named in problems[0]
    new, problems = _carry(ml, _measured(ml), citations={})      # nothing cited and nothing printed: carried
    assert problems == [] and "citations" not in new["registry"]


def test_structure_problems_reads_the_registry_citations(ml):
    """Each citation's status is one `ingest-registry` writes (accepted, rejected, error) with a list of axioms, and
    an accepted one rests on the standard axioms only."""
    old = _measured(ml)
    for status, axioms in (("accepted", STD), ("rejected", STD + ["sorryAx"]), ("error", [])):
        assert ml.structure_problems(_with_citations(old, status=status, axioms=axioms), "lean_measured_aaaaaaa.json") == []
    for status, axioms in (("accepted", STD + ["sorryAx"]), ("timeout", STD), ("fine", STD)):
        got = ml.structure_problems(_with_citations(old, status=status, axioms=axioms), "lean_measured_aaaaaaa.json")
        assert len(got) == 2 and all(x.startswith("registry citation ") for x in got), got
    bad = _with_citations(old)
    del bad["registry"]["citations"]["tvd_x"]["axioms"]
    assert ml.structure_problems(bad, "lean_measured_aaaaaaa.json") == [
        "registry citation tvd_x: status 'accepted', axioms None"]


def test_a_record_that_is_not_its_measurement_refuses(ml):
    """A theorem HEAD needs whose status is not that of its last measured attempt (or accepted beside a failed
    exit): refused, named. The same edit on a theorem HEAD no longer states does not matter."""
    old = _measured(ml)
    h = dict(old["specs"]["two"]["theorems"])["t_c"]
    for edit in ({"status": "rejected"}, {"exit": 1}, {"axioms": STD + ["sorryAx"]}, {"status": "fine"}):
        bad = copy.deepcopy(old)
        bad["theorems"][h].update(edit)
        new, problems = _carry(ml, bad)
        assert new is None and len(problems) == 1 and problems[0].startswith(f"two: theorem t_c ({h}): "), edit
    gone = _measured(ml, extra_theorem=True)
    gone["theorems"]["0" * 20]["status"] = "rejected"
    new, problems = _carry(ml, gone)
    assert problems == [] and "0" * 20 not in new["theorems"]


def test_theorems_no_longer_stated_are_dropped_and_counted(ml):
    old = _measured(ml, extra_theorem=True)
    new, problems = _carry(ml, old)
    assert problems == [] and set(new["specs"]) == {"one", "two"} and len(new["theorems"]) == 3
    c = new["carried"]
    assert (c["theorems_dropped"], c["specs_dropped"]) == (1, ["gone"])
    assert c["note"] == ("theorem texts identical; not re-run; 1 theorems of lean_measured_aaaaaaa.json no longer "
                         "stated, dropped")


def test_a_carried_store_passes_the_structural_checks_of_a_measured_one(ml):
    """`structure_problems` is what test_paper_numbers runs on every committed store; it also catches a carried
    store edited to claim a re-run or holding a theorem no spec uses."""
    old = _measured(ml)
    new, _ = _carry(ml, old)
    assert ml.structure_problems(old, "lean_measured_aaaaaaa.json") == []
    assert ml.structure_problems(new, "lean_measured_bbbbbbb.json") == []
    assert ml.structure_problems(new, "lean_measured_aaaaaaa.json") != []
    assert json.loads(json.dumps(new)) == new                      # what is written is what was built
    for edit in (lambda s: s["carried"].update(theorems_rerun=3), lambda s: s["theorems"].update(x=dict(name="t_x")),
                 lambda s: next(iter(s["theorems"].values())).update(host="elsewhere"),
                 lambda s: next(iter(s["theorems"].values())).update(exit=1)):
        bad = copy.deepcopy(new)
        edit(bad)
        assert ml.structure_problems(bad, "lean_measured_bbbbbbb.json") != []


def test_a_carried_store_is_named_after_its_key(ml):
    """`carry` names its file after the Lean key, not after a commit: the branch a store is carried on is rebased
    before it is merged, its commit ids do not exist afterwards, and the key (git tree ids, toolchain, Mathlib rev)
    is the same before and after. The digest depends on the key only: not on the commit the store records, not on
    the order of the key's entries; another tree gives another name. A measured store is named after its commit
    and may not take a key name; a carried store may keep a commit name (those already on main do). Carried again
    from a key-named store, the chain names that file."""
    old = _measured(ml)
    new, _ = _carry(ml, old)
    name = ml.carried_path(new["key"]).name
    assert name == f"lean_measured_key_{ml.key_digest(new['key'])}.json" and len(ml.key_digest(new["key"])) == 12
    assert ml.structure_problems(new, name) == [] and ml.structure_problems(new, "lean_measured_bbbbbbb.json") == []
    assert ml.structure_problems(new, ml.carried_path(old["key"]).name) != []         # another key's name
    assert ml.structure_problems(old, ml.carried_path(old["key"]).name) != []         # a measured store: by commit
    elsewhere, _ = _carry(ml, old, commit="d" * 40)                                    # the same code, another commit id
    assert elsewhere["commit"] != new["commit"] and ml.carried_path(elsewhere["key"]).name == name
    shuffled = {**new["key"], "trees": dict(reversed(list(new["key"]["trees"].items())))}
    assert ml.key_digest(dict(reversed(list(shuffled.items())))) == ml.key_digest(new["key"])
    assert ml.key_digest(_key("4" * 40)) != ml.key_digest(new["key"]) != ml.key_digest({**new["key"], "mathlib_rev": "e" * 40})
    second, problems = _carry(ml, new, key=_key("4" * 40), commit=NEWER_COMMIT, name=name)
    assert problems == [] and second["carried"]["from"] == second["carried"]["chain"][-1]["from"] == name
    assert second["carried"]["measured_store"] == "lean_measured_aaaaaaa.json"
    assert ml.structure_problems(second, ml.carried_path(second["key"]).name) == []


def test_a_carried_store_can_be_carried_again(ml):
    """The chain of carries is kept oldest first, the measured commit stays the run's, and the records are still
    the run's own."""
    old = _measured(ml)
    first, _ = _carry(ml, old)
    second, problems = _carry(ml, first, key=_key("4" * 40), commit=NEWER_COMMIT)
    assert problems == [] and second["theorems"] == old["theorems"] and second["measured"] == old["measured"]
    c = second["carried"]
    assert [(x["from"], x["to_commit"]) for x in c["chain"]] == [("lean_measured_aaaaaaa.json", NEW_COMMIT),
                                                                 ("lean_measured_bbbbbbb.json", NEWER_COMMIT)]
    assert c["chain"][0] == first["carried"]["chain"][0] and c["chain"][0]["from_key"] == old["key"]
    assert (c["from"], c["from_key"]) == ("lean_measured_bbbbbbb.json", first["key"])
    assert (c["measured_commit"], c["measured_store"], c["theorems_rerun"]) == (OLD_COMMIT, "lean_measured_aaaaaaa.json", 0)
    assert ml.structure_problems(second, "lean_measured_ccccccc.json") == []


def test_collect_and_ingest_do_not_write_into_a_carried_store(ml, tmp_path):
    new, _ = _carry(ml, _measured(ml))
    with pytest.raises(SystemExit, match="carried store"):
        ml._write(new, tmp_path / "lean_measured_bbbbbbb.json")
    assert not (tmp_path / "lean_measured_bbbbbbb.json").exists()


def test_the_command_writes_nothing_when_it_refuses(ml, tmp_path, monkeypatch, capsys):
    """`carry` end to end with the enumeration, key and registry of this test: a refusal prints the theorem and
    leaves no file; success writes the store and prints the label diff."""
    old_path, out = tmp_path / "lean_measured_aaaaaaa.json", tmp_path / "lean_measured_bbbbbbb.json"
    old_path.write_text(json.dumps(_measured(ml)))
    monkeypatch.setattr(ml, "lean_key", lambda *a: _key("3" * 40))
    monkeypatch.setattr(ml, "_git", lambda *a: NEW_COMMIT)
    monkeypatch.setattr(ml, "meaning_theorems", lambda: REGISTRY)
    monkeypatch.setattr(ml, "citation_theorems", lambda: {})
    monkeypatch.setattr(ml, "units", lambda: _units({"t_a": "decide"}))
    assert ml.carry(old_path, out) is False and not out.exists()
    printed = capsys.readouterr().out
    assert "NOT carried" in printed and "one: theorem t_a (" in printed and "nothing written" in printed
    monkeypatch.setattr(ml, "units", lambda: _units(label="exact, renamed"))
    assert ml.carry(old_path, out) is True
    printed = capsys.readouterr().out
    assert "2 x  ['REFUTED', 'exact'] -> ['REFUTED', 'exact, renamed']" in printed and "0 re-run" in printed
    assert "checks whose status or guarantee differs from lean_measured_aaaaaaa.json: 0" in printed
    written = json.loads(out.read_text())
    assert list(written)[:4] == ["commit", "file_commit", "carried", "measured"]
    assert ml.structure_problems(written, out.name) == []


def test_the_diff_tells_a_reworded_exact_label_from_any_other_change(ml):
    """The check rows a store records carry the checks' own label. Its earlier wording against the current one,
    same status and caveats, is marked as a rewording; a changed status or another label is not."""
    from physverify.schemes import checks
    was, now = checks.EXACT_BEFORE_3ba4846, checks.EXACT
    assert ml.only_exact_label_reworded(("VERIFIED", was), ("VERIFIED", now))
    assert ml.only_exact_label_reworded(("REFUTED", was + "; a caveat"), ("REFUTED", now + "; a caveat"))
    assert not ml.only_exact_label_reworded(("VERIFIED", was), ("REFUTED", now))
    assert not ml.only_exact_label_reworded(("VERIFIED", was + "; a caveat"), ("VERIFIED", now))
    assert not ml.only_exact_label_reworded(("VERIFIED", was), ("VERIFIED", "proven (Lean)"))
    assert not ml.only_exact_label_reworded(None, ("VERIFIED", now))
    old = _measured(ml)
    old["specs"]["one"]["checks"] = [{"check": "consistency", "status": "VERIFIED", "guarantee": was, "lean": "not stated"}]

    def with_check(label, status="VERIFIED"):
        units = _units()
        go = units[0][2]
        units[0] = ("one", "schemes", lambda: {**go(), "checks": [{"check": "consistency", "status": status,
                                                                  "guarantee": label, "lean": "not stated"}]})
        return units
    new, _ = _carry(ml, old, units=with_check(now))
    assert new["carried"]["claims_changed"] == [] and new["carried"]["checks_changed"] == [
        {"from": ["VERIFIED", was], "to": ["VERIFIED", now], "count": 1, "only_exact_label_reworded": True}]
    assert ml.claims_diff(old, new, "checks") == [("one", "consistency", ("VERIFIED", was), ("VERIFIED", now))]
    new, _ = _carry(ml, old, units=with_check(now, "REFUTED"))
    assert [c["only_exact_label_reworded"] for c in new["carried"]["checks_changed"]] == [False]


# ---------------------------------------------------------------- a verdict that differs from the old store

def _units_with(verdict: str = "REFUTED", label: str = "exact", claims=("conservative", "consistent")) -> list:
    """`_units()` with the second claim's verdict, its label and the list of claims of spec "one" as given."""
    def patched(go, first):
        def run():
            out = go()
            out["claims"][1].update(verdict=verdict, guarantee=label)
            if first:
                out["claims"] = [dict(c, claim=n) for c, n in zip(out["claims"], claims)] + \
                    [dict(claim=n, verdict="UNKNOWN", guarantee="") for n in claims[2:]]
            return out
        return run
    return [(uid, kind, patched(go, uid == "one")) for uid, kind, go in _units()]


def _command(ml, tmp_path, monkeypatch, units):
    old_path, out = tmp_path / "lean_measured_aaaaaaa.json", tmp_path / "lean_measured_bbbbbbb.json"
    old_path.write_text(json.dumps(_measured(ml)))
    monkeypatch.setattr(ml, "lean_key", lambda *a: _key("3" * 40))
    monkeypatch.setattr(ml, "_git", lambda *a: NEW_COMMIT)
    monkeypatch.setattr(ml, "meaning_theorems", lambda: REGISTRY)
    monkeypatch.setattr(ml, "citation_theorems", lambda: {})
    monkeypatch.setattr(ml, "units", lambda: units)
    return old_path, out


def test_a_verdict_that_differs_refuses_and_is_listed(ml, tmp_path, monkeypatch, capsys):
    """Same theorem files, but HEAD decides one claim of each spec otherwise (REFUTED -> UNKNOWN): nothing is
    written, the command says so and names every claim. The store itself can still be built (carry_store), which
    is what --accept-verdict-changes writes."""
    old_path, out = _command(ml, tmp_path, monkeypatch, _units_with(verdict="UNKNOWN", label=""))
    assert ml.carry(old_path, out) is False and not out.exists()
    printed = capsys.readouterr().out
    assert "NOT carried: 2 verdicts or lists of claims differ from lean_measured_aaaaaaa.json" in printed
    assert "nothing written" in printed and "--accept-verdict-changes" in printed and "real run" not in printed
    for uid in ("one", "two"):
        assert f"VERDICT OR LIST OF CLAIMS DIFFERS  {uid}  consistent: ('REFUTED', 'exact') -> ('UNKNOWN', '')" in printed


def test_accepted_verdict_changes_are_carried_and_recorded(ml, tmp_path, monkeypatch, capsys):
    old_path, out = _command(ml, tmp_path, monkeypatch, _units_with(verdict="UNKNOWN", label=""))
    assert ml.carry(old_path, out, accept_verdict_changes=True) is True
    printed = capsys.readouterr().out
    assert "VERDICT OR LIST OF CLAIMS DIFFERS  one  consistent" in printed and "NOT carried" not in printed
    assert "2 verdict differences accepted (--accept-verdict-changes)" in printed
    written = json.loads(out.read_text())
    assert written["carried"]["claims_changed"] == [{"from": ["REFUTED", "exact"], "to": ["UNKNOWN", ""], "count": 2,
                                                     "only_exact_label_reworded": False}]
    assert [c["verdict"] for c in written["specs"]["one"]["claims"]] == ["VERIFIED", "UNKNOWN"]
    assert ml.structure_problems(written, out.name) == []


def test_a_label_only_difference_is_carried_without_the_flag(ml, tmp_path, monkeypatch, capsys):
    """The guarantee of a claim differs (a reworded label), every verdict and list of claims is the same: carried,
    recorded, no flag needed."""
    old_path, out = _command(ml, tmp_path, monkeypatch, _units_with(label="exact, renamed"))
    assert ml.carry(old_path, out) is True
    printed = capsys.readouterr().out
    assert "DIFFERS" not in printed and "accepted" not in printed and "0 re-run" in printed
    written = json.loads(out.read_text())
    assert written["carried"]["claims_changed"] == [{"from": ["REFUTED", "exact"], "to": ["REFUTED", "exact, renamed"],
                                                     "count": 2, "only_exact_label_reworded": False}]
    assert ml.verdict_changes(_measured(ml), written) == []


@pytest.mark.parametrize("claims,listed", [
    (("conservative", "consistent", "tvd_under_cfl"), "one  tvd_under_cfl: None -> ('UNKNOWN', '')"),    # a claim more
    (("conservative", "monotone_under_cfl"),                                                              # another claim
     "one  consistent -> monotone_under_cfl: ('REFUTED', 'exact') -> ('REFUTED', 'exact')")])
def test_a_list_of_claims_that_differs_refuses(ml, tmp_path, monkeypatch, capsys, claims, listed):
    old_path, out = _command(ml, tmp_path, monkeypatch, _units_with(claims=claims))
    assert ml.carry(old_path, out) is False and not out.exists()
    printed = capsys.readouterr().out
    assert "NOT carried: 1 verdicts or lists of claims differ" in printed
    assert "VERDICT OR LIST OF CLAIMS DIFFERS  " + listed in printed


def test_verdict_changes_reads_claims_and_check_rows_and_whole_specs(ml):
    old = _measured(ml)
    assert ml.verdict_changes(old, copy.deepcopy(old)) == []
    new = copy.deepcopy(old)
    new["specs"]["one"]["claims"][0]["guarantee"] = "another label"            # the label alone: no change
    assert ml.verdict_changes(old, new) == []
    new["specs"]["one"]["checks"] = [{"check": "consistency", "status": "VERIFIED", "guarantee": "exact"}]
    assert ml.verdict_changes(old, new) == [("checks", "one", "consistency", None, ("VERIFIED", "exact"))]
    both = copy.deepcopy(new)
    both["specs"]["one"]["checks"][0]["status"] = "UNKNOWN"
    assert ml.verdict_changes(new, both) == [("checks", "one", "consistency", ("VERIFIED", "exact"), ("UNKNOWN", "exact"))]
    gone = copy.deepcopy(old)
    del gone["specs"]["two"]                                                   # a spec with claims on one side only
    assert ml.verdict_changes(old, gone) == [("claims", "two", "conservative", ("VERIFIED", "proven (Lean)"), None),
                                             ("claims", "two", "consistent", ("REFUTED", "exact"), None)]


TWIN = "08305841ea2e31842c412c649cd900aa1cd46edc"


def test_the_measured_run_has_a_twin_on_main(ml):
    """The run stored in lean_measured_991f974.json was made at 991f974, a work-branch commit that was rebased
    at merge and is in no public ref. Commit 0830584 on main has the key the store records (the tree id of
    every key path, the toolchain, the Mathlib rev), and is where that key begins. Skipped where the history
    does not reach 0830584 (a shallow checkout)."""
    store = json.loads((PAPER / "lean_measured_991f974.json").read_text())
    assert store["commit"].startswith("991f974") and "carried" not in store
    assert tuple(store["key"]["trees"]) == ml.KEY_PATHS
    assert_on_history(TWIN)                        # skips only in a shallow clone
    assert_on_history(TWIN + "^")
    assert ml.lean_key(TWIN) == store["key"]
    assert ml.lean_key(TWIN + "^") != store["key"]
    assert ml.commit_with_key(store["key"], TWIN) == TWIN
