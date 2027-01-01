"""Numbers for the extracted formulas, and for the compiled original.

`doubles` follows the C text operation by operation, each in its type, so on inputs without NaN it should give the same
bits as the compiled file. Two things about the build are assumed: no fused multiply-add (-ffp-contract=off), and that
`pow` is called (-fno-builtin-pow; otherwise gcc computes pow(x, 2.0) as x * x). `exact` uses rationals and refuses an
irrational root.
"""
from __future__ import annotations

import ctypes
import os
import struct
import subprocess

from pycparser import c_ast

from creader import CFile, Refused, leaves
from cvalues import Irrational, _run, doubles, exact, narrow, root, typed_leaves

__all__ = ["Compiled", "Irrational", "_run", "doubles", "exact", "root"]

FLAGS = ["-O2", "-ffp-contract=off", "-fno-builtin-pow", "-fno-builtin-powf", "-fno-strict-aliasing", "-w"]
NAN = float("nan")


def length(cfile: CFile) -> int:
    """One more than the largest index in any function of the files, and one element to spare. 64 if one is computed."""
    found = [0]

    class V(c_ast.NodeVisitor):
        def visit_ArrayRef(self, n):
            if isinstance(n.subscript, c_ast.Constant) and n.subscript.value.isdigit():
                found.append(int(n.subscript.value))
            else:
                found.append(62)
            self.generic_visit(n)

    for f in cfile.functions.values():
        V().visit(f)
    return max(found) + 2


