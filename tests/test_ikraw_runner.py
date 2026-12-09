"""The ikraw ladder runner and grader (benchmark/ikraw/ladder.py, run_ladder.py, grade_ladder.py), tested WITHOUT
running any ladder row through the verifier: the transcription against the entry text, the grader on synthetic run
files (real rk_box.order / rk_box.stable verdict dicts on our own tables, none from the ladder, with the graded
fields set per claim, for every miss type of the entry's (j) and every ruling of the clarification entry), the
clarification entry against the grader's constants, and the runner on a stubbed rk_box that records its calls. No
test writes to benchmark/ikraw/out/."""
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


# ---------------------------------------------------------------- synthetic run files, in the real layout
# Every synthetic verdict starts from a REAL verdict dict of rk_box.order / rk_box.stable on one of our own tables
# (none of the ladder's printed tables), then the fields the grader reads (grade_ladder.FIELD_MAP) are set to what
# the claim expects. So the grader is tested on the layout the verifier really returns, not on a guessed one.

def _bt(A, b):
    return {"butcher": {"A": A, "b": b}}


# our tables (as in tests/test_rk_box_stable.py; none is a ladder table)
R2_8 = _bt([["0.41666667", "-0.08333333"], ["0.75000000", "0.25000000"]], ["0.75000000", "0.25000000"])
IM2 = _bt([["0.50"]], ["1.00"])
SD5 = _bt([["0.200", "0"], ["0.600", "0.200"]], ["0.500", "0.500"])
G2_8 = _bt([["0.25000000", "-0.03867513"], ["0.53867513", "0.25000000"]], ["0.50000000", "0.50000000"])

_CALLS = {
    "o_wit": lambda: rk_box.order(R2_8, 3),                          # VERIFIED, exact witness
    "o_kr": lambda: rk_box.order(R2_8, 3, witness=False),            # VERIFIED, Krawczyk
    "o_ref": lambda: rk_box.order(R2_8, 4),                          # REFUTED, [[[t]]]
    "o_unk": lambda: rk_box.order(G2_8, 4),                          # UNKNOWN, overdetermined (Q1)
    "s_wit_A": lambda: rk_box.stable(R2_8, 3, "A"),                  # route (i)
    "s_wit_L": lambda: rk_box.stable(R2_8, 3, "L"),
    "s_kr_A": lambda: rk_box.stable(R2_8, 3, "A", witness=False),    # route (ii), coefficient signs
    "s_kr_L": lambda: rk_box.stable(R2_8, 3, "L", witness=False),
    "s_kr_IM": lambda: rk_box.stable(IM2, 2, "A", witness=False),    # route (ii), nothing kept
    "s_bw_A": lambda: rk_box.stable(SD5, 2, "A"),                    # box-wide AXIS
    "s_bw_L": lambda: rk_box.stable(IM2, None, "L"),                 # box-wide R_INF, no order
    "s_ord": lambda: rk_box.stable(R2_8, 4, "A"),                    # route "order"
    "s_unk": lambda: rk_box.stable(G2_8, 4, "A"),                    # UNKNOWN (no order-4 certificate)
    "s_q9": lambda: rk_box.stable(R2_8, None, "A"),                  # refused, Q9
}
_REAL: dict = {}


def _t(name):
    """A fresh deep copy of a real verdict dict (computed once per session)."""
    if name not in _REAL:
        _REAL[name] = json.loads(json.dumps(_CALLS[name](), default=str))
    return copy.deepcopy(_REAL[name])


