"""EC stage 4, addendum A2: the package-level overload tripwire, and the reader tree-hash guard (A4, A5).

Both live outside the frozen reader tree (benchmark/ec_s4/reader). The tripwire imports the reader's tokenizer and
definition scanner (ec_jl) read-only; it never changes them.

A2, as benchmark/ec_s4/ADDENDUM_READER.md words it (tokens only; no body is read or evaluated):
- operator bullet: a method definition of `+ - * / ^ sqrt log exp inv muladd fma`, in any form that
  ec_jl.overload_definitions recognises, fires if EVERY argument is unannotated or annotated with one of Float64,
  Float32, Real, Number, AbstractFloat, Integer, Rational (with or without `{...}`). An argument `::T` with
  `where {T<:B}` is judged by B; a bare `T` or `T<:Any` counts as unannotated.
- ln_mean bullet: more than one definition of `ln_mean` (separately: `inv_ln_mean`) applicable to Float64 arguments
  fires: each argument unannotated, or Float64 / AbstractFloat / Real / Number, or `T<:` one of those, or a bare T. A
  bound that is not a supertype of Float64 (Integer, Float32, MyType) is not applicable.
- A definition whose argument list cannot be parsed fires with form 'unparsed signature' (refuse, never skip).

Reading choices (not spelled out in the addendum; each can only make the tripwire fire more, never less, except the
last two, which follow the addendum's closed lists):
- Only positional arguments count: keyword arguments take no part in dispatch.
- `::Any` is read like an unannotated argument (Any is the bound of a bare T).
- A definition with no positional argument (`sqrt() = ...`, or `function sqrt end`, which declares a new function
  that shadows the builtin in its module) fires the operator bullet: "every argument" holds vacuously. For the
  ln_mean bullet `function ln_mean end` defines no method and is not counted.
- Records ec_jl cannot attach to a name (an interpolated name `@eval Base.$op(...) = ...`, a file that does not
  tokenize, a definition it could not parse) fire as 'unparsed signature'.
- Arity is not compared: two applicable ln_mean methods of different arity both count (more firing, safe).

Amendment A2.1 (benchmark/prereg/20261210T093128Z-ec-s4-amendment-a2-1.md), which only adds firing:
- A `Union{...}` annotation, or `::T` with a bound that is a Union, is judged member by member: builtin
  (operator) / applicable (ln_mean) if ANY member is. Nested Unions are flattened. A Union that cannot be parsed
  counts as builtin / applicable.
- `Vararg{X}`, `Vararg{X,N}` and `x::X...` count as X (a Union member by member, a type variable by its bound).
Implementation: ec_jl's Param.type is a bare name (`Union`, `Vararg`) and so are its where bounds, so the full
annotation is Param.type_text and the bound texts are re-read here from the same tokens of the where clause that
ec_jl reads. An argument's names are ec_jl's Param.type PLUS the members found this way, so an argument that
counted under A2 still counts. If our list of where variables differs from ec_jl's, the definition fires as
'unparsed signature'. Reading choices (each only adds firing): a type variable that is a Union member or a Vararg
element is judged by its bound; bare `Vararg` is `Vararg{Any}` (unannotated). `Union{}` has no member (it has no
value), so no member is builtin.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
READER_DIR = ROOT / "benchmark" / "ec_s4" / "reader"
ADDENDUM = ROOT / "benchmark" / "ec_s4" / "ADDENDUM_READER.md"
PREREG_DIR = ROOT / "benchmark" / "prereg"
READER_REL = "benchmark/ec_s4/reader"

if str(READER_DIR) not in sys.path:
    sys.path.insert(0, str(READER_DIR))
import ec_jl as J  # noqa: E402  (frozen reader, read-only)

OPERATORS = frozenset({"+", "-", "*", "/", "^", "sqrt", "log", "exp", "inv", "muladd", "fma"})
OPERATOR_TYPES = frozenset({"Float64", "Float32", "Real", "Number", "AbstractFloat", "Integer", "Rational"})
LN_MEAN_NAMES = frozenset({"ln_mean", "inv_ln_mean"})
FLOAT64_SUPERTYPES = frozenset({"Float64", "AbstractFloat", "Real", "Number"})
UNANNOTATED = frozenset({None, "Any"})
UNPARSED = "unparsed signature"


@dataclass(frozen=True)
class Hit:
    name: str
    where: str        # file:line
    form: str         # ec_jl's form ('qualified', 'unqualified', 'parenthesised', 'alias g', ...) or UNPARSED
    why: str


@dataclass
class _Def:
    name: str
    line: int
    form: str
    params: list | None       # positional ec_jl.Param list; None: no argument list (`function f end`)
    error: str | None = None  # set when the record cannot be read: fires as UNPARSED
    bounds: dict | None = None    # A2.1: type variable -> full text of its upper bound (None: no upper bound)


# ------------------------------------------------------------------------------------- definitions with signatures

def _definitions(src: str, names) -> list[_Def]:
    """Every definition of a function in `names`, as ec_jl.overload_definitions finds it, with its positional
    parameters. The token walk below repeats overload_definitions' loop to learn where each definition starts; its
    (name, line, form) list must equal overload_definitions' own, else every record is returned unparsed."""
    records = J.overload_definitions(src, names)
    try:
        toks = J.tokenize(src)
    except J.JuliaParseError:
        toks = None
    if toks is None:
        return [_Def(n, ln, f, None, f"ec_jl: {f}") for n, ln, f in records]
    names = set(names)
    alias = J._aliases(toks, names)
    found = []                                   # (name, line, form, head index, is_fn)
    for j, t in enumerate(toks):
        if not J._is_head(toks, j) or t.kind not in ("id", "op"):
            continue
        is_fn = j > 0 and toks[j - 1].kind == "kw" and toks[j - 1].text == "function"
        if J._interpolated_head(toks, j):
            e = J.stmt_end(toks, j)
            if is_fn or any(x.kind == "op" and x.text == "=" for x in toks[j:e]):
                found.append(("$", t.line, "interpolated", None, is_fn))
            continue
        try:
            name, k = J._sig_name(toks, j)
        except J.JuliaParseError:
            continue
        form = ("parenthesised" if t.kind == "op" and t.text == "(" else
                "qualified" if t.kind == "id" and J._tk(toks, j + 1).kind == "op" and J._tk(toks, j + 1).text == "."
                else "unqualified")
        if name in alias:
            name, form = alias[name], f"alias {name}"
        elif name not in names:
            continue
        if is_fn:
            found.append((name, t.line, form, j, True))
            continue
        try:
            if J._tk(toks, k).kind == "op" and J._tk(toks, k).text == "{":
                k = J._close(toks, k)
            if not (J._tk(toks, k).kind == "op" and J._tk(toks, k).text == "("):
                continue
            after = J._close(toks, k)
        except J.JuliaParseError:
            found.append((name, t.line, "definition not parsed", None, False))
            continue
        e = J.stmt_end(toks, j)
        depth = 0
        for x in toks[after:e]:
            if x.kind == "op" and x.text in ("(", "[", "{"):
                depth += 1
            elif x.kind == "op" and x.text in (")", "]", "}"):
                depth -= 1
            elif depth == 0 and x.kind == "op" and x.text == "=":
                found.append((name, t.line, form, j, False))
                break
    if [(n, ln, f) for n, ln, f, _, _ in found] != [tuple(r) for r in records]:
        return [_Def(n, ln, f, None, "definition list differs from ec_jl.overload_definitions") for n, ln, f in records]
    out = []
    for name, line, form, j, is_fn in found:
        if j is None:                            # '$' (interpolated) or 'definition not parsed'
            out.append(_Def(name, line, form, None, f"ec_jl: {form}"))
            continue
        nxt = J._tk(toks, J._sig_name(toks, j)[1])
        if is_fn and not (nxt.kind == "op" and nxt.text in ("(", "{")):
            out.append(_Def(name, line, form, None))          # `function sqrt end`: no argument list
            continue
        try:
            e = J.stmt_end(toks, j)
            _n, params, _kw, where, _k = J._parse_signature(toks, j, e)
            bounds = _where_bounds(toks, j, e)
        except (J.JuliaParseError, IndexError) as exc:
            out.append(_Def(name, line, form, None, f"argument list not parsed ({exc})"))
            continue
        if list(bounds) != list(dict.fromkeys(where)):
            out.append(_Def(name, line, form, None, "where clause read differently from ec_jl"))
            continue
        out.append(_Def(name, line, form, params, bounds=bounds))
    return out


