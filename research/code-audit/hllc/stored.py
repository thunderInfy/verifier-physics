"""A value that the C computes and does not return (a speed, S*, a star value), read from a copy of the source with ADDED LINES
ONLY: rule 6 of PROPERTIES.md, "our reading at the witness", point 5.

At equal states with u > a the flux is FL whatever SL is, so the output bits say nothing about SL. An estimator that can be
called alone needs no copy: its gate (`L["est gate"]` of hunts.py) compares its outputs, the speeds. This file is for the rest.

    G = Stored(m, F, raw, folder, original, ["left", "*sr"], table, paths)
    G.accept(envs)                    the inputs of rule 5: does the copy give the bits of the original on all of them?
    seen = G.see(env)                 as Gate.see; seen.C are the stored values of the audited build
    seen = G.see(env, given)          the same if `paths` reads another function, whose inputs are `given` there

Each added line stores one variable in a global, after the last statement that can change it. Three checks: every line of the
original is there, unchanged and in order (`only_added`); the parsed copy is the parsed original with these statements and no
others, at these places (`_same_tree`); its outputs and exception flags are those of the original, in both builds. The
output bits cannot show that the stored value is the original's where it is not used. That rests on the first two checks and on
the flags. A value that a path does not store is UNKNOWN, never derived from the output.
"""
import copy
import ctypes
import os
import re
import struct
import sys

from pycparser import c_ast, c_generator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

import double  # noqa: E402
import gate  # noqa: E402
import ieee  # noqa: E402
from cvalues import Refused, typed_leaves  # noqa: E402

EMPTY = 0x7FF8DEAD0000BEEF                          # a NaN that no operation gives: nothing was stored
ADDED = re.compile(r"\s*(double stored_\d+(, stored_\d+)*|stored_\d+ = \**\w+((->|\.)\w+|\[\w+\])*);")
TRIES = 5                                           # closing braces tried where the last statement of a block is the one


def text(node):
    return c_generator.CGenerator().visit(node)


def nodes(node):
    yield node
    for _, x in node.children():
        yield from nodes(x)


def only_added(old, new):
    """The lines that `new` has more than `old`. Refused unless every line of old is in new, unchanged and in order, and every
    other line declares or fills a global stored_<n>."""
    left, added = old.split("\n"), []
    for line in new.split("\n"):
        if left and line == left[0]:
            left.pop(0)
        elif ADDED.fullmatch(line):
            added.append(line)
        else:
            raise Refused(f"the copy has a line that is not the original's and does not only store: {line.strip()!r}")
    if left:
        raise Refused(f"the copy lost or changed a line of the original: {left[0].strip()!r}")
    return added


def _aliases(everything, base):
    """(the local pointers through which `base`, or what it points to, can be written: those connected with it by `q = ...` or by
    initial values, in any order; the pointers to const that can point there). Nothing is written through a pointer to const, and
    `_followed` refuses to copy it to another pointer."""
    pointers = [x for x in everything if isinstance(x, c_ast.Decl) and isinstance(x.type, c_ast.PtrDecl)]
    const = {x.name for x in pointers} - {x.name for x in pointers if "const" not in getattr(x.type.type, "quals", ())} - {base}
    links = [(x.name, x.init) for x in pointers if x.init is not None]
    links += [(x.lvalue.name, x.rvalue) for x in everything if isinstance(x, c_ast.Assignment) and isinstance(x.lvalue, c_ast.ID)
              and x.lvalue.name in {p.name for p in pointers}]

    def names(value):
        if isinstance(value, c_ast.TernaryOp):
            return names(value.iftrue) | names(value.iffalse)
        return {y.name for y in nodes(value) if isinstance(y, c_ast.ID)}
    links = [(q, names(value)) for q, value in links]
    found, before = {base}, None
    while found != before:
        before = set(found)
        for q, others in links:
            if q not in const and (q in found or others & found):
                found |= {q} | others - const
    readers, before = set(), None
    while readers != before:
        before = set(readers)
        readers |= {q for q, others in links if q in const and others & (found | readers)}
    names = {p.name for p in pointers}
    return (found if base in names else found & names) - {base}, readers      # what a local pointer points to has a name of its own