def test_the_templates_are_what_the_grader_expects_of_the_real_layout():
    # the real verdicts, read at the FIELD_MAP places: each template is the case it stands for
    assert _t("o_wit")["certificate"]["method"] == "exact witness" and _t("o_kr")["certificate"]["method"] == "Krawczyk"
    assert _t("o_ref")["certificate"]["kind"] == "refuted" and _t("o_ref")["certificate"]["condition"] == "[[[t]]]"
    assert "fewer decimal entries (6) than conditions that involve them (8)" in _t("o_unk")["reason"]
    assert _t("o_unk")["witness_search"] == L.NO_WITNESS
    for name, route, box in (("s_wit_A", "exact_witness", "witness"), ("s_kr_L", "krawczyk", "krawczyk_X"),
                             ("s_bw_A", "box_wide", "printed"), ("s_ord", "order", "printed")):
        v = _t(name)
        assert v["route"] == route and v["certificate"]["box"] == box == G.BOX_OF_ROUTE[route], name
    assert _t("s_kr_IM")["certificate"]["stability"]["certificate"]["conditions"]["axis"]["method"] == "nothing_kept"
    assert _t("s_kr_A")["certificate"]["stability"]["certificate"]["conditions"]["axis"]["method"] == \
        "coefficient_signs"
    assert _t("s_kr_L")["certificate"]["order"]["conditions"][-1] == "R(inf) = 0"
    bw = _t("s_bw_L")
    assert bw["verdict"] == "REFUTED" and bw["certificate"]["stability"]["code"] == "R_INF"
    assert bw["certificate"]["stability"]["certificate"]["failed_first"] == "r_inf"
    assert bw["certificate"]["stability"]["certificate"]["undecided_before"] == ["axis"]
    assert _t("s_bw_A")["certificate"]["stability"]["code"] == "AXIS"
    assert _t("s_unk")["verdict"] == "UNKNOWN" and _t("s_q9")["verdict"] == "UNKNOWN"
    assert "order" in _t("s_q9")["reason"]
    # the grader's reading of them
    c_ii = {"call": "stable", "detail": {}}
    oc, st, route = G.parts(c_ii, _t("s_kr_L"))
    assert route == "ii" and oc["method"] == "Krawczyk" and st["certificate"]["kind"] == "at_order_root"
    assert G.parts(c_ii, _t("s_wit_L"))[2] == "i" and G.parts(c_ii, _t("s_bw_A"))[2] is None
    assert G.parts({"call": "order"}, _t("o_wit"))[2] == "i" and G.parts({"call": "order"}, _t("o_kr"))[2] == "ii"
    assert G.named_condition({"call": "stable"}, _t("s_bw_L"), None, _t("s_bw_L")["certificate"]["stability"]) \
        == "R_INF"
    v = _t("s_ord")
    assert G.named_condition({"call": "stable"}, v, v["certificate"]["order"], None) == "order [[[t]]]"
    # the exact stability values at a route (i) witness (R2: Routh column 1/6, 2/3, 1; E = t^2/36; deg P 1, Q 2)
    st = _t("s_wit_L")["certificate"]["stability"]["certificate"]
    assert [r[0] for r in st["conditions"]["pole"]["routh"]] == [["1/6"], ["2/3"], ["1"]]
    assert st["conditions"]["axis"]["F"] == [["0"], ["0"], ["1/36"]] and (st["deg_P"], st["deg_Q"]) == (1, 2)


def _enc(value, lab=None):
    """A tight rational interval containing a value of the ladder (a + b sqrt d, or a decimal)."""
    if value[0] == "decimal":
        x = Fraction(value[1]) + (Fraction(1, G.gamma(lab)) if lab else 0)
        return [str(x - Fraction(1, 10 ** 13)), str(x + Fraction(1, 10 ** 13))]
    a, b, d = value
    if not d:
        return [str(a - Fraction(1, 10 ** 17)), str(a + Fraction(1, 10 ** 17))]
    r = math.isqrt(d * 10 ** 40)
    ends = [a + b * Fraction(r, 10 ** 20), a + b * Fraction(r + 1, 10 ** 20)]
    return [str(min(ends)), str(max(ends))]


