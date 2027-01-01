"""What the reader (creader.py) works with: formula nodes and their values, parameters, storage, paths, recorded calls."""
from __future__ import annotations

import ctypes
import math
import os
import re
import struct
from dataclasses import dataclass, field, replace
from decimal import Decimal, localcontext
from fractions import Fraction


class Refused(Exception):
    """The reader met something it does not know."""


KINKS = ("fabs", "fmin", "fmax")
LEAVES = ("num", "var", "decimal")
SINGLE = {op + "f": op for op in ("+", "-", "*", "/", "neg", "sqrt", "pow", *KINKS)}  # done in float: done in double
MAX_POWER = 64  # whole-number exponents up to here become products in the exact view


class Table:
    """Hash-consed expression nodes. A node is (op, *args); args are node numbers, except in the leaves.

    One table holds both views of a reading. The op says in which type C computes: "+" in double, "+f" in float.
    ("float", x) is the conversion of x to float; the way back is exact and has no node. Leaves: ("num", value), exact in
    its type; ("decimal", value, type), a literal its type cannot hold (the exact view takes the number in `meant` for it, if
    there is one); ("var", name), and ("var", name, "float").
    ("pow", x, e) keeps the constant expression e as a node. `doubles` is the rounded view, `exact` and `exact_view` are
    the exact one."""

    def __init__(self):
        self.nodes: list[tuple] = []
        self.index: dict[tuple, int] = {}
        self.plain: dict[int, int] = {}  # node: the same in the exact view
        self.steps: dict[int, tuple] = {}  # node: what `rounded` does for it, see `step`
        self.plans: dict[tuple, list] = {}  # roots: the steps of every node they depend on
        self.meant: dict[tuple, Fraction] = {}  # (value, type) of a "decimal": the number that the exact view takes for it

    def add(self, *node) -> int:
        if node not in self.index:
            self.index[node] = len(self.nodes)
            self.nodes.append(node)
        return self.index[node]

    def num(self, value) -> int:
        return self.add("num", Fraction(value))

    def var(self, name: str, kind: str = "double") -> int:
        return self.add("var", name, "float") if kind == "float" else self.add("var", name)

    def reach(self, roots) -> list[int]:
        """Every node the roots depend on, arguments first."""
        seen, todo = set(), list(roots)
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                if self.nodes[i][0] not in LEAVES:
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
            elif node[0] in LEAVES:
                new[i] = i
            else:
                new[i] = self.add(node[0], *(new[j] for j in node[1:]))
        return [new[r] for r in roots]


def has_float(table: Table, roots) -> bool:
    """Is anything computed, read or stored in float on the way to roots."""
    return any(table.nodes[i][0] in SINGLE or "float" in (table.nodes[i][0], table.nodes[i][-1]) for i in table.reach(roots))


# values of nodes -----------------------------------------------------------------------------------------------------
class Irrational(Exception):
    pass


def root(q: Fraction, k: int = 2) -> Fraction:
    """The k-th root, if it is rational."""
    if q < 0:
        raise Irrational("square root of a negative number")

    def whole(n):
        low, high = 0, 1 << n.bit_length() // k + 1
        while high - low > 1:
            mid = (low + high) // 2
            low, high = (mid, high) if mid**k <= n else (low, mid)
        return low

    a, b = (math.isqrt(n) if k == 2 else whole(n) for n in (q.numerator, q.denominator))
    if a**k != q.numerator or b**k != q.denominator:
        raise Irrational(f"sqrt({q})" if k == 2 else f"root {k} of {q}")
    return Fraction(a, b)


def _power(x: Fraction, e: Fraction) -> Fraction:
    if e.denominator > 1 and x <= 0:
        raise Irrational(f"{x} to the power {e}")
    return root(x, e.denominator) ** e.numerator if e.denominator > 1 else x**e.numerator


LIBM = ctypes.CDLL("libm.so.6")
LIBM.pow.restype, LIBM.pow.argtypes = ctypes.c_double, [ctypes.c_double] * 2
LIBM.powf.restype, LIBM.powf.argtypes = ctypes.c_float, [ctypes.c_float] * 2


