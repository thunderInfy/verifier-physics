"""Stage 4 flux reader (benchmark/ec_s4/reader/), on toy inputs only: Julia sources we wrote from the published
formulas (benchmark/ec_s4/reader/toys/). No harvested source is read here. Covers S4 (file-level macros under the
PRIMARY and S readings), the R0 refusal order, VERIFIED / REFUTED / UNKNOWN on the toys, the independent re-check
(and its independence from the reader's simplifier), the witness search, limits, certificates, M4 and the helper
measurement. No float is compared exactly."""
import ast
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "benchmark" / "ec_s4" / "reader"
TOYS = READER / "toys"
sys.path.insert(0, str(READER))

import ec_check as C  # noqa: E402
import ec_interval as I  # noqa: E402
import ec_jl as J  # noqa: E402
import ec_m4 as M  # noqa: E402
import ec_recheck as RC  # noqa: E402
import ec_reader as R  # noqa: E402
from ec_poly import RF  # noqa: E402

SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}


def toy_files(*names):
    names = names + ("math_helpers.jl",)
    return {n: (TOYS / n).read_text() for n in names}


_cache = {}


def run(file, name, direction=None, reading="PRIMARY", extra=None, system=None, **kw):
    key = (file, name, direction, reading, extra, system, tuple(sorted(kw.items())))
    if key not in _cache:
        files = toy_files(file) if extra is None else {file: extra, "math_helpers.jl":
                                                       (TOYS / "math_helpers.jl").read_text()}
        _cache[key] = C.check_key(files, file, system or SYS.get(file, "euler1d"), name=name, reading=reading,
                                  direction=direction, **kw)
    return _cache[key]


# ------------------------------------------------------------------------------------------------ parser


def test_parser_indexes_whole_file_forms():
    fx = J.index_file("b.jl", (TOYS / "burgers_1d.jl").read_text())
    names = [(f.name, f.oneline) for f in fx.functions]
    assert ("flux_ec", False) in names and ("flux_ec_oneline", True) in names
    assert [f.params[2].type for f in fx.functions if f.name == "flux_ec"] == ["Integer", "AbstractVector"]
    assert all(("inline", "function") == m[:2] for f in fx.functions for m in f.macros)
    assert fx.wrapper is None and fx.structs[0].name == "InviscidBurgersEquation1D"
    assert fx.abstract == {"AbstractToyBurgers": None}


def test_parser_records_file_wrapper_and_enclosing_macros():
    fx = J.index_file("m.jl", (TOYS / "euler_1d_muladd.jl").read_text())
    assert fx.wrapper == ("muladd", 5)
    f = next(f for f in fx.functions if f.name == "flux_ranocha")
    assert f.macros == [("muladd", "file", 5), ("inline", "function", 19)]
    fx2 = J.index_file("e.jl", (TOYS / "euler_1d.jl").read_text())
    g = next(f for f in fx2.functions if f.name == "flux_fastmath_fn")
    assert [m[:2] for m in g.macros] == [("fastmath", "function"), ("inline", "function")]
    ctor = [f for f in fx2.functions if f.owner_struct == "CompressibleEulerEquations1D"]
    assert len(ctor) == 1 and [p.name for p in ctor[0].params] == ["gamma"]


def test_parser_block_wrapper_is_not_file_level():
    src = "using StaticArrays\n@muladd begin\nf(x) = 2 * x\nend\n"
    fx = J.index_file("x.jl", src)
    assert fx.wrapper is None and fx.block_macros == [("muladd", 2)]
    assert fx.functions[0].macros == [("muladd", "block", 2)]


def test_parser_module_wrapping_a_wrapper_is_file_level():
    src = "# c\nmodule A\n@fastmath begin\nf(x) = 2 * x\nend\nend\n"
    fx = J.index_file("x.jl", src)
    assert fx.wrapper == ("fastmath", 3)


def test_tokenizer_strings_comments_chars():
    toks = J.tokenize('#= a #= nested =# b =#\nx = "s $(f("q")) t" * \'a\' # c\ny = a\'\n')
    kinds = [(t.kind, t.text) for t in toks if t.kind != "nl"]
    assert ("str", '"s $(f("q")) t"') in kinds and ("chr", "'a'") in kinds
    assert ("op", "'") in kinds      # adjoint after an identifier


# ------------------------------------------------------------------------------------------------ S4


