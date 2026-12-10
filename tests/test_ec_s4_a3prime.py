"""EC s4 amendment A3' (frozen 2026-12-10): benchmark/ec_s4/ADDENDUM_READER_3.md, the draft reader in
benchmark/ec_s4/a3prime/reader and the A3' tripwire (a3prime/tripwire_a3.py). Toys only; no Julia; no key.

The draft reader has the frozen reader's module names, so every test here gets it from the `draft` fixture, which
loads it with sys.modules / sys.path swapped and restores both afterwards: the frozen reader's tests in the same
session keep the frozen modules."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
A3 = ROOT / "benchmark" / "ec_s4" / "a3prime"
FROZEN = ROOT / "benchmark" / "ec_s4" / "reader"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "draft_env", "run_toys")


@pytest.fixture(scope="module")
def draft():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(A3))
    try:
        import tripwire_a3 as TW
        import ec_check as C
        import ec_jl as J
        import ec_pm as PM
        import ec_reader as R
        import run_toys as RT
        assert Path(R.__file__).resolve().parent == A3 / "reader"
        yield SimpleNamespace(TW=TW, C=C, J=J, PM=PM, R=R, RT=RT)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


STRUCT = "struct CompressibleEulerEquations1D{RealT <: Real}\n    gamma::RealT\nend\n"
CONS2PRIM = """@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return SVector(rho, v1, p)
end
"""


def flux(hook="rho_ll"):
    return STRUCT + CONS2PRIM + f"""@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
    s_ll = {hook}
    beta_ll = 0.5 * s_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    rho_avg = 0.5 * (rho_ll + rho_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = 0.5 * v1_ll^2 + 0.5 * v1_rr^2
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg
    return SVector(f1, f2, f3)
end
"""


LN_MEAN = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end
"""


def check(d, files, reading="PRIMARY"):
    return d.C.check_key(files, "src/flux.jl", "euler1d", name="flux_toy", reading=reading, direction="orientation")


def judge(d, name, text, extra=None):
    return d.PM.judge(d.R.Source({"src/m.jl": text} | (extra or {})), name)


# ------------------------------------------------------------------------------------------------ the toys

def test_a3prime_toys_match_the_expectations_written_first(draft):
    manifest = json.loads((A3 / "reader" / "toys" / "a3prime" / "MANIFEST.json").read_text())["toys"]
    assert len(manifest) == 37          # 29 of the draft + 6 for condition C1 + 2 for C2
    bad = [(t["id"], r["checks"]) for t in manifest for r in [draft.RT.run_one(t)] if not r["pass"]]
    assert bad == []


def test_toy_tree_is_what_make_toys_writes(tmp_path):
    sys.path.insert(0, str(A3))
    try:
        import make_toys as MT
        MT.OUT = tmp_path / "a3prime"
        MT.write()
    finally:
        sys.path.remove(str(A3))
        sys.modules.pop("make_toys", None)
    have = {str(p.relative_to(A3 / "reader" / "toys" / "a3prime")): p.read_bytes()
            for p in (A3 / "reader" / "toys" / "a3prime").rglob("*") if p.is_file()}
    want = {str(p.relative_to(tmp_path / "a3prime")): p.read_bytes() for p in (tmp_path / "a3prime").rglob("*")
            if p.is_file()}
    assert have == want


# ------------------------------------------------------------------------------------- A3'-1: reductions M1-M3

@pytest.mark.parametrize("body,ok", [
    ("sqrt(x::Real) = Base.sqrt(x)", True),                                                    # M1
    ("sqrt(x::Real) = Base.sqrt(x + 0)", False),
    ("sqrt(x::Real) = Base.log(x)", False),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', True),      # M2
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", Float64, (Float64,), x)', False),              # not llvmcall
    ('sqrt(x::Float64) = ccall("llvm.exp.f64", llvmcall, Float64, (Float64,), x)', False),     # not whitelisted
    ('sqrt(x::Float64) = ccall("sqrt", llvmcall, Float64, (Float64,), x)', False),
    ("sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)", True),                     # M3
    ("sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x)", True),
    ("sqrt(x::Real) = 0 > x ? NaN : Base.sqrt(x)", True),
    ("sqrt(x::Real) = x >= 0 ? Base.sqrt(x) : NaN", True),
    ("sqrt(x::Real) = x <= 0 ? NaN : Base.sqrt(x)", False),       # x = 0 is in sqrt's domain: not decided
    ("sqrt(x::Real) = x > 0 ? Base.sqrt(x) : NaN", False),
    ("sqrt(x::Real) = x < 1 ? NaN : Base.sqrt(x)", False),        # not a comparison with zero
    ("sqrt(x::Real) = x < zero(x) ? NaN : 2 * Base.sqrt(x)", False),
    ("function sqrt(x::Real)\n    if x < 0\n        return NaN\n    end\n    return Base.sqrt(x)\nend", True),
    ("sqrt(x::Real, y) = Base.sqrt(x)", False),
    ("sqrt(x...) = Base.sqrt(x...)", False),                       # varargs: not read
])
def test_sqrt_reductions(draft, body, ok):
    j = judge(draft, "sqrt", body + "\n")
    assert j.ok is ok, (body, j.detail, j.failed)


@pytest.mark.parametrize("body,ok", [
    # C1: the intrinsic's suffix fixes T; ccall return type, argument tuple, parameter and return annotation are T
    ('sqrt(x::Float32) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)', True),
    ('sqrt(x::Float16) = ccall("llvm.sqrt.f16", llvmcall, Float16, (Float16,), x)', True),
    ('sqrt(x::Float64)::Float64 = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', True),
    ('sqrt(x::T) where {T <: Float64} = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', True),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f32", llvmcall, Float64, (Float64,), x)', False),     # suffix f32
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f32", llvmcall, Float32, (Float32,), x)', False),     # method Float64
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float32, (Float64,), x)', False),     # return type
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float32,), x)', False),     # argument tuple
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, Float64, x)', False),        # not a tuple
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64, Float64), x)', False),
    ('sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x, x)', False),  # extra argument
    ('sqrt(x::Real) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', False),        # method Real
    ('sqrt(x) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', False),              # unannotated
    ('sqrt(x::Float64)::Float32 = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', False),
    ('sqrt(x::Float64) = x < 0 ? NaN : ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', True),
    ('sqrt(x::Float64) = x < 0 ? NaN : ccall("llvm.sqrt.f32", llvmcall, Float64, (Float64,), x)', False),
])
def test_m2_suffix_must_match_the_type(draft, body, ok):
    j = judge(draft, "sqrt", body + "\n")
    assert j.ok is ok, (body, j.detail, j.failed)
    if not ok:
        assert j.code in ("operator overload", "type-specialised dispatch")