def narrow(x: float) -> float:
    """x converted to float, as C does it."""
    return ctypes.c_float(x).value


def nearest(q: Fraction, kind: str) -> float:
    """What the compiler makes of a decimal literal: q rounded once, straight to its type. OverflowError if too large."""
    x = float(q)
    if kind == "double":
        return x
    if x != q and struct.unpack("q", struct.pack("d", x))[0] % 2 == 0:  # of the two doubles around q take the odd one,
        x = math.nextafter(x, math.inf if q > x else -math.inf)  # so that x never falls on the middle of two floats
    if math.isinf(narrow(x)):
        raise OverflowError(q)
    return narrow(x)


def beside(x: float, up: bool, kind: str = "double") -> float:
    """The next number of the type."""
    if kind == "double":
        return math.nextafter(x, math.inf if up else -math.inf)
    if x == 0:
        return 2.0**-149 if up else -(2.0**-149)
    n = struct.unpack("i", struct.pack("f", x))[0]
    return struct.unpack("f", struct.pack("i", n + (1 if (x > 0) == up else -1)))[0]


def _run(table: Table, roots, env: dict, rounded: bool, sides=None, val=None) -> list:
    """val: values already known for this input, extended in place.

    A float operation is done in double and then rounded to float. For + - * / and sqrt of floats that gives the same
    bits as rounding once, because a double has more than twice the digits of a float and two to spare."""
    val = {} if val is None else val
    if sides is None and all(r in val for r in roots):  # the paths of a function share their comparisons
        return [val[r] for r in roots]
    for i in table.reach(roots):
        if i in val:
            continue
        op, *a = table.nodes[i]
        single, op = op in SINGLE, SINGLE.get(op, op)
        if op == "num":
            val[i] = float(a[0]) if rounded else a[0]
        elif op == "decimal":
            val[i] = nearest(*a) if rounded else table.meant.get(tuple(a), a[0])
        elif op == "var":
            val[i] = env[a[0]]
        else:
            x = [val[j] for j in a]
            if op == "float":
                y = narrow(x[0]) if rounded else x[0]
            elif op == "+":
                y = x[0] + x[1]
            elif op == "-":
                y = x[0] - x[1]
            elif op == "*":
                y = x[0] * x[1]
            elif op == "/":
                y = x[0] / x[1]
            elif op == "neg":
                y = -x[0]
            elif op == "sqrt":
                y = math.sqrt(x[0]) if rounded else root(x[0])
            elif op == "pow":
                y = (LIBM.powf if single else LIBM.pow)(*x) if rounded else _power(*map(Fraction, x))
            elif op in KINKS:
                z = 0 if op == "fabs" else x[1]
                if sides is not None:
                    sides.setdefault(i, [0, 0, 0])[0 if x[0] < z else 1 if x[0] > z else 2] += 1
                y = abs(x[0]) if op == "fabs" else min(x) if op == "fmin" else max(x)
            else:
                raise ValueError(op)
            val[i] = narrow(y) if single and rounded else y
    return [val[r] for r in roots]


def step(table: Table, i) -> tuple:
    """(node, op, first and last argument, is it done in float). The value of a constant stands in place of its first argument.
    One that its type cannot hold keeps its op: it has to fail when its turn comes, not here."""
    op, *a = table.nodes[i]
    single, op = op in SINGLE, SINGLE.get(op, op)
    if op in ("num", "decimal"):
        try:
            return i, "constant", float(a[0]) if op == "num" else nearest(*a), None, False
        except OverflowError:
            pass
    return i, op, a[0], a[-1], single


def plan(table: Table, roots) -> list[tuple]:
    """The step of every node the roots depend on, arguments first. Nodes are only ever added to a table and never changed, so
    this holds for good."""
    key = tuple(roots)
    if key not in table.plans:
        nodes = table.reach(key)
        for i in nodes:
            if i not in table.steps:
                table.steps[i] = step(table, i)
        table.plans[key] = [table.steps[i] for i in nodes]
    return table.plans[key]


