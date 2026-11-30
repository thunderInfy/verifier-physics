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

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load("run_later_under_test", BENCH / "run_later.py")
PIN = "dbcf669ff824acfeb90a216455cb9177e3748dd7"
SET = "benchmark/setx"
RULE = f"{SET}/carry_rule.json"
# set-3 items (scored long ago): ids and expected values only; the synthetic readings below do not read them
IDS = ["ranocha_etal_2020_rrk_entropy:03", "ranocha_etal_2020_rrk_entropy:04", "ranocha_etal_2020_rrk_entropy:13",
       "osher_chakravarthy_1983_entropy:01", "yee_1989_tvd_tm:01", "yee_1989_tvd_tm:02",
       "jiang_shu_1993_dg_cell_entropy:02", "osher_chakravarthy_1983_entropy:06"]
A, B, C, D, E, F, G, H = IDS
V, R = "VERIFIED", "REFUTED"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def have_pin() -> bool:
    return subprocess.run(["git", "cat-file", "-e", PIN + "^{commit}"], cwd=ROOT, capture_output=True).returncode == 0


needs_pin = pytest.mark.skipif(not have_pin(), reason="the pin commit is not in this checkout (shallow clone)")


# ---------------------------------------------------------------- a synthetic rule file

CLASSES = {"scheme": {"universal": "universal", "existential": "existential", "single": "fixed"},
           "cfl": {"universal_range": "universal", "unconditional": "universal", "existential_bound": "existential_bound",
                   "some_value": "existential", "fixed": "fixed", "not_applicable": "fixed", "unstated": "neither"},
           "params": {"universal": "universal", "listed": "universal", "existential": "existential", "none": "fixed"},
           "data": {"universal": "universal", "restricted": "universal", "specific": "fixed", "not_applicable": "fixed"}}
RELATIONS, SPEC_CFL = ("same", "narrowed", "widened", "incomparable"), ("range", "value")     # the rule file's, not the runner's
GOOD = {"universal": {"narrowed": R, "widened": V}, "existential": {"narrowed": V, "widened": R},
        "existential_bound": {"narrowed": V, "widened": V}}


def _passes(cls: str, relation: str, verdict: str):
    """The synthetic rule (made for these tests; it is not the protocol's): None marks an input error."""
    if cls == "fixed":
        return True if relation == "same" else None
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
                assert "input error" in str(ex) and relation != "same" and "fixed" in str(ex)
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
    hit = [x for x in r["rows"] if all(x[k] == key[k] for k in key) and x["class"] == "fixed"]
    assert len(hit) == 1
    r["rows"].remove(hit[0])
    with pytest.raises(L.RuleError, match=r'0 rows of the rule file match .*"slot": "params".*"class": "fixed"'):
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
    entry_ = {"id": "x:01", "claim": 0, "kind": "k", "spec": "s",
              "relations": {"alone": rel(), "with_hypotheses": rel(scheme="narrowed")}}
    errs = L.rule_input_errors(r, {"entries": [entry_]}, reads)
    assert len(errs) == 2 and all(e.startswith("x:01 claim 0, field with_hypotheses: input error at") for e in errs)
    entry_["relations"]["with_hypotheses"] = rel()
    assert L.rule_input_errors(r, {"entries": [entry_]}, reads) == []


