"""v5 S2 (benchmark/ec_s4/v5): the typed-IR translator. Synthetic IR per allowlisted op and per refusal; the
:boundscheck rule both ways; throw paths; the 13 Trixi keys translated and compared, as exact real expressions, with
v4's reading of them (rebuilt from run 14's certificates); the dev-set table regenerates; the verdict plumbing; and
(Julia only) a fresh Julia 1.13.4 export reproduces the committed one."""
from __future__ import annotations

import json
import struct
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V5 = ROOT / "benchmark" / "ec_s4" / "v5"
_PATH_BEFORE = list(sys.path)
_MODS_BEFORE = set(sys.modules)
sys.path.insert(0, str(V5))

import compare_v4 as CV  # noqa: E402
import export_ir as E  # noqa: E402
import inventory113_report as IR  # noqa: E402
import prove as P  # noqa: E402
import s2 as S2  # noqa: E402
import s2_report as SR  # noqa: E402
import translate as T  # noqa: E402
import verdict as V  # noqa: E402
from ec_poly import RF, rf_equal  # noqa: E402

# Leave no trace for other test modules: the v4 reader's modules (ec_jl, ec_reader, ...) and the spike's are imported
# by name elsewhere, under their own sys.path set-ups (tests/test_ec_s4_v4*.py check where they come from). The
# modules above keep their own references.
sys.path[:] = _PATH_BEFORE
for _m in set(sys.modules) - _MODS_BEFORE:
    _f = getattr(sys.modules[_m], "__file__", None) or ""
    if "/benchmark/ec_s4/" in _f:
        del sys.modules[_m]

# ------------------------------------------------------------------------------------------------ synthetic IR
def F(v: float):
    return ["f64", "0x" + struct.pack(">d", v).hex()]


def S(i):
    return ["ssa", i]


def A_(n):
    return ["arg", n]


def st(op, type="Float64", concrete=True, bottom=False, **kw):
    return dict(op=op, type=type, concrete=concrete, bottom=bottom, **kw)


def ic(name, *args, type="Float64"):
    return st("call", type, f=["intrinsic", name], args=list(args))


def bi(name, *args, type="Float64"):
    return st("call", type, f=["builtin", name], args=list(args))


def ret(x):
    return st("return", "Any", concrete=False, val=x)


def ci(code, argtypes=("Float64", "Float64", "Float64"), mutable=()):
    at = ["typeof(f)"] + list(argtypes)
    return {"argtypes": at, "argconcrete": [True] * len(at),
            "argmutable": [i in mutable for i in range(len(at))], "rettype": "Float64", "code": code}


def ctx(**kw):
    return T.new_ctx({"methods": kw.pop("methods", {})}, **kw)


def run(code, *args, c=None, argtypes=None, **kw):
    c = c or ctx(**kw)
    env = {("arg", 1): ("self",)}
    for k, a in enumerate(args, 2):
        env[("arg", k)] = a
    at = argtypes or ["Float64"] * len(args)
    return c, T.run(c, ci(code, at), env, "t", 0, None)


def atoms(c, *names):
    return [T.keep(c, c.A.atom(n)) for n in names]


def one_value(out):
    assert len(out) == 1 and out[0][0] == "value", out
    return out[0][1]


# ------------------------------------------------------------------------------------------------ allowed ops
@pytest.mark.parametrize("name,expect", [
    ("add_float", lambda x, y: x + y), ("sub_float", lambda x, y: x - y), ("mul_float", lambda x, y: x * y),
    ("div_float", lambda x, y: x / y)])
def test_binary_arith(name, expect):
    c = ctx()
    x, y = atoms(c, "rho_L", "p_L")
    c, out = run([ic(name, A_(2), A_(3)), ret(S(1))], x, y, c=c)
    assert rf_equal(one_value(out).rf, expect(RF.atom("rho_L"), RF.atom("p_L")))
    assert c.stats[name] == 1


def test_neg():
    c = ctx()
    (x,) = atoms(c, "w1_L")
    c, out = run([ic("neg_float", A_(2)), ret(S(1))], x, c=c)
    assert rf_equal(one_value(out).rf, -RF.atom("w1_L"))


