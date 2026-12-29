"""The IEEE exception flags of one call of the compiled C, and the constants of the C that become 0 or inf when compiled
("Our reading at the witness", point 4, in rule 6 of PROPERTIES.md; H13).

Our reading can divide by an exact zero where the C does not: the C has x/(d + 2e-38f) and we read x/d. At d = 0, x = 10
both give inf, though the C divided by a number and overflowed. So the C itself must show the undefined operation.

`flagged` compiles the wrapper of evaluate.py again in two source files. `<name>_parts.c` includes the original and is
compiled with the flags of the build; it has one function that converts the inputs into variables of their own types, one
that only makes the call, and one that copies the outputs. `<name>_driver.c` calls the first, clears the flags, calls the
second, stores the flags, and calls the third. So neither ctypes nor a conversion of ours can leave a flag. The compiler
sees the two files apart and cannot move the call across the clearing or the reading.

What the flags do not say is WHICH operation raised them. They are a condition beside our reading, not instead of it.
Nothing here gives a verdict on the C.
"""
import copy
import ctypes
import math
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

from pycparser import c_ast  # noqa: E402

import ieee  # noqa: E402
from cvalues import Irrational, exact, nearest  # noqa: E402
from ieee import UNKNOWN, Answer  # noqa: E402

COUNTS = "counts"
FLAGS = ("DIVBYZERO", "INVALID", "OVERFLOW", "UNDERFLOW", "INEXACT")


# the driver ----------------------------------------------------------------------------------------------------------
def _parts(text, fn):
    """The wrapper of evaluate.py for `fn`, as (parts.c, driver.c). Raises ValueError if the wrapper has a line of another
    kind than the ones evaluate.py writes today."""
    lines = text.split("\n")
    heads = {f"void audit_{fn}(const double *audit_in, double *audit_out) {{": False,
             f"int audit_{fn}(const double *audit_in) {{": True}
    at = [k for k, x in enumerate(lines) if x in heads]
    if len(at) != 1 or len(lines) < 3 or not lines[1].startswith('#include "'):
        raise ValueError(f"the wrapper has {len(at)} functions for {fn}, or does not start with the original file")
    test, end = heads[lines[at[0]]], lines.index("}", at[0])
    variables, load, run, store = [], [], [], []
    for x in lines[at[0] + 1:end]:
        if re.fullmatch(r"  \w[\w ]* audit_\d+(\[\d+\])?;", x):
            variables.append(x.strip())
        elif x.startswith(("  _Static_assert(", "  { ")) and not run:
            load.append(x)
        elif re.fullmatch(r"  audit_out\[\d+\] = .*;", x) and run:
            store.append(x)
        elif re.fullmatch(rf"  return {re.escape(fn)}\(.*\) \? 1 : 0;" if test else rf"  {re.escape(fn)}\(.*\);", x) and not run:
            run.append(x.replace("  return ", "  audit_result = ", 1) if test else x)
        else:
            raise ValueError(f"the wrapper of {fn} has a line this module does not know: {x}")
    if len(run) != 1:
        raise ValueError(f"the wrapper of {fn} does not call it once")
    parts = [*lines[:3], *variables, "int audit_result;", "void audit_load(const double *audit_in) {", *load, "}",
             "void audit_run(void) {", *run, "}", "void audit_store(double *audit_out) {", *store, "}"]
    driver = ["#include <fenv.h>", "extern int audit_result;", "void audit_load(const double *);", "void audit_run(void);",
              "void audit_store(double *);", "int audit_flags = -1;",
              f"const int audit_kinds[{len(FLAGS)}] = {{{', '.join('FE_' + x for x in FLAGS)}}};",
              f"int audit_{fn}(const double *in, double *out) {{", "  audit_load(in);", "  feclearexcept(FE_ALL_EXCEPT);",
              "  audit_run();", "  audit_flags = fetestexcept(FE_ALL_EXCEPT);", "  audit_store(out);",
              "  return audit_result;", "}"]
    return "\n".join(parts) + "\n", "\n".join(driver) + "\n"


def flagged(code, fn, folder, flags):
    """`code` (from wiring.compiled, which keeps the wrapper in its folder) compiled again with these flags and the
    driver, for `fn` alone: (the new library, the commands). Its `call` works as before; `call` below also gives the
    flags."""
    if any(x.startswith(("-flto", "-fwhole-program")) for x in flags):
        raise ValueError("with -flto or -fwhole-program the compiler can move the call past the reading of the flags")
    f = code.cfile
    stem = os.path.splitext(os.path.basename(f.path))[0]
    with open(os.path.join(code.folder, stem + "_wrap.c")) as x:
        text = x.read()
    home = next(k for k, x in enumerate(f.sources) if f'#include "{x}"' in text)
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, stem)
    for end, what in zip(("_parts.c", "_driver.c"), _parts(text, fn)):
        with open(base + end, "w") as x:
            x.write(what)
    options = ["gcc", *flags, *f.include, *(f"-D{x}" for x in f.defines), "-fPIC", "-w"]
    todo = [(base + "_parts.c", base + "_parts.o")]
    todo += [(x, os.path.join(folder, f"other{k}.o")) for k, x in enumerate(f.sources) if k != home]
    commands = [[*options, "-c", x, "-o", o] for x, o in todo]
    commands.append(["gcc", "-O0", "-frounding-math", "-fPIC", "-c", base + "_driver.c", "-o", base + "_driver.o"])
    # linked without the flags of the build: -ffast-math at the link adds code that sets the processor to flush to zero
    commands.append(["gcc", "-shared", base + "_driver.o", *(o for _, o in todo), "-o", base + "_flags.so", "-lm"])
    for c in commands:
        subprocess.run(c, check=True, capture_output=True, text=True)
    new = copy.copy(code)
    new.folder, new.lib, new.slots = folder, ctypes.CDLL(base + "_flags.so"), {fn: code.slots[fn]}
    return new, [" ".join(c) for c in commands]


