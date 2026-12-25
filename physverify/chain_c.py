"""C with loops for one step of a chain of n particles, with J rounds of the iteration. NOT trusted: Lean reads each text back
as `chainProg n D J` (`research/lagrangian-to-code/lean/CLoopReader.lean`, `C_LOOP_READER.md` there).

n and J are literals in the text, so there is one file for each pair. `z` is `q_0 .. q_(n-1), p_0 .. p_(n-1)` and `par` is
`h`. The slope D of the spring energy is an expression in `r` (the stretch of a spring at the start) and `s` (at the end).
The fixed text before the body of `step` is that of `kernel_c.py`. Compile with `-std=c99 -ffp-contract=off`.
"""

from __future__ import annotations

from .expr import E, parse
from .kernel_c import PRELUDE, c_expr

SLOPES = {
    # V(r) = r^2/2 + r^4/4 and V(r) = r^2/2 + r^4/4 + r^6/8, as `quarticD` and `sexticD` in ChainProgram.lean
    "quartic": "(r+s)*(0.5 + 0.25*(r*r + s*s))",
    "sextic": "(r+s)*(0.5 + (0.25*(r*r + s*s) + 0.125*((r*r*(r*r) + r*r*(s*s)) + s*s*(s*s))))",
}


def _for(a: int, b: int, statement: str) -> str:
    return f"for (int i = {a}; i < {b}; i++) {statement}"


def _stretch(n: int, x: str, r: str) -> list[str]:
    """r = the stretches of the n + 1 springs for the positions x. The walls do not move."""
    return [f"{r}[0] = {x}[0];", _for(1, n, f"{r}[i] = ({x}[i] - {x}[i - 1]);"), f"{r}[{n}] = (-{x}[{n - 1}]);"]


def emit(n: int, J: int, D: E, name: str = "chain") -> str:
    """The C source of one step: `static inline void step(double *restrict z, const double *restrict par)`."""
    if n < 1 or J < 1:
        raise ValueError("at least one particle and one round")
    place = "(z[i] + (par[0] * t_m[i]))"
    rounds = [
        _for(0, n, f"t_y[i] = {place};"),
        *_stretch(n, "t_y", "t_s"),
        _for(0, n + 1, f"t_d[i] = {c_expr(D, {'r': 't_r[i]', 's': 't_s[i]'})};"),
        _for(0, n, f"t_m[i] = (z[i + {n}] - (((1.0 / 2.0) * par[0]) * (t_d[i] - t_d[i + 1])));"),
    ]
    body = [
        f"double t_m[{n}], t_y[{n}], t_r[{n + 1}], t_s[{n + 1}], t_d[{n + 1}];",
        *_stretch(n, "z", "t_r"),
        _for(0, n, f"t_m[i] = z[i + {n}];"),
        f"for (int j = 0; j < {J}; j++) {{",
        *("    " + line for line in rounds),
        "}",
        _for(0, n, f"z[i] = {place};"),
        _for(0, n, f"z[i + {n}] = (((2.0 / 1.0) * t_m[i]) - z[i + {n}]);"),
    ]
    return "\n".join([
        f"/* {name}: one step of a chain of {n} particles, {J} rounds.",
        f"   z = [q_0 .. q_{n - 1}, p_0 .. p_{n - 1}], par = [h] */",
        PRELUDE,
        "static inline void step(double *restrict z, const double *restrict par) {",
        *("    " + line for line in body),
        "}"]) + "\n"


def chain(n: int, J: int, slope: str) -> str:
    """The text for one of the SLOPES."""
    return emit(n, J, parse(SLOPES[slope]), f"{slope} chain")
