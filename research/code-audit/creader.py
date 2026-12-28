"""A strict reader for C over doubles: straight-line code, and code with branches as a finite list of paths.

The C text goes through `gcc -E` (with the tiny headers written here, so no system header is parsed) and pycparser.
Function bodies are then executed on symbols. The result is a table of expression nodes, one node per distinct
expression. Anything the reader does not know is refused by name and line; nothing is skipped or guessed. A function
whose text would differ with the real headers, or at the optimisation levels we compile with, is refused too.

Accepted: `double` locals, structs of doubles (nested structs too), assignment, `+= -= *= /=`, + - * /, unary minus,
casts to double of a double or an integer literal, `sqrt`, `fabs`, `fmin`, `fmax`, calls to other functions of the file,
`return` as the last statement. Parameters: doubles by value, pointers to structs, and `double *f` or `double u[3]` with
integer literals as indices.

Inputs and outputs. A const pointer is only read. A struct behind a non-const pointer is an output: every member must be
set, and none may be read before. An element of a non-const array is an input if some path reads it before writing it, an
output if some path writes it, or both. Every path must write every output. If one element of `double f[3]` is written,
all three must be. Elements that are neither are not mentioned in the result.

Overlap. The formulas treat what two parameters point to as separate. This matters if a path writes through one and then
reads or writes through the other. Each such pair is listed under "assumes" in the result. For all other pairs every read
sees the value from before the call, so the formulas also hold if they overlap. Two pointer arguments of a call inside
the file may not refer to the same object if one of them is written to.

`extract` accepts nothing else. `extract_paths` also accepts `if`, `else`, `?:`, blocks with C scope, and `return;`
inside a void function. It runs the function once per path. A condition is built from `< <= > >= == !=` between double
expressions with `&& || !`; only the comparisons C would evaluate are recorded, in order. All paths are kept, also
impossible ones. The formulas are over the reals, where "not a < b" is "a >= b". With NaN that is false in C (both are
false), so inputs that produce NaN or infinity are outside what the paths describe.

pycparser is a development-only package: `uv run --with pycparser python ...`.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections import ChainMap
from dataclasses import dataclass
from fractions import Fraction

from pycparser import c_ast, c_generator, c_parser

HEADERS = {
    "math.h": "double sqrt(double); double fabs(double); double fmin(double, double); double fmax(double, double);\n",
    "stdlib.h": "\n",
    "stdbool.h": "#define bool _Bool\n#define true 1\n#define false 0\n",
    "stdio.h": "typedef struct audit_file FILE;\n",
}
BUILDS = (["-O2", "-fPIC"], ["-O0", "-fPIC"])  # how evaluate.py and branches.py compile the original
MATH = {"sqrt": 1, "fabs": 1, "fmin": 2, "fmax": 2}
KINKS = ("fabs", "fmin", "fmax")
COMPARE = ("<", "<=", ">", ">=", "==", "!=")
MAX_PATHS = 256
STOP_COUNTING = 4096


class Refused(Exception):
    """The reader met something it does not know."""


class Table:
    """Hash-consed expression nodes. A node is (op, *args); args are node numbers, except for num and var."""

    def __init__(self):
        self.nodes: list[tuple] = []
        self.index: dict[tuple, int] = {}

    def add(self, *node) -> int:
        if node not in self.index:
            self.index[node] = len(self.nodes)
            self.nodes.append(node)
        return self.index[node]

    def num(self, value) -> int:
        return self.add("num", Fraction(value))

    def var(self, name: str) -> int:
        return self.add("var", name)

    def reach(self, roots) -> list[int]:
        """Every node the roots depend on, arguments first."""
        seen, todo = set(), list(roots)
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                if self.nodes[i][0] not in ("num", "var"):
                    todo += self.nodes[i][1:]
        return sorted(seen)

    def variables(self, roots) -> set[str]:
        return {self.nodes[i][1] for i in self.reach(roots) if self.nodes[i][0] == "var"}

    def substitute(self, roots, env: dict[int, int]) -> list[int]:
        """Replace whole nodes (by number) and rebuild what depends on them."""
        new: dict[int, int] = {}
        for i in self.reach(roots):
            node = self.nodes[i]
            if i in env:
                new[i] = env[i]
            elif node[0] in ("num", "var"):
                new[i] = i
            else:
                new[i] = self.add(node[0], *(new[j] for j in node[1:]))
        return [new[r] for r in roots]


@dataclass(frozen=True)
class Struct:
    name: str
    fields: tuple  # (field name, "double" | Struct | None); None = a member the reader does not know


@dataclass
class Param:
    name: str
    struct: Struct | None  # None for a double or an array of doubles
    const: bool  # only read by the function; true for a double passed by value
    array: bool = False
    size: int | None = None  # declared size of an array

    def element(self, i: int) -> str:
        return f"{self.name}[{i}]"


@dataclass(frozen=True)
class Comparison:
    """left op right, both table nodes, with the place and the text in the C file."""
    op: str
    left: int
    right: int
    line: int
    column: int
    text: str


@dataclass
class Path:
    conditions: list  # (Comparison, taken: bool), in the order C evaluates them
    needs: list  # ("nonzero" | "nonneg", node): denominators and radicands evaluated on this path
    lines: list  # (line, column) of every plain statement executed on this path, with repetitions
    out: list  # output nodes
    out_names: tuple = ()

    def name(self) -> str:
        return describe(self.conditions)


def describe(conditions) -> str:
    return ", ".join(f"line {c.line}: {c.text} is {str(t).lower()}" for c, t in conditions) or "the only path"


def leaves(s: Struct, prefix: str = "") -> list[str]:
    out = []
    for name, kind in s.fields:
        if kind is None:
            raise Refused(f"struct {s.name}: member {name} is not a double or a struct of doubles")
        out += [prefix + name] if kind == "double" else leaves(kind, prefix + name + ".")
    return out


class Store(dict):
    """Values by member name (struct) or by index (array). root: the parameter it belongs to, None for a local."""

    def __init__(self, struct: Struct | None, root: str | None):
        self.struct, self.root, self.read, self.written = struct, root, set(), set()  # the sets are for arrays


def _fresh(s: Struct, root: str | None, table: Table, prefix: str | None = None) -> Store:
    """Storage for a struct: symbols if prefix is given, otherwise unset members."""
    out = Store(s, root)
    for name, kind in s.fields:
        if kind is None:
            raise Refused(f"struct {s.name}: member {name} is not a double or a struct of doubles")
        inner = None if prefix is None else f"{prefix}.{name}"
        if kind == "double":
            out[name] = None if inner is None else table.var(inner)
        else:
            out[name] = _fresh(kind, root, table, inner)
    return out


def _flat(store: dict) -> list:
    out = []
    for v in store.values():
        out += _flat(v) if isinstance(v, dict) else [v]
    return out


class Ref:
    """A pointer to a whole struct or array. sizes: the declared sizes of the array along the calls."""

    def __init__(self, store: Store, const: bool, sizes=()):
        self.store, self.const, self.sizes = store, const, sizes


def _where(node) -> str:
    return f"line {node.coord.line}" if getattr(node, "coord", None) else "unknown line"


def _own_lines(text: str, stubs: str, files=None) -> dict:
    """{(file, line): text without spaces} of preprocessed text, for the given files or all but the stub headers."""
    out: dict = {}
    file, line = "", 0
    for row in text.splitlines():
        if m := re.match(r'# (\d+) "(.*)"', row):
            line, file = int(m[1]), m[2]
            continue
        if row.strip() and (file in files if files is not None else not file.startswith(stubs)):
            out[file, line] = out.get((file, line), "") + "".join(row.split())
        line += 1
    return out


class CFile:
    path_now: Path | None = None  # the path being read; None while reading straight-line code
    plan: list = []  # outcomes of its first comparisons; every later one is taken as true
    defines: tuple = ()

    def __init__(self, path: str, table: Table | None = None, defines=()):
        """defines: "NAME" or "NAME=VALUE", given to gcc as -D here and wherever the original is compiled."""
        self.path = os.path.abspath(path)
        self.table = table or Table()
        self.defines = tuple(defines)
        for d in self.defines:
            if not re.fullmatch(r"[A-Za-z_]\w*(=[^\n]*)?", d):
                raise Refused(f"option -D {d!r} is not NAME or NAME=VALUE")
        self.structs: dict[str, Struct] = {}
        self.functions: dict[str, c_ast.FuncDef] = {}
        self.inexact: list[str] = []  # decimal literals that are not equal to their double
        self.differs: dict[str, str] = {}  # functions whose text depends on what the stub headers hide
        options = [f"-D{d}" for d in self.defines]
        with tempfile.TemporaryDirectory() as d:
            for name, text in HEADERS.items():
                with open(os.path.join(d, name), "w") as f:
                    f.write(text)
            r, *real = (subprocess.run(["gcc", "-E", *flags, *options, self.path], capture_output=True, text=True)
                        for flags in (["-nostdinc", "-I", d], *BUILDS))
        for x in (r, *real):
            if x.returncode:
                raise Refused("gcc -E failed: " + x.stderr.strip()[:400])
        own = _own_lines(r.stdout, d)
        other = [_own_lines(x.stdout, d, {file for file, _ in own}) for x in real]
        try:
            tree = c_parser.CParser().parse(r.stdout, self.path)
        except Exception as e:  # pycparser raises its own ParseError, moved between versions
            raise Refused(f"the C parser failed: {e}") from e
        for ext in tree.ext:
            if isinstance(ext, c_ast.Typedef):
                self._typedef(ext)
            elif isinstance(ext, c_ast.FuncDef):
                if ext.decl.name in MATH:
                    raise Refused(f"{_where(ext)}: the file defines its own {ext.decl.name}")
                self.functions[ext.decl.name] = ext
        for theirs in other:
            for at in sorted(own.keys() | theirs.keys()):
                if own.get(at) != theirs.get(at):
                    self._differs(tree, *at, own.get(at, "nothing"), theirs.get(at, "nothing"))

    def _differs(self, tree, file, line, mine, theirs):
        """Charge a difference to the function it is in. Outside functions, only a difference in a type is a problem."""
        last = max((e for e in tree.ext if e.coord and e.coord.file == file and e.coord.line <= line),
                   key=lambda e: e.coord.line, default=None)
        what = f"line {line}: with the real headers and options the compiler sees {theirs[:80]}, the reader sees {mine[:80]}"
        if isinstance(last, c_ast.FuncDef):
            self.differs.setdefault(last.decl.name, what)
        elif last is None or isinstance(last, c_ast.Typedef):
            raise Refused(what)

    # types -----------------------------------------------------------------------------------------------------
    def _typedef(self, t):
        if isinstance(t.type, c_ast.TypeDecl) and isinstance(t.type.type, c_ast.Struct) and t.type.type.decls:
            fields = tuple((d.name, self._plain(d.type)) for d in t.type.type.decls)
            self.structs[t.name] = Struct(t.name, fields)

    def _plain(self, t):
        """'double', a Struct, or None if the type is something else."""
        if isinstance(t, c_ast.TypeDecl) and isinstance(t.type, c_ast.IdentifierType) and set(t.quals) <= {"const"}:
            names = t.type.names
            if names == ["double"]:
                return "double"
            if len(names) == 1:
                return self.structs.get(names[0])
        return None

    def params(self, name: str) -> list[Param]:
        if name not in self.functions:
            raise Refused(f"no function {name} in the file")
        args = self.functions[name].decl.type.args
        out = []
        for p in args.params if args else []:
            t = getattr(p, "type", None)
            pointer, array = isinstance(t, c_ast.PtrDecl), isinstance(t, c_ast.ArrayDecl)
            kind = self._plain(t.type if pointer or array else t)
            what = f"{_where(p)}: parameter {getattr(p, 'name', '?')} of {name}"
            if pointer and isinstance(kind, Struct) and set(t.quals) <= {"const", "restrict"}:
                out.append(Param(p.name, kind, "const" in t.type.quals))
            elif kind == "double" and not pointer and not array:
                out.append(Param(p.name, None, True))
            elif kind == "double" and set(t.quals if pointer else t.dim_quals) <= ({"const"} if pointer else set()):
                size = self._literal(t.dim, f"{what}: size") if array and t.dim is not None else None
                out.append(Param(p.name, None, "const" in t.type.quals, True, size))
            else:
                raise Refused(f"{what} is not a double, a plain array of doubles, or a pointer to a double or a struct")
        return out

    def _literal(self, node, what: str) -> int:
        """The value of a decimal integer literal; everything else is refused."""
        if isinstance(node, c_ast.Constant) and node.type == "int" and re.fullmatch("0|[1-9][0-9]*", node.value):
            return int(node.value)
        raise Refused(f"{what} {c_generator.CGenerator().visit(node)} is not a decimal integer literal")

    # execution -------------------------------------------------------------------------------------------------
    def extract(self, name: str) -> dict:
        """Run the function on symbols named `a.x` (member), `u[0]` (element) or `g` (double). Refuses every branch.

        "inputs": (parameter, members or indices read, nothing for a double); "names": the same as symbol names;
        "out_names", "out"; "assumes": pairs of parameters that must not overlap; "defines": the -D options."""
        self.path_now, self.assumes = None, {}
        result, outs = self._finish(name, [self._run(name)], [""])
        return {**result, "out": outs[0]}

    def extract_paths(self, name: str) -> dict:
        """Like extract, with "paths" (a list of Path) in place of "out". Refuses if any path is refused."""
        paths, runs, count, self.plan, self.blocks, self.done, self.assumes = [], [], 0, [], {}, set(), {}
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
        """The arguments after one execution: a Ref for a pointer, [value] for a double."""
        self.depth, self.written = 0, {}
        args = []
        for p in self.params(name):
            if p.struct:
                args.append(Ref(_fresh(p.struct, p.name, self.table, p.name if p.const else None), p.const))
            else:
                args.append(Ref(Store(None, p.name), p.const) if p.array else [self.table.var(p.name)])
        if self._call(name, args, None) is not None:
            raise Refused(f"{name} returns a value; only output through a pointer is read here")
        for p, a in zip(self.params(name), args):
            for leaf, v in zip(leaves(p.struct), _flat(a.store)) if p.struct else ():
                if v is None:
                    raise Refused(f"{name} never sets {p.name}->{leaf}")
        return args

    def _finish(self, name: str, runs: list, labels: list) -> tuple[dict, list]:
        """Inputs and outputs over all paths, and the output nodes of each path in the order of out_names."""
        ps = self.params(name)
        if sum(p.struct is not None and not p.const for p in ps) > 1:
            raise Refused(f"{name} has more than one non-const pointer to a struct; at most one is expected")
        inputs, names, out_names, outs = [], [], [], [[] for _ in runs]
        for k, p in enumerate(ps):
            if p.struct:
                members = leaves(p.struct)
                if p.const:
                    inputs.append((p.name, members))
                    names += [f"{p.name}.{m}" for m in members]
                else:
                    out_names += members
                    for out, args in zip(outs, runs):
                        out += _flat(args[k].store)
            elif p.array:
                stores = [args[k].store for args in runs]
                read, written = (sorted(set().union(*sets)) for sets in ([s.read for s in stores], [s.written for s in stores]))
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
            else:
                inputs.append((p.name, []))
                names.append(p.name)
        if not out_names:
            raise Refused(f"{name} writes through no pointer parameter; there is no output to read")
        order = [p.name for p in ps]
        assumes = [{"apart": sorted(pair, key=order.index), "why": why} for pair, why in self.assumes.items()]
        return {"inputs": inputs, "names": names, "out_names": out_names, "assumes": assumes,
                "defines": list(self.defines)}, outs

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
        """The arguments of a call, checked against the parameters: a new [value] for a double, otherwise a Ref."""
        if fn not in self.functions:
            raise Refused(f"{_where(st)}: call of {fn}, which is not defined in the file")
        ps, out = self.params(fn), []
        if len(ps) != len(args):
            raise Refused(f"{_where(st)}: call of {fn} with {len(args)} arguments for {len(ps)} parameters")
        order = list(self.functions)
        for p, a in zip(ps, args):
            if not p.struct and not p.array:
                is_int, value = self._expr(a, env)
                if is_int and order.index(fn) >= order.index(caller):
                    raise Refused(f"{_where(st)}: integer argument of {fn}, which is defined later; without a prototype "
                                  "C would not convert it")
                out.append([value])
                continue
            ref = self._pointer(a, env)
            if ref.store.struct != p.struct:
                raise Refused(f"{_where(st)}: argument for {p.name} of {fn} points to another type")
            out.append(Ref(ref.store, ref.const, ref.sizes))
        return out

    def _call(self, name, args, at):
        """args: a Ref for a pointer, [value] for a double."""
        if name not in self.functions:
            raise Refused(f"no function {name} in the file")
        if name in self.differs:
            raise Refused(self.differs[name])
        refs = [a for a in args if isinstance(a, Ref)]
        for r in refs:
            if not r.const and sum(x.store is r.store for x in refs) > 1:
                raise Refused(f"{_where(at)}: {name}: a struct or array that is written to is passed twice")
        self.depth += 1
        if self.depth > 20:
            raise Refused(f"{name}: calls nested more than 20 deep")
        env = ChainMap({})
        for p, a in zip(self.params(name), args, strict=True):
            env[p.name] = a
            if isinstance(a, Ref):
                a.const = a.const or p.const
                a.sizes = (*a.sizes, p.size) if p.size is not None else a.sizes
        body = self.functions[name].body.block_items or []
        result = None
        if self.path_now:
            self.blocks[name] = body
        for k, st in enumerate(body):
            if isinstance(st, c_ast.Return):
                if k != len(body) - 1:
                    raise Refused(f"{_where(st)}: return before the end of {name}")
                if self.path_now:
                    self.done.add(id(st))
                result = self._double(st.expr, env) if st.expr is not None else None
            elif self._statement(st, env, name):
                break
        self.depth -= 1
        return result

    def _block(self, st, env, name) -> bool:
        """A block, or the single statement of an arm, in its own scope. True if it returned from the function."""
        items = (st.block_items or []) if isinstance(st, c_ast.Compound) else [st]
        self.blocks[id(st)] = items
        inner = env.new_child()
        return any(self._statement(s, inner, name) for s in items)  # any() stops at the first return

    def _statement(self, st, env, name) -> bool:
        """Execute one statement. True if it returned from the function."""
        if self.path_now:
            self.done.add(id(st))
            if isinstance(st, c_ast.If):
                arm = st.iftrue if self._condition(st.cond, env) else st.iffalse
                return arm is not None and self._block(arm, env, name)
            if isinstance(st, c_ast.Compound):
                return self._block(st, env, name)
            if isinstance(st, c_ast.Return):
                kind = self.functions[name].decl.type.type
                if st.expr is not None or getattr(kind.type, "names", None) != ["void"]:
                    raise Refused(f"{_where(st)}: return with a value, or from a function that is not void, in a branch")
                return True
            self.path_now.lines.append((st.coord.line, st.coord.column))
        if isinstance(st, c_ast.Decl):
            kind = self._plain(st.type)
            if kind is None or st.storage:
                raise Refused(f"{_where(st)}: declaration of {st.name} is not a plain double or struct of doubles")
            if st.name in env.maps[0]:
                raise Refused(f"{_where(st)}: {st.name} is declared twice")
            if kind == "double":
                env[st.name] = [None]  # in scope, and not set, inside its own initial value
                if st.init is not None:
                    env[st.name] = [self._double(st.init, env)]
            elif st.init is None:
                env[st.name] = _fresh(kind, None, self.table)
            else:
                raise Refused(f"{_where(st)}: struct {st.name} is declared with a value")
        elif isinstance(st, c_ast.Assignment):
            if st.op not in ("=", "+=", "-=", "*=", "/="):
                raise Refused(f"{_where(st)}: assignment with {st.op}")
            value = self._double(st.rvalue, env)
            if st.op != "=":
                value = self._arithmetic(st.op[0], self._double(st.lvalue, env), value)
            store, key = self._place(st.lvalue, env, write=True)
            if isinstance(store, Store):
                if isinstance(store.get(key), dict):
                    raise Refused(f"{_where(st)}: assignment to a whole struct")
                store.written.add(key)
                self._touch(store, st, True)
            store[key] = value
        elif isinstance(st, c_ast.FuncCall):
            fn, args = self._fn(st)
            if fn in MATH:
                raise Refused(f"{_where(st)}: the value of {fn} is not used")
            self._call(fn, self._arguments(st, fn, args, env, name), st)
        else:
            raise Refused(f"{_where(st)}: statement of kind {type(st).__name__}")
        return False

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
                                    c_generator.CGenerator().visit(node)), taken))
            return taken
        what = f"operator {node.op}" if hasattr(node, "op") else f"expression of kind {type(node).__name__}"
        raise Refused(f"{_where(node)}: {what} used as a condition; only comparisons of doubles are read")

    def _is_int(self, node) -> bool:
        """The C type of a number expression, which for ?: depends on both arms."""
        if isinstance(node, c_ast.TernaryOp):
            return self._is_int(node.iftrue) and self._is_int(node.iffalse)
        if isinstance(node, c_ast.UnaryOp):
            return self._is_int(node.expr)
        return isinstance(node, c_ast.Constant) and node.type == "int"

    def _fn(self, node):
        if not isinstance(node.name, c_ast.ID):
            raise Refused(f"{_where(node)}: call through a function pointer")
        return node.name.name, (node.args.exprs if node.args else [])

    def _pointer(self, node, env) -> Ref:
        if isinstance(node, c_ast.ID) and isinstance(env.get(node.name), Ref):
            return env[node.name]
        if isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ID) \
                and isinstance(env.get(node.expr.name), dict):
            return Ref(env[node.expr.name], False)
        raise Refused(f"{_where(node)}: pointer argument that is neither a parameter nor &local")

    def _place(self, node, env, write=False):
        """(container, key) of an lvalue."""
        if isinstance(node, c_ast.ID):
            v = env.get(node.name)
            if isinstance(v, list):
                return v, 0
            raise Refused(f"{_where(node)}: {node.name} is not a local double")
        if isinstance(node, c_ast.StructRef):
            if node.type == "->":
                base = env.get(node.name.name) if isinstance(node.name, c_ast.ID) else None
                if not isinstance(base, Ref):
                    raise Refused(f"{_where(node)}: -> on something that is not a pointer parameter")
                if write and base.const:
                    raise Refused(f"{_where(node)}: write through a const pointer")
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
            base = env.get(node.name.name) if isinstance(node.name, c_ast.ID) else None
            if not isinstance(base, Ref) or base.store.struct:
                raise Refused(f"{_where(node)}: index on something that is not an array parameter")
            i = self._literal(node.subscript, f"{_where(node)}: index")
            if base.sizes and i >= min(base.sizes):
                raise Refused(f"{_where(node)}: index {i} is outside {node.name.name}, declared with {min(base.sizes)} elements")
            if write and base.const:
                raise Refused(f"{_where(node)}: write through a const pointer")
            if not write and i not in base.store:  # not written yet, so this is the value from before the call
                base.store[i] = self.table.var(f"{base.store.root}[{i}]")
                base.store.read.add(i)
            return base.store, i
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
                raise Refused(f"{_where(node)}: cast to {c_generator.CGenerator().visit(node.to_type)}")
            return False, self._double(node.expr, env)  # an integer here is a literal, which is exact
        if isinstance(node, (c_ast.ID, c_ast.StructRef, c_ast.ArrayRef)):
            store, key = self._place(node, env)
            if store[key] is None:
                raise Refused(f"{_where(node)}: value read before it is set")
            if isinstance(store[key], dict):
                raise Refused(f"{_where(node)}: a whole struct used as a number")
            self._touch(store, node, False)
            return False, store[key]
        if isinstance(node, c_ast.UnaryOp) and node.op in ("-", "+"):
            is_int, v = self._expr(node.expr, env)
            if is_int and T.nodes[v] == ("num", 0):
                return True, v  # the integer -0 is 0, not the double -0.0
            return is_int, (T.add("neg", v) if node.op == "-" else v)
        if isinstance(node, c_ast.BinaryOp) and node.op in ("+", "-", "*", "/"):
            (li, l), (ri, r) = self._expr(node.left, env), self._expr(node.right, env)
            if li and ri:
                raise Refused(f"{_where(node)}: integer arithmetic")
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
            raise Refused(f"{_where(node)}: call of {fn} inside an expression")
        if isinstance(node, c_ast.TernaryOp) and self.path_now:
            taken = self._condition(node.cond, env)
            return self._is_int(node), self._double(node.iftrue if taken else node.iffalse, env)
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
    return reader._double(ret, {n: [table.var(n)] for n in names if n not in MATH})
