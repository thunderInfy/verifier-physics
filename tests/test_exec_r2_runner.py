"""Route (b) round 2 runner (benchmark/artifact_harvest/exec_r2/run_route_b.py) on SYNTHETIC records only, and the
cause-class table against the 2026-12-04 AMENDMENT route (b) line of benchmark/ARTIFACT_PREREG.md."""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
AH = ROOT / "benchmark" / "artifact_harvest"
sys.path.insert(0, str(AH / "exec_r2"))

import run_route_b as RB  # noqa: E402


def amendment_line():
    lines = [x for x in (ROOT / "benchmark" / "ARTIFACT_PREREG.md").read_text().splitlines()
             if x.startswith("- 2026-12-04 AMENDMENT route (b)")]
    assert len(lines) == 1
    return lines[0]


def test_class_table_equals_the_amendment_line():
    line = amendment_line()
    m = re.search(r"with its class: LEXICAL: (.*?); NOT LEXICAL: (.*?)\. Standing rulings", line)
    assert m, "enumeration not found in the AMENDMENT line"
    lex = set(re.findall(r'"([^"]*)"', m.group(1)))
    notlex = set(re.findall(r'"([^"]*)"', m.group(2)))
    assert lex == set(RB.LEXICAL)
    assert notlex == set(RB.NOT_LEXICAL)
    assert not lex & notlex


def test_every_cause_in_both_loader_files_is_classified_and_enumerated():
    names = set()
    for f in (AH / "round1" / "loader_S6.jsonl", AH / "round2_text" / "loader_v2.jsonl"):
        for x in f.read_text().splitlines():
            names.update(json.loads(x).get("all_causes") or [])
    assert names == set(RB.LEXICAL) | set(RB.NOT_LEXICAL)
    for n in names:
        RB.classify(n)


def test_unknown_cause_stops():
    with pytest.raises(RB.UnknownCause):
        RB.classify("some new cause")
    assert RB.classify("G1 position recorded twice") == RB.NOT_LEX
    assert RB.classify("typed_entry_v2: hex") == RB.LEX
    assert RB.classify("G10 other") == RB.LEX


def test_lexical_only():
    assert RB.lexical_only({"all_causes": ["G3 bare unit", "G8 incomplete"]})
    assert not RB.lexical_only({"all_causes": ["G3 bare unit", "G1 schema other"]})
    assert not RB.lexical_only({"all_causes": []})
    assert not RB.lexical_only(None)
    with pytest.raises(RB.UnknownCause):
        RB.lexical_only({"all_causes": ["G3 bare unit", "brand new"]})


def E(pos, text, factors=None, file="m.py", **kw):
    d = {"pos": pos, "text": text, "file": file, "line": 1, "computed": False, "outside": False}
    if factors is not None:
        d["factors"] = factors
    d.update(kw)
    return d


def test_adjudicated_value():
    assert RB.adjudicated_value(E("beta[2][1]", "self.dt*k2", ["1", "/4"])) == Fraction(1, 4)
    assert RB.adjudicated_value(E("alpha[2][0]", "3*self.u", ["3", "/4"])) == Fraction(3, 4)
    assert RB.adjudicated_value(E("b[1]", "1./6.", file="m.py")) == Fraction(1, 6)
    assert RB.adjudicated_value(E("b[1]", "1 / 6", file="m.jl")) == Fraction(1, 6)
    assert RB.adjudicated_value(E("b[1]", "0.1481")) == Fraction(1481, 10000)
    assert RB.adjudicated_value(E("alpha[1][0]", "1", implicit_unit={"operand": "u", "file": "m.py", "line": 1})) == 1
    assert RB.adjudicated_value(E("b[2]", "4", divisor={"text": "6", "file": "m.py", "line": 1})) == Fraction(2, 3)
    with pytest.raises(RB.NotComparable):
        RB.adjudicated_value(E("b[1]", "sqrt(2)", computed=True))
    with pytest.raises(RB.NotComparable):
        RB.adjudicated_value(E("b[1]", "self.u"))


def X(v, kind="exact"):
    return {"value": str(v) if kind == "exact" else "%d/%d" % Fraction(v).as_integer_ratio(), "kind": kind}


def test_equality_rule():
    assert RB.equal(X(Fraction(1, 6)), Fraction(1, 6))
    assert not RB.equal(X(Fraction(1, 6)), Fraction(1666, 10000))
    assert RB.equal(X(1 / 6, "double"), Fraction(1, 6))            # executed double == nearest double
    assert not RB.equal(X(1 / 6, "double"), Fraction(1666, 10000))
    assert not RB.equal(X(Fraction(1, 6)), Fraction(1 / 6))          # exact code value vs a double literal