def call(code, fn, env):
    """(outputs, names of the flags raised) of one call of a library made by `flagged`. The outputs of a test function
    (evaluate.py's `checks`) are [0.0] or [1.0]."""
    names, out_names = code.slots[fn]
    if out_names:
        out = code.call(fn, env)
    else:
        out = [float(getattr(code.lib, "audit_" + fn)(code._in(fn, env), None))]
    raised = ctypes.c_int.in_dll(code.lib, "audit_flags").value
    kinds = (ctypes.c_int * len(FLAGS)).in_dll(code.lib, "audit_kinds")
    return out, {x for x, bit in zip(FLAGS, kinds) if raised & bit}


def undefined(raised, constants=(), outputs=None):
    """Point 4 for one "undefined" witness: an Answer, "counts" or UNKNOWN.
    raised: {build: flags}, with the audited and the IEEE build. constants: those on the path that become 0 or inf (`on_path`,
    `folded`). outputs: {build: outputs}, only for the note.
    It does not look at our reading: the caller must have found the exact zero divisor, root or power on its path."""
    shown = "; ".join(f"{build}: {' '.join(x for x in FLAGS if x in on) or 'none'}" for build, on in raised.items())

    def answer(status, reason):
        out = outputs or {}
        clipped = any(ieee.finite(x) for x in out.values())
        return Answer(status, f"{reason} (flags: {shown})", None, out, "the output is finite, so that the C uses the undefined "
                      "operation rests on our reading of it" if clipped and status == COUNTS else "")

    if len(raised) < 2:
        raise ValueError("the flags of both builds are needed")
    if constants:
        return answer(UNKNOWN, "on the path a constant that is not zero becomes 0 or inf when compiled: "
                      + ", ".join(map(str, constants)))
    if none := [b for b, on in raised.items() if not on & {"DIVBYZERO", "INVALID"}]:
        return answer(UNKNOWN, f"the C shows no undefined operation in the build {' and '.join(none)}")
    if other := [b for b, on in raised.items() if on & {"OVERFLOW", "UNDERFLOW"}]:
        return answer(UNKNOWN, f"the C also overflows or underflows in the build {' and '.join(other)}")
    return answer(COUNTS, "the C itself does an undefined operation in both builds")


# constants that leave no trace ---------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Lost:
    """A constant that is not zero in the C and is 0 or inf once compiled. inside: the function it is in, None for a
    global. statement: (file, line, column) of the plain statement it is in, as in Path.lines; None if it is in a
    condition, a return, a loop or a global, which a path does not record."""
    text: str
    file: str
    line: int
    inside: str | None
    becomes: float
    statement: tuple | None = None

    def __str__(self):
        return f"{self.text} at {self.file + ':' if self.file else ''}{self.line} is {self.becomes!r}"


def _exact(text):
    """The number a C floating constant writes, as a Fraction."""
    text = text.rstrip("fFlL")                    # in hexadecimal too, where the exponent after the p is decimal
    if text[:2].lower() == "0x":
        digits, power = re.split("[pP]", text[2:])
        whole, _, part = digits.partition(".")
        return Fraction(int((whole + part) or "0", 16)) * Fraction(2) ** (int(power) - 4 * len(part))
    return Fraction(text)


def _rounded(q, kind):
    try:
        return nearest(q, kind)
    except OverflowError:
        return math.copysign(math.inf, q)


def _gone(q, kind):
    x = _rounded(q, kind)
    return q != 0 and (x == 0 or math.isinf(x))


STATEMENTS = (c_ast.Decl, c_ast.Assignment, c_ast.FuncCall)


