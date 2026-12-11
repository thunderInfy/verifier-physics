"""The stage 4 flux reader (prereg EC s4, sections N1-N4, N3 surface; amendment S1-S5 secondary reading).

Given a source (one or more Julia files: "the same source", READER_RULES D1), a key (file, line or name, system)
and a reading ('PRIMARY' or 'S'), it

1. finds the key's method in the file index (ec_jl.index_file) and runs the STATIC phase: the enclosing-scope macro
   check first (S5), then a syntactic scan of the key's body and of every same-source function it reaches (call
   graph by name, arity and declared types: READER_RULES D2), collecting every refusal reason with its R0 rank;
2. if no static reason fired, runs the SEMANTIC phase: evaluates the body per direction with inputs bound to
   conserved expressions in primitive atoms (N1), producing for every scalar both its exact value (ec_poly.RF) and
   a node of a hash-consed straight-line trace (the recorded reading the re-check and the witness search use).
   Semantic reasons (ln / sqrt of non-monomial, helper argument sign, denominator sign) do not stop evaluation;
   they are collected, so the recorded reason is the first in R0's order, not the first met.

The reason recorded is min(rank) over all collected reasons, ties broken by the order they were found (static:
key body first, then callees in call-graph order, each in source order; semantic: evaluation order). R0 is in
READER_RULES.md and in R0_ORDER below; they must agree (a test checks).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

import ec_jl as J
import ec_pm as PM
from ec_poly import (RF, ONE, is_positive_atom, rf_equal, nf_positive, as_monomial, is_square_rational,
                     root_atom, Deadline)

# ------------------------------------------------------------------------------------------------ R0

R0_ORDER = [
    ("R0.1", "arithmetic macro", "scope"),          # file / block / function-level macro enclosing a read method
    ("R0.2", "unparsed", "parse"),                  # the file or a read body does not parse
    ("R0.3", "arithmetic macro", "expression"),
    ("R0.4", "loop", ""),
    ("R0.5", "mutation", ""),
    ("R0.6", "operator overload", ""),              # a read file defines a method of an interpreted name
    ("R0.7", "external call", ""),
    ("R0.8", "non-smooth or exp", ""),
    ("R0.9", "unregistered helper", ""),
    ("R0.10", "data-dependent branch", ""),
    ("R0.11", "literal", ""),
    ("R0.12", "unparsed", "surface"),               # parsed, but a construct outside the N3 surface
    ("R0.13", "ln of non-monomial", ""),
    ("R0.14", "sqrt of non-monomial", ""),
    ("R0.15", "helper argument sign", ""),
    ("R0.16", "denominator sign", ""),
    ("R0.17", "type-specialised dispatch", ""),     # static (refreeze R2): a resolved callee with methods by number type
    ("R0.18", "float constant", ""),                # evaluation (refreeze R1): a literal-only operation that rounds
]
RANK = {(c, s): i + 1 for i, (_, c, s) in enumerate(R0_ORDER)}
DEFAULT_SUB = {"unparsed": "surface", "arithmetic macro": "expression"}


def rank_of(code, sub=""):
    return RANK[(code, sub or DEFAULT_SUB.get(code, ""))]


@dataclass
class Reason:
    rank: int
    code: str
    detail: str
    loc: str
    seq: int = 0

    def text(self):
        return f"{self.code}: {self.detail}" if self.detail else self.code

    def as_json(self):
        return {"rank": f"R0.{self.rank}", "code": self.code, "detail": self.detail, "loc": self.loc}


class Stop(Exception):
    """Evaluation cannot continue (a reason that leaves no value to carry on with)."""


# ------------------------------------------------------------------------------------------------ systems

SYSTEMS = {
    "euler1d": ("euler", 1), "euler2d": ("euler", 2), "euler3d": ("euler", 3),
    "swe1d": ("swe", 1), "swe2d": ("swe", 2),
    "burgers": ("burgers", 1), "advection": ("advection", 1),
}
# struct field names mapped to the parameter atoms (READER_RULES F2)
PARAM_FIELDS = {
    "euler": {"gamma": "gamma"},
    "swe": {"gravity": "g", "gravitational_acceleration": "g", "g": "g"},
    "advection": {"advection_velocity": "a", "a": "a"},
    "burgers": {},
}

ARITH_MACROS = {"fastmath", "muladd", "turbo", "tturbo", "avx", "avxt", "simd", "evalpoly", "."}
S_FILE_MACROS = {"muladd", "fastmath"}
ANNOT_MACROS = {"inline", "inbounds", "propagate_inbounds", "noinline", "boundscheck"}
REGISTERED_HELPERS = {"ln_mean", "inv_ln_mean"}
NONSMOOTH = {"exp", "abs", "min", "max", "sign"}
BUILTINS = {"sqrt", "log", "inv", "muladd", "fma", "zero", "one", "oftype", "SVector", "tuple", "ifelse",
            "promote"}       # promote: A3'-5b (a Trixi-style inner constructor promotes gamma and inv(gamma - 1))
# operators the evaluator gives their arithmetic meaning (Evaluator.arith, .power, .negate, .ev for `^` and `//`),
# the unary operators it reads, and the comparisons it reads in orientation conditions (Evaluator.truth)
ARITH_OPS = ("+", "-", "*", "/", "^", "//")
UNARY_OPS = ("-", "+", "√")
COMPARE_OPS = {"==": lambda x, y: x == y, "===": lambda x, y: x == y, "!=": lambda x, y: x != y,
               "!==": lambda x, y: x != y, "<": lambda x, y: x < y, ">": lambda x, y: x > y,
               "<=": lambda x, y: x <= y, ">=": lambda x, y: x >= y, "≤": lambda x, y: x <= y,
               "≥": lambda x, y: x >= y, "≠": lambda x, y: x != y}
# functions Julia's lowering calls for syntax the reader reads with a fixed meaning: `!c` (truth), `a[i]`
# (getindex), `a.f` (getproperty: the equations' fields), `a, b = t` (indexed_iterate, iterate), `x^2` with a
# literal exponent (literal_pow), `[a, b]` (vect), Int-Float64 mixed arithmetic read as exact (convert, promote,
# promote_rule; also behind `oftype`)
LOWERED_NAMES = {"!", "getindex", "getproperty", "indexed_iterate", "iterate", "literal_pow", "vect", "convert",
                 "promote", "promote_rule"}
# R0.6 (new in review, follow-up): a method of any of these names defined in a file the reading reads is refused.
# Derived from the constants above (what the evaluator reads with a built-in meaning), plus left division, which
# the scanner refuses as 'unparsed' anyway but which the review named. The registered helpers are not in it: a
# same-source ln_mean / inv_ln_mean is expected (H1).
OVERLOAD_NAMES = (set(ARITH_OPS) | set(UNARY_OPS) | set(COMPARE_OPS) | BUILTINS | NONSMOOTH | LOWERED_NAMES
                  | {chr(92)})
# A3': every name the package-math machinery asks the token scan about (one scan per file, ec_pm)
PM_SCAN_NAMES = frozenset(PM.PM_NAMES | PM.HELPERS | PM.TRUSTED)
NOT_LITERAL_NAMES = {"pi", "π", "ℯ", "Inf", "NaN", "Inf32", "NaN32", "Inf64", "NaN64", "eps", "floatmin",
                     "floatmax", "typemax", "typemin"}

# builtin supertypes for dispatch (D2)
BUILTIN_SUPERS = {
    "Int": ["Signed", "Integer", "Real", "Number", "Any"], "Int64": ["Signed", "Integer", "Real", "Number", "Any"],
    "Signed": ["Integer", "Real", "Number", "Any"],
    "Integer": ["Real", "Number", "Any"],
    "AbstractFloat": ["Real", "Number", "Any"], "Number": ["Any"],
    "StaticVector": ["StaticArray", "AbstractVector", "AbstractArray", "Any"],
    "StaticArray": ["AbstractArray", "Any"],
    "SVector": ["StaticVector", "StaticArray", "AbstractVector", "AbstractArray", "Any"],
    "AbstractVector": ["AbstractArray", "Any"],
    "Float64": ["AbstractFloat", "Real", "Number", "Any"],
    "Real": ["Number", "Any"],
}


# ------------------------------------------------------------------------------------------------ literals

_DEC = re.compile(r"^([+-]?)(\d[\d_]*)?(?:\.([\d_]*))?(?:([eEf])([+-]?\d+))?$")


def read_literal(text: str):
    """(value, info) for a numeric literal's printed text, or raises ValueError('literal: ...')."""
    t = text
    if t.lower().startswith(("0x", "-0x")):
        if "p" in t.lower() or "." in t:
            raise ValueError("hex float")
        # L5 (changed in review): 0x.. / 0b.. / 0o.. are unsigned integers in Julia (UInt8 ...), whose
        # arithmetic wraps around; not read
        raise ValueError("unsigned integer literal")
    if t.lower().startswith(("0b", "0o", "-0b", "-0o")):
        raise ValueError("unsigned integer literal")
    m = _DEC.match(t)
    if not m:
        raise ValueError("unreadable literal")
    sign, ip, fp, ek, ev = m.groups()
    ip = (ip or "").replace("_", "")
    fp = (fp or "").replace("_", "") if fp is not None else None
    if not ip and not fp:
        raise ValueError("unreadable literal")
    digits = ip + (fp or "")
    v = Fraction(int(digits or "0"), 10 ** len(fp or ""))
    if ev is not None:
        v *= Fraction(10) ** int(ev)
    if sign == "-":
        v = -v
    is_float = fp is not None or ek is not None
    kind = "float32" if ek == "f" else ("float64" if is_float else "int")
    return v, {"kind": kind}


def inexact_in_binary(v: Fraction, bits=53) -> bool:
    d = v.denominator
    if d & (d - 1):
        return True
    n = abs(v.numerator)
    while n and n % 2 == 0:
        n //= 2
    return n.bit_length() > bits


# ------------------------------------------------------------------------------------------------ source

