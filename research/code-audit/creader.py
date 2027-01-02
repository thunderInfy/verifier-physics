"""A strict reader for C over doubles and floats: straight-line code, and code with branches as a finite list of paths.

The C text goes through `gcc -E` (with the tiny headers written here, so no system header is parsed) and pycparser.
Function bodies are then executed on symbols. The result is a table of expression nodes, one node per distinct
expression. Anything the reader does not know is refused by name and line; nothing is skipped or guessed. A function
whose text would differ with the real headers, or at the optimisation levels we compile with, is refused too.

Accepted: local doubles, structs of doubles (nested structs and arrays in them too), assignment, also `a = b = c` as a
statement, an initial value or a returned value (see `_assigned`), `+= -= *= /=`,
+ - * /, unary minus, casts to double, `sqrt`, `fabs`, `fmin`, `fmax`, file-scope `static const double`, calls to other
functions of the source files as a statement or inside an expression, `return` as the last statement. Parameters:
numbers by value, pointers to structs, and `double *f` or `double u[3]`; `*f` is `f[0]`.
Pointer arguments (`_pointer`): a parameter, a local array, a local pointer, `&x` of a local, `&a[i]`, and `?:` between these.
`&a[i]` is the address of one element of an array of numbers (C11 6.5.3.2p3), with i a known integer inside the array. In the
callee it stands for this element alone: `*p` and `p[0]` are read, and `p[1]`, `p[-1]` and `p + 1` are refused, also where the
array goes on. The element is no copy: another argument may be the same element, another one or the whole array, and every
read sees what was written before. It is const if the array is. For `c ? p : q` the path takes one arm (6.5.15p4), so the
argument is that pointer, and the condition is one of the path. Both arms must be pointers of these kinds to the same type,
and the argument is const if one of them is (6.5.15p6). Refused: `&p->x`, `&p->m[i]`, `&p[i]` of structs, `&*p`, `&a[n]`
just behind the end, casts, NULL, and `&a[i]` as the value of a local pointer or as an argument of an opaque function.
Local pointers to structs and numbers (`_aim`): set to another pointer, to `&x` of a local, or with `?:` to one of these,
also again on a branch. On a path the target is known, so such a pointer is one more name for it, and what is written
through it is written there. Refused: a pointer used before it is set or after the block of its target, pointer
arithmetic, comparisons and casts of pointers, pointers to pointers and to members.
Lists and copies (`_whole`, `_listed`): `T a = {x, y};`, `{.f = x}`, `{0}`, local arrays `double v[3] = {...};` or without a
value, `*p = (T){...};`, `a = b;`, `*out = *in;`, `T a = *p;`. The right side is read in full before anything is stored, each
value is converted to the type of its member, and a member that is not named is 0. Refused: a member set twice, values of an
inner struct or array without braces of their own (but `{0}`), `.a.b = x`, a copy of something that is not all set, structs
with other members than numbers, and structs passed or returned by value.
Everywhere `double` may also be `float`, and `sqrtf`, `fabsf`, `fminf`, `fmaxf` are read.

Types. Each operation is done in the type C uses: float with float (or with an int) in float, anything with a double in
double. A store, an argument, a return or a cast that makes a float of another type is a node of its own. So one table
holds the rounded view (cvalues.doubles) and the exact view (cvalues.exact, exact_view), where a decimal literal is the
decimal. `long double` is refused, and so is a compiler whose FLT_EVAL_METHOD is not 0.

Powers. `extract_paths` reads `pow` and `powf` if the exponent is a constant expression with a rational value. The base
must be positive (Path.needs), unless the exponent is a whole number; then it must not be 0 if the exponent is negative.

Integers. An `int` is a number known while reading: a literal, a parameter whose value the caller of `extract` fixes,
a local, `+ - * %` of these, what an own `int` function returns, or (in `extract_paths`) a comparison, `&&`, `||` or `!`. It can be an index, and C converts it to double
exactly. What is read holds for the fixed values only. Overflow, `% 0` and integer `/` are refused.

Inputs and outputs. A const pointer is only read. A struct behind a non-const pointer is an output: every member must be
set, and none may be read before. An element of a non-const array is an input if some path reads it before writing it, an
output if some path writes it, or both. Every path must write every output. If one element of `double f[3]` is written,
all three must be. Elements that are neither are not mentioned in the result. With `outputs` (names of parameters) the
caller says what is expected: everything else is an input, a write to it is refused, and so is an output never written.
Code that never writes `const` is read the same way: `stores` finds in the bodies which pointers a function writes through,
itself or in a function it passes them to, and a pointer it does not write through is treated as const from there on. A
write that `stores` missed is then a write through a const pointer, which is refused.

Overlap. The formulas treat what two parameters point to as separate. This matters if a path writes through one and then
reads or writes through the other. Each such pair is listed under "assumes" in the result. For all other pairs every read
sees the value from before the call, so the formulas also hold if they overlap. Two pointer arguments of a call inside
the files may not be the same whole object if one of them is written to, with one exception (`_in_place`): a whole array
of numbers that goes to exactly two parameters of a function whose body is read here, which can write through exactly one
of them, as in `to_flux(f, i, f)`. The body then runs on one array with two names, in C's order. The same holds for `&a[i]`,
which may go to any number of parameters of such a function, also next to a itself. With `restrict` this
would be undefined (C11 6.7.3.1), but a pointer to numbers with `restrict` is refused everywhere.

`extract` accepts nothing else. `extract_paths` also accepts `if`, `else`, `?:`, blocks with C scope, and `return` in a
branch. It runs the function once per path. A condition is built from `< <= > >= == !=` between float expressions and
from int values with `&& || !`; only the comparisons C would evaluate are recorded, in order. The same expressions are
also numbers, as in `return x > 0;` or `(a > b) * c`: each path takes one outcome of the comparison, so the value is a known
0 or 1 there. What known integers decide is no condition (Path.known). A double is not read as a condition. All paths are
kept, also impossible ones. The formulas are over the reals, where "not a < b" is "a >= b". With NaN that is false in C
(both are false), so inputs that produce NaN or infinity are outside what the paths describe.

Order. C fixes no order between the operands of an operator or the arguments of a call (C11 6.5p2, 6.5.2.2p10), so a
function called there may not write through a pointer. Comparisons have no effect, so their order does not matter: the same
ones are recorded, and all must hold.
A call may write where C fixes its order against everything else in the same full expression (6.8p4). These are: the whole
condition of an `if`, the whole expression of a `return`, the whole initial value of a declared number, and the whole right
side of `=` to a local number. From such a place it may also be reached through
  - parentheses and casts, and `!`: one operand, and the operation comes after it;
  - both operands of `&&` and `||`: there is a sequence point after the left one (6.5.13p4, 6.5.14p4). If the left one
    decides, the right one is not evaluated: no call, no write, no condition of the path;
  - the condition and both arms of `?:`: a sequence point after the condition, and only one arm is evaluated (6.5.15p4);
  - a comparison with a literal number, also with a sign or a cast: the other side reads and writes nothing.
So `if (a > 0 && f(x, out)) return;` is read. What a call wrote stays, whatever it returns, and what stands behind it in
`&&`, `||` or `?:`, the arms of the `if` and the statements after it see that. The arguments of the call are evaluated before
its body runs, and they may not write. The number is stored after the callee has returned it (6.5.16p3), so if the callee
also writes to the variable that is assigned, as in `E = phys(q, f, &E)`, the returned number is what stays.
Everywhere else a call that writes is refused: `f(&x) + x`, `-f(&x)`, `f(&x) == x`, `f(&x) > g(&x)`, `h(f(&x), x)`,
`a[f(&i)]`, `x += f(&y)`, `*p = f(&y)`, in a list in braces, in the condition of a `?:` that gives a pointer or a struct, and
in every function called from such a place. `extract_paths` can read a function
that both writes and returns a number alone, without the number, if the caller asks for that (`without_return`); "returns"
in the result is then its type.

Opaque calls. `extract_paths` does not read the body of a function named in `opaque`. It records the arguments
(Path.calls) and puts a fresh symbol, such as `estimate#1.speed[0]`, in everything the callee can write through its
parameters: what `stores` finds, if the callee can be read alone with just these outputs, and else (or without a body)
everything behind a non-const pointer. If the returned number is used, it is a symbol too, such as `phys#1.return`
(Call.result). pieces.py joins such a cut again, but only if no returned number is used.
An array argument has as many elements as are declared on the way. If nothing is declared, it has the smallest length that holds all
that the callee, read alone with these int values, reads or writes on some path. If the callee has no body or cannot be read alone, the call is refused.

Lengths. "elements" in the result gives for each array parameter the smallest length that holds all that is reached, opaque calls
included. That the caller provides so many is assumed: a pointer does not show it, and the 4 in `double f[4]` promises nothing.

pycparser is a development-only package: `uv run --with pycparser python ...`.
"""
from __future__ import annotations

import copy
import operator
import os
import re
import subprocess
import tempfile
from collections import ChainMap
from decimal import Decimal
from fractions import Fraction

from pycparser import c_ast, c_generator, c_parser

from cvalues import (KINKS, MAX_POWER, Argument, Call, Comparison, Irrational, Param, Path, Pointer, Ref, Refused, Store, Struct,
                     Table, cell, describe, exact, exact_view, flat, fresh, leaves, nearest, own_lines, place,
                     scratch_name, typed_leaves)
from cvalues import where as _where

__all__ = ["CFile", "Comparison", "KINKS", "Param", "Path", "Refused", "Struct", "Table", "describe", "formula", "leaves"]