@pytest.mark.parametrize("body,ok", [
    ("log(x::Real) = x <= 0 ? NaN : Base.log(x)", True),          # log's domain is x > 0
    ("log(x::Real) = x > 0 ? Base.log(x) : NaN", True),
    ("log(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.log(x)", True),
    ('log(x::Float32) = ccall("llvm.log.f32", llvmcall, Float32, (Float32,), x)', True),
    ('log(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)', False),
    ("log(x::Real) = Base.log(2x) - Base.log(2)", False),
])
def test_log_reductions(draft, body, ok):
    assert judge(draft, "log", body + "\n").ok is ok, body


def test_other_names_reduce_by_base_forward_only(draft):
    assert judge(draft, "exp", "exp(x::Real) = Base.exp(x)\n").ok
    assert not judge(draft, "exp", "exp(x::Real) = x < 0 ? NaN : Base.exp(x)\n").ok      # no domain rule for exp
    assert judge(draft, "max", "max(a::Real, b::Real) = Base.max(a, b)\n").ok
    assert not judge(draft, "max", "max(a::Real, b::Real) = Base.max(b, a)\n").ok          # arguments in order only


def test_number_methods_must_all_reduce_and_r2_reason(draft):
    good = '@inline sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)\n'
    j = judge(draft, "sqrt", good + "@inline sqrt(x::Real) = 2 * Base.sqrt(x)\n")
    assert not j.ok and j.code == "type-specialised dispatch" and "sqrt(Real)" in j.detail
    j = judge(draft, "sqrt", "@inline sqrt(x::Real) = 2 * Base.sqrt(x)\n")
    assert not j.ok and j.code == "operator overload"
    j = judge(draft, "sqrt", good)
    assert j.ok and [m["signature"] for m in j.methods] == ["sqrt(Float64)"]


