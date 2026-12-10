"""Print a flux tree as a Julia source file in the surface the reader accepts (and some it should refuse).

The printer owns the meaning: every text it writes has the Julia meaning of the tree it was given, under the rules in
SEMANTICS.md (operator precedence, juxtaposition, `//`, statement ends at a newline, early return, sequential
assignment, ...). Minimal parentheses by Julia precedence; a right operand of the same level is parenthesised, so the
printed tree has exactly the tree's association.

Style keys (all optional):
  consts    'decimal' (0.5, terminating decimals; 1/3 for others) | 'rational' (1//2) | 'intdiv' (1/2)
  avg       'half_times' (0.5 * (a + b)) | 'over2' ((a + b) / 2) | 'helper' (avg(a, b), a same-file function)
  cons2prim 'inline' | 'function'
  let       wrap the computation in a `let ... end` block
  destructure  print pairs of independent consecutive bindings as `a, b = A, B`
  ret       'svector' | 'tuple' | 'bare'
  branch    'if' | 'if_assign' | 'ternary' | 'ifelse'  (orientation fluxes in 2D)
  muladd    unused here (muladd is a tree node)
Flux fields used only by surface variants (r2_surface.py): ghost, split_op, dead_return, local_helper, global_avg,
local_value_avg.
"""
from __future__ import annotations

from fractions import Fraction

from r2_tree import substitute

ADD, MUL, FRAC, UNARY, POW, ATOM = 1, 2, 2.5, 3, 4, 5

STRUCTS = {
    "burgers": ("InviscidBurgersEquation1D", "struct InviscidBurgersEquation1D end\n"),
    "euler1d": ("CompressibleEulerEquations1D",
                "struct CompressibleEulerEquations1D{RealT <: Real}\n    gamma::RealT\nend\n"),
    "euler2d": ("CompressibleEulerEquations2D",
                "struct CompressibleEulerEquations2D{RealT <: Real}\n    gamma::RealT\nend\n"),
    "euler3d": ("CompressibleEulerEquations3D",                 # batch C
                "struct CompressibleEulerEquations3D{RealT <: Real}\n    gamma::RealT\nend\n"),
    "swe1d": ("ShallowWaterEquations1D", "struct ShallowWaterEquations1D{RealT <: Real}\n    gravity::RealT\nend\n"),
    "swe2d": ("ShallowWaterEquations2D", "struct ShallowWaterEquations2D{RealT <: Real}\n    gravity::RealT\nend\n"),
}
READER_SYSTEM = {"burgers": "burgers", "euler1d": "euler1d", "euler2d": "euler2d", "swe1d": "swe1d",
                 "swe2d": "swe2d", "euler3d": "euler3d"}

HELPERS_JL = '''# Registered helpers, our own implementation: the logarithmic mean and its reciprocal, with a series near x = y.
@inline function ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (x + y) / (2 + 2 * u / 3 + 2 * u * u / 5)
    end
    return (x - y) / log(x / y)
end

@inline function inv_ln_mean(x, y)
    z = (x - y) / (x + y)
    u = z * z
    if u < 1.0e-6
        return (2 + 2 * u / 3 + 2 * u * u / 5) / (x + y)
    end
    return log(x / y) / (x - y)
end
'''


def _is_decimal(q: Fraction):
    d = q.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def _decimal_text(q: Fraction):
    """Exact decimal text of a terminating decimal q > 0."""
    n, d = q.numerator, q.denominator
    k = 0
    while d != 1 and (10 ** k) % d != 0:
        k += 1
    scaled = n * (10 ** k) // d
    s = str(scaled).rjust(k + 1, "0")
    return s[:-k] + "." + s[-k:] if k else s + ".0"


