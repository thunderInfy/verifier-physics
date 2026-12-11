"""EC s4 reader v4, A1 round 3: the scope of `@muladd <annotation> function` and of multi-line expression-level
`@muladd` (entry benchmark/prereg/20261211T083105Z-ec-s4-v4-a1-round3-scope-entry.md), the pre-pass rules (a) and (b)
in benchmark/ec_s4/v4/muladd_prepass.py, the 15 round-3 toys and the round-3 records in benchmark/ec_s4/v4/out/r3 and
out/PREPASS_MUTATION_R3.md. Toys only; no Julia; no key."""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T083105Z-ec-s4-v4-a1-round3-scope-entry.md"
ENTRY_A1 = PREREG / "20261211T054301Z-ec-s4-v4-step1-entry-a1.md"
ENTRY_R2 = PREREG / "20261211T073233Z-ec-s4-v4-a1-round2-entry.md"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4", "muladd_prepass",
         "make_toys_a1", "mutate_prepass", "scope_probe_a1")

ROUND3 = {"T19": "inline_function_let_first", "T20": "inline_function_assign_first",
          "T21": "inline_function_nested_blocks", "T22": "inbounds_inline_function", "T23": "inline_one_line_method",
          "T24": "one_line_method_then_fastmath", "T25": "expression_open_call_paren",
          "T26": "expression_open_group_paren", "T27": "expression_trailing_operator",
          "T28": "expression_trailing_operator_comment_line", "T29": "expression_trailing_operator_blank_line",
          "M21": "inline_function_fastmath_late", "M22": "inline_function_float_claim",
          "M23": "unread_function_loop_then_fastmath", "M24": "trailing_operator_comment_line_fastmath"}
