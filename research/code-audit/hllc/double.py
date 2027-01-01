"""The reading check again in double: the C with every float made double, our reading with every float made double, and the
comparison of the two (rule 5 and "Our reading at the witness", points 3 and 5, in PROPERTIES.md).

A term of the C that float loses, like the 1e-12f in 1.0f + 1e-12f, can be missing from our reading and no float test shows
it. In double most such terms show. This finds misreadings only. It says nothing about the float code, so no value from here
is ever a value of the audited C, and what double loses too (1.0f + 1e-20f) stays hidden.

The C. gcc preprocesses the wrapper of evaluate.py with the audited options, which brings the original in, and `convert`
changes single tokens of the result: the word float, the f of a floating constant, and the float functions that the reader
accepts. What comes from the headers of the system stays. A float function without a known double stops the conversion.

Our reading. `double_paths` transforms the table we have. It does not read the converted C: that would check another reading.
"""
import copy
import ctypes
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field, replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

import ieee  # noqa: E402
from branches import NotFinite, classify, make_inputs  # noqa: E402
from creader import MATH  # noqa: E402
from cvalues import SINGLE, nearest  # noqa: E402
from ieee import AGREES, BLOCKED, MISREAD, UNKNOWN, Answer  # noqa: E402

FUNCTIONS = {fn: fn[:-1] for fn in MATH if fn[-1] == "f"}
FUNCTIONS |= {"__builtin_" + a: "__builtin_" + b for a, b in
              {**FUNCTIONS, "inff": "inf", "nanf": "nan", "huge_valf": "huge_val"}.items()}  # INFINITY, NAN, HUGE_VALF
WORDS = {"float": "double", **FUNCTIONS}
TOKEN = re.compile(r"""(?P<string>(?:u8|[uUL])?"(?:\\.|[^"\\\n])*"|[uUL]?'(?:\\.|[^'\\\n])*')
                     | (?P<number>\.?[0-9](?:[eEpP][+-]|[\w.])*)
                     | (?P<name>[A-Za-z_$][\w$]*)
                     | (?P<other>[^\s\w])""", re.X)
NUMBER = re.compile(r"((?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?|0[xX][0-9a-fA-F]*\.?[0-9a-fA-F]*[pP][+-]?[0-9]+)(\w*)")
MARKER = re.compile(r'# [0-9]+ "((?:\\.|[^"\\])*)"((?: [0-9])*)$')
KEYWORDS = {"if", "sizeof", "typeof", "__typeof__", "__typeof"}


class Stopped(Exception):
    """The C has no known form in double. Every VERIFIED about the C and every witness is then UNKNOWN."""


# the C ---------------------------------------------------------------------------------------------------------------
def _sections(text):
    """[(is it from a system header?, a line)] of the output of gcc -E, None for the lines that are markers. gcc also marks
    what a macro of a system header leaves in our own file; that is our own code, so the file decides."""
    system, now, out = set(), False, []
    for line in text.split("\n"):
        if m := MARKER.match(line):
            # a header of the program can carry the mark too (#pragma GCC system_header), so the place decides as well
            if {"1", "3"} <= set(m[2].split()) and m[1].startswith("/usr/"):
                system.add(m[1])
            now = m[1] in system
        out.append((None if line.startswith("#") else now, line))
    return out


def _tokens(lines):
    return [(m.lastgroup, m[0]) for line in lines for m in TOKEN.finditer(line)]


def _float_names(lines):
    """The names that the system headers declare with a float in the declaration, and all other names in them."""
    with_float, others, now = set(), set(), []
    for kind, x in [*_tokens(lines), ("other", ";")]:
        if x == ";":
            (with_float if {"float", "_Float32"} & set(now) else others).update(now)
            now = []
        elif kind == "name":
            now.append(x)
    return with_float - others, with_float | others