def _conform_order(oc, v, c):
    """Set the order certificate's graded fields to the claim's expectations (real keys, synthetic values)."""
    d = c["detail"]
    names = list(d.get("witness_point") or {}) + [n for n in d.get("half_widths", {}) if n != "*"]
    names = list(dict.fromkeys(names))
    need = d.get("n", max(len(oc.get("box") or {}), d.get("free", 0) + d.get("fixed", 0), len(names)))
    names += [x for x in oc.get("box") or {} if x not in names]
    names += [f"x{k}" for k in range(need)]
    names = list(dict.fromkeys(names))[:need]
    hw = d.get("half_widths", {})
    oc["box"] = {n: [str(-hw.get(n, hw.get("*", Fraction(1, 10 ** 8)))), str(hw.get(n, hw.get("*", Fraction(1, 10 ** 8))))]
                 for n in names}
    if oc.get("method") == "exact witness":
        if "witness_point" in d:
            oc["witness"] = dict(d["witness_point"])
        oc["points_tried"] = d.get("points_tried", oc["points_tried"])
        v["witness_search"] = {"points_tried": oc["points_tried"], "bound": 512, "bound_hit": False, "found": True}
    elif oc.get("method") == "Krawczyk":
        m = d.get("m", d.get("condition_count", len(oc["conditions"])))
        conds = list(d.get("condition_list", [f"row{k}" for k in range(m - len(d.get("condition_includes", [])))]))
        oc["conditions"] = conds + list(d.get("condition_includes", []))
        nf = d.get("free", len(oc["free"]))
        nx = d.get("fixed", len(names) - nf)
        oc["free"] = names[:nf]
        oc["fixed"] = {x: "1/2" for x in names[nf:nf + nx]}
    if "witness_search" in d:
        v["witness_search"] = dict(d["witness_search"])


def _set_enclosures(conds, d):
    for path, want in d.get("signs", {}).items():
        cond, field = path.split(".")
        conds[cond][field] = ["-2", "-1"] if want == "<0" else ["1", "2"]
    for path, val in d.get("enclosure_values", {}).items():
        cond, field = path.split(".")
        conds[cond][field] = _enc(val)


def _set_exact_stability(sc, want):
    for key, vals in (want or {}).items():
        if key in ("P", "Q"):
            sc[key] = [[str(x)] for x in vals]
        elif key == "E":
            sc["conditions"]["axis"]["F"] = [[str(x)] for x in vals]
        elif key == "routh":
            sc["conditions"]["pole"]["routh"] = [[[str(x)], ["0"], ["0"]] for x in vals]
        else:
            sc[key] = vals


def _perfect(c):
    """A record that meets every expectation of claim c (a synthetic HIT), built on a real verdict dict."""
    d, exp = c["detail"], c["expect"]
    if exp == "REFUSED":
        if c["call"] == "stable":                                    # N7d: the real Q9 refusal (UNKNOWN)
            return {"verdict": _t("s_q9"), "raised": None, "seconds": 0.5}
        msg = " ".join(d.get("reason_has", [])) + (" limit 4" if d.get("reason_regex") else "")
        return {"verdict": None, "raised": {"type": "Unsupported", "message": msg}, "seconds": 0.0}
    if c["call"] == "order":
        name = {"UNKNOWN": "o_unk", "REFUTED": "o_ref"}.get(exp) or ("o_wit" if c["route"] == "i" else "o_kr")
        v = _t(name)
        oc = v["certificate"]
        if exp == "REFUTED":
            lab = c["conditions"][0]
            val = d.get("values", {}).get(lab, (Fraction(1, G.gamma(lab)) + 1, Fraction(0), 0))
            oc.update(condition=lab, required=str(Fraction(1, G.gamma(lab))), enclosure=_enc(val, lab),
                      interval_form=d.get("interval_form", "mean_value"))
        if oc:
            _conform_order(oc, v, c)
        if exp == "UNKNOWN" and "witness_search" in d:
            v["witness_search"] = dict(d["witness_search"])
    else:
        if exp == "UNKNOWN":
            v = _t("s_unk")
        elif exp == "REFUTED":
            v = _t("s_bw_L" if c["conditions"] == ["R_INF"] else "s_bw_A")
        elif c["route"] == "i":
            v = _t("s_wit_L" if c["kind"] == "L" else "s_wit_A")
        else:
            v = _t("s_kr_IM" if d.get("axis_method") == "nothing_kept" else "s_kr_L" if c["kind"] == "L" else "s_kr_A")
        cert = v["certificate"]
        if cert.get("order"):
            _conform_order(cert["order"], v, c)
        st = cert.get("stability")
        if st:
            sc = st["certificate"]
            for name, s in d.get("status", {}).items():
                sc["conditions"][name]["status"] = s
            for key in ("undecided_before", "failed_first"):
                if key in d:
                    sc[key] = copy.deepcopy(d[key])
            _set_enclosures(sc["conditions"], d)
            _set_exact_stability(sc, d.get("exact_stability"))
    if "text" in d:
        v["text"] = d["text"]
    elif "text_endswith" in d:
        v["text"] = f"REFUTED: no method in the box has order {c['p']} (" + d["text_endswith"]
    elif d.get("text_krawczyk"):
        v["text"] = (f"VERIFIED: a method in the box has order {c['p']} (witness: a unique exact root in the "
                     "certificate's Krawczyk sub-box of " + ", ".join(v["certificate"]["free"])
                     + ", the other box entries at the certificate's 'fixed' values)")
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


