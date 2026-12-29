"""A strict reader for C over doubles: straight-line code, and code with branches as a finite list of paths.

The C text goes through `gcc -E` (with the tiny headers written here, so no system header is parsed) and pycparser.
Function bodies are then executed on symbols. The result is a table of expression nodes, one node per distinct
expression. Anything the reader does not know is refused by name and line; nothing is skipped or guessed. A function
whose text would differ with the real headers, or at the optimisation levels we compile with, is refused too.

Accepted: local doubles, structs of doubles (nested structs and arrays in them too), assignment, `+= -= *= /=`,
+ - * /, unary minus, casts to double, `sqrt`, `fabs`, `fmin`, `fmax`, file-scope `static const double`, calls to other
functions of the source files as a statement or inside an expression, `return` as the last statement. Parameters:
numbers by value, pointers to structs, and `double *f` or `double u[3]`; `*f` is `f[0]`. `&x` of a local is an argument.

Integers. An `int` is a number known while reading: a literal, a parameter whose value the caller of `extract` fixes,
a local, `+ - * %` of these, or what an own `int` function returns. It can be an index, and C converts it to double
exactly. What is read holds for the fixed values only. Overflow, `% 0` and integer `/` are refused.

Inputs and outputs. A const pointer is only read. A struct behind a non-const pointer is an output: every member must be
set, and none may be read before. An element of a non-const array is an input if some path reads it before writing it, an
output if some path writes it, or both. Every path must write every output. If one element of `double f[3]` is written,
all three must be. Elements that are neither are not mentioned in the result. With `outputs` (names of parameters) the
caller says what is expected: everything else is an input, a write to it is refused, and so is an output never written.

Overlap. The formulas treat what two parameters point to as separate. This matters if a path writes through one and then
reads or writes through the other. Each such pair is listed under "assumes" in the result. For all other pairs every read
sees the value from before the call, so the formulas also hold if they overlap. Two pointer arguments of a call inside
the files may not refer to the same object if one of them is written to.

`extract` accepts nothing else. `extract_paths` also accepts `if`, `else`, `?:`, blocks with C scope, and `return` in a
branch. It runs the function once per path. A condition is built from `< <= > >= == !=` between double expressions and
calls of own `int` functions with `&& || !`; only the comparisons C would evaluate are recorded, in order. All paths are
kept, also impossible ones. The formulas are over the reals, where "not a < b" is "a >= b". With NaN that is false in C
(both are false), so inputs that produce NaN or infinity are outside what the paths describe.

Opaque calls. `extract_paths` does not read the body of a function named in `opaque`. It records the arguments
(Path.calls) and puts a fresh symbol, such as `estimate#1.speed[0]`, in everything the callee can write through its
parameters. pieces.py joins such a cut again.

pycparser is a development-only package: `uv run --with pycparser python ...`.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections import ChainMap
from fractions import Fraction

from pycparser import c_ast, c_generator, c_parser

from cvalues import (Argument, Call, Comparison, Param, Path, Ref, Refused, Store, Struct, Table, cell, describe, flat,
                     fresh, leaves, own_lines, place)
from cvalues import where as _where

__all__ = ["CFile", "Comparison", "Param", "Path", "Refused", "Struct", "Table", "describe", "formula", "leaves"]

HEADERS = {
    "math.h": "double sqrt(double); double fabs(double); double fmin(double, double); double fmax(double, double);\n",
    "stdlib.h": "\n",
    "stdbool.h": "#define bool _Bool\n#define true 1\n#define false 0\n",
    "stddef.h": "#define NULL ((void *)0)\ntypedef unsigned long size_t;\n",
    "stdio.h": "typedef struct audit_file FILE;\n",
}
BUILDS = (["-O2", "-fPIC"], ["-O0", "-fPIC"])  # how evaluate.py and branches.py compile the original
MATH = {"sqrt": 1, "fabs": 1, "fmin": 2, "fmax": 2}
KINKS = ("fabs", "fmin", "fmax")
COMPARE = ("<", "<=", ">", ">=", "==", "!=")
INT = (-2**31, 2**31 - 1)
MAX_PATHS = 256
STOP_COUNTING = 4096


def _text(node) -> str:
    return c_generator.CGenerator().visit(node)


class CFile:
    path_now: Path | None = None  # the path being read; None while reading straight-line code
    plan: list = []  # outcomes of its first comparisons; every later one is taken as true
    defines: tuple = ()
    globals: dict = {}
    opaque: tuple = ()  # functions whose calls are recorded, not read
    inside: str | None = None  # the outermost call inside an expression that is being read
    unexpected: frozenset = frozenset()  # non-const pointer parameters that are not among the expected outputs

    def __init__(self, path: str, table: Table | None = None, defines=(), sources=(), include=()):
        """defines: "NAME" or "NAME=VALUE", given to gcc as -D here and wherever the original is compiled. sources: the
        other C files of the program; include: folders for -I. A name with two meanings is refused, here or when used."""
        self.path = os.path.abspath(path)
        self.sources = [self.path, *map(os.path.abspath, sources)]
        self.include = [f"-I{os.path.abspath(d)}" for d in include]
        self.table = table or Table()
        self.defines = tuple(defines)
        for d in self.defines:
            if not re.fullmatch(r"[A-Za-z_]\w*(=[^\n]*)?", d):
                raise Refused(f"option -D {d!r} is not NAME or NAME=VALUE")
        if len(set(self.sources)) < len(self.sources):
            raise Refused("a source file is named twice")
        for folder in {*map(os.path.abspath, include), *map(os.path.dirname, self.sources)}:
            for name in HEADERS:
                if os.path.exists(os.path.join(folder, name)):
                    raise Refused(f"{folder} has its own {name}")
        self.structs: dict[str, Struct] = {}
        self.typedefs: dict = {}  # name: a Struct, or the text of any other type
        self.functions: dict[str, c_ast.FuncDef] = {}
        self.globals = {}  # name: Decl, or None if two files disagree
        self.prototypes: dict[str, list] = {}
        self.seen: list[dict] = []  # per source file: {function or global: position of its first full declaration}
        self.defined: list[dict] = []  # per source file: {function: position of its definition}
        self.inexact: list[str] = []  # decimal literals that are not equal to their double
        self.differs: dict[str, str] = {}  # functions and globals whose text depends on what the stub headers hide
        with tempfile.TemporaryDirectory() as d:
            for name, text in HEADERS.items():
                with open(os.path.join(d, name), "w") as f:
                    f.write(text)
            for source in self.sources:
                self._load(source, d)

    def _load(self, source: str, stubs: str):
        options = [f"-D{d}" for d in self.defines]
        r, *real = (subprocess.run(["gcc", "-E", *flags, *self.include, *options, source], capture_output=True, text=True)
                    for flags in (["-nostdinc", "-I", stubs], *BUILDS))
        for x in (r, *real):
            if x.returncode:
                raise Refused("gcc -E failed: " + x.stderr.strip()[:400])
        own = own_lines(r.stdout, stubs)
        other = [own_lines(x.stdout, stubs, {file for file, _ in own}) for x in real]
        text = "\n".join(row.replace(f'"{self.path}"', '""') if row.startswith("# ") else row
                         for row in r.stdout.split("\n"))
        try:
            tree = c_parser.CParser().parse(text, "" if source == self.path else source)
        except Exception as e:  # pycparser raises its own ParseError, moved between versions
            raise Refused(f"the C parser failed: {e}") from e
        self.seen.append({})
        self.defined.append({})
        for k, ext in enumerate(tree.ext):
            if isinstance(ext, c_ast.Typedef):
                self._typedef(ext)
            elif isinstance(ext, c_ast.FuncDef):
                self._define(ext, k)
            elif isinstance(ext, c_ast.Decl) and isinstance(ext.type, c_ast.FuncDecl):
                self.prototypes.setdefault(ext.name, []).append(ext)
                if ext.type.args:
                    self.seen[-1].setdefault(ext.name, k)
            elif isinstance(ext, c_ast.Decl) and ext.name:
                same = ext.name not in self.globals or self._same(ext, self.globals[ext.name])
                self.globals[ext.name] = ext if same else None
                self.seen[-1].setdefault(ext.name, k)
        for theirs in other:
            for at in sorted(own.keys() | theirs.keys()):
                if own.get(at) != theirs.get(at):
                    self._differs(tree, *at, own.get(at, "nothing"), theirs.get(at, "nothing"))

    @staticmethod
    def _same(a, b) -> bool:
        """The same text from the same line, as when two source files include one header."""
        return b is not None and (a.coord.file, a.coord.line) == (b.coord.file, b.coord.line) and _text(a) == _text(b)

    def _define(self, ext, k: int):
        name = ext.decl.name
        if name in MATH:
            raise Refused(f"{_where(ext)}: the file defines its own {name}")
        if name in self.functions and not ("static" in ext.decl.storage and self._same(ext, self.functions[name])):
            raise Refused(f"{_where(ext)}: {name} is also defined at {_where(self.functions[name])}")
        self.functions[name] = ext
        self.defined[-1][name] = k
        self.seen[-1].setdefault(name, k)

    def _differs(self, tree, file, line, mine, theirs):
        """Charge a difference to the function or global it is in. A difference in a type is refused at once."""
        last = max((e for e in tree.ext if e.coord and (e.coord.file or self.path) == file and e.coord.line <= line),
                   key=lambda e: e.coord.line, default=None)
        what = (f"{place(line, '' if file == self.path else file)}: with the real headers and options the compiler sees "
                f"{theirs[:80]}, the reader sees {mine[:80]}")
        if isinstance(last, c_ast.FuncDef):
            self.differs.setdefault(last.decl.name, what)
        elif isinstance(last, c_ast.Decl) and last.name:
            self.differs.setdefault(last.name, what)
        elif last is None or isinstance(last, c_ast.Typedef):
            raise Refused(what)

    # types -----------------------------------------------------------------------------------------------------
    def _typedef(self, t):
        kind = _text(t.type)
        if isinstance(t.type, c_ast.TypeDecl) and isinstance(t.type.type, c_ast.Struct) and t.type.type.decls:
            kind = Struct(t.name, tuple((d.name, self._member(d)) for d in t.type.type.decls))
            self.structs[t.name] = kind
        if self.typedefs.setdefault(t.name, kind) != kind:
            raise Refused(f"{_where(t)}: type {t.name} is not the same in all source files")

    def _member(self, d):
        """'double', a Struct, the size of an array of doubles, or None if the reader does not know the member."""
        if isinstance(d.type, c_ast.ArrayDecl):
            size = getattr(d.type.dim, "value", "")
            return int(size) if self._plain(d.type.type) == "double" and re.fullmatch("[1-9][0-9]*", size) else None
        return self._plain(d.type)

    def _plain(self, t):
        """'double', a Struct, or None if the type is something else."""
        if isinstance(t, c_ast.TypeDecl) and isinstance(t.type, c_ast.IdentifierType) and set(t.quals) <= {"const"}:
            names = t.type.names
            if names == ["double"]:
                return "double"
            if len(names) == 1:
                return self.structs.get(names[0])
        return None

    @staticmethod
    def _int(t) -> bool:
        return isinstance(t, c_ast.TypeDecl) and getattr(t.type, "names", None) == ["int"] and set(t.quals) <= {"const"}

    def _decl(self, name: str):
        if name in self.functions:
            return self.functions[name].decl
        if name in self.opaque and name in self.prototypes:
            return next((d for d in self.prototypes[name] if d.type.args), self.prototypes[name][0])
        raise Refused(f"no function {name} in the file")

    def params(self, name: str) -> list[Param]:
        return self._params(self._decl(name), name)

    def _params(self, decl, name: str) -> list[Param]:
        args = decl.type.args.params if decl.type.args else []
        if len(args) == 1 and isinstance(args[0], c_ast.Typename) and _text(args[0]) == "void":
            return []
        out = []
        for p in args:
            t = getattr(p, "type", None)
            pointer, array = isinstance(t, c_ast.PtrDecl), isinstance(t, c_ast.ArrayDecl)
            kind = self._plain(t.type if pointer or array else t)
            what = f"{_where(p)}: parameter {getattr(p, 'name', '?')} of {name}"
            if pointer and isinstance(kind, Struct) and set(t.quals) <= {"const", "restrict"}:
                out.append(Param(p.name, kind, "const" in t.type.quals))
            elif self._int(t) or kind == "double" and not pointer and not array:
                out.append(Param(p.name, None, True, integer=self._int(t), readonly="const" in t.quals))
            elif kind == "double" and set(t.quals if pointer else t.dim_quals) <= ({"const"} if pointer else set()):
                size = self._literal(t.dim, f"{what}: size") if array and t.dim is not None else None
                out.append(Param(p.name, None, "const" in t.type.quals, True, size))
            else:
                raise Refused(f"{what} is not a double, an int, a plain array of doubles, or a pointer to a double or a struct")
        return out

    def _returns(self, name: str, decl=None) -> str:
        t = (decl or self._decl(name)).type.type
        names = getattr(getattr(t, "type", None), "names", None)
        return names[0] if names in (["void"], ["double"], ["int"]) else _text(t)

    def _declared(self, name: str, caller: str) -> bool:
        """Whether the compiler has seen `name` in full where caller uses it, in every file that has caller."""
        return all(seen.get(name, k + 1) <= k for seen, defined in zip(self.seen, self.defined)
                   for k in [defined.get(caller)] if k is not None)

    def _agree(self, fn: str, at):
        """The compiler trusts the declaration it sees, so every one of them must fit the definition."""
        def shape(decl):
            return self._returns(fn, decl), [(p.struct, p.const, p.array, p.integer) for p in self._params(decl, fn)]

        for d in self.prototypes.get(fn, []):
            if self._returns(fn, d) != self._returns(fn) or d.type.args and shape(d) != shape(self._decl(fn)):
                raise Refused(f"{_where(at)}: call of {fn}, whose declaration at {_where(d)} does not fit its definition")

    def _literal(self, node, what: str) -> int:
        """The value of a decimal integer literal; everything else is refused."""
        if isinstance(node, c_ast.Constant) and node.type == "int" and re.fullmatch("0|[1-9][0-9]*", node.value):
            return int(node.value)
        raise Refused(f"{what} {_text(node)} is not a decimal integer literal")

    # execution -------------------------------------------------------------------------------------------------
    def _set_up(self, name: str, fixed, outputs, opaque):
        self.assumes, self.fixed, self.opaque = {}, dict(fixed or {}), tuple(opaque)
        ps = self.params(name)
        for p in ps:
            if p.integer and p.name not in self.fixed:
                raise Refused(f"{_where(self._decl(name))}: parameter {p.name} of {name} is not a double; it is an int and "
                              "needs a fixed value")
        for x, value in self.fixed.items():
            if x not in {p.name for p in ps if p.integer}:
                raise Refused(f"{name} has no int parameter {x} to fix")
            if type(value) is not int or not INT[0] <= value <= INT[1]:
                raise Refused(f"the fixed value {value!r} of {x} is not an int")
        writable = {p.name for p in ps if not p.const}
        if outputs is not None and not set(outputs) <= writable:
            raise Refused(f"{name} cannot write to {', '.join(sorted(set(outputs) - writable))}, expected as output")
        self.expected = outputs
        self.unexpected = frozenset() if outputs is None else frozenset(writable - set(outputs))
        for fn in self.opaque:
            if fn == name or fn in MATH or fn not in self.functions and fn not in self.prototypes:
                raise Refused(f"{fn} cannot be opaque: it is not another function declared in the files")

    def extract(self, name: str, fixed=None, outputs=None) -> dict:
        """Run the function on symbols named `a.x` (member), `u[0]` (element) or `g` (double). Refuses every branch.

        fixed: {int parameter: value}; outputs: the pointer parameters expected to be written, None for no check.
        "inputs": (parameter, members or indices read, nothing for a double); "names": the same as symbol names;
        "out_names", "out"; "outputs": the parameters written; "assumes": pairs of parameters that must not overlap;
        "defines": the -D options; "fixed"."""
        self.path_now = None
        self._set_up(name, fixed, outputs, ())
        result, outs = self._finish(name, [self._run(name)], [""])
        return {**result, "out": outs[0]}

    def extract_paths(self, name: str, fixed=None, outputs=None, opaque=()) -> dict:
        """Like extract, with "paths" (a list of Path) in place of "out". Refuses if any path is refused."""
        self._set_up(name, fixed, outputs, opaque)
        paths, runs, count, self.plan, self.blocks, self.done = [], [], 0, [], {}, set()
        try:
            while self.plan is not None:
                self.path_now = now = Path([], [], [], [])
                try:
                    run = self._run(name)
                except Refused as e:
                    raise Refused(f"{e} [path: {now.name()}]" if now.conditions else str(e)) from None
                count += 1
                if count <= MAX_PATHS:
                    paths.append(now)
                    runs.append(run)
                if count == STOP_COUNTING:
                    raise Refused(f"{name} has at least {count} paths; the limit is {MAX_PATHS}")
                taken = [t for _, t in now.conditions]
                while taken and not taken[-1]:
                    taken.pop()
                self.plan = taken[:-1] + [False] if taken else None
        finally:
            self.path_now = None
        if count > MAX_PATHS:
            raise Refused(f"{name} has {count} paths; the limit is {MAX_PATHS}")
        for st in (st for items in self.blocks.values() for st in items):
            if id(st) not in self.done:
                raise Refused(f"{_where(st)}: statement of kind {type(st).__name__} is not reached on any path")
        result, outs = self._finish(name, runs, [f" [path: {p.name()}]" for p in paths])
        for p, out in zip(paths, outs):
            p.out, p.out_names = out, tuple(result["out_names"])
        return {**result, "paths": paths}

    def _run(self, name: str) -> list:
        """The arguments after one execution: a Ref for a pointer, a cell for a number."""
        self.depth, self.written, self.inside = 0, {}, None
        args = []
        for p in self.params(name):
            const = p.const or p.name in self.unexpected
            if p.struct:
                args.append(Ref(fresh(p.struct, p.name, self.table, p.name if const else None), const))
            elif p.array:
                args.append(Ref(Store(None, p.name), const))
            else:
                args.append(cell(self.table.num(self.fixed[p.name]), "int") if p.integer else cell(self.table.var(p.name)))
        if self._call(name, args, None) is not None:
            raise Refused(f"{name} returns a value; only output through a pointer is read here")
        for p, a in zip(self.params(name), args):
            for leaf, v in zip(leaves(p.struct), flat(a.store)) if p.struct else ():
                if v is None:
                    raise Refused(f"{name} never sets {p.name}->{leaf}")
        return args

    def _finish(self, name: str, runs: list, labels: list) -> tuple[dict, list]:
        """Inputs and outputs over all paths, and the output nodes of each path in the order of out_names."""
        ps = self.params(name)
        outputs = [p.name for p in ps if p.struct and not p.const and p.name not in self.unexpected]
        if len(outputs) > 1:
            raise Refused(f"{name} has more than one non-const pointer to a struct; at most one is expected")
        inputs, names, out_names, outs = [], [], [], [[] for _ in runs]
        for k, p in enumerate(ps):
            if p.struct:
                members = leaves(p.struct)
                if p.name not in outputs:
                    inputs.append((p.name, members))
                    names += [f"{p.name}.{m}" for m in members]
                else:
                    out_names += members
                    for out, args in zip(outs, runs):
                        out += flat(args[k].store)
            elif p.array:
                stores = [args[k].store for args in runs]
                read, written = (sorted(set().union(*sets)) for sets in ([s.read for s in stores], [s.written for s in stores]))
                if written:
                    outputs.append(p.name)
                elif not p.const and self.expected is None:
                    raise Refused(f"{name} never writes to {p.name}, which is not const; name the expected outputs")
                elif p.name in (self.expected or ()):
                    raise Refused(f"{name} never writes to {p.name}, expected as output")
                if written and p.size is not None:
                    written = list(range(p.size))
                for out, s, label in zip(outs, stores, labels):
                    for i in written:
                        if i not in s.written:
                            raise Refused(f"{name} never sets {p.element(i)}{label}")
                        out.append(s[i])
                inputs.append((p.name, read))
                names += map(p.element, read)
                out_names += map(p.element, written)
            elif not p.integer:
                inputs.append((p.name, []))
                names.append(p.name)
        if not out_names:
            raise Refused(f"{name} writes through no pointer parameter; there is no output to read")
        if len(set(out_names)) < len(out_names):
            raise Refused(f"{name}: two outputs have the same name")
        order = [p.name for p in ps]
        assumes = [{"apart": sorted(pair, key=order.index), "why": why} for pair, why in self.assumes.items()]
        return {"parameters": order, "inputs": inputs, "names": names, "out_names": out_names, "assumes": assumes,
                "defines": list(self.defines), "fixed": dict(self.fixed), "outputs": outputs}, outs

    def _touch(self, store, node, write: bool):
        """Note an access to what a parameter of the function under study points to, for the overlap rule."""
        root = getattr(store, "root", None)
        if root is None:
            return
        for other, where in self.written.items():
            if other != root:
                self.assumes.setdefault(frozenset((other, root)), f"{_where(node)} {'writes' if write else 'reads'} "
                                        f"through {root} after {where} wrote through {other}")
        if write:
            self.written.setdefault(root, _where(node))

    def _arguments(self, st, fn: str, args: list, env, caller: str) -> list:
        """The arguments of a call, checked against the parameters: a new cell for a number, otherwise a Ref."""
        if fn not in self.functions and fn not in self.opaque:
            raise Refused(f"{_where(st)}: call of {fn}, which is not defined in the file")
        self._agree(fn, st)
        ps, out, declared = self.params(fn), [], self._declared(fn, caller)
        if len(ps) != len(args):
            raise Refused(f"{_where(st)}: call of {fn} with {len(args)} arguments for {len(ps)} parameters")
        if not declared and not all(fn in d for d in self.defined if caller in d):
            raise Refused(f"{_where(st)}: call of {fn}, which is in another file and not declared before {caller}")
        for p, a in zip(ps, args):
            if p.integer:
                out.append(cell(self._known(a, env), "int"))
                continue
            if not p.struct and not p.array:
                is_int, value = self._expr(a, env)
                if is_int and not declared:
                    raise Refused(f"{_where(st)}: integer argument of {fn}, which is defined later; without a prototype "
                                  "C would not convert it")
                out.append([value])
                continue
            ref = self._pointer(a, env)
            if ref.store.struct != p.struct:
                raise Refused(f"{_where(st)}: argument for {p.name} of {fn} points to another type")
            out.append(Ref(ref.store, ref.const, ref.sizes))
        refs = [a for a in out if isinstance(a, Ref)]
        for x in refs:
            if not x.const and sum(y.store is x.store for y in refs) > 1:
                raise Refused(f"{_where(st)}: {fn}: a struct or array that is written to is passed twice")
        return [cell(*a) if isinstance(a, list) else a for a in out]

    def _call(self, name, args, at):
        """args: a Ref for a pointer, a cell for a number. Returns (is_int, node), or None without a returned value."""
        if name not in self.functions:
            raise Refused(f"no function {name} in the file")
        if name in self.differs:
            raise Refused(self.differs[name])
        self.depth += 1
        if self.depth > 20:
            raise Refused(f"{name}: calls nested more than 20 deep")
        env = ChainMap({})
        for p, a in zip(self.params(name), args, strict=True):
            env[p.name] = a
            if isinstance(a, Ref):
                a.const = a.const or p.const
                a.sizes = (*a.sizes, p.size) if p.size is not None else a.sizes
            else:
                a.const = p.readonly
        body = self.functions[name].body.block_items or []
        result = None
        if self.path_now:
            self.blocks[name] = body
        for k, st in enumerate(body):
            if isinstance(st, c_ast.Return) and k != len(body) - 1:
                raise Refused(f"{_where(st)}: return before the end of {name}")
            if self._statement(st, env, name):
                result = self.returned
                break
        self.depth -= 1
        return result

    def _value(self, node, fn: str, args: list, env):
        """(is_int, node) of a call inside an expression. C fixes no order there, so nothing in it may write out."""
        if fn not in self.functions and fn not in self.opaque:
            raise Refused(f"{_where(node)}: call of {fn} inside an expression, and it is not defined in the file")
        caller = self.running
        if not self._declared(fn, caller):
            raise Refused(f"{_where(node)}: call of {fn} inside an expression before it is declared")
        given = self._arguments(node, fn, args, env, caller)
        before, self.inside = self.inside, self.inside or f"{fn}, called inside an expression at {_where(node)}"
        if fn not in self.opaque:
            result = self._call(fn, given, node)
        elif self._returns(fn) == "double":
            result = False, self._opaque(node, fn, args, given, True)
        else:
            raise Refused(f"{_where(node)}: the value of {fn}, which is opaque and does not return a double")
        self.inside, self.running = before, caller
        if result is None:
            raise Refused(f"{_where(node)}: {fn} returns no value here")
        return result

    def _opaque(self, st, fn: str, args: list, given: list, used: bool = False) -> int | None:
        """Record a call without reading the callee, and put fresh symbols where it can write."""
        for x, d in self.globals.items():
            t = d and (d.type.type if isinstance(d.type, c_ast.ArrayDecl) else d.type)
            if not isinstance(t, c_ast.TypeDecl) or "const" not in t.quals:
                raise Refused(f"{_where(st)}: {fn} is opaque and could write to the global {x}")
        if fn in self.differs:
            raise Refused(self.differs[fn])
        now, T = self.path_now, self.table
        call = Call(fn, 1 + sum(c.function == fn for c in now.calls), [], len(now.conditions), st.coord.line, st.coord.file)
        label, ps, writes = f"{fn}#{call.number}", self.params(fn), []
        for k, (p, a, node) in enumerate(zip(ps, given, args), 1):
            arg = Argument(k, p.name or f"argument{k}", _text(node))
            call.arguments.append(arg)
            if not isinstance(a, Ref):
                arg.value = a[0]
                continue
            if not p.const:
                self._may_write(a, st)
            if p.struct:
                keys = leaves(p.struct)
                arg.before = {f"{arg.name}.{m}": v for m, v in zip(keys, flat(a.store))}
            else:
                sizes = a.sizes if not p.const or p.size is None else (*a.sizes, p.size)
                if not sizes or (p.size or 0) > min(sizes):
                    raise Refused(f"{_where(st)}: how many elements {arg.text} has for the opaque {fn} is not known")
                for i in range(max(sizes)):
                    if i not in a.store:  # the callee may read it, so it counts as an input
                        a.store[i] = T.var(f"{a.store.root}[{i}]")
                        a.store.read.add(i)
                keys = [f"{arg.name}[{i}]" for i in range(max(sizes))]
                arg.before = {m: a.store[i] for i, m in enumerate(keys)}
            if p.const:
                if None in arg.before.values():
                    raise Refused(f"{_where(st)}: {arg.text} is passed to the opaque {fn} before it is set")
                continue
            arg.after = {m: T.var(f"{label}.{arg.name}.{m}" if p.struct else f"{label}.{m}") for m in keys}
            writes.append((a.store, fresh(p.struct, a.store.root, T, f"{label}.{arg.name}") if p.struct
                           else dict(enumerate(arg.after.values()))))
        for p, a in [*zip(ps, given)] * 2:  # reads and writes in any order: a written argument is apart from all others
            if isinstance(a, Ref):
                self._touch(a.store, st, False)
                if not p.const:
                    self._touch(a.store, st, True)
        for store, new in writes:
            store.update(new)
            store.written.update(new)
        now.calls.append(call)
        call.result = T.var(f"{label}.return") if used else None
        return call.result

    def _block(self, st, env, name) -> bool:
        """A block, or the single statement of an arm, in its own scope. True if it returned from the function."""
        items = (st.block_items or []) if isinstance(st, c_ast.Compound) else [st]
        self.blocks[id(st)] = items
        inner = env.new_child()
        return any(self._statement(s, inner, name) for s in items)  # any() stops at the first return

    def _statement(self, st, env, name) -> bool:
        """Execute one statement. True if it returned from the function."""
        self.running = name
        if self.path_now:
            self.done.add(id(st))
        if isinstance(st, c_ast.Return):
            self.returned = self._return(st, env, name)
            return True
        if self.path_now:
            if isinstance(st, c_ast.If):
                arm = st.iftrue if self._condition(st.cond, env) else st.iffalse
                return arm is not None and self._block(arm, env, name)
            if isinstance(st, c_ast.Compound):
                return self._block(st, env, name)
            self.path_now.lines.append((st.coord.file, st.coord.line, st.coord.column))
        if isinstance(st, c_ast.Decl):
            kind = self._plain(st.type)
            if kind is None and not self._int(st.type) or st.storage:
                raise Refused(f"{_where(st)}: declaration of {st.name} is not a plain double, int or struct of doubles")
            if st.name in env.maps[0]:
                raise Refused(f"{_where(st)}: {st.name} is declared twice")
            if kind == "double" or kind is None:  # in scope, and not set, inside its own initial value
                env[st.name] = new = cell(None, kind or "int", "const" in st.type.quals)
                if st.init is not None:
                    new[0] = self._double(st.init, env) if kind else self._known(st.init, env)
            elif st.init is None:
                env[st.name] = fresh(kind, None, self.table)
            else:
                raise Refused(f"{_where(st)}: struct {st.name} is declared with a value")
        elif isinstance(st, c_ast.Assignment):
            if st.op not in ("=", "+=", "-=", "*=", "/="):
                raise Refused(f"{_where(st)}: assignment with {st.op}")
            if self._is_int(st.lvalue, env):
                e = st.rvalue if st.op == "=" else c_ast.BinaryOp(st.op[0], st.lvalue, st.rvalue, st.coord)
                env[st.lvalue.name][0] = self._known(e, env)
                return False
            value = self._double(st.rvalue, env)
            if st.op != "=":
                value = self._arithmetic(st.op[0], self._double(st.lvalue, env), value)
            store, key = self._place(st.lvalue, env, write=True)
            if isinstance(store.get(key), dict):
                raise Refused(f"{_where(st)}: assignment to a whole struct or array")
            store.written.add(key)
            self._touch(store, st, True)
            store[key] = value
        elif isinstance(st, c_ast.FuncCall):
            fn, args = self._fn(st)
            if fn in MATH:
                raise Refused(f"{_where(st)}: the value of {fn} is not used")
            given = self._arguments(st, fn, args, env, name)
            if fn in self.opaque:
                self._opaque(st, fn, args, given)
            else:
                self._call(fn, given, st)
        else:
            raise Refused(f"{_where(st)}: statement of kind {type(st).__name__}")
        return False

    def _return(self, st, env, name):
        kind = self._returns(name)
        if (st.expr is None) != (kind == "void"):
            raise Refused(f"{_where(st)}: return with{'' if st.expr else 'out'} a value in {name}, which returns {kind}")
        if kind not in ("void", "double", "int"):
            raise Refused(f"{_where(st)}: {name} returns {kind}, not a double or an int")
        if kind == "void":
            return None
        return (True, self._known(st.expr, env)) if kind == "int" else (False, self._double(st.expr, env))

    def _condition(self, node, env) -> bool:
        """The outcome of a condition on the current path. Records each comparison that C evaluates."""
        if isinstance(node, c_ast.UnaryOp) and node.op == "!":
            return not self._condition(node.expr, env)
        if isinstance(node, c_ast.BinaryOp) and node.op in ("&&", "||"):
            left = self._condition(node.left, env)
            return left if left == (node.op == "||") else self._condition(node.right, env)
        if isinstance(node, c_ast.BinaryOp) and node.op in COMPARE:
            (li, l), (ri, r) = self._expr(node.left, env), self._expr(node.right, env)
            if li and ri:
                raise Refused(f"{_where(node)}: comparison of integers")
            seen = self.path_now.conditions
            taken = self.plan[len(seen)] if len(seen) < len(self.plan) else True
            seen.append((Comparison(node.op, l, r, node.coord.line, node.coord.column,
                                    _text(node), node.coord.file), taken))
            return taken
        if isinstance(node, c_ast.FuncCall) and self._is_int(node, env):
            taken = self.table.nodes[self._expr(node, env)[1]][1] != 0
            self.path_now.known.append((node.coord.file, node.coord.line, node.coord.column, taken))
            return taken
        what = f"operator {node.op}" if hasattr(node, "op") else f"expression of kind {type(node).__name__}"
        raise Refused(f"{_where(node)}: {what} used as a condition; only comparisons of doubles and own int functions are read")

    def _is_int(self, node, env) -> bool:
        """The C type of a number expression, which for ?: depends on both arms."""
        if isinstance(node, c_ast.TernaryOp):
            return self._is_int(node.iftrue, env) and self._is_int(node.iffalse, env)
        if isinstance(node, c_ast.UnaryOp):
            return node.op in ("-", "+") and self._is_int(node.expr, env)
        if isinstance(node, c_ast.BinaryOp):
            return self._is_int(node.left, env) and self._is_int(node.right, env)
        if isinstance(node, c_ast.ID):
            return getattr(env.get(node.name), "kind", None) == "int"
        if isinstance(node, c_ast.FuncCall) and isinstance(node.name, c_ast.ID):
            fn = node.name.name
            return (fn in self.functions or fn in self.opaque) and self._returns(fn) == "int"
        return isinstance(node, c_ast.Constant) and node.type == "int"

    def _number(self, v: int, node) -> int:
        """The value of an integer node, which must fit an int."""
        value = int(self.table.nodes[v][1])
        if not INT[0] <= value <= INT[1]:
            raise Refused(f"{_where(node)}: integer overflow: {value} in {_text(node)} does not fit an int")
        return value

    def _known(self, node, env) -> int:
        """The node of an integer expression."""
        is_int, v = self._expr(node, env)
        if not is_int:
            raise Refused(f"{_where(node)}: {_text(node)} is a double where an int is needed")
        return self.table.num(self._number(v, node))

    def _integer(self, node, left: int, right: int) -> int:
        """+ - * % on known integers, as C computes them."""
        a, b = self._number(left, node), self._number(right, node)
        if node.op == "%":
            if b == 0 or (a, b) == (INT[0], -1):
                raise Refused(f"{_where(node)}: {_text(node)} is {a} % {b}, which C does not define")
            value = abs(a) % abs(b) * (-1 if a < 0 else 1)  # the sign of the left side
        else:
            value = a + b if node.op == "+" else a - b if node.op == "-" else a * b
        v = self.table.num(value)
        self._number(v, node)
        return v

    def _index(self, node, env) -> int:
        """The subscript of an array element."""
        sub = node.subscript
        if isinstance(sub, c_ast.Constant) or not self._is_int(sub, env):
            return self._literal(sub, f"{_where(node)}: index")
        i = self._number(self._known(sub, env), sub)
        if i < 0:
            raise Refused(f"{_where(node)}: index {_text(sub)} is not in the array: it is {i}")
        return i

    def _fn(self, node):
        if not isinstance(node.name, c_ast.ID):
            raise Refused(f"{_where(node)}: call through a function pointer")
        return node.name.name, (node.args.exprs if node.args else [])

    def _pointer(self, node, env) -> Ref:
        if isinstance(node, c_ast.ID) and isinstance(env.get(node.name), Ref):
            return env[node.name]
        if isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ID) \
                and isinstance(env.get(node.expr.name), Store) and env[node.expr.name].kind != "int":
            store = env[node.expr.name]
            return Ref(store, store.const, (1,) if store.kind else ())
        raise Refused(f"{_where(node)}: pointer argument that is neither a parameter nor &local")

    def _may_write(self, ref: Ref, node):
        if ref.store.root in self.unexpected:
            raise Refused(f"{_where(node)}: write through {ref.store.root}, which is not expected as output")
        if ref.const:
            raise Refused(f"{_where(node)}: write through a const pointer")
        if self.inside:
            raise Refused(f"{_where(node)}: write through a pointer in {self.inside}")

    def _constant(self, node) -> int:
        """The value of a file-scope static const double."""
        def plain(n):
            return isinstance(n, c_ast.Constant) or isinstance(n, c_ast.Cast) and plain(n.expr) \
                or isinstance(n, c_ast.UnaryOp) and n.op in ("-", "+") and plain(n.expr) \
                or isinstance(n, c_ast.BinaryOp) and plain(n.left) and plain(n.right)

        d = self.globals[node.name]
        if d is None or d.storage != ["static"] or self._plain(d.type) != "double" or "const" not in d.type.quals \
                or not plain(d.init) or not self._declared(node.name, self.running):
            raise Refused(f"{_where(node)}: {node.name} is a global that is not one static const double with a constant value")
        if node.name in self.differs:
            raise Refused(self.differs[node.name])
        return self._double(d.init, ChainMap({}))

    def _place(self, node, env, write=False):
        """(container, key) of an lvalue."""
        if isinstance(node, c_ast.ID):
            v = env.get(node.name)
            if isinstance(v, Store) and v.kind:
                return v, 0
            raise Refused(f"{_where(node)}: {node.name} is not a local double")
        if isinstance(node, c_ast.StructRef):
            if node.type == "->":
                base = env.get(node.name.name) if isinstance(node.name, c_ast.ID) else None
                if not isinstance(base, Ref):
                    raise Refused(f"{_where(node)}: -> on something that is not a pointer parameter")
                if write:
                    self._may_write(base, node)
                store = base.store
            elif isinstance(node.name, c_ast.ID):
                store = env.get(node.name.name)
            else:
                inner, key = self._place(node.name, env, write)
                store = inner[key]
            if not isinstance(store, dict) or node.field.name not in store:
                raise Refused(f"{_where(node)}: no member {node.field.name}")
            return store, node.field.name
        if isinstance(node, c_ast.ArrayRef):
            if isinstance(node.name, c_ast.StructRef):
                inner, key = self._place(node.name, env, write)
                store, i = inner[key], self._index(node, env)
                if not isinstance(store, Store) or store.struct:
                    raise Refused(f"{_where(node)}: index on {_text(node.name)}, which is not an array")
                if i not in store:
                    raise Refused(f"{_where(node)}: index {i} is outside {_text(node.name)}, which has {len(store)} elements")
                return store, i
            base = env.get(node.name.name) if isinstance(node.name, c_ast.ID) else None
            if not isinstance(base, Ref) or base.store.struct:
                raise Refused(f"{_where(node)}: index on something that is not an array parameter")
            i = self._index(node, env)
            if base.sizes and i >= min(base.sizes):
                raise Refused(f"{_where(node)}: index {i} is outside {node.name.name}, declared with {min(base.sizes)} elements")
            if write:
                self._may_write(base, node)
            if not write and i not in base.store:  # not written yet, so this is the value from before the call
                base.store[i] = self.table.var(f"{base.store.root}[{i}]")
                base.store.read.add(i)
            return base.store, i
        if isinstance(node, c_ast.UnaryOp) and node.op == "*" and isinstance(node.expr, c_ast.ID):
            return self._place(c_ast.ArrayRef(node.expr, c_ast.Constant("int", "0"), node.coord), env, write)
        if isinstance(node, c_ast.UnaryOp):
            raise Refused(f"{_where(node)}: operator {node.op} on the left of an assignment")
        raise Refused(f"{_where(node)}: place of kind {type(node).__name__}")

    def _arithmetic(self, op, left: int, right: int) -> int:
        if op == "/" and self.path_now:
            self.path_now.needs.append(("nonzero", right))
        return self.table.add(op, left, right)

    def _double(self, node, env) -> int:
        return self._expr(node, env)[1]

    def _expr(self, node, env):
        """(is_int, node number)."""
        T = self.table
        if isinstance(node, c_ast.Constant):
            if node.type == "double":
                try:
                    exact = Fraction(float(node.value))
                    Fraction(node.value)
                except ValueError:
                    raise Refused(f"{_where(node)}: constant {node.value} is not plain decimal") from None
                if exact != Fraction(node.value):
                    self.inexact.append(f"{_where(node)}: {node.value}")
                return False, T.num(exact)
            if node.type == "int":
                value = self._literal(node, f"{_where(node)}: constant")
                if value > 2**53:
                    raise Refused(f"{_where(node)}: integer {value} is above 2^53; its conversion to double may round")
                return True, T.num(value)
            raise Refused(f"{_where(node)}: constant {node.value} of type {node.type}")
        if isinstance(node, c_ast.Cast):
            if self._plain(node.to_type.type) != "double":
                raise Refused(f"{_where(node)}: cast to {_text(node.to_type)}")
            return False, self._double(node.expr, env)  # an integer here is known, and exact
        if isinstance(node, c_ast.ID) and node.name not in env and node.name in self.globals:
            return False, self._constant(node)
        if isinstance(node, (c_ast.ID, c_ast.StructRef, c_ast.ArrayRef)) \
                or isinstance(node, c_ast.UnaryOp) and node.op == "*" and isinstance(node.expr, c_ast.ID):
            store, key = self._place(node, env)
            if store[key] is None:
                raise Refused(f"{_where(node)}: value read before it is set")
            if isinstance(store[key], dict):
                raise Refused(f"{_where(node)}: a whole struct or array used as a number")
            self._touch(store, node, False)
            return store.kind == "int", store[key]
        if isinstance(node, c_ast.UnaryOp) and node.op in ("-", "+"):
            is_int, v = self._expr(node.expr, env)
            if is_int and node.op == "-" and T.nodes[v][1] == INT[0]:
                raise Refused(f"{_where(node)}: integer overflow: {_text(node)} is -({INT[0]})")
            if is_int:  # a number again: the integer -0 is 0, not the double -0.0
                return True, T.num((-1 if node.op == "-" else 1) * T.nodes[v][1])
            return False, (T.add("neg", v) if node.op == "-" else v)
        if isinstance(node, c_ast.BinaryOp) and node.op in ("+", "-", "*", "/", "%"):
            (li, l), (ri, r) = self._expr(node.left, env), self._expr(node.right, env)
            if li and ri and node.op != "/":
                return True, self._integer(node, l, r)
            if li and ri:
                raise Refused(f"{_where(node)}: integer arithmetic")
            if node.op == "%":
                raise Refused(f"{_where(node)}: % on doubles")
            return False, self._arithmetic(node.op, l, r)
        if isinstance(node, c_ast.FuncCall):
            fn, args = self._fn(node)
            if fn in MATH:
                if len(args) != MATH[fn]:
                    raise Refused(f"{_where(node)}: {fn} with {len(args)} arguments")
                values = [self._double(a, env) for a in args]
                if fn == "sqrt" and self.path_now:
                    self.path_now.needs.append(("nonneg", values[0]))
                return False, T.add(fn, *values)
            return self._value(node, fn, args, env)
        if isinstance(node, c_ast.TernaryOp) and self.path_now:
            taken = self._condition(node.cond, env)
            return self._is_int(node, env), self._double(node.iftrue if taken else node.iffalse, env)
        what = f"operator {node.op}" if hasattr(node, "op") else f"expression of kind {type(node).__name__}"
        raise Refused(f"{_where(node)}: {what}")


def formula(table: Table, text: str) -> int:
    """Read one expression of a mapping file (names, numbers, + - * /, sqrt) with the same parser."""
    tree = c_parser.CParser().parse("double f(void) { return " + text + "; }")
    ret = tree.ext[0].body.block_items[0].expr
    names = set()

    class V(c_ast.NodeVisitor):
        def visit_ID(self, n):
            names.add(n.name)

    V().visit(ret)
    reader = object.__new__(CFile)
    reader.table, reader.inexact, reader.functions = table, [], {}
    return reader._double(ret, {n: cell(table.var(n)) for n in names if n not in MATH})