def _constant(x):
    """A number without the f that makes it float. Integers, and long double, stay."""
    m = NUMBER.fullmatch(x)
    if not m:
        return x                                # 0x1F, or not a number of C, which the compiler refuses
    if not re.search(r"[.eEpP]", m[1]):
        return x
    if m[2] in ("f", "F"):
        return m[1]
    if m[2] not in ("", "l", "L"):
        raise Stopped(f"the constant {x} has a type without a known double")
    return x


def convert(text, defined=()):
    """The output of gcc -E with every float made double. Tokens are replaced in place; everything else stays, to the
    byte. defined: the functions that the program defines. Raises Stopped with the name of what has no known double."""
    sections = _sections(text)
    risky, declared = _float_names([x for system, x in sections if system])
    declared |= set(defined) | KEYWORDS
    before = None

    def token(m):
        nonlocal before
        last, before = before, m[0]
        if m.lastgroup == "number":
            return _constant(m[0])
        if m.lastgroup != "name" or last == "." or (last == ">" and m.string[:m.start()].rstrip().endswith("->")):
            return m[0]
        x = m[0]
        if x in WORDS:
            return WORDS[x]
        called = re.match(r"\s*\(", m.string[m.end():])
        if x in ("_Float32", "_Float32x", "_Float16", "__fp16") or x in risky and x not in defined \
                or called and x.endswith("f") and x not in declared and x != "__builtin_isinf":
            raise Stopped(f"{x} has no known double")
        return x

    new = "\n".join(TOKEN.sub(token, x) if system is False else x for system, x in sections)
    changes(text, new)
    return new


def changes(old, new):
    """What `convert` changed, as {(token before, token after): how often}. ValueError if that is anything but the changes
    it may make, in our own code: this reads both texts again and does not use what `convert` found."""
    a, b = _sections(old), _sections(new)
    if [s for s, _ in a] != [s for s, _ in b] or any(x != y for (s, x), (_, y) in zip(a, b) if s is not False):
        raise ValueError("the conversion changed a header of the system, a line marker or the number of lines")
    out = Counter()
    for (own, x), (_, y) in zip(a, b):
        if own is not False or x == y:
            continue
        one, two = _tokens([x]), _tokens([y])
        if len(one) != len(two) or TOKEN.sub("", x) != TOKEN.sub("", y):
            raise ValueError(f"the conversion changed more than tokens: {x!r} to {y!r}")
        for (kind, p), (other, q) in zip(one, two):
            if p != q:
                if kind != other or not (kind == "name" and WORDS.get(p) == q or kind == "number" and p[:-1] == q
                                         and p[-1] in "fF" and re.search("[.eEpP]", q)):
                    raise ValueError(f"the conversion changed {p!r} to {q!r}")
                out[p, q] += 1
    return out


def doubled(code, folder, audited):
    """The C behind `code` (from wiring.compiled, which keeps its wrapper) made double and compiled with the flags of the
    IEEE build: (the new library, the commands, the changes). audited: the audited flags, for the preprocessor. Its inputs
    are all double, so an input that is a float goes in unchanged. Raises Stopped. The original is only read."""
    f = code.cfile
    stem = os.path.splitext(os.path.basename(f.path))[0]
    wrapper = os.path.join(code.folder, stem + "_wrap.c")
    with open(wrapper) as x:
        text = x.read()
    home = next(k for k, x in enumerate(f.sources) if f'#include "{x}"' in text)
    if os.path.realpath(folder) == os.path.realpath(code.folder):
        raise ValueError("the double copy needs a folder of its own")
    os.makedirs(folder, exist_ok=True)
    commands, objects, total = [], [], Counter()

    def run(*command):
        commands.append(" ".join(command))
        r = subprocess.run(command, capture_output=True, text=True)
        if r.returncode:
            raise Stopped(f"gcc refuses the C in double: {r.stderr.strip()[:600]}")
        return r.stdout

    for name, source in [(stem, wrapper), *((f"other{k}", x) for k, x in enumerate(f.sources) if k != home)]:
        old = run("gcc", "-E", *audited, *f.include, *(f"-D{x}" for x in f.defines), source)
        new = convert(old, f.functions)
        total += changes(old, new)
        base = os.path.join(folder, name + "_double")
        with open(base + ".i", "w") as x:
            x.write(new)
        run("gcc", *ieee.ieee_flags(audited), "-fPIC", "-w", "-x", "cpp-output", "-c", base + ".i", "-o", base + ".o")
        objects.append(base + ".o")
    library = os.path.join(folder, stem + "_double.so")
    run("gcc", "-shared", "-Wl,-z,defs", *objects, "-o", library, "-lm")
    new = copy.copy(code)
    new.folder, new.lib, new.floats = folder, ctypes.CDLL(library), {fn: set() for fn in code.floats}
    return new, commands, total


