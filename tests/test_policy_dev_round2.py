"""The round-2 scorer (benchmark/policy_dev/score_round2.py) and what section 9 of the prereg freezes.

The scorer is tested on SYNTHETIC readings only (ids `synthetic:NN`, claims that read nothing). The frozen
hashes, the round-1 record and the total order of `item_form` are checked against the committed files.
"""

import copy
import hashlib
import importlib.util
import json
import re
import subprocess
import tempfile
from pathlib import Path

import pytest

import conftest

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
D = BENCH / "policy_dev"
PREREG = BENCH / "READING_POLICY_PREREG.md"

# The policy as committed in the revision of 2026-11-29. It is not edited again until round 2 is scored.
POLICY_SHA256 = "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0"
# The round-1 record, as compare.py wrote it on 2026-11-28. Byte-identical for ever.
ROUND1_RECORD = {
    "agreement.json": "082897b124a6318ac997371dddcd55311f5561f99d9081ebbdb8e7a78d54f533",
    "agreement_report.md": "b7c3b2ca68f2b22f1cecd85bfb1d91f34b5e2056c01c577e531c8ee40f44a5b0",
    "readings_a1.json": "2f75a9673ef27d41e70bd600c35d9e91ba88b17e223477035a6a580d93370bdb",
    "readings_a2.json": "c70482fc23253b0e068b9d867c7fbae4bacf2c813432f3b0b7803f4501de6327",
}
# The commit of main the round-2 scorer ran at, and its child, which committed the record (see the docstring of
# test_the_four_scorer_files_have_the_recorded_hashes for how we know).
SCORED_COMMIT = "693daff646066e1f9e8b208f79104b32bbd37dd9"
SCORE_COMMIT = "369ed42c494468b629f8e319c7f9ba71dfd9feab"
NEW_EXAMPLES = ["fjordholm_mishra_tadmor_2012_tecno:09", "gottlieb_shu_1998_tvdrk:04", "harten_1982_highres:11",
                "jiang_shu_1995_weno:03", "mfa_oslo_notes:20", "zhang_shu_2010_maxprinciple:13"]
assert (SCORED_COMMIT, SCORE_COMMIT) == (conftest.SCORED_COMMIT, conftest.SCORE_COMMIT)   # what `scored_tree` exports


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sc = _load("policy_dev_score_round2", D / "score_round2.py")
cmp, S = sc.cmp, sc.schema
PINNED = cmp.pinned_policy_hash()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------ synthetic claims