def test_muladd_fused_and_unfused_readings_are_the_same_real():
    c = ctx()
    x, y, z = atoms(c, "w1_L", "rho_L", "p_L")
    _, fused = run([ic("muladd_float", A_(2), A_(3), A_(4)), ret(S(1))], x, y, z, c=c)
    _, unfused = run([ic("mul_float", A_(2), A_(3)), ic("add_float", S(1), A_(4)), ret(S(2))], x, y, z, c=c)
    assert rf_equal(one_value(fused).rf, one_value(unfused).rf)
    assert rf_equal(one_value(fused).rf, RF.atom("w1_L") * RF.atom("rho_L") + RF.atom("p_L"))


def test_sqrt_of_a_positive_monomial():
    c = ctx()
    (x,) = atoms(c, "rho_L")
    c, out = run([ic("mul_float", A_(2), A_(2)), ic("sqrt_llvm", S(1)), ret(S(2))], x, c=c)
    assert rf_equal(one_value(out).rf, RF.atom("rho_L"))
    assert not c.limits


def test_literal_is_the_exact_binary_value():
    c = ctx()
    (x,) = atoms(c, "rho_L")
    c, out = run([ic("mul_float", A_(2), F(0.1)), ret(S(1))], x, c=c)
    v = one_value(out).rf
    assert rf_equal(v, RF.atom("rho_L") * RF.const(Fraction(0.1)))
    assert not rf_equal(v, RF.atom("rho_L") * RF.const(Fraction(1, 10)))


def test_nonfinite_literal_refused():
    with pytest.raises(T.Refuse) as e:
        run([ic("add_float", A_(2), F(float("inf"))), ret(S(1))], ctx().A.const(1))
    assert e.value.cat == "literal"


def test_comparison_undecided_gives_two_paths_with_the_real_predicate():
    c = ctx()
    x, y = atoms(c, "w1_L", "w1_R")
    code = [ic("lt_float", A_(2), A_(3), type="Bool"), st("gotoifnot", "Any", False, cond=S(1), dest=4),
            ret(A_(2)), ret(A_(3))]
    c, out = run(code, x, y, c=c)
    assert [o[0] for o in out] == ["value", "value"]
    truths = sorted(o[2][0][3] for o in out)
    assert truths == [False, True]
    assert c.stats["lt_float"] == 1 and c.stats["GotoIfNot (both sides)"] == 1


@pytest.mark.parametrize("op,want", [("lt_float", 3), ("le_float", 3), ("eq_float", 4), ("ne_float", 3)])
def test_comparison_decided_by_positivity(op, want):
    c = ctx()
    (x,) = atoms(c, "rho_L")
    code = [ic(op, F(0.0), A_(2), type="Bool"), st("gotoifnot", "Any", False, cond=S(1), dest=4),
            ret(F(1.0)), ret(F(2.0))]
    c, out = run(code, x, c=c)
    v = one_value(out)
    assert v.rf.const_value() == (1 if want == 3 else 2)


def test_phi_and_goto():
    c = ctx()
    x, y = atoms(c, "w1_L", "w1_R")
    code = [ic("lt_float", A_(2), A_(3), type="Bool"), st("gotoifnot", "Any", False, cond=S(1), dest=5),
            ic("add_float", A_(2), F(1.0)), st("goto", "Any", False, dest=6), ic("sub_float", A_(3), F(1.0)),
            st("phi", edges=[4, 5], values=[S(3), S(5)]), ret(S(6))]
    c, out = run(code, x, y, c=c)
    got = sorted((o[2][0][3], str(o[1].rf)) for o in out)
    assert rf_equal(next(o[1] for o in out if o[2][0][3]).rf, RF.atom("w1_L") + RF.const(1))
    assert rf_equal(next(o[1] for o in out if not o[2][0][3]).rf, RF.atom("w1_R") - RF.const(1))
    assert len(got) == 2


def test_backward_jump_refused():
    with pytest.raises(T.Refuse) as e:
        run([st("nop", "Nothing"), st("goto", "Any", False, dest=1)])
    assert e.value.cat == "loop"


def _svec_args(c, n=3):
    xs = atoms(c, *[f"a{i}" for i in range(n)])
    return ("svec", xs)