def _where_bounds(toks, j, e) -> dict:
    """ec_jl._parse_signature's walk past the argument list, keeping the full text of each upper bound (ec_jl keeps
    only its bare name). Same tokens, same order: type variable -> bound text, or None without an upper bound."""
    _name, k = J._sig_name(toks, j)
    if toks[k].kind == "op" and toks[k].text == "{":
        k = J._close(toks, k)
    k = J._close(toks, k)
    bounds = {}
    while k < e:
        t = toks[k]
        if t.kind == "op" and t.text == "::":
            k += 1
            if toks[k].kind == "id":
                k += 1
                if toks[k].kind == "op" and toks[k].text == "{":
                    k = J._close(toks, k)
            continue
        if t.kind == "kw" and t.text == "where":
            k += 1
            if toks[k].kind == "op" and toks[k].text == "{":
                c = J._close(toks, k)
                for s, ee in J._split_commas(toks, k + 1, c - 1)[0]:
                    up = s + 1 < ee and toks[s + 1].kind == "op" and toks[s + 1].text == "<:"
                    bounds[toks[s].text] = J._text(toks, s + 2, ee) if up else None
                k = c
            else:
                var = toks[k].text
                bounds[var] = None
                k += 1
                while toks[k].kind == "op" and toks[k].text in ("<:", ">:"):
                    is_up, a = toks[k].text == "<:", k + 1
                    k += 2
                    if toks[k].kind == "op" and toks[k].text == "{":
                        k = J._close(toks, k)
                    if is_up:
                        bounds[var] = J._text(toks, a, k)
            continue
        break
    return bounds


