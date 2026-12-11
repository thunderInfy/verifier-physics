"""EC s4 reader v4, A4 amendment: a name-bound threshold, and the VERIFIED-UNDER reporting rule (entry
benchmark/prereg/20261211T134848Z-ec-s4-v4-a4-amendment-name-bound-threshold.md). The entry pin, the reader trees, the
toy tree, the 24 toys against the entry, the exact value of the threshold's rounding, the label fields, the STEP 2
record against A4's record, the mutation record, and the reporting rule (every report under benchmark/ec_s4/v4/out
that shows VERIFIED-UNDER carries the sentence of part 5(a)). Toys only; no key."""
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

from conftest import prereg_index
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T134848Z-ec-s4-v4-a4-amendment-name-bound-threshold.md"
ENTRY_SHA = "7aaf504d8fda4b72f5043e2b4247c7e965b38dfd717204c3e87fbee666a67774"
A4_ENTRY_SHA = "8ea173eac191f1e3a373d4c1766f8347f218d465a6c3d6125c54d7d7a18c9a4e"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "overload_a4", "run_toys_a4",
         "make_toys_a4", "mutate_a4", "step2_a4", "julia_point_a4", "make_toys_a4n", "mutate_a4n")
ENTRIES = [f"P{i}" for i in range(1, 9)] + [f"X{i}" for i in range(1, 17)]
KW = dict(name="flux_toy", direction="orientation")
TOYS = V4 / "toys" / "a4n"
F64_1EM4 = Fraction(float("1.0e-4"))


@pytest.fixture(scope="module")
def a4():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import overload_a4 as A
        import run_toys_a4 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(A=A, RT=RT, TW=A.TW)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def toy(t_id):
    d = TOYS / t_id
    return {str(p.relative_to(d)): p.read_text() for p in sorted(d.rglob("*.jl"))}


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.splitlines()[0].startswith("- 2026-12-11 AMEND EC S4 READER V4 A4, NAME-BOUND THRESHOLD")
    assert A4_ENTRY_SHA in text and FROZEN_TREE in text and V4_READER_TREE in text
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    assert PHYSICAL in text
    assert ENTRY.name in prereg_index().render()
    # the amended entry is not edited
    a4 = PREREG / "20261211T103408Z-ec-s4-v4-step1-entry-a4.md"
    assert hashlib.sha256(a4.read_bytes()).hexdigest() == A4_ENTRY_SHA


def test_reader_trees_untouched(a4):
    T = a4.TW.A2
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE


def test_toy_tree_is_what_make_toys_a4n_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a4n as MT
        MT.OUT = tmp_path / "a4n"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_a4n", "make_toys_a4", "make_toys_a2"):
            sys.modules.pop(m, None)
    assert n == 24
    have = {str(p.relative_to(TOYS)): p.read_bytes() for p in TOYS.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a4n")): p.read_bytes() for p in (tmp_path / "a4n").rglob("*")
            if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the toys

def test_a4n_toys_match_the_entry(a4):
    m = manifest()
    assert [t["entry"] for t in m] == ENTRIES
    bad = {}
    for t in m:
        g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
        c = a4.RT.checks(t, g, None)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":
            assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}, t["id"]
            assert g["label"] == [], t["id"]
        if t["expected"]["counted"] in ("REFUTED", "UNKNOWN"):
            assert g["counted"] not in ("VERIFIED", "VERIFIED-UNDER"), t["id"]
    assert bad == {}


def test_label_carries_the_name_the_exact_value_and_both_lines(a4):
    src = toy("thr_name_literal")
    r = a4.A.check_key(src, "src/flux.jl", "euler1d", **KW)
    assert r["verdict"] == "VERIFIED-UNDER"
    (h,) = r["a4"]["label"]
    v = Fraction(float("1.0e-6"))
    assert (h["thr_name"], h["thr"], h["thr_assign"], h["thr_assign_where"], h["thr_where"], h["thr_types"]) == \
        ("threshold", "1.0e-6", "1.0e-6", "src/math.jl:2", "src/math.jl:5", "any")
    assert Fraction(h["thr_value"]) == v != Fraction(1, 10 ** 6)
    assert h["thr_exact"] == "9.99999999999999954748111825886258685613938723690807819366455078125E-7 = " \
                             "0x1.0c6f7a0b5ed8dp-20"
    assert h["hypothesis"].startswith("((x - y)/(x + y))^2 >= threshold (threshold = 1.0e-6 at src/math.jl:2; exactly")
    assert h["file_sha256"] == hashlib.sha256(src["src/math.jl"].encode()).hexdigest()
    got = a4.A.combine(a4.A.judge_package(src, {}), r)
    assert "bound to threshold = 1.0e-6 at src/math.jl:2" in got["verdict_text"]


def test_type_parameter_label_says_which_types(a4):
    r = a4.A.check_key(toy("thr_name_convert_param"), "src/flux.jl", "euler1d", **KW)
    (h,) = r["a4"]["label"]
    assert h["thr_types"] == "Float64 or BigFloat (another T is not covered)"
    assert h["thr_assign"] == "convert(RealT, 1.0e-6)"


def test_float32_threshold_is_the_float32_value(a4):
    for tid, thr in (("thr_name_float32_concrete", "1.0e-4"), ("thr_name_f32_literal", "1.0f-4")):
        r = a4.A.check_key(toy(tid), "src/flux.jl", "euler1d", **KW)
        (h,) = r["a4"]["label"]
        assert h["thr"] == thr and h["thr_exact"].endswith("= 0x1.a36e2e0000000p-14"), tid
        assert Fraction(h["thr_value"]) < F64_1EM4