def _points(value, inside, base, pointers, path=""):
    """Does this value hold a pointer from which the variable can be reached? inside: the way from base to the variable, with [] for
    each pointer or array on it (s->w[0].x is [].w[].x). pointers: the other names that can point there. path: what is done to the
    value, in the same form. What a called function returns is not seen."""
    def at(node, path=path):
        return _points(node, inside, base, pointers, path)
    if isinstance(value, c_ast.ID):
        if value.name in pointers or value.name == base and inside.startswith("[]"):
            return not path or inside.removeprefix("[]").startswith(path.removeprefix("[]") + "[]")
        return value.name == base and inside.startswith(path + "[]")
    if isinstance(value, c_ast.StructRef):
        return at(value.name, ("[]." if value.type == "->" else ".") + value.field.name + path)
    if isinstance(value, c_ast.ArrayRef) or isinstance(value, c_ast.UnaryOp) and value.op == "*":
        return at(value.name if isinstance(value, c_ast.ArrayRef) else value.expr, "[]" + path)
    if isinstance(value, c_ast.UnaryOp) and value.op == "&":
        return at(value.expr, path.removeprefix("[]")) if path else _base(value.expr) in {base, *pointers}
    if isinstance(value, c_ast.BinaryOp) and value.op not in ("+", "-"):
        return False
    if isinstance(value, c_ast.ExprList):
        return at(value.exprs[-1])
    if isinstance(value, c_ast.InitList):
        return any(at(x, "") for x in value.exprs or ())
    if isinstance(value, c_ast.Assignment):
        return at(value.rvalue)
    parts = {c_ast.BinaryOp: ("left", "right"), c_ast.TernaryOp: ("iftrue", "iffalse"), c_ast.Cast: ("expr",),
             c_ast.NamedInitializer: ("expr",), c_ast.CompoundLiteral: ("init",)}
    return any(at(getattr(value, x)) for x in parts.get(type(value), ()))


def _followed(everything, name, base, params, aliases, readers):
    """Refused if a pointer that can reach the variable goes where `_aliases` does not follow it. A local pointer may take the value of
    a plain name, `&name`, or a choice between these; nothing else that has the base or an alias in it. No other place (a member, an
    element, a list, a global, a parameter) may take a pointer into the variable."""
    inside = re.sub(r"\[\w+\]", "[]", name.lstrip("*")[len(base):]).replace("->", "[].") + "[]"*(len(name) - len(name.lstrip("*")))
    local = {x.name: x for x in everything if isinstance(x, c_ast.Decl) and isinstance(x.type, c_ast.PtrDecl)}
    pointers = {*local, *(p.name for p in params if isinstance(p.type, (c_ast.PtrDecl, c_ast.ArrayDecl)))}
    linked = {base, *aliases, *readers}

    def plain(value):
        if isinstance(value, c_ast.TernaryOp):
            return plain(value.iftrue) and plain(value.iffalse)
        if isinstance(value, c_ast.UnaryOp) and value.op == "&" and isinstance(value.expr, c_ast.ID):
            return value.expr.name != base or not inside.startswith("[]")                      # not the address of an array
        if isinstance(value, c_ast.ID):
            return value.name not in readers
        return not any(isinstance(x, c_ast.ID) and x.name in linked for x in nodes(value))

    for q in aliases & {*local}:
        if getattr(local[q].type.type, "type", None) and getattr(local[q].type.type.type, "names", None) == ["void"]:
            raise Refused(f"{q} points to void, so what is written through it is not known")
    for x in everything:
        if isinstance(x, c_ast.UnaryOp) and x.op == "&" and isinstance(x.expr, c_ast.ID) and x.expr.name in pointers:
            raise Refused(f"the address of the pointer {x.expr.name} is taken, so it can point to {base} unseen")
        if isinstance(x, c_ast.Decl) and x.init is not None:
            target, value, follow = x.name, x.init, isinstance(x.type, c_ast.PtrDecl)
        elif isinstance(x, c_ast.Assignment) and x.op == "=":
            target, value, follow = text(x.lvalue), x.rvalue, isinstance(x.lvalue, c_ast.ID) and x.lvalue.name in local
        else:
            continue
        if target == base and inside.startswith("[]") and base in pointers - {*local}:
            raise Refused(f"the parameter {base} is set to another pointer")
        if not (target in readers or plain(value)) if follow else _points(value, inside, base, linked & pointers):
            raise Refused(f"{target} takes a pointer that is not followed and can reach {base}: {text(value)}")


