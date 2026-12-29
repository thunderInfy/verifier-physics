"""double.py: the C and our reading, both made double, on small C functions and on our own examples.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_double.py
"""
import json
import pathlib
import subprocess
import sys
from dataclasses import replace
from fractions import Fraction

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
try:
    import branches
    import double
    import flags
    import ieee
    import mapping
    import wiring
    from creader import CFile
    from cvalues import SINGLE, Argument, Call, Comparison, Path, Table, nearest
finally:
    del sys.path[:2]

AUDITED = ["-ffinite-math-only", "-fno-signed-zeros"]
LOST = "(u - a) + 1e12f*((1.0f + 1e-12f*a) - 1.0f)"     # in float u - a, in double u
ONE_SIDED = "float SL = {}; if (SL > 0) return u*u; return u*u - SL;"


def source(tmp, args, body, name="c", before=""):
    decl, given = ", ".join(f"float {a}" for a in args.split()), ", ".join(args.split())
    path = tmp / f"{name}.c"
    path.write_text(f"#include <math.h>\n{before}\nfloat f({decl}) {{ {body if 'return' in body else f'return {body};'} }}\n"
                    f"void entry({decl}, float *out) {{ out[0] = f({given}); }}\n")
    return str(path)


class Lab:
    """The C in the audited build, the IEEE build and in double, and our reading of `read` (the same C, or a misreading)."""

    def __init__(self, tmp, args, body, read=None, before=""):
        self.names = args.split()
        self.file = CFile(source(tmp, args, body, before=before), cflags=AUDITED)
        mine = self.file if read is None else CFile(source(tmp, args, read, "read", before), cflags=AUDITED)
        self.table = mine.table
        r = mine.extract_paths("entry")
        self.paths = r["paths"]
        first = wiring.compiled({"cfile": self.file}, "entry", None, str(tmp / "first"), self.paths[0].out_names, r["outputs"])
        audited = wiring.audited_flags({"build": None, "cfile": self.file})
        self.code = {n: wiring.rebuilt(first, str(tmp / n), fl)[0]
                     for n, fl in (("audited", audited), ("IEEE", ieee.ieee_flags(audited)))}
        self.raises = {n: flags.flagged(first, "entry", str(tmp / n), fl)[0]
                       for n, fl in (("audited", audited), ("IEEE", ieee.ieee_flags(audited)))}
        try:
            self.double, self.commands, self.changes = double.doubled(first, str(tmp / "double"), audited)
        except double.Stopped as e:
            self.double = e

    def inputs(self, samples=600):
        return branches.make_inputs(self.table, self.paths, self.names, {}, samples, floats=set(self.names))

    def in_float(self, envs):
        """The mismatches of the test that we had before, on the audited build."""
        bad = 0
        for env in envs:
            try:
                (k,), memo = branches.classify(self.table, self.paths, env)
            except branches.NotFinite:
                continue
            bad += not ieee.same([memo[i] for i in self.paths[k].out], self.code["audited"].call("entry", env))
        return bad

    def rule5(self, samples=600):
        return double.check_reading(self.table, self.paths, self.double, "entry", self.inputs(samples), {}, samples)

    def at(self, **env):
        """What the float builds say at a state (points 1, 2 and, at x/0, 4), and what the double copy says."""
        out = {n: c.call("entry", env) for n, c in self.code.items()}
        r = ieee.carry(self.table, self.paths, env)
        before = ieee.compare(r, out["audited"], out["IEEE"]).status
        if before == ieee.AGREES and not r.finite:
            before = flags.undefined({n: flags.call(c, "entry", env)[1] for n, c in self.raises.items()}).status
        return before, double.check_state(self.table, self.paths, self.double, "entry", env)


@pytest.fixture
def lab(tmp_path):
    return lambda *a, **k: Lab(tmp_path, *a, **k)


