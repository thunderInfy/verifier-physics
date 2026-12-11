"""EC s4 reader v4, STEP 1 part A1 [macro:muladd]: entry benchmark/prereg/20261211T054301Z-ec-s4-v4-step1-entry-a1.md,
the pre-pass benchmark/ec_s4/v4/muladd_prepass.py, the A1 toys and the STEP 2 / mutation-round records. Toys only; no
Julia; no key.

The pre-pass imports the v4 reader, which has the frozen reader's module names, so every test gets it from the `a1`
fixture (sys.modules / sys.path swapped and restored, as tests/test_ec_s4_v4.py does)."""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
ENTRY = ROOT / "benchmark" / "prereg" / "20261211T054301Z-ec-s4-v4-step1-entry-a1.md"
ENTRY_R2 = ROOT / "benchmark" / "prereg" / "20261211T073233Z-ec-s4-v4-a1-round2-entry.md"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
V4_READER_TREE = "78c16a76ac4f0dfdb98f9e69ad3718a665a7e456"     # the A5 state: A1 does not edit the reader
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "make_toys_a1", "mutate_prepass")


@pytest.fixture(scope="module")
def a1():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import muladd_prepass as P
        import run_toys_v4 as RT
        assert Path(P.C.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, P=P, C=P.C, J=P.J, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


# ------------------------------------------------------------------------------------------------ entry and trees

def test_entry_first_line_and_toys():
    text = ENTRY.read_text()
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A1 [macro:muladd]")
    for tid in [f"T{i}" for i in range(1, 16)] + [f"M{i}" for i in range(1, 17)]:
        assert f"  {tid} " in text, tid
    assert "ANNOT_MACROS" in text and "G0" in text


def test_reader_trees_untouched(a1):
    A2 = a1.TW.A2
    assert A2.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert A2.files_tree_hash(V4 / "reader") == V4_READER_TREE
    assert not (V4 / "reader" / "muladd_prepass.py").exists()


def test_toy_tree_is_what_make_toys_a1_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a1 as MT
        MT.OUT = tmp_path / "a1"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_a1", None)
    assert n == 53                     # 38 of rounds 1-2 + 15 of round 3 (tests/test_ec_s4_v4_a1_r3.py)
    have = {str(p.relative_to(V4 / "toys" / "a1")): p.read_bytes() for p in (V4 / "toys" / "a1").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a1")): p.read_bytes() for p in (tmp_path / "a1").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the A1 toys

def test_a1_toys_match_the_entry(a1):
    manifest = json.loads((V4 / "toys" / "a1" / "MANIFEST.json").read_text())["toys"]
    assert [t["entry"] for t in manifest] == ([f"T{i}" for i in range(1, 16)] + [f"M{i}" for i in range(1, 17)]
                                              + ["T16", "T17", "T18", "M17", "M18", "M19", "M20"]
                                              + [f"T{i}" for i in range(19, 30)] + [f"M{i}" for i in range(21, 25)])
    bad = {}
    for t in manifest:
        g = a1.RT.run_one(a1.TW, a1.P, a1.RT.SETS["a1"], t)
        c = a1.RT.checks(t, g)
        if not all(c.values()):
            bad[t["entry"]] = sorted(k for k, ok in c.items() if not ok)
        if g["counted"] in ("VERIFIED", "REFUTED"):
            assert g["recheck_ok"], t["id"]
    assert bad == {}


# ------------------------------------------------------------------------------------------------ the pre-pass

SRC = '''# a comment with @muladd and muladd(a, b, c)
#= block #= nested =# comment =#
using MuladdMacro
s = "@muladd in a string"
@muladd begin
f(x, y) = muladd(x, y,
                 -(x + "a,b"[1] * 0))
g(x) = 2 * x
end # wrapper
'''


def test_offsets_align_with_comments_strings_and_bracket_newlines(a1):
    toks = a1.J.tokenize(SRC)
    off = a1.P.offsets(SRC, toks)
    for t, o in zip(toks, off):
        if t.kind not in ("eof", "hcat"):
            assert SRC.startswith(a1.P.source_text(t), o), (t, o)


def test_rewrite_keeps_lines_and_reads_as_written(a1):
    pp = a1.P.prepass({"src/a.jl": SRC})
    assert pp["state"] == "rewritten"
    new = pp["files"]["src/a.jl"]
    assert new.count("\n") == SRC.count("\n")
    lines = new.splitlines()
    assert lines[4].strip() == "" and lines[8].strip() == "# wrapper"
    assert lines[5] == "f(x, y) =       ((x) * ( y) + ("
    assert lines[6] == '                 -(x + "a,b"[1] * 0)))'
    assert lines[0] == SRC.splitlines()[0] and lines[3] == SRC.splitlines()[3]
    assert [s["form"] for s in pp["scopes"]] == ["block"] and pp["calls"] == [
        {"file": "src/a.jl", "line": 6, "last_line": 7}]


@pytest.mark.parametrize("text,state", [
    ("x = 1\n", "inactive"),
    ("# @muladd begin\nx = 1\n", "inactive"),
    ('x = "@muladd"\n', "inactive"),
    ("using MuladdMacro: @muladd\nx = 1\n", "inactive"),      # naming the macro applies nothing
    ("using MuladdMacro\nx = @muladd a * b + c\n", "rewritten"),
    ("using StaticArrays, MuladdMacro\nx = @muladd a * b + c\n", "rewritten"),
    ("import MuladdMacro: @muladd\nx = @muladd a * b + c\n", "rewritten"),
    ("import MuladdMacro\nx = @muladd a * b + c\n", "refused"),
    ("using MuladdMacro: muladd\nx = @muladd a * b + c\n", "refused"),
    ("x = @muladd a * b + c\n", "refused"),
    ("using MuladdMacro\nx = @muladd @fastmath a * b + c\n", "refused"),
    ("using MuladdMacro\nx = @muladd @inbounds a[1] * b + c\n", "rewritten"),
    ("using MuladdMacro\n@muladd module M\nend\n", "refused"),
    ("using MuladdMacro\nx = MuladdMacro.@muladd a * b + c\n", "refused"),
    ("using MuladdMacro\nmuladd(a, b, c) = 0\nx = @muladd a * b + c\n", "refused"),
    ("using MuladdMacro\nfunction Base.muladd(a::T, b::T, c::T) where T\n    a\nend\nx = @muladd a\n", "refused"),
    ("using MuladdMacro\nmacro muladd(e)\n    e\nend\nx = @muladd a\n", "refused"),
    ("using MuladdMacro\nx = @muladd muladd(a, b)\n", "refused"),
    ("using MuladdMacro\nx = @muladd muladd(a, b, c...)\n", "refused"),
    ("using MuladdMacro\nx = @muladd muladd(a, b, c,)\n", "refused"),
    ("using MuladdMacro\nx = @muladd muladd(a, muladd(b, c, d), e)\n", "rewritten"),
])
def test_prepass_states(a1, text, state):
    assert a1.P.prepass({"src/a.jl": text})["state"] == state


def test_ext_shadowing_refuses(a1):
    src = {"src/a.jl": "using MuladdMacro\nx = @muladd a * b + c\n"}
    assert a1.P.prepass(src)["state"] == "rewritten"
    pp = a1.P.prepass(src, {"ext/E.jl": "Base.muladd(a::Int8, b::Int8, c::Int8) = a\n"})
    assert pp["state"] == "refused" and pp["refused"][0]["cond"] == "i"


def test_nested_calls_rewritten_inside_out(a1):
    pp = a1.P.prepass({"src/a.jl": "using MuladdMacro\nx = @muladd muladd(a, muladd(b, c, -d), e)\n"})
    # "x = " + 7 blanks for @muladd + " " + 6 blanks for muladd, then the outer and inner rewrites
    want = "x =" + " " * 15 + "((a) * (" + " " * 7 + "((b) * ( c) + ( -d))) + ( e))"
    assert pp["files"]["src/a.jl"].splitlines()[1] == want


def toy_files(t_id):
    d = V4 / "toys" / "a1" / t_id
    return {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl") if not str(p.relative_to(d)).startswith(
        "ext/")}


def test_inactive_returns_the_reader_result_unchanged(a1):
    files = toy_files("explicit_outside_scope_no_macro")
    kw = dict(name="flux_toy", direction="orientation")
    r = a1.P.check_key(files, "src/flux.jl", "euler1d", **kw)
    s = a1.C.check_key(files, "src/flux.jl", "euler1d", **kw)
    assert r["a1"] == {"state": "inactive"}
    assert r["sha256"] == s["sha256"] and r["verdict"] == s["verdict"] == "VERIFIED"


def test_refused_keeps_verdict_and_reason_and_records_why(a1):
    files = toy_files("no_import")
    kw = dict(name="flux_toy", direction="orientation")
    r = a1.P.check_key(files, "src/flux.jl", "euler1d", **kw)
    s = a1.C.check_key(files, "src/flux.jl", "euler1d", **kw)
    assert (r["verdict"], r["reason"], r["tags"]) == (s["verdict"], s["reason"], s["tags"])
    assert r["certificate"]["a1"]["state"] == "refused" and r["certificate"]["a1"]["reader_sha256"] == s["sha256"]
    assert r["sha256"] == a1.C.sha256(r["certificate"])


def test_claim_must_be_named(a1):
    with pytest.raises(ValueError):
        a1.P.check_key(toy_files("file_wrapper"), "src/flux.jl", "euler1d", claim="rounding", name="flux_toy")


def test_output_written_next_to_the_run(a1, tmp_path):
    files = toy_files("explicit_in_scope")
    a1.P.check_key(files, "src/flux.jl", "euler1d", name="flux_toy", direction="orientation", out_dir=tmp_path)
    rec = json.loads((tmp_path / "A1.json").read_text())
    assert rec["state"] == "rewritten" and rec["changed"] == ["src/flux.jl"]
    diff = (tmp_path / "A1.diff").read_text()
    assert "-    f2 = muladd(f1, v1_avg, p_mean)" in diff and "+    f2 =       ((f1) * ( v1_avg) + ( p_mean))" in diff
    assert (tmp_path / "rewritten" / "src" / "flux.jl").read_text().count("\n") == files["src/flux.jl"].count("\n")


# ------------------------------------------------------------------------------------------------ the records

def test_step2_record_a1():
    out = V4 / "out"
    toys = json.loads((out / "toys.json").read_text())
    assert len(toys["a1"]) == 31 and all(x["pass"] for x in toys["a1"])
    assert len(toys["a3prime"]) == 37 and all(x["pass"] for x in toys["a3prime"])
    for w in ("a5", "a3prime"):        # nothing moved against the previous v4 state
        for x in toys[w]:
            p, g = x["previous_v4"], x["v4"]
            assert (p["counted"], p["counted_reason"], p["reader"], p["reader_reason"], sorted(p["counted_tags"])) \
                == (g["counted"], g["counted_reason"], g["reader"], g["reader_reason"], sorted(g["counted_tags"])), \
                x["id"]
    assert all(x["v4"]["a1"] == "inactive" for w in ("a5", "a3prime") for x in toys[w])
    for x in toys["a1"]:              # against the frozen reader only UNKNOWN -> decided, or G0 on M7
        f, g = x["frozen"], x["v4"]
        if (f["reader"], f["reader_reason"]) != (g["reader"], g["reader_reason"]):
            assert f["reader"] == "UNKNOWN" and (g["reader"] in ("VERIFIED", "REFUTED") or x["entry"] == "M7"), x["id"]
    ft = json.loads((out / "frozen_toys_a1.json").read_text())
    assert len(ft["rows"]) == 12 and ft["changed_vs_frozen"] == []
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x.get("crash") for x in c3) and {x["a1"] for x in c3} == {"inactive"}
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
        assert r2[b]["changed_vs_frozen"] == [], b
    rt = json.loads((out / "reader_tests.json").read_text())
    assert rt["failed"] == [] and rt["summary"].startswith("272 passed")
    assert "A1" in (out / "STEP2.md").read_text()


