"""Numbers for the extracted formulas, and for the compiled original.

`doubles` follows the C text operation by operation, so on inputs without NaN it should give the same bits as the
compiled file (built without fused multiply-add). `exact` uses rationals and refuses an irrational square root.
"""
from __future__ import annotations

import ctypes
import math
import os
import subprocess
from fractions import Fraction

from creader import KINKS, CFile, Table, leaves


class Irrational(Exception):
    pass


def root(q: Fraction) -> Fraction:
    if q < 0:
        raise Irrational("square root of a negative number")
    a, b = math.isqrt(q.numerator), math.isqrt(q.denominator)
    if a * a != q.numerator or b * b != q.denominator:
        raise Irrational(f"sqrt({q})")
    return Fraction(a, b)


def _run(table: Table, roots, env: dict, sqrt, number, sides=None, val=None) -> list:
    """val: values already known for this input, extended in place."""
    val = {} if val is None else val
    for i in table.reach(roots):
        if i in val:
            continue
        op, *a = table.nodes[i]
        if op == "num":
            val[i] = number(a[0])
        elif op == "var":
            val[i] = env[a[0]]
        else:
            x = [val[j] for j in a]
            if op == "+":
                val[i] = x[0] + x[1]
            elif op == "-":
                val[i] = x[0] - x[1]
            elif op == "*":
                val[i] = x[0] * x[1]
            elif op == "/":
                val[i] = x[0] / x[1]
            elif op == "neg":
                val[i] = -x[0]
            elif op == "sqrt":
                val[i] = sqrt(x[0])
            elif op in KINKS:
                y = 0 if op == "fabs" else x[1]
                if sides is not None:
                    sides.setdefault(i, [0, 0, 0])[0 if x[0] < y else 1 if x[0] > y else 2] += 1
                val[i] = abs(x[0]) if op == "fabs" else min(x) if op == "fmin" else max(x)
            else:
                raise ValueError(op)
    return [val[r] for r in roots]


def doubles(table, roots, env, sides=None):
    """Double arithmetic. ZeroDivisionError or ValueError where C would give inf or NaN."""
    return _run(table, roots, env, math.sqrt, float, sides)


def exact(table, roots, env):
    return _run(table, roots, env, root, Fraction)


FLAGS = ["-O2", "-ffp-contract=off", "-fno-strict-aliasing", "-w"]


class Compiled:
    """The original file, unchanged, behind a wrapper that passes structs as arrays of doubles."""

    def __init__(self, cfile: CFile, functions: list[str], checks: list[str], build_dir: str, extra=()):
        self.cfile, lines = cfile, []
        lines += ["#define main original_main", f'#include "{cfile.path}"', "#undef main", "#include <string.h>"]
        self.sizes = {}
        for fn in functions + checks:
            ps = cfile.params(fn)
            decl, call, at, out_at = [], [], 0, 0
            after = []
            for k, p in enumerate(ps):
                n = len(leaves(p.struct))
                decl.append(f"  {p.struct.name} a{k}; _Static_assert(sizeof a{k} == {n} * sizeof(double), \"layout\");")
                call.append(f"&a{k}")
                if p.const:
                    decl.append(f"  memcpy(&a{k}, in + {at}, sizeof a{k});")
                    at += n
                else:
                    after.append(f"  memcpy(out + {out_at}, &a{k}, sizeof a{k});")
                    out_at += n
            self.sizes[fn] = (at, out_at)
            if fn in checks:
                lines += [f"int audit_{fn}(const double *in) {{", *decl, f"  return {fn}({', '.join(call)}) ? 1 : 0;", "}"]
            else:
                lines += [f"void audit_{fn}(const double *in, double *out) {{", *decl,
                          f"  {fn}({', '.join(call)});", *after, "}"]
        os.makedirs(build_dir, exist_ok=True)
        base = os.path.join(build_dir, os.path.splitext(os.path.basename(cfile.path))[0])
        with open(base + "_wrap.c", "w") as f:
            f.write("\n".join(lines) + "\n")
        subprocess.run(["gcc", *FLAGS, *extra, "-shared", "-fPIC", base + "_wrap.c", "-o", base + ".so", "-lm"], check=True)
        self.lib = ctypes.CDLL(base + ".so")

    def _in(self, fn, env):
        flat = [float(env[f"{p.name}.{leaf}"]) for p in self.cfile.params(fn) if p.const for leaf in leaves(p.struct)]
        return (ctypes.c_double * max(1, len(flat)))(*flat)

    def call(self, fn: str, env: dict) -> list[float]:
        out = (ctypes.c_double * self.sizes[fn][1])()
        getattr(self.lib, "audit_" + fn)(self._in(fn, env), out)
        return list(out)

    def check(self, fn: str, env: dict) -> bool:
        return bool(getattr(self.lib, "audit_" + fn)(self._in(fn, env)))
