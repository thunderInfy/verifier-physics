"""A strict reader for C over doubles: straight-line code, and code with branches as a finite list of paths.

The C text goes through `gcc -E` (with the three tiny headers written here, so no system header is parsed) and
pycparser. Function bodies are then executed on symbols. The result is a table of expression nodes, one node per
distinct expression. Anything the reader does not know is refused by name and line; nothing is skipped or guessed.

Accepted: `double` locals, structs of doubles (nested structs too), pointers to structs, assignment, + - * /, unary
minus, `sqrt`, `fabs`, `fmin`, `fmax`, calls to other functions of the file, `return` as the last statement. One
restriction: two pointer arguments of a call may not refer to the same struct if one of them is written to.

`extract` accepts nothing else. `extract_paths` also accepts `if`, `else`, `?:`, blocks with C scope, and `return;`
inside a void function. It runs the function once per path. A condition is built from `< <= > >= == !=` between double
expressions with `&& || !`; only the comparisons C would evaluate are recorded, in order. All paths are kept, also
impossible ones. The formulas are over the reals, where "not a < b" is "a >= b". With NaN that is false in C (both are
false), so inputs that produce NaN or infinity are outside what the paths describe.

pycparser is a development-only package: `uv run --with pycparser python ...`.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from collections import ChainMap
from dataclasses import dataclass
from fractions import Fraction

from pycparser import c_ast, c_generator, c_parser

HEADERS = {
    "math.h": "double sqrt(double); double fabs(double); double fmin(double, double); double fmax(double, double);\n",
    "stdlib.h": "\n",
    "stdbool.h": "typedef _Bool bool;\n#define true 1\n#define false 0\n",
}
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
    struct: Struct
    const: bool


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


def _fresh(s: Struct, prefix: str | None, table: Table) -> dict:
    """Storage for a struct: symbols if prefix is given, otherwise unset members."""
    out = {}
    for name, kind in s.fields:
        if kind is None:
            raise Refused(f"struct {s.name}: member {name} is not a double or a struct of doubles")
        if kind == "double":
            out[name] = None if prefix is None else table.var(f"{prefix}.{name}")
        else:
            out[name] = _fresh(kind, None if prefix is None else f"{prefix}.{name}", table)
    return out


def _flat(store: dict) -> list:
    out = []
    for v in store.values():
        out += _flat(v) if isinstance(v, dict) else [v]
    return out


class Ref:
    def __init__(self, store: dict, const: bool):
        self.store, self.const = store, const


def _where(node) -> str:
    return f"line {node.coord.line}" if getattr(node, "coord", None) else "unknown line"


class CFile:
    path_now: Path | None = None  # the path being read; None while reading straight-line code
    plan: list = []  # outcomes of its first comparisons; every later one is taken as true

    def __init__(self, path: str, table: Table | None = None):
        self.path = os.path.abspath(path)
        self.table = table or Table()
        self.structs: dict[str, Struct] = {}
        self.functions: dict[str, c_ast.FuncDef] = {}
        self.inexact: list[str] = []  # decimal literals that are not equal to their double
        with tempfile.TemporaryDirectory() as d:
            for name, text in HEADERS.items():
                with open(os.path.join(d, name), "w") as f:
                    f.write(text)
            r = subprocess.run(["gcc", "-E", "-nostdinc", "-I", d, self.path], capture_output=True, text=True)
        if r.returncode:
            raise Refused("gcc -E failed: " + r.stderr.strip()[:400])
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

    # types -----------------------------------------------------------------------------------------------------
    def _typedef(self, t):
        if isinstance(t.type, c_ast.TypeDecl) and isinstance(t.type.type, c_ast.Struct) and t.type.type.decls:
            fields = tuple((d.name, self._plain(d.type)) for d in t.type.type.decls)
            self.structs[t.name] = Struct(t.name, fields)

    def _plain(self, t):
        """'double', a Struct, or None if the type is something else."""
        if isinstance(t, c_ast.TypeDecl) and isinstance(t.type, c_ast.IdentifierType):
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
            t = p.type if hasattr(p, "type") else None
            s = self._plain(t.type) if isinstance(t, c_ast.PtrDecl) else None
            if not isinstance(s, Struct):
                raise Refused(f"{_where(p)}: parameter {getattr(p, 'name', '?')} of {name} is not a pointer to a struct")
            out.append(Param(p.name, s, "const" in t.type.quals))
        return out

    # execution -------------------------------------------------------------------------------------------------
    def extract(self, name: str) -> dict:
        """Run the function on symbols named `<parameter>.<member>`. Refuses every branch."""
        self.path_now = None
        return self._run(name)

    def extract_paths(self, name: str) -> dict:
        """Like extract, with "paths" (a list of Path) in place of "out". Refuses if any path is refused."""
        paths, count, self.plan, self.blocks, self.done = [], 0, [], {}, set()
        try:
            while self.plan is not None:
                self.path_now = now = Path([], [], [], [])
                try:
                    result = self._run(name)
                except Refused as e:
                    raise Refused(f"{e} [path: {now.name()}]" if now.conditions else str(e)) from None
                now.out = result.pop("out")
                count += 1
                if count <= MAX_PATHS:
                    paths.append(now)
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
        return {**result, "paths": paths}

    def _run(self, name: str) -> dict:
        self.depth = 0
        ps = self.params(name)
        refs = [Ref(_fresh(p.struct, p.name if p.const else None, self.table), p.const) for p in ps]
        value = self._call(name, refs, None)
        if value is not None:
            raise Refused(f"{name} returns a value; only output through a pointer is read here")
        outs = [(p, r) for p, r in zip(ps, refs) if not p.const]
        if len(outs) != 1:
            raise Refused(f"{name} has {len(outs)} non-const pointer parameters; exactly one is expected")
        p, r = outs[0]
        values = _flat(r.store)
        for leaf, v in zip(leaves(p.struct), values):
            if v is None:
                raise Refused(f"{name} never sets {p.name}->{leaf}")
        return {"inputs": [(q.name, leaves(q.struct)) for q in ps if q.const], "out_names": leaves(p.struct),
                "out": values}

    def _call(self, name, refs, at):
        if name not in self.functions:
            raise Refused(f"{_where(at) if at else name}: call of {name}, which is not defined in the file")
        stores = [r.store for r in refs]
        for i, r in enumerate(refs):
            if not r.const and sum(s is r.store for s in stores) > 1:
                raise Refused(f"{name}: a struct that is written to is passed twice")
        self.depth += 1
        if self.depth > 20:
            raise Refused(f"{name}: calls nested more than 20 deep")
        env = ChainMap({p.name: r for p, r in zip(self.params(name), refs)})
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
            if st.op != "=":
                raise Refused(f"{_where(st)}: assignment with {st.op}")
            value = self._double(st.rvalue, env)
            store, key = self._place(st.lvalue, env, write=True)
            if isinstance(store[key], dict):
                raise Refused(f"{_where(st)}: assignment to a whole struct")
            store[key] = value
        elif isinstance(st, c_ast.FuncCall):
            fn, args = self._fn(st)
            if fn in MATH:
                raise Refused(f"{_where(st)}: the value of {fn} is not used")
            self._call(fn, [self._pointer(a, env) for a in args], st)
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
        raise Refused(f"{_where(node)}: place of kind {type(node).__name__}")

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
            if node.type == "int" and node.value.isdigit() and (node.value == "0" or node.value[0] != "0"):
                return True, T.num(int(node.value))
            raise Refused(f"{_where(node)}: constant {node.value} of type {node.type}")
        if isinstance(node, (c_ast.ID, c_ast.StructRef)):
            store, key = self._place(node, env)
            if store[key] is None:
                raise Refused(f"{_where(node)}: value read before it is set")
            if isinstance(store[key], dict):
                raise Refused(f"{_where(node)}: a whole struct used as a number")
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
            if node.op == "/" and self.path_now:
                self.path_now.needs.append(("nonzero", r))
            return False, T.add(node.op, l, r)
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