def test_prepass_mutation_record():
    m = json.loads((V4 / "out" / "prepass_mutation.json").read_text())
    assert m["baseline_failures"] == {}
    survivors = sorted(r["id"] for r in m["mutants"] if not r["killed"])
    assert len(m["mutants"]) == 27
    # reported in out/PREPASS_MUTATION.md and out/STEP2.md; not hidden by new toys after the run
    assert survivors == ["calls_everywhere", "scope_one_token", "splat_ok", "tag_key_only"]


# ------------------------------------------------------------------------------------------------ round 2

ROUND2 = {"T16": ("key_reached_scope_only", "tag_key_only"), "T17": ("expression_scope_extent", "scope_one_token"),
          "T18": ("explicit_outside_scope_with_macro", "calls_everywhere"), "M17": ("splat_third_arg", "splat_ok"),
          "M18": ("function_level_fastmath", None), "M19": ("simd_in_block", None), "M20": ("unknown_macro", None)}


def test_round2_entry_names_toys_survivors_and_rules():
    text = ENTRY_R2.read_text()
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 A1 ROUND 2 ENTRY")
    for eid, (tid, survivor) in ROUND2.items():
        assert f"  {eid} {tid} " in text, eid
        if survivor:
            assert f"Kills {survivor}" in text, survivor
    assert "CLOSED allow-list" in text and "batch E is sealed" in text and "Kill criterion" in text
    for name in ("@inline", "@inbounds", "@propagate_inbounds", "@noinline", "@boundscheck", "@fastmath", "@simd"):
        assert name in text, name
    # the round-1 entry is not edited by round 2 (the round-2 entry names its hash)
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() in text