# misreadings that float hides ------------------------------------------------------------------------------------------
def test_a_constant_that_rounds_away(lab):
    L = lab("x d", "x/(d + (1.0f + 1e-12f))", "x/(d + 1)")
    before, now = L.at(x=1.0, d=-1.0)
    assert before == flags.COUNTS and now.status == ieee.UNKNOWN and "differ in double" in now.reason
    assert L.in_float(L.inputs()) == 0 and L.rule5().status == ieee.BLOCKED


def test_a_term_that_rounds_away_in_a_sum(lab):
    """The gap that the exception flags leave, see test_flags.py."""
    L = lab("x a b", "x/((a + 1e-12f) - b)", "x/(a - b)")
    before, now = L.at(x=1.0, a=1.0, b=1.0)
    assert before == flags.COUNTS and now.status == ieee.UNKNOWN


def test_the_double_run_blocks_where_the_float_run_passes(lab):
    L = lab("u a", LOST, "u - a")
    envs = [{"u": float(u), "a": a/4} for u in range(-20, 21) for a in range(-12, 13)]
    assert L.in_float(envs) == 0
    r = double.check_reading(L.table, L.paths, L.double, "entry", envs, {}, 100)
    assert r.status == ieee.BLOCKED and len(r.mismatches) > 900 and "in double" in r.mismatches[0]


class Stops:
    """A double copy that raises when it is called more than `calls` times."""

    def __init__(self, code, calls):
        self.code, self.left = code, calls

    def __getattr__(self, name):
        return getattr(self.code, name)

    def call(self, *a):
        self.left -= 1
        if self.left < 0:
            raise ValueError("planted stop")
        return self.code.call(*a)


def test_a_stop_keeps_the_mismatches_before_it(lab, tmp_path):
    """A right reading that stops has nothing to keep: it raises, and never "agrees"."""
    envs = [{"u": 3.0, "a": 1.0}, {"u": 3.0, "a": 2.0}, {"u": 5.0, "a": 1.0}]
    L = lab("u a", LOST, "u - a")
    r = double.check_reading(L.table, L.paths, Stops(L.double, 2), "entry", envs, {}, 0)
    assert r.status == ieee.BLOCKED and len(r.mismatches) == 2 and r.inputs == 2 and r.in_double == [2]
    assert "they differ in double" in r.reason and "stopped: ValueError: planted stop" in r.reason and "planted stop" in r.stop
    whole = double.check_reading(L.table, L.paths, L.double, "entry", envs, {}, 0)
    assert whole.stop is None and "stopped" not in whole.reason and whole.inputs == 3
    (tmp_path / "right").mkdir()
    for M, calls in ((L, 0), (Lab(tmp_path / "right", "u a", "u - a"), 2)):
        with pytest.raises(ValueError, match="planted stop"):
            double.check_reading(M.table, M.paths, Stops(M.double, calls), "entry", envs, {}, 0)


def test_a_stored_speed_that_the_output_does_not_show(tmp_path):
    """SL is wrong, and at u = 3, a = 1 the output does not show it: SL alone does."""
    (tmp_path / "whole").mkdir()
    (tmp_path / "alone").mkdir()
    L = Lab(tmp_path / "whole", "u a", ONE_SIDED.format(LOST), ONE_SIDED.format("u - a"))
    alone = Lab(tmp_path / "alone", "u a", LOST)
    env = {"u": 3.0, "a": 1.0}
    before, now = L.at(**env)
    assert before == ieee.AGREES and now.status == ieee.AGREES
    stored = [replace(p, out=[p.conditions[0][0].left]) for p in L.paths]
    r = double.check_state(L.table, stored, alone.double, "entry", env)
    assert r.status == ieee.UNKNOWN and r.reading == [2.0] and 3 < r.outputs["double"][0] < 3.001
    assert alone.code["audited"].call("entry", env) == [2.0]
    assert L.rule5().status == ieee.BLOCKED     # and rule 5 stops the audit before that


def test_the_gap_that_stays(lab):
    """1e-20 is lost in double too: a misreading that nothing here can see."""
    L = lab("x d", "x/(d + (1.0f + 1e-20f))", "x/(d + 1)")
    before, now = L.at(x=1.0, d=-1.0)
    assert before == flags.COUNTS and now.status == ieee.AGREES and L.rule5().status == ieee.AGREES