class _Constants(c_ast.NodeVisitor):
    def __init__(self, inside):
        self.inside, self.statement, self.found = inside, None, []

    def add(self, n, value):
        c = n.coord
        self.found.append(Lost(n.value, c.file or "", c.line, self.inside, value, self.statement))

    def visit_Constant(self, n):
        if n.type in ("float", "double", "long double"):
            kind, q = "float" if n.type == "float" else "double", _exact(n.value)
            if _gone(q, kind):
                self.add(n, _rounded(q, kind))

    def narrowed(self, n):
        """A constant of type double that is converted to float without any arithmetic before it."""
        while isinstance(n, (c_ast.NamedInitializer, c_ast.CompoundLiteral)) or isinstance(n, c_ast.UnaryOp) and n.op in "+-":
            n = n.init if isinstance(n, c_ast.CompoundLiteral) else n.expr
        if isinstance(n, c_ast.TernaryOp):
            self.narrowed(n.iftrue)
            self.narrowed(n.iffalse)
        elif isinstance(n, (c_ast.InitList, c_ast.ExprList)):
            for x in n.exprs:
                self.narrowed(x)
        elif isinstance(n, c_ast.Constant) and n.type in ("double", "long double"):
            q = _exact(n.value)
            if _gone(q, "float") and not _gone(q, "double"):
                self.add(n, _rounded(q, "float"))

    def visit(self, n):
        """Where a value is converted to a type that is not written there, it is taken for float: rather one too many."""
        if isinstance(n, c_ast.Decl) and n.init is not None and not _double(n.type):
            self.narrowed(n.init)
        elif isinstance(n, c_ast.Cast) and not _double(n.to_type):
            self.narrowed(n.expr)
        elif isinstance(n, c_ast.Assignment):
            self.narrowed(n.rvalue)
        elif isinstance(n, c_ast.Return) and n.expr is not None:
            self.narrowed(n.expr)
        elif isinstance(n, c_ast.FuncCall) and n.args is not None:
            self.narrowed(n.args)
        super().visit(n)

    def block(self, n):
        """The statements of a function, each with its place if a path records it."""
        if isinstance(n, c_ast.Compound):
            for x in n.block_items or ():
                self.block(x)
        elif isinstance(n, c_ast.If):
            self.visit(n.cond)
            self.block(n.iftrue)
            if n.iffalse is not None:
                self.block(n.iffalse)
        else:
            if isinstance(n, STATEMENTS):
                self.statement = (n.coord.file, n.coord.line, n.coord.column)
            self.visit(n)
            self.statement = None


def _double(n):
    """Is this type written as double? A typedef or anything else is not."""
    while not isinstance(n, c_ast.IdentifierType):
        n = getattr(n, "type", None)
        if n is None or isinstance(n, str):
            return False
    return n.names[-1] == "double"


def lost_constants(cfile):
    """Every constant in the functions and globals of the files (a creader.CFile) that is not zero and that is 0 or inf once
    compiled: a list of Lost. A constant of type double is also in it where it may be converted to float at once
    (`float x = 1e-60;`); in `x + 1e-60` it is not lost."""
    found = []
    for name, f in cfile.functions.items():
        v = _Constants(name)
        v.block(f.body)
        found += v.found
    for name, g in cfile.globals.items():
        if g is not None:
            v = _Constants(None)
            v.visit(g)
            found += v.found
    return list(dict.fromkeys(found))


def _reached(cfile, fn):
    """The functions that `fn` can call, itself too, and every name they use."""
    todo, seen, names = [fn], set(), set()

    class V(c_ast.NodeVisitor):
        def visit_ID(self, n):
            names.add(n.name)

    while todo:
        f = todo.pop()
        if f in cfile.functions and f not in seen:
            seen.add(f)
            V().visit(cfile.functions[f])
            todo += names - seen
    return seen, names


def on_path(cfile, fn, path, lost=None):
    """Those of `lost` (default: all of `lost_constants`) that can be on this path of `fn`. One in a plain statement is on
    it if the path has the statement. A path does not record conditions, returns and globals: one that is there, in a
    function that `fn` can call, always counts as on the path, which can only make a witness UNKNOWN."""
    functions, names = _reached(cfile, fn)
    where = {(file or "", line, column) for file, line, column in path.lines}
    out = []
    for c in lost_constants(cfile) if lost is None else lost:
        if c.inside is None:
            if any(c in _in_global(g) for n, g in cfile.globals.items() if n in names and g is not None):
                out.append(c)
        elif c.inside in functions:
            s = c.statement
            if s is None or (s[0] or "", *s[1:]) in where:
                out.append(c)
    return out


def _in_global(g):
    v = _Constants(None)
    v.visit(g)
    return v.found


def folded(table, path):
    """The parts of our reading on this path that have no variable in them, are not zero, and are 0 or inf when rounded
    step by step, like 1e-30f*1e-30f: a list of texts. The compiler computes these too, and leaves no flag."""
    roots = [n for c, _ in path.conditions for n in (c.left, c.right)] + [n for _, n in path.needs] + path.out
    out, plain = [], set()
    for i in table.reach(roots):
        op, *a = table.nodes[i]
        if op == "var" or op not in ("num", "decimal") and not plain.issuperset(a):
            continue
        plain.add(i)
        try:
            true, = exact(table, [i], {})
            x, = ieee.values(table, [i], {}, {})
        except (Irrational, ArithmeticError, ieee._Choose, ieee._NoRule):
            continue
        if true != 0 and (x == 0 or not math.isfinite(x)):
            out.append(f"a constant part of our reading ({op}, about {_rounded(true, 'double')!r}) is {x!r}")
    return out
