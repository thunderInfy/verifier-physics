"""Numbers for the extracted formulas, and for the compiled original.

`doubles` follows the C text operation by operation, so on inputs without NaN it should give the same bits as the
compiled file (built without fused multiply-add). `exact` uses rationals and refuses an irrational square root.
"""
from __future__ import annotations

import ctypes
import math
import os
import struct
import subprocess
from fractions import Fraction

from pycparser import c_ast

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


NAN = float("nan")


def length(cfile: CFile) -> int:
    """One more than the largest index written in any function of the file, and one element to spare."""
    found = [0]

    class V(c_ast.NodeVisitor):
        def visit_ArrayRef(self, n):
            if isinstance(n.subscript, c_ast.Constant) and n.subscript.value.isdigit():
                found.append(int(n.subscript.value))
            self.generic_visit(n)

    for f in cfile.functions.values():
        V().visit(f)
    return max(found) + 2


class Compiled:
    """The original file, unchanged, behind a wrapper that passes everything as arrays of doubles.

    outputs: the names the formulas claim to be the outputs of a function with array parameters. `call` returns those,
    followed by every other element that the function changed. Elements that are not inputs in env are NaN, so a read or a
    write that the reader missed is a disagreement."""

    def __init__(self, cfile: CFile, functions: list[str], checks: list[str], build_dir: str, extra=(), outputs=None):
        self.cfile, self.outputs, lines = cfile, outputs, []
        lines += ["#define main original_main", f'#include "{cfile.path}"', "#undef main"]
        self.slots = {}  # function: (names of the inputs, names of the outputs), in the order of the wrapper
        for fn in functions + checks:
            decl, call, after, names, out_names = [], [], [], [], []
            for k, p in enumerate(cfile.params(fn)):
                a = f"audit_{k}"
                if p.struct:
                    here, there = [f"{p.name}.{m}" for m in leaves(p.struct)], leaves(p.struct)
                    decl.append(f"  {p.struct.name} {a};")
                elif p.array:
                    here = there = [p.element(i) for i in range(max(length(cfile), p.size or 0))]
                    decl.append(f"  double {a}[{len(here)}];")
                else:
                    here, there = [p.name], []
                    decl.append(f"  double {a};")
                call.append(f"&{a}" if p.struct else a)
                decl.append(f"  _Static_assert(sizeof {a} == {len(here)} * sizeof(double), \"layout\");")
                if p.const or p.array:
                    decl.append(f"  __builtin_memcpy(&{a}, audit_in + {len(names)}, sizeof {a});")
                    names += here
                if not p.const:
                    after.append(f"  __builtin_memcpy(audit_out + {len(out_names)}, &{a}, sizeof {a});")
                    out_names += there
            self.slots[fn] = names, out_names
            if fn in checks:
                lines += [f"int audit_{fn}(const double *audit_in) {{", *decl, f"  return {fn}({', '.join(call)}) ? 1 : 0;", "}"]
            else:
                lines += [f"void audit_{fn}(const double *audit_in, double *audit_out) {{", *decl,
                          f"  {fn}({', '.join(call)});", *after, "}"]
        os.makedirs(build_dir, exist_ok=True)
        base = os.path.join(build_dir, os.path.splitext(os.path.basename(cfile.path))[0])
        with open(base + "_wrap.c", "w") as f:
            f.write("\n".join(lines) + "\n")
        subprocess.run(["gcc", *FLAGS, *extra, *(f"-D{d}" for d in cfile.defines), "-shared", "-fPIC", base + "_wrap.c",
                        "-o", base + ".so", "-lm"], check=True)
        self.lib = ctypes.CDLL(base + ".so")

    def _in(self, fn, env):
        flat = [float(env.get(v, NAN) if "[" in v else env[v]) for v in self.slots[fn][0]]
        return (ctypes.c_double * max(1, len(flat)))(*flat)

    def call(self, fn: str, env: dict) -> list[float]:
        names, out_names = self.slots[fn]
        given, out = self._in(fn, env), (ctypes.c_double * len(out_names))()
        getattr(self.lib, "audit_" + fn)(given, out)
        if not any("[" in v for v in out_names):
            return list(out)
        before, after = dict(zip(names, given)), dict(zip(out_names, out))
        changed = [x for v, x in after.items() if v not in self.outputs
                   and struct.pack("d", x) != struct.pack("d", before.get(v, NAN))]
        return [after.get(v, NAN) for v in self.outputs] + changed

    def check(self, fn: str, env: dict) -> bool:
        return bool(getattr(self.lib, "audit_" + fn)(self._in(fn, env)))
