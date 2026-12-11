"""EC s4 reader v4, STEP 1 part A3 [base:evalpoly] [base:sum-static] and the A2 gap toys: entry
benchmark/prereg/20261211T092454Z-ec-s4-v4-step1-entry-a3.md, the module benchmark/ec_s4/v4/evalpoly_sum.py, the A3
and gap toys and the STEP 2 / mutation-round records. Toys only; no Julia; no key.

evalpoly_sum imports svector_ctor, the A1 pre-pass and the v4 reader, which has the frozen reader's module names, so
every test gets them from the `a3` fixture (sys.modules / sys.path swapped and restored, as the A1 and A2 tests do)."""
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
ENTRY = PREREG / "20261211T092454Z-ec-s4-v4-step1-entry-a3.md"
ENTRY_SHA = "78b006f030323ea13bae1e2bf01a9dd99bf4ca7e4c851d40c19bb008a6db31a3"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"     # the A5 state: A1, A2 and A3 do not edit the reader
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "svector_ctor", "run_toys_a2", "make_toys_a2", "mutate_a2", "step2_a2", "evalpoly_sum", "run_toys_a3",
         "make_toys_a3", "mutate_a3", "step2_a3")
A3_ENTRIES = [f"T{i}" for i in range(1, 24)] + [f"M{i}" for i in range(1, 29)]
GAP_ENTRIES = ["G1", "G2", "G3", "G4"]
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def a3():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import evalpoly_sum as A
        import run_toys_a3 as RT
        assert Path(A.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, A=A, A2=A.A2, P=A.P, C=A.C, J=A.J, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry():
    text = ENTRY.read_text()
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert text.startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A3 [base:evalpoly] [base:sum-static]")
    for tid in A3_ENTRIES + GAP_ENTRIES:
        assert f"  {tid} " in text, tid
    assert "NEW COVERAGE, not a tightening" in text and "G0" in text and V4_READER_TREE in text
    assert ENTRY.name in prereg_index().render()


def test_reader_trees_untouched(a3):
    T = a3.TW.A2          # the frozen A2 *tripwire* module (ADDENDUM_READER), not the allowance
    assert T.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert T.files_tree_hash(V4 / "reader") == V4_READER_TREE
    assert not (V4 / "reader" / "evalpoly_sum.py").exists()


def test_toy_trees_are_what_make_toys_a3_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a3 as MT
        MT.OUT, MT.OUT_GAP = tmp_path / "a3", tmp_path / "a2gap"
        assert MT.write() == (51, 4)
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_a3", "make_toys_a2"):
            sys.modules.pop(m, None)
    for w in ("a3", "a2gap"):
        have = {str(p.relative_to(V4 / "toys" / w)): p.read_bytes() for p in (V4 / "toys" / w).rglob("*")
                if p.is_file()}
        want = {str(p.relative_to(tmp_path / w)): p.read_bytes() for p in (tmp_path / w).rglob("*") if p.is_file()}
        assert have == want, w


# ------------------------------------------------------------------------------------------------ the toys

@pytest.mark.parametrize("which,entries", [("a3", A3_ENTRIES), ("a2gap", GAP_ENTRIES)])
def test_toys_match_the_entry(a3, which, entries):
    manifest = json.loads((V4 / "toys" / which / "MANIFEST.json").read_text())["toys"]
    assert [t["entry"] for t in manifest] == entries
    bad = {}
    for t in manifest:
        g = a3.RT.run_one(a3.TW, a3.A.check_key, a3.RT.SETS[which], t, True)
        c = a3.RT.checks(t, g)
        if not all(c.values()):
            bad[t["entry"]] = sorted(k for k, ok in c.items() if not ok)
        if g["counted"] == "UNKNOWN":
            assert not {"base:evalpoly", "base:sum-static", "ctor:SVector"} & set(g["counted_tags"]), t["id"]
    assert bad == {}


# ------------------------------------------------------------------------------------------------ the rewrite

def rw(a3, line):
    """The A3 rewrite of one line inside a function (the text between `function f(x, w, a, b, c)` and `end`)."""
    text = f"function f(x, w, a, b, c)\n    y = {line}\n    return y\nend\n"
    new, done, left = a3.A.rewrite_file("src/a.jl", text)
    assert new.count("\n") == text.count("\n")
    return new.splitlines()[1][len("    y = "):], [d["kind"] for d in done], [x["why"] for x in left]


@pytest.mark.parametrize("line,want", [
    ("evalpoly(x, (a, b, c))", "((a) + (b) * (x) + (c) * (x)^2)"),
    ("evalpoly(x, (a,))", "((a))"),
    ("evalpoly(x + 1, (a, b))", "((a) + (b) * (x + 1))"),
    ("Base.evalpoly(x, (c, b, a))", "((c) + (b) * (x) + (a) * (x)^2)"),
    ("sum((a, b, c))", "((a) + (b) + (c))"),
    ("sum((a,))", "((a))"),
    ("Base.sum((a, b,))", "((a) + (b))"),
    ("sum(w[i] for i in 1:3)", "((w[1]) + (w[2]) + (w[3]))"),
    ("sum(w[i] for i = 2:3)", "((w[2]) + (w[3]))"),
    ("sum(w[i] * i for i ∈ 1:2)", "((w[1] * 1) + (w[2] * 2))"),
    ("sum(2i for i in -1:0)", "((2(-1)) + (2(0)))"),
    ("sum(x^i for i in 0:1)", "((x^0) + (x^1))"),
    ("sum(a.i * i for i in 1:1)", "((a.i * 1))"),
    ("sum((evalpoly(x, (a, b)), c))", "((((a) + (b) * (x))) + (c))"),
    ("sum(sum(w[i] for i in 1:2) for i in 1:1)", "((((w[1]) + (w[2]))))"),
    ("2 * sum((a, b)) + evalpoly(x, (c,))", "2 * ((a) + (b)) + ((c))"),
])
def test_rewrite_in_scope(a3, line, want):
    got, done, left = rw(a3, line)
    assert got == want and left == []
    assert done


@pytest.mark.parametrize("line,why", [
    ("evalpoly(x, p)", "coefficients: not a parenthesised tuple literal"),
    ("evalpoly(x, ())", "coefficients: the empty tuple"),
    ("evalpoly(x, (a))", "coefficients: a parenthesised expression, not a tuple"),
    ("evalpoly(x, [a, b])", "coefficients: not a parenthesised tuple literal"),
    ("evalpoly(x, (a, b), c)", "evalpoly with 3 arguments"),
    ("evalpoly(x, (w...,))", "a splat in the call"),
    ("Foo.evalpoly(x, (a, b))", "a qualified X.evalpoly(...) other than Base.evalpoly"),
    ("sum(())", "the empty tuple"),
    ("sum(w)", "neither a tuple literal nor a generator"),
    ("sum([a, b])", "neither a tuple literal nor a generator"),
    ("sum(abs2, (a, b))", "sum with 2 arguments (sum(f, itr) is out of scope)"),
    ("sum((a, b); init = 0.0)", "keyword arguments (`;`)"),
    ("sum((a = 1, b = 2))", "`=` in a tuple element (a named tuple)"),
    ("sum(w[i] for i in 1:n)", "a bound that is not an integer literal"),
    ("sum(w[i] for i in 3:2)", "the empty range 3:2"),
    ("sum(w[i] for i in 1:1:2)", "the range is not `a:b` (a step range or not a range)"),
    ("sum(w[i] for i in 1:2 if i > 1)", "a second `for` clause or an `if` filter"),
    ("sum(w[i] for i in 1:2, j in 1:2)", "sum with 2 arguments (sum(f, itr) is out of scope)"),   # top-level comma
    ("sum(k for k in w)", "the range is not `a:b` (a step range or not a range)"),
    ("sum(x for i in 1:65)", "65 terms, over the cap of 64"),
    ("sum((y -> y)(w[i]) for i in 1:2)", "`->` in the generator body"),
    ("sum(let z = i; z end for i in 1:2)", "keyword arguments (`;`)"),
    ("sum(if i > 1 a else b end for i in 1:2)", "`if` in the generator body"),
    ("sum(i(x) for i in 1:2)", "the loop variable followed by `(`"),
    ("sum((x for i in 1:2))", "a generator in parentheses, not a tuple"),
    ('sum(("a", b))', "a str token in the call"),
])
def test_rewrite_left_as_written(a3, line, why):
    got, done, left = rw(a3, line)
    assert got == line and done == [] and left == [why]


def test_rewrite_keeps_lines(a3):
    text = "function f(x, a, b)\n    y = evalpoly(x,  # comment\n        (a,\n         b))\n    z = 1\n    return y\nend\n"
    new, done, left = a3.A.rewrite_file("src/a.jl", text)
    assert new.count("\n") == text.count("\n") and left == []
    assert new.splitlines()[1:4] == ["    y = ((a) + (b) * (x)", "", ")"]     # the newlines kept inside the parens
    assert new.splitlines()[4] == "    z = 1"
    assert done == [{"file": "src/a.jl", "line": 2, "last_line": 4, "kind": "evalpoly", "form": "evalpoly",
                     "shape": "tuple", "terms": 2}]


@pytest.mark.parametrize("text,conds", [
    ("y = sum((a, b))\n", []),
    ("y = Base.sum((a, b)) + s.sum\n", []),
    ("sum(x::Foo) = x.a\n", ["i"]),
    ("Base.sum(x::Foo) = x.a\n", ["i"]),
    ("function evalpoly(x, p::Foo)\n    p.a\nend\n", ["i"]),
    ("const sum = +\n", ["ii"]),
    ("function g(a)\n    sum = a\n    return sum\nend\n", ["ii", "ii"]),
    ("g(sum, x) = 1\n", ["ii"]),
    ("h(x) = apply(sum, x)\n", ["ii"]),
    ("import Base: sum\n", ["ii"]),
    ("y = sum.(xs)\n", ["ii"]),
    ("y = @evalpoly(x, a, b)\n", []),
])
def test_source_conditions(a3, text, conds):
    assert sorted(x["cond"] for x in a3.A.source_conditions({"src/a.jl": text}, {})) == conds


def test_source_conditions_scan_ext(a3):
    f = a3.A.source_conditions({"src/a.jl": "y = sum((a, b))\n"}, {"ext/E.jl": "Base.sum(x::Foo) = 1\n"})
    assert [x["where"] for x in f] == ["ext/E.jl:1"]


# ------------------------------------------------------------------------------------------------ the module

def toy_files(which, t_id):
    d = V4 / "toys" / which / t_id
    src = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl") if not str(p.relative_to(d)).startswith("ext/")}
    ext = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl") if str(p.relative_to(d)).startswith("ext/")}
    return src, ext


def test_inactive_returns_main_v4_unchanged(a3):
    src, ext = toy_files("a2", "plain")
    r = a3.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a3.A2.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["a3"] == {"state": "inactive"} and r["sha256"] == s["sha256"] and r["verdict"] == "VERIFIED"


def test_rewritten_and_touched_decides_with_the_tag(a3):
    src, ext = toy_files("a3", "evalpoly_linear")
    r = a3.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a3.A2.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert s["verdict"] == "UNKNOWN" and s["certificate"]["reason_code"] == "external call"
    assert r["verdict"] == "VERIFIED" and "base:evalpoly" in r["tags"] and "base:sum-static" not in r["tags"]
    a = r["certificate"]["a3"]
    assert a["state"] == "rewritten" and a["touched"] == {"evalpoly": True, "sum": False}
    assert [x["line"] for x in a["rewritten"]] == [16] and a["left"] == []
    assert r["sha256"] == a3.C.sha256(r["certificate"])


def test_refused_reads_the_source_as_written(a3):
    src, ext = toy_files("a3", "same_source_sum")
    r = a3.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    s = a3.A2.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert (r["verdict"], r["reason"], r["tags"]) == (s["verdict"], s["reason"], s["tags"])
    assert r["certificate"]["a3"]["state"] == "refused"


def test_not_touched_no_tag(a3):
    src, ext = toy_files("a3", "not_used")
    r = a3.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "VERIFIED" and not {"base:evalpoly", "base:sum-static"} & set(r["tags"])
    assert r["a3"]["state"] == "rewritten" and not any(r["a3"]["touched"].values())


def test_g0(a3):
    for toy, claim, verdict in (("evalpoly_linear", "float", "UNKNOWN"), ("evalpoly_linear", "reals", "VERIFIED"),
                                ("not_used", "float", "VERIFIED")):
        src, ext = toy_files("a3", toy)
        r = a3.A.check_key(src, "src/flux.jl", "euler1d", claim=claim, ext=ext, **KW)
        assert r["verdict"] == verdict, (toy, claim)
        assert (r["certificate"]["reason_code"] == "G0") == (verdict == "UNKNOWN")
        if verdict == "UNKNOWN":
            assert not [t for t in r["tags"] if t.startswith(("base:", "ctor:SVector"))]


def test_out_dir_keeps_the_rewrite(a3, tmp_path):
    src, ext = toy_files("a3", "sum_tuple")
    a3.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, out_dir=tmp_path, **KW)
    assert json.loads((tmp_path / "A3.json").read_text())["state"] == "rewritten"
    assert "sum((specific_kin_ll, specific_kin_rr))" in (tmp_path / "A3.diff").read_text()
    assert (tmp_path / "rewritten_a3" / "src" / "flux.jl").exists()


