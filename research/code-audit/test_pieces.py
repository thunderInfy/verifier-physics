"""Tests of the cut at a function: what is recorded, the join of separately read pieces, faults planted in the C and in
the reader, and one output written in terms of others.
uv run --with pycparser python -m pytest -q research/code-audit/test_pieces.py"""
import json
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pytest.importorskip("pycparser")

import branches  # noqa: E402
import pieces  # noqa: E402
from creader import CFile, Refused  # noqa: E402
from test_constructs import changed_reader, disagreements, on, source  # noqa: E402

JOIN = os.path.join(HERE, "examples", "join")
with open(os.path.join(JOIN, "join.json")) as f:
    CASES = json.load(f)


def intended(dim):
    """What the entry point should pass on, written from its description and not from what the reader says."""
    states = {f"{to}.{m}": f"{of}.{m}" for to, of in (("left", "ql"), ("right", "qr")) for m in ("u[0]", "u[1]", "c")}
    speeds = ("sl", "sm", "sr")
    return [("estimate", {**states, "dim": str(dim), **{f"{s}[0]": "not set" for s in speeds}},
             {f"{s}[0]": f"estimate#1.{s}[0]" for s in speeds}),
            ("sample", {**states, "dim": str(dim), **{s: f"estimate#1.{s}[0]" for s in speeds}, "at": "xi",
                        "out.f[0]": "not set", "out.f[1]": "not set"},
             {"f[0]": "sample#1.out.f[0]", "f[1]": "sample#1.out.f[1]"})]


def planted(tmp_path, changes) -> str:
    """A copy of the example with changes [(file, old, new)]."""
    for name in ("join.h", "estimate.c", "face.c"):
        with open(os.path.join(JOIN, name)) as f:
            text = f.read()
        for _, old, new in (c for c in changes if c[0] == name):
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        (tmp_path / name).write_text(text)
    return str(tmp_path)


def wrong_arguments(base, case) -> bool:
    """Check (A)."""
    f, cut = branches.read(base, case)
    passed_on = [f.table.var("sample#1.out.f[0]"), f.table.var("sample#1.out.f[1]")]
    return any(pieces.recorded(f.table, p) != intended(case["fixed"]["dim"]) or p.out != passed_on for p in cut["paths"])


@pytest.fixture(scope="module")
def joined():
    return [pieces.run_case(JOIN, c) for c in CASES]


@pytest.mark.parametrize("k", [0, 1])
def test_the_join(joined, k):
    r = joined[k]
    assert not wrong_arguments(JOIN, CASES[k])  # (A)
    assert r["bad"] == [] and r["skipped"] == 0 and r["counts checked"] > 0  # (B)
    assert {fn: len(p["paths"]) for fn, (p,) in r["pieces"].items()} == {"estimate": 4, "sample": 4}
    assert len(r["joined"]["paths"]) == 16 and min(r["per path"]) > 50  # so each path of each piece is hit
    assert r["whole"] == []  # the same as the function read whole


@pytest.mark.parametrize("k", [0, 1])
def test_the_join_at_edge_values(tmp_path, joined, k):
    r = joined[k]
    bad, used = disagreements(tmp_path, branches.load(JOIN, CASES[k]), {"face_flux": (r["table"], r["joined"])}, 900)
    assert bad == [] and used["face_flux"] > 100


ESTIMATE, SAMPLE = "estimate(ql, qr, dim, &sl, &sm, &sr);", "sample(ql, qr, dim, sl, sm, sr, xi, flux);"
# (name, changes, does (A) see it, does the join of the pieces as intended see it) for dim = 0 and dim = 1
PLANTS = [
    ("outputs swapped in the call", [("face.c", ESTIMATE, "estimate(ql, qr, dim, &sm, &sl, &sr);")], "yes yes", "yes yes"),
    ("outputs swapped on the way to the sampler", [("face.c", SAMPLE, "sample(ql, qr, dim, sl, sr, sm, xi, flux);")], "yes yes", "yes yes"),
    ("outputs swapped in the parameter list of the estimator",
     [(name, "double *sl, double *sm", "double *sm, double *sl") for name in ("join.h", "estimate.c")], "yes yes", "yes yes"),
    ("outputs swapped inside the estimator", [("estimate.c", "*sl = vr - w;\n        *sr = vl + w;", "*sr = vr - w;\n        *sl = vl + w;")],
     "no no", "yes yes"),
    ("states swapped for the estimator", [("face.c", ESTIMATE, "estimate(qr, ql, dim, &sl, &sm, &sr);")], "yes yes", "yes yes"),
    ("states swapped for the sampler", [("face.c", SAMPLE, "sample(qr, ql, dim, sl, sm, sr, xi, flux);")], "yes yes", "yes yes"),
    ("direction 1 for the estimator", [("face.c", ESTIMATE, "estimate(ql, qr, 1, &sl, &sm, &sr);")], "yes no", "yes no"),
    ("direction 1 for the sampler", [("face.c", SAMPLE, "sample(ql, qr, 1, sl, sm, sr, xi, flux);")], "yes no", "yes no"),
    ("one output passed twice to the sampler", [("face.c", SAMPLE, "sample(ql, qr, dim, sl, sl, sr, xi, flux);")], "yes yes", "yes yes"),
    ("one output passed twice to the estimator", [("face.c", ESTIMATE, "sm = 0.0;\n    estimate(ql, qr, dim, &sl, &sl, &sr);")], "refused refused", "yes yes"),
    ("sampling position replaced by a constant", [("face.c", SAMPLE, "sample(ql, qr, dim, sl, sm, sr, 0.0, flux);")], "yes yes", "yes yes"),
]