@pytest.mark.parametrize("file,macro", [("euler_1d_muladd.jl", "muladd"), ("euler_1d_fastmath.jl", "fastmath")])
def test_s4_file_level_macro(file, macro):
    p = run(file, "flux_ranocha", reading="PRIMARY")
    assert p["verdict"] == "UNKNOWN" and p["reason"] == f"arithmetic macro: @{macro} (file level)"
    s = run(file, "flux_ranocha", reading="S")
    assert s["verdict"] == "VERIFIED" and f"macro:{macro}" in s["tags"] and s["recheck"]["ok"]
    # under S the verdict comes from the next check
    s2 = run(file, "flux_loop_in_muladd", reading="S")
    assert s2["reason"] == "loop: for" and f"macro:{macro}" in s2["tags"]


@pytest.mark.parametrize("reading", ["PRIMARY", "S"])
def test_s4_function_and_expression_level_refuse_under_both(reading):
    r = run("euler_1d.jl", "flux_fastmath_fn", reading=reading)
    assert r["reason"] == "arithmetic macro: @fastmath (function level)"
    assert r["certificate"]["reasons_all"][0]["rank"] == "R0.1"
    r2 = run("euler_1d_muladd.jl", "flux_expr_fastmath", reading=reading)
    assert r2["verdict"] == "UNKNOWN" and r2["reason"].startswith("arithmetic macro")
    if reading == "S":
        assert r2["reason"] == "arithmetic macro: @fastmath (expression level)"


def test_s4_block_wrapper_refuses_under_both():
    src = (TOYS / "burgers_1d.jl").read_text().replace(
        "struct InviscidBurgersEquation1D <: AbstractToyBurgers{1, 1} end",
        "struct InviscidBurgersEquation1D <: AbstractToyBurgers{1, 1} end\n@muladd begin") + "\nend\n"
    for reading in ("PRIMARY", "S"):
        r = run("blk.jl", "flux_ec", direction="orientation", reading=reading, extra=src, system="burgers")
        assert r["reason"] == "arithmetic macro: @muladd (block level)"


# ------------------------------------------------------------------------------------------------ R0


def test_r0_table_matches_code():
    text = (READER / "READER_RULES.md").read_text()
    rows = re.findall(r"^\| (R0\.\d+) \| ([a-z\- ]+?) \| ", text, re.M)
    assert [(r, c) for r, c in rows] == [(r, c) for r, c, _ in R.R0_ORDER]
    assert R.R0_ORDER[0][1:] == ("arithmetic macro", "scope")       # S5: the scope check first


def test_r0_static_two_reasons_records_first_in_order():
    r = run("euler_1d.jl", "flux_two_reasons")
    codes = [x["code"] for x in r["certificate"]["reasons_all"]]
    assert "non-smooth or exp" in codes and "loop" in codes
    assert r["reason"] == "loop: while"           # R0.4 before R0.8, although exp comes first in the source


def test_r0_semantic_reasons_do_not_stop_and_order_decides():
    src = (TOYS / "euler_1d.jl").read_text().replace("end # module", """
@inline function flux_sem_two(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    f0 = rho_ll / v1_ll
    f1 = log(rho_ll + p_ll)
    return SVector(f0, f1, f1)
end
end # module""")
    r = run("sem.jl", "flux_sem_two", extra=src)
    ranks = [x["rank"] for x in r["certificate"]["reasons_all"]]
    assert ranks == ["R0.13", "R0.16"]             # both found; ln (R0.13) recorded although met second
    assert r["reason"] == "ln of non-monomial"


def test_r0_static_before_semantic():
    r = run("euler_1d.jl", "flux_two_reasons_b")
    assert r["reason"] == "external call: some_package_average"


# ------------------------------------------------------------------------------------------------ VERIFIED


VERIFIED = [
    ("burgers_1d.jl", "flux_ec", "orientation"),
    ("burgers_1d.jl", "flux_ec", "normal"),
    ("burgers_1d.jl", "flux_ec_oneline", None),
    ("euler_1d.jl", "flux_chandrashekar", None),
    ("euler_1d.jl", "flux_ranocha", None),
    ("euler_1d.jl", "flux_ismail_roe", None),
    ("euler_2d.jl", "flux_ranocha", "orientation"),
    ("euler_2d.jl", "flux_ranocha", "normal"),
    ("euler_2d.jl", "flux_chandrashekar", None),
]


