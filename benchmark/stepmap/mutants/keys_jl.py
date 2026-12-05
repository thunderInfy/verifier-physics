"""Static keys for the s13.5 (iii) Julia mutants (base: ClimaTimeSteppers.jl's 2N low-storage step, mutate_jl.py):
the exact (A, b, c) and y-coefficients a mutated copy computes, read from its SOURCE TEXT without running it, by the
same rules as keys.py on the Python side.

Values. A tableau entry RT(e) with RT = Float64 (the element type the adapter passes, as for a Float64 state) is e
evaluated with Julia's rules (integer literals Int64; p // q an exact Rational{Int64}, its + - * // checked for Int64
overflow as Julia does, which would make the mutant fail to run: INVALID; int / int a Float64) and then converted to
Float64 (Float64(p // q) = Float64(p) / Float64(q), one correctly rounded division when |p|, |q| < 2^53, as Python's
float(Fraction) is). The probe sees that double enter with no operation: EXACT iff dyadic with denominator <= 2^20,
else FLOATING with one parse rounding (forms.float_meta). Literals in the step's statements stay exact numbers
(Int64 or Rational{Int64}).

The step. step_u! of the base copy: per stage, the three statements of the stage loop, in their (possibly swapped)
order, over symbols y (the state u on entry), t, h (dt) and F_j (the j-th right-hand-side value):
* `stage_time = <expr>` binds stage_time (local to the iteration; reading it before this statement in the same
  iteration is a use before definition: INVALID);
* `int.sol.prob.f(du, u, p, <time>, <alpha>, <beta>)` is the repository's incrementing call f(du, u, p, t, alpha,
  beta): du = alpha * F_j + beta * du, with F_j = f(u, time) a new stage (its state u and time recorded);
* `u .+= X` is u = u + X, `u .= X` is u = X.
du starts at zero (zero(u)). A stage state must come out as gamma*y + sum_j h*a_ij*F_j and a time argument as
alpha*t + c*h (keys._linear / keys._time); the key is keys._key's, under the amended y-rule (every y-coefficient here
is EXACT: the step's statements never scale u by a double)."""
from __future__ import annotations

import ast
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import keys as K  # noqa: E402

I64 = 2 ** 63
MAPS = {"LSRK54CarpenterKennedy": "LSRK54CarpenterKennedy", "LSRKEulerMethod": "LSRKEulerMethod"}


class Rat:
    """A Julia Rational{Int64} value (exact; ops raise Invalid on Int64 overflow, as Julia's checked ops throw)."""

    def __init__(self, v: Fraction):
        if abs(v.numerator) >= I64 or v.denominator >= I64:
            raise K.Invalid(f"Int64 overflow in {v}")
        self.v = v


def _chk(*xs):
    for x in xs:
        if abs(x) >= I64:
            raise K.Invalid("Int64 overflow")


def _jl_to_py(src: str) -> str:
    """A Julia arithmetic expression as Python syntax: broadcast dots dropped, A[stage] -> A_stage."""
    s = src.replace(".+", "+").replace(".-", "-").replace(".*", "*").replace("./", "/")
    s = re.sub(r"\b([ABC])\[stage\]", r"\1_stage", s)
    return s