def _member(node):
    """m of X->m..., X.m...; None if the place is not written so."""
    while isinstance(node, (c_ast.StructRef, c_ast.ArrayRef)):
        if isinstance(node, c_ast.StructRef) and isinstance(node.name, c_ast.ID):
            return node.field.name
        node = node.name
    return None


def _touches(item, name, base, aliases=frozenset()):
    """Can this statement change the variable, by its name or through one of the aliases? Anything but a plain read counts, so the
    store comes later, never too early."""
    plain, parts = name == base, re.findall(r"\w+|\[", name)
    member = parts[1] if re.match(r"\w+(->|\.)\w", name) else None
    field = re.match(r"\(*\**\w+\)*(?:\[\w+\])*(?:->|\.)(\w+)(.*)", name)      # the first member on the way: v of a[0].v[1]
    rows = re.match(r"\w+\[\w+\]\[", name)                                    # what an alias points to is an array itself

    def pointed(node):                                                        # *r or r[i], for an alias r
        return isinstance(node, c_ast.UnaryOp) and node.op == "*" and _named(node.expr, aliases) \
            or isinstance(node, c_ast.ArrayRef) and _named(node.name, aliases)

    def look(node):
        if isinstance(node, c_ast.Decl) and node.name == base:
            return True
        if isinstance(node, c_ast.Assignment) and _base(node.lvalue) in {base, *aliases}:
            if plain or text(node.lvalue) == name or None in (member, m := _member(node.lvalue)) or m == member:
                return True                                                   # s->in = w changes s->in.x, and s->v[i] may be s->v[0]
        if isinstance(node, c_ast.UnaryOp) and node.op in ("++", "--", "p++", "p--", "&") and _base(node.expr) in aliases:
            return True
        if isinstance(node, c_ast.StructRef) and (pointed(node.name) or _named(node.name, aliases)):
            index = isinstance(node.name, c_ast.ArrayRef) and look(node.name.subscript)
            return index or field is None or bool(field[2]) and node.field.name == field[1]       # an array may go to a function
        if pointed(node):
            return bool(rows) or isinstance(node, c_ast.ArrayRef) and look(node.subscript)       # a read, but for an array
        if isinstance(node, c_ast.ID) and node.name in aliases:
            return True
        if isinstance(node, c_ast.UnaryOp) and node.op in ("++", "--", "p++", "p--", "&") and _base(node.expr) == base:
            return True
        if not plain:
            if isinstance(node, (c_ast.UnaryOp, c_ast.StructRef, c_ast.ArrayRef)) and text(node) == name:
                return False                                                  # a read
            if isinstance(node, c_ast.StructRef) and "->" in name and text(node.name) == base and node.field.name != member:
                return False                                                  # another member
            if isinstance(node, c_ast.ArrayRef) and "->" in name and _base(node) == base and _member(node) == member:
                return look(node.subscript)                                   # a read of an element
            if isinstance(node, c_ast.ID) and node.name == base:
                return True                                                   # the pointer itself goes somewhere
        return any(look(x) for _, x in node.children())
    return look(item)


def _named(node, names):
    return isinstance(node, c_ast.ID) and node.name in names


def _base(node):
    while not isinstance(node, c_ast.ID):
        if isinstance(node, c_ast.UnaryOp):
            node = node.expr
        elif isinstance(node, (c_ast.StructRef, c_ast.ArrayRef)):
            node = node.name
        else:
            return None
    return node.name


