"""flags.py on small C functions, compiled in the audited and in the IEEE build.

    uv run --with pycparser --with sympy==1.13.3 python -m pytest -q research/code-audit/hllc/test_flags.py
"""
import ctypes
import math
import pathlib
import sys
from fractions import Fraction

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
try:
    import flags
    import ieee
    import mapping
    import wiring
    from creader import CFile
    from cvalues import Path, Table
finally:
    del sys.path[:2]

AUDITED = ["-ffinite-math-only", "-fno-signed-zeros"]
CLIP = "fminf(fmaxf({}, -3.0f), 5.0f)"
D, I, O, U, X = flags.FLAGS


def source(tmp, args, body, name="c", before=""):
    decl, given = ", ".join(f"float {a}" for a in args.split()), ", ".join(args.split())
    path = tmp / f"{name}.c"
    path.write_text(f"#include <math.h>\n{before}\nfloat f({decl}) {{ {body if 'return' in body else f'return {body};'} }}\n"
                    f"void entry({decl}, float *out) {{ out[0] = f({given}); }}\n")
    return str(path)


class Lab:
    """The C in both builds behind the driver, and our reading of `read` (the same C, or a misreading of it)."""

    def __init__(self, tmp, args, body, read=None, cflags=AUDITED, before=""):
        self.file = CFile(source(tmp, args, body, before=before), cflags=cflags)
        mine = self.file if read is None else CFile(source(tmp, args, read, "read", before), cflags=cflags)
        self.table = mine.table
        r = mine.extract_paths("entry")
        self.paths = r["paths"]
        first = wiring.compiled({"cfile": self.file}, "entry", None, str(tmp / "first"), self.paths[0].out_names, r["outputs"])
        audited = wiring.audited_flags({"build": None, "cfile": self.file})
        self.plain, self.code = {}, {}
        for n, fl in (("audited", audited), ("IEEE", ieee.ieee_flags(audited))):
            self.plain[n] = wiring.rebuilt(first, str(tmp / n), fl)[0]
            self.code[n] = flags.flagged(first, "entry", str(tmp / n), fl)[0]

    def raised(self, **env):
        got = {n: flags.call(c, "entry", env) for n, c in self.code.items()}
        for n, (out, _) in got.items():         # the driver changes nothing in the outputs
            assert ieee.same(out, self.plain[n].call("entry", env))
        return {n: on for n, (_, on) in got.items()}, {n: out for n, (out, _) in got.items()}

    def __call__(self, **env):
        """The answer of point 4, once our own reading has inf or NaN and passes points 1 and 2."""
        on, out = self.raised(**env)
        r = ieee.carry(self.table, self.paths, env)
        assert not r.finite and ieee.compare(r, out["audited"], out["IEEE"]).status == ieee.AGREES
        p = self.paths[r.ways[0][0]]
        return flags.undefined(on, flags.on_path(self.file, "entry", p) + flags.folded(self.table, p), out)


@pytest.fixture
def lab(tmp_path):
    return lambda *a, **k: Lab(tmp_path, *a, **k)


# misreadings ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("clip", [False, True])
def test_an_overflow_read_as_a_division_by_zero(lab, clip):
    c, read = ("x/(d + 2e-38f)", "x/d") if not clip else (CLIP.format("x/(d + 2e-38f)"), CLIP.format("x/d"))
    L = lab("x d", c, read)
    on, _ = L.raised(x=10.0, d=0.0)
    assert all(O in f and not f & {D, I} for f in on.values())
    a = L(x=10.0, d=0.0)
    assert a.status == ieee.UNKNOWN and "no undefined operation" in a.reason and "OVERFLOW" in a.reason


def test_a_term_that_rounds_away_passes(lab):
    """The gap that the double copy has to close (double.py): the sum rounds to 0 in float, and the C does divide by it."""
    L = lab("x a b", "x/((a + 1e-12f) - b)", "x/(a - b)")
    on, _ = L.raised(x=1.0, a=1.0, b=1.0)
    assert on == {"audited": {D, X}, "IEEE": {D, X}}
    assert L(x=1.0, a=1.0, b=1.0).status == flags.COUNTS


def test_a_constant_that_is_zero_once_compiled(lab):
    L = lab("x a b", "x/((a - b) + 1e-60f)", "x/(a - b)")
    on, _ = L.raised(x=1.0, a=1.0, b=1.0)
    assert on == {"audited": {D}, "IEEE": {D}}  # no trace
    a = L(x=1.0, a=1.0, b=1.0)
    assert a.status == ieee.UNKNOWN and "1e-60f" in a.reason
    # in a statement, misread as the same statement without it
    b = lab("x a b", "float s = (a - b) + 1e-60f; return x/s;", "float s = (a - b); return x/s;")(x=1.0, a=1.0, b=1.0)
    assert b.status == ieee.UNKNOWN and "1e-60f" in b.reason