def entry_value(src: str):
    """The Julia value of a tableau entry expression: int, Rat or float."""
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool):
            _chk(n.value)
            return n.value
        if isinstance(n, ast.Constant) and isinstance(n.value, float):
            return n.value
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            if isinstance(n.op, ast.UAdd):
                return v
            return Rat(-v.v) if isinstance(v, Rat) else -v
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.FloorDiv):         # Julia //
                if isinstance(a, float) or isinstance(b, float):
                    raise K.Invalid("// on a Float64")
                av = a.v if isinstance(a, Rat) else Fraction(a)
                bv = b.v if isinstance(b, Rat) else Fraction(b)
                if bv == 0:
                    raise K.Invalid("// by zero")
                # Julia: divgcd then checked multiplications
                _chk(av.numerator * bv.denominator, av.denominator * bv.numerator)
                return Rat(av / bv)
            if isinstance(a, float) or isinstance(b, float):
                x, y = float(a.v if isinstance(a, Rat) else a), float(b.v if isinstance(b, Rat) else b)
                return {ast.Add: x + y, ast.Sub: x - y, ast.Mult: x * y, ast.Div: x / y}[type(n.op)]
            if isinstance(n.op, ast.Div):
                if isinstance(a, Rat) or isinstance(b, Rat):
                    av = a.v if isinstance(a, Rat) else Fraction(a)
                    bv = b.v if isinstance(b, Rat) else Fraction(b)
                    return Rat(av / bv)
                if b == 0:
                    raise K.NoKey("int / 0")
                return float(a) / float(b)
            if isinstance(a, Rat) or isinstance(b, Rat):
                av = a.v if isinstance(a, Rat) else Fraction(a)
                bv = b.v if isinstance(b, Rat) else Fraction(b)
                _chk(av.numerator * bv.denominator, bv.numerator * av.denominator, av.denominator * bv.denominator)
                r = {ast.Add: av + bv, ast.Sub: av - bv, ast.Mult: av * bv}[type(n.op)]
                return Rat(r)
            r = {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b}[type(n.op)]
            _chk(r)
            return r
        raise K.NoKey(f"entry expression {ast.unparse(n)}")
    return ev(ast.parse(_jl_to_py(src), mode="eval").body)


def to_float64(v) -> Fraction:
    """RT(v) with RT = Float64, as an exact rational."""
    if isinstance(v, Rat):
        if abs(v.v.numerator) >= 2 ** 53 or v.v.denominator >= 2 ** 53:
            raise K.NoKey("Float64(p // q) with |p| or q >= 2^53: not one correctly rounded division")
        return Fraction(float(v.v))
    return Fraction(float(v))


_RT = re.compile(r"RT\((.*)\)\s*,?\s*$")


def _tuple_entries(block: str, name: str) -> list[str]:
    m = re.search(name + r"\s*=\s*\((.*?)\n\s*\)", block, re.S)
    if not m:
        raise K.NoKey(f"no {name} tuple")
    out = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line:
            continue
        mm = _RT.match(line)
        if not mm:
            raise K.NoKey(f"{name} entry {line!r} is not RT(...)")
        out.append(mm.group(1))
    return out


