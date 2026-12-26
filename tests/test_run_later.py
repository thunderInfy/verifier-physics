"""The scorer of the later readings (benchmark/run_later.py): the lookup in a rule file (a synthetic one, made
here), its refusals on synthetic git histories, one end-to-end run at the real pin on a synthetic set made of a few
items of outside set 3 (already scored) with synthetic readings and specs, the results page as the rendering of
the verdict files, and the two pin files. No item of outside set 4 is opened here (one sha256 of its items file is
compared, and source ids are read from the table of its freeze record), and no reading of either later reading
exists or is made."""

import copy
import hashlib
import importlib.util
import itertools
import json
import re
import subprocess
from pathlib import Path

import pytest

from conftest import assert_on_history
from conftest import scheme_rows

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load("run_later_under_test", BENCH / "run_later.py")
PIN = "dbcf669ff824acfeb90a216455cb9177e3748dd7"
# the checker of the pin of v4 since its amendment of 2026-12-01 (section 11): the commit of main with the store of the
# real Lean run of the class kinds (key 0770f12f172c). The synthetic sets below keep the checker of the re-read of v3
V4_CHECKER = "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b"
SET = "benchmark/setx"
RULE = f"{SET}/carry_rule.json"
KEYS = f"{SET}/spec_keys.json"
REAL_KEYS = BENCH / "later_readings" / "spec_keys.json"
K = REAL_K = json.loads(REAL_KEYS.read_text())
# set-3 items (scored long ago): ids and expected values only; the synthetic readings below do not read them
IDS = ["ranocha_etal_2020_rrk_entropy:03", "ranocha_etal_2020_rrk_entropy:04", "ranocha_etal_2020_rrk_entropy:13",
       "osher_chakravarthy_1983_entropy:01", "yee_1989_tvd_tm:01", "yee_1989_tvd_tm:02",
       "jiang_shu_1993_dg_cell_entropy:02", "osher_chakravarthy_1983_entropy:06"]
A, B, C, D, E, F, G, H = IDS
V, R = "VERIFIED", "REFUTED"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def _pin_commit():
    """The pin commit is on main's history: skips only in a shallow clone, fails in a full one without it."""
    assert_on_history(PIN)


needs_pin = pytest.mark.usefixtures("_pin_commit")


# ---------------------------------------------------------------- a synthetic rule file

CLASSES = {"scheme": {"universal": "universal", "existential": "existential", "single": "fixed"},
           "cfl": {"universal_range": "universal", "unconditional": "universal", "existential_bound": "existential_bound",
                   "some_value": "existential", "fixed": "fixed", "not_applicable": "not_applicable",
                   "unstated": "neither"},
           "params": {"universal": "universal", "listed": "universal", "existential": "existential",
                      "none": "not_applicable"},
           "data": {"universal": "universal", "restricted": "universal", "specific": "fixed",
                    "not_applicable": "not_applicable"}}
RELATIONS, SPEC_CFL = ("same", "narrowed", "widened", "incomparable"), ("range", "value")     # the rule file's, not the runner's
GOOD = {"universal": {"narrowed": R, "widened": V}, "existential": {"narrowed": V, "widened": R},
        "existential_bound": {"narrowed": V, "widened": V}}


def _passes(cls: str, relation: str, verdict: str):
    """The synthetic rule (made for these tests; it is not the protocol's): None marks an input error."""
    if cls == "fixed":
        return True if relation == "same" else None
    if cls == "not_applicable":                                  # nothing in the slot: `incomparable` is no error
        return True if relation == "same" else False if relation == "incomparable" else None
    if cls == "neither" or relation == "incomparable":
        return False
    return relation == "same" or GOOD[cls][relation] == verdict


def rule() -> dict:
    rows = []
    for pol, slot in itertools.product(("positive", "negative"), L.SLOTS):
        for cls, rel, v in itertools.product(sorted(set(CLASSES[slot].values())), RELATIONS, (V, R)):
            for cfl in (SPEC_CFL if slot == "cfl" else ("any",)):
                p = _passes(cls, rel, v)
                rows.append({"polarity": pol, "slot": slot, "class": cls, "relation": rel, "spec_cfl": cfl, "verdict": v,
                             "passes": p, "why": f"synthetic: {cls} {rel} {v}", **({"error": True} if p is None else {})})
    return {"classes": copy.deepcopy(CLASSES), "rows": rows, "decisive": [V, R], "exchange": {V: R, R: V},
            "relations": {x: "synthetic" for x in RELATIONS}, "spec_cfl": [*SPEC_CFL, "any"],
            "carries_nothing": ["UNKNOWN", "NOT_REFUTED", "REFUTED_EMPIRICALLY", "SPEC_ERROR", "NOT_STATABLE",
                                "SUSPICIOUS", "INCONSISTENT", "NOT_APPLICABLE"],
            "order": {"before_flip": ["data"], "after_flip": ["scheme", "cfl", "params"]},
            "direction": {"scored": ["sufficient", "none"], "unscored": ["necessary", "equivalent"]},
            "sensitivity": [{"slot": "cfl", "value": "unstated", "class": "existential_bound", "label": "synthetic"}]}


def rel(text: str = "", spec_cfl: str = "range", **slots) -> dict:
    """What a spec writer records for one field: `same` in every slot unless given."""
    return {**{s: "same" for s in L.SLOTS}, **slots, "spec_cfl": spec_cfl,
            "text": text or ("differs in " + ", ".join(slots) if slots else "the spec states the claim")}


def q(scheme="universal", cfl="universal_range", params="none", data="universal", polarity="positive") -> dict:
    """The part of a claim the lookup reads."""
    return {"quantifier": {"scheme": scheme, "cfl": cfl, "params": params, "data": data}, "polarity": polarity,
            "hypotheses": [], "direction": "sufficient"}


# ---------------------------------------------------------------- the lookup

def test_the_synthetic_rule_file_is_usable_and_every_key_is_found():
    r = rule()
    assert L.rule_errors(r) == []
    n = 0
    every = list(itertools.product(*(L.schema.QUANTIFIER[s] for s in L.SLOTS)))
    cfl_only = [("universal", x, "none", "universal") for x in L.schema.QUANTIFIER["cfl"]]
    for values, cfl, sens in [(x, "range", False) for x in every] + [(x, "value", s) for x in cfl_only for s in (False, True)]:
        for pol, v, relation in itertools.product(("positive", "negative"), (V, R), RELATIONS):
            c = q(*values, polarity=pol)
            try:
                got, used = L.carry(r, c, rel(spec_cfl=cfl, **{s: relation for s in L.SLOTS}), v, sens)
            except L.RuleError as ex:               # the only refusal of a complete file: a marked input error
                assert "input error" in str(ex) and relation != "same"
                assert "fixed" in str(ex) or "not_applicable" in str(ex)
                continue
            n += 1
            assert set(used) == set(L.SLOTS) and got in (V, R, L.NOT_PASSED)
            assert (got != L.NOT_PASSED) == all(u["passes"] for u in used.values())
    assert n > 1000


def test_the_runner_accepts_the_rule_file_on_main_and_every_key_it_lists_has_one_row():
    """The file as it is (not its recorded hash): no error, and the lookup of every (polarity, slot, class,
    relation, spec_cfl, decisive verdict) the file lists finds exactly one row, usable or marked as an input
    error. One slot at a time, by `carry` with an `order` of that slot alone."""
    real = json.loads((BENCH / "later_readings" / "carry_rule.json").read_text())
    assert L.rule_errors(real) == []
    n, hit = {"row": 0, "input error": 0}, set()
    for slot in L.SLOTS:
        one = {**real, "order": {"before_flip": [slot], "after_flip": []}}
        value = {c: v for v, c in real["classes"][slot].items()}                  # one value of each class
        cfls = [x for x in real["spec_cfl"] if x != "any"] if slot == "cfl" else ["any"]
        for pol, cls, relation, cfl, v in itertools.product(("positive", "negative"), value, real["relations"], cfls,
                                                            real["decisive"]):
            c = q(polarity=pol)
            c["quantifier"][slot] = value[cls]
            try:
                _, used = L.carry(one, c, rel(spec_cfl=cfl, **{slot: relation}), v)
                assert (used[slot]["class"], used[slot]["verdict"], used[slot]["spec_cfl"]) == (cls, v, cfl)
                n["row"] += 1
            except L.RuleError as ex:
                assert str(ex).startswith("input error at "), ex
                n["input error"] += 1
            hit.add((pol, slot, cls, relation, cfl, v))
    assert hit == {tuple(r[k] for k in ("polarity", "slot", "class", "relation", "spec_cfl", "verdict")) for r in real["rows"]}
    assert n == {"row": 320, "input error": 208} and len(real["rows"]) == 528


def test_a_missing_row_and_a_double_row_refuse_with_the_key():
    r = rule()
    key = dict(polarity="positive", slot="params", relation="same", verdict=V)
    hit = [x for x in r["rows"] if all(x[k] == key[k] for k in key) and x["class"] == "not_applicable"]
    assert len(hit) == 1
    r["rows"].remove(hit[0])
    with pytest.raises(L.RuleError, match=r'0 rows of the rule file match .*"slot": "params".*"class": "not_applicable"'):
        L.carry(r, q(), rel(), V)
    assert L.carry(r, q(), rel(), R)[0] == R                     # the other verdict's row is still there
    r["rows"] += [hit[0], dict(hit[0], why="again")]
    with pytest.raises(L.RuleError, match="2 rows of the rule file match"):
        L.carry(r, q(), rel(), V)


def test_spec_cfl_selects_the_row_of_the_cfl_slot_and_any_matches_both():
    r = rule()
    for x in r["rows"]:
        if (x["slot"], x["class"], x["relation"], x["spec_cfl"]) == ("cfl", "universal", "narrowed", "value"):
            x["passes"] = False                                  # at one value, nothing passes (synthetic)
    assert L.carry(r, q(), rel(cfl="narrowed", spec_cfl="range"), R)[0] == R
    got, used = L.carry(r, q(), rel(cfl="narrowed", spec_cfl="value"), R)
    assert got == L.NOT_PASSED and used["cfl"]["spec_cfl"] == "value" and used["scheme"]["spec_cfl"] == "any"
    # a cfl row with spec_cfl `any` beside the two: three candidates, two match, the lookup refuses
    r["rows"].append({"polarity": "positive", "slot": "cfl", "class": "universal", "relation": "narrowed",
                      "spec_cfl": "any", "verdict": R, "passes": True, "why": "double"})
    with pytest.raises(L.RuleError, match="2 rows"):
        L.carry(r, q(), rel(cfl="narrowed"), R)


def test_under_negative_polarity_the_slots_are_looked_up_in_the_order_the_file_gives():
    r = rule()
    # the property is VERIFIED on a part of the data; the claim denies the property
    c, relations = q(polarity="negative"), rel(data="narrowed")
    got, used = L.carry(r, c, relations, V)
    assert used["data"]["verdict"] == V                          # before the flip: the checker's verdict
    assert not used["data"]["passes"] and got == L.NOT_PASSED    # a part verified does not carry over all data
    assert {used[s]["verdict"] for s in ("scheme", "cfl", "params")} == {R}        # after it: the exchanged one
    # the same input with `data` moved after the flip: the row asked for is another one, and it passes
    r["order"] = {"before_flip": [], "after_flip": ["data", "scheme", "cfl", "params"]}
    got, used = L.carry(r, c, relations, V)
    assert used["data"]["verdict"] == R and got == R
    # positive polarity: nothing is exchanged at either stage
    got, used = L.carry(rule(), q(), rel(), R)
    assert got == R and {u["verdict"] for u in used.values()} == {R}
    assert L.carry(rule(), q(polarity="negative"), rel(), V)[0] == R and L.carry(rule(), q(polarity="negative"), rel(), R)[0] == V


def test_a_relation_other_than_same_on_a_fixed_slot_is_an_input_error_with_the_item_id():
    r = rule()
    with pytest.raises(L.RuleError, match="input error at .*synthetic: fixed narrowed VERIFIED"):
        L.carry(r, q(scheme="single"), rel(scheme="narrowed"), V)
    reads = {"items": [{"id": "x:01", "claims": [q(scheme="single")]}]}
    entry_ = {"id": "x:01", "claim": 0, "kind": "k", "spec": "s", "cfl_with_hypotheses": "universal_range",
              "relations": {"alone": rel(), "with_hypotheses": rel(scheme="narrowed")}}
    errs = L.rule_input_errors(r, {"entries": [entry_]}, reads)
    assert len(errs) == 2 and all(e.startswith("x:01 claim 0, field with_hypotheses: input error at") for e in errs)
    entry_["relations"]["with_hypotheses"] = rel()
    assert L.rule_input_errors(r, {"entries": [entry_]}, reads) == []


def test_a_spec_for_a_claim_of_a_direction_the_file_does_not_score_is_an_input_error():
    r = rule()
    reads = {"items": [{"id": "x:02", "claims": [dict(q(), direction="necessary"), q()]}]}
    relations = {"alone": rel(), "with_hypotheses": rel()}
    entries = [{"id": "x:02", "claim": i, "kind": "k", "spec": "s", "relations": relations,
                "cfl_with_hypotheses": "universal_range"} for i in (0, 1)]
    assert L.rule_input_errors(r, {"entries": entries}, reads) == [
        "x:02 claim 0: a spec for a claim of direction `necessary`, which the rule file does not score"]
    r["direction"]["scored"] = ["none"]                          # read from the file, not written in the runner
    assert len(L.rule_input_errors(r, {"entries": entries}, reads)) == 2


def test_the_sensitivity_run_is_the_same_lookup_with_the_one_class_the_file_overrides():
    r = rule()
    c, relations = q(scheme="single", cfl="unstated"), rel(cfl="narrowed")
    got, used = L.carry(r, c, relations, V)
    assert got == L.NOT_PASSED and used["cfl"]["class"] == "neither"
    got, used = L.carry(r, c, relations, V, sensitivity=True)
    assert got == V and used["cfl"]["class"] == "existential_bound"
    assert L.carry(r, q(scheme="single"), relations, V, sensitivity=True) == L.carry(r, q(scheme="single"), relations, V)
    r["sensitivity"] = []
    assert L.carry(r, c, relations, V, sensitivity=True)[0] == L.NOT_PASSED


def test_a_word_of_carries_nothing_is_never_looked_up_and_never_a_match_or_a_wrong():
    r = rule()
    r["rows"] = []                                               # any lookup would refuse
    for word in ("REFUTED_EMPIRICALLY", "NOT_REFUTED", "UNKNOWN", "SPEC_ERROR"):
        for pol in ("positive", "negative"):
            assert L.carry(r, q(polarity=pol), rel(), word) == (word, {})        # as it is, unflipped
    for word in ("REFUTED_EMPIRICALLY", "NOT_REFUTED", "UNKNOWN"):
        assert L.field_verdict([word], 1) == L.UNDECIDED
        assert [L.score(e, word) for e in ("TRUE", "FALSE", "UNSURE")] == ["GAP", "GAP", "UNSCORED"]
        assert L.score("TRUE", L.field_verdict([word, V], 2)) == "GAP"


def test_a_decisive_word_is_looked_up_and_a_word_in_neither_list_refuses():
    r = rule()
    assert L.carry(r, q(), rel(), V)[0] == V and len(L.carry(r, q(), rel(), V)[1]) == 4
    with pytest.raises(L.RuleError, match="the verdict word 'PROBABLY' is in neither `decisive` nor `carries_nothing`"):
        L.carry(r, q(), rel(), "PROBABLY")
    r["carries_nothing"].remove("NOT_REFUTED")
    with pytest.raises(L.RuleError, match="'NOT_REFUTED' is in neither"):
        L.carry(r, q(), rel(), "NOT_REFUTED")