class Source:
    """The same source (D1): a set of files at one commit, indexed; functions by name; structs; abstract types."""

    def __init__(self, files: dict[str, str]):
        self.texts = dict(files)
        self._overloads: dict[str, list] = {}
        self.files = {}
        self.errors = {}
        self.funcs: dict[str, list] = {}
        self.structs: dict[str, J.StructDef] = {}
        self.abstract: dict[str, str | None] = {}
        self.struct_dups: set = set()
        self.hidden: dict[str, list] = {}           # D7: name -> files with a definition index_file did not read
        self.hidden_structs: dict[str, list] = {}
        # A3'-2: preference constants with a static default, and per file the `@static if` blocks read under them:
        # line ranges of branches not selected (dead) and of blocks whose condition is not decided
        self.prefs = J.preference_settings(files)
        self.base_imports = PM.base_imports(files)
        self.static_ifs: dict[str, list] = {}
        self.dead: dict[str, list] = {}             # path -> [(first line, last line, record, branch index)]
        self.undecided: dict[str, list] = {}        # path -> [(first line, last line, record)]
        self.dead_overloads: list = []              # overload definitions in branches not selected
        self._records: dict = {}
        for path in sorted(files):
            try:
                fx = J.index_file(path, files[path], self.prefs)
            except J.JuliaParseError as e:
                self.errors[path] = str(e)
                fx = None
            for rec in (fx.static_ifs if fx else []):
                self.static_ifs.setdefault(path, []).append(rec)
                if rec["selected"] is None:
                    self.undecided.setdefault(path, []).append((rec["lines"][0][0], rec["lines"][-1][1], rec))
                else:
                    for i, (a, b) in enumerate(rec["lines"]):
                        if i != rec["selected"]:
                            self.dead.setdefault(path, []).append((a, b, rec, i))
            fnames, snames = J.definition_names(files[path], [(a, b) for a, b, _, _ in self.dead.get(path, [])])
            got_f, got_s = {}, {}
            for fd in (fx.functions if fx else []):
                got_f[fd.name] = got_f.get(fd.name, 0) + 1
            for sd in (fx.structs if fx else []):
                got_s[sd.name] = got_s.get(sd.name, 0) + 1
            for nm, c in fnames.items():
                if c > got_f.get(nm, 0):
                    self.hidden.setdefault(nm, []).append(path)
            for nm, c in snames.items():
                if c > got_s.get(nm, 0):
                    self.hidden_structs.setdefault(nm, []).append(path)
            if fx is None:
                continue
            self.files[path] = fx
            for fd in fx.functions:
                self.funcs.setdefault(fd.name, []).append(fd)
            for sd in fx.structs:
                if sd.name in self.structs:
                    self.struct_dups.add(sd.name)
                self.structs[sd.name] = sd
            self.abstract.update(fx.abstract)

    def _in(self, ranges, path, line):
        return next((r for r in ranges.get(path, []) if r[0] <= line <= r[1]), None)

    def records(self, path, names):
        """Definitions of `names` in the file (ec_jl.overload_definitions), split by A3'-2: [(name, line, form)]
        outside dead branches (a record inside an undecided `@static if` gets the form 'inside @static if not
        decided: ...'), and the dead ones as a list of dicts."""
        key = (path, frozenset(names))
        if key not in self._records:
            live, dead = [], []
            for name, line, form in J.overload_definitions(self.texts.get(path, ""), names):
                d = self._in(self.dead, path, line) if line else None
                if d is not None:
                    rec = d[2]
                    dead.append({"name": name, "loc": f"{path}:{line}", "form": form,
                                 "branch": rec["conds"][d[3]] or "else", "static_if": f"{path}:{rec['line']}",
                                 "settings": rec["settings"]})
                    continue
                u = self._in(self.undecided, path, line) if line else None
                if u is not None:
                    form = f"inside @static if not decided: {u[2]['why']} ({path}:{u[2]['line']})"
                live.append((name, line, form))
            self._records[key] = (live, dead)
        return self._records[key]

    def pm_records(self, path, name):
        """records(path, {name}) for the A3' machinery, from one token scan per file over every name it asks about
        (the R0.6 path, overloads(), keeps its own exact name set)."""
        if name not in PM_SCAN_NAMES:
            return self.records(path, {name})
        live, dead = self.records(path, PM_SCAN_NAMES)
        return [r for r in live if r[0] == name], [d for d in dead if d["name"] == name]

    def overloads(self, path):
        """R0.6: definitions in the file `path` of a method of a name the reader interprets (OVERLOAD_NAMES), except
        in `@static if` branches not selected under the default preferences (A3'-2; listed in dead_overloads)."""
        if path not in self._overloads:
            live, dead = self.records(path, OVERLOAD_NAMES)
            self._overloads[path] = live
            self.dead_overloads += dead
        return self._overloads[path]

    def unindexed_definitions(self, name):
        """A3'-1: definitions of `name` the token scan finds (outside dead branches) that index_file did not index as
        a method (bare `function name end` declarations aside): [loc]. Empty when the judgment sees every method."""
        out = []
        for path in sorted(self.texts):
            live, _ = self.pm_records(path, name)
            if not live:
                continue
            bare = J.bare_declaration_lines(self.texts[path], name)
            indexed = {fd.def_line for fd in self.funcs.get(name, []) if fd.file == path and fd.owner_struct is None}
            for _, line, form in live:
                if line in bare and form in ("qualified", "unqualified", "parenthesised"):
                    continue
                if line not in indexed or form.startswith("inside @static if"):
                    out.append(f"{path}:{line} ({form})")
        return out

    def def_form(self, fd):
        """A3'-1: the definition form of a FuncDef as R0.6 records it ('qualified', 'unqualified', ...)."""
        live, _ = self.pm_records(fd.file, fd.name)
        return next((form for _, line, form in live if line == fd.def_line), "not recorded")

    def module_local(self, fd):
        """A3'-1: the FuncDef adds a method to the package's OWN function of its name (not to Base's): an unqualified
        definition with no `import Base: name`, or one qualified by a module other than Base / Core (`Pkg.sqrt`
        in an extension) when the package defines its own `name` (an unqualified definition somewhere)."""
        form = self.def_form(fd)
        if form == "unqualified":
            return fd.name not in self.base_imports
        if form != "qualified":
            return False
        lines = self.texts.get(fd.file, "").splitlines()
        line = lines[fd.def_line - 1] if 0 < fd.def_line <= len(lines) else ""
        m = re.search(r"([A-Za-z_][\w.]*)\.:?\(?" + re.escape(fd.name) + r"\b", line)
        if not m or m.group(1).split(".")[0] in ("Base", "Core"):
            return False
        return self.shadows(fd.name)

    def shadows(self, name):
        """A3'-1: the source defines a module-local `name` (an unqualified definition, no `import Base: name`)."""
        if name in self.base_imports:
            return False
        return any(form == "unqualified" for path in self.texts for _, _, form in self.pm_records(path, name)[0])

    def hidden_why(self, name, helpers_too=False):
        """D7: why a call of `name` cannot be resolved because part of the source defining it was not indexed.
        `helpers_too` (A3'-1): also for the registered helpers, whose bodies are now read."""
        if (name in REGISTERED_HELPERS and not helpers_too) or name not in self.hidden:
            return None
        return f"{name} (a definition the reader did not index: {', '.join(sorted(set(self.hidden[name])))})"

    def defines(self, name, nargs):
        """True if the same source has a (non-constructor) method `name` that may take `nargs` positional
        arguments: then that method, not Julia's builtin, may answer the call (READER_RULES D6)."""
        return any(fd.owner_struct is None and (len(fd.params) == nargs or
                                                any(p.vararg or p.default is not None for p in fd.params))
                   for fd in self.funcs.get(name, []))

    def supertypes(self, t):
        out, seen = [t], {t}
        cur = t
        while True:
            nxt = None
            if cur in self.structs:
                nxt = self.structs[cur].supertype
            elif cur in self.abstract:
                nxt = self.abstract[cur]
            if nxt is None or nxt in seen:
                break
            out.append(nxt)
            seen.add(nxt)
            cur = nxt
        extra = []
        for x in out:
            extra += BUILTIN_SUPERS.get(x, [])
        return out + extra + ["Any"]

    def find_key(self, path, line=None, name=None, direction=None):
        fx = self.files.get(path)
        if fx is None:
            return None
        cands = [fd for fd in fx.functions if (line is None or line in (fd.line, fd.def_line))
                 and (name is None or fd.name == name)]
        if direction is not None and len(cands) > 1:
            want = "Integer" if direction == "orientation" else "AbstractVector"
            cands = [fd for fd in cands if len(fd.params) >= 3 and fd.params[2].type == want]
        return cands[0] if len(cands) == 1 else None


# R2 (refreeze, ADDENDUM_READER_2.md): number types. A declared type is numeric if it is one of these or a same-source
# type whose supertype chain reaches one; unannotated / Any / an unbounded type variable / a Union is wider.
NUMERIC_TYPES = {"Number", "Real", "AbstractFloat", "Integer", "Signed", "Unsigned", "Bool", "Float64", "Float32",
                 "Float16", "BigFloat", "Int", "Int8", "Int16", "Int32", "Int64", "Int128", "UInt", "UInt8", "UInt16",
                 "UInt32", "UInt64", "UInt128", "BigInt", "Rational", "AbstractIrrational", "Irrational", "Complex"}


def _r2_type(fd: J.FuncDef, p: J.Param):
    """The bare declared type of a positional argument as D2 reads it (a bounded type variable is already its
    bound, ec_jl), None for unannotated / Any / an unbounded type variable."""
    t = p.type
    return None if t is None or t == "Any" or t in fd.where else t


def _r2_numeric(src: Source, t) -> bool:
    return t is not None and (t in NUMERIC_TYPES or any(s in NUMERIC_TYPES for s in src.supertypes(t)[1:]
                                                         if s != "Any"))


def _r2_numeric_or_wider(src: Source, t) -> bool:
    return t is None or t == "Union" or _r2_numeric(src, t)


def type_specialised(src: Source, name, nargs, constructors=False, builtin=False):
    """R2 (refreeze): the methods of `name` with `nargs` positional arguments (constructor methods too when
    `constructors`; Julia's builtin as one more, unannotated, method when `builtin`) that differ from another such
    method on a numeric argument: at some position the two declared types differ and each is numeric or wider.
    Returns their descriptions ([] when R2 does not fire). A single method never fires (explicit non-trigger)."""
    if name in REGISTERED_HELPERS:
        return []
    fds = [fd for fd in src.funcs.get(name, []) if len(fd.params) == nargs
           and (constructors or fd.owner_struct is None)]
    sigs = [(f"{fd.name}({', '.join(p.type_text or 'unannotated' for p in fd.params)}) at {fd.loc}",
             [_r2_type(fd, p) for p in fd.params]) for fd in fds]
    if builtin and sigs:
        sigs.append((f"Base.{name} (builtin)", [None] * nargs))
    hit = set()
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            if any(a != b and _r2_numeric_or_wider(src, a) and _r2_numeric_or_wider(src, b)
                   for a, b in zip(sigs[i][1], sigs[j][1])):
                hit |= {i, j}
    return [sigs[k][0] for k in sorted(hit)]


def type_matches(src: Source, arg_type, param_type):
    if param_type is None or param_type == "Any" or arg_type is None:
        return True
    return param_type in src.supertypes(arg_type)


def more_specific(src, a: J.FuncDef, b: J.FuncDef):
    for pa, pb in zip(a.params, b.params):
        if pa.type is None and pb.type is not None:
            return False
        if pa.type is not None and pb.type is not None and pb.type not in src.supertypes(pa.type):
            return False
    return True


def struct_unreadable(src: Source, T):
    """Why the struct T cannot be read (F1, F4), or None."""
    if T not in src.structs:
        return "no struct definition in the source"
    if T in src.struct_dups:
        return "several struct definitions"
    if T in src.hidden_structs or T in src.hidden:
        return "a definition the reader did not index: " + ", ".join(
            sorted(set(src.hidden_structs.get(T, []) + src.hidden.get(T, []))))
    if src.structs[T].unread:
        return "struct body not read: " + ", ".join(src.structs[T].unread)
    return None