def so_out(**over):
    d = {"status": "ACCEPTING", "form": "shu_osher", "positions_from": "code", "c_source": "time argument",
         "positions": {"alpha[1][0]": X(1), "beta[1][0]": X(1), "alpha[2][0]": X(Fraction(1, 2)),
                       "alpha[2][1]": X(Fraction(1, 2)), "beta[2][1]": X(Fraction(1, 2))},
         "c": {"c[1]": X(0), "c[2]": X(1)},
         "butcher": {"A[2][1]": X(1), "b[1]": X(Fraction(1, 2)), "b[2]": X(Fraction(1, 2)), "c[1]": X(0), "c[2]": X(1)},
         "unmapped": {}}
    d.update(over)
    return d


def so_rec(entries=None, form="shu_osher"):
    if entries is None:
        entries = [E("alpha[1][0]", "u", ["1"]), E("beta[1][0]", "dt*k", ["1"]), E("alpha[2][0]", "u", ["1", "/2"]),
                   E("alpha[2][1]", "u1", ["1", "/2"]), E("beta[2][1]", "dt*k", ["1", "/2"])]
    return {"artifact_id": "T0001.1", "form": form, "file": "m.py", "lines": [1, 9], "type_T": True,
            "step_code": True, "entries": entries}


def test_compare_reproduced_and_failures():
    assert RB.compare(so_rec(), so_out())["reproduced"]
    r = RB.compare(so_rec(), so_out())
    assert not r["extra"] and not r["problem"]
    bad = so_rec([E("alpha[1][0]", "u", ["1"]), E("beta[1][0]", "dt*k", ["2"])])
    r = RB.compare(bad, so_out())
    assert not r["reproduced"] and r["mismatch"][0]["pos"] == "beta[1][0]"
    # record omits beta[2][1]: an extra non-c coefficient
    short = so_rec([e for e in so_rec()["entries"] if e["pos"] != "beta[2][1]"])
    r = RB.compare(short, so_out())
    assert r["reproduced"] and [x["pos"] for x in r["extra"]] == ["beta[2][1]"]
    # unmapped coefficient
    r = RB.compare(so_rec(), so_out(unmapped={"u0coef[2]": X(2)}))
    assert r["extra"] and r["extra"][0]["unmapped"]
    # position recorded twice
    dup = so_rec(so_rec()["entries"] + [E("beta[1][0]", "dt*k", ["1"])])
    assert RB.compare(dup, so_out())["problem"]
    # a recorded zero the code does not produce agrees; a recorded nonzero it does not produce does not
    z = so_rec(so_rec()["entries"] + [E("beta[2][0]", "0")])
    assert RB.compare(z, so_out())["reproduced"]
    nz = so_rec(so_rec()["entries"] + [E("beta[2][0]", "1")])
    assert not RB.compare(nz, so_out())["reproduced"]
    # c in the record but not executed
    rc = so_rec(so_rec()["entries"] + [E("c[2]", "1")])
    assert RB.compare(rc, so_out())["reproduced"]
    assert RB.compare(rc, so_out(c=None))["missing_c"] == ["c[2]"]
    # Butcher record against a Shu-Osher adapter: compared on the adapter's Butcher reading
    bu = so_rec([E("A[2][1]", "1"), E("b[1]", "0.5"), E("b[2]", "0.5")], form="butcher")
    assert RB.compare(bu, so_out())["reproduced"]
    # Shu-Osher record against a Butcher-only adapter: not comparable
    assert RB.compare(so_rec(), so_out(form="butcher"))["problem"]


def test_item_and_verdicts_flag_inconsistent_c():
    # SSPRK(3,3) with c = (0, 0, 0): autonomous order 3 holds, the stage times are inconsistent
    out = {"c_source": "time argument", "butcher": {
        "A[2][1]": X(1), "A[3][1]": X(Fraction(1, 4)), "A[3][2]": X(Fraction(1, 4)),
        "b[1]": X(Fraction(1, 6)), "b[2]": X(Fraction(1, 6)), "b[3]": X(Fraction(2, 3)),
        "c[1]": X(0), "c[2]": X(0), "c[3]": X(0)}}
    it = RB.item_of(out, "x")
    assert len(it["A"]) == 3 and it["table_kind"] == "COMPUTED" and it["c"] is not None
    ver = RB.RT.verdicts_of(it)
    assert ver["orders"][3]["autonomous"]["label"] == "VERIFIED"
    assert ver["orders"][3]["nonautonomous"]["label"] == "NOT-CERTIFIED"
    cands, _ = RB.RT.negatives({"repository": "r", "chunk": "c", "artifact_id": "x"}, ver, "f:1-2")
    assert any(c["label"] == "NOT-CERTIFIED" and c["p"] == 1 for c in cands)