def test_a_second_version_of_the_file_with_a_new_class_and_a_new_spec_cfl_value_needs_no_change_of_the_runner():
    r = rule()
    r["classes"]["cfl"]["not_applicable"] = "brand_new"                       # a class this file did not have
    r["spec_cfl"] = [*r["spec_cfl"], "some_bound"]
    for pol, v in itertools.product(("positive", "negative"), (V, R)):
        r["rows"] += [{"polarity": pol, "slot": "cfl", "class": "brand_new", "relation": "same", "spec_cfl": "any",
                       "verdict": v, "passes": True, "why": "synthetic: no CFL number in the claim"},
                      {"polarity": pol, "slot": "cfl", "class": "existential_bound", "relation": "same",
                       "spec_cfl": "some_bound", "verdict": v, "passes": v == V, "why": "synthetic"}]
    assert L.rule_errors(r) == []
    got, used = L.carry(r, q(scheme="single", cfl="not_applicable"), rel(spec_cfl="some_bound"), R)
    assert got == R and (used["cfl"]["class"], used["cfl"]["spec_cfl"]) == ("brand_new", "some_bound")
    c = q(scheme="single", cfl="existential_bound")
    assert L.carry(r, c, rel(spec_cfl="some_bound"), V)[0] == V and L.carry(r, c, rel(spec_cfl="some_bound"), R)[0] == L.NOT_PASSED
    # a name a spec record uses that the file does not list is refused by name; so is a listed one without a row
    reads = {"items": [{"id": "x:04", "claims": [c]}]}
    e = {"id": "x:04", "claim": 0, "kind": "k", "spec": "s", "cfl_with_hypotheses": "existential_bound",
         "relations": {"alone": rel(spec_cfl="some_bound"), "with_hypotheses": rel(spec_cfl="a_window", params="shifted")}}
    assert L.rule_input_errors(r, {"entries": [e]}, reads) == [
        "x:04 claim 0, field with_hypotheses: relations 'shifted' is not in `relations` of the rule file",
        "x:04 claim 0, field with_hypotheses: spec_cfl 'a_window' is not in `spec_cfl` of the rule file"]
    e["relations"]["with_hypotheses"] = rel(spec_cfl="some_bound", cfl="narrowed")
    assert ["0 rows" in x for x in L.rule_input_errors(r, {"entries": [e]}, reads)] == [True, True]


def test_the_exchange_under_negative_polarity_is_the_files_and_is_applied_once():
    r = rule()
    assert [L.flip(r, w) for w in (V, R, "NOT_REFUTED", "REFUTED_EMPIRICALLY")] == [R, V, "NOT_REFUTED", "REFUTED_EMPIRICALLY"]
    assert L.carry(r, q(polarity="negative"), rel(), V)[0] == R                # once: not back to VERIFIED
    r["exchange"] = {V: V, R: R}                                               # another file, another exchange
    assert L.carry(r, q(polarity="negative"), rel(), V)[0] == V
    for bad in ({V: R}, {V: R, R: "NOT_REFUTED"}, {V: R, R: V, "NOT_REFUTED": "UNKNOWN"}, [V, R]):
        assert "`exchange` must give" in "\n".join(L.rule_errors({**rule(), "exchange": bad}))
    assert "negate =" not in (BENCH / "run_later.py").read_text()               # no exchange map in the runner


def test_layer_bs_negated_and_the_polarity_of_the_reading_are_one_fact(monkeypatch):
    reads, sha_ = readings(), "0" * 64
    b = {"reader": "r1", "readings_sha256": sha_, "specs": {}, "entries": []}
    assert not any("disagree" in e for e in L.bundle_errors(b, reads, "r1", sha_))
    real = L.layer_b.lookup
    monkeypatch.setattr(L.layer_b, "lookup", lambda c: {**real(c), "negated": False} if "negated" in real(c) else real(c))
    assert [e for e in L.bundle_errors(b, reads, "r1", sha_) if "disagree" in e] == [
        f"{C} claim 0: layer B's `negated` and the reading's polarity `negative` disagree"]


@pytest.mark.parametrize("change, message", [
    (lambda r: r.pop("exchange"), "must be an object with the keys"),
    (lambda r: r.pop("relations"), "must be an object with the keys"),
    (lambda r: r.update(spec_cfl=[]), "`spec_cfl` must list its names"),
    (lambda r: r.pop("decisive"), "must be an object with the keys"),
    (lambda r: r.pop("carries_nothing"), "must be an object with the keys"),
    (lambda r: r["carries_nothing"].append(R), "`decisive` and `carries_nothing` overlap: .'REFUTED'."),
    (lambda r: r.update(decisive=[V, "REFUTED_EMPIRICALLY"]), "`decisive` must list the two verdicts"),
    (lambda r: r["carries_nothing"].remove("SPEC_ERROR"), "the two words the runner itself gives"),
    (lambda r: r["classes"]["cfl"].pop("unstated"), "`classes` gives no class to cfl: .'unstated'."),
    (lambda r: r["order"]["after_flip"].remove("cfl"), "`order` must put each of"),
    (lambda r: r["order"]["before_flip"].append("cfl"), "`order` must put each of"),
    (lambda r: r["rows"][0].pop("why"), "`rows` must be a list of objects with the keys"),
    (lambda r: r.update(direction={}), "`direction` must give the list `scored`"),
    (lambda r: r.update(sensitivity=[{"slot": "cfl", "value": "nothing", "class": "x"}]), "`sensitivity` must be a list"),
])
def test_a_rule_file_that_cannot_be_used(change, message):
    r = rule()
    change(r)
    assert re.search(message, "\n".join(L.rule_errors(r)))


def test_the_verdict_of_a_field_is_the_conjunction_over_all_claims_of_the_item():
    f = L.field_verdict
    assert f([V, V], 2) == V and f([V], 2) == L.UNDECIDED       # a claim that was not run blocks VERIFIED
    assert f([R], 2) == R and f([V, R, L.NOT_PASSED], 3) == R    # one refuted claim refutes
    assert f([V, L.NOT_PASSED], 2) == L.UNDECIDED and f([V, "SPEC_ERROR"], 2) == "SPEC_ERROR"
    assert f([V, L.LOOKUP_ERROR], 2) == L.LOOKUP_ERROR
    assert [L.score(e, v) for e, v in (("TRUE", V), ("FALSE", V), ("TRUE", R), ("FALSE", R), ("UNSURE", R),
                                       ("TRUE", None), ("TRUE", L.NOT_PASSED), ("FALSE", "SPEC_ERROR"))] == [
        "MATCH", "WRONG", "WRONG", "MATCH", "UNSCORED", "GAP", "GAP", "SPEC_ERROR"]
    assert "NOT_RULED" not in L.SCORES and not hasattr(L, "UNRULED") and not hasattr(L, "NOT_RULED")


def _entry(alone=None, with_hypotheses=None, cfl="universal_range") -> dict:
    """The part of a bundle entry the lookup reads."""
    return {"relations": {"alone": alone or rel(), "with_hypotheses": with_hypotheses or rel()}, "cfl_with_hypotheses": cfl}


def test_what_a_run_keeps_of_a_claim_and_what_a_failed_lookup_does():
    r, e = rule(), _entry(alone=rel(cfl="narrowed"), cfl="unstated")
    c = q(scheme="single", cfl="unstated")
    got = L.as_printed(r, c, e, V, "x:03 claim 0")
    assert set(got) == {"printed", "sensitivity", "rows"}
    assert got["printed"] == {"alone": L.NOT_PASSED, "with_hypotheses": L.NOT_PASSED}        # cfl `unstated`: neither
    assert got["sensitivity"] == {"alone": V, "with_hypotheses": V}
    # a sensitivity lookup that hits an input-error row is recorded, and does not stop the run
    r["sensitivity"][0]["class"] = "fixed"
    got = L.as_printed(r, c, e, V, "x:03 claim 0")
    assert (got["printed"]["alone"], got["sensitivity"]["alone"]) == (L.NOT_PASSED, L.LOOKUP_ERROR)
    assert "input error" in got["rows"]["sensitivity"]["alone"]["error"]
    assert L.score("TRUE", L.field_verdict([L.LOOKUP_ERROR], 1)) == "LOOKUP_ERROR"
    # the same failure in the lookup that gives the endpoint stops the run, with the item id
    with pytest.raises(L.Stop, match="x:03 claim 0, field alone: input error at"):
        L.as_printed(rule(), q(scheme="single"), _entry(alone=rel(scheme="widened")), V, "x:03 claim 0")
    with pytest.raises(L.Stop, match="x:03 claim 0, field alone: the verdict word 'PROBABLY' is in neither"):
        L.as_printed(rule(), q(), e, "PROBABLY", "x:03 claim 0")


def test_the_field_with_hypotheses_is_looked_up_with_the_cfl_value_of_the_spec_writer():
    """`alone`: the reader's four values, whatever the claim's tags. `with_hypotheses`: the reader's scheme,
    params and data values and the writer's cfl value."""
    r = rule()
    plain, ctx = q(cfl="unstated"), dict(q(cfl="unstated"), hypotheses=["context_hypotheses", "unstated:cfl"])
    for c in (plain, ctx):
        got = L.as_printed(r, c, _entry(cfl="universal_range"), V, "x")
        assert got["printed"] == {"alone": L.NOT_PASSED, "with_hypotheses": V}
        rows = got["rows"]["printed"]
        assert (rows["alone"]["cfl"]["class"], rows["with_hypotheses"]["cfl"]["class"]) == ("neither", "universal")
        assert all(rows["alone"][s_] == rows["with_hypotheses"][s_] for s_ in ("scheme", "params", "data"))
    assert L.read_for("alone", ctx, _entry()) is ctx
    assert L.read_for("with_hypotheses", ctx, _entry(cfl="fixed"))["quantifier"] == {**ctx["quantifier"], "cfl": "fixed"}
    assert ctx["quantifier"]["cfl"] == "unstated"                              # the reading is not changed
    # the other way round: the hypotheses add nothing the writer could read a bound from
    got = L.as_printed(r, q(), _entry(cfl="unstated"), V, "x")
    assert got["printed"] == {"alone": V, "with_hypotheses": L.NOT_PASSED}
    # the lookup before any checker runs uses the same value: an input error of the field is found there
    reads = {"items": [{"id": "x:05", "claim": 0, "claims": [q()]}]}
    e = {"id": "x:05", "claim": 0, "kind": "k", "spec": "s", **_entry(with_hypotheses=rel(cfl="narrowed"), cfl="fixed")}
    assert all(m.startswith("x:05 claim 0, field with_hypotheses: input error at") for m in L.rule_input_errors(r, {"entries": [e]}, reads))
    assert len(L.rule_input_errors(r, {"entries": [e]}, reads)) == 2
    assert L.rule_input_errors(r, {"entries": [{**e, "cfl_with_hypotheses": "universal_range"}]}, reads) == []


def test_the_runners_word_for_a_verdict_that_does_not_pass_is_its_own_and_no_file_lists_it():
    assert L.NOT_PASSED == "NOT_PASSED" and L.NOT_PASSED not in L.RUNNER_WORDS
    real = json.loads((BENCH / "later_readings" / "carry_rule.json").read_text())
    assert L.NOT_PASSED not in json.dumps(real)
    for change in (lambda r: r["carries_nothing"].append(L.NOT_PASSED), lambda r: r["rows"][0].update(verdict=L.NOT_PASSED)):
        r = rule()
        change(r)
        assert "the rule file must not list it" in "\n".join(L.rule_errors(r))
    # it decides nothing: a field with it is a gap
    assert L.field_verdict([L.NOT_PASSED], 1) == L.UNDECIDED and L.score("TRUE", L.UNDECIDED) == "GAP"
    with pytest.raises(L.RuleError, match="'NOT_PASSED' is in neither"):
        L.carry(rule(), q(), rel(), L.NOT_PASSED)


def test_the_runner_reads_every_class_from_the_file_and_tolerates_keys_it_does_not_know():
    r = {**rule(), "class_reasons": {"scheme": {}}, "about": "x", "something_new": [1]}
    assert L.rule_errors(r) == []
    assert not hasattr(L, "QUANT")
    text = (BENCH / "run_later.py").read_text()
    real = json.loads((BENCH / "later_readings" / "carry_rule.json").read_text())
    classes = {c for by in real["classes"].values() for c in by.values()}
    assert classes == {"universal", "existential", "existential_bound", "fixed", "not_applicable", "neither"}
    assert not [c for c in classes if f'"{c}"' in text]                       # no class is named in the runner


# ---------------------------------------------------------------- synthetic readings and specs

def claim(**over) -> dict:
    """A schema-valid layer-A claim: the upwind scheme is l2-stable under a printed CFL bound (layer-B row B19)."""
    c = {"scope": "instance", "class_family": "linear_scheme", "instance_name": "upwind",
         "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
         "property": "stability", "property_params": {"sense": "l2"},
         "quantifier": {"scheme": "single", "cfl": "universal_range", "params": "none", "data": "universal"},
         "polarity": "positive", "direction": "sufficient", "hypotheses": ["cfl_bound"], "alternative": [],
         "sub_checks": []}
    return {**c, **over}


CLASS = dict(scope="class", class_family="conservative_scheme", instance_name=None,
             class_params={"time": "explicit", "problem": "scalar_conservation_law", "dimension": 1, "points": 3},
             property="tvd", property_params={},
             quantifier={"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
             hypotheses=["cfl_bound", "premise:monotone"])
EXISTS = dict(scope="class", class_family="general_scheme", instance_name=None,
              class_params={"time": "unspecified", "problem": "scalar_conservation_law", "dimension": 1},
              property="tvd", property_params={}, direction="none", hypotheses=["unstated:cfl"],
              quantifier={"scheme": "existential", "cfl": "unstated", "params": "none", "data": "universal"})
# layer-B row B09: a kind of the reconstruction layer, which runs through reconstruction.check
WENO = dict(class_family="weno", instance_name="weno_js",
            class_params={"time": "unspecified", "problem": "scalar_conservation_law", "dimension": 1},
            property="order_of_accuracy",
            property_params={"order": 3, "bound": "at_least", "in": "space", "norm": "unspecified", "region": "smooth"},
            quantifier={"scheme": "single", "cfl": "not_applicable", "params": "none", "data": "restricted"},
            hypotheses=["smooth_solution"])
POLICY_SHA = sha((BENCH / "READING_POLICY.md").read_bytes())
POSITIVITY = dict(property="positivity", property_params={})


def readings(second: bool = False) -> dict:
    items = [{"id": A, "claims": [claim(**CLASS)]},
             {"id": B, "claims": [claim(), claim(**POSITIVITY)][:1 if second else 2]},
             {"id": C, "claims": [claim(polarity="negative")]},
             {"id": D, "claims": [claim(**CLASS)]},
             {"id": E, "reason": "not-checkable", "note": "synthetic"},
             {"id": F, "claims": [claim(**EXISTS), claim()]},
             {"id": G, "claims": [claim(), claim(**POSITIVITY)]},
             {"id": H, "claims": [claim(**WENO)]}]
    return {"policy_sha256": POLICY_SHA, "reader": "reader", "items": items}


WENO3 = json.loads((BENCH / "reconstruction" / "weno3-js-fd.json").read_text())
UPWIND = json.loads((BENCH / "outside" / "specs" / "upwind-advection.json").read_text())
ONLY_STABLE = {"von_neumann_cfl": ["0", "1"]}                  # a spec carries the keys of the kinds it is used for
SPECS = {"class": json.loads((BENCH / "outside_v3" / "specs" / "three-point-monotone-flux-class.json").read_text()),
         "upwind": {**UPWIND, "claims": ONLY_STABLE},
         # the same scheme with a positivity range no committed spec has: its Lean theorem is in no store
         "upwind-half": {**UPWIND, "claims": {"positive_cfl": ["0", "1/2"]}},
         "upwind-wide": {**UPWIND, "scheme": {"numerical_flux": "a*uL +"}, "claims": {"von_neumann_cfl": ["0", "2"]}},
         # parses, and has two validation errors: an empty range and a misspelt key. Never repaired here, never run
         "broken": {**UPWIND, "claims": {"von_neumann_cfl": ["1", "0"], "positiv_cfl": ["0", "1"]}},
         # passes validation and fails when it is run: a key the check needs is not there
         "fails-at-run": {**UPWIND, "scheme": {}, "claims": ONLY_STABLE},
         "weno3": {**WENO3, "claims": WENO3["claims"][:1]}}
WIDE_REPAIRED = {**UPWIND, "claims": {"von_neumann_cfl": ["0", "2"]}}
STABLE, POSITIVE, TVD_CLASS = "von_neumann_stable_under_cfl", "positive_under_cfl", "tvd_monotone_class"
ORDER = "reconstruction_order_p"


def entry(i, c, kind, spec=None, reason=None, alone=None, with_hypotheses=None, cfl="universal_range", notes=None) -> dict:
    if reason:
        return {"id": i, "claim": c, "kind": kind, "reason": reason}
    return {"id": i, "claim": c, "kind": kind, "spec": spec, "cfl_with_hypotheses": cfl,
            "relations": {"alone": alone or rel(), "with_hypotheses": with_hypotheses or alone or rel()},
            **({"notes": notes} if notes is not None else {})}


def bundle(root: Path, reader: str = "r1") -> dict:
    return {"reader": reader, "readings_sha256": sha((root / f"{SET}/readings_{reader}.json").read_bytes()),
            "entries": _entries(reader), "specs": copy.deepcopy(SPECS)}


def _entries(reader: str) -> list:
    entries = [entry(A, 0, TVD_CLASS, "class"),
               entry(B, 0, STABLE, "upwind", alone=rel(cfl="narrowed"), notes=["cfl_chosen_by_writer"]),
               # the writer fixed the speed a = 1, which the sentence does not print: nothing passes on params
               entry(B, 1, POSITIVE, "upwind-half", alone=rel(params="incomparable"),
                     notes=["param_chosen_by_writer", "cfl_chosen_by_writer"]),
               entry(C, 0, STABLE, "upwind-wide", alone=rel(cfl="widened")),
               # the writer finds no CFL bound in the sentence and the hypotheses read together: class `neither`
               entry(D, 0, TVD_CLASS, "class", cfl="unstated" if reader == "r1" else "universal_range"),
               entry(F, 1, STABLE, "fails-at-run"),
               entry(G, 0, STABLE, "broken"),
               entry(G, 1, POSITIVE, reason="no-formula-in-item"),
               entry(H, 0, ORDER, "weno3", cfl="not_applicable")]
    if reader == "r2":                                           # the second reader gave B one claim
        entries = [e for e in entries if (e["id"], e["claim"]) != (B, 1)]
    return entries


# ---------------------------------------------------------------- a synthetic repository

def sh(root: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args]
    return subprocess.run(cmd, cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def commit(root: Path, msg: str) -> None:
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "--no-verify", "-m", msg)


def put(root: Path, rel_: str, value) -> None:
    p = root / rel_
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value if isinstance(value, str) else json.dumps(value, indent=1) + "\n")


