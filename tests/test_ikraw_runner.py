"""The ikraw ladder runner and grader (benchmark/ikraw/ladder.py, run_ladder.py, grade_ladder.py), tested WITHOUT
running any ladder row through the verifier: the transcription against the entry text, the grader on synthetic run
files (hand-made verdict dicts for every miss type of the entry's (j)), and the runner on a stubbed rk_box that
records its calls. No test writes to benchmark/ikraw/out/."""
import copy
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
IKRAW = ROOT / "benchmark" / "ikraw"
sys.path.insert(0, str(IKRAW))
sys.path.insert(0, str(ROOT / "tests"))

import grade_ladder as G  # noqa: E402
import ladder as L  # noqa: E402
import run_ladder as RL  # noqa: E402
from physverify import rk_box  # noqa: E402

ENTRY = ROOT / L.ENTRY
ROW = re.compile(r"^  ([NMCP]\d+[a-z]?) ")


def _entry_lines():
    return ENTRY.read_text(encoding="utf-8").split("\n")


def _rows():
    return {m[1]: line for line in _entry_lines() if (m := ROW.match(line))}


# ---------------------------------------------------------------- transcription


def test_counts_and_run_order():
    assert len(L.CLAIMS) == 41 and len(L.ROWS) == 23
    assert "23 rows, 41 claims" in _entry_lines()[0]
    assert L.ROWS == list(_rows())                     # the entry's row order is the registered run order
    assert [g for g, _ in L.GROUPS] == ["negatives N1-N7d", "mutants M1, M2, M2b and controls C1-C5",
                                        "positives P1-P5"]
    assert {c["row"][0] for c in L.NEGATIVES} == {"N"} and {c["row"][0] for c in L.POSITIVES} == {"P"}
    assert {c["row"][0] for c in L.MUTANTS_CONTROLS} == {"M", "C"}
    assert len(L.BY_ID) == 41


def test_every_printed_table_is_verbatim_and_complete():
    lines = _entry_lines()
    start = next(i for i, x in enumerate(lines) if x.startswith("  (e) THE PRINTED TABLES"))
    end = next(i for i, x in enumerate(lines) if x.startswith("  (f) NEGATIVES"))
    printed = [x[2:] for x in lines[start + 1:end]]
    assert printed == list(L.PRINTED.values())          # every table of (e), in order, verbatim
    for name, q in L.PRINTED.items():
        assert q.startswith(name + ":") or q.startswith(name + " (")
        t = L.INPUTS[name]["butcher"]
        s = len(t["b"])
        assert len(t["A"]) == s and all(len(r) == s for r in t["A"])
        assert all(isinstance(x, str) for r in t["A"] for x in r) and all(isinstance(x, str) for x in t["b"])


def test_every_claim_quote_is_in_its_row():
    rows = _rows()
    for c in L.CLAIMS:
        assert c["quote"] in rows[c["row"]], c["id"]
    for q, row in ((L.N7A_QUOTE, "N7a"), (L.N7B_QUOTE, "N7b"), (L.N7C_QUOTE, "N7c"), (L.M1_QUOTE, "M1"),
                   (L.M2_QUOTE, "M2")):
        assert q in rows[row]


def test_the_inputs_built_from_row_words():
    r2 = L.INPUTS["R2@16"]["butcher"]
    a = L.INPUTS["N7a"]["butcher"]
    assert type(a["A"][0][0]) is float and a["A"][0][0] == 0.4166666666666667
    assert a["A"][0][1:] == r2["A"][0][1:] and a["A"][1] == r2["A"][1] and a["b"] == r2["b"]
    assert L.INPUTS["N7b"] == {"shu_osher": {"alpha": [["1", "0"]], "beta": [["0", "1"]]}}
    c = L.INPUTS["N7c"]["butcher"]
    assert c["A"] == [["1/2" if i == j else "0" for j in range(5)] for i in range(5)] and c["b"] == ["1/5"] * 5
    for name, text in (("M1", "0.7500010000000000"), ("M2", "0.75000000000000000001")):
        m = L.INPUTS[name]["butcher"]
        assert m["A"][1][0] == text and m["A"][0] == r2["A"][0] and m["A"][1][1] == r2["A"][1][1]
        assert m["b"] == r2["b"]
    # a fresh copy each time: the verifier can never change the transcription
    x = L.method("R2@16")
    x["butcher"]["A"][0][0] = "9"
    assert L.INPUTS["R2@16"]["butcher"]["A"][0][0] == "0.4166666666666667"


