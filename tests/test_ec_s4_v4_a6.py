"""EC s4 reader v4, STEP 1 part A6 [dispatch:unique]: entry
benchmark/prereg/20261211T105456Z-ec-s4-v4-step1-entry-a6.md and its amendment 20261211T110315Z, the module
benchmark/ec_s4/v4/dispatch_unique.py, the A6 toys, the Julia cross-check and the STEP 2 / mutation-round records.
Toys only; no key. The Julia tests skip when no Julia is found.

dispatch_unique imports evalpoly_sum, svector_ctor, the A1 pre-pass and the v4 reader, which has the frozen reader's
module names, so every test gets them from the `a6` fixture (sys.modules / sys.path swapped and restored, as the A1-A3
tests do)."""
import hashlib
import json
import sys
from pathlib import Path

from conftest import prereg_index
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T105456Z-ec-s4-v4-step1-entry-a6.md"
ENTRY_SHA = "ada214e928c87a88d4660bc778c1b2f14d3b54b17e76f4021e94e34c6723808d"
AMEND = PREREG / "20261211T110315Z-ec-s4-v4-a6-bare-declaration.md"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"     # the A5 state: A1, A2, A3 and A6 do not edit the reader
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "evalpoly_sum", "run_toys_a3",
         "make_toys_a3", "mutate_a3", "step2_a3", "dispatch_unique", "run_toys_a6", "make_toys_a6", "mutate_a6",
         "step2_a6", "julia_a6")
A6_ENTRIES = [f"T{i}" for i in range(1, 15)] + [f"M{i}" for i in range(1, 19)] + ["K1"]
MISSES = {"T6": ["counted", "frozen", "reader", "tags"], "M10": ["a6"]}     # reported in out/STEP2_A6.md
# K1 (single_method_narrowed): its manifest expects the VERIFIED of the A6 entry; since entry 20261211T223154Z A6
# judges a function's only method and refuses K1 (UNKNOWN, refused): a planned change, reported in
# out/a6/s/STEP2_A6S.md
MISSES_NOW = MISSES | {"K1": ["a6", "counted", "reader", "tags"]}
KW = dict(name="flux_toy", direction="orientation")
TAG = "dispatch:unique"


@pytest.fixture(scope="module")
def a6():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import dispatch_unique as A
        import run_toys_a6 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, A=A, A3=A.A3, R=A.R, C=A.C, J=A.J, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def toy_files(which, tid):
    d = V4 / "toys" / which / tid
    src, ext = {}, {}
    for p in sorted(d.rglob("*.jl")):
        rel = str(p.relative_to(d))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text()
    return src, ext


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry_and_amendment():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A6 [dispatch:unique]")
    for tid in A6_ENTRIES:
        assert f"  {tid} " in text, tid
    assert "BOTH, mostly a TIGHTENING" in text and V4_READER_TREE in text and FROZEN_TREE in text
    am = AMEND.read_text()
    assert ENTRY_SHA in am and "beb1d1a64996969d32ee097a9cfd9e3f98f0d25ebb3779f81c3c6dd8347544fe" in am
    index = prereg_index().render()
    assert ENTRY.name in index and AMEND.name in index


def test_reader_trees_untouched(a6):
    T = a6.TW.A2          # the frozen A2 *tripwire* module (ADDENDUM_READER), not the allowance
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE
    assert not (V4 / "reader" / "dispatch_unique.py").exists()