@pytest.mark.parametrize("changes, by_a, by_b", [p[1:] for p in PLANTS], ids=[p[0] for p in PLANTS])
def test_faults_planted_in_the_c_code(tmp_path, joined, changes, by_a, by_b):
    """by_b: the pieces of the correct code, joined as intended, against the compiled planted code. The pieces of the
    planted code itself always agree with it, because that comparison tests the reader and not the code."""
    base = planted(tmp_path, changes)
    for k, (a, b) in enumerate(zip(by_a.split(), by_b.split(), strict=True)):
        case, good = CASES[k], joined[k]
        if a == "refused":
            with pytest.raises(Refused, match="passed twice"):
                branches.read(base, case)
        else:
            assert wrong_arguments(base, case) == (a == "yes")
            own = pieces.run_case(base, case, 300)
            assert own["bad"] == [] and own["whole"] == []
        signs = dict.fromkeys(case["positive"], "pos")
        r = branches.test_paths(branches.load(base, {**case, "opaque": []}), "face_flux", good["table"], good["joined"]["paths"],
                                good["joined"]["names"], signs, 400, good["joined"]["fixed"], ["flux"])
        assert any("formula" in x for x in r["bad"]) == (b == "yes")


# planted faults in the reader and in pieces.py: (name, text, planted text, C text of f or None for the example, how caught)

TWO_CALLS = on("double x, int d, double *f", "double a; double b; est(x, d, &a, &b); double c = a; est(a, d + 1, &b, &a); f[0] = a - 2 * b * c;",
               "static void est(double x, int k, double *p, double *q) { *p = x * k; if (x > 1.0) *q = x + 3.0; else *q = x - k; }")
IN_OUT = on("double x, double *f", "double a = x; double b = x; if (x > 0.0) a = x + 5.0; add(x, &a, &b); if (a > 1.0) f[0] = a; else f[0] = 2.0; f[1] = b;",
            "static void add(double x, double *p, double *q) { if (*p > 2.0) *p = *p * x; else *p = *p - *q; }")
# `add` has a write through q that is never reached: the call is recorded as one that may write it, the piece never does
LEFT_ALONE = IN_OUT.replace("static void add", "static int no(double x) { return 0; }\nstatic void add").replace("*q) {", "*q) { if (no(x)) *q = 0.0;")
READER_FAULTS = [
    ("the value from before the call is kept", "store.update(new)", "pass", None, "value read before it is set"),
    ("a pointer argument is recorded as after the call", "arg.before = {m: a.store[i] for i, m in zip(reached, keys)}",
     'arg.before = {m: T.var(f"{label}.{m}", a.store.type_of(i)) for i, m in zip(reached, keys)}', IN_OUT, "is used but not set"),
    ("conditions are placed before the call", "[], len(now.conditions), st.coord.line", "[], 0, st.coord.line", IN_OUT, "order"),
    ("the second call gets the symbols of the first", "1 + sum(c.function == fn for c in now.calls)", "1", TWO_CALLS, "values"),
]
PIECES_FAULTS = [
    ("arguments of a later call keep the old symbols", "return None if node is None else table.substitute([node], so_far)[0]", "return node", TWO_CALLS, "is used but not set"),
    ("the piece of other integers is taken", "if len(fits) != 1:", "fits = pieces[call.function][:1]\n                if len(fits) != 1:", TWO_CALLS, "the piece was read for k = 3 only"),
    ("an output that the callee leaves alone is lost", "out.get(k, before) for k", "out.get(k, table.num(0)) for k", LEFT_ALONE, "values"),
    ("conditions of the callee are not filled in", "*_put(table, p.conditions, inside)", "*p.conditions", IN_OUT, "unknown symbol"),
]