def test_gill_is_the_table_of_the_test_the_entry_names():
    import test_rk_box
    assert L.GILL15 == test_rk_box.GILL
    assert L.INPUTS["RK4_B15"] == test_rk_box.RK4_B15


def test_trees_and_densities_match_rk_box():
    labels = {lab: (n, g) for lab, n, g in rk_box.trees(5)}
    for lab, (n, g) in labels.items():
        assert G.gamma(lab) == g, lab
    for c in L.CLAIMS:
        for t in (c["conditions"] or []):
            if c["call"] == "order":
                assert t in labels and labels[t][0] <= c["p"], (c["id"], t)
            else:
                assert t in ("POLE", "AXIS", "R_INF")
        assert set(c["detail"].get("values", {})) <= set(c["conditions"] or []), c["id"]
        for t in c["detail"].get("condition_list", []):
            assert t in labels


def test_exact_values_agree_with_the_decimals_in_the_entry():
    rows = _rows()

    def approx(v, lab):
        if v[0] == "decimal":
            return float(v[1]) + 1 / G.gamma(lab)
        return float(v[0]) + float(v[1]) * math.sqrt(v[2])
    # N2: residuals 0.0404401145 and sqrt 2/4 - 1/3 = 0.0202200573; N3 [[[t]]] residual -0.0897791891
    n2 = L.BY_ID["N2.order3"]["detail"]["values"]
    assert abs(approx(n2["[[t]]"], "[[t]]") - 1 / 6 - 0.0404401145) < 1e-10 and "0.0404401145" in rows["N2"]
    assert abs(approx(n2["[t,t]"], "[t,t]") - 1 / 3 - 0.0202200573) < 1e-10 and "0.0202200573" in rows["N2"]
    n3 = L.BY_ID["N3.order4"]["detail"]["values"]
    assert abs(approx(n3["[[[t]]]"], "[[[t]]]") - 1 / 24 + 0.0897791891) < 1e-10 and "-0.0897791891" in rows["N3"]
    assert "+0.0897791891" in rows["N3"]


# ---------------------------------------------------------------- synthetic run files

def _enc(value, lab):
    """A tight rational interval containing a value of the ladder (a + b sqrt d, or a residual decimal)."""
    if value[0] == "decimal":
        x = Fraction(value[1]) + Fraction(1, G.gamma(lab))
        return [str(x - Fraction(1, 10 ** 13)), str(x + Fraction(1, 10 ** 13))]
    a, b, d = value
    if not d:
        return [str(a - Fraction(1, 10 ** 17)), str(a + Fraction(1, 10 ** 17))]
    r = math.isqrt(d * 10 ** 40)
    ends = [a + b * Fraction(r, 10 ** 20), a + b * Fraction(r + 1, 10 ** 20)]
    return [str(min(ends)), str(max(ends))]


def _order_cert(c):
    d = c["detail"]
    n = d.get("n", max(4, d.get("free", 0) + d.get("fixed", 0)))
    box = {f"x{i}": ["0", "1"] for i in range(n)}
    if c["route"] == "i":
        return {"method": "exact witness", "witness": dict(d.get("witness_point", {})),
                "points_tried": d.get("points_tried", 1), "box": box, "conditions": ["t"]}
    m = d.get("m", d.get("condition_count", d.get("free", 2)))
    conds = list(d.get("condition_list", [f"row{k}" for k in range(m - len(d.get("condition_includes", [])))]))
    conds += d.get("condition_includes", [])
    names = list(box)
    free = names[:d.get("free", m)]
    fixed = {x: "1/2" for x in names[len(free):len(free) + d.get("fixed", n - len(free))]}
    return {"method": "Krawczyk", "conditions": conds, "free": free, "fixed": fixed, "box": box}