def pin_of(root: Path) -> dict:
    return json.loads((root / SET / "LATER_PIN.json").read_text())


READER_FILES = ["benchmark/READING_POLICY.md", "benchmark/reading_schema.py", f"{SET}/view.jsonl"]
ACCEPT = "benchmark/later_readings/accept.py"
HASHED = [*READER_FILES, f"{SET}/brief.md", "benchmark/reading_layer_b.py", "physverify/claimkinds.py", ACCEPT,
          f"{SET}/items.jsonl"]


def prereg(root: Path, rule_sha: str | None, keys_sha: str | None = None) -> str:
    """The protocol file of the synthetic set: the hash block, and follow-up lines that record the rule file and
    the key file."""
    block = "".join(f"- reader `{p}` `{sha((root / p).read_bytes())}`\n" for p in HASHED)
    follow = f"- a date. The rule is `{RULE}` (sha256\n  `{rule_sha}`), a table.\n" if rule_sha else "- nothing yet\n"
    follow += f"- a date. The keys are `{KEYS}` (sha256 `{keys_sha}`).\n" if keys_sha else ""
    return ("<!-- later-readings-hashes:begin -->\n" + block + "<!-- later-readings-hashes:end -->\n"
            "<!-- later-readings-followup:begin -->\n" + follow + "<!-- later-readings-followup:end -->\n")


def new_repo(root: Path, with_rule: bool = True, with_keys: bool = True, **pin_over) -> Path:
    """The files that exist before a reader: the policy, the validator, layer B, the acceptance script, the rule
    file, the items, the view, the brief, the hash list and the pin file, in one commit. Item D has a hypothesis
    in its view; the others have none."""
    root.mkdir()
    sh(root, "init", "-q", "-b", "main")
    for p in ("benchmark/READING_POLICY.md", "benchmark/reading_schema.py", "benchmark/reading_layer_b.py",
              "physverify/claimkinds.py", ACCEPT):
        put(root, p, (ROOT / p).read_text())
    its = {json.loads(r)["id"]: r for r in (BENCH / "outside_v3" / "items.jsonl").read_text().splitlines()}
    put(root, f"{SET}/items.jsonl", "".join(its[i] + "\n" for i in IDS))
    hyp = [{"hypothesis": "synthetic: a condition the sentence does not state", "location": ""}]
    put(root, f"{SET}/view.jsonl", "".join(json.dumps({"id": i, "sentence": "synthetic", "scheme": "",
                                                       "hypotheses": hyp if i == D else [], "location": ""}) + "\n"
                                           for i in IDS))
    put(root, f"{SET}/known_false.jsonl", "")
    put(root, f"{SET}/brief.md", "Read the items.\n")
    if with_rule:
        put(root, RULE, rule())
    if with_keys:
        put(root, KEYS, REAL_KEYS.read_text())
    put(root, "benchmark/PREREG.md", prereg(root, sha((root / RULE).read_bytes()) if with_rule else None,
                                            sha((root / KEYS).read_bytes()) if with_keys else None))
    real = L.load_pin(BENCH / "later_readings" / "REREAD_PIN.md")
    put(root, f"{SET}/LATER_PIN.json", {
        **{k: real[k] for k in ("checker_commit", "lean_toolchain", "mathlib_rev", "lean_store", "lean_store_key",
                                "lean_store_carried")},
        "set": "setx", "label": "a synthetic set", "items": f"{SET}/items.jsonl", "view": f"{SET}/view.jsonl",
        "known_false": f"{SET}/known_false.jsonl", "policy": "benchmark/READING_POLICY.md",
        "readers": {"r1": f"{SET}/readings_r1.json", "r2": f"{SET}/readings_r2.json"}, "primary": "r1",
        "reader_files": READER_FILES, "reader_brief": f"{SET}/brief.md",
        "frozen_files": ["benchmark/reading_layer_b.py", "physverify/claimkinds.py"], "accept": ACCEPT,
        "carry_rule": RULE, "spec_keys": KEYS, "hashes_in": "benchmark/PREREG.md", "void": f"{SET}/void",
        "specs": {"r1": f"{SET}/specs_r1.json", "r2": f"{SET}/specs_r2.json"},
        "specs_repaired": {"r1": f"{SET}/specs_r1_repaired.json", "r2": f"{SET}/specs_r2_repaired.json"},
        "validation": {"r1": f"{SET}/specs_r1_validation.json", "r2": f"{SET}/specs_r2_validation.json"},
        "verdicts": {"r1": f"{SET}/verdicts_r1.json", "r2": f"{SET}/verdicts_r2.json"},
        "results": f"{SET}/RESULTS.md", **pin_over})
    commit(root, "the set and its pin")
    return root


def deliver(root: Path, rel_: str, value, reader_session: bool = False, **over) -> None:
    """A sealed session's output with its manifest, in one commit. The manifest has the shape a sealed session
    commits: a team and no person, the hash of the brief beside that of the prompt, the log as a bare file name,
    and for a reader each file with where it came from (`main@<commit>:<path>`, the commit of the set here)."""
    put(root, rel_, value)
    m = {"output_sha256": sha((root / rel_).read_bytes()), "team": "t", "session_log": "session.jsonl", "model": "m",
         "effort": "e", "files": []}
    if reader_session:
        at = sh(root, "rev-list", "--max-parents=0", "HEAD")
        m["files"] = [{"from": f"main@{at}:{p}", "path": "/work/" + p, "sha256": sha((root / p).read_bytes())}
                      for p in READER_FILES]
        m["brief_sha256"] = sha((root / SET / "brief.md").read_bytes())
        m["prompt_sha256"] = sha(b"a prompt that wraps the brief")
    put(root, rel_ + ".clean.json", {**m, **over})
    commit(root, f"delivered {Path(rel_).name}")