def test_a_spec_for_a_claim_of_a_direction_the_file_does_not_score_is_an_input_error():
    r = rule()
    reads = {"items": [{"id": "x:02", "claims": [dict(q(), direction="necessary"), q()]}]}
    relations = {"alone": rel(), "with_hypotheses": rel()}
    entries = [{"id": "x:02", "claim": i, "kind": "k", "spec": "s", "relations": relations} for i in (0, 1)]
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
    r["classes"]["cfl"]["not_applicable"] = "not_applicable"                  # a class the first version did not have
    r["spec_cfl"] = [*r["spec_cfl"], "some_bound"]
    for pol, v in itertools.product(("positive", "negative"), (V, R)):
        r["rows"] += [{"polarity": pol, "slot": "cfl", "class": "not_applicable", "relation": "same", "spec_cfl": "any",
                       "verdict": v, "passes": True, "why": "synthetic: no CFL number in the claim"},
                      {"polarity": pol, "slot": "cfl", "class": "existential_bound", "relation": "same",
                       "spec_cfl": "some_bound", "verdict": v, "passes": v == V, "why": "synthetic"}]
    assert L.rule_errors(r) == []
    got, used = L.carry(r, q(scheme="single", cfl="not_applicable"), rel(spec_cfl="some_bound"), R)
    assert got == R and (used["cfl"]["class"], used["cfl"]["spec_cfl"]) == ("not_applicable", "some_bound")
    c = q(scheme="single", cfl="existential_bound")
    assert L.carry(r, c, rel(spec_cfl="some_bound"), V)[0] == V and L.carry(r, c, rel(spec_cfl="some_bound"), R)[0] == L.NOT_PASSED
    # a name a spec record uses that the file does not list is refused by name; so is a listed one without a row
    reads = {"items": [{"id": "x:04", "claims": [c]}]}
    e = {"id": "x:04", "claim": 0, "kind": "k", "spec": "s",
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
    assert f([R, L.NOT_RULED], 2) == L.NOT_RULED and f([V, L.LOOKUP_ERROR], 2) == L.LOOKUP_ERROR
    assert [L.score(e, v) for e, v in (("TRUE", V), ("FALSE", V), ("TRUE", R), ("FALSE", R), ("UNSURE", R),
                                       ("TRUE", None), ("TRUE", L.NOT_RULED), ("FALSE", "SPEC_ERROR"))] == [
        "MATCH", "WRONG", "WRONG", "MATCH", "UNSCORED", "GAP", "NOT_RULED", "SPEC_ERROR"]


def test_what_a_run_keeps_of_a_claim_and_what_a_failed_lookup_does():
    r, relations = rule(), {"alone": rel(cfl="narrowed"), "with_hypotheses": rel()}
    c = q(scheme="single", cfl="unstated")
    got = L.as_printed(r, c, relations, V, True, "x:03 claim 0")
    assert got["printed"] == {"alone": L.NOT_PASSED, "with_hypotheses": L.NOT_RULED}        # the item has hypotheses
    assert got["sensitivity"] == {"alone": V, "with_hypotheses": L.NOT_RULED}
    assert got["not_ruled"] == {"with_hypotheses": "hypotheses_field"} and set(got["rows"]["printed"]) == {"alone"}
    assert L.as_printed(r, c, relations, V, False, "x")["printed"] == {"alone": L.NOT_PASSED, "with_hypotheses": L.NOT_PASSED}
    # a sensitivity lookup that hits an input-error row is recorded, and does not stop the run
    r["sensitivity"][0]["class"] = "fixed"
    got = L.as_printed(r, c, relations, V, False, "x:03 claim 0")
    assert (got["printed"]["alone"], got["sensitivity"]["alone"]) == (L.NOT_PASSED, L.LOOKUP_ERROR)
    assert "input error" in got["rows"]["sensitivity"]["alone"]["error"]
    assert L.score("TRUE", L.field_verdict([L.LOOKUP_ERROR], 1)) == "LOOKUP_ERROR"
    # the same failure in the lookup that gives the endpoint stops the run, with the item id
    with pytest.raises(L.Stop, match="x:03 claim 0, field alone: input error at"):
        L.as_printed(rule(), q(scheme="single"), {"alone": rel(scheme="widened"), "with_hypotheses": rel()}, V, False,
                     "x:03 claim 0")
    with pytest.raises(L.Stop, match="x:03 claim 0, field alone: the verdict word 'PROBABLY' is in neither"):
        L.as_printed(rule(), q(), relations, "PROBABLY", False, "x:03 claim 0")


def test_the_fields_the_record_does_not_determine_are_not_scored():
    plain, ctx = q(), dict(q(), hypotheses=["context_hypotheses"])
    assert L.unruled("alone", plain, True) is None and L.unruled("alone", plain, False) is None
    assert L.unruled("with_hypotheses", plain, False) is None
    assert L.unruled("with_hypotheses", plain, True) == "hypotheses_field"
    assert L.unruled("alone", ctx, False) == "context_hypotheses" and L.unruled("with_hypotheses", ctx, False) is None
    assert set(L.UNRULED) == {("with_hypotheses", "hypotheses_field"), ("alone", "context_hypotheses")}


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
SPECS = {"class": json.loads((BENCH / "outside_v3" / "specs" / "three-point-monotone-flux-class.json").read_text()),
         "upwind": UPWIND,
         # the same scheme with a positivity range no committed spec has: its Lean theorem is in no store
         "upwind-half": {**UPWIND, "claims": {**UPWIND["claims"], "positive_cfl": ["0", "1/2"]}},
         "upwind-wide": {**UPWIND, "scheme": {"numerical_flux": "a*uL +"}, "claims": {"von_neumann_cfl": ["0", "2"]}},
         "broken": {**UPWIND, "pde": {"flux": "a*(u"}},
         # passes parse-only validation and fails when it is run: a key the check needs is not there
         "fails-at-run": {**UPWIND, "scheme": {}},
         "weno3": {**WENO3, "claims": WENO3["claims"][:1]}}
WIDE_REPAIRED = {**UPWIND, "claims": {"von_neumann_cfl": ["0", "2"]}}
STABLE, POSITIVE, TVD_CLASS = "von_neumann_stable_under_cfl", "positive_under_cfl", "tvd_monotone_class"
ORDER = "reconstruction_order_p"


def entry(i, c, kind, spec=None, reason=None, alone=None, with_hypotheses=None) -> dict:
    if reason:
        return {"id": i, "claim": c, "kind": kind, "reason": reason}
    return {"id": i, "claim": c, "kind": kind, "spec": spec,
            "relations": {"alone": alone or rel(), "with_hypotheses": with_hypotheses or alone or rel()}}


def bundle(root: Path, reader: str = "r1") -> dict:
    entries = [entry(A, 0, TVD_CLASS, "class"),
               entry(B, 0, STABLE, "upwind", alone=rel(cfl="narrowed")),
               entry(B, 1, POSITIVE, "upwind-half"),
               entry(C, 0, STABLE, "upwind-wide", alone=rel(cfl="widened")),
               entry(D, 0, TVD_CLASS, "class", alone=rel(scheme="narrowed"), with_hypotheses=rel()),
               entry(F, 1, STABLE, "fails-at-run"),
               entry(G, 0, STABLE, "broken"),
               entry(G, 1, POSITIVE, reason="no-formula-in-item"),
               entry(H, 0, ORDER, "weno3")]
    if reader == "r2":                                           # the second reader gave B one claim
        entries = [e for e in entries if (e["id"], e["claim"]) != (B, 1)]
    return {"reader": reader, "readings_sha256": sha((root / f"{SET}/readings_{reader}.json").read_bytes()),
            "entries": entries, "specs": copy.deepcopy(SPECS)}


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


def prereg(root: Path, rule_sha: str | None) -> str:
    """The protocol file of the synthetic set: the hash block, and a follow-up line that records the rule file."""
    block = "".join(f"- reader `{p}` `{sha((root / p).read_bytes())}`\n" for p in HASHED)
    follow = f"- a date. The rule is `{RULE}` (sha256\n  `{rule_sha}`), a table.\n" if rule_sha else "- nothing yet\n"
    return ("<!-- later-readings-hashes:begin -->\n" + block + "<!-- later-readings-hashes:end -->\n"
            "<!-- later-readings-followup:begin -->\n" + follow + "<!-- later-readings-followup:end -->\n")


def new_repo(root: Path, with_rule: bool = True, **pin_over) -> Path:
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
    put(root, "benchmark/PREREG.md", prereg(root, sha((root / RULE).read_bytes()) if with_rule else None))
    real = L.load_pin(BENCH / "later_readings" / "V4_PIN.md")
    put(root, f"{SET}/LATER_PIN.json", {
        **{k: real[k] for k in ("checker_commit", "lean_toolchain", "mathlib_rev", "lean_store", "lean_store_key",
                                "lean_store_carried")},
        "set": "setx", "label": "a synthetic set", "items": f"{SET}/items.jsonl", "view": f"{SET}/view.jsonl",
        "known_false": f"{SET}/known_false.jsonl", "policy": "benchmark/READING_POLICY.md",
        "readers": {"r1": f"{SET}/readings_r1.json", "r2": f"{SET}/readings_r2.json"}, "primary": "r1",
        "reader_files": READER_FILES, "reader_brief": f"{SET}/brief.md",
        "frozen_files": ["benchmark/reading_layer_b.py", "physverify/claimkinds.py"], "accept": ACCEPT,
        "carry_rule": RULE, "hashes_in": "benchmark/PREREG.md", "void": f"{SET}/void",
        "specs": {"r1": f"{SET}/specs_r1.json", "r2": f"{SET}/specs_r2.json"},
        "specs_repaired": {"r1": f"{SET}/specs_r1_repaired.json", "r2": f"{SET}/specs_r2_repaired.json"},
        "validation": {"r1": f"{SET}/specs_r1_validation.json", "r2": f"{SET}/specs_r2_validation.json"},
        "verdicts": {"r1": f"{SET}/verdicts_r1.json", "r2": f"{SET}/verdicts_r2.json"},
        "results": f"{SET}/RESULTS.md", **pin_over})
    commit(root, "the set and its pin")
    return root


def deliver(root: Path, rel_: str, value, reader_session: bool = False, **over) -> None:
    """A sealed session's output with its manifest, in one commit."""
    put(root, rel_, value)
    m = {"output_sha256": sha((root / rel_).read_bytes()), "model": "m", "effort": "e", "tool_calls": 3,
         "tool_calls_naming_outside_paths": 0, "files": []}
    if reader_session:
        m["files"] = [{"from": "main", "path": "/work/" + p, "sha256": sha((root / p).read_bytes())} for p in READER_FILES]
        m["prompt_sha256"] = sha((root / SET / "brief.md").read_bytes())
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
            "specs": {**{n: L.OK for n in SPECS}, "upwind-wide": "error: x", "broken": "error: y", **status}}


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
    (lambda m: m["files"].append({"path": "/work/benchmark/reading_layer_b.py", "sha256": "0" * 64}),
     "the session was given .*reading_layer_b.py.*the allowed list is"),
    (lambda m: m["files"].pop(), "the allowed list is"),
    (lambda m: m["files"][0].update(sha256="0" * 64), "READING_POLICY.md does not have the recorded sha256"),
    (lambda m: m.update(prompt_sha256="0" * 64), "prompt does not have the recorded sha256 of the brief"),
    (lambda m: m.pop("prompt_sha256"), "its manifest records no prompt_sha256"),
    (lambda m: m.update(brief_sha256="0" * 64), "brief_sha256 of its manifest is not the recorded sha256 of the brief"),
])
def test_refuses_a_session_given_anything_but_the_allowed_files(tmp_path, change, message):
    root = with_readings(tmp_path / "r")
    edit_manifest(root, f"{SET}/readings_r1.json", change)
    with pytest.raises(L.Refusal, match=message):
        check(root)


