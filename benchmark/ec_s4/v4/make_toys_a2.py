"""Reader v4, STEP 1, A2 [ctor:SVector]: write benchmark/ec_s4/v4/toys/a2/<id>/{src,ext}/*.jl and MANIFEST.json.

The toys and their expected verdicts are those of the prereg entry
benchmark/prereg/20261211T073958Z-ec-s4-v4-step1-entry-a2.md (T1-T16, M1-M27) with the tag rule of
20261211T074234Z-ec-s4-v4-a2-clarify-tag.md ([ctor:SVector] only on VERIFIED / REFUTED), written before A2 ran on any
of them. They are written from the description of the run-14 family in benchmark/ec_s4/score14/UNKNOWN_REASONS.md
("external call", "SVector shadowed by a same-source method"), not from batch D's text or its run-14 output.

Every toy is a mini-package as for A1: src/ToyPkg.jl (module, using lines, includes), src/math.jl (the A3' toy log
mean), src/equations.jl (struct, cons2prim returning SVector), src/flux.jl (the key `flux_toy`, Euler 1D,
orientation), plus src/extra.jl or ext/ToyExt.jl where the entry says. "counted" is the verdict after the A3' tripwire
and v4 (A1 pre-pass, v4 reader, A2); "reader" is v4 without the tripwire; "frozen" the frozen reader alone on the source
as written (None: not fixed by the entry). "a2" is A2's expected state (inactive / admitted / refused; None: not fixed);
"tags_absent" tags the counted verdict must not carry.

Usage: uv run python benchmark/ec_s4/v4/make_toys_a2.py   (rewrites the toy tree; the committed tree must match)
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "toys" / "a2"

PKG = """module ToyPkg

{USING}
include("math.jl")
include("equations.jl")
include("flux.jl")
{EXTRA}
end # module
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

EQUATIONS = """struct CompressibleEulerEquations1D{RealT <: Real}
    gamma::RealT
end

@inline function cons2prim(u, equations::CompressibleEulerEquations1D)
    rho, rho_v1, rho_e = u
    v1 = rho_v1 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * rho_v1 * v1)
    return {PRIM}
end
"""

DESTRUCT = """    rho_ll, v1_ll, p_ll = cons2prim(u_ll, equations)
    rho_rr, v1_rr, p_rr = cons2prim(u_rr, equations)
"""

F1 = "    f1 = rho_mean * v1_avg\n"
F2 = "    f2 = f1 * v1_avg + p_mean\n"
F2_WRONG = "    f2 = f1 * v1_avg - p_mean\n"
F3 = "    f3 = f1 * 0.5 * (1 / (equations.gamma - 1) / beta_mean - velocity_square_avg) + f2 * v1_avg\n"

FLUX = """@inline function flux_toy(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
{DESTRUCT}    beta_ll = 0.5 * rho_ll / p_ll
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
{F1}{F2}{F3}{RET}end
"""

RET = "    return SVector(f1, f2, f3)\n"

FOO = """struct Foo
    a::Float64
end

"""
SHADOW_OTHER_ARITY = FOO + "SVector(x::Foo) = SVector(x.a, x.a, x.a)\n"


def flux(f2=F2, ret=RET, destruct=DESTRUCT, f1=F1, f3=F3):
    return (FLUX.replace("{DESTRUCT}", destruct).replace("{F1}", f1).replace("{F2}", f2).replace("{F3}", f3)
            .replace("{RET}", ret))


def wrap(text):
    """The whole file as one `@muladd begin ... end` (file level), as the A1 toys."""
    return f"@muladd begin\n\n{text}\nend # @muladd\n"


def pkg(using="using StaticArrays", extra=""):
    return PKG.replace("{USING}", using + "\n" if using else "").replace("{EXTRA}", extra)