def resolve_ctor(src: Source, T, arg_types):
    """A call T(args...) of a same-source struct T (F4, changed in review): ('default', None) for Julia's default
    constructor, ('method', fd) for a constructor method, or (None, why). Julia defines the default constructor
    (one argument per field, stored as given) only when the struct has no inner constructor; then a call with
    another arity, or any call when there are inner constructors, goes to a constructor method by D2."""
    why = struct_unreadable(src, T)
    if why:
        return None, why
    fields = src.structs[T].fields
    inner = [fd for fd in src.funcs.get(T, []) if fd.owner_struct == T]
    outer_same = [fd for fd in src.funcs.get(T, []) if fd.owner_struct is None and len(fd.params) == len(arg_types)]
    if not inner and len(arg_types) == len(fields):
        if outer_same:
            return None, "default constructor and a constructor method of the same arity"
        return "default", None
    fd, n = resolve(src, T, arg_types, constructors=True)
    if fd is None:
        return None, f"constructor dispatch: {n} methods match"
    return "method", fd


def resolve(src: Source, name, arg_types, constructors=False):
    """Same-source methods for a call (D2): by name, positional arity, declared types; the unique most specific.
    Returns (fd or None, number of candidates). Inner constructors are candidates only for `constructors`."""
    cands = []
    for fd in src.funcs.get(name, []):
        if fd.owner_struct is not None and not constructors:
            continue
        if len(fd.params) != len(arg_types) or fd.kwparams or any(p.vararg or p.default for p in fd.params):
            continue
        ok = True
        for p, t in zip(fd.params, arg_types):
            pt = None if (p.type in fd.where) else p.type
            if not type_matches(src, t, pt):
                ok = False
                break
        if ok:
            cands.append(fd)
    if len(cands) == 1:
        return cands[0], 1
    if len(cands) > 1:
        best = [a for a in cands if all(a is b or more_specific(src, a, b) for b in cands)]
        if len(best) == 1:
            return best[0], len(cands)
    return None, len(cands)


def callee_name(f: J.Node):
    """Name of a called function node: id, qualified (Base.sqrt -> sqrt), curly (SVector{3} -> SVector)."""
    if f.kind == "id":
        return f.args[0]
    if f.kind == "field" and f.args[0].kind in ("id", "field"):
        return f.args[1]
    if f.kind == "curly":
        return callee_name(f.args[0])
    return None


# ------------------------------------------------------------------------------------------------ static phase

@dataclass
class Static:
    reasons: list = field(default_factory=list)
    reachable: list = field(default_factory=list)      # FuncDefs in call-graph order (key first)
    macros: list = field(default_factory=list)         # [{name, scope, loc, function}]
    annotations: dict = field(default_factory=dict)    # macro name -> count
    helpers: dict = field(default_factory=dict)        # registered helper name -> description
    file_tags: list = field(default_factory=list)      # ['macro:muladd', ...] (S reading)
    ctor: dict = field(default_factory=dict)           # struct name -> constructor FuncDef (fields read)
    files_read: list = field(default_factory=list)     # every file a function the reading reads is defined in
    overloads: list = field(default_factory=list)      # R0.6: [{name, loc, form}] in those files
    package_math: list = field(default_factory=list)   # A3'-1: accepted judgments (ec_pm.Judgment.as_json)
    package_math_refused: list = field(default_factory=list)   # A3'-1: judgments that did not accept, with loc
    preferences: list = field(default_factory=list)    # A3'-2: settings used to read `@static if` in read files
    preference_dead: list = field(default_factory=list)  # A3'-2: overload definitions in branches not selected
    overloads_unused: list = field(default_factory=list)  # A3'-1: module-local R0.8 names the reading never names