def test_toy_tree_is_what_make_toys_a6_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a6 as MT
        MT.OUT = tmp_path / "a6"
        assert MT.write() == 33
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_a6", "make_toys_a3", "make_toys_a2"):
            sys.modules.pop(m, None)
    have = {str(p.relative_to(V4 / "toys" / "a6")): p.read_bytes() for p in (V4 / "toys" / "a6").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a6")): p.read_bytes() for p in (tmp_path / "a6").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the toys

def test_toys_match_the_entry_but_the_two_reported_misses(a6):
    manifest = json.loads((V4 / "toys" / "a6" / "MANIFEST.json").read_text())["toys"]
    assert [t["entry"] for t in manifest] == A6_ENTRIES
    sys.path.insert(0, str(EC / "a3prime"))      # the frozen reader is checked by the record test, not rerun here
    bad = {}
    for t in manifest:
        src, ext = toy_files("a6", t["id"])
        k = t["key"]
        tw = a6.TW.judge_package(src, ext)
        r = a6.A.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                           direction=k["direction"], claim=k["claim"], ext=ext)
        got = a6.TW.combine(tw, r)
        g = {"counted": got["verdict"], "counted_reason_code": got["reason_code"], "counted_tags": got["tags"],
             "scope_line": got["scope_line"], "scope_assumptions": got["scope_assumptions"],
             "verdict_text": got["verdict_text"], "reader": r["verdict"],
             "reader_reason_code": r["certificate"].get("reason_code"), "a2": (r.get("a2") or {}).get("state"),
             "a3": (r.get("a3") or {}).get("state"), "a3_touched": (r.get("a3") or {}).get("touched"),
             "a6": r["a6"]["state"]}
        c = a6.RT.checks(t, g)
        if not all(c.values()):
            bad[t["entry"]] = sorted(x for x, ok in c.items() if not ok)
        if g["counted"] == "UNKNOWN":
            assert TAG not in g["counted_tags"], t["id"]
        if TAG in g["counted_tags"]:
            assert r["a6"]["picked"], t["id"]
    sys.path.remove(str(EC / "a3prime"))
    assert bad == {k: [x for x in v if x != "frozen"] for k, v in MISSES_NOW.items()}


def test_resolve_is_restored(a6):
    assert a6.R.resolve is a6.A.FROZEN_RESOLVE
    src, ext = toy_files("a6", "two_dims")
    a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert a6.R.resolve is a6.A.FROZEN_RESOLVE and a6.A._CTX is None
    with pytest.raises(ValueError):
        a6.A.check_key(src, "src/flux.jl", "euler1d", claim="neither", ext=ext, **KW)
    assert a6.R.resolve is a6.A.FROZEN_RESOLVE and a6.A._CTX is None


def test_inactive_is_main_v4(a6):
    src, ext = toy_files("a3", "evalpoly_linear")
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a6.A3.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["a6"]["state"] == "inactive" and r["certificate"]["a6"]["incoming_sha256"] == s["sha256"]
    assert (r["verdict"], r["reason"], r["tags"]) == (s["verdict"], s["reason"], s["tags"]) and TAG not in r["tags"]
    assert r["sha256"] == a6.C.sha256(r["certificate"])


def test_pick_tags_and_records(a6):
    src, ext = toy_files("a6", "two_dims_swapped_1d")
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "REFUTED" and TAG in r["tags"] and r["a6"]["picked"] == ["src/equations.jl:5"]
    d = r["certificate"]["a6"]["decisions"]
    assert {x["phase"] for x in d} == {"scan", "evaluation"} and all(x["outcome"] == "picked" for x in d)
    ev = next(x for x in d if x["phase"] == "evaluation")
    assert ev["types"] == ["SVector", "CompressibleEulerEquations1D"]
    assert [m["status"] for m in ev["methods"]] == ["yes", "no"]


def test_refusal_reason_text(a6):
    src, ext = toy_files("a6", "untyped_fallback")
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a6.A3.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert s["verdict"] == "VERIFIED"                     # main picks the typed method (most specific)
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "external call"
    assert r["reason"].startswith("external call: cons2prim (ambiguous dispatch: 2 methods may apply: ")
    assert r["certificate"]["a6"]["reason_from"] == "external call: cons2prim (dispatch: 2 methods match)"
    assert TAG not in r["tags"]


def test_float_specialised_keeps_r2(a6):
    src, ext = toy_files("a6", "float_specialised")
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "type-specialised dispatch"
    assert r["a6"]["state"] == "inactive" and r["certificate"]["a6"]["deferred"]