# ----------------------------------------------------------------------------------- A2.1: Union and Vararg members

class _UnparsedUnion(Exception):
    """A Union or Vararg whose members cannot be read: the argument counts as builtin / applicable (A2.1(b))."""


_TYPE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\s*(?:\{(.*)\})?", re.S)


def _split_top(text: str) -> list[str]:
    """The comma-separated parts of a `{...}` parameter list, at bracket depth 0."""
    parts, depth, cur = [], 0, []
    for ch in text:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth < 0:
                raise _UnparsedUnion(text)
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if depth != 0:
        raise _UnparsedUnion(text)
    parts = [x.strip() for x in parts + ["".join(cur)]]
    if parts == [""]:
        return []
    if not all(parts):
        raise _UnparsedUnion(text)
    return parts


def _members(text, bounds: dict, strict: bool, seen=frozenset()) -> set:
    """The bare type names a type text stands for under A2.1: a Union's members (flattened), a Vararg's element, a
    type variable's bound; None for unannotated / Any. `strict` (inside a Union or Vararg): an unreadable text raises
    _UnparsedUnion. Outside one an unreadable text adds nothing: ec_jl's Param.type judges it, as under A2."""
    if text is None:
        return {None}
    t = text.strip()
    if t.startswith("<:"):
        t = t[2:].strip()
    m = _TYPE.fullmatch(t)
    if not m:
        if strict:
            raise _UnparsedUnion(text)
        return set()
    name, args = m.group(1).split(".")[-1], m.group(2)
    if name == "Any" and args is None:
        return {None}
    if name == "Union" and args is not None:
        return set().union(*(_members(x, bounds, True, seen) for x in _split_top(args)))
    if name == "Vararg":
        if args is None:
            return {None}
        parts = _split_top(args)
        if not parts:
            raise _UnparsedUnion(text)
        return _members(parts[0], bounds, True, seen)
    if args is None and name in bounds and name not in seen:
        return _members(bounds[name], bounds, strict, seen | {name})
    return {name}


def _arg_in(p, bounds: dict | None, allowed: frozenset) -> bool:
    """Whether a positional argument counts under `allowed` (the operator or the ln_mean list): ec_jl's Param.type
    (A2) or any of its A2.1 members is unannotated or in `allowed`; an unreadable Union counts."""
    try:
        names = {p.type} | _members(p.type_text, bounds or {}, False)
    except _UnparsedUnion:
        return True
    return any(n in UNANNOTATED or n in allowed for n in names)


def _describe(params) -> str:
    return ", ".join(p.type_text if p.type_text is not None else "unannotated" for p in params)


# ---------------------------------------------------------------------------------------------------- the rules

def _operator_hit(d: _Def, path: str) -> Hit | None:
    where = f"{path}:{d.line}"
    if d.error is not None:
        return Hit(d.name, where, UNPARSED, d.error)
    if d.params is None:
        return Hit(d.name, where, d.form, "declared without an argument list (shadows the builtin)")
    if not all(_arg_in(p, d.bounds, OPERATOR_TYPES) for p in d.params):
        return None
    types = _describe(d.params) or "no arguments"
    return Hit(d.name, where, d.form, f"every argument builtin numeric or unannotated ({types})")


def _ln_mean_applicable(d: _Def) -> bool:
    return d.params is not None and all(_arg_in(p, d.bounds, FLOAT64_SUPERTYPES) for p in d.params)


