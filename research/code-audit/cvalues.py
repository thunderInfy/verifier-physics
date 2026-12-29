"""What the reader (creader.py) works with: formula nodes, parameters, storage, paths and recorded calls."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from fractions import Fraction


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
    fields: tuple  # (field name, "double" | Struct | int = size of an array of doubles | None = not known to the reader)


@dataclass
class Param:
    name: str
    struct: Struct | None  # None for a number or an array of doubles
    const: bool  # only read by the function; true for a number passed by value
    array: bool = False  # an array of doubles, or a pointer to one double
    size: int | None = None  # declared size of an array
    integer: bool = False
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
    result: int | None = None  # fresh symbol for the returned double, if it is used


@dataclass
class Path:
    conditions: list  # (Comparison, taken: bool), in the order C evaluates them
    needs: list  # ("nonzero" | "nonneg", node): denominators and radicands evaluated on this path
    lines: list  # (file, line, column) of every plain statement executed on this path, with repetitions
    out: list  # output nodes
    out_names: tuple = ()
    calls: list = field(default_factory=list)  # Call, in order
    known: list = field(default_factory=list)  # (file, line, column, outcome) of conditions decided by a known integer

    def name(self) -> str:
        return describe(self.conditions)


def place(line: int, file: str = "") -> str:
    return f"{os.path.basename(file)} line {line}" if file else f"line {line}"


def describe(conditions) -> str:
    return ", ".join(f"{place(c.line, c.file)}: {c.text} is {str(t).lower()}" for c, t in conditions) or "the only path"


def _known(s: Struct, name: str, kind):
    if kind is None:
        raise Refused(f"struct {s.name}: member {name} is not a double, an array of doubles or a struct of doubles")


def leaves(s: Struct, prefix: str = "") -> list[str]:
    out = []
    for name, kind in s.fields:
        _known(s, name, kind)
        if isinstance(kind, int):
            out += [f"{prefix}{name}[{i}]" for i in range(kind)]
        else:
            out += [prefix + name] if kind == "double" else leaves(kind, prefix + name + ".")
    return out


class Store(dict):
    """Values by member name (struct) or by index (array, or 0 for a single number).

    root: the parameter it belongs to, None for a local. kind: "double" or "int" for a local number, else None."""

    def __init__(self, struct: Struct | None, root: str | None, kind: str | None = None, const: bool = False):
        self.struct, self.root, self.kind, self.const = struct, root, kind, const
        self.read, self.written = set(), set()  # for arrays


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
        if kind == "double":
            out[name] = None if inner is None else table.var(inner)
        elif isinstance(kind, int):
            out[name] = Store(None, root)
            for i in range(kind):
                out[name][i] = None if inner is None else table.var(f"{inner}[{i}]")
        else:
            out[name] = fresh(kind, root, table, inner)
    return out


def flat(store: dict) -> list:
    out = []
    for v in store.values():
        out += flat(v) if isinstance(v, dict) else [v]
    return out


class Ref:
    """A pointer to a whole struct, an array or a local number. sizes: the declared sizes along the calls."""

    def __init__(self, store: Store, const: bool, sizes=()):
        self.store, self.const, self.sizes = store, const, sizes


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