# ------------------------------------------------------------------------------------------------ applicability

PRELUDE = """abstract type AE end
abstract type AS end
struct E1{RealT <: Real} <: AE
    gamma::RealT
end
"""


@pytest.mark.parametrize("sig,types,want", [
    ("f(u, e::E1) = 1", [None, "E1"], "yes"),
    ("f(u, e::AE) = 1", [None, "E1"], "yes"),
    ("f(u, e::AS) = 1", [None, "E1"], "no"),
    ("f(u, e) = 1", [None, None], "yes"),
    ("f(u::AbstractVector, e) = 1", [None, "E1"], "maybe"),
    ("f(u::AbstractVector, e) = 1", ["SVector", "E1"], "yes"),
    ("f(u::SArray, e) = 1", ["SVector", "E1"], "yes"),
    ("f(u::Tuple, e) = 1", ["SVector", "E1"], "no"),
    ("f(u::SVector, e) = 1", ["AbstractVector", "E1"], "maybe"),
    ("f(u, e::E1{Float32}) = 1", [None, "E1"], "maybe"),
    ("f(u, e::E1{T}) where {T} = 1", [None, "E1"], "yes"),
    ("f(u, e::E1{T}) where {T <: AbstractFloat} = 1", [None, "E1"], "maybe"),
    ("f(u, e::AS{T}) where {T} = 1", [None, "E1"], "no"),
    ("f(x::T, y::T) where {T} = 1", ["Float64", "Float64"], "maybe"),
    ("f(x::T) where {T <: Real} = 1", ["Float64"], "yes"),
    ("f(x::T) where T <: Integer = 1", ["Float64"], "no"),
    ("f(x::Float64) = 1", ["Float64"], "maybe"),
    ("f(x::AbstractFloat) = 1", ["Float64"], "maybe"),
    ("f(x::Integer) = 1", ["Float64"], "no"),
    ("f(x::Real) = 1", ["Float64"], "yes"),
    ("f(k::Int64) = 1", ["Int"], "yes"),
    ("f(k::Int32) = 1", ["Int"], "no"),
    ("f(k::Val{1}) = 1", ["Int"], "no"),
    ("f(x::Union{Int, Float64}) = 1", ["Float64"], "maybe"),
    ("f(x::Foreign) = 1", ["E1"], "maybe"),
    ("f(x, y = 1) = 1", ["Float64"], "yes"),
    ("f(x, y = 1) = 1", ["Float64", "Float64", "Float64"], "no"),
    ("f(x, rest...) = 1", ["Float64", "Float64", "Float64"], "yes"),
    ("f(x, rest...) = 1", [], "no"),
    ("f(x; k) = 1", ["Float64"], "yes"),
    ("f(x) = 1", ["Float64", "Float64"], "no"),
    ("@mymacro f(x::Integer) = 1", ["Float64"], "maybe"),
    ("@inline f(x::Integer) = 1", ["Float64"], "no"),
])
def test_applicable(a6, sig, types, want):
    src = a6.R.Source({"src/a.jl": PRELUDE + sig + "\n"})
    fd = src.funcs["f"][0]
    assert a6.A.applicable(src, fd, types)[0] == want


def _info(a6, files, ext=None, name="g"):
    return a6.A.name_info(a6.R.Source(files), ext or {}, name)