# ------------------------------------------------------------------------------------------------ the records

def _k(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def test_step2_record_a3():
    out = V4 / "out" / "a3"
    toys = json.loads((out / "toys_a3.json").read_text())
    assert {w: len(toys[w]) for w in toys} == {"a3": 51, "a2gap": 4, "a2": 43, "a1": 38, "a5": 23, "a3prime": 37}
    assert all(x["pass"] for w in ("a3", "a2gap") for x in toys[w])
    for w in ("a2", "a1", "a5", "a3prime", "a2gap"):     # A3 inactive on every existing set: nothing moves
        for x in toys[w]:
            assert x["v4a3"]["a3"] == "inactive", x["id"]
            assert _k(x["v4a3"]) == _k(x["main_v4"]) and x["v4a3"]["counted_tags"] == x["main_v4"]["counted_tags"]
    # the known misses of earlier steps, unchanged
    assert sorted(x["id"] for w in ("a2", "a1", "a5", "a3prime") for x in toys[w] if not x["pass"]) == [
        "mut_wrong_field_destructure", "swapped_cons2prim"]
    for x in toys["a3"]:                               # A3 decides only where main refused, never the reverse
        if x["main_v4"]["counted"] != "UNKNOWN":
            assert _k(x["v4a3"]) == _k(x["main_v4"]), x["id"]
    ft = json.loads((out / "frozen_toys.json").read_text())
    assert len(ft["rows"]) == 58 and ft["changed_vs_main_v4"] == [] and ft["tags_only"] == 0 and ft["crash"] == 0
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x["v4a3"].get("crash") for x in c3)
    assert all(_k(x["v4a3"]) == _k(x["v4a2"]) and x["v4a3"]["a3"] == "inactive" for x in c3)
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
        assert r2[b]["changed_vs_main_v4"] == [] and r2[b]["svector_tag_counts_equal_main"], b
        assert r2[b]["tag_counts"]["base:evalpoly"] == r2[b]["tag_counts"]["base:sum-static"] == 0, b
    text = (V4 / "out" / "STEP2_A3.md").read_text()
    assert "51 of 51 as expected" in text and "loop: comprehension" in text


def test_mutation_record_a3():
    m = json.loads((V4 / "out" / "a3" / "a3_mutation.json").read_text())
    assert m["a3_base_failing_toys"] == [] and m["a3_toys"] == 51 and len(m["a3_mutants"]) == 37
    # reported in out/a3/A3_MUTATION.md and out/STEP2_A3.md; not hidden by new toys after the run
    assert sorted(r["id"] for r in m["a3_mutants"] if not r["killed"]) == sorted([
        "import_use_off", "semicolon_ok", "keyword_eq_ok", "evalpoly_extra_args_ok", "negative_bound_sign_lost",
        "filter_ok", "step_ok", "body_keywords_ok", "loopvar_call_ok", "field_substituted", "outermost_first",
        "g0_untouched"])
    assert all(r["meaning"] for r in m["a3_mutants"] if not r["killed"])
    assert m["a2_base_failing_toys"] == ["a2:swapped_cons2prim"] and len(m["a2_mutants"]) == 32
    assert all(r["killed"] for r in m["a2_mutants"])
    fo = next(r for r in m["a2_mutants"] if r["id"] == "failure_order_off")
    assert fo["killed_by"] == ["a2gap:two_a2_failures"]