def scan_package(files) -> list[Hit]:
    """A2 over one package. `files`: {path: source text} or an iterable of (path, source text); every source file of
    the package. Returns the hits (empty: the tripwire does not fire)."""
    items = files.items() if isinstance(files, dict) else files
    hits, applicable = [], {n: [] for n in sorted(LN_MEAN_NAMES)}
    for path, src in items:
        for d in _definitions(src, OPERATORS):
            h = _operator_hit(d, path)
            if h is not None:
                hits.append(h)
        for d in _definitions(src, LN_MEAN_NAMES):
            where = f"{path}:{d.line}"
            if d.error is not None:
                hits.append(Hit(d.name, where, UNPARSED, d.error))
            elif _ln_mean_applicable(d):
                types = _describe(d.params)
                applicable[d.name].append(Hit(d.name, where, d.form, f"applicable to Float64 ({types})"))
    for name, defs in applicable.items():
        if len(defs) > 1:
            hits.extend(Hit(h.name, h.where, h.form, f"{h.why}; {len(defs)} applicable definitions of {name}")
                        for h in defs)
    return list(dict.fromkeys(hits))     # a '$' or '?' record turns up in both scans: list it once


def scan_package_dir(root) -> list[Hit]:
    """scan_package over every *.jl file under `root` (paths relative to it, sorted)."""
    root = Path(root)
    return scan_package((str(p.relative_to(root)), p.read_text(encoding="utf-8", errors="replace"))
                        for p in sorted(root.rglob("*.jl")))


# ------------------------------------------------------------------------------------------- reader tree-hash guard

class ReaderTreeMismatch(RuntimeError):
    """The reader tree is not the frozen one: no key may be read."""


_FREEZE = re.compile(r"^Freeze: reader = git tree of benchmark/ec_s4/reader ([0-9a-f]{40})\.?\s*$", re.M)
# a prereg entry pinning a reader addendum: ADDENDUM_READER.md (the first freeze) or ADDENDUM_READER_<n>.md (a refreeze
# that supersedes the freeze part of the earlier ones: ADDENDUM_READER_2.md, B0)
_ADDENDUM_ENTRY = re.compile(r"`(benchmark/ec_s4/ADDENDUM_READER(?:_\d+)?\.md)`, sha256 ([0-9a-f]{64})")
_ENTRY_NAME = re.compile(r"^(\d{8}T\d{6}Z)-([a-z0-9-]+)\.md$")


@dataclass(frozen=True)
class Pin:
    """One addendum pin: the prereg entry that records it, the addendum (repo-relative), its sha256 and the reader
    tree of its Freeze line."""
    entry: str
    addendum: str
    sha256: str
    tree: str

    def describe(self) -> str:
        return (f"reader tree guard: enforced pin {self.entry} -> {self.addendum} sha256 {self.sha256}; "
                f"Freeze: reader tree {self.tree}")


def addendum_pins(prereg_dir: Path = PREREG_DIR, root: Path = ROOT, overrides: dict | None = None) -> list[Pin]:
    """Every addendum pin in the prereg entries, oldest first (entry file name: timestamp, then slug). EACH pinned
    addendum is checked against its sha256 and must have exactly one Freeze line; any failure raises. `overrides`:
    repo-relative addendum path -> file to read instead (tests)."""
    overrides = overrides or {}
    pins = []
    entries = [p for p in Path(prereg_dir).glob("*.md") if _ENTRY_NAME.match(p.name)]
    for p in sorted(entries, key=lambda q: _ENTRY_NAME.match(q.name).groups()):
        for m in _ADDENDUM_ENTRY.finditer(p.read_text(encoding="utf-8")):
            rel, sha = m.group(1), m.group(2)
            path = Path(overrides.get(rel, Path(root) / rel))
            if not path.exists():
                raise ReaderTreeMismatch(f"{rel} (pinned by {p.name}) does not exist")
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != sha:
                raise ReaderTreeMismatch(f"{path} does not match the sha256 {sha} pinned by {p.name}")
            found = _FREEZE.findall(data.decode("utf-8"))
            if len(found) != 1:
                raise ReaderTreeMismatch(f"{path}: expected one 'Freeze: reader = git tree ...' line, "
                                         f"found {len(found)}")
            pins.append(Pin(p.name, rel, sha, found[0]))
    if not pins:
        raise ReaderTreeMismatch(f"no reader addendum pin in {prereg_dir}")
    return pins