class Scanner:
    def __init__(self, src: Source, key: J.FuncDef, system: str, reading: str):
        self.src, self.key, self.system, self.reading = src, key, system, reading
        self.kind, self.d = SYSTEMS[system]
        self.st = Static()
        self.seq = 0
        self.bodies = {}
        self.extra = []
        self.named = set()            # A3'-1: every name a read body calls or mentions
        self.pending_unused = {}      # A3'-1: (name, loc) -> Judgment, module-local R0.8 names not yet named
        self.deferred = {}            # v4 A5: id(field node) -> the frozen reader's Reason for it (see defer)

    def add(self, code, detail, loc, sub=""):
        self.seq += 1
        self.st.reasons.append(Reason(rank_of(code, sub), code, detail, loc, self.seq))

    def body(self, fd):
        k = id(fd)
        if k not in self.bodies:
            try:
                self.bodies[k] = J.parse_body(fd)
            except J.JuliaParseError as e:
                self.bodies[k] = e
        return self.bodies[k]

    def check_dispatch(self, name, nargs, loc, constructors=False, builtin=False):
        """R2 (refreeze): a function the reading resolves by D2 whose methods differ by number type is refused.
        Returns True if it fired."""
        ms = type_specialised(self.src, name, nargs, constructors, builtin)
        if ms:
            self.add("type-specialised dispatch", f"{name}: " + "; ".join(ms), loc)
        return bool(ms)

    def run(self):
        self.check_dispatch(self.key.name, len(self.key.params), self.key.loc)     # R2: the key's own name
        todo = [self.key]
        seen = set()
        while todo:
            fd = todo.pop(0)
            if id(fd) in seen:
                continue
            seen.add(id(fd))
            self.st.reachable.append(fd)
            self.scope_macros(fd)
            todo += self.scan(fd, fd is self.key)
            todo += self.extra
            self.extra = []
        self.check_unused()
        return self.st

    def accept_pm(self, j):
        """A3'-1: record an accepted judgment once (certificate static.package_math; tag [overload:package-math])."""
        if all(x["name"] != j.name for x in self.st.package_math):
            self.st.package_math.append(j.as_json())

    def refuse_pm(self, j, loc):
        """A3'-1: a judgment that does not accept. The reason keeps R0.6's text ('operator overload: sqrt'); R2's
        reason carries the methods, as R2 does; the judgment's full detail is in static.package_math_refused."""
        rec = j.as_json() | {"loc": loc}
        if rec not in self.st.package_math_refused:
            self.st.package_math_refused.append(rec)
        self.add(j.code, j.name if j.code == "operator overload" else j.detail, loc)

    def check_unused(self):
        """A3'-1 (unused): a module-local definition of a name the reader refuses whenever it is called (R0.8) is
        harmless while no read body names it; once one does, its judgment's reason is recorded."""
        for (name, loc), j in list(self.pending_unused.items()):
            if name in self.named:
                del self.pending_unused[(name, loc)]
                self.refuse_pm(j, loc)

    def check_file(self, path):
        """R0.6 (new in review, follow-up): the file `path` is read for this key; a method it defines on an operator
        or a builtin the reader interprets is refused. Changed by A3' (draft): a definition of a math name
        (ec_pm.PM_NAMES) is judged by reading every same-source method of the name (ec_pm.judge): accepted if
        each number method reduces to the math function, else refused with the judgment's reason ('operator
        overload', or R2's 'type-specialised dispatch'); a module-local definition of a name whose call refuses
        anyway (R0.8) is refused only if a read body names it; a definition in a `@static if` branch not selected
        under the default preferences is not part of the source read (listed, A3'-2); any other definition refuses
        as before."""
        if path in self.st.files_read:
            return
        self.st.files_read.append(path)
        for rec in self.src.static_ifs.get(path, []):
            entry = {"static_if": f"{path}:{rec['line']}", "conds": rec["conds"], "selected": rec["selected"],
                     "settings": rec["settings"], "why": rec["why"]}
            if entry not in self.st.preferences:
                self.st.preferences.append(entry)
        for name, line, form in self.src.overloads(path):
            loc = f"{path}:{line}" if line else path
            self.st.overloads.append({"name": name, "loc": loc, "form": form})
            if name in PM.PM_NAMES and form in ("qualified", "unqualified", "parenthesised"):
                j = PM.judge(self.src, name)
                if j.ok:
                    self.accept_pm(j)
                    continue
                if name in PM.UNUSED_OK and form == "unqualified" and name not in self.src.base_imports:
                    self.pending_unused[(name, loc)] = j
                    continue
                self.refuse_pm(j, loc)
                continue
            detail = name if form in ("qualified", "unqualified", "parenthesised") else f"{name} ({form})"
            self.add("operator overload", detail, loc)
        for d in self.src.dead_overloads:
            if d["loc"].startswith(path + ":") and d not in self.st.preference_dead:
                self.st.preference_dead.append(d)

    def scope_macros(self, fd, arith_only=False):
        """The enclosing-scope check (R0.1, S4, S5) for one function. `arith_only` for a registered helper's
        definition (S3: its file is judged too; its body is not read, so only arithmetic macros matter). Also the
        R0.6 check of the function's file: every function the reading reads passes through here."""
        self.check_file(fd.file)
        for name, scope, line in fd.macros:
            if arith_only and name not in ARITH_MACROS:
                continue
            loc = f"{fd.file}:{line}"
            rec = {"name": name, "scope": scope, "loc": loc, "function": f"{fd.name} {fd.loc}"}
            if rec not in self.st.macros:
                self.st.macros.append(rec)
            if name in ARITH_MACROS:
                if scope == "file" and self.reading == "S" and name in S_FILE_MACROS:
                    tag = f"macro:{name}"
                    if tag not in self.st.file_tags:
                        self.st.file_tags.append(tag)
                    continue
                self.add("arithmetic macro", f"@{name} ({scope} level)", loc, "scope")
            elif name in ANNOT_MACROS:
                self.st.annotations[name] = self.st.annotations.get(name, 0) + 1
            else:
                self.add("unparsed", f"macro @{name} on a definition", loc)

    def scan(self, fd, is_key):
        b = self.body(fd)
        if isinstance(b, J.JuliaParseError):
            self.add("unparsed", f"{fd.name}: {b}", fd.loc, "parse")
            return []
        for p in fd.params:
            if p.vararg or p.default is not None:
                self.add("unparsed", f"{fd.name}: vararg or default parameter", fd.loc)
        if fd.kwparams:
            self.add("unparsed", f"{fd.name}: keyword parameters", fd.loc)
        ptypes = {p.name: (None if p.type in fd.where else p.type) for p in fd.params if p.name}
        int_params = {n for n, t in ptypes.items() if t is not None and "Integer" in self.src.supertypes(t)}
        assigned = set(ptypes)
        for nd in J.walk_nodes(b):
            if nd.kind in ("assign", "opassign"):
                lhs = _unparen(nd.args[0] if nd.kind == "assign" else nd.args[1])
                if lhs.kind == "ntuple":          # v4 A5: `(; a, b) = nt` assigns a and b
                    assigned.update(n for n, _ in lhs.args[0] if n is not None)
                    continue
                for x in (lhs.args[0] if lhs.kind == "tuple" else [lhs]):
                    if x.kind == "id":
                        assigned.add(x.args[0])
                    elif x.kind == "typeassert" and x.args[0].kind == "id":
                        assigned.add(x.args[0].args[0])
            elif nd.kind in ("local",) and nd.args[0].kind == "id":
                assigned.add(nd.args[0].args[0])
        # subtrees not read as values: type annotations, type parameters, loop heads (the loop itself refuses)
        skip = set()
        for nd in J.walk_nodes(b):
            sub = []
            if nd.kind == "typeassert":
                sub = [nd.args[1]]
            elif nd.kind == "curly":
                sub = nd.args[1]
            elif nd.kind in ("for", "while", "comprehension"):
                sub = [nd.args[0]] if nd.kind != "comprehension" else [nd.args[1]]
            for x in sub:
                for y in J.walk_nodes(x):
                    skip.add(id(y))
        callees = []
        cond_nodes = set()
        called_fn_nodes = set()
        power_exps = set()
        for nd in J.walk_nodes(b):
            # A3'-1 (unused): every name the body calls or mentions, type subtrees included (over-counting only
            # makes a definition count as used)
            if nd.kind == "id":
                self.named.add(nd.args[0])
            elif nd.kind == "field" and isinstance(nd.args[1], str):
                self.named.add(nd.args[1])
        for nd in J.walk_nodes(b):
            if id(nd) in skip:
                continue
            loc = f"{fd.file}:{nd.line}"
            k = nd.kind
            if k == "if":
                cond_nodes.add(id(nd.args[0]))
                for c, _ in nd.args[2]:
                    cond_nodes.add(id(c))
                self.check_cond(fd, nd.args[0], int_params, is_key, loc)
                for c, _ in nd.args[2]:
                    self.check_cond(fd, c, int_params, is_key, loc)
            elif k == "macrocall":
                name = nd.args[0]
                if name in ARITH_MACROS:
                    self.add("arithmetic macro", f"@{name} (expression level)", loc, "expression")
                elif name in ANNOT_MACROS:
                    self.st.annotations[name] = self.st.annotations.get(name, 0) + 1
                else:
                    self.add("unparsed", f"macro @{name}", loc)
            elif k in ("for", "while", "comprehension", "break", "continue"):
                self.add("loop", k, loc)
            elif k in ("assign", "opassign"):
                lhs = _unparen(nd.args[0] if k == "assign" else nd.args[1])
                if lhs.kind == "ntuple":
                    # v4 A5: by-name destructuring; only `(; a, b) = x` (every element a bare name) is read
                    if k != "assign" or not all(n is not None and v.kind == "id" and v.args[0] == n
                                                for n, v in lhs.args[0]):
                        self.add("unparsed", "named tuple destructuring form", loc)
                    continue
                for x in (lhs.args[0] if lhs.kind == "tuple" else [lhs]):
                    if x.kind in ("index", "field"):
                        self.add("mutation", "assignment into " + ("an index" if x.kind == "index" else "a field"),
                                 loc)
                    elif x.kind not in ("id", "typeassert"):
                        self.add("unparsed", f"assignment target {x.kind}", loc)
                if k == "opassign" and nd.args[0].startswith("."):
                    self.add("unparsed", "broadcast assignment", loc)
            elif k == "call":
                f = nd.args[0]
                called_fn_nodes.add(id(f))
                if f.kind == "curly":
                    called_fn_nodes.add(id(f.args[0]))
                if f.kind == "field":
                    called_fn_nodes.add(id(f.args[0]))
                if nd.args[2]:
                    self.add("unparsed", "keyword arguments in a call", loc)
                name = callee_name(f)
                if name is None:
                    self.add("unparsed", "call of a computed function", loc)
                    continue
                if name.endswith("!"):
                    self.add("mutation", f"call {name}", loc)
                    continue
                if f.kind == "id" and name in assigned:
                    # a local (or parameter) of that name shadows every function of the name in Julia: calling it
                    # calls the value (C13, changed in review)
                    self.add("unparsed", f"call of the local value {name}", loc)
                    continue
                shadowed =name in BUILTINS and self.src.defines(name, len(nd.args[1]))
                if shadowed and name in PM.PM_NAMES:
                    # A3'-1: every same-source method of the name is read; if each number method is the math
                    # function, the call is read as the builtin (no D6 inlining, no R2 on the builtin), and the
                    # files of those methods are read (R0.6 judges the other definitions there)
                    j = PM.judge(self.src, name)
                    for m in self.src.funcs.get(name, []):
                        self.check_file(m.file)
                    if j.ok:
                        self.accept_pm(j)
                    else:
                        # not the math function: the judgment's reason, and the method is not inlined (its body
                        # was read by the judgment; D6 inlining could only add reasons, never a verdict)
                        self.refuse_pm(j, loc)
                    continue
                if shadowed and name in ("ifelse", "SVector", "tuple"):
                    self.add("external call", f"{name} (a same-source method shadows the builtin)", loc)
                    continue
                if name == "ifelse":
                    if len(nd.args[1]) == 3:
                        cond_nodes.add(id(nd.args[1][0]))
                        self.check_cond(fd, nd.args[1][0], int_params, is_key, loc)
                    continue
                if name in REGISTERED_HELPERS:
                    self.describe_helper(name)
                    continue
                if name in NONSMOOTH:
                    self.add("non-smooth or exp", name, loc)
                    continue
                if name == "new" and fd.owner_struct is not None:
                    continue
                hw = self.src.hidden_why(name)
                if hw:
                    self.add("external call", hw, loc)     # D7
                    continue
                if name in BUILTINS and not shadowed:
                    continue
                types = [self.static_type(a, ptypes) for a in nd.args[1]]
                if name in self.src.structs:
                    how, tgt = resolve_ctor(self.src, name, types)
                    if how == "default":
                        continue   # Julia's default constructor: the fields as given (F4)
                    if how is None:
                        self.add("external call", f"{name} ({tgt})", loc)
                        continue
                    self.check_dispatch(name, len(types), loc, constructors=True)      # R2 (refreeze)
                    ncand = 1
                else:
                    tgt, ncand = resolve(self.src, name, types)
                    if tgt is not None or ncand > 1 or (shadowed and ncand == 0):
                        # R2 (refreeze): a resolved callee (or the builtin a same-source method of its name might
                        # shadow, D6) whose methods are chosen by number type; scanning goes on, so a reason of a
                        # lower rank is still the one recorded
                        self.check_dispatch(name, len(types), loc, builtin=shadowed)
                if tgt is None and ncand == 0 and shadowed:
                    continue      # D6: no same-source method of the builtin's name can match: the builtin
                if tgt is None:
                    self.add("external call", name + (f" (dispatch: {ncand} methods match)" if ncand else ""), loc)
                    continue
                bt = self.body(tgt)
                if not isinstance(bt, J.JuliaParseError) and self.has_data_branch(tgt, bt):
                    # a same-source helper with a data-dependent branch (N4/M5): refused by name; its body is not
                    # scanned further, so what its branch uses (abs, a comparison) is not reported separately
                    self.add("unregistered helper", name, f"{tgt.loc}")
                    continue
                callees.append(tgt)
            elif k == "bcall":
                self.add("unparsed", "broadcast call", loc)
            elif k == "binop":
                op = nd.args[0]
                if op.startswith(".") or op in ("\\", "%", "&", "|", "÷", "<<", ">>", ">>>", "⊻", "±", "∓"):
                    self.add("unparsed", f"operator {op}", loc)
                elif op in ("⋅", "×"):
                    self.add("external call", f"operator {op}", loc)
                elif op == "//":
                    if not all(self.int_literal(x) is not None for x in nd.args[1:]):
                        self.add("unparsed", "// of non-literals", loc)
                elif op in ("^",):
                    power_exps.add(id(nd.args[2]))
                    if self.int_literal(nd.args[2]) is None:
                        self.add("unparsed", "power with a non-integer-literal exponent", loc)
            elif k == "unop":
                if nd.args[0] not in UNARY_OPS:
                    self.add("unparsed", f"unary {nd.args[0]}", loc)
            elif k == "num":
                if id(nd) in power_exps:
                    continue
                try:
                    v, info = read_literal(nd.args[0])
                except ValueError as e:
                    self.add("literal", f"{nd.args[0]} ({e})", loc)
            elif k == "id":
                pass
            elif k == "field":
                if id(nd) in called_fn_nodes:
                    continue
                self.check_field(fd, nd, ptypes, loc)
            elif k == "index":
                for ix in nd.args[1]:
                    if self.int_literal(ix) is None and not (ix.kind == "id" and ix.args[0] in int_params):
                        self.add("unparsed", "index that is not a literal or the orientation", loc)
            elif k in ("splat", "lambda", "innerfunction", "try", "range", "symbol", "str", "adjoint", "const",
                       "global", "curly"):
                if k == "curly" and id(nd) in called_fn_nodes:
                    continue
                self.add("unparsed", k, loc)
            elif k in ("compare", "and", "or", "bool"):
                if id(nd) not in cond_nodes and not self.inside_cond(nd, cond_nodes, b):
                    self.add("unparsed", f"{k} used as a value", loc)
        # free names
        for nd in J.walk_nodes(b):
            if nd.kind == "id" and id(nd) not in called_fn_nodes and id(nd) not in skip:
                nm = nd.args[0]
                if nm in assigned or nm in ("nothing",):
                    continue
                loc = f"{fd.file}:{nd.line}"
                if nm in NOT_LITERAL_NAMES:
                    self.add("literal", nm, loc)
                else:
                    self.add("external call", f"global {nm}", loc)
        return callees

    def inside_cond(self, nd, cond_nodes, body):
        # compare/and/or nested inside a condition node
        for c in J.walk_nodes(body):
            if id(c) in cond_nodes:
                for x in J.walk_nodes(c):
                    if x is nd:
                        return True
        return False

    @staticmethod
    def int_literal(nd):
        if nd.kind == "num":
            try:
                v, info = read_literal(nd.args[0])
            except ValueError:
                return None
            if info["kind"] == "int":
                return int(v)
        if nd.kind == "paren":
            return Scanner.int_literal(nd.args[0])
        if nd.kind == "unop" and nd.args[0] == "-":
            v = Scanner.int_literal(nd.args[1])
            return None if v is None else -v
        return None

    def static_type(self, a, ptypes):
        if a.kind == "id" and a.args[0] in ptypes:
            return ptypes[a.args[0]]
        if self.int_literal(a) is not None:
            return "Int"
        return None

    def cond_is_static(self, node, int_params):
        """A branch condition read per orientation: every name in it an Integer-typed parameter, else literals."""
        for x in J.walk_nodes(node):
            if x.kind == "id" and x.args[0] not in int_params:
                return False
            if x.kind in ("call", "field", "index", "bcall", "macrocall"):
                return False
        return True

    def check_cond(self, fd, cond, int_params, is_key, loc):
        if not self.cond_is_static(cond, int_params):
            if is_key:
                self.add("data-dependent branch", _node_text(cond), loc)
            # in a callee it is reported as 'unregistered helper: name' at the call site

    def has_data_branch(self, fd, body):
        ptypes = {p.name: p.type for p in fd.params if p.name}
        int_params = {n for n, t in ptypes.items() if t is not None and "Integer" in self.src.supertypes(t)}
        for nd in J.walk_nodes(body):
            if nd.kind == "if":
                conds = [nd.args[0]] + [c for c, _ in nd.args[2]]
                if any(not self.cond_is_static(c, int_params) for c in conds):
                    return True
            if nd.kind == "call" and callee_name(nd.args[0]) == "ifelse" and nd.args[1]:
                if not self.cond_is_static(nd.args[1][0], int_params):
                    return True
            if nd.kind in ("and", "or") and not self.cond_is_static(nd.args[0], int_params):
                return True        # `x < y && return a`: a short-circuit branch on data (C7, changed in review)
        return False

    def check_field(self, fd, nd, ptypes, loc):
        obj, fname = nd.args
        if obj.kind == "id" and obj.args[0] in ptypes and ptypes[obj.args[0]] in self.src.structs:
            T = ptypes[obj.args[0]]
            sd = self.src.structs[T]
            names = [f for f, _ in sd.fields]
            why = struct_unreadable(self.src, T)
            if why:
                self.add("external call", f"field {obj.args[0]}.{fname} ({why})", loc)
                return
            if fname not in names:
                self.add("external call", f"field {obj.args[0]}.{fname} (not a field of {T})", loc)
                return
            if fname in PARAM_FIELDS[self.kind]:
                return
            if not any(f in PARAM_FIELDS[self.kind] for f in names):
                # F1 anchors a derived field to the parameter through the parameter field; without one, nothing
                # shows that the constructor's argument is the parameter (changed in review)
                self.add("external call", f"field {obj.args[0]}.{fname} ({T} has no parameter field)", loc)
                return
            ctor, why = find_constructor(self.src, T)
            if ctor is None:
                self.add("external call", f"field {obj.args[0]}.{fname} ({why})", loc)
                return
            if T not in self.st.ctor:
                self.st.ctor[T] = ctor
                self.scope_macros(ctor)
                self.extra += self.scan(ctor, False)     # the constructor's own callees are scanned too
            return
        if obj.kind == "id" and obj.args[0] in ptypes:
            self.defer(nd, "external call", f"field {obj.args[0]}.{fname} (argument type {ptypes[obj.args[0]]})",
                       loc)
            return
        self.defer(nd, "unparsed", f"field access .{fname}", loc)

    def defer(self, nd, code, detail, loc):
        """v4 A5: a field access the frozen reader refuses here (its object is not a parameter of a struct type) is
        read if, at every evaluation of the node, the object is a NamedTuple. The frozen reason is kept, with the
        sequence number it had, and counts (KeyReader.reasons) unless the evaluator cleared the node."""
        self.seq += 1
        if id(nd) not in self.deferred:
            self.deferred[id(nd)] = Reason(rank_of(code), code, detail, loc, self.seq)

    def describe_helper(self, name):
        if name in self.st.helpers:
            return
        desc = {"name": name, "rule": "N4 [helper:math]", "source": None}
        fds = [fd for fd in self.src.funcs.get(name, []) if fd.owner_struct is None]
        if fds:
            out = []
            for fd in fds:
                self.check_file(fd.file)        # R0.6: a helper's file is read for the key too
                b = self.body(fd)
                rec = {"loc": fd.loc, "branch": [], "literals": []}
                if isinstance(b, J.JuliaParseError):
                    rec["parse_error"] = str(b)
                else:
                    for nd in J.walk_nodes(b):
                        if nd.kind == "if":
                            rec["branch"].append(_node_text(nd.args[0]))
                        if nd.kind == "num":
                            rec["literals"].append(nd.args[0])
                rec["macros"] = [[m, sc, ln] for m, sc, ln in fd.macros]
                out.append(rec)
                if len(fd.params) == 2:
                    self.scope_macros(fd, arith_only=True)    # S3 (changed in review: was not checked)
            desc["source"] = out
        # A3'-1 (draft): no name trust. The helper's same-source methods are read (ec_pm M4, M5) and each number
        # method must be the log mean (resp. its reciprocal); a package log the body calls is judged too. The value
        # is still read by N4 (the exact function, [helper:math]); the series branch is what M5 measures.
        j = PM.judge(self.src, name)
        desc["rule"] = "N4 [helper:math], body read (A3' M4/M5)"
        desc["a3"] = j.as_json()
        if j.ok:
            self.accept_pm(j)
            if self.src.funcs.get("log") and PM.judge(self.src, "log").ok:
                self.accept_pm(PM.judge(self.src, "log"))
        else:
            fds = [fd for fd in self.src.funcs.get(name, []) if fd.owner_struct is None]
            self.refuse_pm(j, fds[0].loc if fds else self.key.loc)
        self.st.helpers[name] = desc