def test_name_info_conditions(a6):
    two = "g(x::Integer) = 1\ng(x::AbstractFloat) = 2\n"
    assert _info(a6, {"src/a.jl": two}) | {"indexed": None} == {
        "indexed": None, "unindexed": [], "ext": [], "count": 2, "fails": []}
    i = _info(a6, {"src/a.jl": "import Other: g\n" + two})
    assert [c for c, _ in i["fails"]] == ["c1"]
    i = _info(a6, {"src/a.jl": two}, {"ext/E.jl": "module E\nusing P\nP.g(x::Bool) = 3\nend\n"})
    assert i["count"] == 3 and [c for c, _ in i["fails"]] == ["c2"]
    i = _info(a6, {"src/a.jl": two + "macro m(x)\n    x\nend\n"})
    assert [c for c, _ in i["fails"]] == ["c3"]
    i = _info(a6, {"src/a.jl": two + "eval(:(h(x) = 1))\n"})
    assert [c for c, _ in i["fails"]] == ["c4"]
    i = _info(a6, {"src/a.jl": two + "@define_more g Bool\n"})
    assert [c for c, _ in i["fails"]] == ["c5"]
    i = _info(a6, {"src/a.jl": two + "@inline g(x::Bool) = 3\n"})
    assert i["count"] == 3 and i["fails"] == []


def test_bare_declaration_is_not_a_method(a6):
    one = "g(x::Integer) = 1\n"
    for decl in ("function g end\n", "    function g end  # forward\n"):
        i = _info(a6, {"src/a.jl": decl + one})
        assert i["count"] == 1 and i["fails"] == [], decl
    # the two-line form: not covered by the one-line pattern of 20261211T110315Z (STEP 2, C3: decl_ok_long); since
    # entry 20261211T223154Z (change 2) read from the parser's record, so it is not a method either
    i = _info(a6, {"src/a.jl": "function g\nend\n" + one})
    assert i["count"] == 1 and i["fails"] == []
    i = _info(a6, {"src/a.jl": "function M.g\nend\n" + one})    # a qualified declaration still fails c2
    assert i["count"] == 2 and [c for c, _ in i["fails"]] == ["c2"]
    i = _info(a6, {"src/a.jl": one}, {"ext/E.jl": "function g end\n"})
    assert [c for c, _ in i["fails"]] == ["c2"]


# ------------------------------------------------------------------------------------------------ Julia

def test_julia_cross_check_live(a6):
    sys.path.insert(0, str(V4))
    try:
        import julia_a6 as JA
    finally:
        sys.path.remove(str(V4))
    jl = JA.julia_bin()
    if not jl:
        pytest.skip("no Julia")
    rows = {x["id"]: x for x in json.loads((V4 / "out" / "a6" / "toys_a6.json").read_text())["a6"]}
    manifest = {t["id"]: t for t in json.loads((V4 / "toys" / "a6" / "MANIFEST.json").read_text())["toys"]}
    for tid, want in (("two_dims", "src/equations.jl:5"), ("default_argument", "src/equations.jl:12"),
                      ("ext_method", "ext/ToyExt.jl:6")):
        r = JA.run_toy(jl, manifest[tid], rows[tid])
        assert r["load"] == "ok" and r["soundness_failures"] == [] and r["expected"]["as_expected"], tid
        assert r["expected"]["julia"] == want, tid
    r = JA.run_toy(jl, manifest["julia_ambiguous"], rows["julia_ambiguous"])
    assert r["expected"]["julia"].startswith("error") and r["expected"]["as_expected"]


def test_julia_record():
    j = json.loads((V4 / "out" / "a6" / "julia_a6.json").read_text())
    assert j["julia"] == "1.10.14" and len(j["toys"]) == 33
    assert all(t["load"] == "ok" for t in j["toys"])
    assert [f for t in j["toys"] for f in t["soundness_failures"]] == []
    picks = [d for t in j["toys"] for d in t["decisions"] if d["a6"] == "picked"]
    assert len(picks) >= 14 and all(d["agree"] for d in picks)
    assert all(t["expected"]["as_expected"] for t in j["toys"])
    assert "Soundness failures (A6 picked a method Julia does not pick): 0." in (
        V4 / "out" / "a6" / "JULIA_A6.md").read_text()


# ------------------------------------------------------------------------------------------------ records