def with_readings(root: Path, r1=None, r2=None, **repo) -> Path:
    new_repo(root, **repo)
    deliver(root, f"{SET}/readings_r1.json", r1 or readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", r2 or readings(second=True), reader_session=True)
    return root


def with_specs(root: Path, change=None, both: bool = True, **repo) -> Path:
    with_readings(root, **repo)
    b = bundle(root)
    if change:
        change(b)
    deliver(root, f"{SET}/specs_r1.json", b)
    if both:
        deliver(root, f"{SET}/specs_r2.json", bundle(root, "r2"))
    return root


def validation(root: Path, reader: str = "r1", **status) -> dict:
    return {"set": "setx", "reader": reader, "specs_sha256": sha((root / SET / f"specs_{reader}.json").read_bytes()),
            "specs": {**{n: L.OK for n in SPECS}, "upwind-wide": ["spec `upwind-wide`: x"],
                      "broken": ["spec `broken`: y"], **status}}


def validated(root: Path) -> Path:
    for r in ("r1", "r2"):
        put(root, f"{SET}/specs_{r}_validation.json", validation(root, r))
    commit(root, "validation")
    return root


def repair(root: Path, specs: dict) -> dict:
    return {"reader": "r1", "repairs_sha256": sha((root / SET / "specs_r1.json").read_bytes()),
            "validation_sha256": sha((root / SET / "specs_r1_validation.json").read_bytes()), "specs": specs}


def check(root: Path, stage: str = "check", reader=None) -> dict:
    return L.checks(root, root / SET, pin_of(root), stage, reader)


def edit_manifest(root: Path, rel_: str, change) -> None:
    m = json.loads((root / (rel_ + ".clean.json")).read_text())
    change(m)
    put(root, rel_ + ".clean.json", m)
    commit(root, "manifest")


# ---------------------------------------------------------------- the synthetic inputs are valid

def test_the_synthetic_readings_pass_the_frozen_validator_and_hit_the_layer_b_rows_meant():
    for second in (False, True):
        assert L.schema.validate_file(readings(second), IDS) == []
    kinds = {k: b["kind"] for k, b in L.candidates(readings()).items()}
    assert kinds == {(A, 0): TVD_CLASS, (B, 0): STABLE, (B, 1): POSITIVE, (C, 0): STABLE, (D, 0): TVD_CLASS,
                     (F, 0): "class_kind_missing", (F, 1): STABLE, (G, 0): STABLE, (G, 1): POSITIVE, (H, 0): ORDER}


def test_readings_in_order_pass_and_without_specs_the_check_stops_there(tmp_path):
    got = check(with_readings(tmp_path / "r"))
    assert set(got["readings"]) == {"r1", "r2"} and got["bundles"] == {} and got["notes"] == [] and got["rule"]
    with pytest.raises(L.Refusal, match="no specs bundle"):
        check(tmp_path / "r", "run")
    assert L.no_kind(tmp_path / "r", pin_of(tmp_path / "r")) is None           # claims with a kind: not this case


def no_kind_readings(n: int) -> dict:
    """Readings in which layer B gives no claim a kind (an existential scheme), as for set 3, the re-read."""
    items = [{"id": i, "claims": [claim(**EXISTS)] * (2 if k < n else 1)} for k, i in enumerate(IDS[:-1])]
    return {"policy_sha256": POLICY_SHA, "reader": "reader",
            "items": items + [{"id": IDS[-1], "reason": "not-checkable", "note": "synthetic"}]}


def test_a_set_in_which_no_claim_has_a_kind_is_recorded_as_such_and_never_scored(tmp_path, capsys):
    """Section 11, the line of 2026-12-01 on set 3: with no candidate kind for any claim of either reading no spec
    writer is run and no bundle exists. --check passes and says so; validation and the run refuse with that
    sentence (not 'no specs bundle for the primary reader') and write nothing; --render writes the results page with
    that sentence and no endpoint (the page a later set comes after, by its pin's `after_record`)."""
    r1, r2 = no_kind_readings(3), no_kind_readings(1)
    assert all(L.schema.validate_file(x, IDS) == [] for x in (r1, r2))
    assert {b["kind"] for x in (r1, r2) for b in L.candidates(x).values()} == {"class_kind_missing"}
    root = with_readings(tmp_path / "r", r1=r1, r2=r2)
    head = sh(root, "rev-parse", "HEAD")
    said = "NO KIND FOR ANY CLAIM; NOTHING SCORED: layer B gives none of the 10 claims of reader r1 and none of the 8 "
    assert L.main(["--set", str(root / SET), "--check"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("the order and manifest checks pass\n") and said in out
    for stage in (["--validate-specs"], ["--run"], ["--rerun"], ["--render", "--run"]):
        assert L.main(["--set", str(root / SET), *stage]) == 2
        out = capsys.readouterr().out
        assert out.startswith("REFUSED:\n" + said) and "for the primary reader" not in out, stage
    assert [x for x in sh(root, "status", "--porcelain").splitlines() if "__pycache__" not in x] == []
    assert sh(root, "rev-parse", "HEAD") == head
    assert not any((root / SET / n).exists() for n in ("verdicts_r1.json", "verdicts_r2.json", "RESULTS.md"))
    assert L.main(["--set", str(root / SET), "--render"]) == 0
    assert capsys.readouterr().out.startswith(said)
    page = (root / SET / "RESULTS.md").read_text()
    assert said in page and "There is no primary endpoint for this set" in page and "Primary endpoint" not in page
    assert "| r1 | `" + sha((root / SET / "readings_r1.json").read_bytes()) + "` | 10 | 10 | 10 | 0 | 0 |" in page
    assert "| r2 | `" + sha((root / SET / "readings_r2.json").read_bytes()) + "` | 8 | 8 | 8 | 0 | 0 |" in page
    assert "same decision" in page and not any((root / SET / f"verdicts_{r}.json").exists() for r in ("r1", "r2"))
    # one claim with a kind in either reading, and the record is not given
    r2["items"][0]["claims"].append(claim())
    assert L.no_kind(root, {**pin_of(root), "readers": {"r1": f"{SET}/readings_r1.json", "r2": f"{SET}/x.json"}}) is None
    put(root, f"{SET}/x.json", r2)
    assert L.no_kind(root, {**pin_of(root), "readers": {"r1": f"{SET}/readings_r1.json", "r2": f"{SET}/x.json"}}) is None


# ---------------------------------------------------------------- order, manifests, acceptance, VOID

def test_refuses_a_pin_file_committed_after_a_readings_file(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/LATER_PIN.json", {**pin_of(root), "lean_store_carried": "edited later"})
    commit(root, "the pin, edited after the readers delivered")
    with pytest.raises(L.Refusal, match="the pin file was not committed before the readings file"):
        check(root)


def test_refuses_a_pin_file_that_differs_on_disk(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/LATER_PIN.json", {**pin_of(root), "checker_commit": "0" * 40})
    with pytest.raises(L.Refusal, match="differs on disk"):
        check(root)


def test_refuses_a_set_read_before_the_record_it_comes_after(tmp_path):
    """Section 11, point a: the second set is read only after the record of the first is committed."""
    root = with_readings(tmp_path / "a", after_record=f"{SET}/RESULTS_before.md")
    with pytest.raises(L.Refusal, match="the record .*RESULTS_before.md was not committed before the readings file"):
        check(root)
    put(root, f"{SET}/RESULTS_before.md", "the record, too late\n")
    commit(root, "the record")
    with pytest.raises(L.Refusal, match="was not committed before the readings file"):
        check(root)
    root = new_repo(tmp_path / "b", after_record=f"{SET}/RESULTS_before.md")
    put(root, f"{SET}/RESULTS_before.md", "the record\n")
    commit(root, "the record")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    assert set(check(root)["readings"]) == {"r1", "r2"}


def test_refuses_readings_without_a_manifest_or_with_another_hash(tmp_path):
    root = with_readings(tmp_path / "r")
    man = f"{SET}/readings_r2.json.clean.json"
    edit_manifest(root, f"{SET}/readings_r2.json", lambda m: m.update(output_sha256="0" * 64))
    with pytest.raises(L.Refusal, match="reader r2.*its sha256 is not the one its manifest records"):
        check(root)
    sh(root, "rm", "-q", man)
    commit(root, "manifest removed")
    with pytest.raises(L.Refusal, match="has no committed manifest"):
        check(root)


def test_refuses_a_manifest_that_was_not_committed_with_its_file(tmp_path):
    root = new_repo(tmp_path / "r")
    put(root, f"{SET}/readings_r1.json", readings())
    commit(root, "a reading without its manifest")
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    put(root, f"{SET}/readings_r1.json.clean.json", json.loads((root / f"{SET}/readings_r2.json.clean.json").read_text())
        | {"output_sha256": sha((root / f"{SET}/readings_r1.json").read_bytes())})
    commit(root, "its manifest, later")
    with pytest.raises(L.Refusal, match="reader r1: .* its manifest was not committed in the same commit"):
        check(root)


def test_refuses_a_reading_edited_after_delivery(tmp_path):
    root = with_readings(tmp_path / "r")
    r = readings()
    r["items"][4]["note"] = "edited"
    deliver(root, f"{SET}/readings_r1.json", r, reader_session=True)        # the manifest follows the edit
    with pytest.raises(L.Refusal, match="was edited after the commit that added it"):
        check(root)


@pytest.mark.parametrize("change, message", [
    (lambda m: m["files"].append({"from": m["files"][0]["from"].split(":")[0] + ":benchmark/reading_layer_b.py",
                                  "path": "/work/benchmark/reading_layer_b.py", "sha256": "0" * 64}),
     "the session was given .*reading_layer_b.py.*the allowed list is"),
    (lambda m: m["files"].pop(), "the allowed list is"),
    (lambda m: m["files"][0].update(sha256="0" * 64), "READING_POLICY.md does not have the recorded sha256"),
    (lambda m: m.pop("prompt_sha256"), "its manifest records no prompt_sha256"),
    (lambda m: m.update(prompt_sha256=None), "its manifest records no prompt_sha256"),
    # (a) the brief is checked by `brief_sha256`, which is required; `prompt_sha256` does not stand in for it
    (lambda m: m.update(brief_sha256="0" * 64), "brief_sha256 of its manifest is not the recorded sha256 of the brief"),
    (lambda m: m.pop("brief_sha256"), "its manifest records no brief_sha256"),
    (lambda m: m.update(prompt_sha256=m.pop("brief_sha256")), "its manifest records no brief_sha256"),
    # (b) every file from main, under its own path, and all from one commit
    (lambda m: m["files"][0].update({"from": "local:READING_POLICY.md"}),
     "copy of benchmark/READING_POLICY.md is from 'local:READING_POLICY.md': a reader is given files of main only"),
    (lambda m: m["files"][0].update({"from": "main"}), "is from 'main': a reader is given files of main only"),
    (lambda m: m["files"][0].pop("from"), "is from None: a reader is given files of main only"),
    (lambda m: m["files"][0].update({"from": m["files"][1]["from"]}),
     "copy of benchmark/READING_POLICY.md is from 'main@[0-9a-f]{40}:benchmark/reading_schema.py'"),
    (lambda m: m["files"][0].update({"from": "main@" + "0" * 40 + ":benchmark/READING_POLICY.md"}),
     "the session's files are from more than one commit of main"),
    # (c) the old shape
    (lambda m: m.update(owner="someone"), "its manifest has the key `owner`"),
])
def test_refuses_a_reader_manifest_that_is_not_of_the_shape_or_not_of_the_allowed_files(tmp_path, change, message):
    root = with_readings(tmp_path / "r")
    edit_manifest(root, f"{SET}/readings_r1.json", change)
    with pytest.raises(L.Refusal, match=message):
        check(root)


def test_a_manifest_of_exactly_the_shape_a_sealed_session_commits_passes(tmp_path):
    """The shape: `team` (no `owner`, no name), `brief_sha256` beside `prompt_sha256`, `session_log` as a bare file
    name, `model`, `effort`, and `files` as a list of {from, path, sha256} with path `/work/<repository path>` and
    from `main@<commit>:<repository path>`. The prompt wraps the brief, so the two hashes differ; the two readers
    must record the same prompt."""
    root = with_readings(tmp_path / "r")
    m = json.loads((root / f"{SET}/readings_r1.json.clean.json").read_text())
    assert set(m) == {"output_sha256", "team", "brief_sha256", "prompt_sha256", "session_log", "model", "effort", "files"}
    assert m["brief_sha256"] == sha(b"Read the items.\n") != m["prompt_sha256"] and "/" not in m["session_log"]
    at = sh(root, "rev-list", "--max-parents=0", "HEAD")
    assert m["files"] == [{"from": f"main@{at}:{p}", "path": f"/work/{p}", "sha256": sha((root / p).read_bytes())}
                          for p in READER_FILES]
    assert set(check(root)["readings"]) == {"r1", "r2"}
    assert L.files_commit(root, pin_of(root), "r1") == at == L.files_commit(root, pin_of(root), "r2")
    root = new_repo(tmp_path / "s")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True, prompt_sha256="1" * 64)
    with pytest.raises(L.Refusal, match="the manifests of the two readers do not record the same prompt_sha256"):
        check(root)
    assert "owner" not in L.MANIFEST_FIELDS and "brief_sha256" in L.MANIFEST_FIELDS and L.OLD_SHAPE == "owner"


def test_a_manifest_of_the_old_shape_is_refused_for_a_bundle_too(tmp_path):
    root = with_specs(tmp_path / "r", both=False)
    edit_manifest(root, f"{SET}/specs_r1.json", lambda m: m.update(owner="someone"))
    with pytest.raises(L.Refusal, match="reader r1: the specs bundle .* its manifest has the key `owner`"):
        check(root)


def test_refuses_a_file_a_reader_was_shown_that_changed(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, "benchmark/READING_POLICY.md", (root / "benchmark/READING_POLICY.md").read_text() + "\n")
    with pytest.raises(L.Refusal, match="READING_POLICY.md does not have the sha256 recorded"):
        check(root)


def test_refuses_a_reading_the_acceptance_script_does_not_pass(tmp_path):
    """The runner calls benchmark/later_readings/accept.py (the copy the pin names, at its recorded hash)."""
    wrong_policy = {**readings(), "policy_sha256": "0" * 64}
    root = with_readings(tmp_path / "a", r1=wrong_policy)
    with pytest.raises(L.Refusal, match="reader r1: .*accept.py does not accept .*readings_r1.json: 0 validator "
                                        r"error\(s\); policy_sha256 is the frozen policy's: no"):
        check(root)
    r = readings()
    r["items"].pop()                                             # an item of the view is missing
    root = with_readings(tmp_path / "b", r2=r)
    with pytest.raises(L.Refusal, match=r"reader r2: .*does not accept .*: [1-9]\d* validator error\(s\): "):
        check(root)
    root = with_readings(tmp_path / "c")
    put(root, ACCEPT, (root / ACCEPT).read_text() + "\n")
    with pytest.raises(L.Refusal, match="accept.py does not have the sha256 recorded"):
        check(root)


def void_it(root: Path, reader: str, n: int) -> None:
    """Commit 1 of a replacement: the reading and its manifest move to the void directory."""
    (root / SET / "void").mkdir(exist_ok=True)
    for suffix in ("", ".clean.json"):
        sh(root, "mv", f"{SET}/readings_{reader}.json{suffix}", f"{SET}/void/readings_{reader}.void{n}.json{suffix}")
    commit(root, f"reader {reader}: reading {n} is void")


def test_a_voided_reading_is_never_scored_and_its_replacement_takes_two_commits(tmp_path):
    root = with_readings(tmp_path / "r")
    void_it(root, "r2", 1)
    with pytest.raises(L.Refusal, match="reader r2: no readings file"):
        check(root)
    # the same bytes delivered again are the void file
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    with pytest.raises(L.Refusal, match="reader r2: the readings file .* is VOID; it is never scored"):
        check(root)
    with pytest.raises(L.Refusal, match="is VOID"):
        L.run(root, root / SET)
    assert not (root / SET / "verdicts_r1.json").exists()
    # a fresh reader's file, in a later commit than the move: accepted, and the void one is counted
    void_it(root, "r2", 2)
    fresh = readings(second=True)
    fresh["items"][4]["note"] = "a fresh reader"
    deliver(root, f"{SET}/readings_r2.json", fresh, reader_session=True)
    assert set(check(root)["readings"]) == {"r1", "r2"}
    assert L.voided(root, pin_of(root)) == {"r1": 0, "r2": 2}
    # two replacements in a row void: we stop
    void_it(root, "r2", 3)
    fresh["items"][4]["note"] = "a third reader"
    deliver(root, f"{SET}/readings_r2.json", fresh, reader_session=True)
    with pytest.raises(L.Refusal, match="reader r2: 3 readings of this place are void.*we stop"):
        check(root)


def test_moving_and_replacing_in_one_commit_is_an_edit_and_is_refused(tmp_path):
    root = with_readings(tmp_path / "r")
    (root / SET / "void").mkdir()
    for suffix in ("", ".clean.json"):
        sh(root, "mv", f"{SET}/readings_r2.json{suffix}", f"{SET}/void/readings_r2.void1.json{suffix}")
    fresh = readings(second=True)
    fresh["items"][4]["note"] = "a fresh reader"
    deliver(root, f"{SET}/readings_r2.json", fresh, reader_session=True)
    with pytest.raises(L.Refusal, match="was edited after the commit that added it"):
        check(root)


def test_a_reading_without_the_quantifier_fails_with_the_item_id(tmp_path):
    r = readings()
    del r["items"][2]["claims"][0]["quantifier"]
    root = with_readings(tmp_path / "a", r1=r)
    with pytest.raises(L.Refusal, match=f"{C} claim 0: no quantifier on record"):
        check(root)
    r = readings()
    r["items"][1]["claims"][1]["quantifier"].pop("cfl")
    assert L.quantifier_errors(r) == [f"{B} claim 1: no quantifier on record (the slots ['scheme', 'cfl', 'params', "
                                      "'data'], each from its closed list)"]
    assert L.quantifier_errors(readings()) == []


# ---------------------------------------------------------------- the rule file in the set

def test_without_the_rule_file_the_order_checks_and_the_validation_work_and_nothing_is_scored(tmp_path):
    root = validated(with_specs(tmp_path / "r", with_rule=False))
    got = check(root)
    assert got["rule"] is None and "is absent: nothing is scored without it" in got["notes"][0]
    for stage in ("run", "render"):
        with pytest.raises(L.Refusal, match="carry_rule.json is absent: nothing is scored without it"):
            check(root, stage)
    with pytest.raises(L.Refusal, match="nothing is scored"):
        L.run(root, root / SET)
    assert not (root / SET / "verdicts_r1.json").exists()
    assert L.main(["--set", str(root / SET), "--check"]) == 0


def test_refuses_to_score_with_a_rule_file_of_another_hash_or_with_none_recorded(tmp_path):
    root = validated(with_specs(tmp_path / "a"))
    assert check(root, "run")["rule"]["decisive"] == [V, R]
    r = rule()
    r["rows"][0]["passes"] = not r["rows"][0]["passes"]
    put(root, RULE, r)
    with pytest.raises(L.Refusal, match="does not have the sha256 recorded in benchmark/PREREG.md: nothing is scored"):
        check(root, "run")
    assert "does not have the sha256 recorded" in check(root)["notes"][0]
    # the file is there, and the protocol file records no hash for it
    root = new_repo(tmp_path / "b")
    put(root, "benchmark/PREREG.md", prereg(root, None, sha((root / KEYS).read_bytes())))
    commit(root, "no hash on record")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    assert "records no sha256 for the rule file" in check(root)["notes"][0]


def test_refuses_to_score_with_a_rule_file_that_cannot_be_used(tmp_path):
    root = new_repo(tmp_path / "r")
    r = rule()
    r["carries_nothing"].append(V)
    put(root, RULE, r)
    put(root, "benchmark/PREREG.md", prereg(root, sha((root / RULE).read_bytes()), sha((root / KEYS).read_bytes())))
    commit(root, "a rule file whose two lists overlap")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    with pytest.raises(L.Refusal, match="cannot be used: nothing is scored\n`decisive` and `carries_nothing` overlap"):
        check(root, "render")


# ---------------------------------------------------------------- the specs bundle

def test_specs_in_order_pass(tmp_path):
    got = check(with_specs(tmp_path / "r"))
    assert set(got["bundles"]) == {"r1", "r2"}


def test_a_run_needs_the_bundle_of_the_second_reader_and_each_bundle_is_validated_on_its_own(tmp_path):
    root = with_specs(tmp_path / "r", both=False)
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation of r1's specs")
    assert set(check(root)["bundles"]) == {"r1"}
    with pytest.raises(L.Refusal, match="no specs bundle .*specs_r2.json for reader r2: section 11"):
        check(root, "run")
    deliver(root, f"{SET}/specs_r2.json", bundle(root, "r2"))
    assert set(check(root)["bundles"]) == {"r1", "r2"}
    assert set(check(root, "validate", "r2")["bundles"]) == {"r1", "r2"}                # r1's is already validated
    with pytest.raises(L.Refusal, match="the specs are validated once"):
        check(root, "validate", "r1")
    with pytest.raises(L.Refusal, match="reader r2: no committed validation file"):
        check(root, "run")


def test_refuses_specs_committed_before_both_readings(tmp_path):
    root = new_repo(tmp_path / "r")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    with pytest.raises(L.Refusal, match="specs bundle .* was not committed after the readings file of reader r2"):
        check(root)


def _rel_of(b, n, field="alone"):
    return b["entries"][n]["relations"][field]


@pytest.mark.parametrize("change, message", [
    (lambda b: b["entries"].pop(0), f"{A} claim 0: candidate kind {TVD_CLASS} has no entry"),
    (lambda b: b["entries"].append(entry(F, 0, "tvd_under_cfl", "upwind")), "an entry for a claim that has no candidate kind"),
    (lambda b: b["entries"].append(dict(b["entries"][0])), "2 entries"),
    (lambda b: b["entries"][0].update(kind="tvd_under_cfl"), "is not the candidate kind"),
    (lambda b: b["entries"][7].update(reason="too hard"), "is not in the closed list"),
    (lambda b: b["entries"][0].update(spec="nowhere"), "no spec 'nowhere' in the bundle"),
    (lambda b: b["entries"][0].update(reason="spec-invalid"), "exactly one of `spec` and `reason` is required"),
    # the spec writer chooses no field: both are always given, and the old keys are refused
    (lambda b: b["entries"][0].update(fields=["alone"]), "has the keys id, claim, kind, spec, relations, cfl_with_hypotheses, optionally notes, and no other"),
    (lambda b: b["entries"][0].update(narrows=False), "optionally notes, and no other"),
    # the writer's cfl value for the field with_hypotheses: required, in the schema's vocabulary of the cfl slot
    (lambda b: b["entries"][0].pop("cfl_with_hypotheses"), f"{A} claim 0: `cfl_with_hypotheses` must be one of the schema's values of the cfl slot .*not None"),
    (lambda b: b["entries"][0].update(cfl_with_hypotheses="universal"), "`cfl_with_hypotheses` must be one of .*not 'universal'"),
    (lambda b: b["entries"][0].update(cfl_with_hypotheses="range"), "`cfl_with_hypotheses` must be one of"),
    (lambda b: b["entries"][7].update(cfl_with_hypotheses="fixed"), "has the keys id, claim, kind, reason and no other"),
    # the writer's notes: a closed list, and what the first one binds
    (lambda b: b["entries"][0].update(notes=["scheme_chosen_by_writer"]), f"{A} claim 0: `notes` must be a list of notes out of"),
    (lambda b: b["entries"][0].update(notes="cfl_chosen_by_writer"), "`notes` must be a list of notes out of"),
    (lambda b: b["entries"][1].update(notes=["cfl_chosen_by_writer"] * 2), "`notes` must be a list of notes out of .* each once"),
    (lambda b: b["entries"][0].update(notes=["param_chosen_by_writer"]),
     f"{A} claim 0: beside the note `param_chosen_by_writer` the params relation must be `incomparable` in both fields"),
    (lambda b: _rel_of(b, 2, "with_hypotheses").update(params="same"), f"{B} claim 1: beside the note `param_chosen_by_writer`"),
    (lambda b: _rel_of(b, 2).update(params="narrowed"), f"{B} claim 1: beside the note `param_chosen_by_writer`"),
    (lambda b: b["entries"][7].update(relations={}), "has the keys id, claim, kind, reason and no other"),
    (lambda b: b["entries"][0].pop("relations"), "`relations.alone` must give each of"),
    (lambda b: b["entries"][0]["relations"].pop("with_hypotheses"), "`relations.with_hypotheses` must give each of"),
    (lambda b: _rel_of(b, 0).update(scheme=True), "`relations.alone` must give each of"),
    (lambda b: _rel_of(b, 0).pop("data"), "`relations.alone` must give each of"),
    (lambda b: _rel_of(b, 0, "with_hypotheses").update(flux="narrowed"), "`relations.with_hypotheses` must give each of"),
    (lambda b: _rel_of(b, 0).update(text=" "), "`relations.alone.text` says in words how the spec relates"),
    # a name the rule file does not list is refused, and named
    (lambda b: _rel_of(b, 0).update(cfl="narrower"), f"{A} claim 0, field alone: relations 'narrower' is not in `relations`"),
    (lambda b: _rel_of(b, 0).update(spec_cfl="interval"), f"{A} claim 0, field alone: spec_cfl 'interval' is not in `spec_cfl`"),
    # `any` is the file's word for the other three slots: for the cfl slot no row answers it
    (lambda b: _rel_of(b, 0).update(spec_cfl="any"), f"{A} claim 0, field alone: 0 rows of the rule file match"),
    # by lookup in the rule file, before any checker runs, with the item id
    (lambda b: _rel_of(b, 1).update(scheme="narrowed"), f"{B} claim 0, field alone: input error at .*synthetic: fixed narrowed"),
    (lambda b: _rel_of(b, 8, "with_hypotheses").update(cfl="widened", text="x"),
     f"{H} claim 0, field with_hypotheses: input error at"),
    # the lookup of the field with_hypotheses takes the writer's cfl value: `fixed` with a narrowed range is an error
    (lambda b: (b["entries"][0].update(cfl_with_hypotheses="fixed"), _rel_of(b, 0, "with_hypotheses").update(cfl="narrowed")),
     f"{A} claim 0, field with_hypotheses: input error at .*synthetic: fixed narrowed"),
    (lambda b: b.update(readings_sha256="0" * 64), "readings_sha256 is not the sha256 of the readings file"),
])
def test_refuses_a_bundle_that_breaks_a_rule_of_the_bundle(tmp_path, change, message):
    with pytest.raises(L.Refusal, match=message):
        check(with_specs(tmp_path / "r", change, both=False))


def _with_params(value: str) -> dict:
    """The readings of r1 with the params slot of the claim that carries the note `param_chosen_by_writer`."""
    r1 = readings()
    r1["items"][1]["claims"][1]["quantifier"]["params"] = value
    return r1


def test_the_note_param_chosen_by_writer_is_admitted_where_the_readers_params_class_is_not_applicable(tmp_path):
    """The reader recorded `none` (class not_applicable in the rule file): the sentence has no parameter, the
    writer fixed one, the relation is `incomparable` in both fields and the bundle passes."""
    root = with_specs(tmp_path / "r", both=False)
    got = check(root)
    e = next(e for e in got["bundles"]["r1"]["entries"] if (e["id"], e["claim"]) == (B, 1))
    c = got["readings"]["r1"]["items"][1]["claims"][1]
    assert "param_chosen_by_writer" in e["notes"] and c["quantifier"]["params"] == L.NO_PARAMS
    assert got["rule"]["classes"]["params"][L.NO_PARAMS] == "not_applicable"
    # the rule file on main gives that class to this value and to no other params value
    real = json.loads((BENCH / "later_readings" / "carry_rule.json").read_text())["classes"]["params"]
    assert [v for v, cls in real.items() if cls == real[L.NO_PARAMS]] == [L.NO_PARAMS] and real[L.NO_PARAMS] == "not_applicable"
    assert L.rule_input_errors(got["rule"], got["bundles"]["r1"], got["readings"]["r1"]) == []


@pytest.mark.parametrize("value, cls", [("universal", "universal"), ("listed", "universal"), ("existential", "existential")])
def test_the_note_param_chosen_by_writer_is_a_bundle_error_where_the_readers_params_class_is_universal_or_existential(
        tmp_path, value, cls):
    """There the spec fixes a parameter of the sentence and a relation says how (a narrowed universal that is
    refuted passes): `incomparable` under the note would throw that verdict away. The message names the item,
    the claim and the class; the rule that the note needs `incomparable` in both fields is unchanged."""
    r1 = _with_params(value)
    assert L.rule_input_errors(rule(), bundle_for(r1), r1) == [
        f"{B} claim 1: the note `param_chosen_by_writer` beside a claim whose params class, as the reader recorded it, "
        f"is `{cls}`: the note is admitted only for the class `not_applicable` (for `{cls}` the spec fixes a parameter "
        "of the sentence, and the params relation says how; `incomparable` would throw away a verdict that passes)"]
    with pytest.raises(L.Refusal, match=f"reader r1: the specs bundle: {B} claim 1: the note `param_chosen_by_writer` "
                                        f"beside a claim whose params class, as the reader recorded it, is `{cls}`"):
        check(with_specs(tmp_path / "r", both=False, r1=r1))
    # without the note the same entry is no error of this rule
    b = bundle_for(r1)
    b["entries"][2]["notes"] = ["cfl_chosen_by_writer"]
    assert not [m for m in L.rule_input_errors(rule(), b, r1) if "the note" in m]


def bundle_for(r1: dict) -> dict:
    """The bundle of reader r1 as `bundle` builds it, without a repository (its readings hash is not looked at by
    the lookup of the rule file)."""
    return {"reader": "r1", "readings_sha256": "", "entries": [e for e in _entries("r1")], "specs": copy.deepcopy(SPECS)}


def test_refuses_a_run_before_the_validation_file_is_committed(tmp_path):
    with pytest.raises(L.Refusal, match="no committed validation file"):
        check(with_specs(tmp_path / "r"), "run")


def test_refuses_specs_whose_hash_is_not_the_manifests(tmp_path):
    root = with_specs(tmp_path / "r")
    b = bundle(root)
    b["specs"]["upwind"]["claims"]["von_neumann_cfl"] = ["0", "1/2"]
    put(root, f"{SET}/specs_r1.json", b)
    with pytest.raises(L.Refusal, match="on disk differs from the committed file"):
        check(root)
    commit(root, "specs edited")
    with pytest.raises(L.Refusal, match="was edited after the commit that added it") as err:
        check(root)
    assert "its sha256 is not the one its manifest records" in str(err.value)


def test_one_repair_round_and_only_of_specs_with_a_validation_error(tmp_path):
    root = validated(with_specs(tmp_path / "r"))
    assert check(root, "run")["repaired"] == {}
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    assert set(check(root, "run")["repaired"]) == {"r1"}
    # a second round: the repair bundle gets a second commit
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED, "broken": UPWIND}))
    with pytest.raises(L.Refusal, match="there is one repair round"):
        check(root, "run")


def test_refuses_a_repaired_spec_whose_first_draft_parsed(tmp_path):
    """A valid spec gets no repair, also when it will fail at the run (`fails-at-run` here)."""
    root = validated(with_specs(tmp_path / "r"))
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"fails-at-run": UPWIND, "other": UPWIND}))
    with pytest.raises(L.Refusal, match="repaired spec 'fails-at-run': its first draft is valid") as err:
        check(root, "run")
    assert "repaired spec 'other' is not a spec of the first draft" in str(err.value)