def _v(run, cid):
    return _rec(run, cid)["verdict"]


def _st(run, cid):
    return _v(run, cid)["certificate"]["stability"]["certificate"]


def _grade(run, cid):
    return next(g for g in G.grade_run(run)["claims"] if g["id"] == cid)


def _types(run, cid):
    return {m["type"] for m in _grade(run, cid)["misses"]}


def test_a_run_that_meets_every_expectation_is_41_hits():
    g = G.grade_run(_run_file())
    bad = [(c["id"], c["misses"]) for c in g["claims"] if c["result"] != "HIT"]
    assert not bad, bad
    assert g["totals"]["hits"] == 41 and g["totals"]["misses"] == 0 and g["totals"]["rows_all_hit"] == 23
    assert g["notes"] == [] and g["clarification"] == G.CLARIFY


def test_wrong_verdict_is_a_miss():
    run = _run_file()
    _v(run, "N1.order4").update(verdict="VERIFIED", certificate=_t("o_kr")["certificate"])
    assert _types(run, "N1.order4") == {"verdict"}
    run = _run_file()
    _rec(run, "P5.A3")["verdict"] = _t("s_bw_A")
    assert _types(run, "P5.A3") == {"verdict"}


def test_right_verdict_naming_a_condition_outside_the_set_is_a_miss():
    run = _run_file()
    oc = _v(run, "N3.order4")["certificate"]
    oc.update(condition="[[t,t]]", required="1/12")                  # holds at CR3: not excluded
    g = _grade(run, "N3.order4")
    assert {m["type"] for m in g["misses"]} == {"condition"} and g["named"] == "[[t,t]]"
    run = _run_file()
    _v(run, "M1.order3")["certificate"].update(condition="t", required="1")
    assert "condition" in _types(run, "M1.order3")
    # an order-4 tree other than the first excluded is right for N1
    run = _run_file()
    _v(run, "N1.order4")["certificate"].update(
        condition="[t,t,t]", required="1/4", enclosure=_enc(L.BY_ID["N1.order4"]["detail"]["values"]["[t,t,t]"],
                                                            "[t,t,t]"))
    assert _grade(run, "N1.order4")["result"] == "HIT"
    # stability: a REFUTED at the pole where R_INF is expected (the stability verdict's code)
    run = _run_file()
    _v(run, "N4.L3")["certificate"]["stability"]["code"] = "POLE"
    assert "condition" in _types(run, "N4.L3")
    # departure (b): a stability claim REFUTED by route "order" names an order condition, outside {R_INF}
    run = _run_file()
    _rec(run, "N4.L3")["verdict"] = _t("s_ord")
    g = _grade(run, "N4.L3")
    assert g["named"] == "order [[[t]]]" and "condition" in {m["type"] for m in g["misses"]}


