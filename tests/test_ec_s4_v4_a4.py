"""EC s4 reader v4, STEP 1 part A4 [overload:package-math] with discharge and the L1 label VERIFIED-UNDER: entry
benchmark/prereg/20261211T103408Z-ec-s4-v4-step1-entry-a4.md, the module benchmark/ec_s4/v4/overload_a4.py, the A4
toys and the STEP 2 / mutation-round records. Toys only; no key. The Julia cross-check of the named point P skips when
Julia is absent.

overload_a4 imports svector_ctor, the A1 pre-pass and the v4 reader, which has the frozen reader's module names, so
every test gets them from the `a4` fixture (sys.modules / sys.path swapped and restored, as the A2 tests do)."""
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
ENTRY = PREREG / "20261211T103408Z-ec-s4-v4-step1-entry-a4.md"
ENTRY_SHA = "8ea173eac191f1e3a373d4c1766f8347f218d465a6c3d6125c54d7d7a18c9a4e"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"     # A4 does not edit the reader (entry 3)
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "overload_a4", "run_toys_a4",
         "make_toys_a4", "mutate_a4", "step2_a4", "julia_point_a4", "make_toys_a4n", "mutate_a4n")
ENTRIES = ([f"S{i}" for i in range(1, 11)] + [f"L{i}" for i in range(1, 24)] + [f"M{i}" for i in range(1, 9)])
KW = dict(name="flux_toy", direction="orientation")
TOYS = V4 / "toys" / "a4"


@pytest.fixture(scope="module")
def a4():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import overload_a4 as A
        import run_toys_a4 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(A=A, RT=RT, PM=A.PM, C=A.C, A2=A.A2, TW=A.TW)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def toy(t_id):
    d = TOYS / t_id
    src, ext = {}, {}
    for p in sorted(d.rglob("*.jl")):
        rel = str(p.relative_to(d))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text()
    return src, ext


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A4")
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    for s in ("VERIFIED-UNDER", "G0", "series branch", "file's sha256", V4_READER_TREE, FROZEN_TREE,
              "coverage AND tightening"):
        assert s in text, s
    assert ENTRY.name in prereg_index().render()


def test_reader_trees_untouched(a4):
    T = a4.TW.A2          # the frozen A2 *tripwire* module (ADDENDUM_READER), not the allowance
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE
    assert not (V4 / "reader" / "overload_a4.py").exists()


def test_toy_tree_is_what_make_toys_a4_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a4 as MT
        MT.OUT = tmp_path / "a4"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_a4", None)
        sys.modules.pop("make_toys_a2", None)
    assert n == 41
    have = {str(p.relative_to(TOYS)): p.read_bytes() for p in TOYS.rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a4")): p.read_bytes() for p in (tmp_path / "a4").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the A4 toys

def test_a4_toys_match_the_entry_except_the_reported_miss(a4):
    m = manifest()
    assert [t["entry"] for t in m] == ENTRIES
    bad = {}
    for t in m:
        g = a4.RT.run_one(a4.A, a4.A.check_key, a4.A.combine, TOYS, t, "v4a4", a4.A)
        c = a4.RT.checks(t, g, None)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":       # no A4 tag on an UNKNOWN
            assert not {x for x in g["counted_tags"] if x.startswith("overload:package-math:")}, t["id"]
        if t["expected"]["counted"] in ("REFUTED", "UNKNOWN"):
            assert g["counted"] != "VERIFIED-UNDER", t["id"]          # never VERIFIED-UNDER for a wrong body
    # M6 (sqrt_ext_override_wrong): the counted verdict is UNKNOWN as expected, but the manifest also fixed the reader
    # alone (without the tripwire) as UNKNOWN; the reader reads src/ only and decides (VERIFIED). An expectation
    # error, reported in out/STEP2_A4.md as a miss, not re-expected. Since amendment A7 (entry 20261212T035122Z) the
    # reader alone is UNKNOWN there too (A7c: the qualified sqrt in ext/ the A3' judgment does not accept; listed as a
    # reader-only change in out/a7/STEP2_A7.md), so the manifest's expectation now holds and there is no miss.
    assert bad == {}


def test_the_load_bearing_pair(a4):
    src, ext = toy("sqrt_m3_discharged")
    sha = hashlib.sha256(src["src/math.jl"].encode()).hexdigest()
    b = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    a = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, domain={"positive": ["rho", "G"]}, **KW)
    assert b["verdict"] == "VERIFIED" and b["a4"]["label"] == []
    assert [h["kind"] for h in b["a4"]["discharged"]] == ["sqrt"]
    assert a["verdict"] == "VERIFIED-UNDER"
    hs = [h for h in a["a4"]["label"] if h["kind"] == "sqrt"]
    assert len(hs) == 1 and "every sqrt argument >= 0" in hs[0]["hypothesis"]
    assert hs[0]["function"] == "sqrt" and hs[0]["file"] == "src/math.jl" and hs[0]["file_sha256"] == sha
    assert len(hs[0]["calls"]) == 2 and all(c.startswith("sqrt(") for c in hs[0]["calls"])
    assert any(h["kind"] == "domain" and "p_L > 0 and p_R > 0" in h["hypothesis"] for h in a["a4"]["label"])
    # VERIFIED-UNDER is its own verdict: the reader's own verdict and re-check stay in the certificate
    assert a["certificate"]["reader_verdict"] == "VERIFIED" and a["certificate"]["a4"]["state"] == "verified-under"