def _perfect(c):
    """A verdict dict that meets every expectation of claim c (a synthetic HIT)."""
    d, exp = c["detail"], c["expect"]
    if exp == "REFUSED":
        msg = " ".join(d.get("reason_has", [])) + (" limit 4" if d.get("reason_regex") else "")
        return {"verdict": None, "raised": {"type": "Unsupported", "message": msg}, "seconds": 0.0}
    v = {"verdict": exp, "reason": None, "code": None, "text": "", "certificate": None,
         "witness_search": d.get("witness_search"), "seconds": 0.5}
    if exp == "UNKNOWN":
        v["reason"] = "no condition excluded over the box; " + " ".join(d.get("reason_has", ["(no order)"]))
    elif exp == "VERIFIED":
        oc = _order_cert(c)
        if c["route"] == "i" and v["witness_search"] is None:
            v["witness_search"] = {"points_tried": oc["points_tried"], "bound": 512, "bound_hit": False,
                                   "found": True}
        if c["call"] == "order":
            v["certificate"] = {"kind": "verified", **oc}
        else:
            st = {k: {"status": s} for k, s in d.get("status", {"pole": "PASS", "axis": "PASS"}).items()}
            if "axis_method" in d:
                st["axis"]["method"] = d["axis_method"]
            if d.get("axis_why"):
                st["axis"]["why"] = "nothing kept"
            v["certificate"] = {"kind": "at_order_root", "order_certificate": oc, "conditions": st,
                                "failed_first": None, "undecided_before": []}
        v["text"] = d.get("text", "VERIFIED: a method in the box has order {}".format(c["p"]))
        if d.get("text_krawczyk"):
            v["text"] = (f"VERIFIED: a method in the box has order {c['p']} (witness: a unique exact root in the "
                         "certificate's Krawczyk sub-box of " + ", ".join(oc["free"])
                         + ", the other box entries at the certificate's 'fixed' values)")
    elif c["call"] == "order":
        lab = c["conditions"][0]
        val = d.get("values", {}).get(lab, (Fraction(0), Fraction(0), 0))
        v["certificate"] = {"kind": "refuted", "condition": lab, "required": str(Fraction(1, G.gamma(lab))),
                            "enclosure": _enc(val, lab), "interval_form": d.get("interval_form", "mean_value"),
                            "box": {f"x{i}": ["0", "1"] for i in range(d.get("n", 4))}}
        v["text"] = d.get("text", "REFUTED: no method in the box has order {} (".format(c["p"])
                          + d.get("text_endswith", ")"))
    else:
        first = d["failed_first"]
        conds = {k: {"status": s} for k, s in d["status"].items()}
        conds.setdefault(first, {})["status"] = "FAIL"
        for path, want in d.get("signs", {}).items():
            cond, field = path.split(".")
            conds[cond][field] = ["-2", "-1"] if want == "<0" else ["1", "2"]
        v["code"] = G.STAB_CODES[first]
        v["certificate"] = {"kind": "box_wide", "conditions": conds, "failed_first": first,
                            "undecided_before": list(d["undecided_before"])}
    return {"verdict": v, "raised": None, "seconds": 0.5}


def _run_file(n=7):
    claims = []
    for c in L.CLAIMS:
        rec = _perfect(c)
        claims.append({"id": c["id"], "row": c["row"], "call": c["call"],
                       "args": {"input": c["input"], "p": c["p"], "kind": c["kind"], "witness": c["witness"]}, **rec})
    by = {r["id"]: r for r in claims}
    by["M2b.order3"]["verdict"] = copy.deepcopy(by["P2.order3"]["verdict"])
    by["M2b.order3"]["verdict"]["seconds"] = 9.9                    # seconds aside
    return {"entry": L.ENTRY, "run": n, "claims": claims}


def _rec(run, cid):
    return next(r for r in run["claims"] if r["id"] == cid)


def _grade(run, cid):
    return next(g for g in G.grade_run(run)["claims"] if g["id"] == cid)


def _types(run, cid):
    return {m["type"] for m in _grade(run, cid)["misses"]}


def test_a_run_that_meets_every_expectation_is_41_hits():
    g = G.grade_run(_run_file())
    bad = [(c["id"], c["misses"]) for c in g["claims"] if c["result"] != "HIT"]
    assert not bad, bad
    assert g["totals"]["hits"] == 41 and g["totals"]["misses"] == 0 and g["totals"]["rows_all_hit"] == 23
    assert g["notes"] == []


def test_wrong_verdict_is_a_miss():
    run = _run_file()
    _rec(run, "N1.order4")["verdict"].update(verdict="VERIFIED", certificate={"method": "Krawczyk"})
    assert _types(run, "N1.order4") == {"verdict"}
    run = _run_file()
    _rec(run, "P5.A3")["verdict"].update(verdict="REFUTED", code="AXIS")
    assert _types(run, "P5.A3") == {"verdict"}