# ---------------------------------------------------------------- end to end on a synthetic tree

def write_tree(tmp, r1_causes, v2_causes, v2_row="verbatim_refusal", record_entries=None, man_status="ACCEPTING"):
    chunk = "o__r__c1of1"
    (tmp / "records" / chunk).mkdir(parents=True)
    (tmp / "outs").mkdir()
    art = so_rec(record_entries)
    (tmp / "records" / chunk / "adjudicated.json").write_text(json.dumps(
        {"repository": "o/r", "regions": [{"id": "T0001", "outcome": "artifacts", "artifacts": [art]}]}))
    r1 = [{"repository": "o/r", "chunk": chunk, "artifact_id": "T0001.1", "file": "m.py", "lines": [1, 9],
           "type_T": True, "row": "schema_refusal", "all_causes": r1_causes},
          {"repository": "o/r", "chunk": chunk, "artifact_id": "T0001.9", "file": "z.py", "lines": [1, 2],
           "type_T": False, "row": "not_type_T", "all_causes": []}]
    (tmp / "r1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in r1))
    v2 = [{"repository": "o/r", "chunk": chunk, "artifact_id": "T0001.1", "row": v2_row, "all_causes": v2_causes}]
    (tmp / "v2.jsonl").write_text("".join(json.dumps(x) + "\n" for x in v2))
    (tmp / "manifest.json").write_text(json.dumps({"artifacts": [
        {"repository": "o/r", "artifact_id": "T0001.1", "status": man_status, "seen_by_spike": False}]}))
    (tmp / "outs" / "o__r.json").write_text(json.dumps({"repository": "o/r", "adapter_sha256": "0",
                                                         "artifacts": [dict(so_out(), artifact_id="T0001.1")]}))
    return ["--outs", str(tmp / "outs"), "--manifest", str(tmp / "manifest.json"), "--records",
            str(tmp / "records"), "--round1", str(tmp / "r1.jsonl"), "--v2-loader", str(tmp / "v2.jsonl"),
            "--dest", str(tmp / "dest")]


def summary(tmp):
    return json.loads((tmp / "dest" / "summary.json").read_text())


def test_end_to_end_typed_by_b(tmp_path):
    args = write_tree(tmp_path, ["G1 schema other"], ["G3 bare unit"])
    assert RB.main(args) == 0
    s = summary(tmp_path)
    assert s["n"] == 1 and s["total"]["b"] == 1 and s["total"]["a"] == 0 and s["total"]["either"] == 1
    assert (tmp_path / "dest" / "report.md").read_text().startswith("# Route (b)")
    v = [json.loads(x) for x in (tmp_path / "dest" / "verdicts.jsonl").read_text().splitlines()]
    assert v[0]["orders"]["2"]["autonomous"]["label"] == "VERIFIED"


def test_end_to_end_not_lexical_under_both(tmp_path):
    args = write_tree(tmp_path, ["G1 schema other"], ["G1 schema other", "G3 bare unit"])
    assert RB.main(args) == 0
    assert summary(tmp_path)["total"]["b"] == 0


def test_end_to_end_round1_qualifies_alone(tmp_path):
    args = write_tree(tmp_path, ["G8 incomplete"], ["G1 schema other"])
    assert RB.main(args) == 0
    assert summary(tmp_path)["total"]["b"] == 1


def test_end_to_end_mismatch_not_typed(tmp_path):
    ents = so_rec()["entries"][:-1] + [E("beta[2][1]", "dt*k", ["1", "/3"])]
    args = write_tree(tmp_path, ["G8 incomplete"], ["G8 incomplete"], record_entries=ents)
    assert RB.main(args) == 0
    s = summary(tmp_path)
    assert s["total"]["b"] == 0
    row = json.loads((tmp_path / "dest" / "route_b.jsonl").read_text().splitlines()[0])
    assert row["why_not_b"] == "an adjudicated position is not reproduced"


def test_end_to_end_non_accepting_and_union_with_a(tmp_path):
    args = write_tree(tmp_path, ["G8 incomplete"], [], v2_row="typed", man_status="NON-ACCEPTING")
    assert RB.main(args) == 0
    s = summary(tmp_path)
    assert s["total"]["a"] == 1 and s["total"]["b"] == 0 and s["total"]["either"] == 1


def test_end_to_end_unknown_cause_stops(tmp_path):
    args = write_tree(tmp_path, ["G8 incomplete", "never seen"], ["G8 incomplete"])
    assert RB.main(args) == 3
    assert not (tmp_path / "dest").exists()
