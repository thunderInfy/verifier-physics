"""EC s4 reader v4, STEP 1 part A5 (NamedTuple parser fix): entry benchmark/prereg/20261211T030746Z-ec-s4-v4-step1-
entry-a5.md, the v4 reader in benchmark/ec_s4/v4/reader, the A5 toys and the STEP 2 record. Toys only; no Julia; no key.

The v4 reader has the frozen reader's module names, so every test gets it from the `v4` fixture, which loads it with
sys.modules / sys.path swapped and restores both afterwards (as test_ec_s4_a3prime.py does for the A3' draft)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
EC = ROOT / "benchmark" / "ec_s4"
V4 = EC / "v4"
ENTRY = ROOT / "benchmark" / "prereg" / "20261211T030746Z-ec-s4-v4-step1-entry-a5.md"
FROZEN_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "run_toys", "run_toys_v4")


@pytest.fixture(scope="module")
def v4():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import tripwire_v4 as TW
        import ec_check as C
        import ec_jl as J
        import ec_reader as R
        import run_toys_v4 as RT
        assert Path(R.__file__).resolve().parent == V4 / "reader"
        yield SimpleNamespace(TW=TW, C=C, J=J, R=R, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def run(v, t):
    return v.RT.run_one(v.TW, v.C, v.RT.SETS["a5"], t)


# ------------------------------------------------------------------------------------------------ the entry, the trees

def test_entry_comes_first_and_says_what_was_decided():
    text = ENTRY.read_text()
    first = text.splitlines()[0]
    assert first.startswith("- 2026-12-11 STEP EC S4 READER V4 STEP 1 ENTRY, PART A5")
    lines = text.splitlines()
    assert lines[1].startswith("  1. CORRECTION to B") and "0.25 is set by judgment" in lines[1]
    assert lines[2].startswith("  2. O1 RESOLVED") and "MuladdMacro" in lines[2]
    assert lines[3].startswith("  3. O4 RESOLVED") and "256 bits" in lines[3]
    assert lines[4].startswith("  4. A5")
    for tid in [f"T{i}" for i in range(1, 10)] + [f"M{i}" for i in range(1, 15)]:
        assert f"  {tid} " in text, tid


def test_frozen_reader_untouched_and_v4_is_a_separate_tree(v4):
    A2 = v4.TW.A2
    assert A2.files_tree_hash(EC / "reader") == FROZEN_TREE
    assert A2.files_tree_hash(EC / "a3prime" / "reader") == FROZEN_TREE
    assert A2.files_tree_hash(V4 / "reader") != FROZEN_TREE
    # only the parser and the reader changed; every other module is the frozen file byte for byte
    for f in ("ec_check.py", "ec_interval.py", "ec_m4.py", "ec_pm.py", "ec_poly.py", "ec_recheck.py",
              "READER_RULES.md"):
        assert (V4 / "reader" / f).read_bytes() == (EC / "reader" / f).read_bytes(), f
    assert Path(A2.J.__file__).resolve().parent == EC / "reader"       # the A2 scan stays the frozen one


def test_toy_tree_is_what_make_toys_a5_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_a5 as MT
        MT.OUT = tmp_path / "a5"
        n = MT.write()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("make_toys_a5", None)
    assert n == 23
    have = {str(p.relative_to(V4 / "toys" / "a5")): p.read_bytes() for p in (V4 / "toys" / "a5").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a5")): p.read_bytes() for p in (tmp_path / "a5").rglob("*") if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------------------ the A5 toys

def test_a5_toys_match_the_entry(v4):
    manifest = json.loads((V4 / "toys" / "a5" / "MANIFEST.json").read_text())["toys"]
    assert [t["entry"] for t in manifest] == [f"T{i}" for i in range(1, 10)] + [f"M{i}" for i in range(1, 15)]
    bad = {}
    for t in manifest:
        g = run(v4, t)
        c = v4.RT.checks(t, g)
        if not all(c.values()):
            bad[t["id"]] = (sorted(k for k, ok in c.items() if not ok), g["counted"], g["counted_reason"])
    # M2: the verdict is the one expected (UNKNOWN); the reason code is not: the toy's later `p_ll = p` reads a name
    # the destructuring `(; rho, v1, pres)` does not bind, and the scanner finds that free name first. Reported in
    # out/TOYS.md, not re-expected (entry: "reported as such, not re-expected").
    assert bad == {"mut_wrong_field_destructure": (["counted_reason_code", "reader_reason_code"], "UNKNOWN",
                                                   "external call: global p")}


def test_no_false_verdict_on_a5_toys(v4):
    manifest = json.loads((V4 / "toys" / "a5" / "MANIFEST.json").read_text())["toys"]
    for t in manifest:
        g = run(v4, t)
        e = t["expected"]["counted"]
        assert g["counted"] in (e, "UNKNOWN"), t["id"]
        if g["counted"] != "UNKNOWN":
            assert "parse:namedtuple" in g["counted_tags"] and g["recheck_ok"], t["id"]


# ------------------------------------------------------------------------------------------------ the parser

@pytest.mark.parametrize("text,kind", [
    ("(a = 1, b = 2)", "ntuple"), ("(a = 1,)", "ntuple"), ("(; a, b)", "ntuple"), ("(; a = 1, b)", "ntuple"),
    ("(;)", "ntuple"), ("(\n    a = 1,\n    b = 2,\n)", "ntuple"),
    ("(a = 1)", "paren"), ("(a, b)", "paren"), ("(a)", "paren"), ("(a; b)", "block"),   # as the frozen parser
])
def test_parse_named_tuple_forms(v4, text, kind):
    node = parse_expr(v4, text)
    assert node.kind == kind, (text, node)


def parse_expr(v, text):
    fx = v.J.index_file("m.jl", f"function f(x)\n    y = {text}\n    return y\nend\n")
    body = v.J.parse_body(fx.functions[0])
    return body.args[0][0].args[1]


def test_parse_named_tuple_items(v4):
    n = parse_expr(v4, "(p = 2 * x, v = x)")
    assert [name for name, _ in n.args[0]] == ["p", "v"]
    n = parse_expr(v4, "(; x, q = 1, z...)")
    assert [name for name, _ in n.args[0]] == ["x", "q", None] and n.args[0][2][1].kind == "splat"


@pytest.mark.parametrize("text", ["(a = 1, b)", "(a = 1, a = 2)", "(; a, a)", "(; a.b)", "(a = 1, 2)"])
def test_parse_named_tuple_errors(v4, text):
    with pytest.raises(v4.J.JuliaParseError):
        parse_expr(v4, text)


def test_chained_assignment_in_parentheses_reads_as_before(v4):
    n = parse_expr(v4, "(a = b = x)")
    assert n.kind == "paren" and n.args[0].kind == "assign" and n.args[0].args[1].kind == "assign"


# ------------------------------------------------------------------------------------------------ reading

def toy_files(t_id):
    d = V4 / "toys" / "a5" / t_id
    return {str(p.relative_to(d)): p.read_text() for p in d.rglob("*.jl")}


def check(v, files):
    return v.C.check_key(files, "src/flux.jl", "euler1d", name="flux_toy", direction="orientation")


def test_destructuring_a_missing_field_refuses_with_its_reason(v4):
    files = toy_files("nt_destructure")
    files["src/flux.jl"] = files["src/flux.jl"].replace("(; rho, v1, p) =", "(; rho, v1, p, pres) =")
    r = check(v4, files)
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "unparsed: named tuple has no field pres"


def test_dead_deferred_field_keeps_its_frozen_reason(v4):
    # a field access on a local in a branch the orientation never takes: never evaluated, so its frozen reason stays
    files = toy_files("nt_construct_field")
    files["src/flux.jl"] = files["src/flux.jl"].replace(
        "    return SVector(f1, f2, f3)",
        "    if orientation == 2\n        f1 = prim_ll.rho\n    end\n    return SVector(f1, f2, f3)")
    r = check(v4, files)
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "unparsed: field access .rho"


def test_field_of_the_equations_through_a_local_is_refused_as_frozen(v4):
    r = check(v4, toy_files("mut_field_of_non_namedtuple_local"))
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "unparsed: field access .gamma"


def test_untyped_parameter_field_keeps_frozen_reason_when_not_a_named_tuple(v4):
    files = toy_files("nt_construct_field")
    files["src/flux.jl"] = files["src/flux.jl"].replace(
        "f3 = f1 * 0.5 * (1 / (equations.gamma - 1)", "f3 = f1 * 0.5 * (1 / (gm(equations) - 1)")
    files["src/math.jl"] += "\ngm(eq) = eq.gamma\n"
    r = check(v4, files)
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "external call: field eq.gamma (argument type None)"


# ------------------------------------------------------------------------------------------------ the STEP 2 record

def test_step2_record():
    out = V4 / "out"
    toys = json.loads((out / "toys.json").read_text())
    assert len(toys["a5"]) == 23 and len(toys["a3prime"]) == 37
    assert all(x["pass"] for x in toys["a3prime"])
    for x in toys["a3prime"]:
        assert (x["v4"]["counted"], x["v4"]["counted_reason"]) == (x["frozen"]["counted"], x["frozen"]["counted_reason"])
    rt = json.loads((out / "reader_tests.json").read_text())
    assert rt["failed"] == [] and rt["summary"].startswith("272 passed")
    c3 = json.loads((out / "c3.json").read_text())
    assert len(c3) == 189 and not any(x.get("crash") for x in c3)
    r2 = json.loads((out / "r2.json").read_text())
    assert {b: r2[b]["cases"] for b in r2} == {"A": 3326, "B": 1975, "C": 1703}
    for b in r2:
        o = r2[b]["outcomes"]
        assert o.get("false_verified", 0) == o.get("false_refuted", 0) == o.get("crash", 0) == 0, b
    text = (out / "STEP2.md").read_text()
    assert "false VERIFIED" in text
