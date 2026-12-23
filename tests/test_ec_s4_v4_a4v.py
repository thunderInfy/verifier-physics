"""EC s4 reader v4, A4 amendment: the threshold of H_L is the value the comparison executes with, and no rebound
argument (entry benchmark/prereg/20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md). The entry pin, the
reader trees, the toy tree, the 16 toys against the entry, the sliver point of V1 (in Python and in Julia on the
toy's own code), the label fields, the Julia promotion record, the STEP 2 record against main's record and the
mutation records. Toys only; no key."""
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from conftest import prereg_index
from ec_s4_modules import ec_s4_modules

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
OUT4 = V4 / "out" / "a4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md"
ENTRY_SHA = "570207d3ec81f72817f9980fcfaa964681c3d6b0cbf8e6a361977c96984c4f46"
AMEND1_SHA = "7aaf504d8fda4b72f5043e2b4247c7e965b38dfd717204c3e87fbee666a67774"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"
ENTRIES = [f"V{i}" for i in range(1, 9)] + [f"W{i}" for i in range(1, 9)]
KW = dict(name="flux_toy", direction="orientation")
TOYS = V4 / "toys" / "a4v"
F64_1EM4 = Fraction(float("1.0e-4"))
# The entry expects VERIFIED-UNDER for these three; A7, added later, refuses them, rightly: the helper takes only
# BigFloat or Float32, the flux calls it with Float64, and Julia throws a MethodError. The new verdicts are recorded in
# benchmark/ec_s4/v4/out/a7/STEP2_A7.md, lines 84 to 86 (V1, V4, V5; also named in out/a7/A4V_SCORING.md, line 3).
A7_RECORD = V4 / "out" / "a7" / "STEP2_A7.md"
A7_REFUSED = {"thr_lit_bigfloat_sliver": 84, "thr_lit_all_float32": 85, "thr_lit_f64_float32_args": 86}


@pytest.fixture(scope="module")
def a4():
    with ec_s4_modules(V4, "overload_a4", "run_toys_a4") as (A, RT):
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(A=A, RT=RT, TW=A.TW)


def toy(t_id):
    d = TOYS / t_id
    return {str(p.relative_to(d)): p.read_text() for p in sorted(d.rglob("*.jl"))}


def a4_label(A, r, files, system="euler1d"):
    """The label the A4 layer gives a reading, from A4's own functions on the records and the trace in the certificate.
    `check_key` skips this step when A7 has refused the reading; A4's part is the same either way."""
    helpers, sqrts = A.a4_records(r["certificate"])
    assert all(h["exact"] for hs in helpers.values() for h in hs)      # else check_key would not reach the label
    return A.hypotheses(r["certificate"], files, A.C.SYSTEMS[system][0], None, helpers, sqrts)[0]


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.splitlines()[0].startswith("- 2026-12-11 AMEND EC S4 READER V4 A4, THE THRESHOLD IS THE VALUE")
    assert AMEND1_SHA in text and FROZEN_TREE in text and V4_READER_TREE in text
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    assert ENTRY.name in prereg_index().render()


def test_reader_trees_untouched(a4):
    T = a4.TW.A2
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE


def test_toy_tree_is_what_make_toys_a4v_writes(tmp_path):
    with ec_s4_modules(V4, "make_toys_a4v") as MT:
        MT.OUT = tmp_path / "a4v"
        n = MT.write()
    assert n == 16
    have = {str(p.relative_to(TOYS)): p.read_bytes() for p in TOYS.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a4v")): p.read_bytes() for p in (tmp_path / "a4v").rglob("*")
            if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the toys

def test_a4v_toys_match_the_entry(a4):
    """Verdict, tags and label of each toy as the entry fixes them, except the three A7 refuses (next test)."""
    m = manifest()
    assert [t["entry"] for t in m] == ENTRIES
    assert set(A7_REFUSED) < {t["id"] for t in m}
    bad = {}
    for t in m:
        if t["id"] in A7_REFUSED:
            continue
        g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
        c = a4.RT.checks(t, g, None)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":
            assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}, t["id"]
            assert g["label"] == [], t["id"]
            assert "a4_refusal" in c, t["id"]          # every refused toy fixes its A4 cause
    assert bad == {}