def test_refuses_a_repair_without_a_committed_validation_file(tmp_path):
    root = with_specs(tmp_path / "r")
    deliver(root, f"{SET}/specs_r1_repaired.json", {"reader": "r1", "specs": {}})
    with pytest.raises(L.Refusal, match="no committed validation file"):
        check(root)


def test_once_a_verdict_file_exists_nothing_about_the_specs_moves(tmp_path):
    root = with_specs(tmp_path / "r")
    put(root, f"{SET}/verdicts_r1.json", {})
    with pytest.raises(L.Refusal, match="a verdict file of the set exists .*: the specs are not validated again"):
        L.validate_specs(root, root / SET, "r1")
    assert not (root / SET / "specs_r1_validation.json").exists()
    commit(root, "a verdict file")
    validated(root)
    with pytest.raises(L.Refusal, match="validation file .* was not committed before the verdict files"):
        check(root, "run")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    with pytest.raises(L.Refusal, match="repair bundle .* was not committed before the verdict files"):
        check(root, "run")


def test_refuses_specs_committed_after_a_verdict_file_and_a_second_validation(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/verdicts_r1.json", {})
    commit(root, "a verdict file before any spec")
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    with pytest.raises(L.Refusal, match="specs bundle .* was not committed before the verdict files"):
        check(root)
    root = validated(with_specs(tmp_path / "s"))
    with pytest.raises(L.Refusal, match="the specs are validated once"):
        L.validate_specs(root, root / SET, "r1")


# ---------------------------------------------------------------- end to end, at the real pin

@pytest.fixture(scope="module")
def scored(tmp_path_factory):
    """The whole order once: readings, specs of both readers, validation at the pin, one repair (of
    reader r1's bundle only), the run, the page."""
    assert_on_history(PIN)                         # skips only in a shallow clone
    root = with_specs(tmp_path_factory.mktemp("later") / "r")
    val = {r: json.loads((root / L.validate_specs(root, root / SET, r)).read_text()) for r in ("r1", "r2")}
    commit(root, "validation")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    seconds = L.run(root, root / SET)
    return {"root": root, "validation": val["r1"], "seconds": seconds,
            "v": json.loads((root / SET / "verdicts_r1.json").read_text()),
            "v2": json.loads((root / SET / "verdicts_r2.json").read_text())}


def test_validation_runs_no_check_and_lists_every_error_of_the_two_invalid_specs(scored):
    val = scored["validation"]
    assert {n: s == L.OK for n, s in val["specs"].items()} == {
        "class": True, "upwind": True, "upwind-half": True, "upwind-wide": False, "broken": False,
        "fails-at-run": True, "weno3": True}
    wide, broken = val["specs"]["upwind-wide"], val["specs"]["broken"]
    assert len(wide) == 1 and wide[0].startswith("spec `upwind-wide`: parse at the pin: ValueError: ")
    assert len(broken) == 2 and all(m.startswith("spec `broken`: `claims.") for m in broken)       # all, not the first
    assert "`claims.von_neumann_cfl`: the range [1, 0] has lo > hi" in broken[0]
    assert "`claims.positiv_cfl`: unknown key" in broken[1]
    assert val["checker_commit"] == PIN and "groups" not in val and "fields" not in val
    assert val["spec_keys_sha256"] == sha(REAL_KEYS.read_bytes())


def test_the_run_came_from_the_pin_and_from_nowhere_else(scored):
    v = scored["v"]
    assert v["checker_commit"] == PIN
    assert Path(v["checker_root"]) in Path(v["physverify_file"]).parents
    assert ROOT not in Path(v["physverify_file"]).parents and not Path(v["checker_root"]).exists()
    assert v["lean_store_key"] == "b89134dffe34" and v["timeout"] is None
    assert v["inputs"]["carry_rule"] == sha((scored["root"] / RULE).read_bytes())
    assert v["inputs"]["spec_keys"] == sha(REAL_KEYS.read_bytes()) and "unruled" not in v
    # the commit of main the reader's session was given its files from, out of its manifest, is in the header
    root = scored["root"]
    at = sh(root, "rev-list", "--max-parents=0", "HEAD")
    assert v["reader_files_commit"] == at == scored["v2"]["reader_files_commit"] == L.files_commit(root, pin_of(root), "r1")
    assert f"| r1 | `{v['inputs']['readings']}` | `{sha(b'a prompt that wraps the brief')}` | `{at}` | m | e |" in (
        root / SET / "RESULTS.md").read_text()


def test_claim_verdicts_come_from_the_lookup_and_from_nothing_else(scored):
    by = {(k["id"], k["claim"]): k for k in scored["v"]["claims"]}
    both = lambda x: {"alone": x, "with_hypotheses": x}                         # noqa: E731
    # every slot `same`: the verdict passes to both fields
    assert (by[A, 0]["named"], by[A, 0]["printed"]) == (V, both(V))
    assert by[A, 0]["rows"]["printed"]["alone"]["scheme"] == {
        "polarity": "positive", "slot": "scheme", "class": "universal", "relation": "same", "verdict": V,
        "spec_cfl": "any", "passes": True}
    # cfl narrowed under a universal range: a verified part does not verify the sentence
    assert (by[B, 0]["named"], by[B, 0]["printed"]) == (V, both(L.NOT_PASSED))
    assert by[B, 0]["rows"]["printed"]["alone"]["cfl"]["passes"] is False
    # negative polarity: the kind is REFUTED on [0, 2]; exchanged, and the widened range lets a VERIFIED pass (in
    # the synthetic rule). The spec was repaired
    assert (by[C, 0]["named"], by[C, 0]["special"], by[C, 0]["repaired"]) == (R, V, True)
    assert by[C, 0]["printed"] == both(V) and by[C, 0]["polarity"] == "negative"
    assert by[C, 0]["rows"]["printed"]["alone"]["data"]["verdict"] == R         # before the flip
    assert by[C, 0]["rows"]["printed"]["alone"]["cfl"]["verdict"] == V          # after it
    # item D: the same relations in both fields. `alone` is looked up with the reader's cfl value, and
    # `with_hypotheses` with the writer's (`unstated`, class `neither`: nothing passes; in the sensitivity run it has
    # the class the file gives it there)
    assert by[D, 0]["printed"] == {"alone": V, "with_hypotheses": L.NOT_PASSED} and "not_ruled" not in by[D, 0]
    assert by[D, 0]["sensitivity"] == both(V) and by[D, 0]["cfl_with_hypotheses"] == "unstated"
    assert [by[D, 0]["rows"]["printed"][f]["cfl"]["class"] for f in L.FIELDS] == ["universal", "neither"]
    assert by[D, 0]["rows"]["sensitivity"]["with_hypotheses"]["cfl"]["class"] == "existential_bound"
    assert by[D, 0]["quantifier"]["cfl"] == "universal_range"                   # the reading as the reader gave it
    # the writer fixed a parameter the sentence does not print: params `incomparable`, nothing passes
    assert (by[B, 1]["named"], by[B, 1]["printed"]) == (V, both(L.NOT_PASSED))
    assert by[B, 1]["notes"] == ["param_chosen_by_writer", "cfl_chosen_by_writer"] and by[A, 0]["notes"] == []
    assert by[B, 1]["rows"]["printed"]["alone"]["params"]["passes"] is False
    # a spec that parsed and failed at the run: its own word, no lookup, no repair
    assert (by[F, 1]["named"], by[F, 1]["printed"], by[F, 1]["rows"]["printed"]) == ("SPEC_ERROR", both("SPEC_ERROR"), both({}))
    assert scored["v"]["specs"]["failed_at_run"] == ["fails-at-run"]
    # a kind of the reconstruction layer, run by reconstruction.check; its Lean identities are in the store
    assert (by[H, 0]["kind"], by[H, 0]["named"], by[H, 0]["printed"]) == (ORDER, V, both(V))
    assert by[H, 0]["lean"] == "kernel-checked" and scored["v"]["groups"]["weno3"]["_theorems"]["not_measured"] == 0
    assert (by[F, 0]["named"], by[F, 0]["why"]) == (L.NO_KIND, "existential_scheme")
    assert (by[G, 1]["named"], by[G, 1]["reason"]) == (L.NOT_STATED, "no-formula-in-item")
    assert (by[G, 0]["named"], by[G, 0]["reason"]) == (L.NOT_STATED, "spec-invalid")           # never run
    assert by[G, 0]["cfl_with_hypotheses"] == "universal_range" and "cfl_with_hypotheses" not in by[G, 1]
    assert "broken" not in scored["v"]["groups"] and scored["v"]["specs"]["invalid"] == ["broken"]
    assert scored["v"]["specs"]["repaired"] == ["upwind-wide"] and scored["v"]["specs"]["validation_errors"] == 2
    assert scored["v"]["specs"]["first_draft"] == 7
    # reader r2's bundle had no repair: the spec that did not parse is never run
    assert scored["v2"]["specs"]["invalid"] == ["broken", "upwind-wide"]
    assert [i for (i, _), k in by.items() if "printed" in k and k["sensitivity"] != k["printed"]] == [D]


def test_field_verdicts_are_the_conjunction_and_both_fields_come_from_one_checker_verdict(scored):
    by = {(r["id"], r["field"]): r for r in scored["v"]["fields"]}
    assert set(i for i, _ in by) == {A, B, C, D, F, H}                           # E a reason code, G never run
    assert (by[A, "alone"]["printed"], by[A, "with_hypotheses"]["printed"]) == (V, V)
    assert by[B, "alone"]["printed"] == L.UNDECIDED and by[B, "alone"]["special"] == V
    assert (by[D, "alone"]["printed"], by[D, "with_hypotheses"]["printed"]) == (V, L.UNDECIDED)
    assert by[D, "with_hypotheses"]["sensitivity"] == V
    # F: one claim has no kind, the other failed at the run
    assert (by[F, "alone"]["printed"], by[F, "alone"]["claims"], by[F, "alone"]["of_claims"]) == ("SPEC_ERROR", [1], 2)
    two = {(r["id"], r["field"]): r for r in scored["v2"]["fields"]}
    assert (two[B, "alone"]["of_claims"], two[B, "alone"]["printed"]) == (1, L.UNDECIDED)
    assert (C, "alone") not in two                                               # its spec was not repaired for r2


def test_theorems_are_answered_from_the_store_or_counted_as_not_measured(scored):
    v = scored["v"]
    per = [g["_theorems"] for g in v["groups"].values() if "_theorems" in g]
    assert v["theorems"] == {"from_store": sum(t["from_store"] for t in per),
                             "not_measured": sum(t["not_measured"] for t in per)}
    assert v["groups"]["class"]["_theorems"] == {"from_store": 1, "not_measured": 0}       # a committed spec
    assert v["groups"]["class"][TVD_CLASS]["lean"] == "kernel-checked"
    # a new spec: the theorem of its positivity range is in no store. The verdict keeps its status and the label of
    # the exact check; nothing is upgraded
    new = v["groups"]["upwind-half"]
    assert new["_theorems"]["not_measured"] == 1 and v["theorems"]["not_measured"] == 1
    assert (new[POSITIVE]["verdict"], new[POSITIVE]["lean"]) == (V, "not measured")
    assert new[POSITIVE]["guarantee"] == new[POSITIVE]["lean_guarantee"] == "exact"


def test_scores_per_field(scored):
    c = L.compute(scored["root"], scored["root"] / SET)
    exp, x = c["expected"], c["readers"]["r1"]
    assert (exp[A], exp[C], exp[H]) == ({"alone": "TRUE", "with_hypotheses": "TRUE"},
                                        {"alone": "FALSE", "with_hypotheses": "UNSURE"},
                                        {"alone": "TRUE", "with_hypotheses": "TRUE"})
    sc = x["printed"]["scores"]
    assert (sc[A, "alone"], sc[A, "with_hypotheses"]) == ("MATCH", "MATCH")      # TRUE, TRUE; VERIFIED as printed
    assert (sc[C, "alone"], sc[C, "with_hypotheses"]) == ("WRONG", "UNSCORED")   # FALSE, UNSURE
    assert (sc[H, "alone"], sc[H, "with_hypotheses"]) == ("MATCH", "MATCH")
    assert sc[E, "alone"] == sc[E, "with_hypotheses"] == "UNSCORED"              # a reason code; UNSURE, UNSURE
    assert exp[D] == {"alone": "FALSE", "with_hypotheses": "TRUE"}
    for i, f, verdict in ((B, "alone", "GAP"), (D, "alone", "WRONG"), (D, "with_hypotheses", "GAP"),
                          (F, "alone", "SPEC_ERROR"), (G, "alone", "GAP")):
        assert sc[i, f] == (verdict if exp[i][f] in ("TRUE", "FALSE") else "UNSCORED"), (i, f)
    t = x["printed"]
    assert (t["decided"], t["MATCH"], t["WRONG"], t["stated"]) == (6, 4, 2, 6)
    assert sum(t[s] for s in L.SCORES) == 16 and c["scorable"] == 16 - t["UNSCORED"] == 11
    assert {k: v for k, v in x["sensitivity"]["scores"].items() if v != sc[k]} == {(D, "with_hypotheses"): "MATCH"}
    # on a special case: the checker's own decisive answers, whatever the relations say
    assert x["special"]["decided"] > t["decided"] and "NOT_RULED" not in t
    # the two spec writers: 9 claims have the same form in both readings, 7 of them a spec from both writers, and
    # on one (item D) the two recorded another cfl value for the field with_hypotheses
    assert c["writers"] == {"agree": 9, "both": 7, "same": 6}
    assert list(c["readers"]) == ["r1", "r2"] and c["readers"]["r2"]["printed"]["WRONG"] == 1
    assert c["agreement"]["compare"]["n_items"] == 8
    assert c["agreement"]["compare"]["sets"]["all"]["full"]["full_form"]["n_agree"] == 7       # the readers differ on B


def test_the_page_is_the_rendering_of_the_verdict_files(scored):
    root = scored["root"]
    page = (root / SET / "RESULTS.md").read_text()
    assert page == L.render(root, root / SET)
    assert "**a synthetic set**" in page
    assert "**6 of 11 fields with an expected value TRUE or FALSE are decided as printed: 4 match, 2 wrong.**" in page
    assert f"WRONG fields of r1, not classed by the runner (checker or reading): `{C}` alone, `{D}` alone." in page
    # the column of the field with_hypotheses says whose cfl class it rests on
    assert "| as printed, with_hypotheses (cfl class: the spec writer's) |" in page
    assert "| as printed, alone |" in page and "cfl for with_hypotheses (the spec writer's)" in page
    assert "a second act of reading, by a session that is not the blind reader" in page
    assert ("- the two spec writers, the cfl value for the field `with_hypotheses`: the same in 6 of 7 claims (the "
            "claims on which r1 and r2 agree at layer A, 9, and for which both writers gave a spec).") in page
    assert "- entries with a note of the spec writer: `param_chosen_by_writer` 1, `cfl_chosen_by_writer` 2." in page
    assert page.count("- entries with a note of the spec writer: ") == 2 and "NOT_RULED" not in page and "NOT FINAL" not in page
    assert "Reader r2, beside it and not the endpoint: " in page and "repaired in the one repair round: 1" in page
    assert "specs that passed validation and failed at the run (SPEC_ERROR, no repair): 1; claims they leave without a verdict: 1" in page
    assert "cfl `unstated` given the class `existential_bound`" in page
    assert f"not measured (in no store, so no verdict is upgraded on them): {scored['v']['theorems']['not_measured']}" in page
    # a number of the verdict file changes the page
    v = copy.deepcopy(scored["v"])
    c = L.compute(root, root / SET)
    c["readers"]["r1"]["v"] = {**v, "theorems": {"from_store": 0, "not_measured": 99}}
    assert "not measured (in no store, so no verdict is upgraded on them): 99" in L.render(root, root / SET, c)


def test_a_verdict_file_of_other_inputs_is_not_rendered_and_the_set_is_run_once(scored, tmp_path):
    root = scored["root"]
    with pytest.raises(L.Refusal, match="exists: the set is run once"):
        L.run(root, root / SET)
    copy_ = tmp_path / "copy"
    subprocess.run(["git", "clone", "-q", str(root), str(copy_)], check=True)
    for name in ("verdicts_r1.json", "verdicts_r2.json"):
        (copy_ / SET / name).write_text((root / SET / name).read_text())
    assert L.render(copy_, copy_ / SET) == (root / SET / "RESULTS.md").read_text()
    v = json.loads((copy_ / SET / "verdicts_r1.json").read_text())
    v["inputs"]["carry_rule"] = "0" * 64                          # written under another rule file
    (copy_ / SET / "verdicts_r1.json").write_text(json.dumps(v))
    with pytest.raises(L.Refusal, match="was not written from the pin file and the inputs that are here now"):
        L.render(copy_, copy_ / SET)


def test_a_second_run_gives_the_same_verdict_file_and_the_command_line_reports_refusals(scored, capsys):
    root = scored["root"]
    before = (root / SET / "verdicts_r1.json").read_bytes()
    assert L.run(root, root / SET, rerun=True) > 0                  # raises if the second run differs
    assert (root / SET / "verdicts_r1.json").read_bytes() == before
    assert L.main(["--set", str(root / SET), "--check"]) == 0
    (root / SET / "void").mkdir()
    (root / SET / "void" / "readings_r1.void1.json").write_bytes((root / SET / "readings_r1.json").read_bytes())
    try:
        assert L.main(["--set", str(root / SET), "--render"]) == 2
        out = capsys.readouterr().out
        assert "REFUSED:" in out and "is VOID; it is never scored" in out
    finally:
        (root / SET / "void" / "readings_r1.void1.json").unlink()
        (root / SET / "void").rmdir()


# ---------------------------------------------------------------- the key file and the validation of a spec

SCHEME_EXAMPLES = [p for _, p in scheme_rows()]
RECONSTRUCTION_EXAMPLES = sorted((BENCH / "reconstruction").rglob("*.json"))
RANGE_KEYS = ("claims.positive_cfl", "claims.von_neumann_cfl", "claims.tvd_cfl", "claims[].lam",
              "claims.godunov_order_barrier.nu_range")
FAKE_VARIABLES = lambda text: set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text))        # noqa: E731: the pin's parser is not here
STEP = {"reconstruction": {"degree": 0, "values": {"u0": [0, "avg"], "um1": [-1, "avg"]}, "update": "u0 - lam*(u0 - um1)",
                           "hypotheses": ["u0", "um1"]},
        "claims": [{"claim": "cell_average_max_principle", "lam": ["0", "1"]}]}
