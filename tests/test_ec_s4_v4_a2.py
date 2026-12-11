"""EC s4 reader v4, STEP 1 part A2 [ctor:SVector]: entry benchmark/prereg/20261211T073958Z-ec-s4-v4-step1-entry-a2.md
(tag rule 20261211T074234Z-ec-s4-v4-a2-clarify-tag.md), the module benchmark/ec_s4/v4/svector_ctor.py, the A2 toys and
the STEP 2 / mutation-round records. Toys only; no Julia; no key.

svector_ctor imports the A1 pre-pass and the v4 reader, which has the frozen reader's module names, so every test gets
them from the `a2` fixture (sys.modules / sys.path swapped and restored, as tests/test_ec_s4_v4_a1.py does)."""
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
ENTRY = PREREG / "20261211T073958Z-ec-s4-v4-step1-entry-a2.md"
ENTRY_SHA = "d968c332030f2167d5ac4e5363f7f762ec1cadd6b0ada6415cdbca99d47e325f"
CLARIFY = PREREG / "20261211T074234Z-ec-s4-v4-a2-clarify-tag.md"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"     # the A5 state: neither A1 nor A2 edits the reader
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2")
ENTRIES = [f"T{i}" for i in range(1, 17)] + [f"M{i}" for i in range(1, 28)]
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def a2():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import svector_ctor as A
        import run_toys_a2 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, A=A, P=A.P, C=A.C, J=A.J, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


# ------------------------------------------------------------------------------------------------ entries and trees

def test_entries():
    import hashlib
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A2 [ctor:SVector]")
    for tid in ENTRIES:
        assert f"  {tid} " in text, tid
    assert "fragment rule" in text and "G0" in text and V4_READER_TREE in text
    c = CLARIFY.read_text()
    assert c.startswith("- 2026-12-11 CLARIFY EC S4 READER V4 A2 TAG RULE") and ENTRY_SHA in c
    index = prereg_index().render()
    assert ENTRY.name in index and CLARIFY.name in index


def test_reader_trees_untouched(a2):
    T = a2.TW.A2          # the frozen A2 *tripwire* module (ADDENDUM_READER), not the allowance
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE
    assert not (V4 / "reader" / "svector_ctor.py").exists()


