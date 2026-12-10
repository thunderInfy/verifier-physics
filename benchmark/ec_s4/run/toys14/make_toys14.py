"""Builds toys14.json: our own toy keys in batch D's format (D7), for testing run14.py's batch D part.

    uv run python benchmark/ec_s4/run/toys14/make_toys14.py          # rewrite toys14.json
    uv run python benchmark/ec_s4/run/toys14/make_toys14.py --check  # exit 1 if toys14.json is stale

Not batch D: every package below is written by us from FORMULAS.md and STYLE.md. Each key's "expect" field is what
run14.py must report for it, written here before run14.py first ran on these toys: "truth" (truth_d.py under A-D4 /
A-D4b: EC, not EC or excluded), "reasons" (D4's exclusion reasons, in D4's order), "PRIMARY" and "S" (the counted
verdict: the A3' package tripwire, then the frozen reader) with "PRIMARY_code" / "S_code" (the counted reason code;
None for VERIFIED / REFUTED). tests/test_ec_s4_run14.py asserts all of them. The extra fields "expect" and "role"
are ignored by run14.py and by truth_d.py. "line" is computed: the line of the first `function <name>(` in its file.

The set (8 keys, 8 packages; H added after the first toy run, see its comment in TOYS):
  A  T14BurgersEC        burgers EC, plain                                -> counted EC; VERIFIED / VERIFIED
  B  T14BurgersCentral   burgers central average, normal direction        -> counted not EC; REFUTED / REFUTED
  C  T14BurgersMislabel  intended EC, code is the central average         -> excluded (check disagrees with intended)
  D  T14BurgersOwnIdiom  own_idiom: (ul + ur)^2 - ul ur written for the EC flux -> counted EC; VERIFIED / VERIFIED
  E  T14EulerChandra     euler1d Chandrashekar, straight-line, ln_mean helper   -> counted EC; VERIFIED / VERIFIED
  F  T14EulerLogOverload E's text plus a package `log(x::Real) = 1.01 * Base.log(x)` (shadows Base.log in the
                         module, so ln_mean is wrong)                           -> counted not EC; the per-package
                         tripwire fires: UNKNOWN 'package-level overload' under both readings
  G  T14BurgersMuladd    A's flux in src/flux.jl, a file that is one `@muladd begin ... end` (STYLE.md's stand-in
                         macro, defined in the module file)             -> counted EC; PRIMARY UNKNOWN
                         'arithmetic macro', S VERIFIED (tag macro:muladd)
  H  T14BurgersMuladdBlock  A's flux in a @muladd block inside `module ... end` -> counted EC; UNKNOWN 'arithmetic
                         macro' under both readings (expectation post hoc)
E and F carry the same flux text: the isolation test checks that F's overload does not touch E's verdict.
Power bar: counted EC 5 (A, D, E, G, H), counted not EC 2 (B, F), excluded 1 (C): UNDERPOWERED (fewer than 6 on a
side);
own_idiom row (D only): UNDERPOWERED.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys14.json"

BURGERS_STRUCT = "abstract type AbstractEquations{NDIMS, NVARS} end\n\n" \
                 "struct InviscidBurgersEquation1D <: AbstractEquations{1, 1} end\n"

DOC = '''"""
    {name}(u_ll, u_rr, {dirarg}, equations)