def test_wrong_route_is_a_miss():
    run = _run_file()
    _v(run, "P3.order2")["certificate"] = _t("o_kr")["certificate"]
    assert "route" in _types(run, "P3.order2")
    run = _run_file()                              # (i) where (ii) is forced
    _rec(run, "C2.A2")["verdict"] = _t("s_wit_A")
    assert "route" in _types(run, "C2.A2")
    run = _run_file()                              # no route stated at all
    _v(run, "P1.A3")["route"] = None
    g = _grade(run, "P1.A3")
    assert any(m["type"] == "route" and "none stated" in m["detail"] for m in g["misses"])


def test_unexpected_unknown_is_a_miss_with_its_reason():
    run = _run_file()
    _v(run, "P5.order3").update(verdict="UNKNOWN", certificate=None, reason="Krawczyk failed for all tried free sets")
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
    assert g["result"] == "HIT" and g["refusal_form"] == "UNKNOWN verdict"
    assert _grade(_run_file(), "N7a.order3")["refusal_form"] == "raised Unsupported"
    assert _grade(_run_file(), "N7d.A")["refusal_form"] == "UNKNOWN verdict"          # the real Q9 refusal
    run = _run_file()                              # a verdict where a refusal is expected
    _rec(run, "N7d.A")["verdict"] = _t("s_kr_A")
    assert _types(run, "N7d.A") == {"verdict"}
    run = _run_file()                              # a crash is not a refusal
    _rec(run, "N7a.order3")["raised"] = {"type": "TypeError", "message": "float"}
    g = _grade(run, "N7a.order3")
    assert _types(run, "N7a.order3") == {"verdict"} and "raised" in g["misses"][0]["detail"]
    run = _run_file()                              # item 3: only Unsupported is a raised refusal
    _rec(run, "N7a.order3")["raised"]["type"] = "Refused"
    assert _types(run, "N7a.order3") == {"verdict"}
    run = _run_file()                              # N7c: the limit 4 must be named, as a token, with "stage"
    _rec(run, "N7c.order1")["raised"]["message"] = "5 stages: this module decides 1..8 stages"
    assert _types(run, "N7c.order1") == {"refusal_reason"}
    _rec(run, "N7c.order1")["raised"]["message"] = "implicit tables: at most 4 implicit stages (MAX_STAGES_IMPLICIT)"
    assert _grade(run, "N7c.order1")["result"] == "HIT"
    _rec(run, "N7c.order1")["raised"]["message"] = "at most 4 implicit rows"
    assert _types(run, "N7c.order1") == {"refusal_reason"}
    run = _run_file()                              # P4 order 4: the expected UNKNOWN's reason
    _v(run, "P4.order4")["reason"] = "Newton did not converge"
    assert _types(run, "P4.order4") == {"refusal_reason"}
    run = _run_file()                              # P4.A4: the reason is not checked (item 4)
    _v(run, "P4.A4")["reason"] = "anything at all"
    assert _grade(run, "P4.A4")["result"] == "HIT"