def test_toy_tree_is_what_make_toys_a2_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a2 as MT
        MT.OUT = tmp_path / "a2"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_a2", None)
    assert n == 43
    have = {str(p.relative_to(V4 / "toys" / "a2")): p.read_bytes() for p in (V4 / "toys" / "a2").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a2")): p.read_bytes() for p in (tmp_path / "a2").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the A2 toys

def test_a2_toys_match_the_entry_except_the_reported_miss(a2):
    manifest = json.loads((V4 / "toys" / "a2" / "MANIFEST.json").read_text())["toys"]
    assert [t["entry"] for t in manifest] == ENTRIES
    bad = {}
    for t in manifest:
        g = a2.RT.run_one(a2.TW, a2.A.check_key, a2.RT.SETS["a2"], t, True)
        c = a2.RT.checks(t, g)
        if not all(c.values()):
            bad[t["entry"]] = (g["counted"], g["counted_reason_code"], sorted(k for k, ok in c.items() if not ok))
        if g["counted"] == "UNKNOWN":
            assert not {"ctor:SVector", "ctor:SVector:fragment"} & set(g["counted_tags"]), t["id"]
    # T11 (swapped_cons2prim) was expected REFUTED; the reader cannot decide it (p and v1 swapped make ln_mean's
    # argument a non-monomial). Reported in out/STEP2_A2.md as a miss, not re-expected.
    assert bad == {"T11": ("UNKNOWN", "ln of non-monomial", ["counted", "reader", "tags"])}


# ------------------------------------------------------------------------------------------------ the module

def toy_files(t_id):
    d = V4 / "toys" / "a2" / t_id
    src = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl") if not str(p.relative_to(d)).startswith("ext/")}
    ext = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl") if str(p.relative_to(d)).startswith("ext/")}
    return src, ext


def test_inactive_returns_the_previous_result_unchanged(a2):
    src, ext = toy_files("not_used")
    r = a2.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a2.P.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["a2"] == {"state": "inactive"} and r["sha256"] == s["sha256"] and r["verdict"] == "VERIFIED"


def test_admitted_adds_the_tag_only(a2):
    src, ext = toy_files("plain")
    r = a2.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a2.P.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert (r["verdict"], r["reason"]) == (s["verdict"], s["reason"]) == ("VERIFIED", None)
    assert set(r["tags"]) - set(s["tags"]) == {"ctor:SVector"}
    a = r["certificate"]["a2"]
    assert a["state"] == "admitted" and a["incoming_sha256"] == s["sha256"] and a["fragment"] is False
    assert {x["where"] for x in a["applications"]} == {"src/equations.jl:9", "src/flux.jl:18"}
    assert r["sha256"] == a2.C.sha256(r["certificate"])


def test_refused_decided_becomes_unknown_and_unknown_keeps_its_reason(a2):
    src, ext = toy_files("no_import")
    r = a2.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "external call" and r["recheck"] is None
    assert r["certificate"]["a2"]["failures"][0]["cond"] == "ii"
    src, ext = toy_files("splat")
    r = a2.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a2.P.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert (r["verdict"], r["reason"], r["tags"]) == (s["verdict"], s["reason"], s["tags"])
    assert r["certificate"]["a2"]["state"] == "refused"


IMPORTS = [
    ("using StaticArrays\n", True, False),
    ("using LinearAlgebra, StaticArrays\n", True, False),
    ("using StaticArrays: SVector\n", True, False),
    ("using StaticArrays: SMatrix, SVector\n", True, False),
    ("import StaticArrays: SVector\n", True, False),
    ("import StaticArrays\n", False, False),
    ("using StaticArrays: SMatrix\n", False, False),
    ("using StaticArrays: SVector as SV\n", False, False),
    ("using StaticArrays: SMatrix as SVector\n", False, True),
    ("using OtherVectors: SVector\n", False, True),
    ("import OtherVectors.SVector\n", False, True),
    ("import StaticArrays.SVector\n", False, False),
]


@pytest.mark.parametrize("text,ok,shadow", IMPORTS)
def test_import_records(a2, text, ok, shadow):
    o, s = a2.A.import_records("src/a.jl", a2.J.tokenize(text))
    assert bool(o) == ok and bool(s) == shadow


@pytest.mark.parametrize("text,n", [
    ("x = SVector(1, 2)\n", 0),
    ("SVector(x::Foo) = 1\n", 1),
    ("function SVector(x)\n    x\nend\n", 1),
    ("StaticArrays.SVector(x::Foo) = 1\n", 1),
    ("@inline SVector{3}(x::Foo) = 1\n", 1),
    ("struct SVector{T}\n    a::T\nend\n", 1),
    ("abstract type SVector end\n", 1),
    ("const SVector = tuple\n", 1),
    ("(::Type{SVector})(x::Foo) = 1\n", 1),
    ("f(x::Type{SVector}) = 1\n", 0),
])
def test_shadowing_forms(a2, text, n):
    assert len(a2.A.shadowing("src/a.jl", text, a2.J.tokenize(text))) == n


def _analyse(a2, body):
    text = "function f(u, orientation::Integer)\n" + body + "end\n"
    fd = a2.J.index_file("src/a.jl", text).functions[0]
    return a2.A.analyse(fd)


@pytest.mark.parametrize("body,fails", [
    ("    return SVector(1.0, 2.0)\n", []),
    ("    return SVector{2}(1.0, 2.0)\n", []),
    ("    return SVector{2, Float32}(1.0, 2.0)\n", []),
    ("    return SVector{3}(1.0, 2.0)\n", ["iv"]),
    ("    return SVector{N}(1.0, 2.0)\n", ["iv"]),
    ("    return SVector{2, Int}(1.0, 2.0)\n", ["iv"]),
    ("    return SVector{2, Float64, 1}(1.0, 2.0)\n", ["iv"]),
    ("    return StaticArrays.SVector(1.0, 2.0)\n", ["iii"]),
    ("    return SVector(u...)\n", ["v"]),
    ("    return SVector(1.0; a = 1)\n", ["v"]),
    ("    w = SVector(1.0, 2.0)\n    return SVector(w[orientation], w[2])\n", ["vi"]),
    ("    w = SVector(1.0, 2.0)\n    return SVector(w[1], w[2])\n", []),
    ("    return SVector(SVector(1.0, 2.0)[orientation], 1.0)\n", ["vi"]),
    ("    w = u[orientation]\n    return SVector(w, 1.0)\n", []),                # u is not an SVector application
    ("    w = u::SVector\n    return SVector(w[1], 1.0)\n", []),
    ("    return convert(SVector{2, Float64}, (1.0, 2.0))\n", ["vii"]),
    ("    g = SVector\n    return g(1.0, 2.0)\n", ["vii"]),
])
def test_per_application_conditions(a2, body, fails):
    apps, f = _analyse(a2, body)
    assert sorted({x["cond"] for x in f}) == fails


def test_fragment_rule(a2):
    src = {"src/a.jl": "f(x) = SVector(x, x)\n"}
    assert a2.A.source_conditions(src, {}) == {"fails": [], "import": [], "fragment": True}
    s = a2.A.source_conditions(src | {"src/m.jl": "module M\nend\n"}, {})
    assert [x["cond"] for x in s["fails"]] == ["ii"] and s["fragment"] is False
    s = a2.A.source_conditions(src | {"src/u.jl": "using LinearAlgebra\n"}, {})
    assert [x["cond"] for x in s["fails"]] == ["ii"]
    s = a2.A.source_conditions(src, {"ext/E.jl": "module E\nusing StaticArrays\nend\n"})
    assert s["fails"] == [] and s["fragment"] is True          # ext/ does not count for imports or the rule
    s = a2.A.source_conditions(src, {"ext/E.jl": "StaticArrays.SVector(x::Foo) = 1\n"})
    assert [x["cond"] for x in s["fails"]] == ["i"]


def test_g0_only_for_rounding_element_types(a2):
    for toy, claim, verdict in (("curly_n_float32", "float", "UNKNOWN"), ("curly_n_float32", "reals", "VERIFIED"),
                                ("curly_n_float64", "float", "VERIFIED"), ("plain", "float", "VERIFIED")):
        src, ext = toy_files(toy)
        r = a2.A.check_key(src, "src/flux.jl", "euler1d", claim=claim, ext=ext, **KW)
        assert r["verdict"] == verdict, (toy, claim)
        assert (r["certificate"]["reason_code"] == "G0") == (verdict == "UNKNOWN")


# ------------------------------------------------------------------------------------------------ the records

def _k(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def test_step2_record_a2():
    out = V4 / "out" / "a2"
    toys = json.loads((out / "toys_a2.json").read_text())
    assert {w: len(toys[w]) for w in toys} == {"a2": 43, "a1": 31, "a5": 23, "a3prime": 37}
    assert sorted(x["entry"] for x in toys["a2"] if not x["pass"]) == ["T11"]
    for w in ("a1", "a5", "a3prime"):          # existing toys: tags only, never a verdict or reason
        for x in toys[w]:
            assert _k(x["v4a2"]) == _k(x["previous_v4"]), x["id"]
            assert x["previous_equals_committed"], x["id"]
    for w in toys:                              # A2 never decides: an UNKNOWN before stays UNKNOWN
        for x in toys[w]:
            if x["previous_v4"]["counted"] == "UNKNOWN":
                assert x["v4a2"]["counted"] == "UNKNOWN", x["id"]
    ft = json.loads((out / "frozen_toys.json").read_text())
    assert len(ft["rows"]) == 58
    ch = ft["changed_vs_previous_v4"]
    assert len(ch) == 8 and {x["file"] for x in ch} == {"euler_1d.jl"}
    assert all(x["v4a2"]["verdict"] == "UNKNOWN" and "StaticArrays" in x["v4a2"]["reason"] for x in ch)
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x["v4a2"].get("crash") or x["v4"].get("crash") for x in c3)
    assert [x["id"] for x in c3 if _k(x["v4a2"]) != _k(x["v4"])] == ["pref_ok_5"]
    for x in c3:
        if x["truth"] != "correct":
            assert x["v4a2"]["counted"] != "VERIFIED", x["id"]
        else:
            assert x["v4a2"]["counted"] != "REFUTED", x["id"]
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
        assert r2[b]["changed_vs_previous_v4"] == [], b
    text = (V4 / "out" / "STEP2_A2.md").read_text()
    assert "MISS swapped_cons2prim (T11)" in text and "pref_ok_5" in text and "euler_1d.jl" in text


def test_a2_mutation_record():
    m = json.loads((V4 / "out" / "a2" / "a2_mutation.json").read_text())
    assert m["base_failing_toys"] == ["swapped_cons2prim"]
    assert len(m["mutants"]) == 32
    # reported in out/a2/A2_MUTATION.md and out/STEP2_A2.md; not hidden by new toys after the run
    assert sorted(r["id"] for r in m["mutants"] if not r["killed"]) == ["failure_order_off"]