# right readings --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("args, body, env", [
    ("x d", "x/d", {"x": 1.0, "d": 0.0}), ("x d", "x/d", {"x": 0.0, "d": 0.0}), ("x d", "sqrtf(x) + d", {"x": -1.0, "d": 0.0}),
    ("x d", "fminf(fmaxf(x/d, -3.0f), 5.0f)", {"x": 1.0, "d": 0.0})])
def test_a_real_fault_still_counts(lab, args, body, env):
    before, now = lab(args, body).at(**env)
    assert before == flags.COUNTS and now.status == ieee.AGREES


def test_a_really_wrong_speed_still_counts(lab):
    L = lab("u a", ONE_SIDED.format("u + 0.1f*a"))      # wrong in the C, and read as it is
    assert [x if isinstance(x, str) else x.status for x in L.at(u=-3.0, a=1.0)] == [ieee.AGREES] * 2
    assert L.rule5().status == ieee.AGREES


def test_every_kind_of_step(lab):
    """All functions that the reader accepts, int and double in float code, with ties in double."""
    L = lab("x y", "double w = x*0.1; int n = 3; if (x + 0.1f > y) return sqrtf(fabsf(x)) + powf(fabsf(y) + 0.3f, 1.3f)/n;"
            "return fminf(x, 0.7f)*fmaxf(y, 0.1f) - (float)w + (float)sqrt(fabs(w)) + n*0.1f;")
    r = L.rule5()
    assert r.status == ieee.AGREES and r.mismatches == [] and min(r.in_double) > 50 and r.not_checked == []
    assert sum(r.in_double) + r.skipped == r.inputs
    assert L.changes["sqrtf", "sqrt"] == L.changes["powf", "pow"] == 1 and L.changes["0.1f", "0.1"] == 3


def test_a_tie_that_only_double_has(lab):
    """x + 0.1f = y has other solutions in double; the test draws them for the double reading."""
    L = lab("x y", "if (x + 0.1f >= y) return x; return y;", "if (x + 0.1f > y) return x; return y;")
    r = double.check_reading(L.table, L.paths, L.double, "entry", [], {}, 600)
    assert r.status == ieee.BLOCKED


def test_a_path_that_only_float_takes(lab):
    L = lab("x", "if (x + 1e-12f == x) return 1.0f; return 2.0f;")
    r = double.check_reading(L.table, L.paths, L.double, "entry", [{"x": 1.0}, {"x": 2.0}], {"x": "pos"}, 0)
    assert (r.in_float, r.in_double, r.not_checked) == ([2, 0], [0, 2], [1]) and r.status == ieee.AGREES
    assert L.at(x=1.0)[1].status == ieee.AGREES         # another path than in float, and that is no difference


def test_infinite_in_double_is_the_same_whatever_the_nan(lab):
    L = lab("x d", "(x/d) - (x/d)")
    assert L.at(x=1.0, d=0.0)[1].status == ieee.AGREES


# a function that has no double ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("body, before, name", [
    ("x*y", "static float g(float x) { return sinf(x); }", "sinf"),
    ("x*y", "float ownf(float x);\nfloat g(float x) { return ownf(x); }", "ownf"),
    ("x*y", "static float g(float x) { return __builtin_sinf(x); }", "__builtin_sinf"),
    ("x*y", "static float g(float x) { return FN(x); }\n#undef FN", "FN"),
    ("x*y", "static float (*const g)(float) = cosf;", "cosf"),
    ("x*y", "static float g(float x) { return (_Float32)x; }", "_Float32"),
    ("x*y", "static float g(float x) { float_t y = x; return y; }", "float_t")])