def place(function, name):
    """(block, position after which the variable `name` is stored) in the parsed function. Refused if it is not one variable, or if
    a jump or a pointer could change it unseen."""
    base = re.sub(r"\W.*", "", name.lstrip("*("))
    everything = list(nodes(function.body))
    if any(isinstance(x, (c_ast.Goto, c_ast.Label)) for x in everything):
        raise Refused(f"{function.decl.name} has a goto")
    given = [p for p in (function.decl.type.args.params if function.decl.type.args else ()) if isinstance(p, c_ast.Decl)]
    params = [p.name for p in given]
    declared = [x for x in everything if isinstance(x, c_ast.Decl) and x.name == base]
    if len(declared) + params.count(base) != 1:
        raise Refused(f"{base} is declared {len(declared) + params.count(base)} times in {function.decl.name}")
    # the address may go to a function, or into a local pointer, whose writes are then followed (`_aliases`)
    handed = {id(x) for call in everything if isinstance(call, c_ast.FuncCall) and call.args for x in call.args.exprs}
    pointers = {x.name for x in everything if isinstance(x, c_ast.Decl) and isinstance(x.type, c_ast.PtrDecl)}
    for x in everything:
        value = x.init if isinstance(x, c_ast.Decl) and x.name in pointers else \
            x.rvalue if isinstance(x, c_ast.Assignment) and x.op == "=" and isinstance(x.lvalue, c_ast.ID) and x.lvalue.name in pointers else None
        todo = [value]
        while todo:
            y = todo.pop()
            if isinstance(y, c_ast.TernaryOp):
                todo += [y.iftrue, y.iffalse]
            elif isinstance(y, c_ast.UnaryOp) and isinstance(y.expr, c_ast.ID):
                handed.add(id(y))
    for x in everything:
        if isinstance(x, c_ast.UnaryOp) and x.op == "&" and _base(x.expr) == base and id(x) not in handed:
            raise Refused(f"the address of {base} is kept, so it can change unseen")
    blocks = [x for x in everything if isinstance(x, c_ast.Compound) and x.block_items]
    block = function.body if base in params else next((x for x in blocks if any(d is y for y in x.block_items for d in declared)), None)
    if block is None:
        raise Refused(f"{base} is not declared in a block of its own")
    aliases, readers = _aliases(everything, base)
    _followed(everything, name, base, given, aliases, readers)
    at = [k for k, x in enumerate(block.block_items) if _touches(x, name, base, aliases)]
    if not at:
        raise Refused(f"nothing sets {name} in {function.decl.name}")
    return block, at[-1]


def _insert(lines, spots):
    """The text of the copy. spots: [(line number from 1 before which it goes, statement)]."""
    out = []
    for k, line in enumerate(lines, 1):
        out += [s for at, s in spots if at == k]
        out.append(line)
    return "\n".join([f"double {', '.join(f'stored_{k}' for k in range(len(spots)))};", *out])


def _same_tree(old, new, function, spots):
    """Is the parsed copy the parsed original with the stores at their places, and nothing else?"""
    want = {n: text(x) for n, x in old.functions.items()}
    marked = copy.deepcopy(old.functions[function])
    where = [place(marked, name) for name in spots]                           # all before the first is put in
    for block, after in {(id(b), k): (b, k) for b, k in where}.values():
        block.block_items[after] = (block.block_items[after], [
            c_ast.Assignment("=", c_ast.ID(f"stored_{n}"), c_ast.ID(name))
            for n, (name, (b, k)) in enumerate(zip(spots, where)) if b is block and k == after])
    for block in {id(b): b for b, _ in where}.values():
        block.block_items = [y for x in block.block_items for y in ([x[0], *x[1]] if isinstance(x, tuple) else [x])]
    want[function] = text(marked)
    return want == {n: text(x) for n, x in new.functions.items()}