def rounded(table: Table, roots, env: dict, val: dict) -> list:
    """`_run` for the rounded view, for code that asks for the same roots at many inputs: the same operations in the same
    order, so the same bits, the same new entries of val in the same order, and the same errors at the same place."""
    for i, op, a, b, single in plan(table, roots):
        if i in val:
            continue
        if op == "*":
            y = val[a] * val[b]
        elif op == "+":
            y = val[a] + val[b]
        elif op == "-":
            y = val[a] - val[b]
        elif op == "constant":
            y = a
        elif op == "var":
            y = env[a]
        elif op == "/":
            y = val[a] / val[b]
        elif op == "float":
            y = narrow(val[a])
        elif op == "sqrt":
            y = math.sqrt(val[a])
        elif op == "pow":
            y = (LIBM.powf if single else LIBM.pow)(val[a], val[b])
        elif op == "neg":
            y = -val[a]
        elif op == "fabs":
            y = abs(val[a])
        elif op == "fmin":
            y = min(val[a], val[b])
        elif op == "fmax":
            y = max(val[a], val[b])
        elif op in ("num", "decimal"):
            y = float(a) if op == "num" else nearest(a, b)
        else:
            raise ValueError(op)
        val[i] = narrow(y) if single else y
    return [val[r] for r in roots]


def doubles(table, roots, env, sides=None):
    """The rounded view: every operation in its C type. ZeroDivisionError or ValueError where C would give inf or NaN."""
    return _run(table, roots, env, True, sides)


def exact(table, roots, env):
    """The exact view, on rationals. Irrational if a root or a power is not rational."""
    return _run(table, roots, env, False)


def _around(x: Fraction, e: Fraction) -> tuple:
    """Fractions around x^e, equal if it is rational."""
    try:
        return (_power(x, e),) * 2
    except Irrational:
        if x <= 0:
            raise
    with localcontext(prec=80):  # ln and exp are correctly rounded, so the error is far below the 1e-60 added
        y = Decimal(e.numerator) / e.denominator * (Decimal(x.numerator) / x.denominator).ln()
        if abs(y) > 10**6:
            raise Irrational(f"{x} to the power {e}")
        z, wide = Fraction(y.exp()), Fraction(1, 10**60)
    return z * (1 - wide), z * (1 + wide)


def bounds(table, roots, env, val=None) -> list[tuple]:
    """The exact view as (low, high), fractions around each value and equal where it was found exactly. Here env holds
    rationals. ZeroDivisionError or Irrational if the value does not exist or a divisor was not separated from 0."""
    val = {} if val is None else val
    for i in table.reach(exact_view(table, roots)):
        if i in val:
            continue
        op, *a = table.nodes[i]
        if op in ("num", "var"):
            val[i] = (a[0] if op == "num" else env[a[0]],) * 2
            continue
        (a0, a1), (b0, b1) = val[a[0]], val[a[-1]]
        if op == "+":
            val[i] = a0 + b0, a1 + b1
        elif op == "-":
            val[i] = a0 - b1, a1 - b0
        elif op == "neg":
            val[i] = -a1, -a0
        elif op in "*/":
            if op == "/":
                if b0 < b1 and b0 <= 0 <= b1:
                    raise Irrational("a divisor that may be 0")
                b0, b1 = 1 / b1, 1 / b0
            ends = (a0 * b0,) if a0 == a1 and b0 == b1 else (a0 * b0, a0 * b1, a1 * b0, a1 * b1)
            val[i] = min(ends), max(ends)
        elif op == "sqrt":
            val[i] = tuple(Fraction(0) if x == 0 else _around(x, Fraction(1, 2))[k] for k, x in enumerate((a0, a1)))
        elif op == "pow":  # the exponent is positive in the exact view
            val[i] = _around(a0, b0)[0], _around(a1, b0)[1]
        elif op == "fabs":
            val[i] = (min(abs(a0), abs(a1)) if a0 * a1 > 0 or a0 == a1 else Fraction(0)), max(abs(a0), abs(a1))
        else:
            least = {"fmin": min, "fmax": max}[op]
            val[i] = least(a0, b0), least(a1, b1)
    return [val[r] for r in exact_view(table, roots)]