def test_witness_order_and_certificate_details():
    run = _run_file()
    _v(run, "C1.order2")["certificate"]["points_tried"] = 110
    assert _types(run, "C1.order2") == {"witness_order"}
    run = _run_file()
    _v(run, "C1.L2")["certificate"]["order"]["witness"] = dict(L.C1_WITNESS)
    assert _types(run, "C1.L2") == {"certificate"}           # the order-only witness has R(inf) = 1/14
    run = _run_file()
    _v(run, "N6.order3")["witness_search"] = {"points_tried": 300, "bound": 512, "bound_hit": False, "found": False}
    assert _types(run, "N6.order3") == {"witness_order"}
    run = _run_file()
    _st(run, "N4.L3")["undecided_before"] = []
    _st(run, "N4.L3")["conditions"]["axis"]["status"] = "PASS"
    g = _grade(run, "N4.L3")
    assert _types(run, "N4.L3") == {"certificate"} and len(g["misses"]) == 2
    run = _run_file()
    _v(run, "C2.L2")["certificate"]["order"]["conditions"].remove("R(inf) = 0")
    g = _grade(run, "C2.L2")
    assert _types(run, "C2.L2") == {"certificate"} and len(g["misses"]) == 2          # m and the missing row
    run = _run_file()
    _v(run, "M2.order3")["certificate"]["fixed"] = {"A[1][1]": "5/12"}
    assert _types(run, "M2.order3") == {"certificate"}
    run = _run_file()
    _st(run, "C5.A2")["conditions"]["axis"] = {"status": "UNKNOWN"}
    assert _types(run, "C5.A2") == {"certificate"}
    run = _run_file()
    _v(run, "N1.order4")["certificate"]["enclosure"] = ["1/30", "1/29"]     # misses 1/36
    assert _types(run, "N1.order4") == {"certificate"}
    run = _run_file()
    _st(run, "N6.A3")["conditions"]["axis"]["lead"] = ["-1", "1"]
    assert _types(run, "N6.A3") == {"certificate"}
    run = _run_file()                              # the lead holds 1/12 - sqrt 3/18 at CRm (N6, (d))
    _st(run, "N6.A3")["conditions"]["axis"]["lead"] = ["-1/50", "-1/60"]
    assert _types(run, "N6.A3") == {"certificate"}
    run = _run_file()
    _v(run, "C4.order4")["certificate"]["interval_form"] = "mean_value"
    assert _types(run, "C4.order4") == {"certificate"}
    run = _run_file()                              # C4: "0.000" read as an exact zero drops A[3][1] from the box
    del _v(run, "C4.order3")["certificate"]["box"]["A[3][1]"]
    g = _grade(run, "C4.order3")
    assert _types(run, "C4.order3") == {"certificate"} and len(g["misses"]) == 2      # n and the half-width
    run = _run_file()                              # N1: every entry at half-width 5e-17
    box = _v(run, "N1.order4")["certificate"]["box"]
    box[next(iter(box))] = ["-1/10000000000000000", "1/10000000000000000"]
    assert _types(run, "N1.order4") == {"certificate"}
    run = _run_file()                              # a stated value at the route (i) witness
    _st(run, "P1.A3")["conditions"]["axis"]["F"] = [["0"], ["0"], ["1/35"]]
    assert _types(run, "P1.A3") == {"certificate"}
    run = _run_file()
    _st(run, "C1.A2")["P"][1] = ["71/169"]
    assert _types(run, "C1.A2") == {"certificate"}
    run = _run_file()                              # a graded field that is missing is a miss, never a pass
    del _v(run, "C2.A2")["certificate"]["stability"]
    g = _grade(run, "C2.A2")
    assert _types(run, "C2.A2") == {"certificate"} and len(g["misses"]) == 3       # pole, axis, axis method
    run = _run_file()
    _v(run, "C2.L2")["certificate"]["order"] = None
    assert _types(run, "C2.L2") == {"certificate"}


def test_n3_is_graded_against_the_half_ulp_of_the_printed_digits():
    assert L.BY_ID["N3.order4"]["detail"]["values"]["[[t],t]"] == ("decimal", G.N3_RESIDUAL)
    assert G.half_ulp(G.N3_RESIDUAL) == G.N3_HALF_WIDTH == Fraction(5, 10 ** 11)
    assert len(G.N3_RESIDUAL.split(".")[1]) == G.N3_DIGITS == 10
    assert "+" + G.N3_RESIDUAL in _rows()["N3"]
    x = Fraction(G.N3_RESIDUAL) + Fraction(1, 8)
    h = G.N3_HALF_WIDTH

    def graded(enc):
        run = _run_file()
        _v(run, "N3.order4")["certificate"].update(condition="[[t],t]", required="1/8",
                                                   enclosure=[str(enc[0]), str(enc[1])])
        return _grade(run, "N3.order4")["result"]
    assert graded((x + h, x + 2 * h)) == "HIT"                  # touches the interval's top: overlap
    assert graded((x - 3 * h, x - h)) == "HIT"
    assert graded((x + h + Fraction(1, 10 ** 20), x + 2 * h)) == "MISS"
    assert graded((x - 3 * h, x - h - Fraction(1, 10 ** 20))) == "MISS"