def test_methods_taking_no_number(draft):
    # module-local: excluded (listed), the number methods decide
    j = judge(draft, "sqrt", "sqrt(x::Real) = Base.sqrt(x)\nsqrt(v::MyVec) = MyVec(v.data)\n")
    assert j.ok and [e["signature"] for e in j.excluded] == ["sqrt(MyVec)"]
    # a module-local sqrt with no number method at all: a call is a MethodError
    assert not judge(draft, "sqrt", "sqrt(v::MyVec) = v\n").ok
    assert not judge(draft, "sqrt", "function sqrt end\n").ok
    # a Base extension for a non-number type keeps D8's refusal
    j = judge(draft, "sqrt", "struct Foo end\nBase.sqrt(a::Foo) = a\n")
    assert not j.ok and "extends Base.sqrt" in j.detail
    j = judge(draft, "sqrt", "import Base: sqrt\nstruct Foo end\nsqrt(a::Foo) = a\n")
    assert not j.ok


def test_base_forward_only_in_a_module_local_method(draft):
    # in a method added to Base.sqrt itself, Base.sqrt(x) calls that very method (Julia: stack overflow)
    assert not judge(draft, "sqrt", "Base.sqrt(x::Float64) = Base.sqrt(x)\n").ok
    assert not judge(draft, "sqrt", "import Base: sqrt\nsqrt(x::Float64) = Base.sqrt(x)\n").ok
    assert not judge(draft, "sqrt", "Base.sqrt(x::Float64) = x < 0 ? NaN : Base.sqrt(x)\n").ok
    assert judge(draft, "sqrt", 'Base.sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)\n').ok


@pytest.mark.parametrize("extra,ok", [
    ("", True),
    ("Base.:<(a::Float64, b::Int) = true\n", False),           # the guard's comparison, for numbers
    ("zero(x::Real) = one(x)\n", False),                        # the guard's zero
    ("struct Foo end\nBase.zero(::Foo) = Foo()\n", True),       # a zero for another type does not matter
    ("Base.:<(a::Foo, b::Foo) = true\nstruct Foo end\n", True),
])
def test_guard_needs_base_comparison_and_zero(draft, extra, ok):
    j = judge(draft, "sqrt", "sqrt(x::Real) = x < zero(x) ? NaN : Base.sqrt(x)\n" + extra)
    assert j.ok is ok, (extra, j.detail, j.failed)


@pytest.mark.parametrize("extra,ok", [
    ("", True),
    ("Base.:*(a::Float64, b::Float64) = a\n", False),
    ("Base.convert(::Type{Float64}, x::Real) = 1.0\n", True),   # Type{Float64} is no number argument
    ("Base.convert(T, x::Real) = 1.0\n", False),
    ("Base.isless(a::Real, b::Real) = true\n", False),
])
def test_log_mean_body_needs_base_arithmetic(draft, extra, ok):
    j = judge(draft, "ln_mean", SERIES.replace("EPS", "1.0e-6").replace("POLY", "2 + 2 * u / 3 + 2 * u * u / 5")
              + extra)
    assert j.ok is ok, (extra, j.detail, j.failed)