def with_stores(cfile, function, names, folder):
    """The program with the variables `names` (as the C writes them: left, *sl, s->sl) of `function` stored in stored_0,
    stored_1, ...: (a CFile, the added lines). The original is only read."""
    from creader import CFile
    home = next(k for k, x in enumerate(cfile.defined) if function in x)
    path, tree = cfile.sources[home], cfile.functions[function]
    if tree.coord.file and os.path.realpath(tree.coord.file) != os.path.realpath(path):
        raise Refused(f"{function} is in a header, so no line was added")
    with open(path) as f:
        old = f.read()
    if "stored_" in old or old.count("\r"):
        raise Refused("the source has the name stored_ or other line ends")
    lines, spots = old.split("\n"), []
    for k, name in enumerate(names):
        block, at = place(tree, name)
        if at + 1 < len(block.block_items):
            where = [block.block_items[at + 1].coord.line]
        else:
            last = max(x.coord.line for x in nodes(block.block_items[at]) if x.coord)
            where = [n for n in range(last + 1, len(lines) + 1) if lines[n - 1].lstrip().startswith("}")][:TRIES]
        spots.append([(n, f"stored_{k} = {name};") for n in where])
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, os.path.basename(path))
    if os.path.realpath(target) == os.path.realpath(path):
        raise ValueError("the copy needs a folder of its own")
    include = [os.path.dirname(path), *(x[2:] for x in cfile.include)]
    why = "no line was found for the stores"
    for k in range(max(map(len, spots), default=0)):
        with open(target, "w") as f:
            f.write(_insert(lines, [s[min(k, len(s) - 1)] for s in spots if s]))
        with open(target) as f:
            added = only_added(old, f.read())
        sources = [target if n == home else x for n, x in enumerate(cfile.sources)]
        try:
            new = CFile(sources[0], None, cfile.defines, sources[1:], include, cfile.cflags)
        except Exception as e:  # noqa: BLE001
            why = f"the copy is not read: {type(e).__name__}: {e}"[:300]
            continue
        new.scratch, new.known, new.directions = cfile.scratch, cfile.known, cfile.directions
        if len(added) == len(names) + 1 and _same_tree(cfile, new, function, names):
            return new, added
        why = "the parsed copy is not the original with the stores after the last change of each variable"
    raise Refused(why)


class _Values:
    """A library in double whose outputs are the stored values, for double.check_state."""

    def __init__(self, gate_, code):
        self.gate, self.code, self.slots = gate_, code, code.slots

    def call(self, fn, env):
        self.gate.clear(self.code)
        self.code.call(fn, env)
        return self.gate.read(self.code)