def test_the_brief_is_checked_by_brief_sha256_when_a_manifest_has_it_and_the_two_prompts_must_be_equal(tmp_path):
    """The manifest's format is about to change: with `brief_sha256` the prompt is no longer the brief alone, and
    fields the runner does not read (`owner`, `team`, a log name) are not required and not looked at."""
    brief = sha(b"a prompt that wraps the brief")
    root = new_repo(tmp_path / "r")
    new = dict(brief_sha256=sha(b"Read the items.\n"), prompt_sha256=brief, team="t", session_log="a.jsonl")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True, **new)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True, **new)
    assert set(check(root)["readings"]) == {"r1", "r2"}
    root = new_repo(tmp_path / "s")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True, **new)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True,
            **{**new, "prompt_sha256": "1" * 64})
    with pytest.raises(L.Refusal, match="the manifests of the two readers do not record the same prompt_sha256"):
        check(root)
    assert "owner" not in L.MANIFEST_FIELDS and "brief_sha256" in L.MANIFEST_FIELDS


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
    put(root, "benchmark/PREREG.md", prereg(root, None))
    commit(root, "no hash on record")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    assert "records no sha256 for the rule file" in check(root)["notes"][0]


def test_refuses_to_score_with_a_rule_file_that_cannot_be_used(tmp_path):
    root = new_repo(tmp_path / "r")
    r = rule()
    r["carries_nothing"].append(V)
    put(root, RULE, r)
    put(root, "benchmark/PREREG.md", prereg(root, sha((root / RULE).read_bytes())))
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
    (lambda b: b["entries"][0].update(fields=["alone"]), "has the keys id, claim, kind, spec, relations and no other"),
    (lambda b: b["entries"][0].update(narrows=False), "has the keys id, claim, kind, spec, relations and no other"),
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
    (lambda b: b.update(readings_sha256="0" * 64), "readings_sha256 is not the sha256 of the readings file"),
])
def test_refuses_a_bundle_that_breaks_a_rule_of_the_bundle(tmp_path, change, message):
    with pytest.raises(L.Refusal, match=message):
        check(with_specs(tmp_path / "r", change, both=False))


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