def _unparen(nd):
    while nd.kind == "paren":
        nd = nd.args[0]
    return nd


def _node_text(nd):
    k = nd.kind
    a = nd.args
    if k == "num" or k == "id":
        return a[0]
    if k == "binop":
        return f"({_node_text(a[1])} {a[0]} {_node_text(a[2])})"
    if k == "compare":
        s = _node_text(a[1][0])
        for op, x in zip(a[0], a[1][1:]):
            s += f" {op} {_node_text(x)}"
        return s
    if k == "unop":
        return f"{a[0]}{_node_text(a[1])}"
    if k == "call":
        return f"{_node_text(a[0])}({', '.join(_node_text(x) for x in a[1])})"
    if k == "paren":
        return f"({_node_text(a[0])})"
    if k == "field":
        return f"{_node_text(a[0])}.{a[1]}"
    if k == "index":
        return f"{_node_text(a[0])}[{', '.join(_node_text(x) for x in a[1])}]"
    return k


def find_constructor(src: Source, T):
    """The one-argument constructor of struct T (F1): inner (calls new) or outer (calls T with all fields)."""
    why = struct_unreadable(src, T)
    if why:
        return None, why
    cands =[fd for fd in src.funcs.get(T, []) if len(fd.params) == 1 and not fd.kwparams]
    if len(cands) != 1:
        return None, f"{len(cands)} one-argument constructors"
    return cands[0], ""


# ------------------------------------------------------------------------------------------------ values, trace

class Trace:
    def __init__(self):
        self.nodes = []
        self.ix = {}

    def add(self, *node):
        k = node
        if k in self.ix:
            return self.ix[k]
        self.nodes.append(list(node))
        self.ix[k] = len(self.nodes) - 1
        return self.ix[k]


@dataclass
class Sc:
    """A scalar: exact value, trace node, and the syntactic-positivity flag (READER_RULES D3): True when built from
    positive pieces by + * / and integer powers, or when the normal form is syntactically positive. `kids` keeps the
    operands of + * / so the flag can be derived lazily."""
    rf: RF
    node: int
    pos: bool | None = False
    kids: tuple = ()


@dataclass
class Vec:
    items: list


@dataclass
class IntV:
    k: int


@dataclass
class BoolV:
    b: bool


@dataclass
class EqV:
    type: str


@dataclass
class StructV:
    type: str
    fields: dict


@dataclass
class NTV:
    """v4 A5: a NamedTuple; `fields` keeps the construction order (Julia iterates the values in that order)."""
    fields: dict