def enforced_pin(prereg_dir: Path = PREREG_DIR, root: Path = ROOT, overrides: dict | None = None) -> Pin:
    """The pin whose Freeze line is enforced: the latest-dated one (every pin is checked by addendum_pins). Two
    different pins in entries with the same timestamp are ambiguous and raise."""
    pins = addendum_pins(prereg_dir, root, overrides)
    last = pins[-1]
    stamp = _ENTRY_NAME.match(last.entry).group(1)
    same = {(q.addendum, q.sha256) for q in pins if _ENTRY_NAME.match(q.entry).group(1) == stamp}
    if len(same) > 1:
        raise ReaderTreeMismatch(f"several addendum pins at the latest timestamp {stamp}: {sorted(same)}")
    return last


def frozen_reader_tree(addendum: Path | None = None, prereg_dir: Path = PREREG_DIR) -> str:
    """The reader tree hash of the enforced pin's Freeze line. Every pinned addendum's bytes are first checked against
    the sha256 its prereg entry records. `addendum`: a file read in place of the pinned addendum with the same file
    name (tests: a tampered copy)."""
    overrides = {}
    if addendum is not None:
        addendum = Path(addendum)
        rels = {m.group(1) for p in Path(prereg_dir).glob("*.md")
                for m in _ADDENDUM_ENTRY.finditer(p.read_text(encoding="utf-8"))}
        overrides = {rel: addendum for rel in rels if Path(rel).name == addendum.name}
        if not overrides:
            raise ReaderTreeMismatch(f"{addendum} is not a pinned addendum")
    return enforced_pin(prereg_dir, overrides=overrides).tree


def _skip(name: str) -> bool:
    return name == "__pycache__" or name.endswith(".pyc")       # .gitignore'd byproducts of importing the reader


def files_tree_hash(path) -> str:
    """The git tree hash of a directory computed from the files (no git): what `git rev-parse HEAD:<dir>` gives when
    the directory holds exactly the committed files. Skips __pycache__ / *.pyc (ignored by the repo)."""
    path = Path(path)
    entries = []
    for e in os.scandir(path):
        if _skip(e.name):
            continue
        if e.is_symlink():
            mode, sha = b"120000", _git_object(b"blob", os.readlink(e.path).encode())
        elif e.is_dir():
            mode, sha = b"40000", bytes.fromhex(files_tree_hash(e.path))
        else:
            mode = b"100755" if os.stat(e.path).st_mode & 0o100 else b"100644"
            sha = _git_object(b"blob", Path(e.path).read_bytes())
        entries.append((e.name.encode() + (b"/" if mode == b"40000" else b""), mode, e.name.encode(), sha))
    body = b"".join(mode + b" " + name + b"\0" + sha for _, mode, name, sha in sorted(entries))
    return _git_object(b"tree", body).hex()


def _git_object(kind: bytes, body: bytes) -> bytes:
    return hashlib.sha1(kind + b" " + str(len(body)).encode() + b"\0" + body).digest()


def git_head_tree(repo_root=ROOT, rel=READER_REL) -> str | None:
    """`git rev-parse HEAD:<rel>`, or None if there is no git or no repository."""
    try:
        r = subprocess.run(["git", "-C", str(repo_root), "rev-parse", f"HEAD:{rel}"], capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def check_reader_tree(reader_dir=READER_DIR, repo_root=ROOT, expected: str | None = None, use_git: bool = True,
                      prereg_dir: Path = PREREG_DIR, quiet: bool = False) -> str:
    """Raise ReaderTreeMismatch unless the reader is the frozen tree. Checks the files on disk (what a run imports)
    and, when git is there, HEAD:benchmark/ec_s4/reader too. `expected` defaults to the Freeze line of the enforced
    (latest-dated) addendum pin, after every pinned addendum is checked against its sha256; the enforced pin is
    printed (entry, addendum, sha256, tree) unless `quiet`. Returns the hash. Call it before any key is read."""
    pin = None
    if expected is None:
        pin = enforced_pin(prereg_dir, repo_root)
        want = pin.tree
    else:
        want = expected
    got = {"files": files_tree_hash(reader_dir)}
    if use_git:
        head = git_head_tree(repo_root)
        if head is not None:
            got["git HEAD"] = head
    bad = {k: v for k, v in got.items() if v != want}
    if bad:
        raise ReaderTreeMismatch(f"reader tree {bad} != frozen {want}"
                                 + (f" ({pin.entry} -> {pin.addendum})" if pin else "") + ": refusing to read any key")
    if pin is not None and not quiet:
        print(pin.describe())
    return want


if __name__ == "__main__":
    check_reader_tree()