class Stored(gate.Gate):
    def __init__(self, m, F, raw, folder, original, stores, table, paths, inside=None):
        """F, raw: of the function that is called, as for a Gate. original: its Gate. stores: the variables, as the C writes them,
        of the function `inside` (F's own by default). paths: our reading, its outputs in the order of `stores`."""
        cfile, self.added = with_stores(m["cfile"], inside or F["function"], stores, os.path.join(folder, "copy"))
        super().__init__({**m, "cfile": cfile}, F, raw, folder, table, paths)
        self.original, self.order, self.names, self.inside = original, list(stores), list(stores), inside or F["function"]
        self.given = self.differ = None
        if not isinstance(self.double, double.Stopped):
            self.values = _Values(self, self.double)

    def _cells(self, code):
        return [ctypes.c_uint64.in_dll(code.lib, f"stored_{k}") for k in range(len(self.order))]

    def clear(self, code):
        for x in self._cells(code):
            x.value = EMPTY

    def read(self, code):
        return [struct.unpack("d", struct.pack("Q", x.value))[0] for x in self._cells(code)]

    def missing(self, code):
        return [n for n, x in zip(self.order, self._cells(code)) if x.value == EMPTY]

    def run(self, which, env):
        """(the stored values, the exception flags). self.differ: why the copy does not stand for the original here."""
        out, raised = self.original.run(which, env)
        self.clear(self.code[which])
        mine, on = super().run(which, env)
        if not ieee.same(mine, out) or set(on) != set(raised):
            self.differ = f"the copy that stores {', '.join(self.order)} does not give the outputs and flags of the original in the {which} build"
        elif none := self.missing(self.code[which]):
            self.differ = f"{', '.join(none)} is not stored on the path taken"
        return self.read(self.code[which]), on

    def compare(self, env, outputs):
        if self.differ:
            return None, ieee.Answer(ieee.UNKNOWN, self.differ, None, outputs)
        return super().compare(self.given or env, outputs)

    def further(self, seen):
        """In double too: the same copy, made double. The inputs of the called function and of our reading are the same state."""
        a = ieee.Answer(ieee.UNKNOWN, f"not checked in double: {self.double}") if isinstance(self.double, double.Stopped) else self._double(seen.env)
        if a.status != ieee.AGREES:
            seen.status = ieee.UNKNOWN
            seen.reason = a.reason if not a.outputs else \
                f"{a.reason} (stored values: ours {a.reading}, the C {a.outputs['double']}): a misreading that float does not show"

    def _double(self, env):
        whole = self.full(self.double, self.function, env)
        theirs = self.values.call(self.function, whole)
        if none := self.missing(self.double):                                 # EMPTY is a NaN: it must not pass as one of ours
            return ieee.Answer(ieee.UNKNOWN, f"{', '.join(none)} is not stored on the path that double takes")
        if not self.given:
            return double.check_state(self.table, self.paths, self.values, self.function, whole)

        class Known:
            slots = self.double.slots
            call = staticmethod(lambda fn, given: theirs)
        return double.check_state(self.table, self.paths, Known, self.function, self.given)

    def accept(self, envs):
        """The copy on the inputs of rule 5: does it give the bits and flags of the original, in both builds? If not, no state counts."""
        for env in envs:
            for which in self.code:
                self.differ = None
                self.run(which, env)
                if self.differ and "does not give" in self.differ:
                    self.refused = f"{self.differ}, at {env}"
                    return False
        self.differ = None
        return True

    refused = None

    def see(self, env, given=None):
        self.given, self.differ = given, self.refused
        try:
            return super().see(env)
        finally:
            self.given = self.differ = None
            for x in self.blocked:
                x["function"] = f"{self.inside}, stored values {', '.join(self.order)}"


def once(cfile, entry, function):
    """Is `function` called at one place only, in `entry` itself and outside a loop? Else a stored value could be of another call."""
    calls = [(n, x) for n, f in cfile.functions.items() for x in nodes(f.body) if isinstance(x, c_ast.FuncCall) and text(x.name) == function]
    loops = [x for x in nodes(cfile.functions[entry].body) if isinstance(x, (c_ast.For, c_ast.While, c_ast.DoWhile))]
    return len(calls) == 1 and calls[0][0] == entry and not any(calls[0][1] is y for loop in loops for y in nodes(loop))


def estimator(S, L, folder, envs):
    """The gate of an estimator that cannot be compiled alone: the entry function is called, and the copy stores what the
    estimator puts out. As `L["est gate"]`, with see(inputs of the entry function, inputs of the estimator)."""
    m, F, raw = S["map"], S["map"]["pieces"]["estimator"], S["raw"]["estimator"]
    if not once(m["cfile"], m["entry"]["function"], F["function"]):
        raise Refused(f"{F['function']} is not called at exactly one place of {m['entry']['function']}")
    names = [f"*{n[:-3]}" if n.endswith("[0]") else n.replace(".", "->", 1) for n in raw["paths"][0].out_names]
    G = Stored(m, m["entry"], S["raw"]["entry"], folder, L["gate"], names, S["table"], raw["paths"], inside=F["function"])
    if not G.accept(envs):
        raise Refused(G.refused)
    return G


def float_inputs(cfile, function):
    """The inputs of a function that are floats, by name."""
    out = set()
    for p in cfile.params(function):
        if p.struct:
            out |= {f"{p.name}.{x}" for x, kind in typed_leaves(p.struct) if kind == "float"}
        elif not p.integer and p.kind == "float":
            out.add(p.name)
    return out