def test_one_repair_round_and_only_of_specs_that_did_not_parse(tmp_path):
    root = validated(with_specs(tmp_path / "r"))
    assert check(root, "run")["repaired"] == {}
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    assert set(check(root, "run")["repaired"]) == {"r1"}
    # a second round: the repair bundle gets a second commit
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED, "broken": UPWIND}))
    with pytest.raises(L.Refusal, match="there is one repair round"):
        check(root, "run")


def test_refuses_a_repaired_spec_whose_first_draft_parsed(tmp_path):
    """A spec that parsed gets no repair, also when it will fail at the run (`fails-at-run` here)."""
    root = validated(with_specs(tmp_path / "r"))
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"fails-at-run": UPWIND, "other": UPWIND}))
    with pytest.raises(L.Refusal, match="repaired spec 'fails-at-run': its first draft parsed") as err:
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
    """The whole order once: readings, specs of both readers, parse-only validation at the pin, one repair (of
    reader r1's bundle only), the run, the page."""
    if not have_pin():
        pytest.skip("the pin commit is not in this checkout (shallow clone)")
    root = with_specs(tmp_path_factory.mktemp("later") / "r")
    val = {r: json.loads((root / L.validate_specs(root, root / SET, r)).read_text()) for r in ("r1", "r2")}
    commit(root, "validation")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    seconds = L.run(root, root / SET)
    return {"root": root, "validation": val["r1"], "seconds": seconds,
            "v": json.loads((root / SET / "verdicts_r1.json").read_text()),
            "v2": json.loads((root / SET / "verdicts_r2.json").read_text())}