def test_getfield_svector_data_and_tuple_flags():
    c = ctx()
    sv = _svec_args(c)
    code = [bi("getfield", A_(2), ["sym", "data"], type="Tuple{Float64, Float64, Float64}"),
            st("boundscheck", "Bool", args=[["bool", True]]),
            bi("getfield", S(1), ["int", 2], S(2)),             # 1.13: flag = a :boundscheck statement
            bi("getfield", S(1), ["int", 3], ["bool", True]),   # 1.10: literal flag
            bi("getfield", S(1), ["int", 1]),                   # no flag
            ret(S(3))]
    c, out = run(code, sv, c=c, argtypes=["SVector{3, Float64}"])
    assert rf_equal(one_value(out).rf, RF.atom("a1"))
    assert c.stats["getfield tuple[literal] flag :boundscheck"] == 1
    assert c.stats["getfield tuple[literal] flag Bool literal"] == 1


def test_boundscheck_out_of_range_literal_refused():
    c = ctx()
    code = [bi("getfield", A_(2), ["sym", "data"], type="Tuple{Float64, Float64, Float64}"),
            st("boundscheck", "Bool", args=[["bool", True]]), bi("getfield", S(1), ["int", 4], S(2)), ret(S(3))]
    with pytest.raises(T.Refuse) as e:
        run(code, _svec_args(c), c=c, argtypes=["SVector{3, Float64}"])
    assert e.value.cat == "tuple index" and "out of range" in e.value.detail


def test_boundscheck_non_literal_index_refused():
    """An index that is a value (here the Int orientation), even one in range at run time: the translator cannot
    show the elided check would pass, so the read is refused."""
    c = ctx()
    code = [bi("getfield", A_(2), ["sym", "data"], type="Tuple{Float64, Float64, Float64}"),
            st("boundscheck", "Bool", args=[["bool", True]]), bi("getfield", S(1), A_(3), S(2)), ret(S(3))]
    with pytest.raises(T.Refuse) as e:
        run(code, _svec_args(c), ("int", 1), c=c, argtypes=["SVector{3, Float64}", "Int64"])
    assert e.value.cat == "tuple index" and "non-literal" in e.value.detail


def test_boundscheck_flag_used_elsewhere_refused():
    with pytest.raises(T.Refuse) as e:
        run([st("boundscheck", "Bool", args=[["bool", True]]), st("gotoifnot", "Any", False, cond=S(1), dest=3),
             ret(F(1.0))])
    assert e.value.cat == "branch"


def test_getfield_flag_not_a_boundscheck_refused():
    c = ctx()
    code = [bi("getfield", A_(2), ["sym", "data"], type="Tuple{Float64, Float64, Float64}"),
            ic("lt_float", F(0.0), F(1.0), type="Bool"), bi("getfield", S(1), ["int", 1], S(2)), ret(S(3))]
    with pytest.raises(T.Refuse) as e:
        run(code, _svec_args(c), c=c, argtypes=["SVector{3, Float64}"])
    assert e.value.cat == "tuple index"


def test_equations_field_and_tuple_and_new_svector():
    c = ctx()
    g = T.keep(c, c.A.gamma())
    eqv = ("eq", {"gamma": g})
    code = [bi("getfield", A_(2), ["sym", "gamma"]), bi("tuple", S(1), F(0.5), type="Tuple{Float64, Float64}"),
            st("new", "SVector{2, Float64}", mutable=False, args=[S(2)]), ret(S(3))]
    c, out = run(code, eqv, c=c, argtypes=["Eq{Float64}"])
    v = one_value(out)
    assert v[0] == "svec" and rf_equal(v[1][0].rf, RF.atom("G") + RF.const(1))


def test_equations_field_unknown_refused():
    c = ctx()
    with pytest.raises(T.Refuse):
        run([bi("getfield", A_(2), ["sym", "kappa"]), ret(S(1))], ("eq", {}), c=c, argtypes=["Eq{Float64}"])


def test_triple_equals_against_literal():
    code = [bi("===", A_(2), ["int", 2], type="Bool"), st("gotoifnot", "Any", False, cond=S(1), dest=4),
            ret(F(1.0)), ret(F(2.0))]
    _, out = run(code, ("int", 2), argtypes=["Int64"])
    assert one_value(out).rf.const_value() == 1
    _, out = run(code, ("int", 1), argtypes=["Int64"])
    assert one_value(out).rf.const_value() == 2


