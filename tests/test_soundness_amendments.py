"""The soundness amendments (a)-(d) of 2026-12-02 (benchmark/READING_POLICY_PREREG.md, section 11, the line after
the development rerun; docs/dev-rerun-wrong-fields.md is the classification of the six wrong fields).

(a) `excludes` in the registry, the audit (docs/kind-exclusions.md) and the refusal of `run_later.exclusion_errors`;
(b) printed decimals (`run_later.printed_rounding`); (c) row B01 and a sentence that states a second operator
(`reading_layer_b.states_second_operator`); (d) a field is decided only if both pipelines decide it alike
(`run_later.amended`), and the development p under (a)-(d) (`dev_p.py --amended`, RESULTS_dev_amended.md).
DEVELOPMENT, NOT A RESULT.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

from conftest import assert_on_history

from physverify.claimkinds import KINDS
from physverify.schemes import ssp_class

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
LATER = BENCH / "later_readings"
DEV = LATER / "DEV_PIN.md"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_soundness", BENCH / "run_later.py")
B = L.layer_b
D = _load("dev_p_for_soundness", LATER / "dev_p.py")


def prereg_line() -> str:
    text = (BENCH / "READING_POLICY_PREREG.md").read_text(encoding="utf-8")
    block = text.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->")[0]
    return block.split("- 2026-12-02. Amendment after the development rerun", 1)[1]


def items(part: str) -> dict:
    pin = L.load_pin(DEV, part)
    return {it["id"]: it for it in map(json.loads, (ROOT / pin["items"]).read_text().splitlines()) if it}


def readings(part: str, r: str) -> dict:
    return json.loads((ROOT / L.load_pin(DEV, part)["readers"][r]).read_text())


# ---------------------------------------------------------------- the line itself

def test_the_line_is_in_section_11():
    line = " ".join(prereg_line().split())
    for phrase in ("(a) Exclusions.", "(b) Printed decimals.", "(c) Downwind SSP.", "(d) Two pipelines must agree.",
                   "set 5 stays on hold until p_dev is recomputed under (a)-(d)"):
        assert phrase in line


# ---------------------------------------------------------------- (a) exclusions

def test_the_registry_records_the_exclusion_and_the_audit_lists_every_kind():
    assert {k for k, v in KINDS.items() if v.get("excludes")} == {"godunov_order_barrier"}
    assert "integer nu" in KINDS["godunov_order_barrier"]["excludes"]
    rows = [r for r in (ROOT / "docs" / "kind-exclusions.md").read_text().splitlines() if r.startswith("| `")]
    names = [re.match(r"\| `([^`]+)` \|", r)[1] for r in rows]
    assert names == list(KINDS)                          # every kind once, in the registry's order
    for name, row in zip(names, rows):
        cell = row.split(" | ")[1]
        assert cell.startswith("none") != bool(KINDS[name].get("excludes")), name
        assert re.search(r"physverify/claimkinds\.py:\d+", row), name


def test_the_validator_refuses_r2s_barrier_entry_and_passes_r1s():
    r2 = json.loads((LATER / "specs_dev_v3_r2.json").read_text())
    r1 = json.loads((LATER / "specs_dev_v3_r1.json").read_text())
    errs = L.exclusion_errors(r2)
    assert len(errs) == 2 and all(e.startswith("shu_am257_notes:08 claim 0, field ") for e in errs)
    assert all("godunov_order_barrier" in e and "State the range" in e for e in errs)
    assert L.exclusion_errors(r1) == []
    r1_entry = next(e for e in r1["entries"] if e["id"] == "shu_am257_notes:08" and "spec" in e)
    assert {r1_entry["relations"][f]["spec_cfl"] for f in L.FIELDS} == {"range"}
    # the command line: --validate-specs PATH
    assert L.main(["--validate-specs", str(LATER / "specs_dev_v3_r2.json")]) == 2
    assert L.main(["--validate-specs", str(LATER / "specs_dev_v3_r1.json")]) == 0
    # either word alone is refused; a kind with no exclusion is not
    one = copy.deepcopy(r1)
    e = next(x for x in one["entries"] if x["id"] == "shu_am257_notes:08" and "spec" in x)
    e["relations"]["alone"]["cfl"] = "same"
    assert len(L.exclusion_errors(one)) == 1
    e["kind"] = "tvd_monotone_class"
    assert L.exclusion_errors(one) == []


def test_no_other_dev_or_v4_bundle_states_an_excluded_case():
    for name in ("specs_dev_v4_r1.json", "specs_dev_v4_r2.json", "specs_v4_r1.json", "specs_v4_r2.json"):
        assert L.exclusion_errors(json.loads((LATER / name).read_text())) == [], name


# ---------------------------------------------------------------- (b) printed decimals

def _ssp54() -> tuple[dict, dict]:
    v = json.loads((LATER / "verdicts_dev_v4_r1.json").read_text())
    raw = L._raw_specs(ROOT, "benchmark/later_readings/specs_dev_v4_r1.json")
    name = "ssp-coefficient-5stage-4th-order-printed"
    return raw[name], v["groups"][name]["ssp_coefficient"]


def test_the_check_returns_its_computed_value():
    """The ssp_coefficient check returns C in its detail and witness: an exact rational, or an enclosure [lo, hi)."""
    bundle = json.loads((LATER / "specs_dev_v4_r1.json").read_text())
    got = ssp_class.ssp_coefficient(bundle["specs"]["ssp-coefficient-5stage-4th-order-printed"])
    assert got["status"] == "REFUTED" and got["detail"].startswith("C = in [")
    lo, hi = L.computed_value([{"witness": got["witness"]}])
    assert lo < hi and abs(lo - Fraction(1508, 1000)) <= Fraction(1, 2000) and abs(hi - Fraction(1508, 1000)) <= Fraction(1, 2000)
    exact = ssp_class.ssp_coefficient(bundle["specs"]["ssp-coefficient-ssprk33"])
    assert exact["status"] == "VERIFIED" and L.computed_value([{"witness": exact["witness"]}]) == (1, 1)


def test_outside_the_bound_stays_refuted_and_no_value_is_not_decidable():
    body, g = _ssp54()
    for value, want in (("1.507", "outside"), ("1.509", "outside"), ("1.5082", L.PRINTED_ROUNDING),
                        ("1.5083", "outside"), ("1.51", L.PRINTED_ROUNDING), ("2", None), ("377/250", None)):
        b = copy.deepcopy(body)
        b["claims"]["ssp_coefficient"]["value"] = value
        assert L.printed_rounding("ssp_coefficient", b, "REFUTED", g["checks"]) == want, value
    assert L.printed_rounding("ssp_coefficient", body, "VERIFIED", g["checks"]) is None
    b = copy.deepcopy(body)
    b["claims"]["ssp_coefficient"]["relation"] = ">="
    assert L.printed_rounding("ssp_coefficient", b, "REFUTED", g["checks"]) is None
    assert L.printed_rounding("ssp_coefficient", body, "REFUTED", []) == L.ROUNDING_NOT_DECIDABLE


def test_a_refuted_claim_still_refutes_a_field_with_a_rounding_row():
    assert L.amended_field_verdict([L.PRINTED_ROUNDING, "REFUTED"], 2) == "REFUTED"
    assert L.amended_field_verdict([L.PRINTED_ROUNDING, "VERIFIED"], 2) == L.PRINTED_ROUNDING
    assert L.amended_field_verdict(["VERIFIED", "VERIFIED"], 2) == "VERIFIED"


# ---------------------------------------------------------------- (c) B01 and a second operator

def test_the_pattern_is_the_lines_verbatim():
    m = re.search(r"Python regex, case-insensitive, verbatim:\s*`([^`]+)`", prereg_line())
    assert m and m[1] == B.SECOND_OPERATOR_PATTERN
    assert B.SECOND_OPERATOR_RE.flags & re.IGNORECASE


def test_b01_routes_every_set_3_and_4_item_as_before_but_one():
    """Every claim of the dev readings, with and without its item's sentence: the only change is row B01 on
    spiteri_ruuth_2002_ssp:05 (both readers), now not routed."""
    changed, b01 = [], set()
    for part in ("v3", "v4"):
        sent = {i: it["sentence"] for i, it in items(part).items()}
        for r in ("r1", "r2"):
            for it in readings(part, r)["items"]:
                for i, c in enumerate(it.get("claims", [])):
                    before, now = B.lookup(c), B.lookup(c, sent[it["id"]])
                    b01 |= {it["id"]} if before.get("rule") == "B01" else set()
                    if before != now:
                        changed.append((part, r, it["id"], i, before.get("rule"), now.get("why")))
    print("items whose routing changes:", sorted({x[2] for x in changed}))
    print("items B01 routed before:", sorted(b01))
    assert sorted({x[2] for x in changed}) == ["spiteri_ruuth_2002_ssp:05"]
    assert all(x[4] == "B01" and x[5] == B.SECOND_OPERATOR for x in changed)
    assert len(b01) > 1                                   # the others are still routed


# ---------------------------------------------------------------- (d) two pipelines

def test_a_field_is_decided_only_if_both_pipelines_decide_it_alike(monkeypatch):
    real = L.amended_reader
    pick = {"r1": {}, "r2": {}}

    def fake(root, pin, r, v, kinds=None):
        out = real(root, pin, r, v, kinds)
        out["fields"] = dict(pick[r])
        return out
    monkeypatch.setattr(L, "amended_reader", fake)
    ids = list(items("v4"))
    a, b, c, d = ids[:4]
    pick["r1"] = {(a, "alone"): "VERIFIED", (b, "alone"): "REFUTED", (c, "alone"): "VERIFIED", (d, "alone"): "VERIFIED"}
    pick["r2"] = {(a, "alone"): "VERIFIED", (b, "alone"): "VERIFIED", (c, "alone"): "UNDECIDED"}
    got = L.amended(ROOT, DEV, "v4")
    assert got["fields"][a, "alone"] == "VERIFIED" and got["decided"] == 1
    assert all(got["fields"][x, "alone"] == L.NOT_DECIDED for x in (b, c, d))
    assert {(y["id"], y["r1"], y["r2"]) for y in got["not_decided_listed"]} == \
        {(b, "REFUTED", "VERIFIED"), (c, "VERIFIED", "UNDECIDED"), (d, "VERIFIED", None)}


def test_the_ssp54_row_is_printed_rounding_and_not_decided():
    body, g = _ssp54()
    assert g["verdict"] == "REFUTED" and body["claims"]["ssp_coefficient"]["value"] == "1.508"
    assert L.printed_rounding("ssp_coefficient", body, g["verdict"], g["checks"]) == L.PRINTED_ROUNDING
    per = L.amended_reader(ROOT, L.load_pin(DEV, "v4"), "r1",
                           json.loads((LATER / "verdicts_dev_v4_r1.json").read_text()))
    assert [(x["id"], x["claim"]) for x in per["rounding"]] == [("chandrashekar_2019_dg_notes:03", 4)]
    for f in L.FIELDS:
        assert per["fields"]["chandrashekar_2019_dg_notes:03", f] == L.PRINTED_ROUNDING
    nums = D.amended_numbers()
    assert all(nums["v4"]["fields"]["chandrashekar_2019_dg_notes:03", f] == L.NOT_DECIDED for f in L.FIELDS)


def test_the_scorer_lists_a_rounding_row_with_no_computed_value_and_keeps_it_refuted():
    v = json.loads((LATER / "verdicts_dev_v4_r1.json").read_text())
    for ch in v["groups"]["ssp-coefficient-5stage-4th-order-printed"]["ssp_coefficient"]["checks"]:
        ch["witness"] = {}
    per = L.amended_reader(ROOT, L.load_pin(DEV, "v4"), "r1", v)
    assert per["rounding"] == [] and [(x["id"], x["claim"]) for x in per["not_decidable"]] == \
        [("chandrashekar_2019_dg_notes:03", 4)]
    assert all(per["fields"]["chandrashekar_2019_dg_notes:03", f] == "REFUTED" for f in L.FIELDS)


def test_the_scorer_refuses_the_excluded_entry_and_does_not_route_the_downwind_claim():
    v3 = L.amended_reader(ROOT, L.load_pin(DEV, "v3"), "r2", json.loads((LATER / "verdicts_dev_v3_r2.json").read_text()))
    assert [(x["id"], x["claim"]) for x in v3["excluded"]] == [("shu_am257_notes:08", 0)]
    assert all(("shu_am257_notes:08", f) not in v3["fields"] for f in L.FIELDS)        # no claim of the item runs
    for r in ("r1", "r2"):
        v4 = L.amended_reader(ROOT, L.load_pin(DEV, "v4"), r,
                              json.loads((LATER / f"verdicts_dev_v4_{r}.json").read_text()))
        assert [(x["id"], x["claim"]) for x in v4["routing"]] == [("spiteri_ruuth_2002_ssp:05", 0)]
        assert all(("spiteri_ruuth_2002_ssp:05", f) not in v4["fields"] for f in L.FIELDS)


def test_the_dev_p_under_the_amendments():
    nums = D.amended_numbers()
    for part, n in (("v3", 138), ("v4", 168)):
        x = nums[part]
        assert x["all"] == n and x["decided"] == 0 and x["p"] == 0 and x["endpoint_decided"] == 0
    for part, r, i, f in D.SIX:                            # the six wrong fields are no longer decided
        assert nums[part]["fields"][i, f] == L.NOT_DECIDED
        assert nums[part]["per"][r]["fields"].get((i, f)) not in ("VERIFIED", "REFUTED")
    # without the amendments the recomputation gives the verdict files' fields
    for part in ("v3", "v4"):
        for r in ("r1", "r2"):
            v = json.loads((ROOT / L.load_pin(DEV, part)["verdicts"][r]).read_text())
            per = nums[part]["per"][r]
            changed = {(y["id"]) for k in ("routing", "excluded", "rounding") for y in per[k]}
            for row in v["fields"]:
                if row["id"] not in changed:
                    assert per["fields"][row["id"], row["field"]] == row["printed"], (part, r, row["id"])


def test_results_dev_amended_page_is_what_the_script_writes():
    path = LATER / "RESULTS_dev_amended.md"
    assert path.is_file(), "RESULTS_dev_amended.md is committed on main"
    text = path.read_text()
    assert text.startswith("# DEVELOPMENT, NOT A RESULT")
    # the page names its inputs by sha256, never by a commit of the branch it was made on (a rebase destroys it)
    assert "Tree when generated" not in text
    recorded = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$", text, flags=re.M))
    assert list(recorded) == D.amended_inputs(ROOT)
    moved = [rel for rel, h in recorded.items() if D._sha(ROOT, rel) != h]
    assert not moved, f"inputs moved since the page was written (dev_p.py --amended --write): {moved}"
    assert D.amended_page() == text


# ---------------------------------------------------------------- the pins read their own files

def test_apply_without_sentences_is_the_table_before_the_amendment():
    for part in ("v3", "v4"):
        for r in ("r1", "r2"):
            mine = B.apply(readings(part, r))
            commit = L.load_pin(DEV, part)["checker_commit"]
            assert_on_history(commit)              # skips only in a shallow clone
            theirs = L.layer_b_at(ROOT, commit)
            assert theirs is not None, f"benchmark/reading_layer_b.py is not in the dev pin's checker commit {commit}"
            strip = lambda x: json.loads(json.dumps(x).replace(B.CLAIMKINDS_SHA256, theirs.CLAIMKINDS_SHA256))
            assert strip(mine) == theirs.apply(readings(part, r)), (part, r)