HEADERS = {
    "math.h": "double sqrt(double); double fabs(double); double fmin(double, double); double fmax(double, double);\n"
              "float sqrtf(float); float fabsf(float); float fminf(float, float); float fmaxf(float, float);\n"
              "double pow(double, double); float powf(float, float);\n",
    "stdlib.h": "\n",
    "stdbool.h": "#define bool _Bool\n#define true 1\n#define false 0\n",
    "stddef.h": "#define NULL ((void *)0)\ntypedef unsigned long size_t;\n",
    "stdio.h": "typedef struct audit_file FILE;\n",
}
BUILDS = (["-O2", "-fPIC"], ["-O0", "-fPIC"])  # how evaluate.py and branches.py compile the original
CFLAGS = ("-std=c11", "-O0", "-O2", "-O3", "-ffinite-math-only", "-fno-signed-zeros", "-fsignaling-nans")  # may be added
MATH = {"sqrt": 1, "fabs": 1, "fmin": 2, "fmax": 2, "pow": 2}
MATH |= {fn + "f": n for fn, n in MATH.items()}  # the same in float
REAL = ("double", "float")
COMPARE = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq, "!=": operator.ne}
INT = (-2**31, 2**31 - 1)
MAX_PATHS = 256
STOP_COUNTING = 4096


def _common(a, b):
    """The type in which C computes with two numbers. None if one is not known."""
    return None if None in (a, b) else next(k for k in ("double", "float", "int") if k in (a, b))


def _text(node) -> str:
    return c_generator.CGenerator().visit(node)


def _truth(node) -> bool:
    """Whether the operator of this expression is one whose value is 0 or 1 (C11 6.5.8p6, 6.5.9p3, 6.5.13p3, 6.5.14p3,
    6.5.3.3p5)."""
    return isinstance(node, c_ast.BinaryOp) and (node.op in COMPARE or node.op in ("&&", "||")) \
        or isinstance(node, c_ast.UnaryOp) and node.op == "!"


def _fixed(node) -> bool:
    """Whether an expression is made of literals only, so that the compiler can decide it."""
    return isinstance(node, c_ast.Constant) or isinstance(node, (c_ast.UnaryOp, c_ast.BinaryOp, c_ast.TernaryOp)) \
        and all(_fixed(c) for _, c in node.children())


def _literal_number(node) -> bool:
    """Whether an expression is a literal number, also with a sign or a cast. It reads nothing and has no effect."""
    while isinstance(node, c_ast.Cast) or isinstance(node, c_ast.UnaryOp) and node.op in ("-", "+"):
        node = node.expr
    return isinstance(node, c_ast.Constant)


def _nodes(node):
    yield node
    for _, x in node.children():
        yield from _nodes(x)


class _Uses(c_ast.NodeVisitor):
    """What one function body does with its pointer parameters: `direct` {parameter: where it is stored through}, `passed`
    [(parameter, callee, position)], `inside` the same for a place reached through the parameter (`p->v` may be an array),
    `unclear` {parameters used in a way that is not followed, such as `*(p + 1)`}.

    What is done with a local pointer counts for every parameter that it can point to: those it is set to anywhere in the
    body, itself or through another local pointer, whatever the order of the statements (`_spread`)."""

    def __init__(self, parameters, body):
        self.parameters, self.set_to = parameters, {}  # set_to: {local pointer: the pointers it is set to}
        self.local = {x.name for x in _nodes(body) if isinstance(x, c_ast.Decl) and isinstance(x.type, c_ast.PtrDecl)}
        self.pointers = parameters | self.local
        self.direct, self.passed, self.inside, self.unclear = {}, [], [], set()
        self.visit(body)
        self._spread()

    def _spread(self):
        for q in sorted(self.local):
            reached, todo = set(), [q]
            while todo:
                p = todo.pop()
                if p not in reached:
                    reached.add(p)
                    todo += self.set_to.get(p, ())
            for p in sorted(reached & self.parameters - {q}):
                if q in self.direct:
                    self.direct.setdefault(p, self.direct[q])
                if q in self.unclear:
                    self.unclear.add(p)
                for calls in (self.passed, self.inside):
                    calls += [(p, *x[1:]) for x in calls if x[0] == q]

    def sets(self, q, node):
        """The local pointer q is set to node."""
        if isinstance(node, c_ast.ID):
            if node.name in self.pointers:
                self.set_to.setdefault(q, set()).add(node.name)
        elif isinstance(node, c_ast.TernaryOp):
            self.visit(node.cond)
            self.sets(q, node.iftrue)
            self.sets(q, node.iffalse)
        elif not (isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ID)
                  and node.expr.name not in self.pointers):
            self.visit(node)
            self.unclear |= {x.name for x in _nodes(node) if isinstance(x, c_ast.ID)} & self.pointers

    def base(self, node):
        """The pointer that this place or address is reached through, or None."""
        while not isinstance(node, c_ast.ID):
            if isinstance(node, (c_ast.StructRef, c_ast.ArrayRef)):
                node = node.name
            elif isinstance(node, (c_ast.UnaryOp, c_ast.Cast)):
                node = node.expr
            else:
                return None
        return node.name if node.name in self.pointers else None

    def store(self, node):
        if not isinstance(node, c_ast.ID) and (p := self.base(node)):
            self.direct.setdefault(p, _where(node))

    def visit_Assignment(self, n):
        if n.op == "=" and isinstance(n.lvalue, c_ast.ID) and n.lvalue.name in self.local - self.parameters:
            self.sets(n.lvalue.name, n.rvalue)
            return
        self.store(n.lvalue)
        self.generic_visit(n)

    def visit_UnaryOp(self, n):
        if n.op in ("++", "--", "p++", "p--"):
            self.store(n.expr)
        if n.op != "*" or not isinstance(n.expr, c_ast.ID):
            self.generic_visit(n)
        if n.op == "&" and (p := self.base(n.expr)):
            self.unclear.add(p)

    def visit_NamedInitializer(self, n):  # nor is it here
        self.visit(n.expr)

    def visit_StructRef(self, n):  # the name of a member is not a variable
        if not isinstance(n.name, c_ast.ID):
            self.visit(n.name)

    def visit_ArrayRef(self, n):
        if not isinstance(n.name, c_ast.ID):
            self.visit(n.name)
        self.visit(n.subscript)

    def visit_FuncCall(self, n):
        callee = n.name.name if isinstance(n.name, c_ast.ID) else None
        for k, a in enumerate(n.args.exprs if n.args else []):
            self.argument(a, callee, k)
        if not callee:
            self.visit(n.name)

    def argument(self, a, callee, k):
        """Argument k of a call. For p and &p[i], also as an arm of ?:, a write through the parameter is one through p."""
        element = isinstance(a, c_ast.UnaryOp) and a.op == "&" and isinstance(a.expr, c_ast.ArrayRef)
        at = a.expr.name if element else a
        if callee and isinstance(a, c_ast.TernaryOp):
            self.visit(a.cond)
            self.argument(a.iftrue, callee, k)
            self.argument(a.iffalse, callee, k)
        elif callee and isinstance(at, c_ast.ID) and at.name in self.pointers:
            self.passed.append((at.name, callee, k))
            if element:
                self.visit(a.expr.subscript)
        else:
            self.visit(a)
            if callee and (p := self.base(a)):
                self.inside.append((p, callee, k))

    def visit_Decl(self, n):
        if n.name in self.parameters:  # another variable of the same name
            self.unclear.add(n.name)
        if n.name in self.local and n.init is not None:
            self.sets(n.name, n.init)
        else:
            self.generic_visit(n)

    def visit_ID(self, n):
        if n.name in self.pointers:
            self.unclear.add(n.name)


def _left(p: Param, a: Ref) -> dict:
    """{scratch_name: node} of the numbers behind a scratch parameter that were written. They all started without a value."""
    values = zip(leaves(p.struct), flat(a.store)) if p.struct else sorted(a.store.items())
    return {scratch_name(f"{p.name}.{k}" if p.struct else p.element(k)): v for k, v in values if v is not None}


LOOKS_LIKE = 3  # so many digits are needed to say that a literal looks like a number


def _stored(e: Fraction, kind: str) -> Fraction | None:
    try:
        return Fraction(nearest(e, kind))
    except OverflowError:
        return None