# our reading ---------------------------------------------------------------------------------------------------------
def double_nodes(table, roots, done=None):
    """The same formulas with every float made double, added to the same table: the new roots. A node that has no float in it
    stays the same node. done: {node: its double}, extended in place."""
    done = {} if done is None else done
    for i in table.reach(roots):
        if i in done:
            continue
        op, *a = table.nodes[i]
        if op == "decimal" and a[1] == "float":
            x = nearest(a[0], "double")
            done[i] = table.num(a[0]) if x == a[0] else table.add("decimal", a[0], "double")
        elif op == "var":
            done[i] = table.var(a[0])
        elif op in ("num", "decimal"):
            done[i] = i
        elif op == "float":
            done[i] = done[a[0]]
        else:
            done[i] = table.add(SINGLE.get(op, op), *(done[j] for j in a))
    return [done[i] for i in roots]


def double_paths(table, paths):
    """The paths of a reading with every float made double: conditions, needs, outputs and the arguments of opaque calls."""
    known = table.__dict__.setdefault("_double_paths", {})  # by the list itself, which is kept, so its id stays its own
    if id(paths) not in known:
        known[id(paths)] = paths, _double_paths(table, paths)
    return known[id(paths)][1]


def _double_paths(table, paths):
    done = table.__dict__.setdefault("_doubles", {})        # nodes never change, so this holds for later calls too

    def view(i):
        if i is not None and i not in done:
            double_nodes(table, [i], done)
        return None if i is None else done[i]

    def call(c):
        return replace(c, result=view(c.result), arguments=[
            replace(a, value=view(a.value), before={n: view(i) for n, i in a.before.items()},
                    after={n: view(i) for n, i in a.after.items()}) for a in c.arguments])

    return [replace(p, conditions=[(replace(c, left=view(c.left), right=view(c.right)), taken) for c, taken in p.conditions],
                    needs=[(kind, view(n)) for kind, n in p.needs], out=[view(n) for n in p.out],
                    calls=[call(c) for c in p.calls], left={k: view(n) for k, n in p.left.items()}) for p in paths]


# the comparison ------------------------------------------------------------------------------------------------------
@dataclass
class Checked:
    """Rule 5 in double. status: "agrees", "blocked" (a mismatch, so a misreading) or "UNKNOWN" (no double copy, or not one
    input compared). not_checked: numbers from 1 of the paths that the float inputs hit in float, and no input in double."""
    status: str
    reason: str
    inputs: int = 0
    skipped: int = 0                            # our reading meets inf or NaN there
    in_float: list = field(default_factory=list)   # per path, on the given inputs
    in_double: list = field(default_factory=list)  # per path, on all inputs
    mismatches: list = field(default_factory=list)
    stop: str = None                            # what stopped the check after a mismatch; the counts are of the inputs before it
    kind: str = None                            # of a "blocked" one, as in ieee.py

    @property
    def not_checked(self):
        return [k + 1 for k, (a, b) in enumerate(zip(self.in_float, self.in_double)) if a and not b]