def test_a_definition_the_index_cannot_read_is_not_judged(draft):
    j = judge(draft, "sqrt", "let\n    global sqrt(x::Real) = 2 * Base.sqrt(x)\nend\nsqrt(x::Float64) = Base.sqrt(x)\n")
    assert not j.ok
    j = judge(draft, "sqrt", "if true\n    sqrt(x::Real) = 2 * Base.sqrt(x)\nend\n")
    assert not j.ok


# ------------------------------------------------------------------------------------- A3'-1: helpers M4, M5

SERIES = """@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < EPS
        return (x + y) / (POLY)
    end
    return (x - y) / log(x / y)
end
"""


@pytest.mark.parametrize("eps,poly,ok", [
    ("1.0e-6", "2 + 2 * u / 3 + 2 * u * u / 5", True),        # 3 terms, f^2 < 1e-6: bound ~1.4e-19
    ("1.0e-4", "2 + 2 * u / 3 + 2 * u * u / 5", False),       # 3 terms, f^2 < 1e-4: bound ~1.4e-13 > 2^-52
    ("1.0e-4", "2 + 2 * u / 3 + 2 * u * u / 5 + 2 * u * u * u / 7", True),
    ("0.25", "2 + 2 * u / 3 + 2 * u * u / 5", False),
    ("1.0e-6", "2 + 2 * u / 3 + 2 * u * u / 7", False),       # wrong coefficient
    ("1.0e-6", "2 + u / 3", False),
    ("1.0e-6", "2", False),                                    # one term: bound 1e-6 / 3
    ("1.0e-6", "2 * (1 + u / 3 + u * u / 5)", True),           # the same polynomial, written otherwise
])
def test_series_branch(draft, eps, poly, ok):
    j = judge(draft, "ln_mean", SERIES.replace("EPS", eps).replace("POLY", poly))
    assert j.ok is ok, (eps, poly, j.detail)


@pytest.mark.parametrize("text,ok", [
    ("ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n", True),
    ("ln_mean(x, y) = y == x ? (x + y) / 2 : (y - x) / log(y / x)\n", True),
    ("ln_mean(x, y) = x == y ? 2 * x : (x - y) / log(x / y)\n", False),
    ("ln_mean(x, y) = (x - y) / log(x / y)\n", False),                        # 0/0 at x = y
    ("ln_mean(x, y) = (x + y) / 2\n", False),
    ("ln_mean(x, y) = x == y ? x : (x - y) / (log(x) - log(y))\n", True),
    ("ln_mean(x, y) = x == y ? x : (x * x - y * y) / log(x / y)\n", False),
    ("ln_mean(x, y) = x < y ? (y - x) / log(y / x) : (x - y) / log(x / y)\n", False),   # x == y not covered
    ("function ln_mean(x, y)\n    return x == y ? x : (x - y) / log(x / y)\nend\n", True),
])
def test_ln_mean_bodies(draft, text, ok):
    assert judge(draft, "ln_mean", text).ok is ok, text


def test_inv_ln_mean_body(draft):
    assert judge(draft, "inv_ln_mean", "inv_ln_mean(x, y) = x == y ? 1 / x : log(x / y) / (x - y)\n").ok
    assert not judge(draft, "inv_ln_mean", "inv_ln_mean(x, y) = x == y ? x : log(x / y) / (x - y)\n").ok
    assert not judge(draft, "inv_ln_mean", "inv_ln_mean(x, y) = x == y ? 1 / x : (x - y) / log(x / y)\n").ok


def test_promote_forward(draft):
    fwd = "ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)\n"
    tgt = "ln_mean(x::T, y::T) where {T <: Real} = x == y ? x : (x - y) / log(x / y)\n"
    assert judge(draft, "ln_mean", fwd + tgt).ok
    assert not judge(draft, "ln_mean", fwd).ok                                    # forwards only
    assert not judge(draft, "ln_mean", "ln_mean(x::Real, y::Real) = ln_mean(promote(y, x)...)\n" + tgt).ok
    assert not judge(draft, "ln_mean", fwd + "ln_mean(x::T, y::T) where {T <: Real} = (x + y) / 2\n").ok