def _split_args(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def tables(src: str, alg: str):
    """(A, B, C) of tableau(::alg, RT) as lists of entry expression texts."""
    if alg == "LSRKEulerMethod":
        m = re.search(r"tableau\(::LSRKEulerMethod, RT\) = LowStorageRungeKutta2NTableau\((.*)\)\s*$", src, re.M)
        if not m:
            raise K.NoKey("no LSRKEulerMethod tableau line")
        tup = _split_args(m.group(1))
        if len(tup) != 3:
            raise K.NoKey("Euler tableau is not three tuples")
        out = []
        for t in tup:
            inner = t.strip()
            if not (inner.startswith("(") and inner.endswith(")")):
                raise K.NoKey("Euler tableau entry is not a tuple")
            ents = [e for e in _split_args(inner[1:-1]) if e]
            vals = []
            for e in ents:
                mm = re.fullmatch(r"RT\((.*)\)", e)
                if not mm:
                    raise K.NoKey(f"Euler entry {e!r}")
                vals.append(mm.group(1))
            out.append(vals)
        return tuple(out)
    m = re.search(r"function tableau\(::" + alg + r", RT\)(.*?)\nend\n", src, re.S)
    if not m:
        raise K.NoKey(f"no tableau for {alg}")
    block = m.group(1)
    if "LowStorageRungeKutta2NTableau(RKA, RKB, RKC)" not in block:
        raise K.NoKey("tableau does not return (RKA, RKB, RKC)")
    return tuple(_tuple_entries(block, n) for n in ("RKA", "RKB", "RKC"))


def loop_body(src: str) -> list[str]:
    """The statements of step_u!'s stage loop (comments dropped), after checking the function's other lines."""
    m = re.search(r"function step_u!\(int, cache::LowStorageRungeKutta2NIncCache\)\n(.*?)\nend\n", src, re.S)
    if not m:
        raise K.NoKey("no step_u!")
    lines = [ln.strip() for ln in m.group(1).splitlines() if ln.strip() and not ln.strip().startswith("#")]
    head = ["(; C, A, B) = cache.tableau", "du = cache.du", "(; u, p, t, dt) = int",
            "for stage in 1:n_stages(cache)"]
    if lines[:4] != head or lines[-1] != "end":
        raise K.NoKey("step_u! outside the stage loop differs from the base")
    return lines[4:-1]


class _Step:
    def __init__(self, A, B, C):
        self.A, self.B, self.C = A, B, C
        self.stages = []

    def ev(self, src: str, env: dict) -> K.Poly:
        def go(n):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
                return K.Poly.const(Fraction(n.value))
            if isinstance(n, ast.Name):
                if n.id in ("A_stage", "B_stage", "C_stage"):
                    return K.Poly.const(getattr(self, n.id[0])[env["stage"]])
                if n.id not in env or env[n.id] is None:
                    raise K.Invalid(f"{n.id} used before definition")
                return env[n.id]
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
                v = go(n.operand)
                return -v if isinstance(n.op, ast.USub) else v
            if isinstance(n, ast.BinOp):
                a, b = go(n.left), go(n.right)
                if isinstance(n.op, ast.Add):
                    return a + b
                if isinstance(n.op, ast.Sub):
                    return a - b
                if isinstance(n.op, ast.Mult):
                    return a * b
                if isinstance(n.op, (ast.Div, ast.FloorDiv)):
                    if set(b) - {()} or not b:
                        raise K.NoKey("division by a non-constant or zero")
                    return a.scale(1 / b[()])
            raise K.NoKey(f"expression {ast.unparse(n)}")
        return go(ast.parse(_jl_to_py(src), mode="eval").body)

    def run(self, body: list[str], s: int):
        env = {"u": K.Poly.sym("y"), "du": K.Poly(), "t": K.Poly.sym("t"), "dt": K.Poly.sym("h"), "p": None}
        for stage in range(s):
            env["stage"] = stage
            env["stage_time"] = None
            for st in body:
                if m := re.fullmatch(r"stage_time = (.+)", st):
                    env["stage_time"] = self.ev(m.group(1), env)
                elif m := re.fullmatch(r"int\.sol\.prob\.f\((.*)\)", st):
                    args = _split_args(m.group(1))
                    if len(args) != 6 or args[:3] != ["du", "u", "p"]:
                        raise K.NoKey(f"incrementing call {st}")
                    tt = self.ev(args[3], env)
                    alpha, beta = self.ev(args[4], env), self.ev(args[5], env)
                    if set(alpha) - {()} or set(beta) - {()}:
                        raise K.NoKey("alpha or beta not a constant")
                    self.stages.append((env["u"], tt))
                    F = K.Poly.sym(("F", len(self.stages)))
                    env["du"] = F.scale(alpha.get((), Fraction(0))) + env["du"].scale(beta.get((), Fraction(0)))
                elif m := re.fullmatch(r"u \.\+= (.+)", st):
                    env["u"] = env["u"] + self.ev(m.group(1), env)
                elif m := re.fullmatch(r"u \.= (.+)", st):
                    env["u"] = self.ev(m.group(1), env)
                else:
                    raise K.NoKey(f"statement {st}")
        return env["u"]


def key_lsrk(src: str, alg: str) -> dict:
    """The key of one map (alg) of a mutated base copy."""
    A_src, B_src, C_src = tables(src, alg)
    if not (len(A_src) == len(B_src) == len(C_src)):
        raise K.NoKey("tables of different lengths")
    A, B, C = ([to_float64(entry_value(e)) for e in tab] for tab in (A_src, B_src, C_src))
    body = loop_body(src)
    st = _Step(A, B, C)
    out = st.run(body, len(B))
    s = len(st.stages)
    rows = [K._linear(u, s, f"stage {i + 1}") for i, (u, _) in enumerate(st.stages)]
    times = [K._time(tt, f"stage {i + 1}") for i, (_, tt) in enumerate(st.stages)]
    g_out, b = K._linear(out, s, "output")
    return K._key([r[1] for r in rows], b, [t[1] for t in times], [r[0] for r in rows], g_out,
                  [t[0] for t in times], [K.ymeta(u) for u, _ in st.stages], K.ymeta(out))