class Compiled:
    """The original file, unchanged, behind a wrapper that takes and gives arrays of doubles.

    The wrapper converts each number to its type in C, one by one, so padding in a struct does not matter. The compiler
    checks that the type is the one the reader found. An input for a float must be the value of a float.

    outputs: the names the formulas claim to be the outputs. `call` returns those, followed by everything else behind a
    non-const pointer that the function changed; with None it returns all outputs. Whatever is not an input in env is NaN,
    so a read or a write that the reader missed is a disagreement. fixed: values of the int parameters. writes: the
    parameters that are outputs ("outputs" of the reader), None for every struct behind a non-const pointer. What a function
    leaves in a scratch parameter (`scratch` of the reader) is not an output: `call` does not give it, `filled` does."""

    def __init__(self, cfile: CFile, functions: list[str], checks: list[str], build_dir: str, extra=(), outputs=None,
                 fixed=None, writes=None):
        self.cfile, self.outputs, lines = cfile, outputs, []
        home = next((k for k, d in enumerate(cfile.defined) if functions and functions[0] in d), 0)
        if not set(functions + checks) <= set(cfile.defined[home]):
            raise Refused(f"{', '.join(functions + checks)} are not all in one source file")
        lines += ["#define main original_main", f'#include "{cfile.sources[home]}"', "#undef main"]
        self.may_be_unset = set()
        self.floats = {}  # function: names of the inputs that are floats
        self.scratch = {}  # function: names of the numbers behind its scratch parameters
        self.slots = {}  # function: (names of the inputs, names of the outputs), in the order of the wrapper
        for fn in functions + checks:
            decl, call, after, names, out_names = [], [], [], [], []
            self.floats[fn] = set()
            for k, p in enumerate(cfile.params(fn)):
                a = f"audit_{k}"
                scratch = p.name in cfile.scratch.get(fn, ())
                output = p.struct and not p.const and not scratch and (writes is None or p.name in writes)
                if p.integer:
                    call.append(f"(int){(fixed or {})[p.name]}LL")
                    continue
                if p.struct:
                    here, there = [f"{p.name}.{m}" for m in leaves(p.struct)], leaves(p.struct)
                    there, kinds = there if output else here, [k for _, k in typed_leaves(p.struct)]
                    places = [f"{a}.{m}" for m in leaves(p.struct)]
                    decl.append(f"  {p.struct.name} {a};")
                elif p.array:
                    here = there = [p.element(i) for i in range(max(length(cfile), p.size or 0))]
                    decl.append(f"  {p.kind} {a}[{len(here)}];")
                    kinds, places = [p.kind] * len(here), [f"{a}[{i}]" for i in range(len(here))]
                else:
                    here, there, kinds, places = [p.name], [], [p.kind], [a]
                    decl.append(f"  {p.kind} {a};")
                call.append(f"&{a}" if p.struct else a)
                for j, (kind, x) in enumerate(zip(kinds, places), len(names)):  # memcpy, as a member may be const
                    decl.append(f"  _Static_assert(__builtin_types_compatible_p(__typeof__({x}), {kind}), \"type\");")
                    decl.append(f"  {{ {kind} v = audit_in[{j}]; __builtin_memcpy((void *)&{x}, &v, sizeof v); }}")
                names += here
                self.floats[fn].update(v for v, kind in zip(here, kinds) if kind == "float")
                if output or p.array or scratch:
                    self.may_be_unset.update(here)
                if scratch:
                    self.scratch.setdefault(fn, []).extend(here)
                if not p.const:
                    after += [f"  audit_out[{j}] = {x};" for j, x in enumerate(places, len(out_names))]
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
        options = [*FLAGS, *cfile.cflags, *(x for x in extra if x.startswith("-")), *cfile.include,
                   *(f"-D{d}" for d in cfile.defines), "-fPIC"]
        others = {os.path.join(build_dir, f"other{k}.o"): x for k, x in enumerate(cfile.sources) if k != home}
        for made, source in others.items():
            subprocess.run(["gcc", *options, "-c", source, "-o", made], check=True)
        subprocess.run(["gcc", *options, "-shared", base + "_wrap.c", *(x for x in extra if not x.startswith("-")), *others,
                        "-o", base + ".so", "-lm"], check=True)
        self.lib = ctypes.CDLL(base + ".so")

    def _in(self, fn, env):
        if missing := {v for v in env if "[" in v} - set(self.slots[fn][0]):
            raise ValueError(f"{fn} is compiled without {sorted(missing)}")
        flat = [float(env.get(v, NAN) if v in self.may_be_unset else env[v]) for v in self.slots[fn][0]]
        for v, x in zip(self.slots[fn][0], flat):
            if v in self.floats[fn] and x == x and narrow(x) != x:
                raise ValueError(f"{fn}: the input {v} = {x!r} is not a float")
        return (ctypes.c_double * max(1, len(flat)))(*flat)

    def call(self, fn: str, env: dict) -> list[float]:
        names, out_names = self.slots[fn]
        given, out = self._in(fn, env), (ctypes.c_double * len(out_names))()
        getattr(self.lib, "audit_" + fn)(given, out)
        if self.outputs is None:
            return list(out)
        before, after = dict(zip(names, given)), dict(zip(out_names, out))
        changed = [x for v, x in after.items() if v not in self.outputs and v not in self.scratch.get(fn, ())
                   and struct.pack("d", x) != struct.pack("d", before.get(v, NAN))]
        return [after.get(v, NAN) for v in self.outputs] + changed

    def filled(self, fn: str, env: dict, filling: float) -> tuple[dict, dict]:
        """A call with every number of the scratch parameters set to `filling`: ({name: number} of everything else behind the
        non-const pointers, the same of the scratch)."""
        out_names, mine = self.slots[fn][1], self.scratch.get(fn, ())
        out = (ctypes.c_double * len(out_names))()
        getattr(self.lib, "audit_" + fn)(self._in(fn, {**env, **dict.fromkeys(mine, filling)}), out)
        after = dict(zip(out_names, out))
        return {v: x for v, x in after.items() if v not in mine}, {v: after[v] for v in mine}

    def check(self, fn: str, env: dict) -> bool:
        return bool(getattr(self.lib, "audit_" + fn)(self._in(fn, env)))