FAILED_BEFORE_FIX = {"T28", "T29", "M24"}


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
        yield SimpleNamespace(TW=TW, P=P, J=P.J, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def manifest():
    return {t["entry"]: t for t in json.loads((V4 / "toys" / "a1" / "MANIFEST.json").read_text())["toys"]}


# ------------------------------------------------------------------------------------------------ the entry

def test_entry_names_toys_rules_and_earlier_entries():
    text = ENTRY.read_text()
    assert text.splitlines()[0].startswith("- 2026-12-11 STEP EC S4 READER V4 A1 ROUND 3 ENTRY")
    for eid, tid in ROUND3.items():
        assert f"  {eid} {tid}" in text, eid
    assert "T19 inline_function_let_first (DECISIVE)" in text
    assert "scope rule pending" in text and "batch E is sealed" in text and "Kill criterion" in text
    for name in ("T3 function_level", "T16 key_reached_scope_only", "r3_guard_off", "r3_continuation_off"):
        assert name in text, name
    # the earlier entries are not edited (this entry names their hashes)
    for e in (ENTRY_A1, ENTRY_R2):
        assert hashlib.sha256(e.read_bytes()).hexdigest() in text
    probe = V4 / "out" / "SCOPE_PROBE_R3.md"
    assert hashlib.sha256(probe.read_bytes()).hexdigest() in text


# ------------------------------------------------------------------------------------------------ rules (a), (b)

U = "using MuladdMacro\n"


def scopes(a1, body):
    pp = a1.P.prepass({"src/x.jl": U + body})
    return pp["state"], [(s["line"], s["last_line"], s["form"]) for s in pp["scopes"]]


@pytest.mark.parametrize("body,want", [
    # annotation-prefixed functions: scope to the matching end, whatever the first statement
    ("@muladd @inline function f(a)\n    t = let s = a; s end\n    y = a * a + a\n    return y\nend\nz = 1\n",
     [(2, 6, "function")]),
    ("@muladd @inline function f(a)\n    if a < 0 a = -a end\n    return a * a + a\nend\nz = 1\n", [(2, 5, "function")]),
    ("@muladd @inbounds @inline function f(a)\n    begin\n        for i in 1:2\n            if i > 1\n"
     "                a += 1\n            end\n        end\n    end\n    return a\nend\nz = 1\n", [(2, 11, "function")]),
    ("@muladd @inline function f(a) a * a + a end; z = 1\n", [(2, 2, "function")]),
    ("@muladd @inline f(a) = a * a + a\nz = 1\n", [(2, 2, "expression")]),
    # multi-line expressions
    ("y = @muladd a * b +\n    c * d\nz = 1\n", [(2, 3, "expression")]),
    ("y = @muladd a * b +\n    # comment\n    c * d\nz = 1\n", [(2, 4, "expression")]),
    ("y = @muladd a * b +\n\n    c * d\nz = 1\n", [(2, 4, "expression")]),
    ("y = @muladd a * b +\n\n    # c\n\n    c * d -\n    # c\n    e\nz = 1\n", [(2, 8, "expression")]),
    ("y = @muladd (a * b +\n\n    c * d)\nz = 1\n", [(2, 4, "expression")]),
    ("y = @muladd a * b\n\n    + c * d\n", [(2, 2, "expression")]),      # a leading operator starts a new statement
    ("y = @muladd a'\n\nz = 1\n", [(2, 2, "expression")]),               # an adjoint does not continue
    ("y = @muladd a * b +\n\n", [(2, 2, "expression")]),                 # nothing after: ends at the file's end
])
def test_scope_rules(a1, body, want):
    assert scopes(a1, body) == ("rewritten", want)


def test_continuation_puts_later_macro_and_call_in_scope(a1):
    pp = a1.P.prepass({"src/x.jl": U + "y = @muladd a * b +\n    # c\n    @fastmath(c * d)\n"})
    assert pp["state"] == "refused" and [x["cond"] for x in pp["refused"]] == ["iii"]
    pp = a1.P.prepass({"src/x.jl": U + "y = @muladd a * b +\n\n    muladd(c, d, e)\n"})
    assert pp["state"] == "rewritten" and len(pp["calls"]) == 1
    assert pp["files"]["src/x.jl"].splitlines()[3] == "          ((c) * ( d) + ( e))"


def test_guard_refuses_a_cut_function_scope(a1):
    toks = a1.J.tokenize("@muladd @inline function f(a)\n    t = 1\n    return a\nend\n")
    k = 1
    end = a1.J.match_end(toks, 2)
    assert a1.P.annotated_function_cut(toks, k, a1.J.stmt_end(toks, k)) is None
    assert a1.J.stmt_end(toks, k) == end                 # the invariant of entry item 2
    assert a1.P.annotated_function_cut(toks, k, end - 1) is not None
    assert a1.P.annotated_function_cut(toks, k, 8) is not None   # cut at the first statement
    # not an annotation-prefixed function: no check
    toks = a1.J.tokenize("@muladd @inline f(a) = a\n")
    assert a1.P.annotated_function_cut(toks, 1, 3) is None


# ------------------------------------------------------------------------------------------------ the toys

def test_round3_toys_expectations():
    m = manifest()
    for eid, tid in ROUND3.items():
        t, e = m[eid], m[eid]["expected"]
        assert t["id"] == tid, eid
        if eid.startswith("T"):
            assert e["counted"] == e["reader"] == "VERIFIED" and e["a1"] == "rewritten", eid
            assert {"macro:muladd", "helper:math"} <= set(e["tags"]) and e["frozen"] == "UNKNOWN", eid
    for eid in ("T19", "T20", "T21", "T22", "T25", "T26", "T27", "T28", "T29"):
        assert "fn:muladd" in m[eid]["expected"]["tags_absent"], eid
    assert m["M21"]["expected"]["a1"] == m["M24"]["expected"]["a1"] == "refused"
    assert m["M22"]["key"]["claim"] == "float" and m["M22"]["expected"]["counted_reason_code"] == "G0"
    e = m["M23"]["expected"]
    assert (e["counted"], e["a1"], e["frozen"]) == ("VERIFIED", "refused", "VERIFIED")
    assert "macro:muladd" in e["tags_absent"]


@pytest.mark.parametrize("tid,cond", [("inline_function_fastmath_late", "iii"),
                                      ("unread_function_loop_then_fastmath", "iii"),
                                      ("trailing_operator_comment_line_fastmath", "iii")])
def test_round3_refusals_name_their_condition(a1, tid, cond):
    d = V4 / "toys" / "a1" / tid
    files = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl")}
    pp = a1.P.prepass(files)
    assert pp["state"] == "refused" and [x["cond"] for x in pp["refused"]] == [cond]


def test_decisive_toy_scope_is_the_whole_function(a1):
    d = V4 / "toys" / "a1" / "inline_function_let_first"
    files = {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl")}
    pp = a1.P.prepass(files)
    text = files["src/flux.jl"]
    last = len(text.splitlines())
    assert [(s["line"], s["last_line"], s["form"]) for s in pp["scopes"]] == [(1, last, "function")]
    assert [c["line"] for c in pp["calls"]] == [i + 1 for i, x in enumerate(text.splitlines()) if "muladd(" in x]


# ------------------------------------------------------------------------------------------------ the records

def test_prefix_record_shows_the_bug_before_the_fix():
    toys = json.loads((V4 / "out" / "r3" / "prefix" / "toys.json").read_text())
    failing = {x["entry"] for x in toys["a1"] if not x["pass"]}
    assert len(toys["a1"]) == 53 and failing == FAILED_BEFORE_FIX


def test_round3_regression_record():
    out = V4 / "out" / "r3"
    toys = json.loads((out / "toys.json").read_text())
    assert len(toys["a1"]) == 53 and all(x["pass"] for x in toys["a1"])
    assert len(toys["a3prime"]) == 37 and all(x["pass"] for x in toys["a3prime"])
    for w in ("a5", "a3prime"):          # nothing moved against the round-2 v4 state
        for x in toys[w]:
            p, g = x["previous_v4"], x["v4"]
            assert (p["counted"], p["counted_reason"], p["reader"], p["reader_reason"], sorted(p["counted_tags"])) \
                == (g["counted"], g["counted_reason"], g["reader"], g["reader_reason"], sorted(g["counted_tags"]))
    prev = {x["id"]: x["v4"] for x in json.loads((V4 / "out" / "toys.json").read_text())["a1"]}
    for x in toys["a1"]:                 # the 31 A1 toys of the round-1 record: no verdict, reason or tag moved
        if x["id"] in prev:
            p, g = prev[x["id"]], x["v4"]
            assert (p["counted"], p["counted_reason"], sorted(p["counted_tags"]), p["a1"]) == \
                (g["counted"], g["counted_reason"], sorted(g["counted_tags"]), g["a1"]), x["id"]
    ft = json.loads((out / "frozen_toys_a1.json").read_text())
    assert len(ft["rows"]) == 12 and ft["changed_vs_frozen"] == []
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x.get("crash") for x in c3) and {x["a1"] for x in c3} == {"inactive"}
    old_c3 = {x["id"]: x for x in json.loads((V4 / "out" / "c3.json").read_text())}
    assert all(x == old_c3[x["id"]] for x in c3)
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
        assert r2[b]["changed_vs_frozen"] == [], b
    rt = json.loads((out / "reader_tests.json").read_text())
    assert rt["failed"] == [] and rt["summary"].startswith("272 passed")
    # the round-1/2 records are kept as they were
    assert len(json.loads((V4 / "out" / "toys.json").read_text())["a1"]) == 31


def test_prepass_mutation_round3_record():
    m = json.loads((V4 / "out" / "prepass_mutation_r3.json").read_text())
    r2 = json.loads((V4 / "out" / "prepass_mutation_r2.json").read_text())
    assert m["baseline_failures"] == {}
    ids = [r["id"] for r in m["mutants"]]
    assert ids[:27] == [r["id"] for r in r2["mutants"]]
    assert ids[27:] == ["r3_scope_first_line", "r3_scope_first_end", "r3_continuation_off", "r3_guard_off"]
    assert len(m["toys"]) == 53 and all(x["pass"] for x in m["toys"])
    by = {r["id"]: set(r["failing_toys"]) for r in m["mutants"]}
    assert all(by[i] for i in ids[:30]), [i for i in ids[:30] if not by[i]]
    assert "T19" in by["r3_scope_first_line"] and "T19" in by["r3_scope_first_end"]
    assert FAILED_BEFORE_FIX <= by["r3_continuation_off"]
    assert by["r3_guard_off"] == set()   # predicted survivor (entry, 9), reported in the record
    md = (V4 / "out" / "PREPASS_MUTATION_R3.md").read_text()
    assert "30 of 31 killed." in md and "53 / 53 as expected" in md and "r3_guard_off" in md