@pytest.mark.parametrize("t_id", A7_REFUSED)
def test_a7_refuses_the_toy_and_a4_still_reads_its_threshold(a4, t_id):
    """UNKNOWN with the reason of the A7 record, no label; and the label A4 itself computes is the entry's."""
    (t,) = [t for t in manifest() if t["id"] == t_id]
    assert t["expected"]["counted"] == t["expected"]["reader"] == "VERIFIED-UNDER"
    g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
    assert g["counted"] == g["reader"] == "UNKNOWN" and g["label"] == []
    assert g["counted_reason"].startswith("external call: A7a: ln_mean(Float64, Float64) no method shown to apply; ")
    line = A7_RECORD.read_text().splitlines()[A7_REFUSED[t_id] - 1]
    assert line.startswith(f"- [a4/a4v] {t_id}: main VERIFIED-UNDER (None) -> new UNKNOWN ({g['counted_reason']}).")
    assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}
    r = a4.A.check_key(toy(t_id), "src/flux.jl", "euler1d", **KW)
    c = a4.RT.checks(t, g | {"label": a4_label(a4.A, r, toy(t_id))}, None)
    assert {k for k, ok in c.items() if not ok} == {"counted", "reader", "tags"}       # the label holds


def test_a4_label_helper_gives_what_check_key_gives(a4):
    files = toy("thr_lit_f64_untyped")
    r = a4.A.check_key(files, "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "VERIFIED-UNDER" and a4_label(a4.A, r, files) == r["a4"]["label"] != []


def test_sliver_point_is_outside_the_label_and_inside_the_decimal_reading(a4):
    files = toy("thr_lit_bigfloat_sliver")
    r = a4.A.check_key(files, "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "UNKNOWN" and r["a4"]["label"] == []        # A7; see A7_REFUSED
    (h,) = a4_label(a4.A, r, files)
    v = Fraction(h["thr_value"])
    assert v == F64_1EM4 and h["thr_cmp"] == "BigFloat" and h["thr_literal_type"] == "Float64"
    assert h["thr_exact"] == ("1.00000000000000004792173602385929598312941379845142364501953125E-4 = "
                              "0x1.a36e2eb1c432dp-14")
    x, y = Fraction(101, 99), Fraction(1)
    q = ((x - y) / (x + y)) ** 2
    assert q == Fraction(1, 10 ** 4)
    assert q >= Fraction(1, 10 ** 4)            # the decimal reading's region holds S ...
    assert not q >= v                            # ... the label's does not
    assert "exactly 1.00000000000000004792173602385929598312941379845142364501953125E-4" in h["hypothesis"]


def test_sliver_point_takes_the_series_branch_in_julia():
    with ec_s4_modules(V4, "julia_sliver_a4v") as JS:
        j = JS.run()
    if j.get("julia") is None:
        pytest.skip("no Julia")
    assert j.get("version") == "1.10.14" and j["precision"] == "256", j
    assert j["q_lt_literal"] == "true" and j["q_ge_decimal"] == "true" and j["value_is_series"] == "true"
    assert 0 <= float(j["q_minus_decimal"]) < 1e-70
    assert abs(float(j["rel_series_minus_log"])) > 1e-30       # the series value is not the log mean there


def test_every_h_l_carries_the_executed_value(a4):
    r = a4.A.check_key(toy("thr_lit_f64_untyped"), "src/flux.jl", "euler1d", **KW)
    (h,) = r["a4"]["label"]
    assert h["hypothesis"].startswith("((x - y)/(x + y))^2 >= 1.0e-4 (Float64 literal; exactly ")
    assert h["thr_q_types"] == "Float16, Float32, Float64 or BigFloat" and h["thr_cmp"] == "Float64 or BigFloat"
    got = a4.A.combine(a4.A.judge_package(toy("thr_lit_f64_untyped"), {}), r)
    assert "0x1.a36e2eb1c432dp-14 (Float64 literal), compared in Float64 or BigFloat" in got["verdict_text"]


def test_inline_threshold_values(a4):
    A = a4.A
    lit = lambda t: A._inline_threshold(A.J.Node("num", [t]))     # noqa: E731
    assert lit("1.0e-4") == {"value": F64_1EM4, "ltype": "Float64"}
    assert lit("1.0e-6")["value"] < Fraction(1, 10 ** 6) < lit("1.0e-6")["value"] * (1 + Fraction(1, 2 ** 52))
    assert lit("1.0f-4")["value"] == Fraction(13743895, 137438953472) and lit("1.0f-4")["ltype"] == "Float32"
    assert lit("0.99999999999999999")["value"] == 1
    assert lit("3") == {"value": 3, "ltype": "Int64"}
    with pytest.raises(A.Refuse):
        lit("1.0e-320")             # subnormal in Float64


def test_julia_promotion_record():
    t = (OUT4 / "JULIA_PROMOTION_A4V.txt").read_text()
    for line in ("VERSION 1.10.14", "C2 fl64(1.0e-4) > 1//10000: true; hex 0x1.a36e2eb1c432dp-14",
                 "C6 which <(BigFloat, Float64): <(x::BigFloat, y::Union{Float16, Float32, Float64})",
                 "C8 prec 256: q = BigFloat(1)/10000: q < 1.0e-4 (series branch): true; q >= 1//10000 exactly: true",
                 "C12 Float32 q = fl32(1e-4) < 1.0e-4: true; exact: true; q < 1.0f-4: false",
                 "C21 1.0e-6 > 1//10^6: false; 1.0e-3 > 1//1000: true; 1.0e-8 > 1//10^8: true",
                 "S1 f(1e-3) = log; f(0.1) = log; top-level threshold now 1.0e-6"):
        assert line in t, line
    for p in ("C9 prec 256", "C9 prec 20"):
        rows = [x for x in t.splitlines() if x.startswith(p)]
        assert len(rows) == 3
        for x in rows:          # MPFR's comparison agrees with the exact one at both precisions
            a, b = x.split("qq < 1.0e-4: ")[1].split("; exact Rational(qq) < fl64: ")
            assert a == b


def test_series_side_op_assignment_is_read_not_a_crash(a4):
    """Found by the mutation round (ev_opassign_off, nb_count_off crashed): _check_near read an op-assignment's
    operator text as its target. Scratch sources (not toys), neither of which may crash. Amendment 20261211T201116Z
    (the body allowlist) replaced _check_near and refuses an op-assignment anywhere: `s += u` on the series side, which
    this test first asserted admitted (the series is not read), is now refused with its node kind, and `c[1] += u` is
    refused at its array literal."""
    with ec_s4_modules(V4, "make_toys_a4", "make_toys_a4n") as (MT, MN):
        ok = MT.files(MN.helper(assign="", cond="u < 1.0e-6", near="        s = u\n        s += u\n"))
        bad = MT.files(MN.helper(assign="", cond="u < 1.0e-6", near="        c = [0.0]\n        c[1] += u\n"))
    r = a4.A.check_key(ok, "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "UNKNOWN"
    assert any("opassign at line 6" in x["a4"] for x in r["certificate"]["a4"]["refusals"])
    r = a4.A.check_key(bad, "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "UNKNOWN"
    assert any("vect at line 5" in x["a4"] for x in r["certificate"]["a4"]["refusals"])


# ------------------------------------------------------------------------------------------------ records

def test_step2_record_against_main():
    ad = json.loads((OUT4 / "amend2_diff.json").read_text())
    assert ad["record"] == "840b75fbe1a1033aa36bce00052f072bb6c2069b"
    # no verdict, reason, tag or label head (text before " (") moved on any existing set
    assert all(v == [] for v in ad["toys"].values()) and set(ad["toys"]) == {"a4", "a4n", "a2", "a1", "a5", "a3prime"}
    assert ad["frozen_toys"] == [] and ad["c3"] == [] and all(v == [] for v in ad["r2"].values())
    assert {b: (v["record"], v["now"]) for b, v in ad["series_branch_lost"].items()} == \
        {"A": (27, 27), "B": (12, 12), "C": (7, 7)}
    # every inline Float64 H_L moved from the decimal to its Float64 value
    for w, xs in ad["thr_value_changed"].items():
        for x in xs:
            for t, new in zip(x["thr"], x["now"]):
                if "f" not in t:
                    assert Fraction(new) == Fraction(float(t)), (w, x["id"])
    toys = json.loads((OUT4 / "toys_a4.json").read_text())
    assert all(x["pass"] for x in toys["a4v"])
    main = {x["id"]: x["counted"] for x in json.loads((OUT4 / "a4v_on_main.json").read_text())["rows"]}
    for tid in ("thr_lit_rounds_to_one", "thr_type_unreadable", "arg_rebound_before_switch", "arg_rebound_after_q"):
        assert main[tid] == "VERIFIED-UNDER", tid       # what this amendment removes


def test_mutation_records():
    for name in ("a4v_mutation.json", "a4n_mutation_R2.json"):
        m = json.loads((OUT4 / name).read_text())
        assert m["toys"] == 81 and m["sets"] == ["a4", "a4n", "a4v"] and len(m["mutants"]) == 10
        assert all(r["killed"] for r in m["mutants"]), name
    by = {r["id"]: r["by"] for r in json.loads((OUT4 / "a4n_mutation_R2.json").read_text())["mutants"]}
    # the three survivors of the name-bound round are killed by the new toys
    assert by["nb_scope_off"] == ["a4v/thr_name_global_decl"] and by["nb_param_off"] == ["a4v/thr_name_is_argument"]
    assert by["nb_type_open"] == ["crash"]      # reported: killed by a crash, not by a toy check
    m = json.loads((OUT4 / "a4v_mutation.json").read_text())
    assert not any(r["by"] == ["crash"] for r in m["mutants"])


def test_step2_report_has_the_amendment():
    t = (V4 / "out" / "STEP2_A4.md").read_text()
    assert "## A4 amendment toys (executed threshold value" in t and "16 of 16 as expected" in t
    assert "every change against the record at commit 840b75fb" in t
    assert "hypothesis excludes the nearly-equal-states region" in t