def exact_view(table: Table, roots) -> list[int]:
    """The same nodes without types and conversions: real arithmetic. A power keeps its exact exponent as a number; a
    whole exponent is a product, 1/2 is sqrt, and x^-e is 1 / x^e. Nodes of plain double code are their own exact view."""
    new = table.plain
    for i in table.reach(roots):
        if i in new:
            continue
        op, *a = table.nodes[i]
        op = SINGLE.get(op, op)
        if op == "num":
            new[i] = i
        elif op == "decimal":
            new[i] = table.num(table.meant.get(tuple(a), a[0]))
        elif op == "var":
            new[i] = table.var(a[0])
        elif op == "float":
            new[i] = new[a[0]]
        elif op == "pow":
            new[i] = _plain_power(table, new[a[0]], *exact(table, [a[1]], {}))
        else:
            new[i] = table.add(op, *(new[j] for j in a))
    return [new[r] for r in roots]


def _plain_power(table, x: int, e: Fraction) -> int:
    if e == Fraction(1, 2):
        return table.add("sqrt", x)
    if e < 0:
        return table.add("/", table.num(1), _plain_power(table, x, -e))
    if e.denominator > 1 or e > MAX_POWER:
        return table.add("pow", x, table.num(e))
    out = table.num(1) if e == 0 else x
    for _ in range(e.numerator - 1):
        out = table.add("*", out, x)
    return out


# types, storage and paths --------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Struct:
    name: str
    fields: tuple  # (field name, "double" | "float" | Struct | (type, size) of an array | None = not known to the reader)


@dataclass
class Param:
    name: str
    struct: Struct | None  # None for a number or an array
    const: bool  # only read by the function; true for a number passed by value
    array: bool = False  # an array, or a pointer to one number
    size: int | None = None  # declared size of an array
    integer: bool = False
    kind: str = "double"  # or "float", for a number or an array
    readonly: bool = False  # a number passed by value and declared const

    def element(self, i: int) -> str:
        return f"{self.name}[{i}]"


@dataclass(frozen=True)
class Comparison:
    """left op right, both table nodes, with the place and the text in the C file. file is "" for the main file."""
    op: str
    left: int
    right: int
    line: int
    column: int
    text: str
    file: str = ""


@dataclass
class Argument:
    """An argument of an opaque call. Names of members and elements are the ones the callee's own reading uses."""
    position: int  # from 1
    name: str  # of the parameter
    text: str  # in the C file
    value: int | None = None  # node of a number; for a pointer, see before and after
    before: dict = field(default_factory=dict)  # {input name: node, or None if it is not set}
    after: dict = field(default_factory=dict)  # {output name: fresh symbol}, for everything the callee can write


@dataclass
class Call:
    """A call that was not read. at: how many conditions of the path come before it."""
    function: str
    number: int  # among the calls of this function on the path, from 1
    arguments: list
    at: int
    line: int
    file: str = ""
    result: int | None = None  # fresh symbol for the returned number, if it is used


@dataclass
class Path:
    conditions: list  # (Comparison, taken: bool), in the order C evaluates them
    needs: list  # ("nonzero" | "nonneg" | "positive", node): denominators, radicands and bases of powers on this path
    lines: list  # (file, line, column) of every plain statement executed on this path, with repetitions
    out: list  # output nodes
    out_names: tuple = ()
    calls: list = field(default_factory=list)  # Call, in order
    known: list = field(default_factory=list)  # (file, line, column, text, outcome) of conditions decided by a known integer
    loose: set = field(default_factory=set)  # (file, line, column, text) of those of both kinds that may be compiled without a branch
    left: dict = field(default_factory=dict)  # {scratch_name: node} of what this path wrote through scratch parameters

    def name(self) -> str:
        return describe(self.conditions)


def exact_path(table: Table, p: Path) -> Path:
    """The same path with every formula in the exact view."""
    def view(node):
        return exact_view(table, [node])[0]

    return replace(p, conditions=[(replace(c, left=view(c.left), right=view(c.right)), t) for c, t in p.conditions],
                   needs=[(kind, view(n)) for kind, n in p.needs], out=[view(n) for n in p.out],
                   left={k: view(n) for k, n in p.left.items()})


def scratch_name(x: str) -> str:
    """The name of a number x ("u.rho", "work[0]") behind a scratch parameter. No input and no output has such a name."""
    return f"scratch {x}"