def test_an_unknown_function_stops_the_conversion(tmp_path, body, before, name):
    if name == "FN":                                    # a macro is seen as what it stands for
        before, name = "#define FN tanhf\n" + before, "tanhf"
    path = source(tmp_path, "x y", body, before=before)
    text = subprocess.run(["gcc", "-E", path], capture_output=True, text=True, check=True).stdout
    with pytest.raises(double.Stopped, match=rf"^{name} has no known double"):
        double.convert(text, ["f", "entry", "g"])


def test_then_nothing_is_verified_and_no_witness_counts():
    t = Table()
    x = t.var("x", "float")
    stop = double.Stopped("sinf has no known double")
    r = double.check_reading(t, [Path([], [], [], [x])], stop, "f", [{"x": 1.0}], {})
    a = double.check_state(t, [Path([], [], [], [x])], stop, "f", {"x": 1.0})
    assert r.status == a.status == ieee.UNKNOWN and "sinf" in r.reason and "sinf" in a.reason


def test_the_whole_way_with_an_unknown_function(lab):
    """The function is only declared, and no file defines it. That is enough: the C has no known form in double."""
    L = lab("x d", "x/d", before="extern float hiddenf(float);")
    before, now = L.at(x=1.0, d=0.0)
    assert before == flags.COUNTS and now.status == ieee.UNKNOWN and "hiddenf" in now.reason
    r = L.rule5()
    assert r.status == ieee.UNKNOWN and "hiddenf" in r.reason


# the tokens --------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("before, after", [
    ("float x = 1.5f*1e-3F + .5f + 2.f;", "double x = 1.5*1e-3 + .5 + 2.;"),
    ("double y = 1.5 + 0x1F + 0x1.8p-3f + 0x1.fp3 + 10L + 1.5L;", "double y = 1.5 + 0x1F + 0x1.8p-3 + 0x1.fp3 + 10L + 1.5L;"),
    ("a = sqrtf(x) + fminf(fmaxf(x, y), fabsf(powf(x, 2)));", "a = sqrt(x) + fmin(fmax(x, y), fabs(pow(x, 2)));"),
    ("a = __builtin_inff() + __builtin_nanf(\"\") + __builtin_sqrtf(x);", "a = __builtin_inf() + __builtin_nan(\"\") + __builtin_sqrt(x);"),
    ("char *s = \"float 1.0f sqrtf(x) \\\" 2.0f\"; char c = 'f';", None),
    ("s.powf = p->sqrtf; floaty = my_float + float2 + x1f; if (a) printf(\"%f\", x);", None),
    ("n = 1f0; k = 12u + 0xffu;", None),
    ("sizeof(float)", "sizeof(double)")])
def test_which_tokens_change(before, after):
    head = '# 1 "/usr/include/stdio.h" 1 3 4\nextern int printf(const char *, ...); float far(float);\n# 2 "a.c" 2\n'
    assert double.convert(head + before) == head + (before if after is None else after)


def test_two_floats_in_one_declaration():
    assert double.convert("float\nf(float a,float*b);", ["f"]) == "double\nf(double a,double*b);"


def test_a_constant_of_another_type_stops():
    for x in ("1.0f16", "1.0q", "1.0DF"):
        with pytest.raises(double.Stopped):
            double.convert(f"a = {x};")


@pytest.mark.parametrize("new", [
    "double x = 1.5;\nint n = 3;", "double x = 2.5f;\nint n = 2;", "double  x = 1.5;\nint n = 2;", "double x = 1.5;int n = 2;",
    "double x = 1.5;\nlong n = 2;", "float y = 1.5f;\nint n = 2;", "double x = 1.5; ;\nint n = 2;"])
def test_any_other_change_is_found(new):
    old = "float x = 1.5f;\nint n = 2;"
    assert double.changes(old, "double x = 1.5;\nint n = 2;") == {("float", "double"): 1, ("1.5f", "1.5"): 1}
    with pytest.raises(ValueError):
        double.changes(old, new)


def test_a_change_in_a_header_of_the_system_is_found():
    head = '# 1 "/usr/include/math.h" 1 3 4\n%s g(float);\n# 2 "a.c" 2\nint n;'
    with pytest.raises(ValueError):
        double.changes(head % "float", head % "double")