def test_validation_is_parse_only_and_names_the_two_broken_specs(scored):
    val = scored["validation"]
    assert {n: s == L.OK for n, s in val["specs"].items()} == {
        "class": True, "upwind": True, "upwind-half": True, "upwind-wide": False, "broken": False,
        "fails-at-run": True, "weno3": True}                     # a wrong variable name is not a parse error
    assert all(s.startswith("error: ") for s in val["specs"].values() if s != L.OK)
    assert val["checker_commit"] == PIN and "groups" not in val and "fields" not in val


def test_the_run_came_from_the_pin_and_from_nowhere_else(scored):
    v = scored["v"]
    assert v["checker_commit"] == PIN
    assert Path(v["checker_root"]) in Path(v["physverify_file"]).parents
    assert ROOT not in Path(v["physverify_file"]).parents and not Path(v["checker_root"]).exists()
    assert v["lean_store_key"] == "b89134dffe34" and v["timeout"] is None
    assert v["inputs"]["carry_rule"] == sha((scored["root"] / RULE).read_bytes())
    assert v["unruled"] == [list(u) for u in L.UNRULED]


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
    # the two fields have their own relations; item D has a hypothesis in its view, so `with_hypotheses` is not
    # scored at all, whatever the relation says
    assert by[D, 0]["printed"] == {"alone": L.NOT_PASSED, "with_hypotheses": L.NOT_RULED}
    assert by[D, 0]["not_ruled"] == {"with_hypotheses": "hypotheses_field"}
    assert "with_hypotheses" not in by[D, 0]["rows"]["printed"]
    # a spec that parsed and failed at the run: its own word, no lookup, no repair
    assert (by[F, 1]["named"], by[F, 1]["printed"], by[F, 1]["rows"]["printed"]) == ("SPEC_ERROR", both("SPEC_ERROR"), both({}))
    assert scored["v"]["specs"]["failed_at_run"] == ["fails-at-run"]
    # a kind of the reconstruction layer, run by reconstruction.check; its Lean identities are in the store
    assert (by[H, 0]["kind"], by[H, 0]["named"], by[H, 0]["printed"]) == (ORDER, V, both(V))
    assert by[H, 0]["lean"] == "kernel-checked" and scored["v"]["groups"]["weno3"]["_theorems"]["not_measured"] == 0
    assert (by[F, 0]["named"], by[F, 0]["why"]) == (L.NO_KIND, "existential_scheme")
    assert (by[G, 1]["named"], by[G, 1]["reason"]) == (L.NOT_STATED, "no-formula-in-item")
    assert (by[G, 0]["named"], by[G, 0]["reason"]) == (L.NOT_STATED, "spec-invalid")           # never run
    assert "broken" not in scored["v"]["groups"] and scored["v"]["specs"]["invalid"] == ["broken"]
    assert scored["v"]["specs"]["repaired"] == ["upwind-wide"] and scored["v"]["specs"]["parse_errors"] == 2
    assert scored["v"]["specs"]["first_draft"] == 7
    # reader r2's bundle had no repair: the spec that did not parse is never run
    assert scored["v2"]["specs"]["invalid"] == ["broken", "upwind-wide"]
    assert all(k["sensitivity"] == k["printed"] for k in by.values() if "printed" in k)        # no cfl `unstated` was run