# real faults ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("body, x, flag", [("x/d", 1.0, D), ("x/d", -2.0, D), ("x/d", 0.0, I), ("sqrtf(x) + d", -1.0, I),
                                           ("powf(x, 1.5f) + d", -0.5, I)])
def test_real_faults_count(lab, body, x, flag):
    L = lab("x d", body)
    on, _ = L.raised(x=x, d=0.0)
    assert all(flag in f and not f & {O, U} for f in on.values())
    a = L(x=x, d=0.0)
    assert a.status == flags.COUNTS and flag in a.reason and not a.note


def test_a_clipped_fault_counts_by_its_flags(lab):
    L = lab("x d", CLIP.format("x/d"))
    a = L(x=1.0, d=0.0)
    assert a.status == flags.COUNTS and a.outputs == {"audited": [5.0], "IEEE": [5.0]} and "rests on our reading" in a.note


# others --------------------------------------------------------------------------------------------------------------
def test_a_real_fault_beside_an_overflow(lab):
    L = lab("x d y", "x/d + y*y")
    assert L(x=1.0, d=0.0, y=1.0).status == flags.COUNTS
    a = L(x=1.0, d=0.0, y=2.0**100)
    assert a.status == ieee.UNKNOWN and "overflows" in a.reason
    assert L(x=1.0, d=0.0, y=2.0**-100).status == ieee.UNKNOWN  # UNDERFLOW


def test_flags_in_one_build_only():
    for on in ({"audited": {D}, "IEEE": set()}, {"audited": set(), "IEEE": {I}}, {"audited": {D}, "IEEE": {D, O}},
               {"audited": {X}, "IEEE": {X}}):
        assert flags.undefined(on).status == ieee.UNKNOWN
    assert flags.undefined({"audited": {D}, "IEEE": {I, X}}).status == flags.COUNTS  # INEXACT is only printed
    assert "audited: DIVBYZERO; IEEE: none" in flags.undefined({"audited": {D}, "IEEE": set()}).reason
    with pytest.raises(ValueError):
        flags.undefined({"audited": {D}})


def test_flags_from_before_the_call_are_cleared(lab):
    L = lab("x d", "x/d")
    libm = ctypes.CDLL("libm.so.6")
    every = 1 | 4 | 8 | 16 | 32
    for c in L.code.values():
        libm.feraiseexcept(every)
        assert libm.fetestexcept(every) == every
        assert flags.call(c, "entry", {"x": 1.0, "d": 2.0})[1] == set()
        libm.feraiseexcept(every)
        assert flags.call(c, "entry", {"x": 1.0, "d": 0.0})[1] == {D}
    libm.feclearexcept(every)


def test_converting_the_arguments_leaves_no_flag(tmp_path):
    """A test function, whose argument is a double that does not fit a float: only its own cast raises OVERFLOW."""
    (tmp_path / "t.c").write_text("void g(float x, float *out) { out[0] = x; }\n"
                                  "void h(double x, double *out) { out[0] = (float)x; }\n")
    f = CFile(str(tmp_path / "t.c"))
    flagset = wiring.audited_flags({"build": None, "cfile": f})
    for fn, wanted in (("g", set()), ("h", {O, X})):
        first = wiring.compiled({"cfile": f}, fn, None, str(tmp_path / fn), None, None)
        code, commands = flags.flagged(first, fn, str(tmp_path / fn), flagset)
        # past the check in evaluate.py that a float input is a float, straight to the driver
        out = (ctypes.c_double * len(code.slots[fn][1]))()
        given = (ctypes.c_double * len(code.slots[fn][0]))(*[1e60] * len(code.slots[fn][0]))
        getattr(code.lib, "audit_" + fn)(given, out)
        raised = ctypes.c_int.in_dll(code.lib, "audit_flags").value
        assert (raised != 0) == bool(wanted) and math.isinf(out[0])
        assert flags.call(code, fn, {n: 1.0 for n in code.slots[fn][0]})[1] == set()


def test_a_function_that_returns_a_truth_value(tmp_path):
    (tmp_path / "t.c").write_text("int test(float a, float b) { return 1.0f/a > b; }\n")
    f = CFile(str(tmp_path / "t.c"))
    first = wiring.compiled({"cfile": f}, "test", None, str(tmp_path / "x"), test=True)
    code, _ = flags.flagged(first, "test", str(tmp_path / "x"), wiring.audited_flags({"build": None, "cfile": f}))
    assert flags.call(code, "test", {"a": 0.0, "b": 2.0}) == ([1.0], {D})
    assert flags.call(code, "test", {"a": 1.0, "b": 2.0}) == ([0.0], set())