class Alg:
    """Scalar operations producing (exact value, trace node, positivity flag). Semantic reasons go to `sink`."""

    def __init__(self, trace: Trace, sink):
        self.t = trace
        self.sink = sink
        self.helpers_used = set()
        self.opaque = 0
        self._lit = []      # R1: per trace node, whether no input atom is below it

    def lit_only(self, x: Sc) -> bool:
        """R1 (refreeze): the scalar is built from constants only (no input atom or opaque value below its node):
        Julia computes it from the literals, in the literals' number type. Children have smaller ids (the trace is
        topological), so one forward pass extends the table."""
        lit, nodes = self._lit, self.t.nodes
        for i in range(len(lit), len(nodes)):
            n = nodes[i]
            if n[0] == "const":
                r = True
            elif n[0] in ("atom", "opaque"):
                r = False
            elif n[0] in ("neg", "pow", "ln", "sqrt"):
                r = lit[n[1]]
            else:
                r = lit[n[1]] and lit[n[2]]
            lit.append(r)
        return lit[x.node]

    def const(self, q):
        q = Fraction(q)
        return Sc(RF.const(q), self.t.add("const", str(q)), q > 0)

    def atom(self, a):
        return Sc(RF.atom(a), self.t.add("atom", a), is_positive_atom(a))

    def gamma(self):
        return self.add(self.atom("G"), self.const(1))

    def add(self, x, y):
        return Sc(x.rf + y.rf, self.t.add("add", x.node, y.node), None, (x, y))

    def sub(self, x, y):
        return Sc(x.rf - y.rf, self.t.add("sub", x.node, y.node), False)

    def neg(self, x):
        return Sc(-x.rf, self.t.add("neg", x.node), False)

    def mul(self, x, y):
        return Sc(x.rf * y.rf, self.t.add("mul", x.node, y.node), None, (x, y))

    def positive(self, x: Sc) -> bool:
        if x.pos is None:
            x.pos = bool(x.kids) and all(self.positive(k) for k in x.kids)
            x.kids = ()
            if not x.pos:
                x.pos = nf_positive(x.rf) or 0
        elif x.pos is False:
            x.pos = nf_positive(x.rf)
            if not x.pos:
                x.pos = 0          # computed: not positive (falsy, not False, so it is not recomputed)
        return bool(x.pos)

    def div(self, x, y, loc):
        p = self.positive(y)
        if not p:
            self.sink("denominator sign", "denominator not syntactically positive", loc)
        if y.rf.is_zero():
            raise Stop("division by zero")
        return Sc(x.rf / y.rf, self.t.add("div", x.node, y.node), None, (x,) if p else ())

    def pow(self, x, k, loc):
        if k < 0:
            if not self.positive(x):
                self.sink("denominator sign", "negative power of a base not syntactically positive", loc)
            if x.rf.is_zero():
                raise Stop("division by zero")
        return Sc(x.rf ** k, self.t.add("pow", x.node, k), None, (x,))

    def opaque_value(self, why):
        self.opaque += 1
        a = f"opq#{self.opaque}"
        return Sc(RF.atom(a), self.t.add("opaque", why, self.opaque), False)

    def log_rf(self, x: Sc):
        m = as_monomial(x.rf)
        if m is None:
            return None
        c, mono, j = m
        r = RF.const(0)
        if c != 1:
            r = r + RF.atom(f"lam[{c}]")
        for a, e in mono:
            if a.startswith("c["):
                r = r + RF.const(e) * RF.atom(f"lam[{a[2:-1]}]")
            else:
                r = r + RF.const(e) * RF.atom(f"lam({a})")
        if j:
            r = r + RF.const(j) * RF.atom("lam(gamma)")
        return r

    def ln(self, x, loc):
        r = self.log_rf(x)
        if r is None:
            self.sink("ln of non-monomial", "", loc)
            return self.opaque_value("ln")
        return Sc(r, self.t.add("ln", x.node), False)

    def sqrt(self, x, loc):
        m = as_monomial(x.rf)
        if m is None or m[2] % 2:
            self.sink("sqrt of non-monomial", "", loc)
            return self.opaque_value("sqrt")
        c, mono, j = m
        if any((e / 2).denominator > 2 for _, e in mono):
            self.sink("sqrt of non-monomial", "quarter power", loc)
            return self.opaque_value("sqrt")
        r = RF.const(1)
        s = is_square_rational(c)
        if s is not None:
            r = RF.const(s)
        else:
            r = RF({((root_atom(c), Fraction(1, 2)),): ONE})
        for a, e in mono:
            r = r * RF({((a, e / 2),): ONE}) if not a.startswith("c[") else r * RF({((a, e / 2),): ONE})
        if j:
            r = r * RF({(("G", ONE),): ONE, (): ONE}) ** (j // 2)
        return Sc(r, self.t.add("sqrt", x.node), True)

    def helper(self, name, x, y, loc):
        self.helpers_used.add(name)
        if not (self.positive(x) and self.positive(y)):
            self.sink("helper argument sign", name, loc)
        node = self.t.add(name, x.node, y.node)
        if rf_equal(x.rf, y.rf):
            v = x.rf if name == "ln_mean" else RF.const(1) / x.rf
            return Sc(v, node, True)
        lx, ly = self.log_rf(x), self.log_rf(y)
        if lx is None or ly is None:
            self.sink("ln of non-monomial", f"argument of {name}", loc)
            return self.opaque_value(name)
        num, den = x.rf - y.rf, lx - ly
        if den.is_zero():
            raise Stop("log difference formally zero with arguments formally different")
        v = num / den if name == "ln_mean" else den / num
        return Sc(v, node, True)


# ------------------------------------------------------------------------------------------------ evaluator

class Ret(Exception):
    def __init__(self, v):
        self.v = v


class Env:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def lookup(self, k):
        e = self
        while e is not None:
            if k in e.vars:
                return e.vars[k]
            e = e.parent
        raise KeyError(k)

    def set(self, k, v):
        e = self
        while e is not None:
            if k in e.vars:
                e.vars[k] = v
                return
            e = e.parent
        self.vars[k] = v


class Evaluator:
    def __init__(self, src: Source, static: Static, scanner: Scanner, alg: Alg, sink):
        self.src, self.static, self.scanner, self.alg, self.sink = src, static, scanner, alg, sink
        self.inlined = []          # [(name, loc)]
        self.literals = []         # literal records
        self.tags = set()
        self.depth = 0
        self.fields_cache = {}
        self.params_read = set()   # parameter atoms the reading took from the equations (W7)
        self.r1_records = 0        # R1 literal records made (a Float32 literal read after one refuses)
        self.nt_ok = set()         # v4 A5: deferred field nodes read as a NamedTuple field at some evaluation
        self.nt_bad = set()        # v4 A5: deferred field nodes whose object was not a NamedTuple
        self.nt_missing = set()    # v4 A5: deferred field nodes naming a field the NamedTuple does not have

    # -- R1 (refreeze, ADDENDUM_READER_2.md): literal-only operations that Julia rounds
    def is_lit(self, v):
        return isinstance(v, IntV) or (isinstance(v, Sc) and self.alg.lit_only(v))

    def lit_value(self, v):
        return Fraction(v.k) if isinstance(v, IntV) else v.rf.const_value()

    def r1(self, q, text, kind, env, nd, once=True):
        """A literal-only operation with exact real result q. None when q is exact in binary (Julia computes it
        exactly; the caller reads it as before). Otherwise: refused 'float constant' when a Float32 literal is read
        in this evaluation or when Julia's value is more than one rounding (`once` False); else read as q, folded to
        one constant node, recorded as a literal and tagged [lit:text], as L2 does for Int / Int."""
        f32 = any(lit["kind"] == "float32" for lit in self.literals)
        if q is None or (not inexact_in_binary(q) and not (f32 and inexact_in_binary(q, 24))):
            return None
        loc = self.loc(env, nd)
        if f32:
            return self.r1_refuse(f"Float32 constant arithmetic ({text})", loc)
        if not once:
            return self.r1_refuse(text, loc)
        self.tags.add("lit:text")
        self.literals.append({"text": text, "value": str(q), "kind": kind, "inexact_binary": True, "loc": loc})
        self.r1_records += 1
        return self.alg.const(q)

    def r1_refuse(self, what, loc):
        self.sink("float constant", what, loc)
        return self.alg.opaque_value("float constant")

    def r1_root(self, v, env, nd):
        """R1 row 5: sqrt of a literal-only value is read only when Julia's value is exact (c exact in binary and
        sqrt(c) a rational exact in binary); otherwise refused. None: read as before."""
        if not self.is_lit(v):
            return None
        c = self.lit_value(v)
        s = is_square_rational(c) if c is not None and c >= 0 else None
        f32 = any(lit["kind"] == "float32" for lit in self.literals)
        bits = 24 if f32 else 53
        if s is not None and not inexact_in_binary(c, bits) and not inexact_in_binary(s, bits):
            return None
        return self.r1_refuse(f"sqrt of a constant ({_node_text(nd)})", self.loc(env, nd))

    def r1_builtin(self, name, vals, env, nd):
        """R1 rows 2, 6, 12, 14, 15 for a builtin applied to literal-only values. None: read as before."""
        loc = self.loc(env, nd)
        if not vals or not all(self.is_lit(v) for v in vals):
            return None
        text = f"{name}({', '.join(_node_text(x) for x in nd.args[1])})"
        if name == "inv" and len(vals) == 1:
            c = self.lit_value(vals[0])
            if c == 0 and isinstance(vals[0], IntV):
                self.sink("unparsed", "integer division by zero", loc)      # inv(0) is Inf in Julia
                raise Stop("division by zero")
            if c is None or c == 0:
                return None
            kind = "integer division" if isinstance(vals[0], IntV) else "float constant operation"
            return self.r1(1 / c, text, kind, env, nd)
        if name == "sqrt" and len(vals) == 1:
            return self.r1_root(vals[0], env, nd)
        if name == "log" and len(vals) == 1:
            return None if self.lit_value(vals[0]) == 1 else self.r1_refuse(f"log of a constant ({text})", loc)
        if name in ("muladd", "fma") and len(vals) == 3:
            if all(isinstance(v, IntV) for v in vals):
                return None                       # Int arithmetic, exact (Julia returns an Int)
            a, b, c = (self.lit_value(v) for v in vals)
            if None in (a, b, c):
                return None
            return self.r1(a * b + c, text, "float constant operation", env, nd, once=False)
        if name in REGISTERED_HELPERS and len(vals) == 2:
            return self.r1_refuse(f"{name} of constants ({text})", loc)
        return None

    def r1_big_int(self, v, other, env, nd):
        """R1 row 16: an Int beyond 2^53 meeting a non-Int value is converted to Float64 in a Float64 state."""
        if isinstance(v, IntV) and inexact_in_binary(Fraction(v.k)) and not isinstance(other, IntV):
            self.tags.add("lit:text")
            self.literals.append({"text": f"{v.k} -> Float64", "value": str(v.k), "kind": "int to Float64",
                                  "inexact_binary": inexact_in_binary(Fraction(v.k)), "loc": self.loc(env, nd)})

    # -- functions
    def call_function(self, fd: J.FuncDef, args: list):
        if fd not in self.static.reachable and fd not in self.static.ctor.values():
            n_before = len(self.static.reasons)
            self.static.reachable.append(fd)
            self.scanner.scope_macros(fd)
            self.scanner.scan(fd, False)
            self.scanner.check_unused()          # A3'-1: a late body may name a module-local R0.8 name
            if len(self.static.reasons) > n_before:
                raise Stop("late static reason")
        rec = (fd.name, fd.loc)
        if rec not in self.inlined:
            self.inlined.append(rec)
        self.depth += 1
        if self.depth > 64:
            self.sink("unparsed", "recursion depth", fd.loc)
            raise Stop("recursion")
        body = self.scanner.body(fd)
        env = Env()
        for p, a in zip(fd.params, args):
            if p.name:
                env.vars[p.name] = a
        env.vars["__fd__"] = fd
        try:
            v = self.block(body, env)
        except Ret as r:
            v = r.v
        self.depth -= 1
        return v

    def loc(self, env, nd):
        fd = env.lookup("__fd__")
        return f"{fd.file}:{nd.line}"

    # -- statements
    def block(self, b: J.Node, env):
        v = None
        for s in b.args[0]:
            v = self.stmt(s, env)
        return v

    def stmt(self, s, env):
        k = s.kind
        if k == "return":
            raise Ret(None if s.args[0] is None else self.ev(s.args[0], env))
        if k == "assign":
            v = self.ev(s.args[1], env)
            self.bind(s.args[0], v, env)
            return v
        if k == "opassign":
            op, lhs, rhs = s.args
            if lhs.kind != "id":
                raise Stop("unparsed opassign")
            try:
                cur = env.lookup(lhs.args[0])
            except KeyError:
                self.sink("external call", f"global {lhs.args[0]}", self.loc(env, s))
                raise Stop("free name")
            v = self.arith(op[:-1], cur, self.ev(rhs, env), env, s)
            env.set(lhs.args[0], v)
            return v
        if k == "local":
            inner = s.args[0]
            if inner.kind == "assign":
                v = self.ev(inner.args[1], env)
                env.vars[inner.args[0].args[0]] = v
                return v
            return None
        return self.ev(s, env)

    def bind(self, lhs, v, env):
        while lhs.kind in ("typeassert", "paren"):     # `(a, b) = t` destructures like `a, b = t`
            lhs = lhs.args[0]
        if lhs.kind == "id":
            env.set(lhs.args[0], v)
            return
        if lhs.kind == "ntuple":
            # v4 A5: `(; a, b) = nt` binds a = nt.a, b = nt.b (by name, whatever the construction order)
            if not isinstance(v, NTV):
                self.sink("unparsed", "named tuple destructuring of a value that is not a NamedTuple",
                          self.loc(env, lhs))
                raise Stop("destructure")
            missing = [n for n, _ in lhs.args[0] if n not in v.fields]
            if missing:
                self.sink("unparsed", f"named tuple has no field {missing[0]}", self.loc(env, lhs))
                raise Stop("destructure")
            self.tags.add("parse:namedtuple")
            for n, _ in lhs.args[0]:
                env.set(n, v.fields[n])
            return
        if lhs.kind == "tuple" and isinstance(v, NTV):
            # v4 A5: positional destructuring of a NamedTuple iterates its values in construction order
            self.tags.add("parse:namedtuple")
            v = Vec(list(v.fields.values()))
        if lhs.kind == "tuple":
            if not isinstance(v, Vec) or len(v.items) < len(lhs.args[0]):
                self.sink("unparsed", "destructuring of a non-tuple", self.loc(env, lhs))
                raise Stop("destructure")
            for x, item in zip(lhs.args[0], v.items):
                self.bind(x, item, env)
            return
        raise Stop("assignment target")

    # -- expressions
    def ev(self, nd, env):
        k = nd.kind
        a = nd.args
        if k == "num":
            v, info = read_literal(a[0])
            rec = {"text": a[0], "value": str(v), "kind": info["kind"],
                   "inexact_binary": inexact_in_binary(v, 24 if info["kind"] == "float32" else 53),
                   "loc": self.loc(env, nd)}
            self.literals.append(rec)
            if info["kind"] == "float32" and self.r1_records:
                # R1 row 17: a constant recorded as one Float64 rounding may have been Float32 arithmetic
                self.r1_refuse("Float32 constant arithmetic (a Float32 literal after a recorded constant)",
                               self.loc(env, nd))
            if info["kind"] == "int":
                return IntV(int(v))      # an Int: dispatches as Int (D2); arithmetic converts it exactly
            return self.alg.const(v)
        if k == "id":
            try:
                return env.lookup(a[0])
            except KeyError:
                self.sink("external call", f"global {a[0]}", self.loc(env, nd))
                raise Stop("free name")
        if k == "paren":
            return self.ev(a[0], env)
        if k == "typeassert":
            return self.ev(a[0], env)
        if k == "block":
            return self.block(nd, env)
        if k == "tuple" or k == "vect":
            return Vec([self.ev(x, env) for x in a[0]])
        if k == "ntuple":
            # v4 A5: the fields in the order written (the parser refused repeated names)
            if any(n is None for n, _ in a[0]):
                self.sink("unparsed", "named tuple from a splat", self.loc(env, nd))
                raise Stop("named tuple splat")
            self.tags.add("parse:namedtuple")
            return NTV({n: self.ev(x, env) for n, x in a[0]})
        if k == "macrocall":
            name, args = a
            if name in ANNOT_MACROS and len(args) == 1:
                return self.stmt(args[0], env)
            raise Stop("macro")
        if k == "unop":
            x = self.ev(a[1], env)
            if a[0] == "+":
                return x
            if a[0] == "√":
                r = self.r1_root(x, env, nd)
                if r is not None:
                    return r
                return self.alg.sqrt(self.scalar(x), self.loc(env, nd))
            return self.negate(x, env, nd)
        if k == "binop":
            op = a[0]
            if op == "^":
                x = self.ev(a[1], env)
                e = Scanner.int_literal(a[2])
                return self.power(x, e, env, nd)
            if op == "//":
                p, q = Scanner.int_literal(a[1]), Scanner.int_literal(a[2])
                v = Fraction(p, q)
                self.literals.append({"text": f"{p}//{q}", "value": str(v), "kind": "rational",
                                      "inexact_binary": False, "loc": self.loc(env, nd)})
                return self.alg.const(v)
            x = self.ev(a[1], env)
            y = self.ev(a[2], env)
            return self.arith(op, x, y, env, nd)
        if k == "call":
            return self.call(nd, env)
        if k == "index":
            obj = self.ev(a[0], env)
            if len(a[1]) != 1:
                raise Stop("multi-index")
            ix = self.as_int(self.ev(a[1][0], env) if Scanner.int_literal(a[1][0]) is None
                             else IntV(Scanner.int_literal(a[1][0])))
            if not isinstance(obj, Vec) or ix is None or not 1 <= ix <= len(obj.items):
                self.sink("unparsed", "index out of range or not a vector", self.loc(env, nd))
                raise Stop("index")
            return obj.items[ix - 1]
        if k == "field":
            return self.field(nd, env)
        if k == "if":
            cond, then, elifs, els = a
            for c, blk in [(cond, then)] + list(elifs):
                b = self.truth(c, env)
                if b:
                    return self.block(blk, env)
            if els is not None:
                return self.block(els, env)
            return None
        if k == "let":
            binds, body = a
            inner = Env(env)
            for bnd in binds:
                # `let x = x` reads the outer x (manual); a bare `let x` declares an unassigned local: not read.
                # A right-hand side naming an earlier binding of the same let is not read either: we could not
                # confirm from the manual whether it sees the new or the outer binding (no Julia was run)
                if bnd.kind == "assign" and bnd.args[0].kind == "id":
                    names = {x.args[0] for x in J.walk_nodes(bnd.args[1]) if x.kind == "id"}
                    if names & set(inner.vars):
                        self.sink("unparsed", "let binding that uses an earlier binding", self.loc(env, nd))
                        raise Stop("let binding")
                    inner.vars[bnd.args[0].args[0]] = self.ev(bnd.args[1], env)
                else:
                    self.sink("unparsed", "let binding form", self.loc(env, nd))
                    raise Stop("let binding")
            return self.block(body, inner)
        if k in ("compare", "and", "or", "bool"):
            return BoolV(self.truth(nd, env))
        self.sink("unparsed", k, self.loc(env, nd))
        raise Stop(k)

    def as_int(self, v):
        if isinstance(v, IntV):
            return v.k
        if isinstance(v, Sc):
            c = v.rf.const_value()
            if c is not None and c.denominator == 1:
                return int(c)
        return None

    def truth(self, c, env):
        k = c.kind
        if k == "bool":
            return c.args[0]
        if k == "paren":
            return self.truth(c.args[0], env)
        if k == "and":
            return self.truth(c.args[0], env) and self.truth(c.args[1], env)
        if k == "or":
            return self.truth(c.args[0], env) or self.truth(c.args[1], env)
        if k == "unop" and c.args[0] == "!":
            return not self.truth(c.args[1], env)
        if k == "compare":
            ops, items = c.args
            vals = [self.as_int(self.ev(x, env)) if Scanner.int_literal(x) is None
                    else Scanner.int_literal(x) for x in items]
            if any(v is None for v in vals):
                self.sink("data-dependent branch", "", self.loc(env, c))
                raise Stop("branch")
            res = True
            for op, x, y in zip(ops, vals, vals[1:]):
                if op not in COMPARE_OPS:
                    raise Stop("comparison operator")
                res = res and COMPARE_OPS[op](x, y)
            return res
        self.sink("data-dependent branch", "", self.loc(env, c))
        raise Stop("branch")

    def negate(self, x, env, nd):
        if isinstance(x, Sc):
            return self.alg.neg(x)
        if isinstance(x, Vec):
            return Vec([self.negate(i, env, nd) for i in x.items])
        if isinstance(x, IntV):
            return self.int_value(-x.k, env, nd)
        raise Stop("negate")

    def int_value(self, k, env, nd):
        """An Int result of Int arithmetic (L6, changed in review: Int op Int stays an Int, as in Julia, so it
        dispatches as Int); outside the Int64 range Julia wraps around: 'unparsed'."""
        if not -2 ** 63 <= k < 2 ** 63:
            self.sink("unparsed", "Int64 overflow in integer arithmetic", self.loc(env, nd))
            raise Stop("Int64 overflow")
        return IntV(k)

    def power(self, x, e, env, nd):
        if isinstance(x, IntV) and e is not None and e >= 0:
            return self.int_value(x.k ** e, env, nd)
        if e is not None and self.is_lit(x) and not isinstance(x, Vec):
            # R1 rows 3, 4, 13 (refreeze): k^-1 is inv(k), one rounding; any other power of a literal-only value
            # that is not exact in binary is more than one rounding in Julia (literal_pow / power_by_squaring)
            b = self.lit_value(x)
            if b is not None and not (b == 0 and e < 0):
                kind = "integer division" if isinstance(x, IntV) else "float constant operation"
                r = self.r1(b ** e, _node_text(nd), kind, env, nd, once=(e == -1))
                if r is not None:
                    return r
        if isinstance(x, IntV):
            x = self.alg.const(x.k)
        if not isinstance(x, Sc):
            raise Stop("power of non-scalar")
        return self.alg.pow(x, e, self.loc(env, nd))

    def scalar(self, v):
        if isinstance(v, IntV):
            return self.alg.const(v.k)
        return v

    def arith(self, op, x, y, env, nd):
        if isinstance(x, IntV) and isinstance(y, IntV):
            if op == "+":
                return self.int_value(x.k + y.k, env, nd)
            if op == "-":
                return self.int_value(x.k - y.k, env, nd)
            if op == "*":
                return self.int_value(x.k * y.k, env, nd)
            if op == "/":
                # Int / Int is a Float64 division: read as the exact rational, tagged [lit:text] if it is not
                # exact in binary (N3; any Int operands, not only two literals: changed in review)
                if y.k == 0:
                    self.sink("unparsed", "integer division by zero", self.loc(env, nd))
                    raise Stop("division by zero")
                if inexact_in_binary(Fraction(x.k)) or inexact_in_binary(Fraction(y.k)):
                    # R1 row 1 (refreeze): float(a) / float(b) rounds an operand first: not one rounding
                    return self.r1_refuse(f"Int beyond 2^53 converted to Float64 ({x.k}/{y.k})", self.loc(env, nd))
                q = Fraction(x.k, y.k)
                if inexact_in_binary(q):
                    self.tags.add("lit:text")
                    self.literals.append({"text": f"{x.k}/{y.k}", "value": str(q), "kind": "integer division",
                                          "inexact_binary": True, "loc": self.loc(env, nd)})
                return self.alg.const(q)
        self.r1_big_int(x, y, env, nd)
        self.r1_big_int(y, x, env, nd)
        x, y = self.scalar(x), self.scalar(y)
        A = self.alg
        loc = self.loc(env, nd)
        if isinstance(x, Sc) and isinstance(y, Sc):
            if op in ("+", "-", "*", "/") and self.is_lit(x) and self.is_lit(y):
                # R1 row 11 (refreeze): Float64 arithmetic of literal-only values rounds once
                a, b = x.rf.const_value(), y.rf.const_value()
                if a is not None and b is not None and not (op == "/" and b == 0):
                    q = a + b if op == "+" else a - b if op == "-" else a * b if op == "*" else a / b
                    r = self.r1(q, _node_text(nd), "float constant operation", env, nd)
                    if r is not None:
                        return r
            if op == "+":
                return A.add(x, y)
            if op == "-":
                return A.sub(x, y)
            if op == "*":
                return A.mul(x, y)
            if op == "/":
                return A.div(x, y, loc)
            if op == "^":
                raise Stop("power")
        if isinstance(x, Vec) and isinstance(y, Vec) and op in ("+", "-") and len(x.items) == len(y.items):
            return Vec([self.arith(op, p, q, env, nd) for p, q in zip(x.items, y.items)])
        if isinstance(x, Sc) and isinstance(y, Vec) and op == "*":
            return Vec([self.arith("*", x, q, env, nd) for q in y.items])
        if isinstance(x, Vec) and isinstance(y, Sc) and op in ("*", "/"):
            return Vec([self.arith(op, p, y, env, nd) for p in x.items])
        self.sink("unparsed", f"operator {op} on these operands", loc)
        raise Stop("arith")

    def field(self, nd, env):
        obj, fname = nd.args
        deferred = self.scanner.deferred.get(id(nd))
        o = self.ev(obj, env)
        loc = self.loc(env, nd)
        if deferred is not None:
            # v4 A5: read only a NamedTuple's field; anything else keeps the frozen reason (KeyReader.reasons)
            if not isinstance(o, NTV):
                self.nt_bad.add(id(nd))
                raise Stop("field")
            if fname not in o.fields:
                self.nt_missing.add(id(nd))      # this reason replaces the frozen one for the node
                self.sink("unparsed", f"named tuple has no field {fname}", loc)
                raise Stop("field")
            self.nt_ok.add(id(nd))
            self.tags.add("parse:namedtuple")
            return o.fields[fname]
        if isinstance(o, StructV):
            if fname in o.fields:
                return o.fields[fname]
            raise Stop("struct field")
        if not isinstance(o, EqV):
            self.sink("unparsed", f"field .{fname}", loc)
            raise Stop("field")
        kind = self.scanner.kind
        pf = PARAM_FIELDS[kind]
        if fname in pf:
            return self.param_value(pf[fname])
        key = (o.type, fname)
        if key not in self.fields_cache:
            ctor = self.static.ctor.get(o.type)
            if ctor is None:
                self.sink("external call", f"field .{fname}", loc)
                raise Stop("field")
            param = self.param_value(next(iter(set(pf.values()))) if pf else None)
            sv = self.call_constructor(ctor, param, o.type)
            for f, v in sv.fields.items():
                self.fields_cache[(o.type, f)] = v
            # the parameter field of the constructed struct must be the parameter itself (F1)
            for f, atom in pf.items():
                if f in sv.fields and not (isinstance(sv.fields[f], Sc)
                                           and rf_equal(sv.fields[f].rf, self.param_value(atom).rf)):
                    self.sink("external call", f"constructor of {o.type} does not store the parameter in .{f}",
                              ctor.loc)
                    raise Stop("ctor")
        if key not in self.fields_cache:
            raise Stop("field")
        return self.fields_cache[key]

    def param_value(self, atom):
        """The parameter atom, read from the equations (a parameter field, or a constructor's argument for a
        derived field); recorded for W7."""
        if atom is not None:
            self.params_read.add(atom)
        if atom == "gamma":
            return self.alg.gamma()
        if atom is None:
            raise Stop("no parameter")
        return self.alg.atom(atom)

    def call_constructor(self, ctor, param, T):
        v = self.call_function(ctor, [param])
        if not isinstance(v, StructV) or v.type != T:
            self.sink("external call", f"constructor of {T} not read", ctor.loc)
            raise Stop("ctor")
        return v

    def call(self, nd, env):
        f, args, kws = nd.args
        name = callee_name(f)
        loc = self.loc(env, nd)
        A = self.alg
        if f.kind == "id":
            try:
                env.lookup(name)
                self.sink("unparsed", f"call of the local value {name}", loc)     # C13
                raise Stop("call of a local value")
            except KeyError:
                pass
        hw =self.src.hidden_why(name) if name not in ("new", "SVector", "tuple", "ifelse") else None
        if hw:
            self.sink("external call", hw, loc)        # D7
            raise Stop("hidden definition")
        if name == "new" or name in self.src.structs:
            # F4: `new(...)` in an inner constructor stores the fields of its own struct; `T(...)` is Julia's
            # default constructor only when T has no inner constructor, else a constructor method (D2)
            vals = [self.ev(x, env) for x in args]
            if name == "new":
                T = env.lookup("__fd__").owner_struct
                how = "default" if T is not None else None
                why = "new outside an inner constructor"
            else:
                T = name
                how, why = resolve_ctor(self.src, T, [self.value_type(v) for v in vals])
                if how == "method":
                    return self.call_function(why, vals)
            if how is None or struct_unreadable(self.src, T):
                self.sink("external call", f"{name} ({why or struct_unreadable(self.src, T)})", loc)
                raise Stop("constructor")
            fields = [f for f, _ in self.src.structs[T].fields]
            if len(vals) != len(fields):
                self.sink("external call", f"{name}(...) with {len(vals)} arguments", loc)
                raise Stop("new")
            return StructV(T, dict(zip(fields, vals)))
        if (name in BUILTINS and self.src.defines(name, len(args))
                and not (name in PM.PM_NAMES and PM.judge(self.src, name).ok)):
            # D6: a same-source method that matches the call answers it, not the builtin (A3'-1: unless every
            # number method of the name was read and is the math function, which the builtin reading computes)
            if name in ("SVector", "tuple", "ifelse"):
                self.sink("external call", f"{name} (a same-source method shadows the builtin)", loc)
                raise Stop("shadowed builtin")
            vals = [self.ev(x, env) for x in args]
            fd, n = resolve(self.src, name, [self.value_type(v) for v in vals])
            if fd is not None:
                return self.call_function(fd, vals)
            if n:
                self.sink("external call", f"{name} (dispatch: {n} methods match)", loc)
                raise Stop("external")
            return self.builtin(name, vals, nd, env)
        if name in ("SVector", "tuple"):
            return Vec([self.ev(x, env) for x in args])
        if name == "ifelse":
            b = self.truth(args[0], env)
            return self.ev(args[1] if b else args[2], env)
        vals = [self.ev(x, env) for x in args]
        return self.builtin(name, vals, nd, env)

    def num(self, v, name, loc):
        """A scalar argument of a scalar builtin; anything else (a vector, the equations) is not read."""
        v = self.scalar(v)
        if not isinstance(v, Sc):
            self.sink("unparsed", f"{name} of a non-scalar", loc)
            raise Stop("non-scalar argument")
        return v

    def builtin(self, name, vals, nd, env):
        loc = self.loc(env, nd)
        A = self.alg
        if name in ("inv", "sqrt", "log", "muladd", "fma") or name in REGISTERED_HELPERS:
            r = self.r1_builtin(name, vals, env, nd)       # R1 (refreeze)
            if r is not None:
                return r
        if name in REGISTERED_HELPERS and len(vals) == 2:
            x, y = (self.num(v, name, loc) for v in vals)
            return A.helper(name, x, y, loc)
        if name == "sqrt" and len(vals) == 1:
            return A.sqrt(self.num(vals[0], name, loc), loc)
        if name == "log" and len(vals) == 1:
            return A.ln(self.num(vals[0], name, loc), loc)
        if name == "inv" and len(vals) == 1:
            return A.div(A.const(1), self.num(vals[0], name, loc), loc)
        if name in ("muladd", "fma") and len(vals) == 3:
            self.tags.add(f"fn:{name}")
            x, y, z = (self.num(v, name, loc) for v in vals)
            return A.add(A.mul(x, y), z)
        if name in ("zero", "one") and len(vals) == 1:
            v = vals[0]
            if isinstance(v, IntV):
                return IntV(0 if name == "zero" else 1)
            if isinstance(v, Vec) and name == "zero" and all(isinstance(x, (Sc, IntV)) for x in v.items):
                return Vec([A.const(0) for _ in v.items])      # zero(::SVector) is the zero vector
            return A.const(0 if name == "zero" else 1) if isinstance(v, Sc) else self.num(v, name, loc)
        if name == "oftype" and len(vals) == 2:
            return vals[1]
        if name == "promote" and vals:
            # A3'-5b: promote(x1, ..., xn) of scalars is the tuple of the values converted to one number type. All
            # Int: unchanged Ints. Otherwise every value as a Float64 scalar: an Int converts exactly, except beyond
            # 2^53, which R1 row 16 records and tags (r1_big_int). Anything else (a vector, the equations): not read.
            if not all(isinstance(v, (Sc, IntV)) for v in vals):
                self.sink("unparsed", "promote of a non-scalar", loc)
                raise Stop("non-scalar argument")
            if all(isinstance(v, IntV) for v in vals):
                return Vec(list(vals))
            for v in vals:
                if isinstance(v, IntV):
                    self.r1_big_int(v, A.const(0), env, nd)
            return Vec([self.scalar(v) for v in vals])
        types = [self.value_type(v) for v in vals]
        fd, n = resolve(self.src, name, types)
        if fd is None:
            self.sink("external call", name, loc)
            raise Stop("external")
        return self.call_function(fd, vals)

    def value_type(self, v):
        if isinstance(v, EqV):
            return v.type
        if isinstance(v, IntV):
            return "Int"
        if isinstance(v, Vec):
            return "SVector"
        if isinstance(v, NTV):
            return "NamedTuple"
        if isinstance(v, Sc):
            return "Float64"
        return None


# ------------------------------------------------------------------------------------------------ the reading API

@dataclass
class Reading:
    """One evaluation of the key's method: the flux vector (Sc values) and what was read."""
    outputs: list
    inputs: dict


class KeyReader:
    def __init__(self, src: Source, key: J.FuncDef, system: str, reading: str = "PRIMARY"):
        assert reading in ("PRIMARY", "S")
        self.src, self.key, self.system, self.reading = src, key, system, reading
        self.kind, self.d = SYSTEMS[system]
        self.scanner = Scanner(src, key, system, reading)
        self.static = None
        self.trace = Trace()
        self.semantic: list = []
        self.seq = 10 ** 6
        self.alg = Alg(self.trace, self.sink)
        self.ev = None

    def sink(self, code, detail, loc):
        self.seq += 1
        r = Reason(rank_of(code), code, detail, loc, self.seq)
        if all((x.code, x.detail, x.loc) != (code, detail, loc) for x in self.semantic):
            self.semantic.append(r)

    def run_static(self):
        self.static = self.scanner.run()
        self.ev = Evaluator(self.src, self.static, self.scanner, self.alg, self.sink)
        return self.static

    def direction_kind(self):
        p = self.key.params
        if len(p) < 4:
            return None
        t = p[2].type
        if t is not None and "Integer" in self.src.supertypes(t):
            return "orientation"
        if t is not None and "AbstractVector" in self.src.supertypes(t):
            return "normal"
        return None

    def state(self, side):
        A = self.alg
        if self.kind == "euler":
            return {"rho": A.atom(f"rho_{side}"), "w": [A.atom(f"w{i}_{side}") for i in range(1, self.d + 1)],
                    "p": A.atom(f"p_{side}")}
        if self.kind == "swe":
            return {"h": A.atom(f"h_{side}"), "w": [A.atom(f"w{i}_{side}") for i in range(1, self.d + 1)]}
        return {"u": A.atom(f"u_{side}")}

    def conserved(self, st):
        A = self.alg
        if self.kind == "euler":
            rho, w, p = st["rho"], st["w"], st["p"]
            mom = [A.mul(rho, wi) for wi in w]
            ke = A.const(0)
            for wi in w:
                ke = A.add(ke, A.mul(wi, wi))
            E = A.add(A.div(p, A.atom("G"), "input"), A.mul(A.const(Fraction(1, 2)), A.mul(rho, ke)))
            return [rho] + mom + [E]
        if self.kind == "swe":
            h, w = st["h"], st["w"]
            return [h] + [A.mul(h, wi) for wi in w]
        return [st["u"]]

    def normal(self):
        return [self.alg.atom(f"n{i}") for i in range(1, self.d + 1)]

    def evaluate(self, uL, uR, direction):
        """Flux values for the given conserved input lists and direction (int orientation or list of Sc)."""
        A = self.alg
        p = self.key.params
        args = [Vec(uL), Vec(uR), IntV(direction) if isinstance(direction, int) else Vec(direction),
                EqV(p[3].type)]
        v = self.ev.call_function(self.key, args)
        if isinstance(v, (Sc, IntV)) and self.kind in ("burgers", "advection"):
            v = Vec([v])
        if isinstance(v, Vec):
            v = Vec([self.ev.scalar(x) for x in v.items])
        if not isinstance(v, Vec) or not all(isinstance(x, Sc) for x in v.items):
            self.sink("unparsed", "the method does not return a vector of scalars", self.key.loc)
            raise Stop("result")
        return v.items

    def reasons(self):
        allr = list(self.static.reasons if self.static else []) + list(self.semantic)
        allr += self.deferred_reasons()
        return sorted(allr, key=lambda r: (r.rank, r.seq))

    def deferred_reasons(self):
        """v4 A5: the frozen reasons of deferred field accesses, except a node every evaluation of which read a
        NamedTuple's field (or whose missing field gave its own reason). A node never evaluated keeps its reason; when
        the evaluation stopped with a reason of its own, that reason is listed first (a node after the stop was never
        reached, so its frozen reason says less), else the frozen order (sequence numbers) is kept."""
        if self.ev is None:
            return list(self.scanner.deferred.values())
        ok = self.ev.nt_ok - self.ev.nt_bad
        seen = self.ev.nt_ok | self.ev.nt_bad | self.ev.nt_missing
        out = []
        for k, r in self.scanner.deferred.items():
            if k in ok or k in self.ev.nt_missing:
                continue
            if k not in seen and self.semantic:
                r = Reason(r.rank, r.code, r.detail, r.loc, r.seq + 2 * 10 ** 6)
            out.append(r)
        return out