def changed_pieces(old, new):
    with open(pieces.__file__) as f:
        text = f.read()
    assert text.count(old) == 1, (old, text.count(old))
    module = types.ModuleType("changed_pieces")
    exec(compile(text.replace(old, new), "changed_pieces", "exec"), module.__dict__)
    return module


def cut_and_joined(tmp_path, text, reader=CFile, module=pieces):
    """(table, joined result) of the example or of the function f of a C text, with everything it calls opaque."""
    if text is None:
        f = reader(os.path.join(JOIN, "face.c"), None, (), [os.path.join(JOIN, "estimate.c")], [JOIN])
        cut = f.extract_paths("face_flux", {"dim": 0}, ["flux"], ("estimate", "sample"))
    else:
        f = reader(source(tmp_path, text))
        cut = f.extract_paths("f", {"d": 3} if "int d" in text else {}, None, ("est",) if "est(" in text else ("add",))
    assert any(p.calls for p in cut["paths"])
    return f, module.compose(f.table, cut, module.read_pieces(f, cut, {"add": ["p"]}))


@pytest.mark.parametrize("text, paths", [(TWO_CALLS, 4), (IN_OUT, 8), (LEFT_ALONE, 8)], ids=["two calls", "in and out", "left alone"])
def test_other_joins(tmp_path, text, paths):
    f, r = cut_and_joined(tmp_path, text)
    bad, used = disagreements(tmp_path, f, {"f": (f.table, r)})
    assert bad == [] and used["f"] > 100 and len(r["paths"]) == paths
    assert pieces.differences(r, f.extract_paths("f", r["fixed"])) == []


@pytest.mark.parametrize("where, old, new, text, caught_by", [
    ("reader", *r[1:]) for r in READER_FAULTS] + [("pieces", *r[1:]) for r in PIECES_FAULTS],
                         ids=[r[0] for r in READER_FAULTS + PIECES_FAULTS])
def test_a_planted_fault_is_caught_by_the_join(tmp_path, where, old, new, text, caught_by):
    """caught_by: "values" other than the compiled ones, "paths" that no input fits, a condition with an
    "unknown symbol", an "order" of conditions other than that of the function read whole, or the text of a refusal."""
    reader = changed_reader(old, new).CFile if where == "reader" else CFile
    try:
        f, r = cut_and_joined(tmp_path, text, reader, changed_pieces(old, new) if where == "pieces" else pieces)
    except Refused as e:
        assert caught_by in str(e), e
        return
    if text is None:
        f, name = branches.load(JOIN, CASES[0]), "face_flux"
    else:
        name = "f"
    try:
        bad, _ = disagreements(tmp_path, f, {name: (f.table, r)}, 100)
    except ValueError as e:  # no path, or more than one, fits an input
        assert caught_by == "paths", e
        return
    except KeyError:
        assert caught_by == "unknown symbol"
        return
    if caught_by == "order":  # the values are right: only the comparison with the whole reading sees it
        assert bad == [] and any("conditions" in d for d in pieces.differences(r, f.extract_paths(name, r["fixed"])))
        return
    assert bad and caught_by == "values"


@pytest.mark.parametrize("text, message", [
    (on("double x, double *f", "est(x, f);", "double count = 0.0; void est(double x, double f[1]);"), "could write to the global count"),
    (on("double x, double *f", "est(x, f);", "static double count[2]; void est(double x, double f[1]);"), "could write to the global count"),
    (on("double x, double *f", "est(x, f);", "extern double count; void est(double x, double f[1]);"), "could write to the global count"),
    (on("double x, double *f", "est(x, f);", "void est(double x, double *f);"), "how many elements f has for the opaque est is not known"),
    ("typedef struct { double x; double *p; } box;\nvoid est(double x, box *f);\nvoid f(double x, box *b, double *f) { est(x, b); f[0] = x; }", "member p is not a double"),
    ("typedef struct { double x; double *p; } box;\nvoid est(double x, const box *f);\nvoid f(double x, const box *b, double *f) { est(x, b); f[0] = x; }", "member p is not a double"),
    (on("double x, double *f", "double a; f[0] = x + est(x, &a);", "double est(double x, double *p);"), "write through a pointer in est"),
    (on("double *f", "double a; est(&a, f);", "void est(const double *p, double f[1]);"), "before it is set"),
    (on("double x, double *f", "double a; est(x, &a, &a); f[0] = a;", "void est(double x, double *p, double *q);"), "passed twice"),
    (on("double x, double *f", "est(x, f);", "void est(double x, double **f);"), "parameter f of est is not a double"),
    (on("double x, double *f", "est(x, f);"), "it is not another function declared in the files"),
], ids=["global", "global array", "extern global", "unknown size", "pointer in a struct", "pointer in a const struct", "inside an expression",
        "input not set", "same local twice", "pointer to a pointer", "not declared"])