@pytest.mark.parametrize("name", ["plain", "adaptive", "floor", "struct"])
def test_the_driver_on_our_own_examples(tmp_path, name):
    """Structs, arrays, a direction and more than one source file: the same outputs as without the driver."""
    m = mapping.load(str(HERE / "examples" / name / "map.json"))
    E = m["entry"]
    fixed = {E["direction"]: 0} if E["direction"] else None
    first = wiring.compiled(m, E["function"], fixed, str(tmp_path / "a"), None, E["outputs"])
    code, commands = flags.flagged(first, E["function"], str(tmp_path / "b"), ieee.ieee_flags(wiring.audited_flags(m)))
    plain, _ = wiring.rebuilt(first, str(tmp_path / "c"), ieee.ieee_flags(wiring.audited_flags(m)))
    env = {n: 1.0 + k/8 for k, n in enumerate(code.slots[E["function"]][0])}
    out, on = flags.call(code, E["function"], env)
    assert ieee.same(out, plain.call(E["function"], env)) and any(map(math.isfinite, out)) and not on & {D, I, O}
    assert sum("-fsigned-zeros" in c for c in commands) == len(commands) - 2  # not the driver and not the link


def test_a_wrapper_of_another_shape_is_refused(tmp_path):
    with pytest.raises(ValueError):
        flags._parts("void entry(float x) {}\n", "entry")
    good = '#define main original_main\n#include "a.c"\n#undef main\n' + \
           "void audit_g(const double *audit_in, double *audit_out) {\n  float audit_0;\n%s  g(audit_0);\n}"
    flags._parts(good % "", "g")
    for line in ("  audit_0 = 1/audit_in[0];\n", "  g(audit_0);\n", "  audit_out[0] = 1;\n"):
        with pytest.raises(ValueError):
            flags._parts(good % line, "g")
    with pytest.raises(ValueError):
        flags.flagged(None, "g", str(tmp_path), ["-O2", "-flto=auto"])


# constants -----------------------------------------------------------------------------------------------------------
def test_which_constants_are_lost(tmp_path):
    p = tmp_path / "k.c"
    p.write_text("""#define TINY 1e-60f
static const float eps = 1e-50;
static const double fine = 1e-60;
float used(float x) { return x + eps; }
float g(float x) {
    float a = 1e-61;
    double b = 1e-62;
    float c = (float)1e-63 + 0.0f + 0e-99f;
    a = x > 0 ? 1e-64 : -1e61;
    a = x + 1e-65;
    if (x > 1e60f) a = x*TINY;
    a = 0x1p-200f + 0x1.8p-10f + 1e-40f + 1e38f + 1e-400;
    return used(-1e-66);
}
""")
    got = {c.text: c for c in flags.lost_constants(CFile(str(p)))}
    assert set(got) == {"1e-60f", "1e-50", "1e-61", "1e-63", "1e-64", "1e61", "1e60f", "0x1p-200f", "1e-400", "1e-66"}
    assert got["1e60f"].becomes == got["1e61"].becomes == math.inf and got["1e-60f"].becomes == 0
    assert got["1e-60f"].line == 11 and got["1e-60f"].statement and got["1e60f"].statement is None
    assert got["1e-50"].inside is None and got["1e-66"].inside == "g" and "1e-60f at 11 is 0.0" == str(got["1e-60f"])


def test_no_constant_of_our_examples_is_lost():
    for name in ("plain", "adaptive", "floor", "struct"):
        assert flags.lost_constants(mapping.load(str(HERE / "examples" / name / "map.json"))["cfile"]) == []


def test_which_constants_are_on_the_path(tmp_path):
    """One in a statement counts where the statement is run; one in a condition, a return or a global always counts."""
    p = tmp_path / "k.c"
    p.write_text("""static const float eps = 1e-50f;
static const float other = 1e-51f;
float never(float x) { return x + 1e-52f; }
void entry(float x, float *out) {
    float a = x + eps;
    if (x > 0.0f) {
        a = a + 1e-53f;
    } else {
        a = a + 1e-54f;
    }
    if (x > 1e-55f) a = a + 1.0f;
    out[0] = a;
}
""")
    f = CFile(str(p))
    paths = f.extract_paths("entry")["paths"]
    seen = {frozenset(c.text for c in flags.on_path(f, "entry", q)) for q in paths}
    always = {"1e-50f", "1e-55f"}
    assert seen == {frozenset(always | {"1e-53f"}), frozenset(always | {"1e-54f"})}


def test_constant_parts_of_our_reading():
    t = Table()
    tiny, x = t.add("decimal", Fraction(1, 10**30), "float"), t.var("x", "float")
    lost = Path([], [], [], [t.add("+f", x, t.add("*f", tiny, tiny))])
    kept = Path([], [], [], [t.add("+f", x, t.add("-f", tiny, tiny))])  # exactly zero already
    assert len(flags.folded(t, lost)) == 1 and "*f" in flags.folded(t, lost)[0] and flags.folded(t, kept) == []
    big = Path([], [], [], [t.add("*f", x, t.add("decimal", Fraction(10**60), "float"))])
    assert len(flags.folded(t, big)) == 1