def test_helper_uses_the_package_log(draft):
    base = "ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n"
    assert judge(draft, "ln_mean", base + "log(x::Real) = Base.log(x)\n").ok
    assert not judge(draft, "ln_mean", base + "log(x::Real) = 2 * Base.log(x)\n").ok


def test_no_name_trust_for_helpers(draft):
    # H1 read ln_mean by name; A3' needs a body
    j = judge(draft, "ln_mean", "x = 1\n")
    assert not j.ok and j.code == "external call"
    r = check(draft, {"src/flux.jl": flux(), "src/math.jl": "ln_mean(x, y) = (x + y) / 2\n"})
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "operator overload: ln_mean"
    refused = r["certificate"]["static"]["package_math_refused"]
    assert refused and refused[0]["name"] == "ln_mean"


def test_accepted_reading_is_tagged_and_listed(draft):
    r = check(draft, {"src/flux.jl": flux("sqrt(rho_ll * rho_ll)"), "src/math.jl": LN_MEAN +
                      "sqrt(x::Real) = x < zero(x) ? oftype(x, NaN) : Base.sqrt(x)\n"})
    assert r["verdict"] == "VERIFIED" and "overload:package-math" in r["tags"]
    pm = {x["name"]: x for x in r["certificate"]["static"]["package_math"]}
    assert set(pm) == {"sqrt", "ln_mean"}
    assert pm["sqrt"]["methods"][0]["loc"] == "src/math.jl:9" and "x >= 0" in pm["sqrt"]["methods"][0]["how"]
    assert r["certificate"]["pm_sentence"]


# ------------------------------------------------------------------------------------- A3'-1: unused names

def test_unused_module_local_r08_name(draft):
    maxdef = "@inline max(args...) = @fastmath max(args...)\n"
    r = check(draft, {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + maxdef})
    assert r["verdict"] == "VERIFIED"
    assert [u["name"] for u in r["certificate"]["static"]["overloads_unused"]] == ["max"]
    r = check(draft, {"src/flux.jl": flux("max(rho_ll, rho_ll)"), "src/math.jl": LN_MEAN + maxdef})
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "operator overload: max"
    # imported from Base: an extension, judged as used
    r = check(draft, {"src/flux.jl": flux(), "src/math.jl": "import Base: max\n" + LN_MEAN +
                      "max(a::Real, b::Real) = a\n"})
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "operator overload: max"
    # not an R0.8 name: no exemption
    r = check(draft, {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "inv(x::Real) = 2 / x\n"})
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "operator overload: inv"


def test_non_math_overloads_still_refuse(draft):
    for d in ("Base.:*(a::Float64, b::Float64) = a\n", "Base.getproperty(a::Foo, s::Symbol) = 1.0\n",
              "Base.convert(::Type{Float64}, x::Int) = 1.0\n", "promote(a, b) = (a, b)\n"):
        r = check(draft, {"src/flux.jl": flux(), "src/math.jl": LN_MEAN + "struct Foo end\n" + d})
        assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "operator overload", d


# ------------------------------------------------------------------------------------- A3'-2: preferences

def test_preference_settings(draft):
    J = draft.J
    files = {"src/P.jl": 'const _P_A = @load_preference("a", "x")\nconst _P_B = @load_preference("b", true)\n'
                         'const _P_C = @load_preference("c", "y")\nconst _P_C = 2\n'
                         'const _P_D = get(ENV, "D", "x")\n'}
    p = J.preference_settings(files)
    assert p == {"_P_A": {"setting": "a", "value": "x", "where": "src/P.jl:1"},
                 "_P_B": {"setting": "b", "value": True, "where": "src/P.jl:2"}}