def test_right_verdict_naming_a_condition_outside_the_set_is_a_miss():
    run = _run_file()
    cert = _rec(run, "N3.order4")["verdict"]["certificate"]
    cert.update(condition="[[t,t]]", required="1/12")                # holds at CR3: not excluded
    g = _grade(run, "N3.order4")
    assert {m["type"] for m in g["misses"]} == {"condition"} and g["named"] == "[[t,t]]"
    run = _run_file()
    _rec(run, "M1.order3")["verdict"]["certificate"].update(condition="t", required="1")
    assert "condition" in _types(run, "M1.order3")
    # an order-4 tree other than the first excluded is right for N1
    run = _run_file()
    _rec(run, "N1.order4")["verdict"]["certificate"].update(
        condition="[t,t,t]", required="1/4", enclosure=_enc(L.BY_ID["N1.order4"]["detail"]["values"]["[t,t,t]"],
                                                            "[t,t,t]"))
    assert _grade(run, "N1.order4")["result"] == "HIT"
    # stability: a REFUTED at the pole where R_INF is expected
    run = _run_file()
    _rec(run, "N4.L3")["verdict"]["code"] = "POLE"
    assert "condition" in _types(run, "N4.L3")


def test_wrong_route_is_a_miss():
    run = _run_file()
    v = _rec(run, "P3.order2")["verdict"]
    v["certificate"] = {"kind": "verified", "method": "Krawczyk", "conditions": ["t", "[t]"], "free": ["a", "b"],
                        "fixed": {}, "box": {}}
    assert "route" in _types(run, "P3.order2")
    run = _run_file()                              # (i) where (ii) is forced
    _rec(run, "C2.A2")["verdict"]["certificate"]["order_certificate"] = {"method": "exact witness", "witness": {},
                                                                         "points_tried": 6, "box": {}}
    assert "route" in _types(run, "C2.A2")
    run = _run_file()                              # no route stated at all
    _rec(run, "P1.A3")["verdict"]["certificate"] = {"conditions": {"pole": {"status": "PASS"}}}
    g = _grade(run, "P1.A3")
    assert any(m["type"] == "route" and "none stated" in m["detail"] for m in g["misses"])
    # a "route" key is read when there is no order certificate
    run = _run_file()
    _rec(run, "P1.A3")["verdict"]["certificate"] = {"route": "exact", "conditions": {"pole": {"status": "PASS"}}}
    assert _grade(run, "P1.A3")["result"] == "HIT"


def test_unexpected_unknown_is_a_miss_with_its_reason():
    run = _run_file()
    _rec(run, "P5.order3")["verdict"].update(verdict="UNKNOWN", certificate=None,
                                             reason="Krawczyk failed for all tried free sets")
    g = _grade(run, "P5.order3")
    assert [m["type"] for m in g["misses"]] == ["verdict"]
    assert "Krawczyk failed for all tried free sets" in g["misses"][0]["detail"]


def test_refusals_verdicts_in_their_place_and_reason_mismatch():
    run = _run_file()
    _rec(run, "N7b.order1")["raised"]["message"] = "A[1][1] = 1: explicit methods only"
    assert _types(run, "N7b.order1") == {"refusal_reason"}
    run = _run_file()                              # an UNKNOWN verdict with the right reason is a refusal too
    r = _rec(run, "N7a.order3")
    r.update(raised=None, verdict={"verdict": "UNKNOWN", "reason": "entry 0.41: a binary float is not ..."})
    g = _grade(run, "N7a.order3")
    assert g["result"] == "HIT" and g["info"] == ["refusal by an UNKNOWN verdict"]
    run = _run_file()                              # a verdict where a refusal is expected
    _rec(run, "N7d.A").update(raised=None, verdict={"verdict": "VERIFIED", "certificate": {}})
    assert _types(run, "N7d.A") == {"verdict"}
    run = _run_file()                              # a crash is not a refusal
    _rec(run, "N7a.order3")["raised"] = {"type": "TypeError", "message": "float"}
    g = _grade(run, "N7a.order3")
    assert _types(run, "N7a.order3") == {"verdict"} and "raised" in g["misses"][0]["detail"]
    run = _run_file()                              # N7c: the limit 4 must be named
    _rec(run, "N7c.order1")["raised"]["message"] = "5 stages: this module decides 1..8 stages"
    assert _types(run, "N7c.order1") == {"refusal_reason"}
    run = _run_file()                              # P4 order 4: the expected UNKNOWN's reason
    _rec(run, "P4.order4")["verdict"]["reason"] = "Newton did not converge"
    assert _types(run, "P4.order4") == {"refusal_reason"}