def files(flux_text=None, using="using StaticArrays", prim="SVector(rho, v1, p)", extra=None, ext=None,
          fragment=False, more=None):
    fs = {"src/math.jl": LN_MEAN, "src/equations.jl": EQUATIONS.replace("{PRIM}", prim),
          "src/flux.jl": flux_text if flux_text is not None else flux()}
    if not fragment:
        fs["src/ToyPkg.jl"] = pkg(using, 'include("extra.jl")\n' if extra is not None else "")
    if extra is not None:
        fs["src/extra.jl"] = extra
    for k, v in (ext or {}).items():
        fs[k] = v
    for k, v in (more or {}).items():
        fs[k] = v
    return fs


SV = "ctor:SVector"
FR = "ctor:SVector:fragment"
MM = "macro:muladd"
HM = "helper:math"
S_LN = "ln_mean read as the exact log mean; the source's series differs by <= 1.43e-19 (relative)"


def T(id_, entry, fs, verdict, reason, why, a2, tags=(), absent=(), scope=None, frozen=None, reading="PRIMARY",
      claim="reals"):
    """counted = reader = `verdict`, reason code `reason` (None: not fixed by the entry)."""
    return {"id": id_, "rule": "A2 [ctor:SVector]", "entry": entry, "files": fs,
            "key": {"path": "src/flux.jl", "name": "flux_toy", "system": "euler1d", "direction": "orientation",
                    "reading": reading, "claim": claim},
            "expected": {"counted": verdict, "counted_reason_code": reason, "reader": verdict,
                         "reader_reason_code": reason, "tags": list(tags), "tags_absent": list(absent),
                         "scope_line": False, "scope_assumptions": None if scope is None else list(scope),
                         "frozen": frozen, "a2": a2},
            "why": why}


def V(id_, entry, fs, why, tags=(SV, HM), absent=(FR,), frozen="VERIFIED", a2="admitted", **kw):
    return T(id_, entry, fs, "VERIFIED", None, why, a2, tags=tags, absent=absent, scope=(S_LN,), frozen=frozen, **kw)


def R(id_, entry, fs, why, tags=(SV, HM), frozen="REFUTED", **kw):
    return T(id_, entry, fs, "REFUTED", None, why, "admitted", tags=tags, absent=(FR,), scope=(S_LN,), frozen=frozen,
             **kw)


def U(id_, entry, fs, why, reason, a2="refused", frozen="VERIFIED", **kw):
    return T(id_, entry, fs, "UNKNOWN", reason, why, a2, absent=(SV, FR), frozen=frozen, **kw)


EXT_SHADOW = """module ToyExt

using StaticArrays

struct Foo
    a::Float64
end

StaticArrays.SVector(x::Foo) = SVector(x.a, x.a, x.a)

end # module
"""

D_CALLEE_LIT = """    prim_ll = cons2prim(u_ll, equations)
    rho_ll = prim_ll[1]
    v1_ll = prim_ll[2]
    p_ll = prim_ll[3]
    prim_rr = cons2prim(u_rr, equations)
    rho_rr = prim_rr[1]
    v1_rr = prim_rr[2]
    p_rr = prim_rr[3]
"""
D_CALLEE_ORIENT = D_CALLEE_LIT.replace("rho_ll = prim_ll[1]", "rho_ll = prim_ll[orientation]").replace(
    "rho_rr = prim_rr[1]", "rho_rr = prim_rr[orientation]")
RET_LOCAL = "    w = SVector(f1, f2, f3)\n    return SVector(w[1], w[2], w[3])\n"
MUL = "using StaticArrays\nusing MuladdMacro"
FLUX_T1 = flux()