def _k(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def test_toy_record_a6():
    toys = json.loads((V4 / "out" / "a6" / "toys_a6.json").read_text())
    assert {w: len(toys[w]) for w in toys} == {"a6": 33, "a3": 51, "a2gap": 4, "a2": 43, "a1": 53, "a5": 23,
                                               "a3prime": 37}
    assert sorted(x["entry"] for x in toys["a6"] if not x["pass"]) == ["M10", "T6"]
    for w in ("a3", "a2gap", "a2", "a1", "a5", "a3prime"):       # after the amendment nothing moves there
        for x in toys[w]:
            assert _k(x["v4a6"]) == _k(x["main_v4"]) and x["v4a6"]["counted_tags"] == x["main_v4"]["counted_tags"]
    assert sorted(x["id"] for w in ("a2", "a1", "a5", "a3prime") for x in toys[w] if not x["pass"]) == [
        "mut_wrong_field_destructure", "swapped_cons2prim"]       # the known misses of earlier steps, as on main
    for x in toys["a6"]:
        e = x["expected"]["counted"]
        assert not (x["v4a6"]["counted"] == "VERIFIED" and e != "VERIFIED"), x["id"]
        assert not (x["v4a6"]["counted"] == "REFUTED" and e != "REFUTED"), x["id"]
    run1 = json.loads((V4 / "out" / "a6" / "run1" / "toys_a6.json").read_text())
    moved = sorted(x["id"] for w in run1 if w != "a6" for x in run1[w] if _k(x["v4a6"]) != _k(x["main_v4"]))
    assert moved == ["decl_with_methods", "nt_run14_shape"]


def test_mutation_record_a6():
    m = json.loads((V4 / "out" / "a6" / "a6_mutation.json").read_text())
    assert m["toys"] == 33 and m["base_failing_toys"] == ["a6:macro_method", "a6:sibling_abstract"]
    assert len(m["mutants"]) == 35 and sum(r["killed"] for r in m["mutants"]) == 18
    # reported in out/a6/A6_MUTATION.md and out/STEP2_A6.md; not hidden by new toys after the run
    assert sorted(r["id"] for r in m["mutants"] if not r["killed"]) == sorted([
        "c2_unindexed_off", "c2_qualified_off", "c2_interpolated_off", "c3_off", "c4_off", "c5_off",
        "bare_declaration_counted", "macro_made_trusted", "bounded_var_yes", "diagonal_ignored",
        "float_specific_yes", "unknown_arg_yes", "subtype_param_yes", "unknown_chain_disjoint", "no_method_frozen",
        "tag_on_unknown", "reason_not_rewritten"])
    killed = {r["id"] for r in m["mutants"] if r["killed"]}
    assert {"most_specific_restored", "defaults_ignored", "vararg_ignored", "curly_bare", "maybe_as_yes",
            "maybe_as_no", "c1_off", "c2_ext_off", "fails_ignored", "int64_alias_dropped"} <= killed


def test_step2_record_a6():
    out = V4 / "out" / "a6"
    ft = json.loads((out / "frozen_toys.json").read_text())
    assert len(ft["rows"]) == 58 and ft["changed_vs_main_v4"] == [] and ft["tags_only"] == [] and ft["crash"] == 0
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x["v4a6"].get("crash") for x in c3)
    moved = [x for x in c3 if _k(x["v4a6"]) != _k(x["v4a3"])]
    assert [(x["id"], x["truth"], x["v4a3"]["counted"], x["v4a6"]["counted"]) for x in moved] == [
        ("decl_ok_long", "correct", "VERIFIED", "UNKNOWN")]
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
        assert r2[b]["changed_vs_main_v4"] == [] and r2[b]["other_tag_counts_equal_main"], b
    assert {b: r2[b]["tag_counts"][TAG] for b in r2} == {"A": 0, "B": 79, "C": 19}
    text = (V4 / "out" / "STEP2_A6.md").read_text()
    assert "31 of 33 as expected" in text and "decl_ok_long" in text and "18 of 35 mutants killed" in text
    for x in c3:
        if x["truth"] != "correct":
            assert x["v4a6"]["counted"] != "VERIFIED", x["id"]
        else:
            assert x["v4a6"]["counted"] != "REFUTED", x["id"]