def test_witness_order_and_certificate_details():
    run = _run_file()
    _rec(run, "C1.order2")["verdict"]["certificate"]["points_tried"] = 110
    assert _types(run, "C1.order2") == {"witness_order"}
    run = _run_file()
    _rec(run, "C1.L2")["verdict"]["certificate"]["order_certificate"]["witness"] = dict(L.C1_WITNESS)
    assert _types(run, "C1.L2") == {"certificate"}           # the order-only witness has R(inf) = 1/14
    run = _run_file()
    _rec(run, "N6.order3")["verdict"]["witness_search"] = {"points_tried": 300, "bound": 512, "bound_hit": False,
                                                           "found": False}
    assert _types(run, "N6.order3") == {"witness_order"}
    run = _run_file()
    _rec(run, "N4.L3")["verdict"]["certificate"]["undecided_before"] = []
    _rec(run, "N4.L3")["verdict"]["certificate"]["conditions"]["axis"]["status"] = "PASS"
    g = _grade(run, "N4.L3")
    assert _types(run, "N4.L3") == {"certificate"} and len(g["misses"]) == 2
    run = _run_file()
    oc = _rec(run, "C2.L2")["verdict"]["certificate"]["order_certificate"]
    oc["conditions"].remove("R(inf) = 0")
    g = _grade(run, "C2.L2")
    assert _types(run, "C2.L2") == {"certificate"} and len(g["misses"]) == 2          # m and the missing row
    run = _run_file()
    oc = _rec(run, "M2.order3")["verdict"]["certificate"]
    oc["fixed"] = {"A[1][1]": "5/12"}
    assert _types(run, "M2.order3") == {"certificate"}
    run = _run_file()
    _rec(run, "C5.A2")["verdict"]["certificate"]["conditions"]["axis"] = {"status": "UNKNOWN"}
    assert _types(run, "C5.A2") == {"certificate"}
    run = _run_file()
    _rec(run, "N1.order4")["verdict"]["certificate"]["enclosure"] = ["1/30", "1/29"]     # misses 1/36
    assert _types(run, "N1.order4") == {"certificate"}
    run = _run_file()
    _rec(run, "N6.A3")["verdict"]["certificate"]["conditions"]["axis"]["lead"] = ["-1", "1"]
    assert _types(run, "N6.A3") == {"certificate"}
    run = _run_file()
    _rec(run, "C4.order4")["verdict"]["certificate"]["interval_form"] = "mean_value"
    assert _types(run, "C4.order4") == {"certificate"}


def test_texts_and_m2b():
    run = _run_file()
    _rec(run, "C4.order3")["verdict"]["text"] = "VERIFIED: a method in the box has order 3 (witness: A[2][1] = 1/3)"
    assert _types(run, "C4.order3") == {"text"}
    run = _run_file()
    _rec(run, "M2b.order3")["verdict"]["text"] = "VERIFIED: something else"
    assert _types(run, "M2b.order3") == {"same_as"}


def test_irrational_enclosure_containment_is_exact():
    v = (Fraction(-1, 2), Fraction(1, 2), 2)           # sqrt 2/2 - 1/2 = 0.20710678118654752...
    assert G.contains(["0.2071067811865475", "0.2071067811865476"], v, "[[t]]")[0]
    assert not G.contains(["0.2071067811865476", "0.2071067811865477"], v, "[[t]]")[0]
    assert not G.contains(["0.2071067811865474", "0.2071067811865475"], v, "[[t]]")[0]


def test_missing_claims_and_wrong_entry_are_reported():
    run = _run_file()
    run["claims"] = [r for r in run["claims"] if r["id"] != "P5.A3"]
    run["entry"] = "elsewhere.md"
    g = G.grade_run(run)
    assert len(g["notes"]) == 2
    assert next(c for c in g["claims"] if c["id"] == "P5.A3")["misses"][0]["detail"].startswith("claim missing")
    assert g["totals"]["misses"] == 1


def test_grading_is_deterministic_and_writes_both_files(tmp_path):
    run = _run_file(7)
    run["claims"][0]["verdict"]["verdict"] = "VERIFIED"
    (tmp_path / "run_7.json").write_text(json.dumps(run), encoding="utf-8")
    a = G.grade_file(7, tmp_path)
    j1 = (tmp_path / "GRADES_run7.json").read_text(encoding="utf-8")
    m1 = (tmp_path / "GRADES_run7.md").read_text(encoding="utf-8")
    b = G.grade_file(7, tmp_path)
    assert a == b and j1 == (tmp_path / "GRADES_run7.json").read_text(encoding="utf-8")
    assert m1 == (tmp_path / "GRADES_run7.md").read_text(encoding="utf-8")
    assert "**40 hits, 1 miss in 41 claims**" in m1 and "| 1 | N1.order4 |" in m1
    assert json.loads(j1)["totals"]["claims_missed_by_type"] == {"verdict": 1}