JS = {"reconstruction": {"data": "cell_averages", "target": "value", "candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"],
                         "weights": {"kind": "js", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 2}},
      "claims": [{"claim": ORDER, "p": 3, "regime": "generic", "eps": "0"}]}


def kerr(body, *kinds) -> list[str]:
    return L.key_errors(K, body, list(kinds))


def test_the_key_file_is_what_the_generator_gives_from_the_two_documents():
    """A changed table without a regenerated file fails here (`run_later.py --spec-keys --write` regenerates)."""
    assert REAL_KEYS.read_text() == L.spec_keys_text(ROOT)
    assert list(K) == list(L.SPEC_KEYS_ENTRIES) and isinstance(K["about"], str)
    layers = {layer: [k for k, v in K["kinds"].items() if v["layer"] == layer] for layer in ("schemes", "reconstruction")}
    # 27 scheme kinds at dbcf669, the seven class kinds since the pin amendment of v4 (2026-12-01), and the two
    # incremental-form kinds since the line of 2026-12-02 (the all-n kinds are no scheme spec's kinds)
    assert (len(layers["schemes"]), len(layers["reconstruction"]), len(K["kinds"])) == (36, 7, 43)
    for kind, v in K["kinds"].items():
        assert set(v) == {"layer", "keys", "ranges"} and set(v["ranges"]) <= set(v["keys"]) and len(set(v["keys"])) == len(v["keys"])
        assert all(k.startswith("claims." if v["layer"] == "schemes" else ("claims[].", "reconstruction.")) for k in v["keys"])
        assert all(k in K["types"] for k in v["keys"])
    assert sorted({k for v in K["kinds"].values() for k in v["ranges"]}) == sorted(RANGE_KEYS)
    assert K["top_level"] == {"schemes": ["name", "pde", "scheme", "params", "named_claims", "claims", "test"],
                              "reconstruction": ["reconstruction", "claims"]}
    assert K["not_read"] == {"reconstruction": ["name", "kind", "source", "claims[].why"]}
    assert K["variables"] == {"pde.flux": ["u"], "scheme.numerical_flux": ["uL", "uR", "uLL", "uRR"],
                              "scheme.update": ["um1", "u0", "up1", "um2", "up2"]}
    # a row that names one key for its block and says the rest in words: the whole block
    assert len(K["kinds"]["stated_identity"]["keys"]) == 9
    # every entry of the reconstruction layer may carry these; the rows do not repeat them
    assert all({"claims[].claim", "claims[].expect", "claims[].confidence"} <= set(K["kinds"][k]["keys"]) for k in layers["reconstruction"])


def test_the_types_of_the_bound_keys():
    typed = {k: t for k, t in K["types"].items() if t not in (L.OTHER, L.LIST, L.NONEMPTY_LIST)}
    assert {k: t for k, t in typed.items() if t in (L.RANGE, L.RANGE_FROM_0)} == {
        "claims.positive_cfl": "range", "claims.von_neumann_cfl": "range", "claims.tvd_cfl": "range",
        "claims[].lam": "nonnegative_range", "claims.godunov_order_barrier.nu_range": "range"}
    assert {k: typed[k] for k in typed if k.startswith("claims.") and typed[k] not in (L.RANGE, L.RANGE_FROM_0)} == {
        "claims.monotone_cfl": "positive_number", "claims.entropy_stability.cfl": "positive_number",
        "claims.riemann.cfl": "positive_number", "claims.ssp.cfl": "nonnegative_number",
        "claims.ssp_class.c": "positive_number", "claims.tvd_limiter_class.nu_max": "positive_number",
        "claims.tvd_limiter_class_exists.nu_max": "positive_number", "claims.ssp_class_preserves_exists.c": "positive_number"}
    assert set(L.GIVEN_TYPES) <= set(typed)
    # the table of the CFL keys of the scheme document (its section 3.1, when the document has it): every key of
    # the table whose type is a range or a number has a type here
    text = (ROOT / L.SPEC_KEYS_DOCS["schemes"]).read_text()
    assert "### 3.1 CFL keys" in text, "the scheme document lost its section `3.1 CFL keys`"
    table = [x for x in text.split("### 3.1 CFL keys", 1)[1].split("\n\n", 2)[2].split("\n\n", 1)[0].splitlines()[2:]]
    keys = [(k, row.split(" | ")[1]) for row in table for k in L.TICK.findall(row.split(" | ")[0])]
    assert len(keys) >= 7
    assert [k for k, typ in keys if ("range" in typ or "number" in typ) and K["types"].get(f"claims.{k}", L.OTHER) == L.OTHER] == []


LISTS_THAT_MAY_BE_EMPTY = ("claims.stated_identity.domain", "claims.ssp_class.families", "claims.ssp_class.conditions",
                           "claims.tvd_monotone_class.conditions", "claims.tvd_limiter_class.pieces",
                           # the keys of the class kinds of the pin amendment of v4 (2026-12-01)
                           "claims.local_max_principle_monotone_class.conditions",
                           "claims.tvd_monotone_class_exists.conditions",
                           "claims.local_max_principle_monotone_class_exists.conditions",
                           "claims.tvd_limiter_class_exists.pieces", "claims.ssp_class_preserves_exists.families",
                           "claims.ssp_class_preserves_exists.conditions")


def test_every_list_key_has_a_type_and_the_generators_table_is_its_source():
    """A list key is a key whose Type cell says `list` and that is no range. Each is `nonempty_list` or `list`;
    every one is in LIST_TYPES, with a reason, also the four keys of the incremental-form kinds (line of 2026-12-02)
    whose Type cell says `non-empty list` (the generator checks that the cell and the table agree)."""
    lists = {k: t for k, t in K["types"].items() if t in (L.LIST, L.NONEMPTY_LIST)}
    assert lists == {k: v[0] for k, v in L.LIST_TYPES.items()} and len(lists) == 31
    assert tuple(k for k, t in lists.items() if t == L.LIST) == LISTS_THAT_MAY_BE_EMPTY
    assert all(isinstance(why, str) and why for _, why in L.LIST_TYPES.values())
    assert K["types"]["claims[].lam"] == L.RANGE_FROM_0 and "claims[].lam" not in L.LIST_TYPES      # a range wins
    # the generator on a table: the cell's own word, the table, and the three ways to stop
    row = lambda key, cell: [[f"`{key}`", cell, "meaning"]]  # noqa: E731
    assert L._types(row("claims.x.y", "non-empty list of strings"), "doc") == {"claims.x.y": L.NONEMPTY_LIST}
    assert L._types([["`claims.x.n`, `claims.x.y`", "number; non-empty list", "meaning"]], "doc") == {
        "claims.x.n": L.OTHER, "claims.x.y": L.NONEMPTY_LIST}
    assert L._types(row("claims.riemann.lams", "list"), "doc") == {"claims.riemann.lams": L.NONEMPTY_LIST}
    assert L._types(row("claims.riemann.lams", "non-empty list"), "doc") == {"claims.riemann.lams": L.NONEMPTY_LIST}
    with pytest.raises(L.Refusal, match="has no type for it"):
        L._types(row("claims.x.y", "list of strings"), "doc")
    with pytest.raises(L.Refusal, match="the type nonempty_list, the generator's table list"):
        L._types(row("claims.ssp_class.families", "non-empty list of strings"), "doc")
    with pytest.raises(L.Refusal, match="no list key of the table"):
        L._types(row("claims.riemann.lams", "number"), "doc")


def test_an_empty_list_is_refused_at_a_key_that_takes_a_non_empty_list_and_at_no_other():
    """One message per empty list, naming the key and the rule with its reason; a list with a member, a value
    that is no list (`"cell"`) and an empty list at a key of the type `list` are not judged."""
    for key, (typ, why) in L.LIST_TYPES.items():
        errs = L._value_errors(K, key, [], key)
        assert errs == ([f"`{key}`: an empty list, where the key takes a non-empty list ({why})"] if typ == L.NONEMPTY_LIST else []), key
        assert L._value_errors(K, key, ["x"], key) == [] and L._value_errors(K, key, "cell", key) == []
        assert L._value_errors(K, key, {}, key) == [] and L._value_errors(K, key, None, key) == []
    # a type the documents gave, not the table: the message says where the rule is
    assert L._value_errors({"types": {"claims.x.y": L.NONEMPTY_LIST}}, "claims.x.y", [], "claims.x.y") == [
        "`claims.x.y`: an empty list, where the key takes a non-empty list (the Type cell of its document says so)"]
    # through `key_errors`, in a block and in a reconstruction spec
    study = {"claims": {"shock_speed": {"cases": []}}}
    assert [e.split(":")[0] for e in kerr(study, "correct_shock_speed")] == ["`claims.shock_speed.cases`"]
    assert kerr({"claims": {"stated_identity": {"form": "entropy", "eta": "u^2/2", "domain": []}}}, "stated_identity") == []
    assert kerr({"claims": {"tvd_limiter_class": {"nu_max": "1", "pieces": []}}}, "tvd_limiter_class") == []
    none = {**JS, "reconstruction": {**JS["reconstruction"], "candidates": [],
                                     "weights": {**JS["reconstruction"]["weights"], "d": [], "beta": []}}}
    assert [e.split(":")[0] for e in kerr(none, ORDER)] == [
        "`reconstruction.candidates`", "`reconstruction.weights.d`", "`reconstruction.weights.beta`"]
    # the same key under a kind that does not read it is the error it was: a key of another kind, and no second one
    errs = kerr({**JS, "reconstruction": {**JS["reconstruction"], "hypotheses": []}}, ORDER)
    assert len(errs) == 1 and "a key of another kind (cell_average_max_principle)" in errs[0]


def _pin_tree(tmp_path, commit: str = V4_CHECKER) -> Path:
    """physverify/ of the checker the key file is for: since the pin amendment of v4, the v4 pin's checker."""
    archive = subprocess.run(["git", "archive", commit, "physverify"], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(tmp_path)], input=archive, check=True)
    return tmp_path