def test_label_carries_thr_its_line_and_the_file_hash(a4):
    src, ext = toy("lnmean_series")
    r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "VERIFIED-UNDER"
    (h,) = r["a4"]["label"]
    assert h["kind"] == "ln_mean" and h["thr"] == "1.0e-6" and h["thr_where"] == "src/math.jl:4"
    assert h["file_sha256"] == hashlib.sha256(src["src/math.jl"].encode()).hexdigest()
    # amendment 20261211T165642Z part 4: the executed value and the comparison type in the text
    assert h["hypothesis"].startswith(
        "((x - y)/(x + y))^2 >= 1.0e-6 (Float64 literal; exactly "
        "9.99999999999999954748111825886258685613938723690807819366455078125E-7 = 0x1.0c6f7a0b5ed8dp-20; compared in "
        "Float64 or BigFloat) at every call ln_mean(x, y)")
    assert r["certificate"]["a4"]["note"].startswith("consistency (i)")
    tw = a4.A.judge_package(src, ext)
    got = a4.A.combine(tw, r)
    assert got["verdict"] == "VERIFIED-UNDER" and "under: ln_mean (src/math.jl sha256" in got["verdict_text"]
    assert "series differs" not in got["verdict_text"]        # the A3' O(eps^k) line is gone (tightening)


def test_le_versus_lt(a4):
    src, ext = toy("lnmean_series_le")
    r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["a4"]["label"][0]["hypothesis"].startswith("((x - y)/(x + y))^2 > 1.0e-6")


def test_judgment_is_scoped(a4):
    """A4's judgment wraps ec_pm only inside a call; the A2 state is unchanged before and after."""
    orig = (a4.PM._helper_method, a4.PM._reduce_method)
    src, ext = toy("lnmean_series")
    r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert (a4.PM._helper_method, a4.PM._reduce_method) == orig
    s = a4.A2.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "VERIFIED-UNDER" and s["verdict"] == "VERIFIED"
    with pytest.raises(RuntimeError):
        with a4.A.judgment():
            assert a4.PM._helper_method is not orig[0]
            raise RuntimeError("x")
    assert (a4.PM._helper_method, a4.PM._reduce_method) == orig


def test_wrong_log_branch_is_refuted_in_the_log_branch(a4):
    for tid in ("lnmean_wrong_log_branch", "lnmean_wrong_log_branch_undischarged"):
        src, ext = toy(tid)
        t = next(x for x in manifest() if x["id"] == tid)
        r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, domain=t["key"].get("domain"), **KW)
        assert r["verdict"] == "REFUTED", tid
        w = r["certificate"]["a4"]["witness"]
        assert w["residual"]["check"] == "tadmor" and w["calls"] and all(c["in_log_branch"] for c in w["calls"])
        assert r["certificate"]["a4"]["mpmath"]["agrees"] is True
        lo, hi = (Fraction(x) for x in w["enclosure"])
        assert lo > 0 or hi < 0


@pytest.mark.parametrize("tid,expect", [("lnmean_series_wrong_flux", Fraction(-3, 4)),
                                        ("lnmean_wrong_log_branch", None)])
def test_named_point_P(a4, tid, expect):
    """Entry 9 (L10, L11): A4's evaluator at P, every helper call in its log branch, the residual excludes 0."""
    src, ext = toy(tid)
    t = next(x for x in manifest() if x["id"] == tid)
    r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    pc = a4.RT.point_check(a4.A, r, t["expected"]["point"])
    (x,) = pc["tadmor"]
    assert x["excludes_zero"] and x["all_calls_in_log_branch"]
    assert [c["q_lo"] for c in x["calls"]] == pytest.approx([1 / 9, 1 / 49])
    if expect is not None:
        assert x["enclosure"] == pytest.approx([float(expect)] * 2)


def test_named_point_P_julia(a4):
    """The same residual on the toy's own Julia code (Julia 1.10.14, BigFloat); skipped without Julia."""
    sys.path.insert(0, str(V4))
    try:
        import julia_point_a4 as JP
    finally:
        sys.path.remove(str(V4))
    if JP.julia_bin() is None:
        pytest.skip("no Julia")
    for tid in ("lnmean_series_wrong_flux", "lnmean_wrong_log_branch"):
        j = JP.run(tid)
        assert j.get("version") == "1.10.14", j
        src, ext = toy(tid)
        t = next(x for x in manifest() if x["id"] == tid)
        r = a4.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
        (x,) = a4.RT.point_check(a4.A, r, t["expected"]["point"])["tadmor"]
        assert j["residual"] == pytest.approx(x["enclosure"][0], rel=1e-12, abs=1e-12)
        assert float(j["q_rho"]) == pytest.approx(1 / 9) and float(j["q_beta"]) == pytest.approx(1 / 49)
    # control: the correct flux has a zero residual at P in Julia too
    j = JP.run("lnmean_series", point=next(x for x in manifest() if x["id"] == "lnmean_wrong_log_branch")
               ["expected"]["point"])
    assert abs(j["residual"]) < 1e-60