@pytest.mark.parametrize("cond,selected", [
    ('_P_A == "x"', 0), ('_P_A == "z"', 1), ('_P_A != "x"', 1), ("_P_B", 0), ("!_P_B", 1),
    ('Pkg._P_A == "x"', 0), ('_P_D == "x"', None), ('VERSION >= v"1.9"', None), ('_P_A == "x" && true', None),
])
def test_static_if_decisions(draft, cond, selected):
    J = draft.J
    prefs = J.preference_settings({"a.jl": 'const _P_A = @load_preference("a", "x")\n'
                                           'const _P_B = @load_preference("b", true)\n'})
    src = f"@static if {cond}\n    f(x) = 1\nelse\n    f(x) = 2\nend\n"
    fx = J.index_file("m.jl", src, prefs)
    rec = fx.static_ifs[0]
    assert rec["selected"] == selected, rec
    if selected is None:
        assert fx.functions == [] and rec["why"]
    else:
        assert len(fx.functions) == 1 and fx.functions[0].line == 2 + 2 * selected


def test_static_if_elseif_chain_and_no_branch(draft):
    J = draft.J
    prefs = J.preference_settings({"a.jl": 'const _P = @load_preference("k", "b")\n'})
    src = '@static if _P == "a"\n    f(x) = 1\nelseif _P == "b"\n    f(x) = 2\nelse\n    f(x) = 3\nend\n'
    fx = J.index_file("m.jl", src, prefs)
    assert fx.static_ifs[0]["selected"] == 1 and [f.line for f in fx.functions] == [4]
    fx = J.index_file("m.jl", '@static if _P == "z"\n    f(x) = 1\nend\n', prefs)
    assert fx.static_ifs[0]["selected"] == -1 and fx.functions == []


def test_dead_branch_is_not_hidden_and_is_listed(draft):
    files = {"src/P.jl": 'const _P = @load_preference("sqrt", "good")\n', "src/flux.jl": flux("sqrt(rho_ll * rho_ll)"),
             "src/math.jl": LN_MEAN + '@static if _P == "good"\n    sqrt(x::Real) = Base.sqrt(x)\nelse\n'
                                      '    sqrt(x::Real) = 2 * Base.sqrt(x)\nend\n'}
    r = check(draft, files)
    assert r["verdict"] == "VERIFIED"
    assert r["certificate"]["preference_settings"] == [{"setting": "sqrt", "value": "good", "constant": "_P",
                                                        "where": "src/P.jl:1"}]
    dead = r["certificate"]["static"]["preference_dead"]
    assert [(d["name"], d["loc"], d["branch"]) for d in dead] == [("sqrt", "src/math.jl:12", "else")]


# ------------------------------------------------------------------------------------- A3'-4: the tripwire

def test_tripwire_ext_device_override_and_cpu_override(draft):
    TW = draft.TW
    src = {"src/math.jl": "sqrt(x::Real) = Base.sqrt(x)\n"}
    dev = {"ext/G.jl": "module G\nimport T\n@device_override T.sqrt(x::Float64) = ccall(\"x\", llvmcall, "
                       "Cdouble, (Cdouble,), x)\nend\n"}
    t = TW.judge_package(src, dev)
    assert t["a2_fired"] and not t["fired"]
    assert t["scope_line"] == "covers CPU dispatch; extension overrides in ext/G.jl are not read"
    cpu = {"ext/G.jl": "module G\nimport T\nT.sqrt(x::Float64) = 2.0 * Base.sqrt(x)\nend\n"}
    t = TW.judge_package(src, cpu)
    assert t["fired"] and t["remaining"][0]["where"] == "ext/G.jl:3" and t["scope_line"] is None
    ok_cpu = {"ext/G.jl": "module G\nimport T\nT.sqrt(x::Float64) = Base.sqrt(x)\nend\n"}
    assert not TW.judge_package(src, ok_cpu)["fired"]
    # with no module-local sqrt in the package, T.sqrt IS Base.sqrt: the forward calls itself
    assert TW.judge_package({"src/m.jl": "f(x) = x\n"}, ok_cpu)["fired"]