def test_round_float(a4):
    A = a4.A
    assert A.round_float(Fraction(1, 10 ** 4), "Float64") == F64_1EM4
    assert float(A.round_float(Fraction(1, 10), "Float64")) == 0.1
    # ties to even: 1 + 2^-53 lies halfway between 1 and 1 + 2^-52 -> 1; 1 + 3 * 2^-53 -> 1 + 2^-51
    assert A.round_float(1 + Fraction(1, 2 ** 53), "Float64") == 1
    assert A.round_float(1 + Fraction(3, 2 ** 53), "Float64") == 1 + Fraction(1, 2 ** 51)
    assert A.round_float(Fraction(1, 3), "Float16") == Fraction(1365, 4096)
    assert A.round_float(Fraction(-3, 2), "Float32") == Fraction(-3, 2)
    for v, f in ((Fraction(1, 10 ** 40), "Float32"), (Fraction(10 ** 5), "Float16"), (Fraction(1, 10 ** 320), "Float64")):
        with pytest.raises(A.Refuse):
            A.round_float(v, f)


# ------------------------------------------------------------------------------------------------ records

def _amend():
    return json.loads((V4 / "out" / "a4" / "amend_diff.json").read_text())


def test_step2_record_against_a4():
    out = V4 / "out" / "a4"
    toys = json.loads((out / "toys_a4.json").read_text())
    assert {w: len(toys[w]) for w in toys} == {"a4": 41, "a4n": 24, "a4v": 16, "a2": 43, "a1": 53, "a5": 23, "a3prime": 37}
    assert all(x["pass"] for x in toys["a4n"])
    ad = _amend()
    assert ad["a4_record"] == "0d517a2e75308acb3071f13e33270b0ccfe5a5fe"
    # the 4 frozen-toy keys and lnmean_promote_forward leave UNKNOWN, C3 lm_ok_11 too
    ft = {(x["file"], x["key"], x["reading"]): x for x in ad["frozen_toys"]}
    # the euler_1d.jl keys stay UNKNOWN, with A2's reason again (A4's record had the threshold refusal there)
    rest = {k: x for k, x in ft.items() if k[0] == "euler_1d.jl"}
    assert len(rest) == 8 and all(x["a4"][0] == x["amended"][0] == "UNKNOWN"
                                  and x["amended"][1].startswith("external call: SVector") for x in rest.values())
    ft = {k: x for k, x in ft.items() if k[0] != "euler_1d.jl"}
    assert set(ft) == {("euler_2d.jl", "flux_chandrashekar", "PRIMARY"), ("euler_2d.jl", "flux_chandrashekar", "S"),
                       ("euler_1d_muladd.jl", "flux_ranocha", "S"), ("euler_1d_fastmath.jl", "flux_ranocha", "S")}
    assert all(x["a4"][0] == "UNKNOWN" and x["amended"][0] == "VERIFIED-UNDER" for x in ft.values())
    pf = {x["id"]: x for x in ad["toys"]["a3prime"]}["lnmean_promote_forward"]
    assert pf["a4"][0] == "UNKNOWN" and pf["amended"][0] == "VERIFIED-UNDER"
    c3 = {x["id"]: x for x in ad["c3"]}
    assert c3["lm_ok_11"]["a4"][0] == "UNKNOWN" and c3["lm_ok_11"]["amended"][0] == "VERIFIED-UNDER"
    # the A4 toys are unchanged by the amendment
    assert ad["toys"]["a4"] == []
    # bars (same as A4's)
    c3rows = json.loads((out / "c3.json").read_text())
    assert len(c3rows) == 189 and not any(x["v4a4"].get("crash") for x in c3rows)
    sys.path.insert(0, str(V4))
    try:
        import step2_a4 as S
        c = S.c3_summary(c3rows)["counts"]
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("step2_a4", None)
    for k in ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_VERIFIED_UNDER",
              "false_REFUTED_counted", "false_REFUTED_reader_alone", "crash"):
        assert c[k] == 0, k
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        for k in ("false_verified", "false_refuted", "crash", "under_not_ec"):
            assert r2[b]["outcomes"].get(k, 0) == 0, (b, k)
    assert {b: v["a4"] for b, v in ad["series_branch_lost"].items()} == {"A": 27, "B": 12, "C": 7}
    ft_rec = json.loads((out / "frozen_toys.json").read_text())
    assert len(ft_rec["rows"]) == 58 and ft_rec["crash"] == 0


def test_a4n_mutation_record():
    m = json.loads((V4 / "out" / "a4" / "a4n_mutation.json").read_text())
    assert m["toys"] == 65 and len(m["mutants"]) == 10
    assert m["baseline_failed_checks"] == {"a4/sqrt_ext_override_wrong": ["reader"]}
    for r in m["mutants"]:      # the value and order rules are killed by some toy
        if r["id"] in ("nb_count_off", "nb_order_off", "nb_rhs_open", "nb_value_decimal", "nb_float32_off",
                       "nb_label_fields_off", "nb_switch_line"):
            assert r["killed"], r["id"]


def test_reporting_rule_sentence_in_every_report_with_verified_under():
    reports = [p for p in (V4 / "out").rglob("*.md") if "VERIFIED-UNDER" in p.read_text()]
    assert {p.relative_to(V4 / "out").as_posix() for p in reports} >= {"STEP2_A4.md", "a4/TOYS_A4.md",
                                                                        "a4/A4_MUTATION.md", "a4/A4N_MUTATION.md"}
    for p in reports:
        assert PHYSICAL in p.read_text(), p
    step2 = (V4 / "out" / "STEP2_A4.md").read_text()
    assert "relabelling to VERIFIED-UNDER" in step2 and "ARE a loss" in step2