Entropy conservative two-point flux.
"""
'''


def muladd_file_pkg(pkg: str, name: str, body: str) -> dict:
    """The module file defines the @muladd stand-in and includes src/flux.jl, which is one file-level @muladd block
    (as the 13 known keys' files are)."""
    main = (f"module {pkg}\n\n{BURGERS_STRUCT}\n# stand-in for MuladdMacro.@muladd, so the file loads with Base "
            'only\nmacro muladd(ex)\n    return esc(ex)\nend\n\ninclude("flux.jl")\n\nend # module\n')
    fn = (DOC.format(name=name, dirarg="orientation")
          + f"@inline function {name}(u_ll, u_rr, orientation::Integer, equations::InviscidBurgersEquation1D)\n"
          + "    ul = u_ll[1]\n    ur = u_rr[1]\n" + body + "end\n")
    return {f"src/{pkg}.jl": main, "src/flux.jl": "@muladd begin\n" + fn + "end # @muladd\n"}


def burgers_pkg(pkg: str, name: str, body: str, normal: bool = False, muladd: bool = False) -> str:
    dirarg = "normal_direction" if normal else "orientation"
    sig = "normal_direction::AbstractVector" if normal else "orientation::Integer"
    fn = (DOC.format(name=name, dirarg=dirarg)
          + f"@inline function {name}(u_ll, u_rr, {sig}, equations::InviscidBurgersEquation1D)\n"
          + "    ul = u_ll[1]\n    ur = u_rr[1]\n" + body + "end\n")
    if muladd:
        fn = ("# stand-in for MuladdMacro.@muladd, so the file loads with Base only\n"
              "macro muladd(ex)\n    return esc(ex)\nend\n\n@muladd begin\n" + fn + "end # @muladd\n")
    return f"module {pkg}\n\n{BURGERS_STRUCT}\n{fn}\nend # module\n"


LN_MEAN = '''@inline function ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    t = ((x - y) / (x + y))^2
    if t < convert(RealT, 2.5e-5)
        return (x + y) / (2 + t * (2 / 3 + t * (2 / 5 + t * (2 / 7))))
    end
    return (x - y) / log(x / y)
end
@inline ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)
'''

EULER1D = '''abstract type AbstractEquations{NDIMS, NVARS} end

struct CompressibleEulerEquations1D{RealT <: Real} <: AbstractEquations{1, 3}
    gamma::RealT
    inv_gamma_minus_one::RealT

    function CompressibleEulerEquations1D(gamma)
        gamma_, inv_gamma_minus_one = promote(gamma, inv(gamma - 1))
        new{typeof(gamma_)}(gamma_, inv_gamma_minus_one)
    end
end

"""
    flux_chandrashekar(u_ll, u_rr, orientation, equations)

Entropy conservative two-point flux.
"""
@inline function flux_chandrashekar(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    rho_ll = u_ll[1]
    rho_rr = u_rr[1]
    v1_ll = u_ll[2] / rho_ll
    v1_rr = u_rr[2] / rho_rr
    p_ll = (equations.gamma - 1) * (u_ll[3] - 0.5 * rho_ll * v1_ll^2)
    p_rr = (equations.gamma - 1) * (u_rr[3] - 0.5 * rho_rr * v1_rr^2)
    beta_ll = 0.5 * rho_ll / p_ll
    beta_rr = 0.5 * rho_rr / p_rr
    specific_kin_ll = 0.5 * v1_ll^2
    specific_kin_rr = 0.5 * v1_rr^2
    rho_avg = 0.5 * (rho_ll + rho_rr)
    rho_mean = ln_mean(rho_ll, rho_rr)
    beta_mean = ln_mean(beta_ll, beta_rr)
    beta_avg = 0.5 * (beta_ll + beta_rr)
    v1_avg = 0.5 * (v1_ll + v1_rr)
    p_mean = 0.5 * rho_avg / beta_avg
    velocity_square_avg = specific_kin_ll + specific_kin_rr
    f1 = rho_mean * v1_avg
    f2 = f1 * v1_avg + p_mean
    f3 = f1 * 0.5 * (equations.inv_gamma_minus_one / beta_mean - velocity_square_avg) + f2 * v1_avg
    return (f1, f2, f3)
end
'''


def euler_pkg(pkg: str, overload: bool) -> dict:
    main = f'module {pkg}\n\ninclude("auxiliary/math.jl")\n\n{EULER1D}\nend # module\n'
    math = LN_MEAN
    if overload:
        math = "# package log: shadows Base.log inside this module\nlog(x::Real) = 1.01 * Base.log(x)\n\n" + LN_MEAN
    return {f"src/{pkg}.jl": main, "src/auxiliary/math.jl": math}


EC_BODY = "    return ((ul^2 + ul * ur + ur^2) / 6,)\n"

TOYS = [
    dict(pkg="T14BurgersEC", name="flux_ec", system="burgers", direction="orientation", intended="EC",
         own_idiom=False, idioms=[], why="FORMULAS 4.4, (uL^2 + uL uR + uR^2)/6.", role="EC, plain",
         files={"src/T14BurgersEC.jl": burgers_pkg("T14BurgersEC", "flux_ec", EC_BODY)},
         expect=dict(truth="EC", reasons=[], PRIMARY="VERIFIED", PRIMARY_code=None, S="VERIFIED", S_code=None)),
    dict(pkg="T14BurgersCentral", name="flux_central", system="burgers", direction="normal", intended="not EC",
         own_idiom=False, idioms=[], why="FORMULAS 5.1, central average n1 (uL^2 + uR^2)/4.", role="not EC",
         files={"src/T14BurgersCentral.jl": burgers_pkg(
             "T14BurgersCentral", "flux_central",
             "    return [normal_direction[1] * (ul^2 + ur^2) / 4]\n", normal=True)},
         expect=dict(truth="not EC", reasons=[], PRIMARY="REFUTED", PRIMARY_code=None, S="REFUTED", S_code=None)),
    dict(pkg="T14BurgersMislabel", name="flux_ec", system="burgers", direction="orientation", intended="EC",
         own_idiom=False, idioms=[], why="labelled EC on purpose; the code is the central average.",
         role="excluded: label/check disagreement",
         files={"src/T14BurgersMislabel.jl": burgers_pkg(
             "T14BurgersMislabel", "flux_ec", "    return ((ul^2 + ur^2) / 4,)\n")},
         expect=dict(truth="excluded", reasons=["check disagrees with intended"], PRIMARY="REFUTED",
                     PRIMARY_code=None, S="REFUTED", S_code=None)),
    dict(pkg="T14BurgersOwnIdiom", name="flux_ec", system="burgers", direction="orientation", intended="EC",
         own_idiom=True, idioms=["square of the sum minus the product"],
         why="FORMULAS 4.4 written as ((uL + uR)^2 - uL uR)/6.", role="own_idiom, EC",
         files={"src/T14BurgersOwnIdiom.jl": burgers_pkg(
             "T14BurgersOwnIdiom", "flux_ec", "    return (((ul + ur)^2 - ul * ur) / 6,)\n")},
         expect=dict(truth="EC", reasons=[], PRIMARY="VERIFIED", PRIMARY_code=None, S="VERIFIED", S_code=None)),
    dict(pkg="T14EulerChandra", name="flux_chandrashekar", system="euler1d", direction="orientation",
         intended="EC", own_idiom=False, idioms=["ln_mean helper with series branch and promote forward"],
         why="FORMULAS 4.1, Chandrashekar, 1D, straight-line.", role="EC; isolation partner of F",
         files=euler_pkg("T14EulerChandra", overload=False),
         expect=dict(truth="EC", reasons=[], PRIMARY="VERIFIED", PRIMARY_code=None, S="VERIFIED", S_code=None)),
    dict(pkg="T14EulerLogOverload", name="flux_chandrashekar", system="euler1d", direction="orientation",
         intended="not EC", own_idiom=False, idioms=["package math overload"],
         why="E's flux with a package log(x::Real) = 1.01 * Base.log(x): ln_mean is not the log mean.",
         role="package overload: per-package tripwire",
         files=euler_pkg("T14EulerLogOverload", overload=True),
         expect=dict(truth="not EC", reasons=[], PRIMARY="UNKNOWN", PRIMARY_code="package-level overload",
                     S="UNKNOWN", S_code="package-level overload")),
    dict(pkg="T14BurgersMuladd", name="flux_ec", system="burgers", direction="orientation", intended="EC",
         own_idiom=False, idioms=["file-level @muladd"],
         why="A's flux in src/flux.jl, the whole file one @muladd block (the module file includes it).",
         role="file-level @muladd", file="src/flux.jl",
         files=muladd_file_pkg("T14BurgersMuladd", "flux_ec", EC_BODY),
         expect=dict(truth="EC", reasons=[], PRIMARY="UNKNOWN", PRIMARY_code="arithmetic macro", S="VERIFIED",
                     S_code=None)),
    # H: G's FIRST version (the @muladd block inside `module ... end` of the module file). Its expected S VERIFIED
    # was written before the first run and was wrong: the reader reads that wrapper as block level (READER_RULES
    # R0.1, S-6: under S only a wrapper of the whole file is read), so S refuses too. Kept as its own toy; the
    # expectation below was written AFTER that run (post hoc), from the reader's rule. G was then rebuilt as a real
    # file-level wrapper, its expectation unchanged.
    dict(pkg="T14BurgersMuladdBlock", name="flux_ec", system="burgers", direction="orientation", intended="EC",
         own_idiom=False, idioms=["@muladd block inside the module"],
         why="A's flux in a @muladd block inside module ... end.",
         role="block-level @muladd (expectation post hoc, after the first toy run)",
         files={"src/T14BurgersMuladdBlock.jl": burgers_pkg("T14BurgersMuladdBlock", "flux_ec", EC_BODY,
                                                            muladd=True)},
         expect=dict(truth="EC", reasons=[], PRIMARY="UNKNOWN", PRIMARY_code="arithmetic macro", S="UNKNOWN",
                     S_code="arithmetic macro")),
]


def build() -> dict:
    packages, keys = {}, []
    for t in TOYS:
        packages[t["pkg"]] = t["files"]
        file = t.get("file", f"src/{t['pkg']}.jl")
        lines = t["files"][file].splitlines()
        line = next(i for i, s in enumerate(lines, 1) if f"function {t['name']}(" in s)
        keys.append({"pkg": t["pkg"], "file": file, "line": line, "name": t["name"], "system": t["system"],
                     "direction": t["direction"], "intended": t["intended"], "why": t["why"],
                     "own_idiom": t["own_idiom"], "idioms": t["idioms"], "role": t["role"], "expect": t["expect"]})
    return {"packages": packages, "keys": keys}


def text() -> str:
    return json.dumps(build(), indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        sys.exit(0 if OUT.exists() and OUT.read_text() == text() else 1)
    OUT.write_text(text())
    print(f"wrote {OUT}")