def test_triple_equals_on_floats_refused():
    c = ctx()
    with pytest.raises(T.Refuse):
        run([bi("===", A_(2), F(1.0), type="Bool"), ret(F(1.0))], c.A.const(1), c=c)


@pytest.mark.parametrize("name", [["str", "llvm.log.f64"], ["tuple_expr", ["str", "llvm.log.f64"]],
                                  ["tuple", ["str", "llvm.log.f64"]]])
def test_llvm_log_both_spellings(name):
    c = ctx()
    x, y = atoms(c, "rho_L", "rho_R")
    code = [ic("div_float", A_(2), A_(3)),
            st("foreigncall", name=name, cc=":llvmcall", rt="Float64", argtypes=["Float64"], args=[S(1)]), ret(S(2))]
    c, out = run(code, x, y, c=c)
    assert rf_equal(one_value(out).rf, RF.atom("lam(rho_L)") - RF.atom("lam(rho_R)"))


def test_log_of_a_value_not_shown_positive_is_a_prover_limit():
    c = ctx()
    (x,) = atoms(c, "w1_L")
    code = [st("foreigncall", name=["str", "llvm.log.f64"], cc=":llvmcall", rt="Float64", argtypes=["Float64"],
               args=[A_(2)]), ret(S(1))]
    c, _ = run(code, x, c=c)
    assert any("not shown positive" in m for m in c.limits)


def _invoke(mod, name, target, *args, bottom=False, type="Float64"):
    return st("invoke", "Union{}" if bottom else type, concrete=not bottom, bottom=bottom, module=mod, name=name,
              target=target, args=list(args))


def test_base_math__log_invoke():
    c = ctx()
    (x,) = atoms(c, "p_L")
    code = [_invoke("Base.Math", "_log", "Base.Math._log Tuple{...}", A_(2), ["value", "Val{:ℯ}", "Val{:ℯ}()"],
                    ["sym", "log"]), ret(S(1))]
    c, out = run(code, x, c=c)
    assert rf_equal(one_value(out).rf, RF.atom("lam(p_L)"))


def test_base_math_log_113_spelling_on_by_default_since_s2b():
    """S2 had base_log_113 off by default (refused) and, when on, a throw path for an argument not shown positive.
    Since S2b (prereg 20261212T120849Z part 1) it is on by default and such an argument is refused."""
    target = "Base.Math.log Tuple{typeof(log), Float64}"
    code = [_invoke("Base.Math", "log", target, A_(2)), ret(S(1))]
    c = ctx(base_log_113=False)
    (x,) = atoms(c, "p_L")
    with pytest.raises(T.Refuse) as e:
        run(code, x, c=c)
    assert e.value.cat == "invoke"
    c = ctx()
    (x,) = atoms(c, "p_L")
    c, out = run(code, x, c=c)
    assert rf_equal(one_value(out).rf, RF.atom("lam(p_L)"))
    c = ctx()
    (w,) = atoms(c, "w1_L")
    with pytest.raises(T.Refuse) as e:
        run(code, w, c=c)                  # its DomainError guard is not proved unreachable
    assert "DomainError guard not proved unreachable" in e.value.detail


def test_invoke_of_a_translatable_body():
    body = ci([ic("mul_float", A_(2), A_(2)), ret(S(1))], ["Float64"])
    c = ctx(methods={"M.sq Tuple{typeof(sq), Float64}": body})
    (x,) = atoms(c, "w1_L")
    c, out = run([_invoke("M", "sq", "M.sq Tuple{typeof(sq), Float64}", A_(2)), ret(S(1))], x, c=c)
    assert rf_equal(one_value(out).rf, RF.atom("w1_L") * RF.atom("w1_L"))