class CFile:
    path_now: Path | None = None  # the path being read; None while reading straight-line code
    known: tuple = ()  # ((name, number), ...): what a decimal literal may stand for, set by who knows gamma
    plan: list = []  # outcomes of its first comparisons; every later one is taken as true
    defines: tuple = ()
    globals: dict = {}
    opaque: tuple = ()  # functions whose calls are recorded, not read
    inside: str | None = None  # the outermost call inside an expression that is being read
    textbook = False  # reading a formula, not C code
    unexpected: frozenset = frozenset()  # non-const pointer parameters that are not among the expected outputs

    def __init__(self, path: str, table: Table | None = None, defines=(), sources=(), include=(), cflags=()):
        """defines: "NAME" or "NAME=VALUE", given to gcc as -D here and wherever the original is compiled. sources: the
        other C files of the program; include: folders for -I. A name with two meanings is refused, here or when used.
        cflags: options from CFLAGS, given to gcc here and wherever the original is compiled."""
        self.path = os.path.abspath(path)
        self.sources = [self.path, *map(os.path.abspath, sources)]
        self.include = [f"-I{os.path.abspath(d)}" for d in include]
        self.table = table or Table()
        self.defines = tuple(defines)
        for d in self.defines:
            if not re.fullmatch(r"[A-Za-z_]\w*(=[^\n]*)?", d):
                raise Refused(f"option -D {d!r} is not NAME or NAME=VALUE")
        self.cflags = list(cflags)
        for x in self.cflags:
            if x not in CFLAGS:
                raise Refused(f"compiler option {x!r} is not one of {' '.join(CFLAGS)}")
        self.builds = [*BUILDS[0], *self.cflags], [*self.cflags, *BUILDS[1]]
        for flags in self.builds:
            r = subprocess.run(["gcc", "-E", "-P", *flags, "-x", "c", "-"], input="__FLT_EVAL_METHOD__",
                               capture_output=True, text=True)
            if r.stdout.strip() != "0":
                raise Refused(f"FLT_EVAL_METHOD is {r.stdout.strip() or 'not known'} with {' '.join(flags)}; only 0 is read")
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
        self.inexact: list[str] = []  # decimal literals that their type rounds
        self.literals: dict[tuple, dict] = {}  # (text, type): a literal that is, or looks like, a number of `known`
        self.uses: dict[str, _Uses] = {}  # per function, made when asked for
        self.scratch: dict[str, frozenset] = {}  # function: parameters whose value from before the call may not be used
        self.alone: dict[tuple, frozenset | None] = {}  # (function, fixed): what it writes, None if it cannot be read alone
        self.elements: dict[tuple, dict | None] = {}    # (function, fixed): {array parameter: the indices it reaches}, or None
        self.directions: dict[str, tuple] = {}  # function: the int values of each direction of a mapping, for lengths not declared
        self.reached: dict | None = None                # the same of the last reading, also if an output is missing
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
                    for flags in ([*self.cflags, "-nostdinc", "-I", stubs], *self.builds))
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
        """'double', 'float', a Struct, (type, size) of an array, or None if the reader does not know the member."""
        if isinstance(d.type, c_ast.ArrayDecl):
            size, kind = getattr(d.type.dim, "value", ""), self._plain(d.type.type)
            return (kind, int(size)) if kind in REAL and re.fullmatch("[1-9][0-9]*", size) else None
        return self._plain(d.type)

    def _plain(self, t):
        """'double', 'float', a Struct, or None if the type is something else."""
        if isinstance(t, c_ast.TypeDecl) and isinstance(t.type, c_ast.IdentifierType) and set(t.quals) <= {"const"}:
            names = t.type.names
            if names in (["double"], ["float"]):
                return names[0]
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
            elif self._int(t) or kind in REAL and not pointer and not array:
                out.append(Param(p.name, None, True, integer=self._int(t), readonly="const" in t.quals, kind=kind or "int"))
            elif kind in REAL and set(t.quals if pointer else t.dim_quals) <= ({"const"} if pointer else set()):
                size = self._literal(t.dim, f"{what}: size") if array and t.dim is not None else None
                out.append(Param(p.name, None, "const" in t.type.quals, True, size, kind=kind))
            else:
                raise Refused(f"{what} is not a double, float or int, a plain array of doubles or floats, or a pointer to one "
                              "or to a struct")
        return out

    def _returns(self, name: str, decl=None) -> str:
        t = (decl or self._decl(name)).type.type
        names = getattr(getattr(t, "type", None), "names", None)
        return names[0] if names in (["void"], ["double"], ["float"], ["int"]) else _text(t)

    def _declared(self, name: str, caller: str) -> bool:
        """Whether the compiler has seen `name` in full where caller uses it, in every file that has caller."""
        return all(seen.get(name, k + 1) <= k for seen, defined in zip(self.seen, self.defined)
                   for k in [defined.get(caller)] if k is not None)

    def _agree(self, fn: str, at):
        """The compiler trusts the declaration it sees, so every one of them must fit the definition."""
        def shape(decl):
            return self._returns(fn, decl), [(p.struct, p.const, p.array, p.kind) for p in self._params(decl, fn)]

        for d in self.prototypes.get(fn, []):
            if self._returns(fn, d) != self._returns(fn) or d.type.args and shape(d) != shape(self._decl(fn)):
                raise Refused(f"{_where(at)}: call of {fn}, whose declaration at {_where(d)} does not fit its definition")

    def _literal(self, node, what: str) -> int:
        """The value of a decimal integer literal; everything else is refused."""
        if isinstance(node, c_ast.Constant) and node.type == "int" and re.fullmatch("0|[1-9][0-9]*", node.value):
            return int(node.value)
        raise Refused(f"{what} {_text(node)} is not a decimal integer literal")

    # what a function writes ------------------------------------------------------------------------------------
    def stores(self, name: str) -> tuple[dict, set]:
        """({parameter: where it is written through}, {parameters for which that is not clear}) of a function with a body:
        by itself or by a function it passes the pointer to, at any depth and on any branch. A const pointer is not written
        through. A callee without a body may write through every pointer that is not const."""
        found, unclear, seen, todo = {}, set(), set(), [(p.name, name, p.name) for p in self.params(name)
                                                       if (p.struct or p.array) and not p.const]
        while todo:
            first, fn, p = todo.pop()
            if (first, fn, p) in seen:
                continue
            seen.add((first, fn, p))
            if fn not in self.uses:
                self.uses[fn] = _Uses({x.name for x in self.params(fn) if x.struct or x.array}, self.functions[fn].body)
            uses = self.uses[fn]
            if p in uses.direct:
                found.setdefault(first, uses.direct[p])
            if p in uses.unclear:
                unclear.add(first)
            for whole, (_, callee, k) in ((x in uses.passed, x) for x in uses.passed + uses.inside if x[0] == p):
                decl = self.functions[callee].decl if callee in self.functions else next(
                    (d for d in self.prototypes.get(callee, ()) if d.type.args), None)
                if not whole and callee in MATH:
                    continue
                try:
                    theirs = self._params(decl, callee)[k]
                except (AttributeError, IndexError, Refused):  # not declared, or not with parameters that are read here
                    unclear.add(first)
                    continue
                if theirs.const:  # so is a number passed by value
                    continue
                if not whole:
                    unclear.add(first)
                elif callee in self.functions:
                    todo.append((first, callee, theirs.name))
                else:
                    found.setdefault(first, f"{_where(decl)}, where {callee} is declared without a body")
        return found, unclear

    def _may_store(self, name: str) -> set:
        """The parameters that the function writes through, or may write through."""
        found, unclear = self.stores(name)
        return found.keys() | unclear

    def _written_by(self, name: str, fixed: dict) -> set:
        """The parameters that a call left out of the reading may write through. The body decides, but only if the function
        can be read alone with these int values and just these outputs: then no path writes anywhere else."""
        loose = {p.name for p in self.params(name) if not p.const}
        if name not in self.functions or self._may_store(name) == loose:
            return loose
        key = name, tuple(sorted(fixed.items()))
        if key not in self.alone:
            other = copy.copy(self)
            other.table, other.inexact, other.literals = Table(), [], {}
            try:
                alone = other.extract_paths(name, fixed, sorted(self._may_store(name)), without_return=True)
                self.alone[key] = frozenset([*alone["outputs"], *alone["scratch"]])
            except Refused:
                self.alone[key] = None
        return loose if self.alone[key] is None else self.alone[key]

    def _length_in(self, name: str, fixed: dict, parameter: str) -> int | None:
        """The length of this array parameter if none is declared: what the function needs with these int values, or with others that it
        is also taken with (`directions`) if that is more. None if it is not known for these."""
        here = self._needed(name, fixed, parameter)
        return None if here is None else max([here, *(self._needed(name, x, parameter) or 0 for x in self.directions.get(name, ()))])

    def _needed(self, name: str, fixed: dict, parameter: str) -> int | None:
        """The smallest length of this array parameter that holds all that some path of the function reads or writes through it with
        these int values, in it or in a function called there; None without a body or if the function cannot be read alone. Every
        index is an int known while reading, so this does not depend on what the memory holds or on what overlaps."""
        key = name, tuple(sorted(fixed.items()))
        if key not in self.elements:
            other = copy.copy(self)
            other.table, other.inexact, other.literals, other.reached = Table(), [], {}, None
            if name in self.functions:
                try:
                    other.extract_paths(name, fixed, without_return=True)
                except Refused:  # an output that some path leaves unset does not matter here: then all paths have been run
                    pass
            self.elements[key] = other.reached
        reached = (self.elements[key] or {}).get(parameter)
        return None if reached is None else max(reached, default=-1) + 1

    # execution -------------------------------------------------------------------------------------------------
    def _set_up(self, name: str, fixed, outputs, opaque):
        self.assumes, self.fixed, self.opaque, self.reached = {}, dict(fixed or {}), tuple(opaque), None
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
        self.unset = frozenset(self.scratch.get(name, ()))
        if wrong := self.unset - {p.name for p in ps if (p.struct or p.array) and not p.const}:
            raise Refused(f"{name} cannot write to {', '.join(sorted(wrong))}, which is given as scratch")
        if outputs is not None:
            outputs = [x for x in outputs if x not in self.unset]
        self.expected = outputs
        self.unexpected = frozenset() if outputs is None else frozenset(writable - set(outputs) - self.unset)
        for fn in self.opaque:
            if fn == name or fn in MATH or fn not in self.functions and fn not in self.prototypes:
                raise Refused(f"{fn} cannot be opaque: it is not another function declared in the files")

    def extract(self, name: str, fixed=None, outputs=None) -> dict:
        """Run the function on symbols named `a.x` (member), `u[0]` (element) or `g` (double). Refuses every branch.

        fixed: {int parameter: value}; outputs: the pointer parameters expected to be written, None for no check.
        "inputs": (parameter, members or indices read, nothing for a double); "names": the same as symbol names;
        "out_names", "out"; "outputs": the parameters written; "assumes": pairs of parameters that must not overlap;
        "defines": the -D options; "cflags"; "fixed"; "scratch": its parameters in `self.scratch`, which are in no other
        list: Path.left has what a path wrote through them; "elements": {array parameter: the smallest length that holds all that
        is reached}, which the caller is assumed to provide."""
        self.path_now, self.without_return = None, False
        self._set_up(name, fixed, outputs, ())
        result, outs = self._finish(name, [self._run(name)], [""])
        return {**result, "out": outs[0]}

    def extract_paths(self, name: str, fixed=None, outputs=None, opaque=(), without_return=False) -> dict:
        """Like extract, with "paths" (a list of Path) in place of "out". Refuses if any path is refused.
        without_return: also read a function that returns a number, for what it writes only; "returns" is the type."""
        self._set_up(name, fixed, outputs, opaque)
        self.without_return = without_return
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
        for now, args in zip(paths, runs):
            now.left = {k: v for p, a in zip(self.params(name), args) if p.name in self.unset for k, v in _left(p, a).items()}
        returns = self._returns(name)
        return {**result, "paths": paths, **({} if returns == "void" else {"returns": returns})}

    def _run(self, name: str) -> list:
        """The arguments after one execution: a Ref for a pointer, a cell for a number."""
        self.depth, self.written, self.inside = 0, {}, None
        args = []
        for p in self.params(name):
            const = p.const or p.name in self.unexpected
            if p.struct:
                args.append(Ref(fresh(p.struct, p.name, self.table, p.name if const else None), const))
            elif p.array:
                args.append(Ref(Store(None, p.name, element=p.kind, unset=p.name in self.unset), const))
            else:
                args.append(cell(self.table.num(self.fixed[p.name]) if p.integer else self.table.var(p.name, p.kind), p.kind))
        if self._call(name, args, None) is not None and not self.without_return:
            raise Refused(f"{name} returns a value; only output through a pointer is read here")
        for p, a in zip(self.params(name), args):
            for leaf, v in zip(leaves(p.struct), flat(a.store)) if p.struct and p.name not in self.unset else ():
                if v is None:
                    raise Refused(f"{name} never sets {p.name}->{leaf}")
        return args

    def _finish(self, name: str, runs: list, labels: list) -> tuple[dict, list]:
        """Inputs and outputs over all paths, and the output nodes of each path in the order of out_names."""
        ps = self.params(name)
        self.reached = {p.name: sorted(set().union(*(args[k].store.read | args[k].store.written for args in runs)))
                        for k, p in enumerate(ps) if p.array}
        outputs = [p.name for p in ps if p.struct and not p.const and p.name not in self.unexpected | self.unset]
        if len(outputs) > 1:
            raise Refused(f"{name} has more than one non-const pointer to a struct; at most one is expected")
        inputs, names, out_names, outs = [], [], [], [[] for _ in runs]
        for k, p in enumerate(ps):
            if p.name in self.unset:
                continue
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
                "defines": list(self.defines), "cflags": self.cflags, "fixed": dict(self.fixed), "outputs": outputs,
                "scratch": [x for x in order if x in self.unset],
                "elements": {x: max(indices) + 1 for x, indices in self.reached.items() if indices}}, outs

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
                kind, value = self._expr(a, env)
                if not declared and (kind != "double" or p.kind != "double"):
                    raise Refused(f"{_where(st)}: {'integer' if kind == 'int' else kind} argument of {fn}, which is defined "
                                  "later; without a prototype C would not convert it to the type of the parameter")
                value = self._to(p.kind, (kind, value))
                out.append([value])
                continue
            ref = self._pointer(a, env)
            if ref.store.struct != p.struct or not p.struct and ref.store.element != p.kind:
                raise Refused(f"{_where(st)}: argument for {p.name} of {fn} points to another type")
            out.append(Ref(ref.store, ref.const, ref.sizes, ref.at))
        refs = [a for a in out if isinstance(a, Ref) and a.at is None]
        for x in refs:
            twice = [p.name for p, y in zip(ps, out) if isinstance(y, Ref) and y.at is None and y.store is x.store]
            if not x.const and len(twice) > 1 and (why := self._in_place(fn, x.store, twice)):
                raise Refused(f"{_where(st)}: {fn}: a struct or array that is written to is passed twice{why}")
        return [cell(*a, p.kind) if isinstance(a, list) else a for p, a in zip(ps, out)]

    def _in_place(self, fn: str, store: Store, names: list) -> str:
        """Why the same memory may not go to these parameters of fn; "" if it may. The formulas of an opaque function are
        read with its parameters apart, so they do not hold here. Pointers to one element are not counted: `_opaque` refuses
        them, and a body that is read finds the element in the array itself, in C's order."""
        if fn in self.opaque:
            return f", and the body of {fn} is not read here"
        if own := [x for x in names if x in self.scratch.get(fn, ())]:
            return f", and {own[0]} is scratch"
        if store.struct or store.kind:
            return ", and it is not an array of numbers"
        if len(names) != 2:
            return f", to {len(names)} parameters"
        written = [x for x in names if x in self._may_store(fn)]
        return "" if len(written) == 1 else f", and {fn} may write through {' and '.join(written) or 'neither'}"

    def _call(self, name, args, at):
        """args: a Ref for a pointer, a cell for a number. Returns (type, node), or None without a returned value."""
        if name not in self.functions:
            raise Refused(f"no function {name} in the file")
        if name in self.differs:
            raise Refused(self.differs[name])
        self.depth += 1
        if self.depth > 20:
            raise Refused(f"{name}: calls nested more than 20 deep")
        env, stored = ChainMap({}), self._may_store(name)
        for p, a in zip(self.params(name), args, strict=True):
            env[p.name] = a
            if isinstance(a, Ref):
                a.const = a.const or p.name not in stored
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

    def _value(self, node, fn: str, args: list, env, whole=False):
        """(type, node) of a call inside an expression. In general C fixes no order there, so nothing in it may write out.

        whole: C fixes the order of the call against everything else in its full expression ("Order" at the top of this
        file): from there it is reached only through casts, `!`, `&&`, `||`, `?:` and comparisons with a literal. So it
        may write, unless the function in which it stands was itself called where it may not."""
        if fn not in self.functions and fn not in self.opaque:
            raise Refused(f"{_where(node)}: call of {fn} inside an expression, and it is not defined in the file")
        caller = self.running
        if not self._declared(fn, caller):
            raise Refused(f"{_where(node)}: call of {fn} inside an expression before it is declared")
        given = self._arguments(node, fn, args, env, caller)
        before, self.inside = self.inside, self.inside or f"{fn}, called inside an expression at {_where(node)}"
        if whole:
            self.inside = before
        if fn not in self.opaque:
            result = self._call(fn, given, node)
        elif self._returns(fn) in REAL:
            result = self._returns(fn), self._opaque(node, fn, args, given, True)
        else:
            raise Refused(f"{_where(node)}: the value of {fn}, which is opaque and does not return a double or float")
        self.inside, self.running = before, caller
        if result is None:
            raise Refused(f"{_where(node)}: {fn} returns no value here")
        return result

    def _opaque(self, st, fn: str, args: list, given: list, used: bool = False) -> int | None:
        """Record a call without reading the callee, and put fresh symbols where it can write."""
        for a, node in zip(given, args):
            if isinstance(a, Ref) and a.at is not None:
                raise Refused(f"{_where(st)}: {_text(node)} points to one element of an array, and the body of {fn} is not read here")
        for x, d in self.globals.items():
            t = d and (d.type.type if isinstance(d.type, c_ast.ArrayDecl) else d.type)
            if not isinstance(t, c_ast.TypeDecl) or "const" not in t.quals:
                raise Refused(f"{_where(st)}: {fn} is opaque and could write to the global {x}")
        if fn in self.differs:
            raise Refused(self.differs[fn])
        now, T = self.path_now, self.table
        call = Call(fn, 1 + sum(c.function == fn for c in now.calls), [], len(now.conditions), st.coord.line, st.coord.file)
        label, ps, writes = f"{fn}#{call.number}", self.params(fn), []
        ints = {p.name: self._number(a[0], st) for p, a in zip(ps, given) if p.integer}
        written = self._written_by(fn, ints)
        for k, (p, a, node) in enumerate(zip(ps, given, args), 1):
            arg = Argument(k, p.name or f"argument{k}", _text(node))
            call.arguments.append(arg)
            if not isinstance(a, Ref):
                arg.value = a[0]
                continue
            if p.name in written:
                self._may_write(a, st)
            if p.struct:
                keys = leaves(p.struct)
                arg.before = {f"{arg.name}.{m}": v for m, v in zip(keys, flat(a.store))}
            else:
                sizes = a.sizes if p.name in written or p.size is None else (*a.sizes, p.size)
                length = max(sizes) if sizes else self._length_in(fn, ints, p.name)
                if length is None or sizes and (p.size or 0) > min(sizes):
                    raise Refused(f"{_where(st)}: how many elements {arg.text} has for the opaque {fn} is not known")
                for i in range(length):
                    if i not in a.store:  # the callee may read it, so it counts as an input
                        a.store[i] = None if a.store.unset else T.var(f"{a.store.root}[{i}]", p.kind)
                        if not a.store.unset:
                            a.store.read.add(i)
                keys = [f"{arg.name}[{i}]" for i in range(length)]
                arg.before = {m: a.store[i] for i, m in enumerate(keys)}
            if p.name not in written:
                if None in arg.before.values():
                    raise Refused(f"{_where(st)}: {arg.text} is passed to the opaque {fn} before it is set")
                continue
            arg.after = {m: T.var(f"{label}.{arg.name}.{m}" if p.struct else f"{label}.{m}", kind)
                         for m, kind in (typed_leaves(p.struct) if p.struct else [(m, p.kind) for m in keys])}
            new = list(arg.after.values())
            if p.name in self.scratch.get(fn, ()):  # under names that no output has
                arg.after = {scratch_name(m): x for m, x in zip(arg.before, new, strict=True)}
            writes.append((a.store, fresh(p.struct, a.store.root, T, f"{label}.{arg.name}") if p.struct
                           else dict(enumerate(new))))
        for p, a in [*zip(ps, given)] * 2:  # reads and writes in any order: a written argument is apart from all others
            if isinstance(a, Ref):
                self._touch(a.store, st, False)
                if p.name in written:
                    self._touch(a.store, st, True)
        for store, new in writes:
            store.update(new)
            store.written.update(new)
        now.calls.append(call)
        call.result = T.var(f"{label}.return", self._returns(fn)) if used else None
        return call.result

    def _block(self, st, env, name) -> bool:
        """A block, or the single statement of an arm, in its own scope. True if it returned from the function."""
        items = (st.block_items or []) if isinstance(st, c_ast.Compound) else [st]
        self.blocks[id(st)] = items
        inner = env.new_child()
        returned = any(self._statement(s, inner, name) for s in items)  # any() stops at the first return
        for x in inner.maps[0].values():
            if isinstance(x, Ref) and not isinstance(x, Pointer):  # an array of this block; a pointer's target may live on
                x = x.store
            if isinstance(x, Store):
                x.dead = True
        return returned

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
                arm = st.iftrue if self._condition(st.cond, env, whole=True) else st.iffalse
                return arm is not None and self._block(arm, env, name)
            if isinstance(st, c_ast.Compound):
                return self._block(st, env, name)
            self.path_now.lines.append((st.coord.file, st.coord.line, st.coord.column))
        if isinstance(st, c_ast.Decl) and isinstance(st.type, c_ast.PtrDecl):
            to = self._plain(st.type.type)
            if to is None or st.storage or not set(st.type.quals) <= {"const"}:
                raise Refused(f"{_where(st)}: declaration of {st.name}: a local pointer is read if it points to a struct, a double "
                              "or a float and has no other word than const")
            if st.name in env.maps[0]:
                raise Refused(f"{_where(st)}: {st.name} is declared twice")
            env[st.name] = new = Pointer(to, "const" in st.type.type.quals, "const" in st.type.quals)
            if st.init is not None:  # in scope, and not set, inside its own initial value
                self._aim(new, st.init, env, st)
        elif isinstance(st, c_ast.Decl) and isinstance(st.type, c_ast.ArrayDecl):
            self._local_array(st, env)
        elif isinstance(st, c_ast.Decl):
            kind = self._plain(st.type)
            if kind is None and not self._int(st.type) or st.storage:
                raise Refused(f"{_where(st)}: declaration of {st.name} is not a plain double, int or struct, nor a float")
            if st.name in env.maps[0]:
                raise Refused(f"{_where(st)}: {st.name} is declared twice")
            if not isinstance(kind, Struct):  # in scope, and not set, inside its own initial value
                env[st.name] = new = cell(None, kind or "int", "const" in st.type.quals)
                if st.init is not None:
                    self._keep(new, 0, self._assigned(st.init, env, new), st.init)
            else:
                env[st.name] = new = fresh(kind, None, self.table)
                new.const = "const" in st.type.quals
                if st.init is not None:
                    listed = isinstance(st.init, c_ast.InitList)
                    self._fill(new, self._listed(st.init, kind, env) if listed else self._whole(st.init, kind, env))
        elif isinstance(st, c_ast.Assignment):
            if st.op not in ("=", "+=", "-=", "*=", "/="):
                raise Refused(f"{_where(st)}: assignment with {st.op}")
            target = env.get(st.lvalue.name) if isinstance(st.lvalue, c_ast.ID) else None
            if st.op == "=" and isinstance(target, Ref):
                if not isinstance(target, Pointer) or target.fixed:
                    raise Refused(f"{_where(st)}: assignment to {st.lvalue.name}; only a local pointer that is not const can be set "
                                  "to another place")
                self._aim(target, st.rvalue, env, st)
                return False
            if st.op == "=" and isinstance(kind := self._stored(st.lvalue, env), Struct):
                values = self._whole(st.rvalue, kind, env)  # in full, before anything is stored
                store = self._object(st.lvalue, env, write=True)
                if store is None:
                    raise Refused(f"{_where(st)}: {_text(st.lvalue)} as the place of a whole struct; only a, *p, p[0], a.b or p->b is read")
                self._fill(store, values)
                self._touch(store, st, True)
                return False
            if st.op == "=":
                self._assigned(st, env)
                return False
            if self._is_int(st.lvalue, env):
                env[st.lvalue.name][0] = self._known(c_ast.BinaryOp(st.op[0], st.lvalue, st.rvalue, st.coord), env)
                return False
            value = self._expr(st.rvalue, env)
            value = self._arithmetic(st.op[0], self._expr(st.lvalue, env), value)
            now = self.path_now
            before = now and (len(now.conditions), len(now.known))
            place = self._place(st.lvalue, env, write=True)
            if now and before != (len(now.conditions), len(now.known)):  # C evaluates it once, and here it was read twice
                raise Refused(f"{_where(st)}: a condition inside the left side of {st.op}")
            self._write(place, value, st)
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

    def _assigned(self, node, env, own=None) -> tuple:
        """The value of `node`, a full expression that may assign: a = b = c. own: the number that is declared with it.

        The value of an assignment is what its left side holds after the store, in the type of the left side (C11 6.5.16p3),
        so each link converts what it takes from the link on its right. A store comes after the values of its own two sides,
        and C gives no order between the stores. So no two may write the same object, and no left side may depend on one that
        another link writes. Two parameters that are written here must be apart; _touch notes that."""
        links = []
        while isinstance(node, c_ast.Assignment):
            if node.op != "=":
                raise Refused(f"{_where(node)}: operator {node.op} inside another assignment")
            if isinstance(self._stored(node.lvalue, env), Struct):
                raise Refused(f"{_where(node)}: a whole struct is assigned inside another assignment")
            links.append(node)
            node = node.rvalue
        value = self._expr(node, env, all(isinstance(x.lvalue, c_ast.ID) for x in links))
        places = [self._place(x.lvalue, env, write=True) for x in links]
        for (store, key), x in zip(places, links):
            if isinstance(store.get(key), dict):
                raise Refused(f"{_where(x)}: assignment to a whole struct or array")
        if len(links) + (own is not None) > 1:
            self._no_order(links, [(id(store), key) for store, key in places] + ([(id(own), 0)] if own is not None else []))
        for (store, key), x in reversed([*zip(places, links)]):
            self._write((store, key), value, x)
            value = store.type_of(key), store[key]
        return value

    @staticmethod
    def _no_order(links: list, objects: list):
        """Refuse a chain of assignments whose result depends on the order of its stores."""
        if len(set(objects)) < len(objects):
            raise Refused(f"{_where(links[0])}: {_text(links[0])} writes the same object twice, in no order that C defines")
        names = [x.lvalue.name for x in links if isinstance(x.lvalue, c_ast.ID)]
        for x in links:
            todo = [] if isinstance(x.lvalue, c_ast.ID) else [x.lvalue]
            while todo:
                part = todo.pop()
                if isinstance(part, c_ast.FuncCall):
                    raise Refused(f"{_where(x)}: a call on the left side of one of several assignments in one expression")
                if isinstance(part, c_ast.ID) and part.name in names:
                    raise Refused(f"{_where(x)}: {_text(x.lvalue)} depends on {part.name}, which is assigned in the same expression")
                todo += [c for _, c in part.children() if not (isinstance(part, c_ast.StructRef) and c is part.field)]

    def _local_array(self, st, env):
        """T v[n]; or T v[n] = {...}; for doubles or floats. v is then a name for the n elements, as an array parameter is."""
        kind, size, listed = self._plain(st.type.type), getattr(st.type.dim, "value", ""), isinstance(st.init, c_ast.InitList)
        if st.type.dim is None and listed and not any(isinstance(x, c_ast.NamedInitializer) for x in st.init.exprs):
            size = str(len(st.init.exprs))
        if kind not in REAL or st.storage or st.type.dim_quals or not re.fullmatch("[1-9][0-9]{0,3}", size):
            raise Refused(f"{_where(st)}: declaration of {st.name}: a local array is read if it has doubles or floats and one size, "
                          "written as a number")
        if st.name in env.maps[0]:
            raise Refused(f"{_where(st)}: {st.name} is declared twice")
        if st.init is not None and not listed:
            raise Refused(f"{_where(st)}: the array {st.name} is declared with a value that is not a list in braces")
        store = Store(None, None, element=kind)
        store.update(dict.fromkeys(range(int(size))))  # not set
        env[st.name] = Ref(store, "const" in st.type.type.quals, (int(size),))
        if listed:
            self._fill(store, self._listed(st.init, (kind, int(size)), env))

    def _object(self, node, env, write=False) -> Store | None:
        """The storage of the struct that a place names (a, *p, p[0], a.b, p->b), or None if the place is no struct."""
        if isinstance(node, c_ast.ID):
            store = env.get(node.name)
            if not isinstance(store, Store) or not store.struct:
                return None
            if write and store.const:
                raise Refused(f"{_where(node)}: write to {node.name}, which is const")
            return store
        if isinstance(node, c_ast.StructRef):
            if not isinstance(self._stored(node, env), Struct):
                return None
            store, key = self._place(node, env, write)
            return store[key]
        star = isinstance(node, c_ast.UnaryOp) and node.op == "*"
        first = isinstance(node, c_ast.ArrayRef) and isinstance(node.subscript, c_ast.Constant) and node.subscript.value == "0"
        ref = self._ref(node.expr if star else node.name, env) if star or first else None
        if ref is None or not ref.store.struct:
            return None
        if write:
            self._may_write(ref, node)
        return ref.store

    def _whole(self, node, struct: Struct, env) -> dict:
        """The value of an expression that is a whole struct: {member: node}, where a member that is a struct or an array has such
        a dictionary itself. Everything is read and converted here, so the caller may store into what was read."""
        node = self._chosen(node, env)
        if isinstance(node, c_ast.CompoundLiteral):
            if self._plain(node.type.type) != struct:
                raise Refused(f"{_where(node)}: {_text(node)} has another type than the struct {struct.name} it is stored in")
            return self._listed(node.init, struct, env)
        store = self._object(node, env)
        if store is None:
            raise Refused(f"{_where(node)}: {_text(node)} as the value of a struct; only a, *p, a.b, p->b, a list (T){{...}}, or ?: "
                          "between these is read")
        if store.struct != struct:
            raise Refused(f"{_where(node)}: {_text(node)} has another type than the struct {struct.name} it is stored in")

        def read(part):
            if None in part.values():
                raise Refused(f"{_where(node)}: {_text(node)} is copied before all of it is set")
            return {k: read(v) if isinstance(v, dict) else v for k, v in part.items()}
        values = read(store)
        self._touch(store, node, False)
        return values

    def _listed(self, node, kind, env) -> dict:
        """The value of a list in braces for a Struct or for (type, size) of an array, in the form of `_whole`. A value without a
        name goes to the member after the last one; each is converted to the type of its member (C11 6.7.9p11, p17); a member
        that is not listed is 0 (p19, p21). C fixes no order between the values, and none has an effect (p23)."""
        fields = dict(kind.fields) if isinstance(kind, Struct) else dict.fromkeys(range(kind[1]), kind[0])
        order, out, at = list(fields), {}, 0
        if not node.exprs:
            raise Refused(f"{_where(node)}: a list in braces without a value is not C11")
        first = node.exprs[0]
        if len(node.exprs) == 1 and isinstance(first, c_ast.Constant) and first.type in ("int", *REAL) \
                and not isinstance(fields[order[0]], str) and self._expr(first, ChainMap({}))[1] == self.table.num(0):
            return self._zero(kind)  # {0} for a struct that starts with a struct or an array: the first number in it, and the rest
        for item in node.exprs:
            if isinstance(item, c_ast.NamedInitializer):
                name = getattr(item.name[0], "expr", item.name[0])  # an index may come in a node of its own
                key = name.name if isinstance(name, c_ast.ID) and isinstance(kind, Struct) else None
                if isinstance(name, c_ast.Constant) and not isinstance(kind, Struct) and re.fullmatch("0|[1-9][0-9]*", name.value):
                    key = int(name.value)
                if len(item.name) != 1 or key not in fields:
                    raise Refused(f"{_where(item.expr)}: {_text(item)} in a list; only one name of a member, or one index that is a "
                                  "number inside the array, is read")
                at, item = order.index(key), item.expr
            if at >= len(order):
                raise Refused(f"{_where(item)}: more values in the list than members")
            key = order[at]
            if key in out:
                raise Refused(f"{_where(item)}: {key} is set twice in one list")
            out[key] = self._item(item, key, fields[key], kind, env)
            at += 1
        return {key: out[key] if key in out else self._zero(fields[key], key, kind) for key in order}

    def _item(self, node, key, kind, owner, env):
        """One value of a list, for the member `key` of this kind."""
        if kind is None:
            self._zero(kind, key, owner)
        if isinstance(kind, str):
            if isinstance(node, c_ast.InitList):
                raise Refused(f"{_where(node)}: braces around the value of the single number {key}")
            return self._to(kind, self._expr(node, env))
        if isinstance(node, c_ast.InitList):
            return self._listed(node, kind, env)
        if isinstance(kind, Struct) and (isinstance(node, c_ast.CompoundLiteral) or self._stored(node, env) == kind):
            return self._whole(node, kind, env)
        raise Refused(f"{_where(node)}: {_text(node)} for the member {key}, which is a struct or an array; its values need braces of "
                      "their own here")

    def _zero(self, kind, key="", owner=None):
        """What C puts in a member that a list does not name: the number 0, in every number of it."""
        if kind is None:
            raise Refused(f"struct {owner.name}: member {key} is not a double or float, an array of these or a struct of these")
        if isinstance(kind, Struct):
            return {name: self._zero(k, name, kind) for name, k in kind.fields}
        zero = self._to(kind[0] if isinstance(kind, tuple) else kind, ("int", self.table.num(0)))  # as for `= 0`
        return dict.fromkeys(range(kind[1]), zero) if isinstance(kind, tuple) else zero

    def _fill(self, store: Store, values: dict):
        """Store a whole struct or array."""
        for key, value in values.items():
            if isinstance(value, dict):
                self._fill(store[key], value)
            else:
                store[key] = value
                store.written |= {key}

    def _keep(self, store, key, value: tuple, node):
        """Store a value (type, node), converted to the type of the place."""
        kind = store.type_of(key)
        if kind == "int":
            if value[0] != "int":
                raise Refused(f"{_where(node)}: {_text(node)} is a {value[0]} where an int is needed")
            store[key] = self.table.num(self._number(value[1], node))
        else:
            store[key] = self._to(kind, value)

    def _write(self, place: tuple, value: tuple, st):
        """Do the store of the assignment st."""
        store, key = place
        self._keep(store, key, value, st.rvalue)
        store.written.add(key)
        self._touch(store, st, True)

    def _return(self, st, env, name):
        kind = self._returns(name)
        if (st.expr is None) != (kind == "void"):
            raise Refused(f"{_where(st)}: return with{'' if st.expr else 'out'} a value in {name}, which returns {kind}")
        if kind not in ("void", "int", *REAL):
            raise Refused(f"{_where(st)}: {name} returns {kind}, not a double, float or int")
        if kind == "void":
            return None
        given = cell(None, kind)
        self._keep(given, 0, self._assigned(st.expr, env), st.expr)
        return kind, given[0]

    def _condition(self, node, env, value=False, whole=False) -> bool:
        """The outcome of a condition on the current path. Records each comparison that C evaluates.

        value: the outcome is used as a number, 0 or 1. The compiler may then compute a comparison without a branch, and
        Path.loose says so. An operand of && or || is branched on also then, unless the other one is a literal.

        whole: a call that is all of the condition may write (_value). Then it may also do so in every part of `!`, `&&`,
        `||` and `?:`, since C fixes the order of the parts and evaluates only those read here, and in one side of a
        comparison if the other is a literal."""
        if isinstance(node, c_ast.UnaryOp) and node.op == "!":
            return not self._condition(node.expr, env, value, whole)
        if isinstance(node, c_ast.BinaryOp) and node.op in ("&&", "||"):
            value = _fixed(node.left) or _fixed(node.right)
            left = self._condition(node.left, env, value, whole)
            return left if left == (node.op == "||") else self._condition(node.right, env, value, whole)
        if isinstance(node, c_ast.TernaryOp):
            plain = _fixed(node.iftrue) and _fixed(node.iffalse)
            arm = node.iftrue if self._condition(node.cond, env, plain, whole) else node.iffalse
            return self._condition(arm, env, value, whole)
        if value or _fixed(node):
            self.path_now.loose.add((node.coord.file, node.coord.line, node.coord.column, _text(node)))
        if isinstance(node, c_ast.BinaryOp) and node.op in COMPARE:
            alone = whole and (_literal_number(node.left) or _literal_number(node.right))
            left, right = self._expr(node.left, env, alone), self._expr(node.right, env, alone)
            kind = _common(left[0], right[0])
            if kind == "int":  # decided by known numbers, so no condition on the input
                return self._decided(node, COMPARE[node.op](self._number(left[1], node.left), self._number(right[1], node.right)))
            l, r = self._to(kind, left), self._to(kind, right)
            seen = self.path_now.conditions
            taken = self.plan[len(seen)] if len(seen) < len(self.plan) else True
            seen.append((Comparison(node.op, l, r, node.coord.line, node.coord.column,
                                    _text(node), node.coord.file), taken))
            return taken
        if self._is_int(node, env):
            return self._decided(node, self._number(self._known(node, env, whole), node) != 0)
        what = f"operator {node.op}" if hasattr(node, "op") else f"expression of kind {type(node).__name__}"
        raise Refused(f"{_where(node)}: {what} used as a condition; only comparisons of doubles and own int functions are read, "
                      "and other int values")

    def _decided(self, node, taken: bool) -> bool:
        """Note a condition that known integers decide."""
        self.path_now.known.append((node.coord.file, node.coord.line, node.coord.column, _text(node), taken))
        return taken

    def _kind(self, node, env):
        """The C type of a number expression without reading it: "double", "float", "int", None if it is not known. For ?:
        it depends on both arms, and only one is read on a path."""
        if isinstance(node, c_ast.Constant):
            return node.type if node.type in ("int", *REAL) else None
        if isinstance(node, c_ast.Cast):
            return self._plain(node.to_type.type)
        if _truth(node):
            return "int"
        if isinstance(node, c_ast.TernaryOp):
            return _common(self._kind(node.iftrue, env), self._kind(node.iffalse, env))
        if isinstance(node, c_ast.UnaryOp) and node.op in ("-", "+"):
            return self._kind(node.expr, env)
        if isinstance(node, c_ast.BinaryOp):
            return _common(self._kind(node.left, env), self._kind(node.right, env))
        if isinstance(node, c_ast.FuncCall) and isinstance(node.name, c_ast.ID):
            fn = node.name.name
            if fn in MATH:
                return "float" if fn[-1] == "f" else "double"
            kind = self._returns(fn) if fn in self.functions or fn in self.opaque else None
            return kind if kind in ("int", *REAL) else None
        if isinstance(node, c_ast.ID) and node.name not in env and self.globals.get(node.name):
            return self._plain(self.globals[node.name].type)
        kind = self._stored(node, env)
        return kind if kind in ("int", *REAL) else None

    def _stored(self, node, env):
        """What an lvalue holds: a type of a number, a Struct, (type, size) of an array, or None."""
        base = env.get(node.name) if isinstance(node, c_ast.ID) else None
        if isinstance(node, c_ast.ID):
            return getattr(base, "kind", None) or getattr(base, "struct", None)
        if isinstance(node, c_ast.StructRef):
            node = self._arrow(node)
            at = env.get(getattr(node.name, "name", None)) if node.type == "->" and isinstance(node.name, c_ast.ID) else None
            struct = at.to if isinstance(at, Ref) else self._stored(node.name, env) if node.type == "." else None
            return dict(struct.fields).get(node.field.name) if isinstance(struct, Struct) else None
        name = node.name if isinstance(node, c_ast.ArrayRef) else getattr(node, "expr", None)
        if isinstance(name, c_ast.ID):
            at = env.get(name.name)
            return at.to if isinstance(at, Ref) else None
        kind = self._stored(name, env) if isinstance(name, c_ast.StructRef) else None
        return kind[0] if isinstance(kind, tuple) else None

    def _is_int(self, node, env) -> bool:
        return self._kind(node, env) == "int"

    def _number(self, v: int, node) -> int:
        """The value of an integer node, which must fit an int."""
        value = int(self.table.nodes[v][1])
        if not INT[0] <= value <= INT[1]:
            raise Refused(f"{_where(node)}: integer overflow: {value} in {_text(node)} does not fit an int")
        return value

    def _known(self, node, env, whole=False) -> int:
        """The node of an integer expression."""
        kind, v = self._expr(node, env, whole)
        if kind != "int":
            raise Refused(f"{_where(node)}: {_text(node)} is a {kind} where an int is needed")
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

    @staticmethod
    def _arrow(node):
        """(*p).x is p->x (C11 6.5.2.3)."""
        at = node.name
        if node.type == "." and isinstance(at, c_ast.UnaryOp) and at.op == "*" and isinstance(at.expr, c_ast.ID):
            return c_ast.StructRef(at.expr, "->", node.field, node.coord)
        return node

    @staticmethod
    def _ref(node, env) -> Ref | None:
        """The pointer with this name, None if it is no such name. It must point to something that still exists: the value of a
        pointer is indeterminate before it is set and after the block of its target has ended (C11 6.2.4p2, p6)."""
        ref = env.get(node.name) if isinstance(node, c_ast.ID) else None
        if not isinstance(ref, Ref):
            return None
        if ref.store is None:
            raise Refused(f"{_where(node)}: pointer {node.name} is used before it is set")
        if ref.store.dead:
            raise Refused(f"{_where(node)}: pointer {node.name} is used after the end of the block of the variable it points to")
        return ref

    def _chosen(self, node, env):
        """The arm of ?: (also in an arm) that this path takes, for a value that is a pointer or a struct."""
        while isinstance(node, c_ast.TernaryOp):  # with equal arms the compiler may leave the condition out
            same = _text(node.iftrue) == _text(node.iffalse)
            if not self.path_now:
                raise Refused(f"{_where(node)}: expression of kind TernaryOp")
            node = node.iftrue if self._condition(node.cond, env, same) else node.iffalse
        return node

    def _aim(self, q: Pointer, node, env, st):
        """q = node, for a local pointer q. What q names then is the same object, with its size. It stays const if the pointer it
        is made from is const, also where that is only because `stores` found no write through it."""
        node = self._chosen(node, env)
        name = _text(st.lvalue) if isinstance(st, c_ast.Assignment) else st.name
        address = isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ID)
        if not address and not isinstance(node, c_ast.ID):
            raise Refused(f"{_where(st)}: pointer {name} is set to {_text(node)}; only another pointer, the address of a local "
                          "variable, or ?: between these is read")
        ref = self._pointer(node, env)
        if ref.to != q.to:
            raise Refused(f"{_where(st)}: pointer {name} is set to {_text(node)}, which points to another type")
        q.store, q.const, q.sizes, q.at = ref.store, q.readonly or ref.const, ref.sizes, ref.at

    def _pointed(self, node, env) -> list:
        """[(type pointed to, const)] for every arm of a pointer argument with ?:, without evaluating anything."""
        if isinstance(node, c_ast.TernaryOp):
            return self._pointed(node.iftrue, env) + self._pointed(node.iffalse, env)
        address = isinstance(node, c_ast.UnaryOp) and node.op == "&"
        element = address and isinstance(node.expr, c_ast.ArrayRef)
        at = node.expr.name if element else node.expr if address else node
        x = env.get(at.name) if isinstance(at, c_ast.ID) else None
        if isinstance(x, Ref) and (not isinstance(x.to, Struct) if element else not address):
            return [(x.to, x.const)]
        if isinstance(x, Store) and address and not element and x.kind != "int":
            return [(x.struct or x.kind, x.const)]
        raise Refused(f"{_where(node)}: {_text(node)} as an arm of ?: in a pointer argument; only a pointer, &x of a local "
                      "variable and &a[i] of an array of numbers are read there")

    def _pointer(self, node, env) -> Ref:
        """What a pointer argument points to: a whole object, or one element of an array (Ref.at)."""
        if isinstance(node, c_ast.TernaryOp):
            arms = self._pointed(node, env)
            if any(to != arms[0][0] for to, _ in arms):
                raise Refused(f"{_where(node)}: the arms of {_text(node)} point to different types")
            ref = self._pointer(self._chosen(node, env), env)
            return Ref(ref.store, any(const for _, const in arms), ref.sizes, ref.at)
        if ref := self._ref(node, env):
            return ref
        if isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ID) \
                and isinstance(env.get(node.expr.name), Store) and env[node.expr.name].kind != "int":
            store = env[node.expr.name]
            return Ref(store, store.const, (1,) if store.kind else ())
        if isinstance(node, c_ast.UnaryOp) and node.op == "&" and isinstance(node.expr, c_ast.ArrayRef):
            ref = self._ref(node.expr.name, env)
            if ref and not ref.store.struct:
                i = self._index(node.expr, env)
                self._in_range(ref, i, node.expr)
                return Ref(ref.store, ref.const, (1,), (ref.at or 0) + i)
        raise Refused(f"{_where(node)}: pointer argument that is neither a parameter nor &local, nor a local pointer, nor &a[i] of "
                      "an array of numbers")

    @staticmethod
    def _in_range(ref: Ref, i: int, node):
        """Refuse the element `node` if its index i is not in what the pointer points to."""
        name = node.name.name
        if ref.at is not None and i > 0:
            raise Refused(f"{_where(node)}: index {i} on {name}, which points to one element of an array here; only {name}[0] is read")
        if ref.sizes and i >= min(ref.sizes):
            raise Refused(f"{_where(node)}: index {i} is outside {name}, declared with {min(ref.sizes)} elements")

    def _is_scratch(self, store: Store, text: str) -> str:
        return f": {text} is in {store.root}, which is scratch, so its value from before the call may not be used" \
            if store.root in self.unset else ""

    def _may_write(self, ref: Ref, node):
        if ref.store.root in self.unexpected:
            raise Refused(f"{_where(node)}: write through {ref.store.root}, which is not expected as output")
        if ref.const:
            raise Refused(f"{_where(node)}: write through a const pointer")
        if self.inside:
            raise Refused(f"{_where(node)}: write through a pointer in {self.inside}")

    def _constant(self, node) -> tuple:
        """(type, node) of a file-scope static const double or float."""
        def plain(n):
            return isinstance(n, c_ast.Constant) or isinstance(n, c_ast.Cast) and plain(n.expr) \
                or isinstance(n, c_ast.UnaryOp) and n.op in ("-", "+") and plain(n.expr) \
                or isinstance(n, c_ast.BinaryOp) and plain(n.left) and plain(n.right)

        d = self.globals[node.name]
        if d is None or d.storage != ["static"] or self._plain(d.type) not in REAL or "const" not in d.type.quals \
                or not plain(d.init) or not self._declared(node.name, self.running):
            raise Refused(f"{_where(node)}: {node.name} is a global that is not one static const double "
                          "or float with a constant value")
        if node.name in self.differs:
            raise Refused(self.differs[node.name])
        kind = self._plain(d.type)
        return kind, self._to(kind, self._expr(d.init, ChainMap({})))

    def _place(self, node, env, write=False):
        """(container, key) of an lvalue."""
        if isinstance(node, c_ast.ID):
            v = env.get(node.name)
            if isinstance(v, Store) and v.kind:
                return v, 0
            if isinstance(v, Ref):
                raise Refused(f"{_where(node)}: {node.name} is a pointer; it is read in {node.name}->x, {node.name}[i], *{node.name}, as "
                              "an argument, and as the value of a local pointer, not as a number")
            raise Refused(f"{_where(node)}: {node.name} is not a local double")
        if isinstance(node, c_ast.StructRef):
            node = self._arrow(node)
            if node.type == "->":
                base = self._ref(node.name, env)
                if base is None:
                    raise Refused(f"{_where(node)}: -> on something that is not a pointer parameter or a local pointer")
                if write:
                    self._may_write(base, node)
                store = base.store
            elif isinstance(node.name, c_ast.ID):
                store = env.get(node.name.name)
                if write and isinstance(store, Store) and store.const:
                    raise Refused(f"{_where(node)}: write to {node.name.name}, which is const")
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
            base = self._ref(node.name, env)
            if base is None or base.store.struct:
                raise Refused(f"{_where(node)}: index on something that is not an array parameter")
            i = self._index(node, env)
            self._in_range(base, i, node)
            i += base.at or 0
            if write:
                self._may_write(base, node)
            if not write and i not in base.store:  # not written yet, so this is the value from before the call
                if base.store.unset:
                    raise Refused(f"{_where(node)}: value read before it is set{self._is_scratch(base.store, _text(node))}")
                base.store[i] = self.table.var(f"{base.store.root}[{i}]", base.store.element)
                base.store.read.add(i)
            return base.store, i
        if isinstance(node, c_ast.UnaryOp) and node.op == "*" and isinstance(node.expr, c_ast.ID):
            return self._place(c_ast.ArrayRef(node.expr, c_ast.Constant("int", "0"), node.coord), env, write)
        if isinstance(node, c_ast.UnaryOp):
            raise Refused(f"{_where(node)}: operator {node.op} on the left of an assignment")
        raise Refused(f"{_where(node)}: place of kind {type(node).__name__}")

    def _to(self, kind: str, value: tuple) -> int:
        """The node of a value (type, node) after C converted it. Only a conversion to float can round: an int is exact."""
        return self.table.add("float", value[1]) if kind == "float" and value[0] != "float" else value[1]

    def _arithmetic(self, op, left: tuple, right: tuple) -> tuple:
        """+ - * / on two values (type, node), in the type C computes in."""
        kind = _common(left[0], right[0])
        a, b = self._to(kind, left), self._to(kind, right)
        if op == "/" and self.path_now:
            self.path_now.needs.append(("nonzero", b))
        return kind, self.table.add(op + "f" if kind == "float" else op, a, b)

    def _literal_value(self, node) -> int:
        """The node of a literal with a decimal point, with an f or without."""
        text = node.value.rstrip("fF")
        try:
            value = Fraction(text)
        except ValueError:
            raise Refused(f"{_where(node)}: constant {node.value} is not plain decimal") from None
        try:
            stored = Fraction(nearest(value, node.type))
        except OverflowError:
            raise Refused(f"{_where(node)}: constant {node.value} is too large for a {node.type}") from None
        if self.known:
            self._compare(node, text, value, stored)
        if stored == value:
            return self.table.num(value)
        self.inexact.append(f"{_where(node)}: {node.value}")
        return self.table.add("decimal", value, node.type)

    def _compare(self, node, text: str, value: Fraction, stored: Fraction):
        """Is the literal a number of `known` as a machine number? Then the exact view takes that number. The node keeps the
        decimal, so the rounded view keeps the constant of the C. hllc/PROPERTIES.md, "Decimals that are gamma as a machine number"."""
        if any(e == value for _, e in self.known):
            return
        same = [(name, e) for name, e in self.known if _stored(e, node.type) == stored] if stored != value else []
        if same:
            (name, e), *rest = same
            self.table.meant[value, node.type] = e
            row = {"read as": str(e), "which is": name}
            if others := [f"{n} = {x}" for n, x in rest if x != e]:
                row["also stored as it"] = others
        else:
            _, digits, exponent = Decimal(text).as_tuple()
            near = [(abs(value - e), k) for k, (_, e) in enumerate(self.known) if abs(value - e) < Fraction(10) ** exponent]
            if len(digits) < LOOKS_LIKE or not near:
                return
            name, e = self.known[min(near)[1]]
            row = {"read as": "the decimal", "is not": f"{name} = {e}"}
        row = self.literals.setdefault((node.value, node.type), {"literal": node.value, "type": node.type, **row, "used at": []})
        if _where(node) not in row["used at"]:
            row["used at"].append(_where(node))

    def _math(self, node, fn: str, args: list) -> tuple:
        """A call of a function of math.h: the arguments are converted, then the call is one operation."""
        kind, now = "float" if fn[-1] == "f" else "double", self.path_now
        values = [self._to(kind, a) for a in args]
        if fn in ("sqrt", "sqrtf") and now:
            now.needs.append(("nonneg", values[0]))
        if fn in ("pow", "powf"):
            if not now and not self.textbook:
                raise Refused(f"{_where(node)}: {fn} in straight-line reading, which records no condition on its base")
            exponent = _text(node.args.exprs[1])
            if self.table.variables([values[1]]):
                raise Refused(f"{_where(node)}: the exponent {exponent} of {fn} is not constant")
            try:
                e, = exact(self.table, [values[1]], {})
            except (Irrational, ZeroDivisionError):
                raise Refused(f"{_where(node)}: the exponent {exponent} of {fn} is not a rational number") from None
            if now and (e.denominator > 1 or abs(e) > MAX_POWER):
                now.needs.append(("positive", values[0]))
            elif now and e < 0:
                now.needs.append(("nonzero", values[0]))
        return kind, self.table.add(fn, *values)

    def _expr(self, node, env, whole=False):
        """(type, node number); the type is "double", "float" or "int". whole: see _value."""
        T = self.table
        if isinstance(node, c_ast.Constant):
            if node.type in REAL:
                return node.type, self._literal_value(node)
            if node.type == "int":
                value = self._literal(node, f"{_where(node)}: constant")
                if value > 2**53:
                    raise Refused(f"{_where(node)}: integer {value} is above 2^53; its conversion to double may round")
                return "int", T.num(value)
            raise Refused(f"{_where(node)}: constant {node.value} of type {node.type}")
        if isinstance(node, c_ast.Cast):
            kind = self._plain(node.to_type.type)
            if kind not in REAL:
                raise Refused(f"{_where(node)}: cast to {_text(node.to_type)}")
            return kind, self._to(kind, self._expr(node.expr, env, whole))
        if isinstance(node, c_ast.ID) and node.name not in env and node.name in self.globals:
            return self._constant(node)
        if isinstance(node, (c_ast.ID, c_ast.StructRef, c_ast.ArrayRef)) \
                or isinstance(node, c_ast.UnaryOp) and node.op == "*" and isinstance(node.expr, c_ast.ID):
            store, key = self._place(node, env)
            if store[key] is None:
                raise Refused(f"{_where(node)}: value read before it is set" + self._is_scratch(store, _text(node)))
            if isinstance(store[key], dict):
                raise Refused(f"{_where(node)}: a whole struct or array used as a number")
            self._touch(store, node, False)
            return store.type_of(key), store[key]
        if isinstance(node, c_ast.UnaryOp) and node.op in ("-", "+"):
            kind, v = self._expr(node.expr, env)
            if kind == "int" and node.op == "-" and T.nodes[v][1] == INT[0]:
                raise Refused(f"{_where(node)}: integer overflow: {_text(node)} is -({INT[0]})")
            if kind == "int":  # a number again: the integer -0 is 0, not the double -0.0
                return kind, T.num((-1 if node.op == "-" else 1) * T.nodes[v][1])
            return kind, (T.add("negf" if kind == "float" else "neg", v) if node.op == "-" else v)
        if isinstance(node, c_ast.BinaryOp) and node.op in ("+", "-", "*", "/", "%"):
            left, right = self._expr(node.left, env), self._expr(node.right, env)
            integers = left[0] == right[0] == "int"
            if integers and node.op != "/":
                return "int", self._integer(node, left[1], right[1])
            if integers:
                raise Refused(f"{_where(node)}: integer arithmetic")
            if node.op == "%":
                raise Refused(f"{_where(node)}: % on doubles")
            return self._arithmetic(node.op, left, right)
        if isinstance(node, c_ast.FuncCall):
            fn, args = self._fn(node)
            if fn in MATH:
                if len(args) != MATH[fn]:
                    raise Refused(f"{_where(node)}: {fn} with {len(args)} arguments")
                return self._math(node, fn, [self._expr(a, env) for a in args])
            return self._value(node, fn, args, env, whole)
        if _truth(node) and self.path_now:
            return "int", T.num(int(self._condition(node, env, True, whole)))
        if isinstance(node, c_ast.TernaryOp) and self.path_now:
            plain = self._is_int(node, env)  # then the compiler may find the number without a branch
            arm = node.iftrue if self._condition(node.cond, env, plain, whole) else node.iffalse
            value = self._expr(arm, env, whole)
            if self._kind(arm, env) != value[0]:
                raise Refused(f"{_where(node)}: the type of {_text(arm)} is not clear")
            kind = self._kind(node, env)
            if kind is None:  # known integers may decide the condition, and then the other arm is never read
                raise Refused(f"{_where(node)}: the type of {_text(node)} is not clear, because one arm is not read here")
            return kind, self._to(kind, value)
        what = f"operator {node.op}" if hasattr(node, "op") else f"expression of kind {type(node).__name__}"
        if isinstance(node, c_ast.Assignment):
            what += " inside an expression; an assignment is read as a statement, a returned value or the value of another assignment"
        raise Refused(f"{_where(node)}: {what}")


def formula(table: Table, text: str) -> int:
    """The exact view of one expression of a mapping file (names, numbers, + - * /, sqrt, pow), read by the same parser."""
    tree = c_parser.CParser().parse("double f(void) { return " + text + "; }")
    ret = tree.ext[0].body.block_items[0].expr
    names = set()

    class V(c_ast.NodeVisitor):
        def visit_ID(self, n):
            names.add(n.name)

    V().visit(ret)
    reader = object.__new__(CFile)
    reader.table, reader.inexact, reader.functions, reader.textbook = table, [], {}, True
    return exact_view(table, [reader._expr(ret, {n: cell(table.var(n)) for n in names if n not in MATH})[1]])[0]