def _at_the_pin(tmp_path, script: str) -> dict:
    """Run a script under `python -S` with PYTHONPATH on physverify/ of the pin, extracted into tmp_path; its last
    line is JSON."""
    import os
    import sys
    import sysconfig
    (tmp_path / "script.py").write_text(script)
    site = {sysconfig.get_paths()[k] for k in ("purelib", "platlib")}
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tmp_path), *sorted(site)])}
    run = subprocess.run([sys.executable, "-S", str(tmp_path / "script.py")], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr[-2000:]
    return json.loads(run.stdout.strip().splitlines()[-1])


@needs_pin
def test_the_kinds_of_the_key_file_are_the_pins_and_every_key_is_a_string_of_the_pins_code(tmp_path):
    tree = _pin_tree(tmp_path)
    got = _at_the_pin(tmp_path, "import json\nimport physverify\nfrom physverify import reconstruction\n"
                                "from physverify.schemes import claims\n"
                                "print(json.dumps({'file': physverify.__file__, 'schemes': list(claims.CLAIMS), "
                                "'reconstruction': list(reconstruction.CLAIMS)}))\n")
    assert Path(got["file"]).resolve().is_relative_to(tmp_path.resolve())
    # the pin's own key file: spec_keys.json as the pin amendment of v4 left it, before the line of 2026-12-02 added
    # the incremental-form kinds, which the pin does not have. spec_keys.json holds the kinds of the working tree
    K = json.loads((BENCH / "later_readings" / "spec_keys_49ecde2.json").read_text())
    assert sha((BENCH / "later_readings" / "spec_keys_49ecde2.json").read_bytes()) == \
        "65fe01eab5be0e3cd4a1549d177ab85647090b39cb9d4f1ef7daef127851f9d1"
    from physverify import reconstruction as head_reconstruction
    from physverify.schemes import claims as head_claims
    head = {"schemes": list(head_claims.CLAIMS), "reconstruction": list(head_reconstruction.CLAIMS)}
    for layer in ("schemes", "reconstruction"):
        assert sorted(got[layer]) == sorted(k for k, v in K["kinds"].items() if v["layer"] == layer), layer
        # a kind whose row in docs/spec-format.md is marked as added after the pins is in no key file
        assert sorted(set(head[layer]) - {"positive_density_pressure_under_cfl", "em_energy_nonincreasing_under_cfl"}) == \
            sorted(k for k, v in REAL_K["kinds"].items() if v["layer"] == layer), layer
    code = {"schemes": "".join(p.read_text() for p in sorted((tree / "physverify/schemes").glob("*.py"))),
            "reconstruction": "".join((tree / "physverify" / f"{m}.py").read_text()
                                      for m in ("reconstruction", "cellaverage", "eno", "limiter"))}
    missing = [(kind, key) for kind, v in K["kinds"].items() for key in v["keys"]
               for seg in key.removeprefix("claims[].").removeprefix("claims.").removeprefix("reconstruction.").split(".")
               if f'"{seg}"' not in code[v["layer"]] and f"'{seg}'" not in code[v["layer"]]]
    assert missing == []


def test_every_example_spec_has_only_keys_of_the_kinds_it_names():
    """The key sets are not too small: the committed examples of both layers, and the minimal block of every row
    of the two per-kind tables, pass the key rules for the kinds they name."""
    assert len(SCHEME_EXAMPLES) >= 50 and len(RECONSTRUCTION_EXAMPLES) >= 20
    bad = []
    for p in SCHEME_EXAMPLES:
        body = json.loads(p.read_text())
        bad += [(p.name, e) for e in kerr(body, *body["named_claims"])]
    n = 0
    for p in RECONSTRUCTION_EXAMPLES:
        body = json.loads(p.read_text())
        for c in body["claims"]:                                 # an example holds several claims of a kind: one at a time
            n += 1
            bad += [(p.name, e) for e in kerr({**body, "claims": [c]}, c["claim"])]
    assert bad == [] and n >= 100
    docs = {layer: (ROOT / rel).read_text() for layer, rel in L.SPEC_KEYS_DOCS.items()}
    for row in L._doc_table(docs["schemes"], "claim-kinds", "the scheme document"):
        claims = json.loads(row[2].strip("`"))
        assert [kerr({"claims": claims}, kind) for kind in L.TICK.findall(row[0])] == [[]] * len(L.TICK.findall(row[0])), row[0]
    for row in L._doc_table(docs["reconstruction"], "claim-kinds", "the reconstruction document"):
        assert kerr(json.loads(row[2].strip("`")), *L.TICK.findall(row[0])) == [], row[0]


@needs_pin
def test_every_example_spec_validates_clean_at_the_pin(tmp_path):
    """The whole validation (the parse at the pin, the keys, the symbols) of every committed example, in a
    subprocess on the pin's code. None is refused."""
    _pin_tree(tmp_path)
    jobs = [(str(p.relative_to(ROOT)), json.loads(p.read_text())) for p in SCHEME_EXAMPLES]
    jobs = [(n, b, b["named_claims"]) for n, b in jobs]
    for p in RECONSTRUCTION_EXAMPLES:
        body = json.loads(p.read_text())
        jobs += [(f"{p.relative_to(ROOT)}#{i}", {**body, "claims": [c]}, [c["claim"]]) for i, c in enumerate(body["claims"])]
    (tmp_path / "jobs.json").write_text(json.dumps(jobs))
    got = _at_the_pin(tmp_path, f'''
import importlib.util, json
import physverify
from physverify import expr, reconstruction
from physverify.schemes import claims as C
s = importlib.util.spec_from_file_location("run_later_at_the_pin", {str(BENCH / "run_later.py")!r})
L = importlib.util.module_from_spec(s)
s.loader.exec_module(L)
P = {{"expr": expr, "reconstruction": reconstruction, "C": C}}
K = json.load(open({str(REAL_KEYS)!r}))
out = {{n: L.validate(P, K, n, body, kinds) for n, body, kinds in json.load(open("jobs.json"))}}
print(json.dumps({{"file": physverify.__file__, "n": len(out), "bad": {{n: v for n, v in out.items() if v != L.OK}}}}))
''')
    assert Path(got["file"]).resolve().is_relative_to(tmp_path.resolve()) and got["n"] == len(jobs) >= 150
    assert got["bad"] == {}


@pytest.mark.parametrize("change, message", [
    (lambda c: c.update(positiv_cfl=c.pop("positive_cfl")), "`claims.positiv_cfl`: unknown key"),
    (lambda c: c.update(tvd_cfl=["0", "1"]), r"`claims.tvd_cfl`: a key of another kind \(.*tvd_under_cfl.*\); the pin reads it "
                                              r"for none of the kinds this spec is used for \(positive_under_cfl\)"),
    (lambda c: c.update(ssp={"method": "ssprk33"}), "`claims.ssp`: a key of another kind .ssp_preserves."),
    (lambda c: c.update(Positive_cfl=["0", "1"]), "`claims.Positive_cfl`: unknown key"),
])
def test_a_key_the_pin_does_not_read_for_the_kinds_of_the_spec(change, message):
    body = {"pde": {"flux": "a*u"}, "claims": {"positive_cfl": ["0", "1"]}}
    assert kerr(body, POSITIVE) == []
    change(body["claims"])
    errs = kerr(body, POSITIVE)
    assert len(errs) == 1 and re.search(message, errs[0])


def test_a_key_is_allowed_by_the_union_over_the_kinds_the_spec_is_used_for():
    body = {"claims": {"positive_cfl": ["0", "1"], "tvd_cfl": ["0", "1"]}}
    assert kerr(body, POSITIVE, "tvd_under_cfl") == [] and len(kerr(body, POSITIVE)) == 1 and len(kerr(body, "consistent")) == 2
    assert kerr(body) == []                                      # a spec no entry names is never run


def test_an_unknown_sub_key_and_an_unknown_top_level_field():
    ssp = {"claims": {"ssp": {"method": "ssprk33", "property": "tvd", "cfl": "1"}}}
    assert kerr(ssp, "ssp_preserves") == []
    ssp["claims"]["ssp"]["clf"] = "1"
    assert kerr(ssp, "ssp_preserves") == ["`claims.ssp.clf`: unknown key (at the pin a key that nothing reads is silently an absent key)"]
    # a sub-key of the block that another kind reads
    ent = {"claims": {"entropy_stability": {"cfl": "1", "eta": "u^2/2", "q": "u^3/3"}, "monotone_cfl": "1"}}
    assert kerr(ent, "entropy_stable_tadmor", "monotone_under_cfl") == []
    assert kerr({"claims": {"order": {"combined": 1, "spatial": 2}}}, "converges_order_p") == ["`claims.order.spatial`: unknown key "
                                                                                             "(at the pin a key that nothing reads is silently an absent key)"]
    # names under a key whose sub-keys the documents do not list are not judged (a `let` of a stated identity)
    ident = {"claims": {"stated_identity": {"form": "viscosity_form", "Q": "q0", "let": {"q0": "lam"}}}}
    assert kerr(ident, "stated_identity") == []
    for field in ("named_claim", "claim", "tests", "source"):
        errs = kerr({"name": "x", "pde": {}, "scheme": {}, "params": {}, "named_claims": [], "claims": {}, "test": {}, field: 1}, "consistent")
        assert errs == [f"`{field}`: unknown top-level field (the pin reads name, pde, scheme, params, named_claims, claims, test)"]


@pytest.mark.parametrize("key", RANGE_KEYS)
def test_a_range_with_lo_above_hi_is_refused_for_every_range_key_and_lo_equal_hi_is_not(key):
    # `godunov_order_barrier` (two keys, both optional) since the pin amendment of v4
    kind = next(k for k, v in K["kinds"].items() if key in v["ranges"] and len(v["keys"]) in (1, 2, 8))

    def body(value):
        if key.startswith("claims[]."):
            return {**STEP, "claims": [{"claim": kind, "lam": value}]}
        block, _, sub = key.removeprefix("claims.").partition(".")
        return {"claims": {block: {sub: value} if sub else value}}
    for ok in (["0", "1"], ["1/2", "1/2"], [0, 0], ["0.5", 1], ["1e-6", "1/10"]):
        assert kerr(body(ok), kind) == [], ok
    for lo, hi in (("1", "0"), ("1/2", "1/3"), (1, 0.5), ("0.11", "1/10")):
        errs = kerr(body([lo, hi]), kind)
        assert len(errs) == 1 and f"the range [{lo}, {hi}] has lo > hi" in errs[0] and "refused alike" in errs[0]
    # a bound that is no number, or a list of another length: not judged here (at the pin the check raises when it
    # reads the key, which the run scores SPEC_ERROR)
    for other in (["a", "1"], ["1"], "1", ["1", "0", "2"], [True, 0], ["1/0", "1"]):
        assert kerr(body(other), kind) == [], other
    neg = kerr(body(["-1", "1"]), kind)
    assert neg == (["`claims[0].lam`: the range [-1, 1] has lo < 0"] if key == "claims[].lam" else [])


@pytest.mark.parametrize("kind, claims, bad, good", [
    ("monotone_under_cfl", lambda v: {"monotone_cfl": v}, ("-1", "0", 0, "-1/2"), ("1", "1/2", 0.5)),
    ("entropy_stable_tadmor", lambda v: {"entropy_stability": {"cfl": v}}, ("-1", "0"), ("1",)),
    ("positive_depth_under_cfl", lambda v: {"riemann": {"g": "1", "cfl": v, "cases": [
        {"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/10"}]}}, ("-1", "0"), ("9/10",)),
    ("ssp_preserves", lambda v: {"ssp": {"method": "ssprk33", "property": "tvd", "cfl": v}}, ("-1", "-1/100"), ("0", "1")),
    ("tvd_limiter_class", lambda v: {"tvd_limiter_class": {"nu_max": v, "pieces": []}}, ("0", "-1"), ("1",)),
    ("ssp_class_preserves", lambda v: {"ssp_class": {"stages": 1, "c": v}}, ("0", "-2"), ("1", "1/3")),
])
def test_a_bound_of_the_wrong_sign_is_refused(kind, claims, bad, good):
    for v in good:
        assert kerr({"claims": claims(v)}, kind) == [], v
    for v in bad:
        errs = kerr({"claims": claims(v)}, kind)
        assert len(errs) == 1 and re.search(rf"`claims\.[a-z_.]+`: {v} is not a (positive|non-negative) number", errs[0]), (v, errs)
    assert kerr({"claims": claims("c")}, kind) == []            # no number: what it is at the pin


def test_all_errors_of_a_spec_are_listed():
    body = {"nmae": "x", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL + b*u0"},
            "claims": {"positive_cfl": ["1", "0"], "von_neuman_cfl": ["0", "1"], "ssp": {}, "monotone_cfl": "-1"}}
    errs = kerr(body, POSITIVE, "monotone_under_cfl") + L.symbol_errors(K, body, [POSITIVE], FAKE_VARIABLES)
    assert [e.split(":")[0] for e in errs] == ["`nmae`", "`claims.positive_cfl`", "`claims.von_neuman_cfl`", "`claims.ssp`",
                                              "`claims.monotone_cfl`", "`scheme.numerical_flux`"]


def test_the_key_rules_of_a_reconstruction_spec():
    assert kerr(STEP, "cell_average_max_principle") == [] and kerr(JS, ORDER) == []
    # the second known wrong VERIFIED of the pin: no hypotheses
    empty = {**STEP, "reconstruction": {**STEP["reconstruction"], "hypotheses": []}}
    assert kerr(empty, "cell_average_max_principle") == [
        "`reconstruction.hypotheses`: an empty list, where the key takes a non-empty list (the claim is a convex "
        "combination of the quantities it lists [with none the pin answers VERIFIED for any range of lam])"]
    no_eps = {**JS, "claims": [{"claim": ORDER, "p": 3, "regime": "generic"}]}
    assert kerr(no_eps, ORDER) == ["`claims[0].eps`: required with weights of kind `js`"]
    linear = {**JS, "reconstruction": {**JS["reconstruction"], "weights": {"kind": "linear", "d": ["1/3", "2/3"]}}}
    assert kerr({**linear, "claims": no_eps["claims"]}, ORDER) == []          # not read with linear weights
    critical = {**JS, "claims": [{**JS["claims"][0], "regime": "critical"}]}
    assert kerr(critical, ORDER) == ["`claims[0].n_cp`: required with the regime `critical`"]
    assert kerr({**JS, "claims": [{**JS["claims"][0], "regime": "critical", "n_cp": 1}]}, ORDER) == []
    # a claim name that is no kind of the layer (the pin answers UNKNOWN there)
    other = {**JS, "claims": [*JS["claims"], {"claim": "consistent_order_p", "p": 3}]}
    assert kerr(other, ORDER) == ["`claims[1].claim`: 'consistent_order_p' is no claim kind of the reconstruction layer (the pin "
                                  "answers UNKNOWN for it)"]
    # which entry answers the reader's claim: exactly one of each kind the bundle uses the spec for
    two = {**JS, "claims": JS["claims"] * 2}
    assert len(kerr(two, ORDER)) == 1 and "`claims`: 2 entries of the kind `reconstruction_order_p`" in kerr(two, ORDER)[0]
    none = kerr(JS, ORDER, "eno_sign_property")
    assert len(none) == 1 and "`claims`: 0 entries of the kind `eno_sign_property`" in none[0]
    # keys: an entry is held to its own kind, the `reconstruction` object to the kinds of the entries
    assert kerr({**STEP, "claims": [{**STEP["claims"][0], "c": "2"}]}, "cell_average_max_principle") == [
        "`claims[0].c`: a key of another kind (eno_jump_ratio_at_most); the pin reads it for none of the kinds this spec is "
        "used for (cell_average_max_principle)"]
    assert kerr({**STEP, "claims": [{**STEP["claims"][0], "lamda": ["0", "1"]}]}, "cell_average_max_principle")[0].startswith(
        "`claims[0].lamda`: unknown key")
    assert kerr({**STEP, "reconstruction": {**STEP["reconstruction"], "order": 2}}, "cell_average_max_principle")[0].startswith(
        "`reconstruction.order`: a key of another kind (eno_jump_ratio_at_most, eno_sign_property)")
    assert kerr({**JS, "reconstruction": {**JS["reconstruction"], "weights": {**JS["reconstruction"]["weights"], "eps": "0"}}},
                ORDER) == ["`reconstruction.weights.eps`: unknown key (at the pin a key that nothing reads is silently an absent key)"]
    assert kerr({**JS, "claims": [{**JS["claims"][0], "eps": {"c": "1e-6", "m": 0, "k": 1}}]}, ORDER)[0].startswith("`claims[0].eps.k`: unknown key")
    # what specs carry and nothing reads is allowed; another top-level field is not
    assert kerr({**JS, "name": "n", "kind": "k", "source": "s", "claims": [{**JS["claims"][0], "why": "w", "expect": "VERIFIED"}]}, ORDER) == []
    assert kerr({**JS, "named_claims": [ORDER]}, ORDER) == ["`named_claims`: unknown top-level field (the pin reads reconstruction, claims)"]
    # a spec serves kinds of one layer
    assert kerr(JS, ORDER, "consistent")[0].startswith("a spec serves kinds of one layer")


def test_an_undeclared_symbol_of_a_scheme_spec():
    def sym(body, kind="consistent"):
        return L.symbol_errors(K, body, [kind], FAKE_VARIABLES)
    ok = {"pde": {"flux": "a*u"}, "params": {"a": "1", "eps": "1/10"},
          "scheme": {"numerical_flux": "a*(uL + uR)/2 - eps*(uR - uL)/(2*lam)", "update": "u0 - a*lam*(u0 - um1)"}}
    assert sym(ok) == []
    assert sym({**ok, "scheme": {"numerical_flux": "a*uL + c*u0"}}) == [
        "`scheme.numerical_flux`: c, u0: no variable with a fixed meaning there (uL, uR, uLL, uRR), not `lam` and not a "
        "declared param"]
    assert sym({**ok, "params": {}})[0].startswith("`pde.flux`: a: no variable with a fixed meaning there (u)")
    assert len(sym({**ok, "params": {}})) == 3
    assert sym({**ok, "scheme": {"update": "u0 - nu*(uL - um1)"}}) == [
        "`scheme.update`: nu, uL: no variable with a fixed meaning there (um1, u0, up1, um2, up2), not `lam` and not a declared param"]
    # a system: the names of its components, and its declared parameters
    system = {"pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"], "parameters": {"g": "positive"}},
              "scheme": {"numerical_flux": ["(mL + mR)/2 - (hR - hL)/(2*lam)", "(mL^2/hL + g*hL^2/2 + mR^2/hR + g*hR^2/2)/2"]}}
    assert sym(system, "hyperbolic") == []
    assert sym({**system, "pde": {**system["pde"], "parameters": {}}}, "hyperbolic") == [
        "`pde.flux`: g: no variable with a fixed meaning there (h, m), not `lam` and not a declared param",
        "`scheme.numerical_flux`: g: no variable with a fixed meaning there (hL, hR, mL, mR), not `lam` and not a declared param"]
    assert sym({**system, "scheme": {"update": ["h0 - lam*(mp1 - mm1)/2", "u0"]}}, "hyperbolic") == [
        "`scheme.update`: u0: no variable with a fixed meaning there (hm1, h0, hp1, mm1, m0, mp1), not `lam` and not a declared param"]
    # a class spec has no expression; a reconstruction spec is not a scheme spec; an expression that does not parse
    # is the parse check's error
    assert sym({"claims": {}}) == [] and sym(JS, ORDER) == []

    def raises(text):
        raise ValueError(text)
    assert L.symbol_errors(K, ok, ["consistent"], raises) == []