@pytest.mark.parametrize("file,name,direction", VERIFIED)
def test_verified_and_rechecked(file, name, direction):
    r = run(file, name, direction)
    assert r["verdict"] == "VERIFIED", r["reason"]
    assert r["recheck"]["ok"], r["recheck"]
    c = r["certificate"]
    assert c["continuity_sentence"] == C.CONTINUITY_SENTENCE
    if file.startswith("euler"):
        assert "helper:math" in r["tags"] and c["helper_sentence"] == C.HELPER_SENTENCE
        assert any(i["name"] == "cons2prim" and i["loc"].startswith(file + ":") for i in c["inlined"])
    d = {"euler_2d.jl": 2}.get(file, 1)
    dirs = {x["direction"] for x in c["residuals"]}
    assert dirs == ({"n"} if c["direction"] == "normal" else set(range(1, d + 1)))
    assert all(x["zero"] for x in c["residuals"])


def test_verified_records_helper_body_and_literals():
    c = run("euler_1d.jl", "flux_ranocha")["certificate"]
    helpers = {h["name"]: h for h in c["static"]["helpers"]}
    assert set(helpers) == {"ln_mean", "inv_ln_mean"}
    src = helpers["ln_mean"]["source"][0]
    assert src["loc"].startswith("math_helpers.jl:") and src["branch"] == ["u < threshold"]
    assert "1.0e-4" in src["literals"]
    assert c["literal_counts"]["read"] > 0 and c["literal_counts"]["inexact_binary"] == 0
    assert c["static"]["annotations_counted"]["inline"] >= 2


def test_derived_field_read_from_constructor():
    c = run("euler_1d.jl", "flux_ranocha")["certificate"]
    assert c["static"]["constructors"] == {"CompressibleEulerEquations1D": "euler_1d.jl:11"}


def test_integer_division_literal_is_tagged():
    src = (TOYS / "burgers_1d.jl").read_text().replace("/ 6)\nend", "* (1 / 6))\nend", 1)
    r = run("lit.jl", "flux_ec", direction="orientation", extra=src, system="burgers")
    assert r["verdict"] == "VERIFIED" and "lit:text" in r["tags"]
    assert r["certificate"]["lit_sentence"] == C.LIT_SENTENCE


def test_symmetry_reported_not_graded():
    r = run("euler_1d.jl", "flux_chandrashekar")
    assert r["certificate"]["symmetry"] == [{"direction": 1, "symmetric": True}]


# ------------------------------------------------------------------------------------------------ REFUTED


@pytest.mark.parametrize("file,name,check", [("euler_1d.jl", "flux_wrong_pressure", "tadmor"),
                                             ("burgers_1d.jl", "flux_central", "tadmor"),
                                             ("burgers_1d.jl", "flux_inconsistent", "consistency")])
def test_refuted_with_rechecked_witness(file, name, check):
    r = run(file, name)
    assert r["verdict"] == "REFUTED" and r["recheck"]["ok"], r["recheck"]
    w = r["certificate"]["witness"]
    assert w["residual"]["check"] == check
    lo, hi = (Fraction(x) for x in w["enclosure"])
    assert lo > 0 or hi < 0
    pt = {k: Fraction(v) for k, v in w["point"].items()}
    assert all(v > 0 for k, v in pt.items() if k.split("_")[0] in ("rho", "p", "h"))
    assert all((v * 8).denominator == 1 for k, v in pt.items() if k not in ("G",))


# ------------------------------------------------------------------------------------------------ UNKNOWN


@pytest.mark.parametrize("name,reason", [
    ("flux_with_loop", "loop: for"),
    ("flux_data_branch", "data-dependent branch: rho_ll > rho_rr"),
    ("flux_external", "external call: some_package_average"),
    ("flux_exp", "non-smooth or exp: exp"),
    ("flux_denominator", "denominator sign: denominator not syntactically positive"),
    ("flux_unregistered", "unregistered helper: my_log_mean"),
    ("flux_ln_sum", "ln of non-monomial"),
])
def test_unknown_reasons(name, reason):
    r = run("euler_1d.jl", name)
    assert r["verdict"] == "UNKNOWN" and r["reason"] == reason
    assert r["recheck"] is None


def test_unknown_literal_and_mutation():
    src = (TOYS / "burgers_1d.jl").read_text() + """
@inline function flux_pi(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    return SVector(pi * u_ll[1])
end
@inline function flux_mut(u_ll, u_rr, orientation::Integer, equation::InviscidBurgersEquation1D)
    f = zeros(1)
    f[1] = u_ll[1]
    return f
end
"""
    assert run("x.jl", "flux_pi", extra=src, system="burgers")["reason"] == "literal: pi"
    r = run("x.jl", "flux_mut", extra=src, system="burgers")
    assert r["reason"] == "mutation: assignment into an index"
    assert {x["code"] for x in r["certificate"]["reasons_all"]} == {"mutation", "external call"}