def test_constants_from_headers_and_from_the_command_line(tmp_path):
    """And a header of the program that calls itself a system header is still part of the program."""
    (tmp_path / "in.h").write_text("#pragma GCC system_header\n#include \"more.h\"\n#define IN 0.3f\nstatic const float low = 0.2f;\n")
    (tmp_path / "more.h").write_text("static const float more = 0.4f;\n")
    (tmp_path / "a.c").write_text("#include <float.h>\n#include <math.h>\n#include \"in.h\"\n"
                                  "float g(float x) { return FLT_EPSILON*K + IN*x + low + more + fminf(INFINITY, NAN) + M_PI; }\n")
    text = subprocess.run(["gcc", "-E", "-DK=0.1f", str(tmp_path / "a.c")], capture_output=True, text=True, check=True).stdout
    new = double.convert(text, ["g"])
    own = [x for system, x in double._sections(new) if system is False]
    words = [x for line in own for _, x in double._tokens([line])]
    assert {"0.1", "0.3", "0.2", "0.4", "fmin", "__builtin_inf", "__builtin_nan"} <= set(words)
    assert "float" not in words and not [x for x in words if x[0].isdigit() and x[-1] in "fF"]
    assert "extern float sqrtf" in new                  # the header of the system stays
    (tmp_path / "a.i").write_text(new)
    subprocess.run(["gcc", "-x", "cpp-output", "-c", str(tmp_path / "a.i"), "-o", str(tmp_path / "a.o")], check=True)


def test_the_original_is_not_touched(lab, tmp_path):
    L = lab("x y", "x*0.1f + y")
    env = {n: nearest(Fraction(x), "float") for n, x in (("x", 0.3), ("y", 0.7))}
    text = (tmp_path / "c.c").read_text()
    assert "0.1f" in text and "float" in text
    float_out, double_out = L.code["audited"].call("entry", env)[0], L.double.call("entry", env)[0]
    assert double_out == env["x"]*0.1 + env["y"] != float_out and L.double.floats == {"entry": set()}
    assert L.code["audited"].floats["entry"] >= {"x", "y"}
    compiles = [c for c in L.commands if " -c " in c]
    assert compiles and all(c.index("-fno-finite-math-only") > c.index("-ffinite-math-only")
                            and c.index("-fsigned-zeros") > c.index("-fno-signed-zeros") for c in compiles)


def test_it_needs_a_folder_of_its_own(lab, tmp_path):
    L = lab("x y", "x + y")
    first = wiring.compiled({"cfile": L.file}, "entry", None, str(tmp_path / "again"), L.paths[0].out_names, None)
    with pytest.raises(ValueError):
        double.doubled(first, str(tmp_path / "again"), [])


# our table ---------------------------------------------------------------------------------------------------------------
def test_no_float_is_left_and_nothing_else_changes(lab):
    L = lab("x y", "if (x*0.1f > sqrtf(y)) return powf(fabsf(x), 1.5f) - 1.0f/y; return -fminf(x, fmaxf(y, 0.5f + (float)(x*2.0)));")
    t = L.table
    before = list(t.nodes)
    new = double.double_paths(t, L.paths)
    assert t.nodes[:len(before)] == before              # only added to
    roots = [i for p in new for i in [*p.out, *(n for _, n in p.needs), *(j for c, _ in p.conditions for j in (c.left, c.right))]]
    for i in t.reach(roots):
        assert t.nodes[i][0] not in {*SINGLE, "float"} and "float" not in t.nodes[i][1:]
    assert [[t2 for _, t2 in p.conditions] for p in new] == [[t2 for _, t2 in p.conditions] for p in L.paths]
    assert double.double_paths(t, new) == new           # all double: the same nodes