def test_extras_are_reported_and_only_contradictions_miss():
    g = G.grade_run(_run_file())
    by = {c["id"]: c for c in g["claims"]}
    assert any("route 'krawczyk', box label 'krawczyk_X'" in x for x in by["C2.A2"]["extras"])
    assert any("conditions.axis.g = " in x for x in by["C2.A2"]["extras"])
    assert any("conditions.axis.g = " in x for x in by["P5.A3"]["extras"])
    assert any("conditions.r_inf.q_s = " in x for x in by["C2.L2"]["extras"])
    assert any("fixed set" in x for x in by["M2.order3"]["extras"])
    assert any(x.startswith("A[2][1] is") and "recorded, not graded" in x for x in by["M2.order3"]["extras"])
    assert any("no exact value stated for [[[t]]]" in x for x in by["C4.order4"]["extras"])
    # an extra that contradicts nothing the row states: still a hit (C2.L2's pole and axis are not stated)
    run = _run_file()
    _st(run, "N6.A3")["conditions"]["r_inf"] = {"status": "FAIL"}               # N6: R(inf) "not graded"
    assert _grade(run, "N6.A3")["result"] == "HIT"
    run = _run_file()
    _v(run, "M2.order3")["certificate"]["fixed"] = {"b[1]": "1/2", "b[2]": "1/2"}     # set not listed: not graded
    assert _grade(run, "M2.order3")["result"] == "HIT"
    # contradictions: failed_first against the stated condition; undecided_before naming a stated PASS
    run = _run_file()
    _st(run, "N6.A3")["failed_first"] = "pole"
    assert _types(run, "N6.A3") == {"certificate"}
    run = _run_file()
    _st(run, "N6.A3")["undecided_before"] = ["pole"]
    assert _types(run, "N6.A3") == {"certificate"}
    # a box label that is not the route's (departures (a), (b))
    run = _run_file()
    _v(run, "P1.A3")["certificate"]["box"] = "printed"
    assert _types(run, "P1.A3") == {"certificate"}
    run = _run_file()
    _v(run, "N5.L")["certificate"]["box"] = "krawczyk_X"
    assert _types(run, "N5.L") == {"certificate"}
    # a row's reason why no box-wide refutation applies: checked when the box-wide certificate is there
    run = _run_file()
    _v(run, "N7d.A")["certificate"]["box_wide"]["certificate"]["conditions"]["axis"]["lead"] = ["-1", "1"]
    assert _types(run, "N7d.A") == {"certificate"}
    run = _run_file()
    _v(run, "P4.A4")["certificate"]["box_wide"]["certificate"]["conditions"]["pole"]["status"] = "UNKNOWN"
    assert _types(run, "P4.A4") == {"certificate"}
    run = _run_file()
    _v(run, "C1.L2")["certificate"]["box_wide"]["certificate"]["conditions"]["r_inf"]["p_s"] = ["1/100", "1/50"]
    assert _types(run, "C1.L2") == {"certificate"}
    run = _run_file()                              # a refusal by a raised Unsupported carries no box-wide verdict
    _rec(run, "N7d.A").update(verdict=None, raised={"type": "Unsupported", "message": "an order p is needed"})
    assert _grade(run, "N7d.A")["result"] == "HIT"