# ------------------------------------------------------------------------------------------------ refusals
@pytest.mark.parametrize("code,cat", [
    ([ic("fma_float", A_(2), A_(2), A_(2)), ret(S(1))], "intrinsic"),
    ([ic("add_float_fast", A_(2), A_(2)), ret(S(1))], "intrinsic"),
    ([ic("fptrunc", ["global", "Core.Float32"], A_(2), type="Float32"), ret(S(1))], "intrinsic"),
    ([ic("sitofp", ["value", "DataType", "Float64"], ["int", 3]), ret(S(1))], "intrinsic"),
    ([ic("add_float", A_(2), ["int", 1]), ret(S(1))], "operand"),
    ([st("call", "Float64", f=["global", "Main.ToyPkg.helper"], args=[A_(2)]), ret(S(1))], "dynamic call"),
    ([st("global", "Float64", name="Main.ToyPkg.half"), ret(S(1))], "global"),
    ([ic("add_float", A_(2), A_(2), type="Any") | {"concrete": False}, ret(S(1))], "non-concrete"),
    ([st("foreigncall", name=["sym", "sin"], cc=":ccall", rt="Float64", argtypes=["Float64"], args=[A_(2)]),
      ret(S(1))], "foreigncall"),
    ([st("foreigncall", name=["str", "llvm.exp.f64"], cc=":llvmcall", rt="Float64", argtypes=["Float64"],
         args=[A_(2)]), ret(S(1))], "foreigncall"),
    ([bi("tuple", A_(2), type="Tuple{Float64}"), st("new", "Foo", mutable=True, args=[S(1)]), ret(S(2))], "new"),
    ([bi("tuple", A_(2), type="Tuple{Float64}"), st("new", "NamedTuple{(:a,), Tuple{Float64}}", mutable=False,
                                                   args=[S(1)]), ret(S(2))], "new"),
    ([bi("ifelse", ["bool", True], A_(2), A_(2)), ret(S(1))], "builtin"),
    ([_invoke("Base", "fma_emulated", "Base.fma_emulated Tuple{...}", A_(2), A_(2), A_(2)), ret(S(1))], "invoke"),
    ([st("pi", val=A_(2)), ret(S(1))], "statement"),
    ([st("expr", "Any", False, head="enter", args=[]), ret(A_(2))], "statement"),
])
def test_refusals(code, cat):
    c = ctx()
    (x,) = atoms(c, "rho_L")
    with pytest.raises(T.Refuse) as e:
        run(code, x, c=c)
    assert e.value.cat == cat, str(e.value)
    assert e.value.where.startswith("t stmt")          # the offending statement is named


def test_mutable_argument_refused():
    c = ctx()
    with pytest.raises(T.Refuse) as e:
        T.run(c, ci([ret(A_(2))], ["Eq"], mutable=(1,)), {("arg", 1): ("self",), ("arg", 2): ("eq", {})}, "t", 0,
              None)
    assert e.value.cat == "mutable"


def test_invoke_whose_body_does_not_translate_is_refused():
    body = ci([ic("fma_float", A_(2), A_(2), A_(2)), ret(S(1))], ["Float64"])
    c = ctx(methods={"M.f Tuple{typeof(f), Float64}": body})
    (x,) = atoms(c, "w1_L")
    with pytest.raises(T.Refuse) as e:
        run([_invoke("M", "f", "M.f Tuple{typeof(f), Float64}", A_(2)), ret(S(1))], x, c=c)
    assert e.value.cat == "intrinsic" and e.value.where.startswith("M.f")


# ------------------------------------------------------------------------------------------------ throw paths
def _guard(arg_value, thrower="throw_complex_domainerror"):
    c = ctx()
    code = [ic("lt_float", A_(2), F(0.0), type="Bool"), st("gotoifnot", "Any", False, cond=S(1), dest=5),
            _invoke("Base.Math", thrower, f"Base.Math.{thrower} Tuple{{...}}", ["sym", "sqrt"], A_(2), bottom=True),
            st("unreachable", "Union{}", False, True),
            ic("sqrt_llvm", A_(2)), ret(S(5))]
    (x,) = atoms(c, arg_value)
    return run(code, x, c=c)


def test_domain_error_guard_shown_unreachable_is_pruned():
    c, out = _guard("rho_L")
    assert [o[0] for o in out] == ["value"]
    assert c.pruned and "throw_complex_domainerror" in c.pruned[0]


def test_domain_error_guard_not_shown_unreachable_is_a_throw_path():
    c, out = _guard("w1_L")
    assert sorted(o[0] for o in out) == ["throw", "value"]