def test_tripwire_never_discharges_operators_or_unparsed(draft):
    TW = draft.TW
    for text in ("Base.:*(a::Float64, b::Float64) = a * 1\n", "Base.:+(a::Real, b::Real) = Base.:+(a, b)\n",
                 "@eval Base.$op(a::Real, b::Real) = a\n", "Base.sqrt(x::Float64, (a, b)) = x\n"):
        t = TW.judge_package({"src/m.jl": text})
        assert t["a2_fired"] and t["fired"], text


def test_tripwire_preferences(draft):
    TW = draft.TW
    pref = 'const _P = @load_preference("sqrt", "{D}")\n'
    block = '@static if _P == "good"\n    sqrt(x::Real) = Base.sqrt(x)\nelse\n    sqrt(x::Real) = 2 * Base.sqrt(x)\nend\n'
    t = TW.judge_package({"src/P.jl": pref.replace("{D}", "good"), "src/m.jl": block})
    assert not t["fired"] and t["preference_settings"][0]["value"] == "good"
    assert TW.judge_package({"src/P.jl": pref.replace("{D}", "bad"), "src/m.jl": block})["fired"]
    t = TW.judge_package({"src/P.jl": 'const _P = get(ENV, "S", "good")\n', "src/m.jl": block})
    assert t["fired"] and "not decided" in t["remaining"][0]["a3"]


def test_combine_puts_the_tripwire_first(draft):
    TW = draft.TW
    tw = {"fired": True, "remaining": [{"name": "sqrt", "where": "src/m.jl:1", "a3": "x"}], "tags": [],
          "scope_line": None}
    r = {"verdict": "VERIFIED", "reason": None, "tags": ["helper:math"], "certificate": {"reason_code": None}}
    c = TW.combine(tw, r)
    assert c["verdict"] == "UNKNOWN" and c["reason_code"] == "package-level overload"
    tw = {"fired": False, "remaining": [], "tags": ["overload:package-math"], "scope_line": "covers CPU dispatch; z"}
    c = TW.combine(tw, r)
    assert c["verdict"] == "VERIFIED" and c["tags"] == ["helper:math", "overload:package-math"]
    assert c["verdict_text"].endswith("; covers CPU dispatch; z")


# ------------------------------------------------------------------------------------- C2: scope in the verdict

def test_scope_lines_series_intrinsic_preference(draft):
    PM = draft.PM
    j = judge(draft, "ln_mean", SERIES.replace("EPS", "1.0e-4")
              .replace("POLY", "2 + 2 * u / 3 + 2 * u * u / 5 + 2 * u * u * u / 7"))
    s = judge(draft, "sqrt", 'sqrt(x::Float64) = x < 0 ? NaN : ccall("llvm.sqrt.f64", llvmcall, Float64, '
                             '(Float64,), x)\n')
    assert j.ok and s.ok
    lines = PM.scope_lines([j.as_json(), s.as_json()], [{"setting": "b", "value": True}, {"setting": "a",
                                                                                         "value": "x"}])
    assert lines == ["ln_mean read as the exact log mean; the source's series differs by <= 1.11e-17 (relative)",
                     "trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt",
                     "under the package default preferences: a=x, b=true"]
    # an x == y helper is exact: no line; M1 / M3 need no line
    e = judge(draft, "ln_mean", "ln_mean(x, y) = x == y ? x : (x - y) / log(x / y)\n")
    b = judge(draft, "sqrt", "sqrt(x::Real) = x < 0 ? NaN : Base.sqrt(x)\n")
    assert e.ok and b.ok and PM.scope_lines([e.as_json(), b.as_json()], []) == []