def _fake_pin(calls: list) -> dict:
    """What pin_run reads of the pin, with a checker entry that records every call."""
    from types import SimpleNamespace as NS

    def check(spec):
        calls.append(spec)
        raise AssertionError("a check ran")
    return {"head": PIN, "root": Path("/nowhere"), "mod": Path("/nowhere/physverify/__init__.py"),
            "C": NS(CLAIMS={STABLE: (), POSITIVE: ()}), "reconstruction": NS(CLAIMS=(ORDER,), check=check),
            "schemes": NS(check=check), "expr": NS(parse=lambda t: t, variables=FAKE_VARIABLES),
            "bench": NS(_spec=lambda *a: {}), "ML": None, "store": {}, "lean_cert": None, "reconstruction_lean": None}


def test_a_spec_with_only_validation_errors_never_reaches_a_check(tmp_path):
    """pin_run with a recording checker entry: three specs, each with one kind of validation error and no parse
    error (a misspelt key, an empty range, an undeclared symbol), and a repaired spec that is still invalid."""
    reads = {"policy_sha256": POLICY_SHA, "reader": "reader",
             "items": [{"id": "x:01", "claims": [claim(), claim(**POSITIVITY)]}, {"id": "x:02", "claims": [claim()]}]}
    specs = {"misspelt": {**UPWIND, "claims": {"positiv_cfl": ["0", "1"]}},
             "empty": {**UPWIND, "claims": {"von_neumann_cfl": ["1", "0"]}},
             "symbol": {**UPWIND, "scheme": {"numerical_flux": "a*uL + c*uR"}, "claims": ONLY_STABLE}}
    b = {"reader": "r1", "specs": specs, "entries": [entry("x:01", 0, STABLE, "empty"), entry("x:01", 1, POSITIVE, "misspelt"),
                                                     entry("x:02", 0, STABLE, "symbol")]}
    pin = {"set": "s", "readers": {"r1": "readings.json"}, "specs": {"r1": "specs.json"}, "carry_rule": "rule.json",
           "spec_keys": "keys.json", "validation": {"r1": "validation.json"}, "specs_repaired": {"r1": "repaired.json"},
           "lean_store": "", "lean_store_key": "", "lean_store_carried": "", "lean_toolchain": "", "mathlib_rev": ""}
    for name, value in (("readings.json", reads), ("specs.json", b), ("rule.json", rule()), ("keys.json", K),
                        ("repaired.json", {"specs": {"empty": {**UPWIND, "claims": {"von_neumann_cfl": ["2", "1"]}}}})):
        put(tmp_path, name, value)
    calls: list = []
    P = _fake_pin(calls)
    job = {"root": str(tmp_path), "reader": "r1", "pin_sha256": "", "inputs": {
        "carry_rule": sha((tmp_path / "rule.json").read_bytes()), "spec_keys": sha((tmp_path / "keys.json").read_bytes()), "specs": ""}}
    val = L.pin_validate(P, pin, job)
    assert all(isinstance(v, list) and len(v) == 1 for v in val["specs"].values()) and calls == []
    assert [v[0].split(": ")[1] for _, v in sorted(val["specs"].items())] == ["`claims.von_neumann_cfl`", "`claims.positiv_cfl`",
                                                                             "`scheme.numerical_flux`"]
    put(tmp_path, "validation.json", val)
    out = L.pin_run(P, pin, job)
    assert calls == [] and out["groups"] == {} and out["fields"] == []
    assert [(k["named"], k["reason"]) for k in out["claims"]] == [(L.NOT_STATED, "spec-invalid")] * 3
    assert out["specs"] == {"first_draft": 3, "validation_errors": 3, "repaired": [], "invalid": ["empty", "misspelt", "symbol"],
                            "failed_at_run": []}
    # the control: the same run with a valid repair of one spec does reach the checker entry
    put(tmp_path, "repaired.json", {"specs": {"empty": {**UPWIND, "claims": ONLY_STABLE}}})
    out = L.pin_run(P, pin, job)
    assert len(calls) == 1 and out["specs"]["repaired"] == ["empty"]
    # another key file than the one the checks passed stops the run
    put(tmp_path, "keys.json", {**K, "about": "edited"})
    with pytest.raises(L.Stop, match="the key file is not the one the checks passed"):
        L.pin_run(P, pin, job)


def test_without_the_key_file_at_its_recorded_hash_no_spec_is_validated_and_nothing_is_run(tmp_path):
    root = validated(with_specs(tmp_path / "a", with_keys=False))
    got = check(root)
    assert "spec_keys" not in got and "is absent: no spec is validated and nothing is run without it" in got["notes"][0]
    for stage in ("validate", "run"):
        with pytest.raises(L.Refusal, match="spec_keys.json is absent: no spec is validated and nothing is run"):
            check(root, stage, "r1")
    with pytest.raises(L.Refusal, match="no spec is validated and nothing is run"):
        L.run(root, root / SET)
    assert not (root / SET / "verdicts_r1.json").exists()
    root = validated(with_specs(tmp_path / "b"))
    assert check(root, "run")["spec_keys"]["kinds"]
    put(root, KEYS, {**K, "about": "edited by hand"})
    with pytest.raises(L.Refusal, match="spec_keys.json does not have the sha256 recorded in benchmark/PREREG.md"):
        check(root, "run")
    assert "does not have the sha256 recorded" in check(root)["notes"][0]
    root = new_repo(tmp_path / "c")
    put(root, "benchmark/PREREG.md", prereg(root, sha((root / RULE).read_bytes()), None))
    commit(root, "no hash of the key file on record")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    with pytest.raises(L.Refusal, match="records no sha256 for the key file"):
        L.validate_specs(root, root / SET, "r1")
    assert not (root / SET / "specs_r1_validation.json").exists()


def test_the_command_of_the_key_file_compares_and_writes_only_when_asked(capsys):
    before = REAL_KEYS.read_bytes()
    assert L.main(["--spec-keys"]) == 0
    assert f"benchmark/later_readings/spec_keys.json: sha256 {sha(before)}" in capsys.readouterr().out
    assert REAL_KEYS.read_bytes() == before


# ---------------------------------------------------------------- the two pin files

def test_the_pin_is_a_file_or_the_one_pin_file_of_a_directory(tmp_path):
    with pytest.raises(L.Refusal, match="exactly one pin file"):
        L.pin_file(BENCH / "later_readings")                     # two pin files: the set must be named by its file
    with pytest.raises(L.Refusal, match="exactly one pin file"):
        L.pin_file(tmp_path)
    (tmp_path / "LATER_PIN.json").write_text("{}")
    assert L.pin_file(tmp_path) == L.pin_file(tmp_path / "LATER_PIN.json") == tmp_path / "LATER_PIN.json"
    with pytest.raises(L.Refusal, match="missing"):
        L.load_pin(tmp_path)


@pytest.mark.parametrize("d, name, tag", [("outside_v3", "REREAD_PIN.md", "v3"), ("outside_v4", "V4_PIN.md", "v4")])
def test_pin_files(d, name, tag):
    pin = L.load_pin(BENCH / "later_readings" / name)
    # nothing is added to the directory of a set before it is read: the pin, the view and the void files are elsewhere
    assert not (BENCH / d / name).exists()
    later = "benchmark/later_readings"
    assert all(str(Path(pin[k]).parent) == later for k in ("view", "void", "results", "accept", "carry_rule", "spec_keys"))
    assert pin["void"] == f"{later}/void" and pin["carry_rule"] == f"{later}/carry_rule.json"
    assert pin["spec_keys"] == f"{later}/spec_keys.json" and (ROOT / pin["spec_keys"]).is_file()
    assert (pin["set"], pin["checker_commit"], pin["primary"]) == (tag, PIN if tag == "v3" else V4_CHECKER, "r1")
    assert pin["readers"] == {r: f"{later}/readings_{tag}_{r}.json" for r in ("r1", "r2")}
    assert pin["view"] == f"{later}/view_{tag}.jsonl" and pin["reader_brief"] == f"{later}/reader_brief_{tag}.md"
    assert pin.get("after_record") == (f"{later}/RESULTS_v3.md" if tag == "v4" else None)
    assert ("NOT out-of-sample" in pin["label"]) == (tag == "v3")
    assert pin["items"] == f"benchmark/{d}/items.jsonl" and (ROOT / pin["items"]).is_file()
    store = json.loads((ROOT / pin["lean_store"]).read_text())
    assert "carried" in store and pin["lean_store_carried"] and len(store["theorems"]) == 686
    assert "686 theorem files" in pin["lean_store_carried"]
    rec = L.recorded_hashes(ROOT, pin)
    for p in (pin["policy"], *pin["frozen_files"], *pin["reader_files"], pin["reader_brief"], pin["accept"], pin["items"]):
        assert (ROOT / p).is_file() and rec[p] == sha((ROOT / p).read_bytes()), p
    # the rule file: scored only when it is there with the hash a follow-up line of section 11 records
    rule_file = ROOT / pin["carry_rule"]
    if rule_file.is_file() and pin["carry_rule"] in rec:
        assert L.load_rule(ROOT, pin, rec)["rows"]
    else:
        with pytest.raises(L.Refusal, match="nothing is scored"):
            L.load_rule(ROOT, pin, rec)
    # the key file: the same mechanism. Until a follow-up line records its sha256 no spec of the set is validated
    if pin["spec_keys"] in rec:
        assert L.load_spec_keys(ROOT, pin, rec)["kinds"]
    else:
        with pytest.raises(L.Refusal, match="records no sha256 for the key file .*: no spec is validated and nothing is run"):
            L.load_spec_keys(ROOT, pin, rec)


def test_a_follow_up_line_of_the_protocol_section_records_a_hash(tmp_path):
    (tmp_path / "P.md").write_text(
        "<!-- later-readings-hashes:begin -->\n- ours `a/b.py` `" + "1" * 64 + "`\n<!-- later-readings-hashes:end -->\n"
        "text `x/not.json` (sha256 `" + "9" * 64 + "`) outside the follow-up block counts for nothing\n"
        "<!-- later-readings-followup:begin -->\n- a date. Fixed by\n  `x/rule.json` (sha256\n  `" + "2" * 64 + "`), a table.\n"
        "- a later date: `x/rule.json` (sha256 `" + "3" * 64 + "`).\n<!-- later-readings-followup:end -->\n")
    assert L.recorded_hashes(tmp_path, {"hashes_in": "P.md"}) == {"a/b.py": "1" * 64, "x/rule.json": "3" * 64}


@needs_pin
@pytest.mark.parametrize("name, commit, digest", [("REREAD_PIN.md", PIN, "b89134dffe34"),
                                                  ("V4_PIN.md", V4_CHECKER, "0770f12f172c")])
def test_lean_key_at_the_pin_is_the_stores_key(name, commit, digest):
    """The store a pin names, read from the pin's own tree, has the key `lean_key(pin)`. v4: since the amendment of
    2026-12-01 the checker is the commit of main with the store of the real Lean run of the class kinds."""
    ML = _load("measure_lean_for_later", ROOT / "papers/scheme-claims/measure_lean.py")
    pin = L.load_pin(BENCH / "later_readings" / name)
    assert (pin["checker_commit"], pin["lean_store_key"]) == (commit, digest)
    assert pin["lean_store"] == f"papers/scheme-claims/lean_measured_key_{digest}.json"
    assert_on_history(commit)                      # skips only in a shallow clone
    store = json.loads(subprocess.run(["git", "show", f"{commit}:{pin['lean_store']}"], cwd=ROOT, check=True,
                                      capture_output=True, text=True).stdout)
    key = ML.lean_key(commit)
    assert key == store["key"]
    assert ML.key_digest(key) == pin["lean_store_key"]
    assert (key["lean_toolchain"], key["mathlib_rev"]) == (pin["lean_toolchain"], pin["mathlib_rev"])
    assert ("carried" in store) == bool(pin["lean_store_carried"])
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=ROOT, check=True)


def test_the_items_of_set_4_have_the_hash_of_the_protocol_section():
    """One sha256, the one section 11 prints for the file; the file is not parsed."""
    assert sha((BENCH / "outside_v4" / "items.jsonl").read_bytes()) == \
        "e09abaa11040790acd7d8678ff837d5d57badfcc22045ce684db0e2cda34d897"


# ---------------------------------------------------------------- what the runner and its page may not name

def _source_ids(doc: Path) -> set:
    """The first column of the tables whose first header is `source_id` or `id`."""
    out, inside = set(), False
    for line in doc.read_text().splitlines() if doc.is_file() else []:
        if not line.startswith("|"):
            inside = False
        elif re.match(r"^\| (source_id|id) \|", line):
            inside = True
        elif inside and (m := re.match(r"^\| `([^`]+)` \|", line)):
            out.add(m[1])
    return out


def names_of_the_outside_sets() -> set:
    """Every source id, item id and spec file name of the four outside sets. Sets 1 to 3: the first column of the
    tables of SOURCES.md and FROZEN.md, the ids of the item files, the files under `specs`. Set 4: the table of
    its freeze record only; its items are not opened."""
    names = set()
    for d in ("outside", "outside_v2", "outside_v3", "outside_v4"):
        for doc in ("FROZEN.md",) if d == "outside_v4" else ("FROZEN.md", "SOURCES.md"):
            names |= _source_ids(BENCH / d / doc)
        if d != "outside_v4":
            for line in (BENCH / d / "items.jsonl").read_text().splitlines():
                item = json.loads(line)
                names |= {item["id"], item["source_id"]}
            for p in (BENCH / d).glob("*specs*/**/*"):
                if p.is_file():
                    names |= {p.name, p.stem}
    return names


def test_the_runner_and_its_page_name_no_item_no_source_and_no_spec_file_of_an_outside_set():
    names = names_of_the_outside_sets()
    assert len(names) > 400 and "yee_1989_tvd_tm" in names and "upwind-advection" in names
    assert len(_source_ids(BENCH / "outside_v4" / "FROZEN.md")) == 10            # the ten sources of set 4
    for doc in ("run_later.py", "LATER_RUNNER.md"):
        text = (BENCH / doc).read_text()
        found = sorted(n for n in names if re.search(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", text))
        assert not found, (doc, found)