def test_other_guard_decided_statically_is_still_a_throw_path():
    c, out = _guard("rho_L", thrower="throw_inexacterror")
    assert [o[0] for o in out] == ["throw"]


def test_never_returning_method_is_a_throw_path():
    c = ctx()
    code = [st("goto", "Any", False, dest=2), st("phi", "Union{}", False, True, edges=[], values=[])]
    out = T.run(c, ci(code) | {"rettype": "Union{}"}, {("arg", 1): ("self",)}, "t", 0, None)
    assert out[0][0] == "throw" and "never returns" in out[0][1]


def test_step_budget_is_a_count():
    res = P.prove_key(T.load_export(E.IR113 / "trixi" / "trixi__compressible_euler_1d_L379_flux_chandrashekar.json.gz"),
                      budget=1000)
    assert res["status"] == "prover budget" and res["steps"] == 1000 and not res["proof_holds"]


def test_unreachable_and_throw_builtin_are_throw_paths():
    _, out = run([st("unreachable", "Union{}", False, True)])
    assert out[0][0] == "throw"
    _, out = run([bi("throw", ["value", "ErrorException", "x"], type="Union{}") | {"bottom": True}])
    assert out[0][0] == "throw"


# ------------------------------------------------------------------------------------------------ the 13 Trixi keys
def _trixi():
    return S2.exports("trixi")


def _rvs_r113():
    d = json.loads((V5 / "spike" / "real_vs_slice.json").read_text())
    return {r["id"]: r["configs"]["r113"] for r in d["rows"]}


def test_trixi_exports_are_the_pinned_ir():
    files = _trixi()
    assert len(files) == 13
    r113 = _rvs_r113()
    for p in files:
        exp = T.load_export(p)
        assert exp["julia"] == "1.13.4"
        assert exp["preferences"] == {"_PREFERENCE_LOG": "log_Trixi_NaN", "_PREFERENCE_SQRT": "sqrt_Trixi_NaN"}
        assert exp["ir_sha256"] == r113[exp["job"]["id"]]["ir_sha256"]        # the IR S1b recorded, real Trixi.jl


@pytest.fixture(scope="module")
def trixi_results():
    out = {}
    for p in _trixi():
        exp = T.load_export(p)
        res = P.prove_key(exp, keep_ctx=True)
        out[exp["job"]["id"]] = (exp, res, CV.compare(res, res["_ctx"], CV.certificate_for(exp["job"]["id"])))
    return out


def test_trixi_keys_translate(trixi_results):
    assert len(trixi_results) == 13
    for k, (_, res, _) in trixi_results.items():
        assert res["status"] == "translated", (k, res["refusal"], res["throws"])
        assert not res["limits"], k
        assert res["used"].get("getfield tuple[literal] flag :boundscheck"), k


def test_trixi_keys_equal_v4_reading(trixi_results):
    """Every reading (direction x check) of every key has an IR path equal to v4's reading as an exact real
    expression, and it is the unbranched / all-log-branch path."""
    for k, (_, _, cmp) in trixi_results.items():
        s = CV.summary(cmp)
        assert cmp["v4_verdict"] == "VERIFIED"
        assert s["every_reading_has_an_equal_path"], k
        assert s["unbranched_or_log_path_equal"], k


def test_trixi_series_branch_differs_from_v4(trixi_results):
    """The disagreement, kept visible: the IR carries Trixi's ln_mean / inv_ln_mean series branch (f2 < 1e-4 as a
    real predicate, coefficients as their exact Float64 values) that v4 reads as the exact helper (M5). On a path
    through a series branch the Tadmor reading is not v4's and the real residual is not zero, so the real proof of
    the 11 Euler keys does not hold on those paths; the 2 Burgers keys have no branch and hold."""
    for k, (_, res, cmp) in trixi_results.items():
        s = CV.summary(cmp)
        if k.startswith("inviscid_burgers"):
            assert s["paths_equal"] == s["paths"] and res["proof_holds"], k
            continue
        assert not res["proof_holds"], k
        for d, check, conds in s["paths_not_equal"]:
            assert check == "tadmor" and any(t for _, t in conds), (k, d, conds)
        tad = [p for r in res["readings"] if r["check"] == "tadmor" for p in r["paths"]]
        for p in tad:
            series = any(c["truth"] for c in p["conds"])
            assert p["proved"] == (not series), (k, p["conds"])
            assert not p["obligations_open"], (k, p["conds"])