class Printer:
    def __init__(self, style=None):
        self.style = dict(style or {})

    # ------------------------------------------------------------------ expressions -> (text, level)
    def const(self, q: Fraction):
        if q < 0:
            t, lv = self.const(-q)
            return ("-" + t if lv >= POW else f"-({t})"), UNARY
        mode = self.style.get("consts", "decimal")
        if q.denominator == 1:
            return str(q.numerator), ATOM
        if mode == "rational":
            return f"{q.numerator}//{q.denominator}", FRAC
        if mode == "intdiv" or not _is_decimal(q):
            return f"{q.numerator} / {q.denominator}", MUL
        t = _decimal_text(q)
        if mode == "sci":                       # 0.25 -> 25e-2 (Julia: a Float64 literal with an exponent)
            ip, fp = t.split(".")
            digits = (ip + fp).lstrip("0") or "0"
            return f"{digits}e-{len(fp)}", ATOM
        if mode == "dotlead" and t.startswith("0."):   # 0.5 -> .5
            return t[1:], ATOM
        if mode == "trailing0":                 # 0.5 -> 0.500
            return t + "00", ATOM
        if mode == "f32":                       # 0.5 -> 0.5f0 (Float32 literal, read from its text, N3)
            return t + "f0", ATOM
        return t, ATOM

    def p(self, node, need=0, right=False):
        """Text of node, parenthesised if its level is below need (or equal to need and it is a right operand)."""
        t, lv = self.e(node)
        if lv < need or (right and lv == need) or (right and lv == UNARY and need > 0):
            return f"({t})"
        return t

    def e(self, node):
        op = node[0]
        if op == "var":
            return node[1], ATOM
        if op == "const":
            return self.const(node[1])
        if op == "param":
            return ("equations.gamma" if node[1] == "gamma" else "equations.gravity"), ATOM
        if op == "nrm":
            return f"normal_direction[{node[1]}]", ATOM
        if op in ("add", "sub"):
            sym = "+" if op == "add" else "-"
            return f"{self.p(node[1], ADD)} {sym} {self.p(node[2], ADD, right=True)}", ADD
        if op in ("mul", "div"):
            sym = "*" if op == "mul" else "/"
            return f"{self.p(node[1], MUL)} {sym} {self.p(node[2], MUL, right=True)}", MUL
        if op == "neg":
            return "-" + self.p(node[1], POW), UNARY
        if op == "pow":
            k = node[2]
            ks = str(k) if k >= 0 else f"({k})"
            return f"{self.p(node[1], ATOM)}^{ks}", POW
        if op in ("log", "sqrt", "inv"):
            return f"{op}({self.p(node[1])})", ATOM
        if op in ("muladd", "fma"):
            return f"{op}({self.p(node[1])}, {self.p(node[2])}, {self.p(node[3])})", ATOM
        if op == "mean":
            return self.mean(node[1], node[2], node[3])
        if op == "surf":
            return self.surf(node)
        raise ValueError(op)

    def mean(self, kind, a, b):
        if kind == "arith":
            form = self.style.get("avg", "half_times")
            if form == "helper":
                return f"avg({self.p(a)}, {self.p(b)})", ATOM
            s = f"{self.p(a, ADD)} + {self.p(b, ADD, right=True)}"
            if form == "over2":
                return f"({s}) / 2", MUL
            if form == "juxt":                  # 0.5(a + b): a numeric literal coefficient
                half, _ = self.const(Fraction(1, 2))
                return f"{half}({s})", MUL
            half, _ = self.const(Fraction(1, 2))
            return f"{half} * ({s})", MUL
        if kind == "third":
            return f"avg({self.p(a)}, {self.p(b)})", ATOM       # only with a local avg = (a + b) / 3
        if kind == "geo":
            return f"sqrt({self.p(a, MUL)} * {self.p(b, MUL, right=True)})", ATOM
        if kind == "prod":
            return f"{self.p(a, MUL)} * {self.p(b, MUL, right=True)}", MUL
        if kind == "log":
            return f"ln_mean({self.p(a)}, {self.p(b)})", ATOM
        if kind == "ilog":
            return f"inv_ln_mean({self.p(a)}, {self.p(b)})", ATOM
        raise ValueError(kind)

    def ident(self, node):
        if node[0] != "var":
            raise ValueError(f"surface form needs an identifier, got {node!r}")
        return node[1]

    def surf(self, node):
        k = node[1]
        a = node[2:]
        P = self.p
        if k == "juxt_recip":
            return f"(2 / 2{self.ident(a[0])})", ATOM
        if k == "juxt_sq_over":
            x = self.ident(a[0])
            return f"(2{x}^2 / 2{x})", ATOM
        if k == "juxt_pair":
            x = self.ident(a[0])
            return f"(3{x} - 2{x})", ATOM
        if k == "f32_pair":
            x = self.ident(a[0])
            return f"(3{x} - 2{x})", ATOM
        if k == "negpow":
            return f"(-{self.ident(a[0])}^2)", ATOM
        if k == "negneg_pow":
            return f"(-(-{self.ident(a[0])}^2))", ATOM
        if k == "pow_m1":
            return f"({P(a[0], MUL)} * {self.ident(a[1])}^-1)", ATOM
        if k == "abcd_pres":
            c = self.ident(a[2])
            return f"(({P(a[0])}) * {c} / {c} * ({P(a[1])}))", ATOM
        if k == "abcd_trap":
            c = self.ident(a[2])
            return f"(({P(a[0])}) * ({P(a[1])}) * {c} * {c} / {c} * {c})", ATOM
        if k == "ldiv":
            return f"(({P(a[1])}) \\ ({P(a[0])}))", ATOM
        if k == "ldiv_trap":
            return f"(({P(a[0])}) \\ ({P(a[1])}))", ATOM
        if k == "abs2":
            return f"abs2({P(a[0])})", ATOM
        if k == "inv":
            return f"inv({P(a[0])})", ATOM
        if k == "dot":
            return f"(({P(a[0])}) .* ({P(a[1])}))", ATOM
        if k == "rat_slash":
            return f"(({P(a[0])}) / 4//2)", ATOM
        if k == "rat_coef":
            return f"(1//2 * ({P(a[0])}))", ATOM
        if k == "intdiv_coef":
            return f"(1/2 * ({P(a[0])}))", ATOM
        if k == "intdiv_trap":
            return f"(1/2{self.ident(a[0])})", ATOM
        if k == "call_scope_leak":
            return f"avg_leak({P(a[0])})", ATOM
        if k == "call_local_value":
            return f"avg({P(a[0])}, {P(a[1])})", ATOM
        raise ValueError(k)

    # ------------------------------------------------------------------ statements
    def assign(self, name, node, ind, flux, idx):
        t = self.e(node)[0]
        ghost = flux.get("ghost", {}).get(idx)
        if idx in flux.get("split_op", set()) and node[0] in ("add", "sub"):
            sym = "+" if node[0] == "add" else "-"
            left = self.p(node[1], ADD)
            right = self.p(node[2], ADD, right=True)
            return [f"{ind}{name} = {left} {sym}", f"{ind}    {right}"]
        lines = [f"{ind}{name} = {t}"]
        if ghost is not None:
            gop, gnode = ghost[:2]
            mode = ghost[2] if len(ghost) > 2 else "newline"
            gt = f"{gop} {self.p(gnode, POW)}"
            if mode == "newline":
                lines.append(f"{ind}    {gt}")
            elif mode == "comment":
                lines[-1] += f"  # {gt}"
            elif mode == "blockcomment":
                lines[-1] += f" #= {gt} =#"
            elif mode == "semicolon":
                lines[-1] += f"; {gt}"
            elif mode == "opassign":            # meaning name = A op B, printed as two statements
                pass
            else:
                raise ValueError(mode)
        opa = flux.get("opassign", {}).get(idx)
        if opa is not None:                     # name = A op B printed as `name = A` / `name op= B`
            lines = [f"{ind}{name} = {self.e(node[1])[0]}",
                     f"{ind}{name} {opa}= {self.p(node[2], ATOM if opa in '*/' else 0)}"]
        return lines

    def bindings(self, flux, blist, ind, keybase):
        lines = []
        i = 0
        destr = self.style.get("destructure")
        while i < len(blist):
            name, node = blist[i]
            idx = (keybase, i)
            if (destr and i + 1 < len(blist) and not flux.get("ghost", {}).get(idx)
                    and not flux.get("ghost", {}).get((keybase, i + 1))
                    and idx not in flux.get("split_op", set()) and (keybase, i + 1) not in flux.get("split_op", set())):
                n2, node2 = blist[i + 1]
                from r2_tree import vars_in
                if name not in vars_in(node2) and n2 != name:
                    lines.append(f"{ind}{name}, {n2} = {self.e(node)[0]}, {self.e(node2)[0]}")
                    i += 2
                    continue
            lines += self.assign(name, node, ind, flux, idx)
            i += 1
        return lines

    def retkw(self):
        return "" if self.style.get("implicit_return") else "return "

    def ret(self, outs):
        items = [self.e(x)[0] for x in outs]
        form = self.style.get("ret", "svector")
        if form == "tuple":
            return "(" + ", ".join(items) + ("," if len(items) == 1 else "") + ")"
        if form == "bare" and len(items) > 1:
            return ", ".join(items)
        return "SVector(" + ", ".join(items) + ")"

    def prologue(self, system, ind):
        kind = system[:-2] if system != "burgers" else "burgers"
        d = 1 if system == "burgers" else int(system[-2])
        lines = []
        fn = self.style.get("cons2prim") == "function"
        for s in ("ll", "rr"):
            u = f"u_{s}"
            if kind == "burgers":
                lines.append(f"{ind}ue_{s} = {u}[1]")
            elif fn:
                names = (["rho"] if kind == "euler" else ["h"]) + [f"v{i}" for i in range(1, d + 1)] + \
                        (["p"] if kind == "euler" else [])
                lines.append(f"{ind}" + ", ".join(f"{n}_{s}" for n in names) + f" = cons2prim({u}, equations)")
            elif kind == "euler":
                lines.append(f"{ind}rho_{s} = {u}[1]")
                for i in range(1, d + 1):
                    lines.append(f"{ind}v{i}_{s} = {u}[{i + 1}] / rho_{s}")
                ke = " + ".join(f"{u}[{i + 1}] * v{i}_{s}" for i in range(1, d + 1))
                half, _ = self.const(Fraction(1, 2))
                lines.append(f"{ind}p_{s} = (equations.gamma - 1) * ({u}[{d + 2}] - {half} * ({ke}))")
            else:
                lines.append(f"{ind}h_{s} = {u}[1]")
                for i in range(1, d + 1):
                    lines.append(f"{ind}v{i}_{s} = {u}[{i + 1}] / h_{s}")
        return lines

    def cons2prim_fn(self, system):
        kind = system[:-2]
        d = int(system[-2])
        T = STRUCTS[system][0]
        half, _ = self.const(Fraction(1, 2))
        if kind == "euler":
            vs = "\n".join(f"    v{i} = u[{i + 1}] / rho" for i in range(1, d + 1))
            ke = " + ".join(f"u[{i + 1}] * v{i}" for i in range(1, d + 1))
            return (f"@inline function cons2prim(u, equations::{T})\n    rho = u[1]\n{vs}\n"
                    f"    p = (equations.gamma - 1) * (u[{d + 2}] - {half} * ({ke}))\n"
                    f"    return SVector(rho, {', '.join(f'v{i}' for i in range(1, d + 1))}, p)\nend\n")
        vs = "\n".join(f"    v{i} = u[{i + 1}] / h" for i in range(1, d + 1))
        return (f"@inline function cons2prim(u, equations::{T})\n    h = u[1]\n{vs}\n"
                f"    return SVector(h, {', '.join(f'v{i}' for i in range(1, d + 1))})\nend\n")

    def body(self, flux, ind):
        lines = []
        sysn = flux["system"]
        lines += self.prologue(sysn, ind)
        if flux.get("local_value_avg"):
            lines.append(f"{ind}avg = 0.5")
        if flux.get("local_helper"):
            lines.append(f"{ind}{flux['local_helper']}")
        lines += self.bindings(flux, flux["bindings"], ind, "top")
        br = flux["branches"]
        keys = list(br)
        dead = flux.get("dead_return", {})
        if len(keys) == 1:
            o = keys[0]
            lines += self.bindings(flux, br[o]["bindings"], ind, o)
            if flux.get("dead_vector"):         # a bare vector statement: evaluated, discarded (SEMANTICS S8)
                lines.append(f"{ind}{self.ret(flux['dead_vector'])}")
            lines.append(f"{ind}{self.retkw()}{self.ret(br[o]['out'])}")
            if o in dead:
                lines.append(f"{ind}return {self.ret(dead[o])}")
            return lines
        form = self.style.get("branch", "if")
        if form in ("if", "if_assign"):
            for j, o in enumerate(keys):
                head = "if" if j == 0 else ("elseif" if j < len(keys) - 1 else "else")
                cond = f" orientation == {o}" if head != "else" else ""
                lines.append(f"{ind}{head}{cond}")
                lines += self.bindings(flux, br[o]["bindings"], ind + "    ", o)
                if form == "if":
                    lines.append(f"{ind}    return {self.ret(br[o]['out'])}")
                    if o in dead:
                        lines.append(f"{ind}    return {self.ret(dead[o])}")
                else:
                    for k, x in enumerate(br[o]["out"], 1):
                        lines.append(f"{ind}    res{k} = {self.e(x)[0]}")
            lines.append(f"{ind}end")
            if form == "if_assign":
                n = len(br[keys[0]]["out"])
                lines.append(f"{ind}return {self.ret([('var', f'res{k}') for k in range(1, n + 1)])}")
            return lines
        if form == "if_noelse":                 # if orientation == 1 ... return ... end; orientation 2 code after
            o1, o2 = keys
            lines.append(f"{ind}if orientation == {o1}")
            lines += self.bindings(flux, br[o1]["bindings"], ind + "    ", o1)
            lines.append(f"{ind}    return {self.ret(br[o1]['out'])}")
            lines.append(f"{ind}end")
            lines += self.bindings(flux, br[o2]["bindings"], ind, o2)
            lines.append(f"{ind}return {self.ret(br[o2]['out'])}")
            return lines
        if form == "if_default":                # orientation 2 bindings, then overridden inside an if (no new scope)
            o1, o2 = keys
            lines += self.bindings(flux, br[o2]["bindings"], ind, o2)
            lines.append(f"{ind}if orientation == {o1}")
            lines += self.bindings(flux, br[o1]["bindings"], ind + "    ", o1)
            lines.append(f"{ind}end")
            lines.append(f"{ind}return {self.ret(br[o2]['out'])}")
            return lines
        # ternary / ifelse / short-circuit: branch-local bindings are inlined into the outputs
        outs = {}
        for o in keys:
            m = {}
            for name, node in br[o]["bindings"]:
                m[name] = substitute(node, m)
            outs[o] = [substitute(x, m) for x in br[o]["out"]]
        if form == "ternary":
            cond = flux.get("ternary_cond", "orientation == 1")
            first, second = (keys[0], keys[1]) if not flux.get("ternary_swap") else (keys[1], keys[0])
            lines.append(f"{ind}return {cond} ? {self.ret(outs[first])} :")
            lines.append(f"{ind}       {self.ret(outs[second])}")
            return lines
        if form == "shortcircuit":
            lines.append(f"{ind}orientation == {keys[0]} && return {self.ret(outs[keys[0]])}")
            lines.append(f"{ind}return {self.ret(outs[keys[1]])}")
            return lines
        if form == "ifelse":
            items = [f"ifelse(orientation == 1, {self.e(a)[0]}, {self.e(b)[0]})"
                     for a, b in zip(outs[keys[0]], outs[keys[1]])]
            lines.append(f"{ind}return SVector({', '.join(items)})")
            return lines
        raise ValueError(form)

    def file(self, flux, fname="flux_case", header=""):
        sysn = flux["system"]
        T, sdef = STRUCTS[sysn]
        dirp = "orientation::Integer" if flux["direction"] == "orientation" else "normal_direction::AbstractVector"
        out = [f"# Generated by benchmark/ec_s4/review_r2 (our own code). {header}".rstrip(), "", sdef]
        if self.style.get("avg") == "helper" or flux.get("local_helper"):
            out.append(flux.get("global_avg", "@inline avg(a, b) = 0.5 * (a + b)") + "\n")
        if flux.get("extra_defs"):
            out.append(flux["extra_defs"] + "\n")
        if self.style.get("cons2prim") == "function" and sysn != "burgers":
            out.append(self.cons2prim_fn(sysn))
        out.append(f"@inline function {fname}(u_ll, u_rr, {dirp}, equations::{T})")
        if self.style.get("let") or self.style.get("begin"):
            out.append("    let" if self.style.get("let") else "    begin")
            out += self.body(flux, "        ")
            out.append("    end")
        else:
            out += self.body(flux, "    ")
        out.append("end\n")
        return "\n".join(out)


def print_case(flux, style=None, header=""):
    """{'files': {...}, 'path': 'case.jl', 'system': reader system name, 'name': 'flux_case'}."""
    pr = Printer(style)
    text = pr.file(flux, header=header)
    return {"files": {"case.jl": text, "helpers.jl": HELPERS_JL}, "path": "case.jl",
            "system": READER_SYSTEM[flux["system"]], "name": "flux_case"}