def test_time_limit_gives_unknown_time_and_no_timing_in_hash():
    r = run("euler_1d.jl", "flux_ismail_roe", limit=1e-9)
    assert r["verdict"] == "UNKNOWN" and r["reason"] == "time"
    assert "identity_s" in r["timing"]
    def keys(o):
        if isinstance(o, dict):
            for k, v in o.items():
                yield k
                yield from keys(v)
        elif isinstance(o, list):
            for v in o:
                yield from keys(v)
    assert not [k for k in keys(r["certificate"]) if k == "timing" or k.endswith("_s")]


# ------------------------------------------------------------------------------------------------ certificates


def test_certificate_hash_is_canonical_and_deterministic():
    files = toy_files("euler_1d.jl")
    a = C.check_key(files, "euler_1d.jl", "euler1d", name="flux_chandrashekar")
    b = C.check_key(files, "euler_1d.jl", "euler1d", name="flux_chandrashekar")
    assert a["sha256"] == b["sha256"] == C.sha256(a["certificate"])
    assert C.canonical(a["certificate"]) == json.dumps(json.loads(C.canonical(a["certificate"])), sort_keys=True,
                                                       separators=(",", ":")).encode()


def test_key_found_by_line():
    files = toy_files("burgers_1d.jl")
    fx = J.index_file("burgers_1d.jl", files["burgers_1d.jl"])
    line = next(f.line for f in fx.functions if f.name == "flux_ec" and f.params[2].type == "AbstractVector")
    r = C.check_key(files, "burgers_1d.jl", "burgers", line=line)
    assert r["verdict"] == "VERIFIED" and r["certificate"]["direction"] == "normal"


# ------------------------------------------------------------------------------------------------ re-check


def test_recheck_imports_nothing_from_the_reader():
    tree = ast.parse((READER / "ec_recheck.py").read_text())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    assert mods <= {"__future__", "fractions", "time", "math"}, mods
    assert not any(m.startswith("ec_") or m in ("sympy", "symengine", "sage") for m in mods)


def test_recheck_rejects_a_tampered_verified_certificate():
    cert = json.loads(C.canonical(run("euler_1d.jl", "flux_ranocha")["certificate"]))
    out = cert["readings"][1]["outputs"][0]           # tadmor reading, mass flux
    bad = json.loads(json.dumps(cert))
    bad["trace"].append(["const", "2"])
    bad["trace"].append(["mul", out, len(bad["trace"]) - 1])
    bad["readings"][1]["outputs"][0] = len(bad["trace"]) - 1
    assert RC.recheck(cert)["ok"]
    assert not RC.recheck(bad)["ok"]
    swapped = json.loads(json.dumps(cert))
    swapped["readings"][1]["inputs"]["u_rr"] = swapped["readings"][1]["inputs"]["u_ll"]
    assert not RC.recheck(swapped)["ok"]


def test_recheck_rejects_a_tampered_witness():
    cert = json.loads(C.canonical(run("euler_1d.jl", "flux_wrong_pressure")["certificate"]))
    bad = json.loads(json.dumps(cert))
    bad["witness"]["residual"] = {"check": "consistency", "direction": 1, "component": 2}   # an identically zero one
    assert not RC.recheck(bad)["ok"]
    neg = json.loads(json.dumps(cert))
    neg["witness"]["point"]["p_L"] = "-1"
    assert not RC.recheck(neg)["ok"]
    claim = json.loads(C.canonical(run("euler_1d.jl", "flux_ranocha")["certificate"]))
    claim["reader_verdict"] = "REFUTED"
    assert not RC.recheck(claim)["ok"]


# ------------------------------------------------------------------------------------------------ numerics


@pytest.mark.parametrize("x", [Fraction(1, 8), Fraction(7, 5), Fraction(3), Fraction(257, 1), Fraction(1, 255)])
def test_ln_enclosures_contain_mpmath_and_are_narrow(x):
    import mpmath
    mpmath.mp.prec = 500
    ref = mpmath.log(mpmath.mpf(x.numerator) / x.denominator)
    lo, hi = I.ln_point(x)
    assert hi - lo <= Fraction(1, 2 ** 200)
    assert mpmath.mpf(lo.numerator) / lo.denominator <= ref <= mpmath.mpf(hi.numerator) / hi.denominator
    flo, fhi = RC._ln_fixed(x)
    assert (fhi - flo) * 2 ** 200 <= RC._ONE
    assert mpmath.mpf(flo) / RC._ONE <= ref <= mpmath.mpf(fhi) / RC._ONE