# ------------------------------------------------------------------------------------------------ dev sets
def test_dev_inventory_renders():
    d = json.loads((E.DEV113 / "inventory113.json").read_text())
    assert (E.DEV113 / "INVENTORY113.md").read_text() == IR.render(d)
    assert {r["set"] for r in d["rows"]} == {"f5", "a7", "codex1"}
    assert {r["julia"] for r in d["rows"] if r["julia"]} == {"1.13.4"}


def test_dev_table_renders_and_counts():
    want = json.loads(S2.DEV_JSON.read_text())
    assert S2.DEV_MD.read_text() == SR.render(want)
    assert want["refusal_counts"] == S2.refusal_counts(want["rows"], "")
    assert want["refusal_counts_base_log_113"] == S2.refusal_counts(want["rows"], "_base_log_113")
    # S2's allowlist text is S2's record; the current one (S2b's base_log_113 rule) is pinned by s2b_dev.json
    assert len(want["rows"]) == 133 and set(want["allowlist"]) == set(T.ALLOW)


def test_dev_table_rows_regenerate():
    """Every fifth row and the first row of each pair of outcomes; of the rows that exhaust the prover budget (each
    spends the whole budget, seconds per option) only the first. A full rebuild is `s2.py dev` (minutes)."""
    want = json.loads(S2.DEV_JSON.read_text())["rows"]
    pick, seen, budget = set(), set(), False
    for i, r in enumerate(want):
        kind = (r["outcome"], r["outcome_base_log_113"])
        is_budget = "prover budget exhausted" in kind
        if (i % 5 == 0 or kind not in seen) and not (is_budget and budget):
            pick.add((r["set"], r["id"]))
            budget = budget or is_budget
        seen.add(kind)
    got = json.loads(json.dumps(S2.dev_rows(only=pick), sort_keys=True, default=str))

    def default_column(r):
        """S2's default column (base_log_113 off) still regenerates; the base_log_113 column was S2's draft of the
        option, changed by S2b's rule (prereg 20261212T120849Z part 1: refused, not a throw path, when the guard
        is not proved), so it is S2's record only (s2b_dev.json has the current one)."""
        return {k: v for k, v in r.items() if not k.endswith("_base_log_113")}
    assert [default_column(r) for r in got] == [default_column(r) for r in want if (r["set"], r["id"]) in pick]


def test_dev_toys_against_julia():
    """What the table shows, pinned: no toy Julia labels not EC gets a proof that holds (either option), and the one
    toy Julia 1.10 could not run that translates and holds is B04 (Julia 1.13 allows the constant redefinition)."""
    rows = json.loads(S2.DEV_JSON.read_text())["rows"]
    for sfx in ("", "_base_log_113"):
        assert not [r["id"] for r in rows if r["julia_label_110"] == "not EC" and "holds" in r["outcome" + sfx]
                    and "not hold" not in r["outcome" + sfx]]
        bad = [r["id"] for r in rows if r["julia_label_110"] in ("error", "threw")
               and r["outcome" + sfx] == "translated, real proof holds"]
        assert bad == ["B04"]


def test_dev_sets_only():
    sets = {p.name for p in E.IR113.iterdir() if p.is_dir()}
    assert sets <= {"trixi", "f5", "a7", "codex1"}


# ------------------------------------------------------------------------------------------------ verdict plumbing
def _proof(**kw):
    base = {"key": "k", "julia": "1.13.4", "ir_sha256": "a" * 64, "export_sha256": "b" * 64, "preferences": None,
            "options": {}, "status": "translated", "paths": 1, "paths_proved": 1, "proof_holds": True,
            "limits": [], "refusal": None, "throws": []}
    base.update(kw)
    return base


def _diff(*residuals):
    pts = [{"direction": 1, "check": "tadmor", "index": i, "atoms": {"u_L": "1", "u_R": "2"}, "in_domain": True,
            "residual": r} for i, r in enumerate(residuals)]
    return {"outcome": "ran", "error": None, "points": pts, "bound": V.DIFF_BOUND}