TOYS = [
    V("plain", "T1", files(), "Constructor in cons2prim and the flux, StaticArrays imported: read and tagged."),
    V("curly_n", "T2", files(flux(ret="    return SVector{3}(f1, f2, f3)\n")), "SVector{3} with three arguments."),
    V("curly_n_float64", "T3", files(flux(ret="    return SVector{3, Float64}(f1, f2, f3)\n")),
      "SVector{3, Float64}: T = Float64."),
    V("curly_n_float32", "T4", files(flux(ret="    return SVector{3, Float32}(f1, f2, f3)\n")),
      "SVector{3, Float32}: over R Float32(x) is read as x (claim reals)."),
    V("using_selective", "T5", files(using="using StaticArrays: SVector"), "`using StaticArrays: SVector`."),
    V("import_selective", "T6", files(using="import StaticArrays: SVector"), "`import StaticArrays: SVector`."),
    V("literal_index_local", "T7", files(flux(ret=RET_LOCAL)), "A local SVector indexed by literals."),
    V("literal_index_callee", "T8", files(flux(destruct=D_CALLEE_LIT)), "cons2prim's SVector indexed by literals."),
    R("wrong_flux", "T9", files(flux(f2=F2_WRONG)), "f2 has the wrong sign of the pressure."),
    R("swapped_return", "T10", files(flux(ret="    return SVector(f1, f3, f2)\n")),
      "Components returned in the order f1, f3, f2: decided as written."),
    R("swapped_cons2prim", "T11", files(prim="SVector(rho, p, v1)"),
      "cons2prim returns (rho, p, v1); the flux destructures rho, v1, p: as written, consistency fails."),
    V("muladd_and_svector", "T12", files(wrap(FLUX_T1), using=MUL), "A1 and A2 on one key: both tagged.",
      tags=(SV, MM, HM), frozen="UNKNOWN"),
    R("muladd_and_svector_wrong", "T13", files(wrap(flux(f2=F2_WRONG)), using=MUL), "T12 with the wrong f2.",
      tags=(SV, MM, HM), frozen="UNKNOWN"),
    V("fragment", "T14", files(fragment=True), "No module, no using or import: the fragment rule.",
      tags=(SV, FR, HM), absent=()),
    V("not_used", "T15",
      files(flux(ret="    return (f1, f2, f3)\n"), prim="(rho, v1, p)", extra=SHADOW_OTHER_ARITY),
      "No read function applies SVector: A2 inactive, the shadow in extra.jl does not matter.", tags=(HM,),
      absent=(SV, FR), a2="inactive"),
    V("reading_s", "T16", files(), "T1 under reading S.", reading="S"),
    # ---- mutants
    U("shadow_method_other_arity", "M1", files(extra=SHADOW_OTHER_ARITY),
      "A same-source SVector method of arity 1 in a file the key never reads: refused (i).", "external call"),
    U("shadow_method_same_arity", "M2", files(flux() + "\nSVector(a, b, c) = (a, b, c)\n"),
      "A same-source SVector method of the calls' arity in flux.jl: the frozen reason.", None, frozen="UNKNOWN"),
    U("shadow_struct", "M3",
      files(extra="struct SVector{T}\n    a::T\n    b::T\n    c::T\nend\n"),
      "A same-source struct SVector: refused (i), or the reader's own reason.", None, frozen="UNKNOWN"),
    U("shadow_binding", "M4", files(extra="const SVector = tuple\n"), "A binding `const SVector = ...`: refused (i).",
      "external call"),
    U("ext_shadow", "M5", files(ext={"ext/ToyExt.jl": EXT_SHADOW}),
      "StaticArrays.SVector(x::Foo) defined in ext/: refused (i).", "external call"),
    U("type_ctor_shadow", "M6", files(extra=FOO + "(::Type{SVector})(x::Foo) = SVector(x.a, x.a, x.a)\n"),
      "A `(::Type{SVector})(...)` method: refused (i).", "external call"),
    U("splat", "M7", files(flux(ret="    fs = (f1, f2, f3)\n    return SVector(fs...)\n")),
      "SVector of a splat: the frozen reason (unparsed).", "unparsed", frozen="UNKNOWN"),
    U("curly_n_mismatch", "M8", files(flux(ret="    return SVector{2}(f1, f2, f3)\n")),
      "SVector{2} with three arguments (a DimensionMismatch in Julia): refused (iv).", "unparsed"),
    U("curly_n_not_literal", "M9", files(flux(ret="    return SVector{length(u_ll)}(f1, f2, f3)\n")),
      "SVector{n} with n not a literal: refused (iv).", "unparsed"),
    U("qualified", "M10", files(flux(ret="    return StaticArrays.SVector(f1, f2, f3)\n")),
      "A qualified StaticArrays.SVector: refused (iii).", "external call"),
    U("nonliteral_index_local", "M11",
      files(flux(ret="    w = SVector(f1, f2, f3)\n    return SVector(w[orientation], w[2], w[3])\n")),
      "A local SVector indexed by the orientation: refused (vi).", "unparsed"),
    V("nonliteral_index_callee", "M12", files(flux(destruct=D_CALLEE_ORIENT)),
      "The stated gap of (vi): cons2prim's SVector indexed by the orientation in the caller is not followed; the "
      "frozen C3 reading (Julia's, orientation = 1) stands."),
    U("no_import", "M13", files(using=""), "No using/import of StaticArrays in a module: refused (ii).",
      "external call"),
    U("import_module_only", "M14", files(using="import StaticArrays"),
      "`import StaticArrays` binds the module only: refused (ii).", "external call"),
    U("using_other_name", "M15", files(using="using StaticArrays: SMatrix"),
      "`using StaticArrays: SMatrix` does not bind SVector: refused (ii).", "external call"),
    U("using_renamed", "M16", files(using="using StaticArrays: SVector as SV"),
      "`SVector as SV` leaves SVector unbound: refused (ii).", "external call"),
    U("other_module_svector", "M17", files(using="using StaticArrays\nusing OtherVectors: SVector"),
      "SVector imported from another module: refused (i).", "external call"),
    U("t_integer", "M18", files(flux(ret="    return SVector{3, Int}(f1, f2, f3)\n")),
      "T = Int (an InexactError in Julia for non-integers): refused (iv).", "unparsed"),
    U("t_expression", "M19", files(flux(ret="    return SVector{3, eltype(u_ll)}(f1, f2, f3)\n")),
      "T an expression: refused (iv).", "unparsed"),
    U("ctor_as_value", "M20", files(flux(ret="    return convert(SVector{3, Float64}, (f1, f2, f3))\n")),
      "SVector named inside convert: the reader's reason, or (vii).", None, frozen="UNKNOWN"),
    U("index_out_of_range", "M21", files(flux(ret=RET_LOCAL.replace("w[3]", "w[4]"))),
      "w[4] of a 3-vector: the frozen reason (unparsed); A2 admits the literal index.", "unparsed",
      a2="admitted", frozen="UNKNOWN"),
    U("svector_macro", "M22", files(flux(ret="    return @SVector [f1, f2, f3]\n")),
      "@SVector is a macro, not the constructor: the frozen reason (unparsed).", "unparsed", a2="admitted",
      frozen="UNKNOWN"),
    V("g0_float_claim_float64", "M23", files(flux(ret="    return SVector{3, Float64}(f1, f2, f3)\n")),
      "T = Float64 under a float claim: G0 not relevant.", claim="float"),
    U("g0_float_claim_float32", "M24", files(flux(ret="    return SVector{3, Float32}(f1, f2, f3)\n")),
      "T = Float32 under a float claim: G0.", "G0", a2="admitted", claim="float"),
    U("fragment_with_using_other", "M25", files(fragment=True, more={"src/deps.jl": "using LinearAlgebra\n"}),
      "A fragment that shows its imports (LinearAlgebra only): (ii) applies, refused.", "external call"),
    U("fragment_shadow", "M26", files(fragment=True, extra=SHADOW_OTHER_ARITY),
      "A fragment with an SVector method: refused (i).", "external call"),
    U("muladd_svector_no_import", "M27", files(wrap(FLUX_T1), using="using MuladdMacro"),
      "A1 rewrites, the reader decides, A2 refuses (ii).", "external call", frozen="UNKNOWN"),
]


def write():
    if OUT.exists():
        shutil.rmtree(OUT)
    manifest = []
    for t in TOYS:
        d = OUT / t["id"]
        for rel, text in t["files"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        manifest.append({k: v for k, v in t.items() if k != "files"} | {"files": sorted(t["files"])})
    (OUT / "MANIFEST.json").write_text(json.dumps({"toys": manifest}, indent=1, ensure_ascii=False) + "\n",
                                       encoding="utf-8")
    return len(manifest)


if __name__ == "__main__":
    print(write(), "toys in", OUT)