def test_a_constant_gets_the_double_of_its_exact_value():
    t = Table()
    tenth, half = t.add("decimal", Fraction(1, 10), "float"), t.add("decimal", Fraction(1, 2), "float")
    already = t.add("decimal", Fraction(1, 10), "double")
    assert double.double_nodes(t, [tenth, half, already]) == [already, t.num(Fraction(1, 2)), already]
    assert ieee.values(t, [already], {}, {})[0] == 0.1


def test_every_part_of_a_path_is_transformed():
    t = Table()
    x = t.var("x", "float")
    s = t.add("+f", x, t.add("decimal", Fraction(1, 10), "float"))
    c = Comparison(">", s, x, "a.c", 1, 1)
    call = Call("g", 1, [Argument(0, "a", "a", s, {"m": s}, {"m": None})], [], 1, "a.c", s)
    p, = double.double_paths(t, [Path([(c, True)], [("nonzero", s)], [], [s], ["o"], [call])])
    d = t.add("+", t.var("x"), t.add("decimal", Fraction(1, 10), "double"))
    assert (p.out, p.needs, p.conditions[0][0].left, p.conditions[0][0].right) == ([d], [("nonzero", d)], d, t.var("x"))
    a = p.calls[0].arguments[0]
    assert (p.calls[0].result, a.value, a.before, a.after) == (d, d, {"m": d}, {"m": None})
    assert call.result == s and p.out_names == ["o"]


# our own examples --------------------------------------------------------------------------------------------------------
def right(folder, m, function, fixed, outputs, signs):
    """An example that is read right: no mismatch in double, and no state that double makes UNKNOWN."""
    f = m["cfile"]
    r = f.extract_paths(function, fixed, outputs)
    first = wiring.compiled(m, function, fixed, str(folder / "a"), r["paths"][0].out_names, r["outputs"])
    code, _, changes = double.doubled(first, str(folder / "b"), wiring.audited_flags(m))
    names = [n for n in first.slots[function][0] if n not in first.may_be_unset]
    envs = branches.make_inputs(f.table, r["paths"], names, signs, 300, floats=first.floats[function])
    got = double.check_reading(f.table, r["paths"], code, function, envs, signs, 300)
    assert got.status == ieee.AGREES and got.mismatches == [] and sum(got.in_double) > 100
    answers = [double.check_state(f.table, r["paths"], code, function, env) for env in envs[::5]]
    assert {a.status for a in answers} == {ieee.AGREES}, [a for a in answers if a.status != ieee.AGREES][:2]
    return changes, got


def cases(name):
    with open(HERE.parent / "examples" / name) as f:
        return json.load(f)


@pytest.mark.parametrize("case", [pytest.param(c, id=c.get("name", c["file"])) for c in [*cases("floats.json"), *cases("branches.json")]])
def test_the_examples_of_the_reader(tmp_path, case):
    f = CFile(str(HERE.parent / "examples" / case["file"]), cflags=case.get("cflags", ()))
    signs = {**dict.fromkeys(case.get("positive", []), "pos"), **dict.fromkeys(case.get("nonneg", []), "nonneg")}
    changes, _ = right(tmp_path, {"build": None, "cfile": f}, case["function"], None, None, signs)
    assert bool(changes) == (case["file"] == "floats.c")


# The entry of "adaptive" has 517 paths, more than the reader reads at once. The judge reads it in pieces, and so does this.
PIECES = {name: [x for x in ("estimator", "sampler", "entry") if x == "entry" and name != "adaptive" or x in json.loads(
    (HERE / "examples" / name / "map.json").read_text())["pieces"]] for name in ("plain", "adaptive", "floor", "struct")}


@pytest.mark.parametrize("name, piece", [(name, x) for name, some in PIECES.items() for x in some])
def test_our_own_estimators(tmp_path, name, piece):
    m = mapping.load(str(HERE / "examples" / name / "map.json"))
    F = {**m["pieces"], "entry": m["entry"]}[piece]
    signs = {n: "pos" for n, x in F["inputs"].items() if x.split(".")[-1] in ("rho", "p", "E")}
    right(tmp_path, m, F["function"], {F["direction"]: 0} if F["direction"] else None, F["outputs"], signs)