def test_verdict_rule():
    """S2's rule as S2b keeps it (VERIFIED-UNDER and REFUTED's Julia confirmation: tests/test_ec_s4_v5_s2b.py)."""
    ok = _diff(0.0, 1e-12)
    bad = _diff(0.0, 1e-3)
    v = V.verdict(_proof(), ok)
    assert v["verdict"] == "VERIFIED" and v["meta"]["julia"] == "1.13.4" and v["meta"]["ir_sha256"] == "a" * 64
    v = V.verdict(_proof(), bad)
    assert v["verdict"] == "UNKNOWN" and v["reason"] == "[float diverges from the proved real scheme]"
    assert v["worst_point"]["residual"] == 1e-3 and v["proof"]["proof_holds"]
    assert V.verdict(_proof(), None)["reason"] == "[no differential]"
    nf = _proof(proof_holds=False, paths_proved=0)
    assert V.verdict(nf, ok)["reason"] == "[real claim not proved]"
    r = V.verdict(_proof(status="refused", refusal={"cat": "intrinsic", "detail": "fma_float", "where": "ROOT stmt 3"}))
    assert r["reason"] == "[refused] intrinsic: fma_float (ROOT stmt 3)"
    r = V.verdict(_proof(status="throw path", throws=[{"why": "unreachable (ROOT stmt 9)"}]))
    assert r["reason"].startswith("[throw path]")
    assert V.verdict(None, no_ir="load error")["reason"] == "[no IR] load error"


def test_search_witness_finds_a_point_on_a_false_path():
    """Burgers with a wrong flux u_L * u_R / 2: not EC; v4's N5 points give a witness whose residual interval
    excludes 0 (a candidate for REFUTED: Julia still has to confirm it)."""
    code = [bi("getfield", A_(2), ["sym", "data"], type="Tuple{Float64}"),
            bi("getfield", S(1), ["int", 1]),
            bi("getfield", A_(3), ["sym", "data"], type="Tuple{Float64}"),
            bi("getfield", S(3), ["int", 1]),
            ic("mul_float", S(2), S(4)), ic("mul_float", S(5), F(0.5)),
            bi("tuple", S(6), type="Tuple{Float64}"), st("new", "SVector{1, Float64}", mutable=False, args=[S(7)]),
            ret(S(8))]
    root = ci(code, ["SVector{1, Float64}", "SVector{1, Float64}", "Int64", "Eq"])
    exp = {"job": {"set": "synthetic", "id": "wrong_burgers", "system": "burgers", "direction": "orientation"},
           "julia": "1.13.4", "ir_sha256": "x", "export_sha256": "y",
           "argtypes": ["SVector{1, Float64}", "SVector{1, Float64}", "Int64", "Eq"],
           "equations": {"type": "Eq", "fields": [], "mutable": False}, "ir": {"root": root, "ctor": None,
                                                                                "methods": {}}}
    res = P.prove_key(exp, keep_ctx=True)
    assert res["status"] == "translated" and not res["proof_holds"]
    w = P.search_witness(res, res["_ctx"], limit_points=8)
    assert w is not None and w["check"] == "tadmor"


# ------------------------------------------------------------------------------------------------ live Julia
needs_julia113 = pytest.mark.skipif(E.RVS.available() is not None,
                                    reason="no Julia 1.13.4 / h3 Trixi.jl environment (see real_vs_slice.available)")


@needs_julia113
def test_julia113_live_export_reproduces():
    key = "inviscid_burgers_1d:L127:flux_ec"
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td)
        j = [x for x in E.jobs({"trixi"}, raw) if x["id"] == key][0]
        env = E.RVS.env113(raw / "env113")
        o = raw / f"{E.fname(j)}.json"
        E.IRI.run_one(str(E.RVS.JULIA113), dict(env, IR_EXPORT=str(raw / f"{E.fname(j)}.ir.json")), j, o)
        got = json.loads((raw / f"{E.fname(j)}.ir.json").read_text())
    want = T.load_export(E.IR113 / "trixi" / f"{E.fname(j)}.json.gz")
    assert got["ir_sha256"] == want["ir_sha256"]
    assert got["export_sha256"] == want["export_sha256"]