def place(line: int, file: str = "") -> str:
    return f"{os.path.basename(file)} line {line}" if file else f"line {line}"


def describe(conditions) -> str:
    return ", ".join(f"{place(c.line, c.file)}: {c.text} is {str(t).lower()}" for c, t in conditions) or "the only path"


def _known(s: Struct, name: str, kind):
    if kind is None:
        raise Refused(f"struct {s.name}: member {name} is not a double or float, an array of these or a struct of these")


def typed_leaves(s: Struct, prefix: str = "") -> list[tuple]:
    """(name, "double" or "float") of every number in the struct, in order."""
    out = []
    for name, kind in s.fields:
        _known(s, name, kind)
        if isinstance(kind, tuple):
            out += [(f"{prefix}{name}[{i}]", kind[0]) for i in range(kind[1])]
        else:
            out += typed_leaves(kind, prefix + name + ".") if isinstance(kind, Struct) else [(prefix + name, kind)]
    return out


def leaves(s: Struct, prefix: str = "") -> list[str]:
    return [name for name, _ in typed_leaves(s, prefix)]


class Store(dict):
    """Values by member name (struct) or by index (array, or 0 for a single number).

    root: the parameter it belongs to, None for a local. kind: "double", "float" or "int" for a local number, else None.
    element: the type of the numbers in it, unless it is a struct. unset: an array that is scratch: an element that is not
    in it has no value, where that of another parameter has the one from before the call."""

    def __init__(self, struct: Struct | None, root: str | None, kind: str | None = None, const: bool = False,
                 element: str = "double", unset: bool = False):
        self.struct, self.root, self.kind, self.const, self.element = struct, root, kind, const, kind or element
        self.read, self.written = set(), set()  # for arrays
        self.dead = False  # a variable of a block that has ended
        self.unset = unset

    def type_of(self, key):
        """What is stored under key: "double", "float", "int", a Struct, or (type, size) of an array."""
        return dict(self.struct.fields)[key] if self.struct else self.element


def cell(value: int | None, kind: str = "double", const: bool = False) -> Store:
    """A local number; None is not set."""
    out = Store(None, None, kind, const)
    out[0] = value
    return out


def fresh(s: Struct, root: str | None, table: Table, prefix: str | None = None) -> Store:
    """Storage for a struct: symbols if prefix is given, otherwise unset members."""
    out = Store(s, root)
    for name, kind in s.fields:
        _known(s, name, kind)
        inner = None if prefix is None else f"{prefix}.{name}"
        if isinstance(kind, Struct):
            out[name] = fresh(kind, root, table, inner)
        elif isinstance(kind, tuple):
            out[name] = Store(None, root, element=kind[0])
            for i in range(kind[1]):
                out[name][i] = None if inner is None else table.var(f"{inner}[{i}]", kind[0])
        else:
            out[name] = None if inner is None else table.var(inner, kind)
    return out


def flat(store: dict) -> list:
    out = []
    for v in store.values():
        out += flat(v) if isinstance(v, dict) else [v]
    return out


class Ref:
    """A pointer to a whole struct, an array or a local number. sizes: the declared sizes along the calls.

    at: None, or the index of the one element of the array in `store` that it points to. Then p[0] is store[at]."""

    def __init__(self, store: Store, const: bool, sizes=(), at: int | None = None):
        self.store, self.const, self.sizes, self.at = store, const, sizes, at

    @property
    def to(self):
        """What it points to: a Struct, or the type of a number."""
        return self.store.struct or self.store.element


class Pointer(Ref):
    """A local pointer variable: a name for what it points to, which is known on every path. Its store is None until it is set.

    readonly: it is declared as a pointer to const. fixed: it is itself const, so only its declaration sets it."""
    to = None  # the declared type, in place of the property of a Ref

    def __init__(self, to, readonly: bool, fixed: bool):
        super().__init__(None, readonly)
        self.to, self.readonly, self.fixed = to, readonly, fixed


def where(node) -> str:
    c = getattr(node, "coord", None)
    return place(c.line, c.file) if c else "unknown line"


def own_lines(text: str, stubs: str, files=None) -> dict:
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