def test_allowed_nested_is_the_closed_allow_list(a1):
    # widening ec_reader.ANNOT_MACROS must fail here, not silently widen A1 (round-2 entry, 3)
    assert a1.P.ALLOWED_NESTED == {"inline", "inbounds", "propagate_inbounds", "noinline", "boundscheck", "muladd"}


def test_round2_toys_expectations():
    manifest = {t["entry"]: t for t in json.loads((V4 / "toys" / "a1" / "MANIFEST.json").read_text())["toys"]}
    for eid, (tid, _) in ROUND2.items():
        t, e = manifest[eid], manifest[eid]["expected"]
        assert t["id"] == tid and e["frozen"] == "UNKNOWN", eid
        if eid.startswith("T"):
            assert e["counted"] == e["reader"] == "VERIFIED" and e["a1"] == "rewritten" and "macro:muladd" in e["tags"]
        else:
            assert e["counted"] == e["reader"] == "UNKNOWN" and e["a1"] == "refused"
            assert e["counted_reason_code"] == "arithmetic macro" and "macro:muladd" in e["tags_absent"]
    assert "fn:muladd" in manifest["T17"]["expected"]["tags_absent"]
    assert "fn:muladd" in manifest["T18"]["expected"]["tags"]


@pytest.mark.parametrize("tid,cond", [("splat_third_arg", "syntax"), ("function_level_fastmath", "iii"),
                                      ("simd_in_block", "iii"), ("unknown_macro", "iii")])
def test_round2_refusals_name_their_condition(a1, tid, cond):
    pp = a1.P.prepass(toy_files(tid))
    assert pp["state"] == "refused" and [x["cond"] for x in pp["refused"]] == [cond]


def test_prepass_mutation_round2_record():
    m = json.loads((V4 / "out" / "prepass_mutation_r2.json").read_text())
    r1 = json.loads((V4 / "out" / "prepass_mutation.json").read_text())
    assert m["baseline_failures"] == {}
    assert [r["id"] for r in m["mutants"]] == [r["id"] for r in r1["mutants"]]
    assert len(m["toys"]) == 38 and all(x["pass"] for x in m["toys"])
    by = {r["id"]: set(r["failing_toys"]) for r in m["mutants"]}
    for eid, (_, survivor) in ROUND2.items():
        if survivor:
            assert eid in by[survivor], (survivor, by[survivor])
    killed = sum(r["killed"] for r in m["mutants"])
    md = (V4 / "out" / "PREPASS_MUTATION_R2.md").read_text()
    assert f"{killed} of 27 killed." in md and "38 / 38 as expected" in md