# ------------------------------------------------------------------------------------------------ small units

def test_q_kinds(a4):
    A = a4.A
    x, y = ["x"], ["y"]
    f = ["/", ["-", x, y], ["+", x, y]]
    assert A._q_kind(["*", f, f]) == "f2" and A._q_kind(["^", f, 2]) == "f2"
    assert A._q_kind(["abs", ["-", ["/", x, y], ["c", "1"]]]) == "ratio_xy"
    assert A._q_kind(["abs", ["-", ["/", y, x], ["c", "1"]]]) == "ratio_yx"
    assert A._q_kind(["abs", ["-", y, x]]) == "diff"
    for bad in (["abs", f], ["^", ["-", x, y], 2], ["-", ["/", x, y], ["c", "1"]], ["log", ["/", x, y]]):
        with pytest.raises(A.Refuse):
            A._q_kind(bad)


def test_trace_helpers(a4):
    A = a4.A
    nodes = [["atom", "rho_L"], ["atom", "p_L"], ["div", 0, 1], ["sqrt", 2], ["atom", "w1_L"], ["mul", 4, 4]]
    assert A.subtree(nodes, 3) == {0, 1, 2, 3}
    assert A.render(nodes, 3) == "sqrt((rho_L / p_L))"
    assert A.atom_base("rho_L") == "rho" and A.atom_base("G") == "G"
    assert A.stated_positive("euler", None) == {"rho", "p", "G"}
    assert A.stated_positive("euler", {"positive": ["rho"]}) == {"rho"}


# ------------------------------------------------------------------------------------------------ records

def _k(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def test_step2_record_a4():
    out = V4 / "out" / "a4"
    toys = json.loads((out / "toys_a4.json").read_text())
    assert {w: len(toys[w]) for w in toys} == {"a4": 41, "a4n": 24, "a4v": 16, "a2": 43, "a1": 53, "a5": 23, "a3prime": 37}
    assert sorted(x["entry"] for x in toys["a4"] if not x["pass"]) == ["M6"]
    for w in toys:
        for x in toys[w]:
            g, p = x["v4a4"], x["previous_v4"]
            assert g["counted"] != "CRASH"
            if w in ("a4", "a4n", "a4v"):   # a4n, a4v: the amendments, tested in test_ec_s4_v4_a4n.py, _a4v.py
                continue
            # existing toys: the truth their own entries fix is never contradicted
            if x["truth"] == "EC":
                assert g["counted"] != "REFUTED", x["id"]
            if x["truth"] == "not EC":
                assert g["counted"] not in ("VERIFIED", "VERIFIED-UNDER"), x["id"]
            # every change is of a kind the entry names (part 10)
            if _k(g) != _k(p):
                assert (p["counted"], g["counted"]) in {("VERIFIED", "VERIFIED-UNDER"), ("UNKNOWN", "VERIFIED-UNDER"),
                                                        ("VERIFIED", "UNKNOWN"), ("UNKNOWN", "UNKNOWN"),
                                                        ("UNKNOWN", "REFUTED")}, x["id"]
    ft = json.loads((out / "frozen_toys.json").read_text())
    assert len(ft["rows"]) == 58 and ft["crash"] == 0
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x["v4a4"].get("crash") or x["v4a2"].get("crash") for x in c3)
    sys.path.insert(0, str(V4))
    try:
        import step2_a4 as S
        s = S.c3_summary(c3)
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("step2_a4", None)
    c = s["counts"]
    for k in ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_VERIFIED_UNDER",
              "false_REFUTED_counted", "false_REFUTED_reader_alone", "crash"):
        assert c[k] == 0, k
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        for k in ("false_verified", "false_refuted", "crash", "under_not_ec"):
            assert o.get(k, 0) == 0, (b, k)
    text = (V4 / "out" / "STEP2_A4.md").read_text()
    assert "VERIFIED-UNDER" in text and "MISS sqrt_ext_override_wrong (M6)" in text


def test_a4_mutation_record():
    m = json.loads((V4 / "out" / "a4" / "a4_mutation.json").read_text())
    assert m["toys"] == 41 and len(m["mutants"]) == 23
    assert m["baseline_failed_checks"] == {"sqrt_ext_override_wrong": ["reader"]}
    for r in m["mutants"]:      # the soundness-critical rules are killed by some toy
        if r["id"] in ("wrong_as_exact", "wrong_search_off", "series_kept", "discharge_always", "hd_dropped",
                       "thr_op_ignored", "reversed_admitted", "near_check_off", "g0_off"):
            assert r["killed"], r["id"]