def test_candidate_points_follow_n5():
    pts = C.candidate_points("euler", 2, normal=True)
    assert len(pts) == 64 and pts == C.candidate_points("euler", 2, normal=True)
    for p in pts:
        assert all(Fraction(1, 8) <= p[k] <= 4 for k in p if k[0] in "rp")
        assert all(-2 <= p[k] <= 2 for k in p if k[0] in "wn")
        assert any(p[f"n{i}"] for i in (1, 2))
    allc = C.all_candidates("euler", 2, True)
    assert len(allc) == 128 and [c[2] for c in allc[:1] + allc[64:65]] == [Fraction(7, 5), Fraction(5, 3)]
    assert {k: v for k, v in allc[0][3].items() if k != "G"} == {k: v for k, v in allc[64][3].items() if k != "G"}


def test_read_literal_forms():
    assert R.read_literal("0.5") == (Fraction(1, 2), {"kind": "float64"})
    assert R.read_literal("1e-3")[0] == Fraction(1, 1000)
    assert R.read_literal("0.5f0") == (Fraction(1, 2), {"kind": "float32"})
    assert R.read_literal("2.5e2")[0] == 250 and R.read_literal("1_000")[0] == 1000
    with pytest.raises(ValueError):          # L5 (changed in review): unsigned integer literals are refused
        R.read_literal("0x10")
    with pytest.raises(ValueError):
        R.read_literal("0x1p-1")
    assert R.inexact_in_binary(Fraction(1, 10)) and not R.inexact_in_binary(Fraction(3, 4))
    assert R.inexact_in_binary(Fraction(2 ** 25 + 1), bits=24)


# ------------------------------------------------------------------------------------------------ M4, helper measurement


def test_m4_comparison():
    v, why, kr = M.read_function(toy_files("euler_1d.jl"), "euler_1d.jl", "euler1d", "cons2entropy")
    assert why is None
    m3 = [x.rf for x in M.m3_entropy_vars(kr)]
    same = M.compare_entropy_vars([x.rf for x in v], m3)
    assert same["equivalent"] and same["a"] == {"G^0": "1"}
    affine = M.compare_entropy_vars([x * RF.const(3) + RF.const(5) for x in m3], m3)
    assert affine["equivalent"] and affine["a"] == {"G^0": "3"} and affine["l"][0] == {"G^0": "5"}
    sym = M.compare_entropy_vars([x * RF.atom("G") for x in m3], m3)
    assert sym["equivalent"] and sym["a"] == {"G^1": "1"}
    neg = M.compare_entropy_vars([x * RF.const(-1) for x in m3], m3)
    assert not neg["equivalent"] and neg["finding"] == "scale a is not positive"
    bent = M.compare_entropy_vars([m3[0], m3[1] * RF.const(2), m3[2]], m3)
    assert not bent["equivalent"]


def test_helper_float_measurement_on_a_toy_series():
    import math

    def ln_mean_float(x, y):
        z = (x - y) / (x + y)
        u = z * z
        if u < 1e-4:
            return (x + y) / (2 * (1 + u / 3 + u * u / 5 + u * u * u / 7))
        return (x - y) / math.log(x / y)

    out = M.helper_float_error(ln_mean_float, n=300)
    assert out["points"] == 300 and out["seed"] == 20261210
    assert 0 < out["max_rel_diff"] < 1e-12

    def crude(x, y):          # one series term only: a measurable error
        return (x + y) / 2

    assert M.helper_float_error(crude, n=300)["max_rel_diff"] > 1e-6


@pytest.mark.parametrize("name,system,verdict", [("flux_fjordholm_toy", "swe1d", "VERIFIED"),
                                                 ("flux_swe_wrong", "swe1d", "REFUTED"),
                                                 ("flux_central_adv", "advection", "VERIFIED")])
def test_shallow_water_and_advection_pairs(name, system, verdict):
    r = run("swe_advection_1d.jl", name, system=system)
    assert r["verdict"] == verdict, (r["reason"], r["certificate"].get("witness"))
    assert r["recheck"]["ok"]