def inputs_of(table, paths, code, fn, envs, signs):
    """The inputs to draw: all but the outputs. An array is a slot that may be unset, whether it goes in or comes out, so one of
    those is an input if our reading uses it, if it has a sign, or if a given input has a number there."""
    roots = [i for p in paths for i in (*p.out, *(n for _, n in p.needs), *(n for c, _ in p.conditions for n in (c.left, c.right)))
             if i is not None]
    used = table.variables(roots) | set(signs) | {n for e in envs for n, x in e.items() if x == x}
    return [n for n in code.slots[fn][0] if n not in code.may_be_unset or n in used]


def check_reading(table, paths, code, fn, envs, signs, samples=1500):
    """The bit-for-bit test of our reading in double: on `envs`, the inputs of the float test, and on inputs drawn for the
    double reading, so that its own ties are hit. paths: of the float reading. code: from `doubled`, or the Stopped it raised.
    signs: as in branches.make_inputs. A Checked. An exception goes to the caller, unless a mismatch was found before it: that
    one blocks, and the exception is named."""
    if isinstance(code, Stopped):
        return Checked(UNKNOWN, f"not checked in double: {code}")
    mine = double_paths(table, paths)
    in_float, in_double, bad, skipped = [0] * len(paths), [0] * len(paths), [], 0
    for env in envs:
        try:
            for k in classify(table, paths, env)[0]:
                in_float[k] += 1
        except NotFinite:
            pass
    names = inputs_of(table, mine, code, fn, envs, signs)
    everything = [*envs, *make_inputs(table, mine, names, signs, samples)]
    for done, env in enumerate(everything):
        try:
            try:
                hit, memo = classify(table, mine, env)
            except NotFinite:
                skipped += 1
                continue
            if len(hit) != 1:
                bad.append(f"{len(hit)} paths have all conditions true in double at {env}")
                continue
            ours, theirs = [memo[i] for i in mine[hit[0]].out], code.call(fn, env)
            if not ieee.same(ours, theirs):
                bad.append(f"path {hit[0] + 1}: our reading in double {ours}, the C in double {theirs}, at {env}")
            in_double[hit[0]] += 1
        except Exception as e:  # noqa: BLE001
            if not bad:
                raise
            stop = f"{type(e).__name__}: {e}"[:300]
            return Checked(BLOCKED, f"our reading is not the C: they differ in double; then the check stopped: {stop}", done, skipped,
                           in_float, in_double, bad, stop, MISREAD)
    status, reason = (BLOCKED, "our reading is not the C: they differ in double") if bad else \
        (AGREES, "the same bits in double") if any(in_double) else (UNKNOWN, "no input was compared in double")
    return Checked(status, reason, len(everything), skipped, in_float, in_double, bad, kind=MISREAD if bad else None)


def check_state(table, paths, code, fn, env):
    """Point 3 at one state: our reading against the C, both in double. An Answer, "agrees" or UNKNOWN, never "blocked".
    paths and code as in `check_reading`. The two may take another path than in float.
    For a stored value (point 5) give paths with the stored value as output, `replace(p, out=[node])`, and the double copy of
    the code that puts it out: the estimator alone, or the copy with added lines. Only the outputs of the paths are
    compared, as in float: what the function writes besides comes after them in `code.call`."""
    if isinstance(code, Stopped):
        return Answer(UNKNOWN, f"not checked in double: {code}")
    reading, theirs = ieee.carry(table, double_paths(table, paths), env), code.call(fn, env)[:len(paths[0].out)]
    out = {"double": list(theirs)}
    if stop := ieee.cannot(reading):
        return Answer(UNKNOWN, f"in double {stop}", reading.outputs, out)
    if not ieee.same(reading.outputs, theirs):
        return Answer(UNKNOWN, "our reading and the C differ in double", reading.outputs, out)
    return Answer(AGREES, "our reading and the C give the same in double", reading.outputs, out)