def test_all_exact_departure_c_is_named_when_it_causes_a_miss():
    run = _run_file()
    v = _v(run, "P4.A4")
    v.update(verdict="REFUTED", route="exact_table")
    v["certificate"].update(route="exact_table", box="printed")
    g = _grade(run, "P4.A4")
    assert [m["type"] for m in g["misses"]] == ["verdict"] and "departure (c)" in g["misses"][0]["detail"]
    # no stability claim of the ladder takes an all-exact input (the clarification lists none)
    for c in L.CLAIMS:
        if c["call"] == "stable":
            t = L.INPUTS[c["input"]]["butcher"]
            assert any("." in x for x in [y for r in t["A"] for y in r] + t["b"]), c["id"]


def test_texts_and_m2b():
    run = _run_file()
    _v(run, "C4.order3")["text"] = "VERIFIED: a method in the box has order 3 (witness: A[2][1] = 1/3)"
    assert _types(run, "C4.order3") == {"text"}
    run = _run_file()
    _v(run, "M2b.order3")["text"] = "VERIFIED: something else"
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
    # item 4: the full reason of every claim is printed; item 3: the refusal form is shown
    reason = _v(run, "N7d.A")["reason"]
    assert "## Reasons (full text, every claim)" in m1 and f"- N7d.A: {reason}" in m1
    assert "refusal by raised Unsupported" in m1 and "refusal by UNKNOWN verdict" in m1
    assert "## Extras (reported, not graded)" in m1


# ---------------------------------------------------------------- the clarification entry

CLARIFY = ROOT / G.CLARIFY


def test_the_clarification_entry_exists_is_indexed_and_matches_the_grader():
    text = CLARIFY.read_text(encoding="utf-8")
    first = text.split("\n")[0]
    assert first.startswith("- 2026-12-09 PREREG IKRAW LADDER CLARIFICATION (committed before any ladder run")
    assert CLARIFY.name in (ROOT / "benchmark" / "prereg" / "INDEX.md").read_text(encoding="utf-8")
    assert L.ENTRY.split("/")[-1] in first
    for k in range(1, 11):
        assert f"  ({k}) " in text and "Entry silent/loose, decided before any run" in text
    assert text.count("Entry silent/loose, decided before any run") == 10
    for x in ("(a) Box label", "(b) Route \"order\"", "(c) All-exact input"):
        assert x in text
    assert "decided after C2 was built and before any ladder row ran" in text
    # the mechanical constants: the field map, N3's digits and width, the Gill source, the forced route (ii) claims
    for k, v in G.FIELD_MAP.items():
        assert f"{k}: {v}" in text, k
    assert (f"{G.N3_DIGITS} digits after the point, half-width 5e-11 (width 1e-10)" in text
            and G.N3_HALF_WIDTH == Fraction(5, 10 ** 11))
    assert f"+{G.N3_RESIDUAL}" in text
    src = L.GILL15_SOURCE
    assert f"{src['table']} of {src['file']} at commit {src['commit']}" in text and src["test"] in text
    forced = [c["id"] for c in L.CLAIMS if not c["witness"]]
    assert "passes witness=False exactly for " + ", ".join(forced[:-1]) + ", " + forced[-1] in text
    assert "Rows affected, by reading the entry (no run): none." in text
    assert "N7c needs the token 4" in text and "N7d needs \"order\"" in text and "P4.A4's reason is not checked" in text
    assert "M1, M2, M2b, then C1-C5" in text


def test_the_runner_interface_check_passes_on_the_real_rk_box():
    import inspect
    assert RL.preflight() == []
    params = inspect.signature(rk_box.stable).parameters
    assert params["witness"].default is True and params["witness"].kind == params["witness"].KEYWORD_ONLY
    assert list(params)[:3] == ["method", "p", "kind"]
    forced = [c["id"] for c in L.CLAIMS if not c["witness"]]
    assert forced == ["C2.order2", "C2.A2", "C2.L2", "C5.order2", "C5.A2"]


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