def test_field_verdicts_are_the_conjunction_and_both_fields_come_from_one_checker_verdict(scored):
    by = {(r["id"], r["field"]): r for r in scored["v"]["fields"]}
    assert set(i for i, _ in by) == {A, B, C, D, F, H}                           # E a reason code, G never run
    assert (by[A, "alone"]["printed"], by[A, "with_hypotheses"]["printed"]) == (V, V)
    assert by[B, "alone"]["printed"] == L.UNDECIDED and by[B, "alone"]["special"] == V
    assert (by[D, "alone"]["printed"], by[D, "with_hypotheses"]["printed"]) == (L.UNDECIDED, L.NOT_RULED)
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
    for i, f, verdict in ((B, "alone", "GAP"), (D, "alone", "GAP"), (D, "with_hypotheses", "NOT_RULED"),
                          (F, "alone", "SPEC_ERROR"), (G, "alone", "GAP")):
        assert sc[i, f] == (verdict if exp[i][f] in ("TRUE", "FALSE") else "UNSCORED"), (i, f)
    t = x["printed"]
    assert (t["decided"], t["MATCH"], t["WRONG"], t["stated"]) == (5, 4, 1, 6)
    assert sum(t[s] for s in L.SCORES) == 16 and c["scorable"] == 16 - t["UNSCORED"] == 11
    assert x["sensitivity"]["scores"] == sc
    # on a special case: the checker's own decisive answers, whatever the relations say
    assert x["special"]["decided"] > t["decided"] and x["special"]["NOT_RULED"] == 0
    assert list(c["readers"]) == ["r1", "r2"] and c["readers"]["r2"]["printed"]["WRONG"] == 0
    assert c["agreement"]["compare"]["n_items"] == 8
    assert c["agreement"]["compare"]["sets"]["all"]["full"]["full_form"]["n_agree"] == 7       # the readers differ on B


