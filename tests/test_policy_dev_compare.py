"""benchmark/policy_dev/compare.py on SYNTHETIC readings only.

Every item here has an artificial id (`synthetic:NN`) and no sentence; the claims are valid under the validator
but read nothing. No item of a benchmark set is read into a form in this file.
"""

import copy
import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "benchmark" / "policy_dev"


def _load():
    spec = importlib.util.spec_from_file_location("policy_dev_compare", D / "compare.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cmp = _load()
PINNED = cmp.pinned_policy_hash()

BASE = {
    "scope": "class", "class_family": "general_scheme", "instance_name": None,
    "class_params": {"time": "explicit", "problem": "scalar_conservation_law", "dimension": 1},
    "property": "tvd", "property_params": {},
    "quantifier": {"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
    "polarity": "positive", "direction": "sufficient", "hypotheses": ["cfl_bound"],
    "alternative": [], "sub_checks": [], "quote": "synthetic",
}


def claim(**changes):
    """BASE with top-level fields replaced; `class_params` is merged, not replaced."""
    c = copy.deepcopy(BASE)
    for k, v in changes.items():
        if k == "class_params":
            c[k].update(v)
        else:
            c[k] = v
    return c


TVD, MONO = claim(), claim(property="monotone")
MONO_C = claim(property="monotone", class_family="conservative_scheme")  # another property AND family


def form(*claims):
    return {"claims": list(claims)}


def reason(code):
    return {"reason": code, "note": "synthetic"}


def run(tmp_path, r1_items, r2_items, excluded=(), sha=PINNED):
    """Write a synthetic items file and two readings files, and compare them."""
    assert len(r1_items) == len(r2_items)
    ids = [f"synthetic:{k + 1:02d}" for k in range(len(r1_items))]
    items = tmp_path / "items.jsonl"
    items.write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
    paths = []
    for label, body in (("synthetic-1", r1_items), ("synthetic-2", r2_items)):
        obj = {"policy_sha256": sha, "reader": label, "items": [{"id": i, **b} for i, b in zip(ids, body)]}
        p = tmp_path / f"{label}.json"
        p.write_text(json.dumps(obj))
        paths.append(p)
    return cmp.compare(paths[0], paths[1], items_path=items, excluded=excluded)


def pair(c):
    return (c["n_agree"], c["n"])


def test_the_synthetic_claims_are_valid():
    for c in (TVD, MONO, claim(property="other:made up"), claim(class_params={"order": "r"}),
              claim(alternative=[{"tie": "unlisted", "changes": {"polarity": "negative"}}])):
        assert cmp.schema.validate_claim(c) == []


# ------------------------------------------------------------------ identical files

def test_identical_files_give_100_percent_and_kappa_1():
    items = [form(TVD), form(MONO), form(TVD, MONO), reason("illegible"), form(claim(class_family="weno"))]
    out = run(_tmp(), items, copy.deepcopy(items))
    for name, n in (("all", 5), ("S", 4), ("S_minus_18", 4)):
        s = out["sets"][name]
        assert s["n"] == n
        for view in ("full", "closed"):
            assert pair(s[view]["full_form"]) == (n, n)
            assert all(pair(c) == (n, n) for c in s[view]["fields"].values())
            assert all(k["defined"] and k["kappa"] == 1.0 for k in s[view]["kappa"].values())
        assert s["free_text"]["n_still_differ"] == 0
    assert out["decision"]["kappa"]["kappa"] == 1.0
    assert all(i["agree_full"] and i["agree_closed"] for i in out["items"])


def test_identical_files_with_one_category_give_kappa_not_defined():
    # Every item has the same property and family lists and is a form: expected agreement is 1.
    out = run(_tmp(), [form(TVD)] * 4, [form(TVD)] * 4)
    s = out["sets"]["all"]["full"]
    assert pair(s["full_form"]) == (4, 4)
    for k in list(s["kappa"].values()) + [out["decision"]["kappa"]]:
        assert k["defined"] is False and k["kappa"] is None and k["p_e"] == "1"
    assert "not defined" in cmp.report(out)


# ------------------------------------------------------------------ a constructed disagreement, by hand

def test_constructed_disagreement_matches_the_hand_computation():
    """Six items. Every form has one claim and differs from the base claim only in `property`.

        item   R1                     R2
        01     tvd                    tvd
        02     tvd                    tvd
        03     tvd                    monotone
        04     monotone               monotone
        05     reason illegible       reason illegible
        06     reason not-checkable   tvd

    ALL ITEMS (n = 6)
      full form: equal on 01, 02, 04, 05                              -> 4/6
      property:  equal on 01, 02, 04, 05                              -> 4/6
      every other field: equal on 01-05; 06 is reason against form    -> 5/6
      kappa(property): categories  R1: [tvd] 3, [monotone] 1, reason:illegible 1, reason:not-checkable 1
                                   R2: [tvd] 3, [monotone] 2, reason:illegible 1, reason:not-checkable 0
          p_o = 4/6 = 2/3
          p_e = (3*3 + 1*2 + 1*1 + 1*0) / 6^2 = 12/36 = 1/3
          kappa = (2/3 - 1/3) / (1 - 1/3) = 1/2
      kappa(class_family): R1: [general_scheme] 4, reason:illegible 1, reason:not-checkable 1
                           R2: [general_scheme] 5, reason:illegible 1
          p_o = 5/6,  p_e = (4*5 + 1*1 + 1*0) / 36 = 21/36 = 7/12
          kappa = (10/12 - 7/12) / (5/12) = 3/5
      form / reason decision: R1: form 4, reason:illegible 1, reason:not-checkable 1; R2: form 5, reason:illegible 1
          the same counts as class_family                             -> 5/6, kappa 3/5

    S = at least one form = 01, 02, 03, 04, 06 (n = 5)
      full form 3/5; property 3/5; every other field 4/5
      kappa(property): R1: [tvd] 3, [monotone] 1, reason:not-checkable 1;  R2: [tvd] 3, [monotone] 2
          p_o = 3/5 = 15/25,  p_e = (3*3 + 1*2 + 1*0) / 25 = 11/25
          kappa = (15/25 - 11/25) / (14/25) = 4/14 = 2/7
      kappa(class_family): R1: [general_scheme] 4, reason:not-checkable 1;  R2: [general_scheme] 5
          p_o = 4/5 = 20/25,  p_e = (4*5 + 1*0) / 25 = 20/25
          kappa = 0 / (5/25) = 0
    """
    r1 = [form(TVD), form(TVD), form(TVD), form(MONO), reason("illegible"), reason("not-checkable")]
    r2 = [form(TVD), form(TVD), form(MONO), form(MONO), reason("illegible"), form(TVD)]
    out = run(_tmp(), r1, r2)

    a = out["sets"]["all"]["full"]
    assert pair(a["full_form"]) == (4, 6)
    assert pair(a["fields"]["property"]) == (4, 6)
    assert all(pair(c) == (5, 6) for f, c in a["fields"].items() if f != "property")
    kp, kf, kd = a["kappa"]["property"], a["kappa"]["class_family"], out["decision"]["kappa"]
    assert (kp["p_o"], kp["p_e"], kp["kappa_exact"]) == ("2/3", "1/3", "1/2")
    assert (kf["p_o"], kf["p_e"], kf["kappa_exact"]) == ("5/6", "7/12", "3/5")
    assert (kd["p_o"], kd["p_e"], kd["kappa_exact"]) == ("5/6", "7/12", "3/5")
    assert kp["kappa"] == 0.5 and kf["kappa"] == pytest.approx(0.6)
    assert pair(out["decision"]["agreement"]) == (5, 6)
    assert out["decision"]["counts"] == [{"form": 4, "reason:illegible": 1, "reason:not-checkable": 1},
                                         {"form": 5, "reason:illegible": 1}]

    s = out["sets"]["S"]["full"]
    assert out["sets"]["S"]["n"] == 5
    assert pair(s["full_form"]) == (3, 5)
    assert pair(s["fields"]["property"]) == (3, 5)
    assert all(pair(c) == (4, 5) for f, c in s["fields"].items() if f != "property")
    assert (s["kappa"]["property"]["p_e"], s["kappa"]["property"]["kappa_exact"]) == ("11/25", "2/7")
    assert (s["kappa"]["class_family"]["p_e"], s["kappa"]["class_family"]["kappa_exact"]) == ("4/5", "0")

    # Nothing here is free text, so the closed part gives the same numbers.
    assert out["sets"]["all"]["closed"] == out["sets"]["all"]["full"]
    assert [i["id"] for i in out["items"] if not i["agree_full"]] == ["synthetic:03", "synthetic:06"]
    assert out["items"][2]["fields_differ_full"] == ["property"]
    assert out["items"][5]["fields_differ_full"] == list(cmp.FIELDS)
    assert [i["in_S"] for i in out["items"]] == [True, True, True, True, False, True]


# ------------------------------------------------------------------ free text against the closed part

def test_other_text_mismatch_disagrees_in_full_and_agrees_in_closed():
    r1 = [form(claim(property="other:made up property")), form(TVD)]
    r2 = [form(claim(property="other:another wording")), form(TVD)]
    out = run(_tmp(), r1, r2)
    s = out["sets"]["all"]
    assert pair(s["full"]["full_form"]) == (1, 2)
    assert pair(s["full"]["fields"]["property"]) == (1, 2)
    assert s["full"]["kappa"]["property"]["p_o"] == "1/2"  # the two texts are two categories
    assert pair(s["closed"]["full_form"]) == (2, 2)
    assert pair(s["closed"]["fields"]["property"]) == (2, 2)
    assert s["closed"]["kappa"]["property"]["kappa"] == 1.0
    ft = s["free_text"]
    assert (ft["n_agree_closed"], ft["n_still_differ"]) == (2, 1)
    assert ft["differ_in_field"] == {f: int(f == "property") for f in cmp.FIELDS}
    assert pair(ft["fields"]["property"]) == (1, 2)
    assert out["items"][0]["fields_differ_full"] == ["property"] and out["items"][0]["fields_differ_closed"] == []


def test_every_other_slot_symbol_and_changes_object_is_masked_and_nothing_else():
    unlisted = lambda v: [{"tie": "unlisted", "changes": {"polarity": v}}]  # noqa: E731
    sub = lambda p: claim(sub_checks=[{"param": p, "bears": "necessary"}])  # noqa: E731
    inst = lambda n: claim(scope="instance", instance_name=n,  # noqa: E731
                           quantifier={**BASE["quantifier"], "scheme": "single"})
    order = lambda o: claim(property="order_of_accuracy", direction="none", hypotheses=["smooth_solution"],  # noqa: E731
                            quantifier={**BASE["quantifier"], "cfl": "not_applicable", "data": "restricted"},
                            property_params={"order": o, "bound": "at_least", "in": "space", "norm": "unspecified",
                                             "region": "smooth"})
    hyp = lambda t: claim(hypotheses=sorted(["cfl_bound", t]))  # noqa: E731
    free = [  # (R1, R2, field): differ in free text only
        (claim(class_family="other:a b"), claim(class_family="other:c"), "class_family"),
        (inst("other:Scheme A"), inst("other:Scheme B"), "instance_name"),
        (claim(class_params={"problem": "other:x"}), claim(class_params={"problem": "other:y"}), "class_params"),
        (claim(class_params={"order": "r"}), claim(class_params={"order": "k"}), "class_params"),
        (claim(class_params={"stages": "s"}), claim(class_params={"stages": "m"}), "class_params"),
        (hyp("other:p"), hyp("other:q"), "hypotheses"),
        (claim(alternative=unlisted("negative")), claim(alternative=unlisted("positive")), "alternative"),
        (sub("other:u"), sub("other:v"), "sub_checks"),
        (order("r+1"), order("2r-1"), "property_params"),
    ]
    hard = [  # differ in a closed value: still a disagreement after masking
        (claim(class_params={"order": 3}), claim(class_params={"order": "r"}), "class_params"),
        (claim(class_params={"order": 3}), claim(class_params={"order": 4}), "class_params"),
        (order(3), order("r"), "property_params"),
        (order("high"), order("arbitrary"), "property_params"),
        (order("high"), order("r"), "property_params"),
        (hyp("other:p"), hyp("flux_condition"), "hypotheses"),
        (claim(alternative=unlisted("negative")), claim(), "alternative"),
    ]
    # `order` with a smooth_solution hypothesis is a stated hypothesis, so direction is not `none`.
    for rows in (free, hard):
        for k, (a, b, _f) in enumerate(rows):
            for c in (a, b):
                if c["property"] == "order_of_accuracy":
                    c["direction"] = "sufficient"
                assert cmp.schema.validate_claim(c) == [], (k, cmp.schema.validate_claim(c))

    out = run(_tmp(), [form(a) for a, _b, _f in free], [form(b) for _a, b, _f in free])
    for item, (_a, _b, f) in zip(out["items"], free):
        assert (item["agree_full"], item["agree_closed"]) == (False, True), f
        assert item["fields_differ_full"] == [f] and item["fields_differ_closed"] == []
    out = run(_tmp(), [form(a) for a, _b, _f in hard], [form(b) for _a, b, _f in hard])
    for item, (_a, _b, f) in zip(out["items"], hard):
        assert (item["agree_full"], item["agree_closed"]) == (False, False), f
        assert item["fields_differ_closed"] == [f]


# ------------------------------------------------------------------ claim counts

def test_claim_count_mismatch_counts_every_field_as_a_disagreement():
    # R2's first claim is R1's only claim, and still no field of the item agrees.
    out = run(_tmp(), [form(TVD), form(TVD)], [form(TVD, claim(property="tvb")), form(TVD)])
    for view in ("full", "closed"):
        s = out["sets"]["all"][view]
        assert pair(s["full_form"]) == (1, 2)
        assert all(pair(c) == (1, 2) for c in s["fields"].values())
        assert s["kappa"]["property"]["p_o"] == "1/2" and s["kappa"]["class_family"]["p_o"] == "1/2"
    assert out["items"][0]["fields_differ_full"] == list(cmp.FIELDS)


def test_claims_are_compared_in_the_canonical_order_not_the_written_one():
    out = run(_tmp(), [form(TVD, MONO)], [form(MONO, TVD)])
    assert pair(out["sets"]["all"]["full"]["full_form"]) == (1, 1)


# ------------------------------------------------------------------ S, the 18 items, the bar

def test_the_exclusion_removes_listed_items_from_the_bar_subset_only():
    r1 = [form(TVD), form(TVD), form(MONO), reason("illegible"), reason("illegible")]
    r2 = [form(TVD), form(MONO), form(MONO), reason("illegible"), form(TVD)]
    # 02 and 05 are disagreements; 02 and 04 are "listed". 04 is not in S anyway.
    out = run(_tmp(), r1, r2, excluded=("synthetic:02", "synthetic:04", "synthetic:99"))
    assert out["sets"]["all"]["n"] == 5 and pair(out["sets"]["all"]["full"]["full_form"]) == (3, 5)
    assert out["sets"]["S"]["n"] == 4 and pair(out["sets"]["S"]["full"]["full_form"]) == (2, 4)
    assert out["sets"]["S_minus_18"]["n"] == 3
    assert pair(out["sets"]["S_minus_18"]["full"]["full_form"]) == (2, 3)
    assert out["excluded_in_S"] == ["synthetic:02"]
    assert out["bar"]["n"] == 3


def test_the_18_items_are_the_ones_the_prereg_lists_and_are_all_in_the_input():
    section = cmp.PREREG.read_text().split("The 18 items:", 1)[1].split("\n## ", 1)[0]
    listed, source = [], None
    for token in re.findall(r"`([^`]+)`", section):
        if token.startswith(":"):
            listed.append(source + token)
        else:
            source = token.rsplit(":", 1)[0]
            listed.append(token)
    assert sorted(listed) == sorted(cmp.EXCLUDED_18)
    assert len(set(cmp.EXCLUDED_18)) == 18
    assert set(cmp.EXCLUDED_18) <= set(cmp.item_ids())
    assert len(cmp.item_ids()) == 271


def test_fewer_than_30_items_is_not_measurable_even_with_perfect_agreement():
    items = [form(TVD), form(MONO)] * 14 + [form(TVD)]  # 29 items, identical readers
    out = run(_tmp(), items, copy.deepcopy(items))
    assert out["bar"]["n"] == 29 and out["bar"]["measurable"] is False
    assert out["bar"]["result"] == "not measurable"
    assert cmp.result_line(out).startswith("RESULT: not measurable")
    text = cmp.report(out)
    assert "RESULT: not measurable" in text and "PASSED" not in text and "FAILED" not in text


def _forty(n_differ):
    """40 items, half tvd / general_scheme and half monotone / conservative_scheme (two categories for each
    kappa); R2 differs from R1 in `polarity` only, on the first n_differ items."""
    r1 = [form(TVD), form(MONO_C)] * 20
    r2 = [form({**f["claims"][0], "polarity": "negative"}) if k < n_differ else f
          for k, f in enumerate(copy.deepcopy(r1))]
    return r1, r2


def test_the_bar_passes_at_exactly_80_percent_and_fails_just_below():
    out = run(_tmp(), *_forty(8))  # 32/40 = 80%, kappas 1
    assert pair(out["sets"]["S_minus_18"]["full"]["full_form"]) == (32, 40)
    assert out["bar"]["conditions"] == {"full_form": True, "property": True, "class_family": True, "all": True}
    assert out["bar"]["result"] == "passed" and cmp.result_line(out).startswith("RESULT: PASSED")
    out = run(_tmp(), *_forty(9))  # 31/40 = 77.5%
    assert out["bar"]["conditions"]["full_form"] is False
    assert out["bar"]["result"] == "failed" and cmp.result_line(out).startswith("RESULT: FAILED")
    assert "RESULT: FAILED" in cmp.report(out)


def test_each_bar_condition_is_needed_and_compared_exactly():
    # meets_bar on hand-made statistics: each condition is needed, the comparisons are exact, and an
    # undefined kappa does not meet its condition.
    def stats(agree, n, kp, kf):
        k = lambda v: {"defined": v is not None, "kappa_exact": None if v is None else str(Fraction(v))}  # noqa: E731
        return {"full_form": {"n_agree": agree, "n": n}, "kappa": {"property": k(kp), "class_family": k(kf)}}
    assert cmp.meets_bar(stats(80, 100, "7/10", "7/10"))["all"] is True
    assert cmp.meets_bar(stats(79, 100, "1", "1")) == {"full_form": False, "property": True, "class_family": True,
                                                       "all": False}
    assert cmp.meets_bar(stats(100, 100, "699/1000", "1"))["property"] is False
    assert cmp.meets_bar(stats(100, 100, "1", "699/1000"))["all"] is False
    assert cmp.meets_bar(stats(100, 100, None, "1")) == {"full_form": True, "property": False,
                                                         "class_family": True, "all": False}


def test_30_identical_items_of_one_category_fail_because_kappa_is_not_defined():
    out = run(_tmp(), [form(TVD)] * 30, [form(TVD)] * 30)
    assert out["bar"]["measurable"] is True and out["bar"]["result"] == "failed"
    assert out["bar"]["conditions"]["full_form"] is True and out["bar"]["conditions"]["property"] is False


def test_closed_part_conditions_are_reported_next_to_the_bar():
    # 40 items; R2 differs on 10 of them in `other:` text only: the bar fails, the closed part meets it.
    r1 = [form(TVD), form(MONO_C)] * 15 + [form(claim(hypotheses=["cfl_bound", "other:a"]))] * 10
    r2 = [form(TVD), form(MONO_C)] * 15 + [form(claim(hypotheses=["cfl_bound", "other:b"]))] * 10
    out = run(_tmp(), r1, r2)
    assert out["bar"]["result"] == "failed" and out["bar"]["closed_part_conditions"]["all"] is True
    assert "meets the three thresholds" in cmp.report(out)


# ------------------------------------------------------------------ refusals and the command line

def test_refuses_a_wrong_policy_hash():
    with pytest.raises(cmp.Refusal, match="pinned policy hash"):
        run(_tmp(), [form(TVD)], [form(TVD)], sha="0" * 64)


def test_refuses_a_file_that_fails_the_validator(tmp_path):
    bad = claim()
    bad["hypotheses"] = []  # universal_range without cfl_bound
    with pytest.raises(cmp.Refusal, match="fails benchmark/reading_schema.py"):
        run(tmp_path, [form(bad)], [form(TVD)])


def test_refuses_a_file_that_does_not_cover_the_items(tmp_path):
    items = tmp_path / "items.jsonl"
    items.write_text('{"id": "synthetic:01"}\n{"id": "synthetic:02"}\n')
    paths = []
    for label in ("a", "b"):
        p = tmp_path / f"{label}.json"
        p.write_text(json.dumps({"policy_sha256": PINNED, "reader": label,
                                 "items": [{"id": "synthetic:01", **form(TVD)}]}))
        paths.append(p)
    with pytest.raises(cmp.Refusal, match="item ids differ"):
        cmp.compare(paths[0], paths[1], items_path=items, excluded=())


def test_refuses_when_the_policy_file_is_not_the_pinned_one(tmp_path, monkeypatch):
    other = tmp_path / "policy.md"
    other.write_text("not the policy\n")
    monkeypatch.setattr(cmp, "POLICY", other)
    with pytest.raises(cmp.Refusal, match="does not have the pinned hash"):
        run(tmp_path, [form(TVD)], [form(TVD)])


def test_command_line_refuses_synthetic_ids_against_the_real_input_and_writes_nothing(tmp_path, capsys):
    paths = []
    for label in ("a", "b"):
        p = tmp_path / f"{label}.json"
        p.write_text(json.dumps({"policy_sha256": PINNED, "reader": label,
                                 "items": [{"id": "synthetic:01", **form(TVD)}]}))
        paths.append(str(p))
    out_dir = tmp_path / "out"
    assert cmp.main(paths + ["--out", str(out_dir)]) == 2
    assert "REFUSED" in capsys.readouterr().out
    assert not out_dir.exists()


def test_command_line_writes_the_report_and_the_json(tmp_path, monkeypatch, capsys):
    ids = [f"synthetic:{k + 1:02d}" for k in range(6)]
    items = tmp_path / "items.jsonl"
    items.write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
    monkeypatch.setattr(cmp, "ITEMS", items)
    monkeypatch.setattr(cmp, "EXCLUDED_18", ("synthetic:01",))
    r1 = [form(TVD), form(TVD), form(TVD), form(MONO), reason("illegible"), reason("not-checkable")]
    r2 = [form(TVD), form(TVD), form(MONO), form(MONO), reason("illegible"), form(TVD)]
    paths = []
    for label, body in (("a", r1), ("b", r2)):
        p = tmp_path / f"{label}.json"
        p.write_text(json.dumps({"policy_sha256": PINNED, "reader": label,
                                 "items": [{"id": i, **b} for i, b in zip(ids, body)]}))
        paths.append(str(p))
    out_dir = tmp_path / "out"
    assert cmp.main(paths + ["--out", str(out_dir)]) == 0
    assert capsys.readouterr().out.startswith("RESULT: not measurable")
    data = json.loads((out_dir / "agreement.json").read_text())
    assert data["sets"]["all"]["full"]["kappa"]["property"]["kappa_exact"] == "1/2"
    assert data["sets"]["S_minus_18"]["n"] == 4 and data["policy_sha256"] == PINNED
    text = (out_dir / "agreement_report.md").read_text()
    assert "RESULT: not measurable" in text
    assert "| `property` | 4/6 (66.7%) | 4/6 (66.7%) | 4/4 |" in text
    assert "| kappa `property` | 0.500 | 0.500 | |" in text
    assert "same decision: 5/6 (83.3%); kappa 0.600" in text
    # Same inputs, same bytes: nothing in the outputs depends on the time or the run.
    first = (out_dir / "agreement.json").read_bytes(), (out_dir / "agreement_report.md").read_bytes()
    assert cmp.main(paths + ["--out", str(out_dir)]) == 0
    assert first == ((out_dir / "agreement.json").read_bytes(), (out_dir / "agreement_report.md").read_bytes())


_TMP = []


@pytest.fixture(autouse=True)
def _tmp_root(tmp_path):
    _TMP.append([tmp_path, 0])
    yield
    _TMP.pop()


def _tmp():
    """A fresh directory under the running test's tmp_path (a test may compare several pairs)."""
    _TMP[-1][1] += 1
    d = _TMP[-1][0] / f"run{_TMP[-1][1]}"
    d.mkdir()
    return d