def test_an_opaque_callee_that_is_refused(tmp_path, text, message):
    with pytest.raises(Refused, match=message):
        CFile(source(tmp_path, text)).extract_paths("f", {}, None, ("est",))


def test_the_body_of_an_opaque_callee_is_not_needed(tmp_path):
    f = CFile(source(tmp_path, on("double x, double *f", "double a; est(2 * x, &a); if (a > x) f[0] = a; else f[0] = rate(a, x);",
                                  "void est(double u, double *speed); double rate(double, double y);")))
    r = f.extract_paths("f", {}, None, ("est", "rate"))
    est = ("est", {"u": "(2 * x)", "speed[0]": "not set"}, {"speed[0]": "est#1.speed[0]"})
    assert [pieces.recorded(f.table, p) for p in r["paths"]] == [
        [est], [est, ("rate", {"argument1": "est#1.speed[0]", "y": "x"}, {})]]
    assert [pieces.text(f.table, p.out[0]) for p in r["paths"]] == ["est#1.speed[0]", "rate#1.return"]
    with pytest.raises(Refused):
        pieces.compose(f.table, r, {})


# one output in terms of others

RATES = on("double x, double y, double *a, double *b, double *c",
           "double s = x - y; double k = x * y; *a = s * k; *b = k + 1.0; if (x > y) *c = s * k * y + (k + 1.0); else *c = k * (k + 1.0) - s * k; ")


def test_one_output_in_terms_of_others(tmp_path):
    f = CFile(source(tmp_path, RATES))
    r = f.extract_paths("f")
    got = pieces.in_terms_of(f.table, r["paths"], "c[0]", {"a[0]": "A", "b[0]": "B"})
    assert [(p["text"], p["inputs"], p["shared"]) for p in got["paths"]] == [
        ("((A * y) + B)", ["y"], []), ("(((x * y) * B) - A)", ["x", "y"], ["(x * y)"])]
    assert not got["same"]
    for p, q in zip(r["paths"], got["paths"]):  # putting the formulas back gives the output, so it is an identity
        back = dict(zip(map(f.table.var, "AB"), p.out))
        assert f.table.substitute([q["formula"]], back) == [p.out[2]]


def test_the_same_formula_on_all_paths_and_the_notes(tmp_path):
    text = on("double x, double y, double *a, double *b, double *c",
              "if (x > y) *a = x * y; else *a = 2.0; if (y > 0.0) *b = y; else *b = *a; *c = *a * 2.0;")
    f = CFile(source(tmp_path, text))
    got = pieces.in_terms_of(f.table, f.extract_paths("f")["paths"], "c[0]", {"a[0]": "A", "b[0]": "B"})
    assert [p["text"] for p in got["paths"]] == ["(A * 2)", "(A * 2)", "(2 * 2)", "(2 * 2)"] and not got["same"]
    assert ["the number 2" in " ".join(p["notes"]) for p in got["paths"]] == [False, False, True, True]
    assert "the input y" in got["paths"][0]["notes"][0] and "the same formula as A" in got["paths"][1]["notes"][0]
    first = pieces.in_terms_of(f.table, f.extract_paths("f")["paths"][:2], "c[0]", {"a[0]": "A"})
    assert first["same"]


@pytest.mark.parametrize("given", [{"a[0]": "x"}, {"a[0]": "A", "b[0]": "A"}, {"c[0]": "C"}])
def test_symbols_that_would_mix_things_up_are_refused(tmp_path, given):
    f = CFile(source(tmp_path, RATES))
    with pytest.raises(Refused, match="must be new"):
        pieces.in_terms_of(f.table, f.extract_paths("f")["paths"], "c[0]", given)


def test_planted_fault_10_a_number_is_replaced(tmp_path):
    """2 as the value of A is not the factor 2; the replaced text would say A * A."""
    wrong = changed_pieces('if op in ("num", "decimal"):', 'if op == "none":')
    text = on("double x, double *a, double *c", "*a = 2.0; *c = x * 2.0;")
    f = CFile(source(tmp_path, text))
    paths = f.extract_paths("f")["paths"]
    assert pieces.in_terms_of(f.table, paths, "c[0]", {"a[0]": "A"})["paths"][0]["text"] == "(x * 2)"
    assert wrong.in_terms_of(f.table, paths, "c[0]", {"a[0]": "A"})["paths"][0]["text"] == "(x * A)"