# ---------------------------------------------------------------- the runner on a stubbed rk_box


class Recorder:
    def __init__(self):
        self.calls = []

    def order(self, method, p, *, free_sets=None, seconds=None, witness=True):
        self.calls.append(("order", copy.deepcopy(method), p, None, {"witness": witness}))
        A = method.get("butcher", {}).get("A", [[]])
        if any(isinstance(x, float) for r in A for x in r):
            raise rk_box.Unsupported("a binary float is not a printed decimal")
        return {"verdict": "UNKNOWN", "reason": "stub", "certificate": None, "text": "UNKNOWN: stub",
                "witness_search": None, "seconds": 0.0}

    def stable(self, method, p, kind, *, witness=True):
        self.calls.append(("stable", copy.deepcopy(method), p, kind, {"witness": witness}))
        return {"verdict": "UNKNOWN", "reason": "stub", "code": None, "certificate": None}


@pytest.fixture
def stub(monkeypatch):
    rec = Recorder()
    monkeypatch.setattr(rk_box, "order", rec.order)
    monkeypatch.setattr(rk_box, "stable", rec.stable, raising=False)
    return rec


def test_runner_calls_every_claim_in_order_with_the_right_arguments(stub, tmp_path):
    path = RL.run(7, tmp_path)
    assert path == tmp_path / "run_7.json"
    assert len(stub.calls) == 41
    for (call, m, p, kind, kw), c in zip(stub.calls, L.CLAIMS):
        assert call == c["call"] and p == c["p"] and m == L.INPUTS[c["input"]], c["id"]
        if call == "stable":
            assert kind == c["kind"]
        assert kw == {"witness": c["row"] not in ("C2", "C5")}, c["id"]
    stable = {c["id"]: p for (call, _, p, _, _), c in zip(stub.calls, L.CLAIMS) if call == "stable"}
    assert stable["N5.L"] is None and stable["N7d.A"] is None
    assert all(p is not None for cid, p in stable.items() if cid not in ("N5.L", "N7d.A"))
    forced = [c["id"] for (_, _, _, _, kw), c in zip(stub.calls, L.CLAIMS) if kw["witness"] is False]
    assert forced == ["C2.order2", "C2.A2", "C2.L2", "C5.order2", "C5.A2"]
    out = json.loads(path.read_text(encoding="utf-8"))
    assert [r["id"] for r in out["claims"]] == [c["id"] for c in L.CLAIMS] and out["run"] == 7
    assert [g["group"] for g in out["groups"]] == [g for g, _ in L.GROUPS]
    n7a = next(r for r in out["claims"] if r["id"] == "N7a.order3")
    assert n7a["verdict"] is None and n7a["raised"]["type"] == "Unsupported"
    assert out["entry"] == L.ENTRY and len(out["entry_sha256"]) == 64
    # the stub's run grades (nothing here is a real verdict): every UNKNOWN where a verdict is expected misses
    g = G.grade_run(out)
    assert g["totals"]["claims"] == 41 and g["notes"] == []
    assert not (RL.OUT_DIR / "run_7.json").exists()


def test_runner_refuses_to_overwrite(stub, tmp_path):
    p = tmp_path / "run_7.json"
    p.write_text("kept\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="never overwritten"):
        RL.run(7, tmp_path)
    assert p.read_text(encoding="utf-8") == "kept\n" and stub.calls == []


def test_runner_refuses_to_start_without_the_interface(monkeypatch, tmp_path):
    rec = Recorder()
    monkeypatch.setattr(rk_box, "order", rec.order)
    monkeypatch.delattr(rk_box, "stable", raising=False)
    with pytest.raises(SystemExit, match="rk_box.stable does not exist"):
        RL.run(7, tmp_path)
    assert rec.calls == [] and not (tmp_path / "run_7.json").exists()

    def stable_without_witness(method, p, kind):
        raise AssertionError("never called")
    monkeypatch.setattr(rk_box, "stable", stable_without_witness, raising=False)
    with pytest.raises(SystemExit, match="no 'witness' keyword"):
        RL.run(7, tmp_path)
    assert rec.calls == [] and not (tmp_path / "run_7.json").exists()


def test_runner_needs_a_run_number(stub, tmp_path):
    with pytest.raises(SystemExit):
        RL.main(["--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        RL.run(0, tmp_path)
    assert stub.calls == []