def test_scope_lines_reach_the_verdict_text(draft):
    files = {"src/flux.jl": flux("sqrt(rho_ll * rho_ll)"), "src/math.jl": LN_MEAN +
             'sqrt(x::Float64) = ccall("llvm.sqrt.f64", llvmcall, Float64, (Float64,), x)\n'}
    tw = draft.TW.judge_package(files)
    r = check(draft, files)
    c = draft.TW.combine(tw, r)
    assert c["verdict"] == "VERIFIED"
    want = ["ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)",
            "trusts LLVM intrinsic llvm.sqrt.f64 = IEEE sqrt"]
    assert c["scope_assumptions"] == want and r["certificate"]["scope_assumptions"] == want
    assert c["verdict_text"].endswith("; " + "; ".join(want))


# ------------------------------------------------------------------------------------- A3'-5: parser fixes

def test_bare_declaration_is_not_hidden(draft):
    J = draft.J
    assert J.definition_names("function cons2prim end\n") == ({}, {})
    assert J.definition_names("function cons2prim\nend\n") == ({}, {})
    assert J.definition_names("function cons2prim(u) u end\n")[0] == {"cons2prim": 1}
    fx = J.index_file("e.jl", "function cons2prim\nend\n")
    assert fx.functions == [] and fx.other == [(1, "function")]


def test_struct_supertype_on_the_next_line(draft):
    J = draft.J
    fx = J.index_file("e.jl", "abstract type A{N} <:\n    B{N} end\nstruct S{T <: Real} <:\n       A{1}\n"
                              "    gamma::T  # comment\n    function S(g)\n        return new{typeof(g)}(g)\n"
                              "    end\nend\n")
    assert fx.abstract == {"A": "B"}
    s = fx.structs[0]
    assert (s.name, s.supertype, s.fields, s.unread) == ("S", "A", [("gamma", "T")], [])


def test_promote_is_read(draft):
    hook = "promote(rho_ll, 2)[1]"
    r = check(draft, {"src/flux.jl": flux(hook), "src/math.jl": LN_MEAN})
    assert r["certificate"]["reason"] is None or "promote" not in r["certificate"]["reason"]
    body = flux().replace("    s_ll = rho_ll\n", "    s_ll, two = promote(rho_ll, 2)\n")
    assert check(draft, {"src/flux.jl": body, "src/math.jl": LN_MEAN})["verdict"] == "VERIFIED"
    body = flux().replace("    s_ll = rho_ll\n", "    s_ll, two = promote(rho_ll, u_ll)\n")
    r = check(draft, {"src/flux.jl": body, "src/math.jl": LN_MEAN})
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "unparsed: promote of a non-scalar"


# ------------------------------------------------------------------------------------- the freeze, history kept

A3_TREE = "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"     # ADDENDUM_READER_3.md B2 Freeze line


def test_a3prime_is_frozen_and_pinned(draft):
    # changed 2026-12-10 at the A3' freeze (was: the frozen reader and its pin untouched, A3' not pinned)
    TW = draft.TW
    assert TW.A2.files_tree_hash(FROZEN) == A3_TREE                    # the frozen reader is the reviewed draft
    assert TW.A2.files_tree_hash(A3 / "reader") == A3_TREE             # and the draft copy is the same tree
    pin = TW.A2.enforced_pin()
    assert (pin.addendum, pin.tree) == ("benchmark/ec_s4/ADDENDUM_READER_3.md", A3_TREE)
    # the earlier pins are still checked (sha256 + one Freeze line each); the run-13 reader stays in git history
    trees = [p.tree for p in TW.A2.addendum_pins()]
    assert "ad8d00613b9ec0cf799cd4788fedfffb4334794b" in trees and trees[-1] == A3_TREE
    assert TW.A2.check_reader_tree(quiet=True) == A3_TREE
    assert Path(TW.A2.J.__file__).resolve().parent == FROZEN          # A2 scans with the frozen ec_jl


def test_draft_keeps_r0(draft):
    R = draft.R
    assert [r for r, _, _ in R.R0_ORDER] == [f"R0.{i}" for i in range(1, 19)]