BASE = {
    "scope": "class", "class_family": "conservative_scheme", "instance_name": None,
    "class_params": {"time": "explicit", "problem": "scalar_conservation_law", "dimension": 1, "points": 3},
    "property": "tvd", "property_params": {},
    "quantifier": {"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
    "polarity": "positive", "direction": "sufficient", "hypotheses": ["cfl_bound"],
    "alternative": [], "sub_checks": [],
}


def claim(**changes):
    c = copy.deepcopy(BASE)
    for k, v in changes.items():
        if isinstance(v, dict) and isinstance(c.get(k), dict) and k != "property_params":
            c[k].update(v)
        else:
            c[k] = v
    return c


KIND = claim()                                             # a row of the layer-B table matches
KIND_OTHER_HYP = claim(hypotheses=["cfl_bound", "premise:monotone"], quantifier={"params": "universal"},
                       alternative=[{"tie": "unlisted", "changes": {"polarity": "negative"}}])
NO_ROW = claim(class_family="general_scheme")              # a miss, why = no_row
# a miss, why = existential_scheme. Since the rows for v4 (2026-12-01) an existential claim of a class row gets the
# kind's existential form (benchmark/reading_layer_b.py, EXISTENTIAL), so the miss is about a family no row names
EXISTENTIAL = claim(class_family="general_scheme", quantifier={"scheme": "existential"})
NECESSARY = claim(direction="necessary")                   # a miss, why = direction
MONO = claim(property="monotone")                          # another miss with no row, another property


def form(*claims):
    return {"claims": list(claims)}


def reason(code="not-checkable"):
    return {"reason": code, "note": "synthetic"}


def iform(body):
    return S.item_form({"id": "x", **body})


def test_the_synthetic_claims_are_valid_and_look_up_as_intended():
    for c in (KIND, KIND_OTHER_HYP, NO_ROW, EXISTENTIAL, NECESSARY, MONO):
        assert S.validate_claim(c) == []
    assert sc.layer_b.lookup(KIND)["kind"] not in sc.MISSING_KINDS
    assert sc.layer_b.lookup(KIND) == sc.layer_b.lookup(KIND_OTHER_HYP)
    whys = [sc.layer_b.lookup(c)["why"] for c in (NO_ROW, EXISTENTIAL, NECESSARY, MONO)]
    assert whys == ["no_row", "existential_scheme", "direction", "no_row"]


# ------------------------------------------------------------------ secondary endpoint, case by case

def test_secondary_equal_numbers_of_claims():
    assert sc.secondary_item(iform(form(KIND)), iform(form(KIND))) == ["agree_kind"]
    # the lookup never reads hypotheses, alternative or quantifier.params: these two forms differ, the entries do not
    assert iform(form(KIND)) != iform(form(KIND_OTHER_HYP))
    assert sc.secondary_item(iform(form(KIND)), iform(form(KIND_OTHER_HYP))) == ["agree_kind"]
    assert sc.secondary_item(iform(form(NO_ROW)), iform(form(NO_ROW))) == ["agree_miss"]
    # two misses with a different `why` disagree
    assert sc.secondary_item(iform(form(EXISTENTIAL)), iform(form(NECESSARY))) == ["disagree"]
    assert sc.secondary_item(iform(form(NO_ROW)), iform(form(EXISTENTIAL))) == ["disagree"]
    # a kind against a miss
    assert sc.secondary_item(iform(form(KIND)), iform(form(NO_ROW))) == ["disagree"]
    # two claims each: two outcomes, listed in the canonical order of reader 1's claims
    assert sc.secondary_item(iform(form(KIND, MONO)), iform(form(MONO, KIND))) == ["agree_miss", "agree_kind"]
    assert sc.secondary_item(iform(form(KIND, MONO)), iform(form(NO_ROW, MONO))) == ["agree_miss", "disagree"]


def _zipped(a, b, lookup=None):
    """The first draft of the endpoint: claims paired by position in the canonical order. Kept in the tests only,
    to show what the multiset definition corrects. Returns the number of agreements."""
    look = sc.layer_b.lookup if lookup is None else lookup
    return sum(look(x) == look(y) for x, y in zip(a["claims"], b["claims"]))


def test_secondary_does_not_depend_on_the_sort_position_of_a_claim():
    # Both readers give MONO. On the other claim they differ in `property`, and that moves MONO from the first
    # place (reader 1, beside a `tvd` claim) to the second (reader 2, beside a `conservation` claim).
    other = claim(property="conservation", direction="necessary")           # a miss, why = direction
    assert S.validate_claim(other) == [] and sc.layer_b.lookup(other)["why"] == "direction"
    a, b = iform(form(MONO, KIND)), iform(form(MONO, other))
    assert [c["property"] for c in a["claims"]] == ["monotone", "tvd"]
    assert [c["property"] for c in b["claims"]] == ["conservation", "monotone"]
    assert _zipped(a, b) == 0                                               # paired by position: no agreement
    assert sc.secondary_item(a, b) == ["agree_miss", "disagree"]            # matched: 1 of 2
    assert sorted(sc.secondary_item(b, a)) == ["agree_miss", "disagree"]
    # the same with a kind as the shared claim
    a, b = iform(form(KIND, EXISTENTIAL)), iform(form(KIND, other))
    assert sorted(sc.secondary_item(a, b)) == sorted(sc.secondary_item(b, a)) == ["agree_kind", "disagree"]
    # the same two entries on both sides, in the opposite order: both claims agree
    by_direction = lambda c: {"kind": c["direction"]}
    a = iform(form(claim(property="conservation", direction="necessary"), claim(property="monotone")))
    b = iform(form(claim(property="conservation"), claim(property="monotone", direction="necessary")))
    assert _zipped(a, b, by_direction) == 0
    assert sc.secondary_item(a, b, by_direction) == ["agree_kind", "agree_kind"]


def test_secondary_matches_multisets_not_sets():
    # [x, x] against [x, y]: one agreement, not two. KIND and KIND_OTHER_HYP are two claims with the same entry.
    xx, xy = iform(form(KIND, KIND_OTHER_HYP)), iform(form(KIND, MONO))
    assert sorted(sc.secondary_item(xx, xy)) == sorted(sc.secondary_item(xy, xx)) == ["agree_kind", "disagree"]
    assert sc.secondary_item(xx, xx) == ["agree_kind", "agree_kind"]
    # the same on misses: NO_ROW and MONO are two claims with the same missing entry
    mm, mk = iform(form(NO_ROW, MONO)), iform(form(NO_ROW, KIND))
    assert sorted(sc.secondary_item(mm, mk)) == sorted(sc.secondary_item(mk, mm)) == ["agree_miss", "disagree"]
    assert sc.secondary_item(mm, iform(form(MONO, NO_ROW))) == ["agree_miss", "agree_miss"]
    # [x, x, y] against [x, y, y]: two agreements of three
    one = lambda c: {"kind": c["property"]}
    a = iform(form(claim(property="tvd"), claim(property="tvd", direction="necessary"), claim(property="monotone")))
    b = iform(form(claim(property="tvd"), claim(property="monotone", direction="necessary"),
                   claim(property="monotone")))
    assert sorted(sc.secondary_item(a, b, one)) == ["agree_kind", "agree_kind", "disagree"]
    # two misses with a different `why` have different keys
    assert sc.secondary_item(iform(form(EXISTENTIAL, NO_ROW)), iform(form(NECESSARY, KIND))) == ["disagree"] * 2
    # the key is the canonical JSON of the returned dict: the order of its keys does not matter
    calls = []

    def lookup(c):
        calls.append(c)
        pairs = [("kind", "k"), ("params", {"a": 1, "b": 2})]
        return dict(pairs if len(calls) % 2 else pairs[::-1])
    assert sc.secondary_item(iform(form(KIND)), iform(form(MONO)), lookup) == ["agree_kind"]
    assert len(calls) == 2


def test_secondary_different_numbers_of_claims_contribute_the_larger_number():
    assert sc.secondary_item(iform(form(KIND)), iform(form(KIND, MONO))) == ["disagree"] * 2
    assert sc.secondary_item(iform(form(KIND, MONO, NO_ROW)), iform(form(KIND))) == ["disagree"] * 3


def test_secondary_one_reason_code_contributes_the_other_readers_claims():
    assert sc.secondary_item(iform(reason()), iform(form(KIND))) == ["disagree"]
    assert sc.secondary_item(iform(form(KIND, MONO)), iform(reason())) == ["disagree"] * 2


def test_secondary_two_reason_codes_are_outside():
    assert sc.secondary_item(iform(reason()), iform(reason("illegible"))) == []
    assert sc.secondary_item(iform(reason()), iform(reason())) == []


def test_secondary_totals():
    pairs = [(iform(a), iform(b)) for a, b in (
        (form(KIND), form(KIND_OTHER_HYP)),        # 1 agree on a kind
        (form(NO_ROW), form(NO_ROW)),              # 1 agree on a miss
        (form(KIND), form(KIND, MONO)),            # 2 disagree
        (reason(), form(KIND)),                    # 1 disagree
        (reason(), reason()),                      # outside
    )]
    assert sc.secondary(pairs) == {"agree_kind": 1, "agree_miss": 1, "disagree": 3, "n": 5, "n_agree": 2,
                                   "rate": 2 / 5}
    assert sc.secondary([])["rate"] is None


def test_secondary_is_defined_by_the_lookup_function():
    # with another function in place of the lookup the outcome follows that function, whatever the fields are
    same = lambda c: {"kind": "k", "x": 1}
    assert sc.secondary_item(iform(form(KIND)), iform(form(NO_ROW)), same) == ["agree_kind"]


# ------------------------------------------------------------------ the whole score on synthetic files

def _write(tmp, r1_items, r2_items, lengths=("ok", "ok")):
    ids = [f"synthetic:{k + 1:02d}" for k in range(len(r1_items))]
    items = tmp / "items.jsonl"
    rows = [{"id": i, "sentence": "s" * (k + 3), "scheme": {"definition": "d", "location": "p. 1"},
             "hypotheses": [{"hypothesis": "h é"}], "location": "Sec. 1"} for k, i in enumerate(ids)]
    items.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    paths = []
    for label, body, mode in (("synthetic-1", r1_items, lengths[0]), ("synthetic-2", r2_items, lengths[1])):
        obj = {"policy_sha256": PINNED, "reader": label, "items": [{"id": i, **b} for i, b in zip(ids, body)]}
        p = tmp / f"{label}.json"
        p.write_text(json.dumps(obj))
        want = sc.expected_lengths(items)
        side = {"reader": label, "lengths": copy.deepcopy(want)}
        if mode == "one wrong":
            side["lengths"][ids[1]]["scheme"] = 5
        elif mode == "item missing":
            del side["lengths"][ids[0]]
        elif mode == "wrong reader":
            side["reader"] = "someone else"
        elif mode == "bool and extra":
            side["lengths"][ids[0]]["id"] = True
            side["lengths"][ids[0]]["quote"] = 3
            side["lengths"]["synthetic:99"] = {}
        q = tmp / f"lengths-{label}.json"
        if mode == "not json":
            q.write_text("{")
        elif mode != "absent":
            q.write_text(json.dumps(side))
        paths.append((p, q))
    return ids, items, paths


def _score(r1_items, r2_items, new=(), e18=(), r1bar=None, lengths=("ok", "ok")):
    tmp = Path(tempfile.mkdtemp())
    ids, items, ((p1, q1), (p2, q2)) = _write(tmp, r1_items, r2_items, lengths)
    new = [ids[k] for k in new]
    e18 = [ids[k] for k in e18]
    r1bar = ids if r1bar is None else [ids[k] for k in r1bar]
    return ids, sc.score(p1, p2, q1, q2, items_path=items, new_examples=new, excluded_18=e18, round1_bar=r1bar)


R1 = [form(KIND), form(KIND), form(NO_ROW), form(KIND, MONO), reason(), reason(), form(KIND), form(KIND)]
R2 = [form(KIND), form(KIND_OTHER_HYP), form(NO_ROW), form(KIND), form(KIND), reason(), form(NO_ROW), form(KIND)]
#      agree       differ (hyp only)    agree          2 vs 1      reason/form  both reason  differ    agree


def test_the_three_subsets():
    # item 8 is one of "the 18", item 1 is a new example, item 7 was not in the round-1 bar subset
    ids, out = _score(R1, R2, new=[0], e18=[7], r1bar=[0, 1, 2, 3, 4, 5, 7])
    assert out["n_items"] == 8 and out["n_S"] == 7
    bar, a, b = (out["subsets"][k] for k in ("bar", "S_minus_18_only", "round1_bar_in_S"))
    assert bar["ids"] == ids[1:5] + [ids[6]]
    assert a["ids"] == ids[0:5] + [ids[6]]
    assert b["ids"] == ids[0:5] + [ids[7]]
    assert (bar["full"]["full_form"]["n_agree"], bar["n"]) == (1, 5)
    assert (a["full"]["full_form"]["n_agree"], a["n"]) == (2, 6)
    assert (b["full"]["full_form"]["n_agree"], b["n"]) == (3, 6)
    # fewer than 30 items: not measurable, on every subset
    assert out["result"] == "not measurable" and not bar["measurable"]
    assert "not measurable" in sc.result_line(out) and "RESULT (round 2)" in sc.result_line(out)
    # secondary endpoint on the bar subset: items 2..5 and 7
    #   item 2: agree_kind; item 3: agree_miss; item 4: 2 disagree; item 5: 1 disagree; item 7: disagree
    assert bar["secondary"] == {"agree_kind": 1, "agree_miss": 1, "disagree": 4, "n": 6, "n_agree": 2,
                                "rate": 2 / 6}
    assert a["secondary"]["n"] == 7 and a["secondary"]["agree_kind"] == 2
    assert out["items"][5]["secondary"] == [] and out["items"][3]["secondary"] == ["disagree", "disagree"]


def test_a_large_agreeing_set_passes_and_one_field_can_fail_it():
    n = 40
    # two families and two properties, so that both kappas are defined
    mono_g = claim(property="monotone", class_family="general_scheme")
    r1 = [form(KIND) if k % 2 else form(mono_g) for k in range(n)]
    ids, out = _score(r1, copy.deepcopy(r1))
    assert out["result"] == "passed" and "PASSED" in sc.result_line(out)
    assert out["subsets"]["bar"]["secondary"]["rate"] == 1.0
    r2 = copy.deepcopy(r1)
    for k in range(9):                       # 31 of 40 agree: below 80%
        r2[k] = form(KIND_OTHER_HYP) if k % 2 else form(claim(property="monotone", class_family="general_scheme",
                                                             hypotheses=["cfl_bound", "flux_condition"]))
    ids, out = _score(r1, r2)
    bar = out["subsets"]["bar"]
    assert out["result"] == "failed" and bar["full"]["full_form"]["n_agree"] == 31
    # the forms differ only in fields the lookup never reads: the secondary endpoint is still 100%
    assert bar["secondary"]["rate"] == 1.0 and bar["secondary"]["disagree"] == 0


def test_field_length_definition():
    assert sc.field_length("abc") == 3
    assert sc.field_length("Δx é") == 4                                 # characters, not bytes
    assert sc.field_length(["a", "é"]) == len('["a", "é"]')            # JSON text, non-ASCII kept
    assert sc.field_length({"definition": "d"}) == len('{"definition": "d"}')


@pytest.mark.parametrize("mode, n_mismatch, readable", [
    ("ok", 0, True), ("one wrong", 1, True), ("item missing", 1, True), ("wrong reader", 0, True),
    ("bool and extra", 3, True), ("not json", 8, False), ("absent", 8, False),
])
def test_field_length_check(mode, n_mismatch, readable):
    ids, out = _score(R1, R2, lengths=("ok", mode))
    first, second = out["field_lengths"]
    assert first["mismatches"] == [] and first["readable"] and first["problems"] == []
    assert len(second["mismatches"]) == n_mismatch and second["readable"] is readable
    if mode == "one wrong":
        assert second["mismatches"] == [{"id": ids[1], "field": "scheme",
                                         "expected": sc.field_length({"definition": "d", "location": "p. 1"}),
                                         "reported": 5}]
    if mode == "wrong reader":
        assert second["problems"]
    # a bad sidecar is reported; it changes no agreement number
    assert out["subsets"]["bar"]["full"] == _score(R1, R2)[1]["subsets"]["bar"]["full"]
    text = sc.report(out, sc.scorer_hashes())
    assert f"{n_mismatch} mismatch(es)" in text


def test_report_names_the_subsets_and_the_endpoint():
    ids, out = _score(R1, R2, new=[0], e18=[7])
    text = sc.report(out, sc.scorer_hashes())
    for phrase in ("THE BAR of round 2", "(a) S minus the original 18 items only", "(b) the 219 round-1 bar items",
                   "Secondary endpoint", "agree on a kind", "agree on a miss", "Field lengths", ids[0]):
        assert phrase in text, phrase
    assert "DEMONSTRATION" not in text


def test_refuses_a_file_read_under_another_policy_hash():
    tmp = Path(tempfile.mkdtemp())
    ids, items, ((p1, q1), (p2, q2)) = _write(tmp, R1, R2)
    obj = json.loads(p2.read_text())
    obj["policy_sha256"] = "0" * 64
    p2.write_text(json.dumps(obj))
    with pytest.raises(sc.Refusal, match="not the pinned policy hash"):
        sc.score(p1, p2, q1, q2, items_path=items, new_examples=[], excluded_18=[], round1_bar=ids)


# ------------------------------------------------------------------ what section 9 freezes

def test_policy_is_the_one_committed_with_the_revision():
    assert sha(BENCH / "READING_POLICY.md") == POLICY_SHA256 == PINNED
    assert f"`{POLICY_SHA256}`" in PREREG.read_text().split("## 9. Round 2", 1)[1]


def _at_scored_commit(rel):
    """The bytes of `rel` at SCORED_COMMIT. Skips when the clone does not hold that commit (a shallow checkout)."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    try:
        have = git("cat-file", "-e", SCORED_COMMIT + "^{commit}").returncode == 0
    except OSError as e:
        pytest.skip(f"git cannot be run here ({e}): the scorer files at the scored commit cannot be read")
    if not have:
        pytest.skip(f"commit {SCORED_COMMIT} is not in this clone (a shallow checkout?): the scorer files at the "
                    "scored commit cannot be read; fetch the full history to run this test")
    shown = git("show", f"{SCORED_COMMIT}:{rel}")
    assert shown.returncode == 0, (rel, shown.stderr.decode())
    return shown.stdout


def test_the_four_scorer_files_have_the_recorded_hashes():
    """The hashes recorded in prereg 9.8 are those of the four scorer files AS THEY WERE AT THE SCORED COMMIT, read
    with `git show SCORED_COMMIT:<path>`. The working tree is not compared: round 2 is scored, the recorded hashes
    stay as the record of what was scored, and the files may change after it (each change of a reader-facing file
    by a dated amendment of the prereg).

    Which commit. ROUND2_NOTES.md ("The run") names `556add1` as `git rev-parse HEAD` when the scorer ran, on the
    branch the score was made on. That branch was rebased when it was merged, so `556add1` is not an ancestor of
    main. On main the same commit is `693daff`: same subject, same author date (2026-11-29 17:22:41 +0000), and it
    is the parent of the score commit `369ed42`, which adds round2.json and round2_report.md (`git log
    --format='%h %p %ad %s' -1 369ed42`). The dated line at the end of ROUND2_NOTES.md says the same. The four
    files are byte-identical at `556add1`, `693daff` and `369ed42`.

    The CI workflow checks out the full history (`fetch-depth: 0`), so the test runs there. In a clone without
    the commit it skips and says why."""
    recorded = sc.recorded_scorer_hashes()
    assert set(recorded) == set(sc.FROZEN) and len(sc.FROZEN) == 4
    at_score = {rel: hashlib.sha256(_at_scored_commit(rel)).hexdigest() for rel in sc.FROZEN}
    assert recorded == at_score, "prereg 9.8 does not record the scorer files of the scored commit"
    # the record itself names the same four hashes
    assert json.loads((D / "round2.json").read_text())["scorer_sha256"] == recorded


def test_the_scored_commit_is_on_this_history_and_precedes_the_record():
    """SCORED_COMMIT is an ancestor of HEAD, the round-2 record does not exist at it, and it exists at its child."""
    _at_scored_commit(sc.FROZEN[0])                       # skips in a clone without the commit
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    assert git("merge-base", "--is-ancestor", SCORED_COMMIT, "HEAD").returncode == 0
    assert git("cat-file", "-e", f"{SCORED_COMMIT}:benchmark/policy_dev/round2.json").returncode != 0
    assert git("rev-parse", f"{SCORE_COMMIT}^").stdout.decode().strip() == SCORED_COMMIT
    assert hashlib.sha256(git("show", f"{SCORE_COMMIT}:benchmark/policy_dev/round2.json").stdout).hexdigest() \
        == sha(D / "round2.json")


def test_a_changed_scorer_file_is_refused(scored_tree):
    """Run on the scorer of the scored commit, in the export (`scored_tree`): there the four files have the
    recorded hashes, so the check passes on the prereg and refuses on a prereg with one hash changed, naming that
    file and no other. (In the working tree the four files may change after the score, and the check would then
    refuse whatever the prereg says, which would show nothing.)"""
    scored = _load("policy_dev_score_round2_as_scored", scored_tree / "benchmark" / "policy_dev" / "score_round2.py")
    text = PREREG.read_text()
    rel = "benchmark/reading_layer_b.py"
    assert scored.check_frozen(PREREG) == scored.recorded_scorer_hashes(PREREG) == sc.recorded_scorer_hashes()
    tampered = Path(tempfile.mkdtemp()) / "prereg.md"
    tampered.write_text(text.replace(sc.recorded_scorer_hashes()[rel], "0" * 64))
    with pytest.raises(scored.Refusal) as refused:
        scored.check_frozen(tampered)
    assert str(refused.value).endswith("of the prereg: " + rel)


def test_round1_record_and_readings_are_byte_identical():
    for name, digest in ROUND1_RECORD.items():
        assert sha(D / name) == digest, name


def test_new_examples_and_round1_bar_ids():
    assert sc.new_example_ids() == NEW_EXAMPLES
    assert not set(NEW_EXAMPLES) & set(cmp.EXCLUDED_18)
    bar = sc.round1_bar_ids()
    assert len(bar) == 219 and set(NEW_EXAMPLES) <= set(bar)
    section = PREREG.read_text().split("## 9. Round 2", 1)[1]
    for i in NEW_EXAMPLES:
        assert f"`{i}`" in section, i


def test_section_9_keeps_the_bar_and_says_what_is_frozen():
    section = " ".join(PREREG.read_text().split("## 9. Round 2", 1)[1].split())
    for phrase in ("UNCHANGED", "at least 80%", "at least 0.7", "no adjudicator", "not measurable",
                   "multiset intersection", "does not depend on the order", "paired the claims by position",
                   "protected only by the git history", "max(n1, n2)", "at least 1",
                   "chosen after", "in-sample", "v4 remains the only clean test", "no third round",
                   "may not edit", "physverify/claimkinds.py", "lookup table of the development set"):
        assert phrase in section, phrase


# ------------------------------------------------------------------ the total order of item_form

def test_item_form_is_a_total_order_and_v1_is_not():
    a, b = claim(hypotheses=["cfl_bound", "premise:monotone"]), claim()      # same property, family, polarity
    x, y = {"id": "x", "claims": [a, b]}, {"id": "x", "claims": [b, a]}
    assert S.sort_key_v1(S.form(a)) == S.sort_key_v1(S.form(b))
    assert S.item_form_v1(x) != S.item_form_v1(y)
    assert S.item_form(x) == S.item_form(y)
    # the total order refines the round-1 order
    keys = [S.sort_key_v1(f) for f in S.item_form({"id": "x", "claims": [MONO, a, b, NO_ROW]})["claims"]]
    assert keys == sorted(keys)


def test_round1_readings_still_validate_and_v1_reproduces_the_record():
    ids = cmp.item_ids()
    r1, r2 = (json.loads((D / f"readings_{k}.json").read_text()) for k in ("a1", "a2"))
    assert S.validate_file(r1, ids) == [] and S.validate_file(r2, ids) == []
    record = json.loads((D / "agreement.json").read_text())["items"]
    v1 = [S.item_form_v1(a) == S.item_form_v1(b) for a, b in zip(r1["items"], r2["items"])]
    assert v1 == [r["agree_full"] for r in record]


def test_sort_tie_counts_quoted_in_the_amendment():
    post = _load("policy_dev_posthoc_sort_ties", D / "posthoc_sort_ties.py")
    out = post.analyse(D / "readings_a1.json", D / "readings_a2.json")
    assert (len(out["equal_key_r1"]), len(out["equal_key_r2"]), len(out["equal_key_either"])) == (15, 19, 21)
    assert out["disagree_v1_agree_total"] == [] and out["agree_v1_disagree_total"] == []
    assert out["bar"] == {"n": 219, "agree_v1": 133, "agree_total": 133}


# ------------------------------------------------------------------ command lines

def test_command_lines_do_not_overwrite_the_round1_record(capsys):
    assert cmp.main([str(D / "readings_a1.json"), str(D / "readings_a2.json")]) == 2
    assert "round-1 record" in capsys.readouterr().out
    assert sc.main(["a", "b", "c", "d", "--demo-policy-hash", "0" * 64]) == 2
    assert "demonstration is not written" in capsys.readouterr().out
    assert sc.main(["a", "b"]) == 2
    test_round1_record_and_readings_are_byte_identical()


# ------------------------------------------------------------------ numbers quoted in REVISION_NOTES.md

def test_round1_numbers_quoted_in_the_revision_notes(monkeypatch):
    """POST HOC numbers of the notes: the secondary endpoint on the round-1 readings, claims matched as
    multisets; and the value of the first draft, which paired them by position in the total order. The notes
    were written with the layer-B rows before the line of 2026-12-02 (READING_POLICY_PREREG.md, section 11); its
    rows B35 and B36 give kinds to some round-1 claims, so they are left out here: the notes are not rescored."""
    monkeypatch.setattr(sc.layer_b, "ROWS", [r for r in sc.layer_b.ROWS if r[0] not in ("B35", "B36")])
    ids = cmp.item_ids()
    r1, r2 = (json.loads((D / f"readings_{k}.json").read_text()) for k in ("a1", "a2"))
    forms = dict(zip(ids, ((S.item_form(a), S.item_form(b)) for a, b in zip(r1["items"], r2["items"]))))
    bar = sc.round1_bar_ids()
    s = sc.secondary([forms[i] for i in bar])
    assert (s["n"], s["n_agree"], s["agree_kind"], s["agree_miss"], s["disagree"]) == (291, 261, 32, 229, 30)
    s = sc.secondary([forms[i] for i in bar if i not in NEW_EXAMPLES])
    assert (s["n"], s["n_agree"], s["agree_kind"], s["agree_miss"], s["disagree"]) == (281, 255, 31, 224, 26)
    # position-paired (first draft): 259 and 253. The whole difference is one item of two claims.
    equal = [i for i in bar if "claims" in forms[i][0] and "claims" in forms[i][1]
             and len(forms[i][0]["claims"]) == len(forms[i][1]["claims"])]
    assert sum(_zipped(*forms[i]) for i in equal) == 259
    assert sum(_zipped(*forms[i]) for i in equal if i not in NEW_EXAMPLES) == 253
    matched = {i: len(sc.secondary_item(*forms[i])) - sc.secondary_item(*forms[i]).count("disagree") for i in equal}
    assert {i: (_zipped(*forms[i]), m) for i, m in matched.items() if m != _zipped(*forms[i])} == {
        "guermond_popov_2016_invariant_domains:04": (0, 2)}
    assert sum(forms[i][0] == forms[i][1] for i in bar) == 133
    notes = (D / "REVISION_NOTES.md").read_text()
    for phrase in ("261 (89.7%)", "255 (90.7%)", "259 (89.0%)", "253 (90.0%)", "position-paired, first draft",
                   "guermond_popov_2016_invariant_domains:04", "229 of the 261",
                   "Known faults of the revised policy, not fixed (one revision means one)",
                   "15 for a1, 19 for a2, 21", "Nothing in this file predicts", "7217", "10780", "| 23 | 43 |",
                   "lookup table of the development set"):
        assert phrase in notes, phrase


def test_policy_size_quoted_in_the_notes_and_the_amendment():
    text = (BENCH / "READING_POLICY.md").read_text()
    rules = text.split("## 5. The seven rules", 1)[1].split("## 6. Layer B", 1)[0]
    assert len(re.findall(r"^### Rule \d\. ", rules, flags=re.M)) == 7
    assert len(re.findall(r"^\d\.\d+ ", rules, flags=re.M)) == 43
    assert len(re.findall(r"```json", text)) == 14
    assert len(re.findall(r"^\d+\. \*\*", text.split("## 7. Judgement calls", 1)[1], flags=re.M)) == 31
    assert len(text.split()) == 10780