def test_the_page_is_the_rendering_of_the_verdict_files(scored):
    root = scored["root"]
    page = (root / SET / "RESULTS.md").read_text()
    assert page == L.render(root, root / SET)
    assert "**a synthetic set**" in page
    assert "**5 of 11 fields with an expected value TRUE or FALSE are decided as printed: 4 match, 1 wrong.**" in page
    assert f"WRONG fields of r1, not classed by the runner (checker or reading): `{C}` alone." in page
    assert "Reader r2, beside it and not the endpoint: " in page and "repaired in the one repair round: 1" in page
    assert "specs that parsed and failed at the run (SPEC_ERROR, no repair): 1; claims they leave without a verdict: 1" in page
    assert "cfl `unstated` given the class `existential_bound`" in page
    n = L.compute(root, root / SET)["readers"]["r1"]["printed"]["NOT_RULED"]
    assert (f"**NOT FINAL: {n} of these fields are not scored (NOT_RULED).**" in page) == (n > 0)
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
    assert all(str(Path(pin[k]).parent) == later for k in ("view", "void", "results", "accept", "carry_rule"))
    assert pin["void"] == f"{later}/void" and pin["carry_rule"] == f"{later}/carry_rule.json"
    assert (pin["set"], pin["checker_commit"], pin["primary"]) == (tag, PIN, "r1")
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


def test_a_follow_up_line_of_the_protocol_section_records_a_hash(tmp_path):
    (tmp_path / "P.md").write_text(
        "<!-- later-readings-hashes:begin -->\n- ours `a/b.py` `" + "1" * 64 + "`\n<!-- later-readings-hashes:end -->\n"
        "text `x/not.json` (sha256 `" + "9" * 64 + "`) outside the follow-up block counts for nothing\n"
        "<!-- later-readings-followup:begin -->\n- a date. Fixed by\n  `x/rule.json` (sha256\n  `" + "2" * 64 + "`), a table.\n"
        "- a later date: `x/rule.json` (sha256 `" + "3" * 64 + "`).\n<!-- later-readings-followup:end -->\n")
    assert L.recorded_hashes(tmp_path, {"hashes_in": "P.md"}) == {"a/b.py": "1" * 64, "x/rule.json": "3" * 64}


@needs_pin
def test_lean_key_at_the_pin_is_the_stores_key():
    ML = _load("measure_lean_for_later", ROOT / "papers/scheme-claims/measure_lean.py")
    pin, same = L.load_pin(BENCH / "later_readings" / "V4_PIN.md"), ("checker_commit", "lean_toolchain", "mathlib_rev", "lean_store",
                                                   "lean_store_key", "lean_store_carried")
    assert [pin[k] for k in same] == [L.load_pin(BENCH / "later_readings" / "REREAD_PIN.md")[k] for k in same]
    store = json.loads(subprocess.run(["git", "show", f"{PIN}:{pin['lean_store']}"], cwd=ROOT, check=True,
                                      capture_output=True, text=True).stdout)
    key = ML.lean_key(PIN)
    assert key == store["key"]
    assert ML.key_digest(key) == pin["lean_store_key"]
    assert (key["lean_toolchain"], key["mathlib_rev"]) == (pin["lean_toolchain"], pin["mathlib_rev"])
    subprocess.run(["git", "merge-base", "--is-ancestor", PIN, "HEAD"], cwd=ROOT, check=True)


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
