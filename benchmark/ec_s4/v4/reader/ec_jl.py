"""Julia-subset tokeniser and parser for the stage 4 flux reader (prereg EC s4, sections N3 and S4).

Layout: the reader lives in benchmark/ec_s4/reader/ (not physverify/) because it is a stage 4 benchmark instrument,
not part of the checker package: a new physverify/ module would add TRUST rows and move the paper's generated
numbers, and nothing in physverify/ needs it. Every module here is named ec_*.py so that loading the directory on
sys.path cannot shadow another benchmark's module.

What this module does:
* tokenise a WHOLE Julia file (comments, nested #= =# comments, strings with interpolation, char literals, numeric
  literal forms, unicode identifiers and operators);
* index its top-level structure (`index_file`): modules, a file-level `@muladd begin ... end` / `@fastmath begin
  ... end` wrapper, any other macro-wrapped block, function definitions in the long form, the one-line form
  `f(x) = ...` and with leading macros (`@inline function ...`), structs with their fields and inner constructors,
  abstract types; and for every function the list of macros that enclose it, innermost last, each with its scope
  ('file' for a wrapper that is the whole file, 'block' for a wrapper that is not, 'function' for a macro written
  on the definition) -- the S4 enclosing-scope record;
* parse a function body into an AST (`parse_body`), on demand, only for the functions the reader reads.

It parses a subset. Anything outside it raises JuliaParseError, which the reader records as 'unparsed'. Nothing
here decides a verdict.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

KEYWORDS = {
    "function", "end", "if", "elseif", "else", "for", "while", "let", "begin", "return", "module", "baremodule",
    "struct", "mutable", "abstract", "primitive", "quote", "try", "catch", "finally", "do", "macro", "using",
    "import", "export", "const", "local", "global", "where", "in", "isa", "true", "false", "break", "continue",
}
# block openers closed by `end` (abstract/primitive only when followed by `type`)
OPENERS = {"function", "if", "for", "while", "let", "begin", "quote", "struct", "module", "baremodule", "try", "do",
           "macro"}

UNI_OPS = set("√∛⋅×÷≈≤≥≠∈∉⊆⊂⊻∘±∓")
OPS = sorted([
    "...", ".+=", ".-=", ".*=", "./=", "===", "!==", ">>>", "<:", ">:", "->", "=>", "==", "!=", "<=", ">=", "&&",
    "||", "::", "+=", "-=", "*=", "/=", "^=", "//", ".+", ".-", ".*", "./", ".^", ".==", ".<", ".>", ".=", "|>",
    "<<", ">>", "+", "-", "*", "/", "^", "\\", "=", "<", ">", "!", "~", "&", "|", "%", "$", "?", ":", ",", ";", ".",
    "(", ")", "[", "]", "{", "}", "'",
], key=len, reverse=True)

_NUM = re.compile(
    r"0x[0-9a-fA-F_]+(?:\.[0-9a-fA-F_]*)?(?:p[+-]?\d+)?|0b[01_]+|0o[0-7_]+"
    r"|(?:\d[\d_]*(?:\.(?![.\w])|\.\d[\d_]*)?|\.\d[\d_]*)(?:[eEf][+-]?\d+)?")
_IDSTART = re.compile(r"[A-Za-z_¡-￿]")
_IDCHAR = re.compile(r"[A-Za-z0-9_!¡-￿₀-ₜ]")


class JuliaParseError(Exception):
    def __init__(self, msg, line=None):
        super().__init__(f"line {line}: {msg}" if line else msg)
        self.line = line


@dataclass
class Tok:
    kind: str      # id kw num str chr op macro nl eof
    text: str
    line: int
    ws: bool = False   # whitespace (or a comment) right before this token


def _bracket_newline_ok(toks, src, i):
    """A newline at src[i] inside [ ] that cannot separate rows: after `,` `;` `[` or a continuing binary operator,
    or before `]` or a comprehension's `for` (comments and blank lines skipped)."""
    p = toks[-1] if toks else None
    if p is not None and p.kind == "op" and (p.text in (",", ";", "[") or
                                             (p.text in CONT_OPS and p.text not in ("'", ")", "]", "}"))):
        return True
    j = i
    while j < len(src):
        if src[j] in " \t\r\n":
            j += 1
        elif src[j] == "#" and not src.startswith("#=", j):
            while j < len(src) and src[j] != "\n":
                j += 1
        else:
            break
    return src.startswith("]", j) or re.match(r"for\b", src[j:j + 4]) is not None


def tokenize(src: str) -> list[Tok]:
    toks: list[Tok] = []
    i, n, line = 0, len(src), 1
    depth = []      # open brackets: ( [ {
    ws = False

    def prev_allows_adjoint():
        if not toks:
            return False
        t = toks[-1]
        return (t.kind in ("id", "num") or (t.kind == "op" and t.text in (")", "]", "}", "'"))
                or (t.kind == "kw" and t.text in ("end", "true", "false"))) and not ws

    def skip_string(j, quote3):
        nonlocal line
        q = '"""' if quote3 else '"'
        j += len(q)
        while j < n:
            if src.startswith(q, j):
                return j + len(q)
            c = src[j]
            if c == "\\":
                j += 2
                continue
            if c == "\n":
                line += 1
            if c == "$" and j + 1 < n and src[j + 1] == "(":
                # interpolation: skip a balanced (...) that may contain strings
                d, j = 1, j + 2
                while j < n and d:
                    if src[j] == '"':
                        j = skip_string(j, src.startswith('"""', j))
                        continue
                    if src[j] == "(":
                        d += 1
                    elif src[j] == ")":
                        d -= 1
                    elif src[j] == "\n":
                        line += 1
                    j += 1
                continue
            j += 1
        raise JuliaParseError("unterminated string", line)

    while i < n:
        c = src[i]
        if c == "\n":
            if not depth or depth[-1] == "{":
                toks.append(Tok("nl", "\n", line, ws))
            elif depth[-1] == "[" and not _bracket_newline_ok(toks, src, i):
                # inside [ ] a newline separates rows (`[a\n - b]` is vcat(a, -b)); we read only newlines that
                # follow a comma, an opening bracket or an operator, or precede `]` or a comprehension's `for`.
                # A marker token, so only a body that contains it fails to parse (not the whole file)
                toks.append(Tok("rowsep", "\n", line, ws))
            line += 1
            i += 1
            ws = True
            continue
        if c in " \t\r":
            i += 1
            ws = True
            continue
        if c == "#":
            if src.startswith("#=", i):
                d, i = 1, i + 2
                while i < n and d:
                    if src.startswith("#=", i):
                        d, i = d + 1, i + 2
                    elif src.startswith("=#", i):
                        d, i = d - 1, i + 2
                    else:
                        if src[i] == "\n":
                            line += 1
                        i += 1
                if d:
                    raise JuliaParseError("unterminated block comment", line)
            else:
                while i < n and src[i] != "\n":
                    i += 1
            ws = True
            continue
        start_line = line
        if c == '"':
            j = skip_string(i, src.startswith('"""', i))
            toks.append(Tok("str", src[i:j], start_line, ws))
            i, ws = j, False
            continue
        if c == "`":
            j = src.find("`", i + 1)
            if j < 0:
                raise JuliaParseError("unterminated command string", line)
            line += src.count("\n", i, j)
            toks.append(Tok("str", src[i:j + 1], start_line, ws))
            i, ws = j + 1, False
            continue
        if c == "'" and not prev_allows_adjoint():
            m = re.compile(r"'(\\.[^']*|[^'\\])'").match(src, i)
            if not m:
                raise JuliaParseError("bad char literal", line)
            toks.append(Tok("chr", m.group(0), start_line, ws))
            i, ws = m.end(), False
            continue
        if c == "@":
            m = re.compile(r"@([A-Za-z_][A-Za-z0-9_!]*(?:\.[A-Za-z_][A-Za-z0-9_!]*)*|\.)").match(src, i)
            if not m:
                raise JuliaParseError("bad macro name", line)
            toks.append(Tok("macro", m.group(1), start_line, ws))
            i, ws = m.end(), False
            continue
        if c.isdigit() or (c == "." and i + 1 < n and src[i + 1].isdigit() and not prev_allows_adjoint()):
            m = _NUM.match(src, i)
            toks.append(Tok("num", m.group(0), start_line, ws))
            i, ws = m.end(), False
            continue
        if _IDSTART.match(c) and c not in UNI_OPS:
            j = i + 1
            while j < n and _IDCHAR.match(src[j]) and src[j] not in UNI_OPS:
                j += 1
            word = src[i:j]
            if j < n and src[j] == '"' and word in ("raw", "r", "b", "s", "L", "html", "doc", "md"):
                k = skip_string(j, src.startswith('"""', j))
                toks.append(Tok("str", src[i:k], start_line, ws))
                i, ws = k, False
                continue
            toks.append(Tok("kw" if word in KEYWORDS else "id", word, start_line, ws))
            i, ws = j, False
            continue
        if c in UNI_OPS:
            toks.append(Tok("op", c, start_line, ws))
            i, ws = i + 1, False
            continue
        for op in OPS:
            if src.startswith(op, i):
                break
        else:
            raise JuliaParseError(f"unexpected character {c!r}", line)
        if (op in ("+", "-") and depth and depth[-1] == "[" and ws and i + 1 < n and src[i + 1] not in " \t\r\n"
                and toks and (toks[-1].kind in ("id", "num", "str", "chr")
                              or (toks[-1].kind == "op" and toks[-1].text in (")", "]", "}", "'"))
                              or (toks[-1].kind == "kw" and toks[-1].text in ("end", "true", "false")))):
            # inside [ ], `a -b` is two elements (hcat), not a subtraction: a marker token the parser does not
            # accept, so the body containing it is 'unparsed'
            toks.append(Tok("hcat", "", line, ws))
        if op in ("(", "[", "{"):
            depth.append(op)
        elif op in (")", "]", "}"):
            if not depth:
                raise JuliaParseError(f"unbalanced {op}", line)
            depth.pop()
        toks.append(Tok("op", op, start_line, ws))
        i, ws = i + len(op), False
    if depth:
        raise JuliaParseError("unclosed bracket at end of file", line)
    toks.append(Tok("eof", "", line, True))
    return toks


# ------------------------------------------------------------------------------------------------ block structure

CONT_OPS = {"+", "-", "*", "/", "^", "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||", "?", ":", ",", "+=", "-=",
            "*=", "/=", "//", "|>", "->", "=>", "::", "<:", "\\", ".", ".+", ".-", ".*", "./", ".^", "&", "|",
            "===", "!==", "%"} | UNI_OPS


def _is_opener(toks, k, stack):
    t = toks[k]
    if t.kind != "kw":
        return False
    w = t.text
    top = stack[-1] if stack else None
    if w in ("abstract", "primitive"):
        return toks[k + 1].text == "type"
    if w not in OPENERS:
        return False
    if top in ("[", "(", "{") and w in ("for", "if"):
        return False   # generator / comprehension clause, not a block
    if top == "[" and w == "begin":
        return False   # a[begin]
    if w == "do":
        return True
    return True


def match_end(toks, k):
    """Index just past the `end` closing the block opened at toks[k]."""
    stack = []
    j = k
    while True:
        t = toks[j]
        if t.kind == "eof":
            raise JuliaParseError("block not closed", toks[k].line)
        if t.kind == "op" and t.text in ("(", "[", "{"):
            stack.append(t.text)
        elif t.kind == "op" and t.text in (")", "]", "}"):
            if not stack:
                raise JuliaParseError("unbalanced bracket", t.line)
            stack.pop()
        elif t.kind == "kw" and t.text == "end":
            if stack and stack[-1] == "[":
                pass          # a[end]
            else:
                if not stack or stack[-1] != "block":
                    raise JuliaParseError("unmatched end", t.line)
                stack.pop()
                if not stack:
                    return j + 1
        elif _is_opener(toks, j, stack):
            stack.append("block")
            if t.text in ("abstract", "primitive"):
                j += 1
        j += 1


def _bare_declaration(toks, j, k):
    """A3'-5a: toks[j] is `function` and k is just past its name: True for a declaration with no method,
    `function f end` (also with the `end` on a later line). False if the block cannot be matched."""
    try:
        end = match_end(toks, j)
    except JuliaParseError:
        return False
    return all(t.kind == "nl" or (t.kind == "op" and t.text == ";") for t in toks[k:end - 1])


def stmt_end(toks, k):
    """Index of the token that ends the statement starting at k (a nl/; at depth 0, or eof/end), exclusive."""
    stack = []
    j = k
    while True:
        t = toks[j]
        if t.kind == "eof":
            return j
        if not stack:
            if t.kind == "nl" or (t.kind == "op" and t.text == ";"):
                p = toks[j - 1] if j > k else None
                if p is not None and p.kind == "op" and p.text in CONT_OPS and p.text != "'":
                    j += 1
                    continue
                return j
            if t.kind == "kw" and t.text in ("end", "elseif", "else", "catch", "finally") and j > k:
                return j
        if t.kind == "op" and t.text in ("(", "[", "{"):
            stack.append(t.text)
        elif t.kind == "op" and t.text in (")", "]", "}"):
            if not stack:
                return j
            stack.pop()
        elif t.kind == "kw" and t.text == "end":
            if stack and stack[-1] == "[":
                pass
            elif stack and stack[-1] == "block":
                stack.pop()
            elif not stack:
                return j
        elif _is_opener(toks, j, stack):
            stack.append("block")
            if t.text in ("abstract", "primitive"):
                j += 1
        j += 1


# ------------------------------------------------------------------------------------------------ AST

@dataclass
class Node:
    kind: str
    args: list
    line: int = 0

    def __repr__(self):
        return f"{self.kind}{self.args!r}"


def N(kind, *args, line=0):
    return Node(kind, list(args), line)


@dataclass
class Param:
    name: str | None
    type: str | None          # bare type name, parameters stripped, or None
    type_text: str | None
    default: Node | None = None
    vararg: bool = False


@dataclass
class FuncDef:
    name: str
    params: list
    kwparams: list
    where: list
    file: str
    line: int                 # line of the definition's first token (a macro on it, or `function`)
    def_line: int             # line of the name
    body_range: tuple         # token index range [a, b) of the body (one-line form: the expression)
    oneline: bool
    macros: list              # [(macro name, scope, line)], outermost first
    doc: str | None = None
    owner_struct: str | None = None   # inner constructor of this struct
    toks: list = field(default=None, repr=False)
    rettype: str | None = None        # A3'-1 M2 (C1): return-type annotation text, `f(x)::T`

    @property
    def loc(self):
        return f"{self.file}:{self.line}"


@dataclass
class StructDef:
    name: str
    supertype: str | None
    fields: list              # [(name, type text)]
    file: str
    line: int
    macros: list
    unread: list = field(default_factory=list)   # struct-body lines that are neither a field nor a constructor


@dataclass
class FileIndex:
    path: str
    toks: list
    functions: list
    structs: list
    abstract: dict            # name -> supertype name or None
    wrapper: tuple | None     # (macro name, line) if a single macro block wraps the whole file
    block_macros: list        # [(macro, line)] macro-wrapped blocks that are not the whole file
    includes: list
    other: list               # [(line, first word)] other top-level statements
    static_ifs: list = field(default_factory=list)   # A3'-2: `@static if` blocks (static_if records)


def _type_name(text):
    """Bare type name of a type text: 'CompressibleEulerEquations1D', 'AbstractVector{T}' -> 'AbstractVector'."""
    if text is None:
        return None
    t = text.strip()
    if t.startswith("<:"):
        t = t[2:].strip()
    m = re.match(r"[A-Za-z_][A-Za-z0-9_.]*", t)
    if not m:
        return None
    return m.group(0).split(".")[-1]


def _text(toks, a, b):
    out = []
    for t in toks[a:b]:
        if t.kind == "nl":
            continue
        out.append((" " if t.ws and out else "") + t.text)
    return "".join(out)


def _skip_nl(toks, j):
    while toks[j].kind == "nl" or (toks[j].kind == "op" and toks[j].text == ";"):
        j += 1
    return j


def _skip_newlines(toks, j):
    """Past newline tokens only (not `;`): the next token of an expression continued after a trailing operator."""
    while toks[j].kind == "nl":
        j += 1
    return j


def _close(toks, j):
    """toks[j] is an opening bracket: index just past its match."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack = [toks[j].text]
    j += 1
    while stack:
        t = toks[j]
        if t.kind == "eof":
            raise JuliaParseError("unclosed bracket", t.line)
        if t.kind == "op" and t.text in pairs:
            stack.append(t.text)
        elif t.kind == "op" and t.text in (")", "]", "}"):
            if pairs[stack.pop()] != t.text:
                raise JuliaParseError("mismatched bracket", t.line)
        j += 1
    return j


def _split_commas(toks, a, b):
    """Split the token range [a, b) at depth-0 commas and semicolons: (positional parts, keyword parts)."""
    parts, kw, cur, depth, in_kw = [], [], [], 0, False
    start = a
    for j in range(a, b):
        t = toks[j]
        if t.kind == "op" and t.text in ("(", "[", "{"):
            depth += 1
        elif t.kind == "op" and t.text in (")", "]", "}"):
            depth -= 1
        if depth == 0 and t.kind == "op" and t.text in (",", ";"):
            if j > start:
                (kw if in_kw else parts).append((start, j))
            if t.text == ";":
                in_kw = True
            start = j + 1
    if b > start:
        (kw if in_kw else parts).append((start, b))
    return parts, kw


def _parse_params(toks, a, b):
    pos, kws = _split_commas(toks, a, b)

    def one(rng):
        s, e = rng
        while s < e and toks[s].kind == "nl":
            s += 1
        default = None
        # default value: depth-0 '='
        d = 0
        for j in range(s, e):
            t = toks[j]
            if t.kind == "op" and t.text in ("(", "[", "{"):
                d += 1
            elif t.kind == "op" and t.text in (")", "]", "}"):
                d -= 1
            elif d == 0 and t.kind == "op" and t.text == "=":
                default = (j + 1, e)
                e = j
                break
        vararg = e > s and toks[e - 1].kind == "op" and toks[e - 1].text == "..."
        if vararg:
            e -= 1
        name, ttext = None, None
        if e > s and toks[s].kind == "id":
            name = toks[s].text
            if e > s + 1 and toks[s + 1].text == "::":
                ttext = _text(toks, s + 2, e)
            elif e > s + 1:
                raise JuliaParseError("unread parameter form", toks[s].line)
        elif e > s and toks[s].text == "::":
            ttext = _text(toks, s + 1, e)
        else:
            raise JuliaParseError("unread parameter form", toks[s].line if s < len(toks) else None)
        return Param(name, _type_name(ttext), ttext, default and default, vararg)

    return [one(r) for r in pos], [one(r) for r in kws]


# operator tokens that can name a function in a definition: `*(a, b) = ...`, `Base.:*(a, b) = ...`, `(*)(a, b) = ...`
DEF_OPS = {"+", "-", "*", "/", "\\", "^", "//", "==", "!=", "<", ">", "<=", ">=", "===", "!==", "!", "%", "&", "|",
           "~", "<<", ">>", ">>>"} | UNI_OPS


def _tk(toks, i):
    """toks[i], or the final eof token past the end."""
    return toks[i] if i < len(toks) else toks[-1]


def _qualified_name(toks, j):
    """A possibly qualified function name at toks[j]: `f`, `Base.f`, `Base.:f`, `Base.:*`, `Base.:(==)`, or an
    unqualified operator `*`. Returns (name, k) with k just past it, or None."""
    t = _tk(toks, j)
    if t.kind == "op" and t.text in DEF_OPS:
        return t.text, j + 1
    if t.kind != "id":
        return None
    name, k = t.text, j + 1
    while _tk(toks, k).kind == "op" and _tk(toks, k).text == ".":
        nx = _tk(toks, k + 1)
        if nx.kind == "id":
            name, k = nx.text, k + 2        # Base.foo -> foo
            continue
        if nx.kind == "op" and nx.text == ":":
            q = _tk(toks, k + 2)
            if q.kind == "id" or (q.kind == "op" and q.text in DEF_OPS):
                return q.text, k + 3        # Base.:foo, Base.:*
            o, c = _tk(toks, k + 3), _tk(toks, k + 4)
            if (q.kind == "op" and q.text == "(" and o.kind == "op" and o.text in DEF_OPS
                    and c.kind == "op" and c.text == ")"):
                return o.text, k + 5     # Base.:(==)
        return None
    return name, k


def _sig_name(toks, j):
    """The name a definition starting at toks[j] adds a method to, and the index just past the name. A parenthesised
    head names the function inside it (`(*)`, `(Base.:*)`, `(::typeof(*))`, `(f::typeof(*))`); any other
    parenthesised head is a callable object `(f::T)(args)`, recorded under the name '(f::T)'."""
    if _tk(toks, j).kind == "op" and _tk(toks, j).text == "(":
        k = _close(toks, j)
        q = _qualified_name(toks, j + 1)
        if q is not None and q[1] == k - 1:
            return q[0], k
        m = j + 1
        if _tk(toks, m).kind == "id":
            m += 1
        if ([(x.kind, x.text) for x in (_tk(toks, m), _tk(toks, m + 1), _tk(toks, m + 2))]
                == [("op", "::"), ("id", "typeof"), ("op", "(")]):
            q = _qualified_name(toks, m + 3)
            if q is not None and _tk(toks, q[1]).kind == "op" and _tk(toks, q[1]).text == ")" and q[1] + 2 == k:
                return q[0], k         # (::typeof(*))(a, b) adds a method to *
        return "(" + _text(toks, j + 1, k - 1) + ")", k
    q = _qualified_name(toks, j)
    if q is None:
        raise JuliaParseError("unread function name", _tk(toks, j).line)
    return q


def _parse_signature(toks, j, e):
    """toks[j] is the function name (or a callable-object form); returns (name, params, kwparams, where, k) with k
    the index just past the signature (past `where ...` and a return type). Its shape is kept as it was: the frozen
    A2 tripwire (benchmark/ec_s4/run/tripwire.py) unpacks these five values."""
    return _parse_signature_rt(toks, j, e)[:5]


def _parse_signature_rt(toks, j, e):
    """_parse_signature plus a sixth value (A3'-1 M2, C1): the text of a return-type annotation (None without one)."""
    name, k = _sig_name(toks, j)
    if toks[k].kind == "op" and toks[k].text == "{":
        k = _close(toks, k)
    if not (toks[k].kind == "op" and toks[k].text == "("):
        raise JuliaParseError("expected (", toks[k].line)
    c = _close(toks, k)
    params, kwparams = _parse_params(toks, k + 1, c - 1)
    k = c
    where = []
    bounds = {}       # type variable -> bare name of its upper bound (None: no upper bound)
    rettype = []      # A3'-1 M2 (C1): the text of a return-type annotation `f(x)::T`
    while k < e:
        t = toks[k]
        if t.kind == "op" and t.text == "::":
            k0 = k + 1
            k += 1
            if toks[k].kind == "id":
                k += 1
                if toks[k].kind == "op" and toks[k].text == "{":
                    k = _close(toks, k)
            rettype.append(_text(toks, k0, k) if k > k0 else "?")
            continue
        if t.kind == "kw" and t.text == "where":
            k += 1
            if toks[k].kind == "op" and toks[k].text == "{":
                c = _close(toks, k)
                for s, ee in _split_commas(toks, k + 1, c - 1)[0]:
                    where.append(toks[s].text)
                    up = s + 1 < ee and toks[s + 1].kind == "op" and toks[s + 1].text == "<:"
                    bounds[toks[s].text] = _type_name(_text(toks, s + 2, ee)) if up else None
                k = c
            else:
                where.append(toks[k].text)
                bounds[toks[k].text] = None
                k += 1
                while toks[k].kind == "op" and toks[k].text in ("<:", ">:"):
                    if toks[k].text == "<:":
                        bounds[where[-1]] = _type_name(toks[k + 1].text)
                    k += 2
                    if toks[k].kind == "op" and toks[k].text == "{":
                        k = _close(toks, k)
            continue
        break
    # D2 (changed in review): a parameter typed by a type variable is typed by its upper bound (`x::T where
    # {T <: Integer}` takes Integers only); without one it takes anything. The bound was ignored before.
    for p in params:
        if p.type in bounds:
            p.type = bounds[p.type]
    return name, params, kwparams, where, k, (" ".join(rettype) if rettype else None)


def _oneline_def(toks, s, e):
    """If [s, e) is `name(args) [where ..] [::T] = expr`, return (name, params, kw, where, eq index, rettype)."""
    if not (toks[s].kind == "id" or (toks[s].kind == "op" and (toks[s].text == "(" or toks[s].text in DEF_OPS))):
        return None
    try:
        name, params, kwp, where, k, rt = _parse_signature_rt(toks, s, e)
    except JuliaParseError:
        return None
    if k < e and toks[k].kind == "op" and toks[k].text == "=":
        return name, params, kwp, where, k, rt
    return None


_RE_LONG_DEF = re.compile(r"\bfunction\s+(?:[A-Za-z_][\w.]*\.)?([^\W\d][\w!]*)")
_RE_SHORT_DEF = re.compile(r"^[ \t]*(?:@[\w.]+[ \t]+)*(?:[A-Za-z_][\w.]*\.)?([^\W\d][\w!]*)[ \t]*(?:\{[^}\n]*\})?"
                           r"\([^\n]*\)[^\n=]*=(?![=>])", re.M)
_RE_STRUCT = re.compile(r"\bstruct\s+([^\W\d]\w*)")


def bare_declaration_lines(src: str, name: str) -> set:
    """A3'-1: lines of `function name end` declarations (no method) in the text."""
    try:
        toks = tokenize(src)
    except JuliaParseError:
        return set()
    out = set()
    for j, t in enumerate(toks):
        if t.kind == "kw" and t.text == "function" and toks[j + 1].kind in ("id", "op"):
            try:
                nm, k = _sig_name(toks, j + 1)
            except JuliaParseError:
                continue
            if nm == name and _bare_declaration(toks, j, k):
                out.add(toks[j + 1].line)
    return out


def definition_names(src: str, skip_lines=()):
    """Every name the text defines as a function or struct, counted by occurrence, from the tokens (or, if the text
    does not tokenize, by a regex over the raw text). Over-counting is safe: it is compared with what index_file
    read, and a name defined more often than indexed is refused (READER_RULES D7). `skip_lines` (A3'-2): line
    ranges (first, last) of `@static if` branches not selected under the default preferences; definitions there
    are not counted (index_file did not index them on purpose)."""
    funcs, structs = {}, {}
    try:
        toks = tokenize(src)
    except JuliaParseError:
        for m in _RE_LONG_DEF.finditer(src):
            funcs[m.group(1)] = funcs.get(m.group(1), 0) + 1
        for m in _RE_SHORT_DEF.finditer(src):
            funcs[m.group(1)] = funcs.get(m.group(1), 0) + 1
        for m in _RE_STRUCT.finditer(src):
            structs[m.group(1)] = structs.get(m.group(1), 0) + 1
        return funcs, structs

    def skip(j):
        return any(a <= toks[j].line <= b for a, b in skip_lines)

    for j, t in enumerate(toks):
        if skip_lines and skip(j):
            continue
        if t.kind == "kw" and t.text == "function" and toks[j + 1].kind in ("id", "op"):
            try:
                nm, k = _sig_name(toks, j + 1)
            except JuliaParseError:
                continue
            if _bare_declaration(toks, j, k):
                # A3'-5a: `function f end` declares a function with no method; it is not a definition the index
                # could have missed (index_file records it in `other`), so it does not make f hidden (D7). A call of
                # f resolves among f's methods elsewhere in the source (D2), and with none it is 'external call'.
                continue
            if not nm.startswith("("):
                funcs[nm] = funcs.get(nm, 0) + 1
        elif t.kind == "kw" and t.text == "struct" and toks[j + 1].kind == "id":
            structs[toks[j + 1].text] = structs.get(toks[j + 1].text, 0) + 1
        elif (t.kind == "id" or (t.kind == "op" and (t.text == "(" or t.text in DEF_OPS))) and (
                j == 0 or toks[j - 1].kind in ("nl", "macro")
                or (toks[j - 1].kind == "op" and toks[j - 1].text == ";")):
            one = _oneline_def(toks, j, stmt_end(toks, j))
            if one and not one[0].startswith("("):
                funcs[one[0]] = funcs.get(one[0], 0) + 1
    return funcs, structs


# a token after which a definition may start (besides the start of the file)
_HEAD_AFTER_KW = {"function", "begin", "quote", "else", "try", "finally", "global", "local", "let"}


def _is_head(toks, j):
    if j == 0:
        return True
    p = toks[j - 1]
    return (p.kind in ("nl", "macro") or (p.kind == "op" and p.text == ";")
            or (p.kind == "kw" and p.text in _HEAD_AFTER_KW)
            or (p.kind == "str" and j >= 2 and toks[j - 2].kind == "macro"))     # @doc "..." f(x) = ...


def _aliases(toks, names):
    """Other names bound to a function of `names` (READER_RULES R0.6): `import M: f as g`, `using M: f as g`,
    `const g = f` / `g = Base.:f` / `g = (f)` as a whole statement. Returns {alias: original}, closed under
    chains (`const h = g`)."""
    pairs = []
    for j, t in enumerate(toks):
        if t.kind == "kw" and t.text in ("import", "using"):
            e = stmt_end(toks, j)
            for m in range(j + 1, e - 2):
                if toks[m + 1].kind == "id" and toks[m + 1].text == "as" and toks[m + 2].kind == "id":
                    src = toks[m].text
                    if toks[m].kind == "op" and src == ")" and m >= 1:
                        src = toks[m - 1].text          # import Base: (*) as mul
                    pairs.append((toks[m + 2].text, src))
        elif t.kind == "id" and _is_head(toks, j) or (t.kind == "kw" and t.text == "const"):
            a = j + 1 if t.kind == "kw" else j
            if not (_tk(toks, a).kind == "id" and _tk(toks, a + 1).kind == "op" and _tk(toks, a + 1).text == "="):
                continue
            e = stmt_end(toks, a)
            m, paren = a + 2, False
            if _tk(toks, m).kind == "op" and _tk(toks, m).text == "(":
                m, paren = m + 1, True
            q = _qualified_name(toks, m)
            if q is None:
                continue
            k = q[1] + (1 if paren and _tk(toks, q[1]).text == ")" else 0)
            # the statement ends there (a trailing operator makes stmt_end read on: `const mul = *` + newline)
            if k == e or _tk(toks, k).kind in ("nl", "eof") or _tk(toks, k).text == ";":
                pairs.append((toks[a].text, q[0]))
    out = {}
    changed = True
    while changed:
        changed = False
        for alias, src in pairs:
            orig = out.get(src, src if src in names else None)
            if orig is not None and alias not in out and alias not in names:
                out[alias] = orig
                changed = True
    return out


def _interpolated_head(toks, j):
    def op(i, text):
        return _tk(toks, i).kind == "op" and _tk(toks, i).text == text
    if op(j, "$") or (op(j, "(") and op(j + 1, "$")):
        return True
    if _tk(toks, j).kind != "id":
        return False
    m = j + 1
    while op(m, ".") and _tk(toks, m + 1).kind == "id":
        m += 2
    return op(m, ".") and (op(m + 1, "$") or (op(m + 1, ":") and (op(m + 2, "$") or (op(m + 2, "(")
                                                                                      and op(m + 3, "$")))))


def overload_definitions(src: str, names) -> list:
    """Every place where the text defines a method of a function in `names` (READER_RULES R0.6, new in review):
    qualified (`Base.:*(a, b) = ...`, `Base.inv(x) = ...`, `Base.:(==)`, any module), unqualified (`*(a, b) = ...`,
    `inv(x) = ...`, which in Julia either extends the imported function or makes a new one that shadows it),
    parenthesised (`(*)(a, b) = ...`, `(::typeof(*))(a, b) = ...`), the `function` form (also `function sqrt end`),
    with macros, `where` clauses and return types, anywhere in the file (inside blocks too), and through an alias
    (`import Base: * as mul` then `mul(a, b) = ...`; `const mul = *`). A name interpolated into a definition
    (`@eval Base.$op(a, b) = ...`) cannot be read: it is recorded as '$' and refused. A text that does not tokenize
    is recorded as '?' and refused. Over-counting is safe: each record refuses.
    Returns [(name, line, form)], form being 'qualified', 'unqualified', 'parenthesised', 'alias g',
    'interpolated' or 'file does not tokenize'."""
    try:
        toks = tokenize(src)
    except JuliaParseError as e:
        return [("?", e.line, "file does not tokenize")]
    names = set(names)
    alias = _aliases(toks, names)
    out = []
    for j, t in enumerate(toks):
        if not _is_head(toks, j) or t.kind not in ("id", "op"):
            continue
        is_fn = j > 0 and toks[j - 1].kind == "kw" and toks[j - 1].text == "function"
        # an interpolated name: `$op(...) =`, `($op)(...) =`, `Base.$op(...) =`, `Base.:$op`, `Base.:($op)(...) =`
        if _interpolated_head(toks, j):
            e = stmt_end(toks, j)
            if is_fn or any(x.kind == "op" and x.text == "=" for x in toks[j:e]):
                out.append(("$", t.line, "interpolated"))
            continue
        try:
            name, k = _sig_name(toks, j)
        except JuliaParseError:
            continue
        form = ("parenthesised" if t.kind == "op" and t.text == "(" else
                "qualified" if t.kind == "id" and _tk(toks, j + 1).kind == "op" and _tk(toks, j + 1).text == "."
                else "unqualified")
        if name in alias:
            name, form = alias[name], f"alias {name}"
        elif name not in names:
            continue
        if is_fn:
            out.append((name, t.line, form))
            continue
        try:
            if _tk(toks, k).kind == "op" and _tk(toks, k).text == "{":
                k = _close(toks, k)
            if not (_tk(toks, k).kind == "op" and _tk(toks, k).text == "("):
                continue
            after = _close(toks, k)
        except JuliaParseError:
            out.append((name, t.line, "definition not parsed"))     # unsure: refuse rather than skip
            continue
        # a one-line definition: a `=` at depth 0 after the argument list (where-clauses and a return type allowed;
        # any `=` counts: a call statement followed by an assignment is refused too, which is safe)
        e = stmt_end(toks, j)
        depth = 0
        for x in toks[after:e]:
            if x.kind == "op" and x.text in ("(", "[", "{"):
                depth += 1
            elif x.kind == "op" and x.text in (")", "]", "}"):
                depth -= 1
            elif depth == 0 and x.kind == "op" and x.text == "=":
                out.append((name, t.line, form))
                break
    return out


_PREF_RE = re.compile(r'^[ \t]*const[ \t]+([^\W\d]\w*)[ \t]*=[ \t]*@load_preference\([ \t]*"([^"\\\n]*)"[ \t]*,[ \t]*'
                      r'("[^"\\\n]*"|true|false)[ \t]*\)[ \t]*(?:#[^\n]*)?$', re.M)
_ANY_CONST_RE = re.compile(r'^[ \t]*const[ \t]+([^\W\d]\w*)[ \t]*=', re.M)


def preference_settings(files: dict) -> dict:
    """A3'-2: the package's preference constants with a static default, from every file of the source:
    `const NAME = @load_preference("key", <default>)` with a string or Bool literal default. Returns
    {NAME: {"setting": key, "value": default (str, or bool), "where": "file:line"}}. A name assigned as a const more
    than once anywhere in the source is left out (its value is not determined statically)."""
    found, count = {}, {}
    for path in sorted(files):
        text = files[path]
        for m in _ANY_CONST_RE.finditer(text):
            count[m.group(1)] = count.get(m.group(1), 0) + 1
        for m in _PREF_RE.finditer(text):
            v = m.group(3)
            value = v[1:-1] if v.startswith('"') else (v == "true")
            line = text.count("\n", 0, m.start()) + 1
            found[m.group(1)] = {"setting": m.group(2), "value": value, "where": f"{path}:{line}"}
    return {k: v for k, v in found.items() if count.get(k) == 1}


def _decide(toks, a, b, prefs):
    """A3'-2: the truth of a `@static if` condition toks[a:b] under the default preferences, with the setting used,
    or (None, why). Read: `C == "v"`, `C != "v"`, `C` and `!C` for a Bool C, C a preference constant, also
    qualified (`Pkg.C`). Anything else is not decided."""
    t = [x for x in toks[a:b] if x.kind != "nl"]
    neg = False
    if t and t[0].kind == "op" and t[0].text == "!":
        neg, t = True, t[1:]
    i = 0
    while i + 2 < len(t) and t[i].kind == "id" and t[i + 1].kind == "op" and t[i + 1].text == "." \
            and t[i + 2].kind == "id":
        i += 2                                           # Pkg._PREFERENCE_X -> _PREFERENCE_X
    if not t or t[i].kind != "id":
        return None, "condition not read"
    name, rest = t[i].text, t[i + 1:]
    if name not in prefs:
        return None, f"{name} is not a preference constant with a static default"
    p = prefs[name]
    used = {"constant": name, "setting": p["setting"], "value": p["value"], "where": p["where"]}
    if not rest:
        if not isinstance(p["value"], bool):
            return None, f"{name} is not a Bool"
        return (p["value"] != neg), used
    if (len(rest) == 2 and rest[0].kind == "op" and rest[0].text in ("==", "!=") and rest[1].kind == "str"
            and not neg and rest[1].text.startswith('"') and not rest[1].text.startswith('"""')):
        lit = rest[1].text[1:-1]
        if "\\" in lit or "$" in lit:
            return None, "string literal not read"
        eq = isinstance(p["value"], str) and p["value"] == lit
        return (eq if rest[0].text == "==" else not eq), used
    return None, "condition not read"


def static_if(toks, j, prefs):
    """A3'-2: toks[j] is the `if` of `@static if`. Returns {"line", "conds": [text per branch, None for else],
    "ranges": [(a, b) token range of each branch body], "selected": index of the branch Julia takes under the
    default preferences, -1 if none is taken, None if a condition is not decided, "why", "settings": [...],
    "lines": [(first, last) line of each branch]}."""
    end = match_end(toks, j)
    branches = []                   # (cond range or None, body start)
    k = j + 1
    ce = stmt_end(toks, k)
    branches.append(((k, ce), ce))
    k = ce
    while k < end - 1:
        t = toks[k]
        if t.kind == "op" and t.text in ("(", "[", "{"):
            k = _close(toks, k)
            continue
        if t.kind == "kw" and t.text in ("elseif", "else"):
            if t.text == "elseif":
                ce = stmt_end(toks, k + 1)
                branches.append(((k + 1, ce), ce))
                k = ce
            else:
                branches.append((None, k + 1))
                k += 1
            continue
        if _is_opener(toks, k, []):
            k = match_end(toks, k)
            continue
        k += 1
    ranges = []
    for i, (cond, body) in enumerate(branches):
        stop = (branches[i + 1][0][0] - 1 if branches[i + 1][0] is not None else branches[i + 1][1] - 1) \
            if i + 1 < len(branches) else end - 1
        ranges.append((body, stop))
    rec = {"line": toks[j].line, "conds": [None if c is None else _text(toks, *c) for c, _ in branches],
           "ranges": ranges, "selected": None, "why": None, "settings": [],
           "lines": [(toks[a].line, toks[max(a, b - 1)].line) for a, b in ranges]}
    for i, (cond, _) in enumerate(branches):
        if cond is None:
            rec["selected"] = i
            return rec
        v, used = _decide(toks, cond[0], cond[1], prefs)
        if v is None:
            rec["why"] = used
            return rec
        rec["settings"].append(used)
        if v:
            rec["selected"] = i
            return rec
    rec["selected"] = -1
    return rec


def index_file(path: str, src: str, prefs: dict | None = None) -> FileIndex:
    toks = tokenize(src)
    fx = FileIndex(path, toks, [], [], {}, None, [], [], [])

    # whole-file wrapper: the only top-level statement is `@m begin ... end` (possibly inside a module that is the
    # only top-level statement)
    def top_statements(a, b):
        out = []
        j = _skip_nl(toks, a)
        while j < b and toks[j].kind != "eof":
            # a docstring (string followed by a definition) is not its own statement
            e = stmt_end(toks, j)
            if e == j:
                if toks[j].kind == "kw" and toks[j].text == "end":
                    break
                raise JuliaParseError("statement parse stalled", toks[j].line)
            out.append((j, e))
            j = _skip_nl(toks, e)
        return out

    def walk(a, b, macros, scope_is_whole):
        stmts = top_statements(a, b)
        real = [st for st in stmts if toks[st[0]].kind != "str" or st[1] - st[0] > 1]
        doc = None
        for (s, e) in stmts:
            t = toks[s]
            if t.kind == "str" and e - s == 1:
                doc = t.text
                continue
            handle(s, e, macros, doc, scope_is_whole and len(real) == 1)
            doc = None

    def handle(s, e, macros, doc, whole):
        t = toks[s]
        # leading macros
        lead = []
        j = s
        while toks[j].kind == "macro":
            name = toks[j].text
            nxt = toks[j + 1]
            if nxt.kind == "kw" and nxt.text == "begin":
                end = match_end(toks, j + 1)
                scope = "file" if whole and end >= e else "block"
                if scope == "file":
                    fx.wrapper = (name, toks[j].line)
                else:
                    fx.block_macros.append((name, toks[j].line))
                walk(j + 2, end - 1, macros + [(name, scope, toks[j].line)], whole and end >= e)
                return
            if name == "static" and nxt.kind == "kw" and nxt.text == "if":
                # A3'-2: `@static if <preference> == "v" ... [elseif/else ...] end` is read under the package's
                # default preference: the selected branch is indexed like top-level code, the others are recorded
                # as not selected; a condition the preferences cannot decide leaves every branch unindexed (D7)
                rec = static_if(toks, j + 1, prefs or {})
                rec["file"] = path
                fx.static_ifs.append(rec)
                if rec["selected"] is not None and rec["selected"] >= 0:
                    a, b = rec["ranges"][rec["selected"]]
                    walk(a, b, macros, False)
                elif rec["selected"] is None:
                    fx.other.append((toks[j].line, "@static if"))
                return
            if name == "doc" and nxt.kind == "str":
                doc = nxt.text
                j += 2
                continue
            lead.append((name, "function", toks[j].line))
            j += 1
        t = toks[j]
        if t.kind == "kw" and t.text in ("module", "baremodule"):
            end = match_end(toks, j)
            walk(j + 2, end - 1, macros, whole)
            return
        if t.kind == "kw" and t.text == "function":
            end = match_end(toks, j)
            try:
                bare = _bare_declaration(toks, j, _sig_name(toks, j + 1)[1])
            except JuliaParseError:
                bare = False
            if bare:
                # `function f end`: a function with no method (R0.6 refuses it for an interpreted name)
                fx.other.append((t.line, "function"))
                return
            name, params, kwp, where, k, rt = _parse_signature_rt(toks, j + 1, end)
            fx.functions.append(FuncDef(name, params, kwp, where, path, toks[s].line, toks[j + 1].line,
                                        (k, end - 1), False, macros + lead, doc, None, toks, rt))
            return
        if t.kind == "kw" and t.text in ("struct", "mutable"):
            k = j + 1 if t.text == "struct" else j + 2
            end = match_end(toks, k - 1)
            sname = toks[k].text
            k += 1
            if toks[k].kind == "op" and toks[k].text == "{":
                k = _close(toks, k)
            sup = None
            if toks[k].kind == "op" and toks[k].text == "<:":
                # A3'-5b: a line that ends in `<:` continues on the next one (Julia reads on after a trailing binary
                # operator), so the supertype may stand on the next line; it was read as the newline token and the
                # supertype's own tokens as an unread struct-body line
                k = _skip_newlines(toks, k + 1)
                sup = _type_name(toks[k].text)
                k += 1
                if toks[k].kind == "op" and toks[k].text == "{":
                    k = _close(toks, k)
            fields, unread = [], []
            m = _skip_nl(toks, k)
            while m < end - 1:
                se = stmt_end(toks, m)
                ft = toks[m]
                if ft.kind == "kw" and ft.text == "function" or _oneline_def(toks, m, se):
                    # inner constructor
                    sub = FileIndex(path, toks, [], [], {}, None, [], [], [])
                    _ = sub
                    if ft.kind == "kw" and ft.text == "function":
                        fe = match_end(toks, m)
                        name, params, kwp, where, kk, rt = _parse_signature_rt(toks, m + 1, fe)
                        fx.functions.append(FuncDef(name, params, kwp, where, path, ft.line, toks[m + 1].line,
                                                    (kk, fe - 1), False, macros, None, sname, toks, rt))
                        se = fe
                    else:
                        name, params, kwp, where, eq, rt = _oneline_def(toks, m, se)
                        fx.functions.append(FuncDef(name, params, kwp, where, path, ft.line, ft.line,
                                                    (eq + 1, se), True, macros, None, sname, toks, rt))
                elif ft.kind == "id" and (se == m + 1 or toks[m + 1].text in ("::", "=")):
                    ttext = _text(toks, m + 2, se) if se > m + 1 and toks[m + 1].text == "::" else None
                    fields.append((ft.text, ttext))
                elif not (ft.kind == "str" and se == m + 1):
                    # e.g. a `const` field (Julia 1.8): skipping it would shift every later field by one
                    unread.append(f"{ft.text} (line {ft.line})")
                m = _skip_nl(toks, se)
            fx.structs.append(StructDef(sname, sup, fields, path, toks[s].line, macros + lead, unread))
            return
        if t.kind == "kw" and t.text in ("abstract", "primitive"):
            k = j + 2
            name = toks[k].text
            sup = None
            k += 1
            if toks[k].kind == "op" and toks[k].text == "{":
                k = _close(toks, k)
            if toks[k].kind == "op" and toks[k].text == "<:":
                sup = _type_name(toks[_skip_newlines(toks, k + 1)].text)       # A3'-5b, as for struct
            fx.abstract[name] = sup
            return
        if t.kind == "id" and t.text == "include" and toks[j + 1].text == "(" and toks[j + 2].kind == "str":
            fx.includes.append(toks[j + 2].text.strip('"'))
            return
        one = _oneline_def(toks, j, e)
        if one:
            name, params, kwp, where, eq, rt = one
            fx.functions.append(FuncDef(name, params, kwp, where, path, toks[s].line, t.line, (eq + 1, e), True,
                                        macros + lead, doc, None, toks, rt))
            return
        fx.other.append((t.line, t.text))

    walk(0, len(toks) - 1, [], True)
    return fx


# ------------------------------------------------------------------------------------------------ expressions

ASSIGN_OPS = {"=", "+=", "-=", "*=", "/=", "^=", ".=", ".+=", ".-=", ".*=", "./="}
COMPARE = {"==", "!=", "<", ">", "<=", ">=", "===", "!==", "<:", ">:", "in", "isa", "≈", "≤", "≥", "≠", "∈", "∉",
           ".==", ".<", ".>"}
PLUS = {"+", "-", "|", "⊻", ".+", ".-", "±", "∓"}
TIMES = {"*", "/", "\\", "%", "&", "⋅", "×", "÷", ".*", "./"}


class Parser:
    def __init__(self, toks, a, b):
        self.t = toks
        self.i = a
        self.b = b

    # -- helpers
    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < self.b else Tok("eof", "", self.t[min(j, len(self.t) - 1)].line, True)

    def at(self, kind, text=None):
        p = self.peek()
        return p.kind == kind and (text is None or p.text == text)

    def at_op(self, *texts):
        p = self.peek()
        return p.kind == "op" and p.text in texts

    def next(self):
        t = self.peek()
        self.i += 1
        return t

    def expect_op(self, text):
        t = self.next()
        if not (t.kind == "op" and t.text == text):
            raise JuliaParseError(f"expected {text!r}, got {t.text!r}", t.line)
        return t

    def expect_kw(self, text):
        t = self.next()
        if not (t.kind == "kw" and t.text == text):
            raise JuliaParseError(f"expected {text!r}, got {t.text!r}", t.line)
        return t

    def skip_nl(self):
        while self.at("nl") or self.at_op(";"):
            self.i += 1

    def skip_newlines_only(self):
        while self.at("nl"):
            self.i += 1

    # -- blocks
    def block(self, stop=("end",)):
        stmts = []
        self.skip_nl()
        while not (self.peek().kind == "kw" and self.peek().text in stop) and not self.at("eof"):
            stmts.append(self.statement())
            if not (self.at("nl") or self.at_op(";") or (self.peek().kind == "kw" and self.peek().text in stop)
                    or self.at("eof")):
                raise JuliaParseError(f"unexpected {self.peek().text!r}", self.peek().line)
            self.skip_nl()
        return N("block", stmts, line=stmts[0].line if stmts else 0)

    def statement(self):
        t = self.peek()
        if t.kind == "kw":
            if t.text == "return":
                self.next()
                if self.at("nl") or self.at_op(";") or self.at("eof") or (self.at("kw") and
                                                                         self.peek().text == "end"):
                    return N("return", None, line=t.line)
                return N("return", self.tuple_expr(), line=t.line)
            if t.text in ("local", "global"):
                self.next()
                return N(t.text, self.assignment(), line=t.line)
            if t.text == "const":
                self.next()
                return N("const", self.assignment(), line=t.line)
            if t.text in ("break", "continue"):
                self.next()
                return N(t.text, line=t.line)
        return self.assignment()

    def assignment(self):
        lhs = self.tuple_expr()
        p = self.peek()
        if p.kind == "op" and p.text in ASSIGN_OPS:
            self.next()
            self.skip_newlines_only()
            rhs = self.assignment()
            if p.text == "=":
                return N("assign", lhs, rhs, line=p.line)
            return N("opassign", p.text, lhs, rhs, line=p.line)
        return lhs

    def tuple_expr(self):
        first = self.expr()
        if self.at_op(","):
            items = [first]
            while self.at_op(","):
                self.next()
                # a trailing comma before `)` ends the tuple: `(x,)` is a 1-tuple (changed in review round 2: it was
                # a parse failure)
                if self.at("nl") or self.at_op("=") or self.at("eof") or self.at_op(")"):
                    break
                items.append(self.expr())
            return N("tuple", items, line=first.line)
        return first

    def expr(self):
        return self.ternary()

    def ternary(self):
        c = self.or_expr()
        if self.at_op("?"):
            t = self.next()
            self.skip_newlines_only()
            a = self.ternary()
            self.skip_newlines_only()
            self.expect_op(":")
            self.skip_newlines_only()
            b = self.ternary()
            return N("if", c, N("block", [a]), [], N("block", [b]), line=t.line)
        if self.at_op("->"):
            t = self.next()
            body = self.ternary()
            return N("lambda", c, body, line=t.line)
        return c

    def or_expr(self):
        a = self.and_expr()
        while self.at_op("||"):
            t = self.next()
            self.skip_newlines_only()
            a = N("or", a, self.and_expr(), line=t.line)
        return a

    def and_expr(self):
        a = self.comparison()
        while self.at_op("&&"):
            t = self.next()
            self.skip_newlines_only()
            a = N("and", a, self.comparison(), line=t.line)
        return a

    def comparison(self):
        a = self.pipe()
        ops, items = [], [a]
        while True:
            p = self.peek()
            if (p.kind == "op" and p.text in COMPARE) or (p.kind == "kw" and p.text in ("in", "isa")):
                self.next()
                self.skip_newlines_only()
                ops.append(p.text)
                items.append(self.pipe())
            else:
                break
        if ops:
            return N("compare", ops, items, line=a.line)
        return a

    def pipe(self):
        a = self.range_expr()
        while self.at_op("|>"):
            t = self.next()
            a = N("call", self.range_expr(), [a], [], line=t.line)
        return a

    def range_expr(self):
        a = self.plus()
        # a range colon has no space before it (`1:3`); a ternary colon has spaces around it (`c ? a : b`)
        if self.at_op(":") and not self.peek().ws:
            t = self.next()
            b = self.plus()
            return N("range", a, b, line=t.line)
        return a

    def plus(self):
        a = self.times()
        while True:
            p = self.peek()
            if p.kind == "op" and p.text in PLUS:
                # `[a -b]` style whitespace sensitivity is not read: a binary operator always
                self.next()
                self.skip_newlines_only()
                a = N("binop", p.text, a, self.times(), line=p.line)
            else:
                return a

    def times(self):
        a = self.fraction()
        while True:
            p = self.peek()
            if p.kind == "op" and p.text in TIMES:
                self.next()
                self.skip_newlines_only()
                a = N("binop", p.text, a, self.fraction(), line=p.line)
            else:
                return a

    def fraction(self):
        """`//` binds tighter than `*` and `/` and looser than the bitshifts (Julia manual, Operator Precedence:
        Fractions), left associative: `x * 1//2` is x * (1//2), `x / 4//2` is x / (4//2). Changed in review round 2:
        `//` was read at the level of `*`, so these refused as '// of non-literals' (never a wrong value: `//`
        reads only integer literals)."""
        a = self.shift()
        while self.at_op("//"):
            p = self.next()
            self.skip_newlines_only()
            a = N("binop", p.text, a, self.shift(), line=p.line)
        return a

    def shift(self):
        a = self.unary()
        while self.at_op("<<", ">>", ">>>"):
            p = self.next()
            a = N("binop", p.text, a, self.unary(), line=p.line)
        return a

    def unary(self):
        p = self.peek()
        if p.kind == "op" and p.text in ("-", "+", "!", "√", "∛", "~"):
            self.next()
            q, r = self.peek(), self.peek(1)
            if (p.text in ("√", "∛") and q.kind == "num" and not r.ws
                    and (r.kind == "id" or (r.kind == "op" and r.text == "("))):
                # Julia reads `√2x` as (√2) * x (a literal coefficient binds looser than a unary operator); not read
                raise JuliaParseError(f"{p.text} before a juxtaposed literal coefficient", p.line)
            operand = self.unary()
            if p.text == "-" and operand.kind == "num":
                return N("num", "-" + operand.args[0], line=p.line)
            return N("unop", p.text, operand, line=p.line)
        return self.power()

    def power(self):
        a = self.juxt()
        if self.at_op("^", ".^"):
            p = self.next()
            # right associative; the exponent may carry a unary minus (x^-1)
            if self.at_op("-", "+"):
                s = self.next()
                e = self.power_operand()
                if e.kind == "num" and s.text == "-":
                    e = N("num", "-" + e.args[0], line=s.line)
                else:
                    e = N("unop", s.text, e, line=s.line)
            else:
                e = self.power_operand()
            if self.at_op("^", ".^"):
                raise JuliaParseError("chained power", p.line)
            return N("binop", p.text, a, e, line=p.line)
        return a

    def power_operand(self):
        return self.juxt()

    def juxt(self):
        """A numeric literal coefficient (`2x`, `0.5(a + b)`). Julia gives it the precedence of a unary operator
        with respect to `^`: `2x^3` is 2 * (x^3) and `2(x - 1)^2` is 2 * ((x - 1)^2), so the factor after the
        literal is read at power level."""
        a = self.typeassert()
        if a.kind == "num":
            p = self.peek()
            if not p.ws and (p.kind == "id" or (p.kind == "op" and p.text == "(")):
                b = self.power()
                return N("binop", "*", a, b, line=a.line)
        return a

    def typeassert(self):
        a = self.postfix(self.primary())
        while self.at_op("::"):
            t = self.next()
            ty = self.postfix(self.primary())
            a = N("typeassert", a, ty, line=t.line)
        return a

    def postfix(self, a):
        while True:
            p = self.peek()
            if p.kind == "op" and p.text == "(" and not p.ws and a.kind == "num":
                return a          # `2(x + y)` is a literal coefficient (juxt), not a call
            if p.kind == "op" and p.text == "(" and not p.ws:
                self.next()
                args, kws = self.call_args(")")
                a = N("call", a, args, kws, line=p.line)
            elif p.kind == "op" and p.text == "[" and not p.ws:
                self.next()
                args, kws = self.call_args("]")
                if kws:
                    raise JuliaParseError("keyword in index", p.line)
                a = N("index", a, args, line=p.line)
            elif p.kind == "op" and p.text == "{" and not p.ws:
                self.next()
                args, _ = self.call_args("}")
                a = N("curly", a, args, line=p.line)
            elif p.kind == "op" and p.text == "." and not p.ws:
                self.next()
                q = self.peek()
                if q.kind == "op" and q.text == "(":
                    self.next()
                    args, kws = self.call_args(")")
                    a = N("bcall", a, args, kws, line=p.line)
                elif q.kind in ("id", "kw"):
                    self.next()
                    a = N("field", a, q.text, line=p.line)
                else:
                    raise JuliaParseError("bad field access", p.line)
            elif p.kind == "op" and p.text == "'" and not p.ws:
                self.next()
                a = N("adjoint", a, line=p.line)
            elif p.kind == "op" and p.text == "..." :
                self.next()
                a = N("splat", a, line=p.line)
            else:
                return a

    def skip_generator(self, close):
        """Skip a generator's `for ...` clauses up to (not past) the bracket `close` that ends it."""
        depth = 0
        while True:
            p = self.peek()
            if p.kind == "eof":
                raise JuliaParseError("generator not closed", p.line)
            if p.kind == "op" and p.text in ("(", "[", "{"):
                depth += 1
            elif p.kind == "op" and p.text in (")", "]", "}"):
                if depth == 0:
                    if p.text != close:
                        raise JuliaParseError("generator not closed", p.line)
                    return
                depth -= 1
            self.i += 1

    def call_args(self, close):
        args, kws = [], []
        in_kw = False
        self.skip_newlines_only()
        while not self.at_op(close):
            if self.at_op(";"):
                self.next()
                in_kw = True
                self.skip_newlines_only()
                continue
            e = self.expr()
            if self.at_op("="):
                self.next()
                v = self.expr()
                if e.kind != "id":
                    raise JuliaParseError("bad keyword argument", e.line)
                kws.append((e.args[0], v))
            elif self.at("kw", "for"):
                # a generator `f(x for x in v)`: kept as a comprehension node so the reader records 'loop' (R0.4)
                self.skip_generator(close)
                args.append(N("comprehension", e, N("block", [], line=e.line), line=e.line))
            elif in_kw:
                kws.append((e.args[0] if e.kind == "id" else None, e))
            else:
                args.append(e)
            self.skip_newlines_only()
            if self.at_op(","):
                self.next()
                self.skip_newlines_only()
            elif not self.at_op(close) and not self.at_op(";"):
                raise JuliaParseError(f"expected , or {close}, got {self.peek().text!r}", self.peek().line)
        self.next()
        return args, kws

    # -- v4 A5 [parse:namedtuple]: NamedTuple syntax. Node: N("ntuple", [(name, value), ...]); a splat item is
    # (None, the splat node), which the reader refuses. Julia's rules: `(a = x, ...)` with a comma is a NamedTuple
    # and every element must be `name = value`; after `(;` an element may also be a bare name (shorthand for
    # `name = name`) or a splat; a repeated field name is a syntax error.
    def try_named_tuple(self, t):
        """After `(`: a NamedTuple `(a = x, ...)` if the text is `name = value ,`; else None, position unchanged."""
        p, q = self.peek(), self.peek(1)
        if not (p.kind == "id" and q.kind == "op" and q.text == "="):
            return None
        start = self.i
        try:
            self.next()
            self.next()
            self.skip_newlines_only()
            value = self.expr()
            self.skip_newlines_only()
        except JuliaParseError:
            self.i = start
            return None
        if not self.at_op(","):
            self.i = start           # `(a = x)` is an assignment; `(a = b = c)` a chain: read as before
            return None
        return self.named_tuple([(p.text, value)], t, shorthand=False)

    def named_tuple(self, items, t, shorthand=True):
        """The rest of a NamedTuple up to `)`: items read so far, `t` the `(` token."""
        while True:
            self.skip_newlines_only()
            if self.at_op(","):
                self.next()
                self.skip_newlines_only()
            if self.at_op(")"):
                self.next()
                break
            p, q = self.peek(), self.peek(1)
            if p.kind == "id" and q.kind == "op" and q.text == "=":
                self.next()
                self.next()
                self.skip_newlines_only()
                items.append((p.text, self.expr()))
            else:
                e = self.expr()
                if e.kind == "splat" and shorthand:
                    items.append((None, e))
                elif e.kind == "id" and shorthand:
                    items.append((e.args[0], e))
                else:
                    raise JuliaParseError("named tuple element", e.line)
            self.skip_newlines_only()
            if not (self.at_op(",") or self.at_op(")")):
                raise JuliaParseError(f"named tuple: expected , or ), got {self.peek().text!r}", self.peek().line)
        names = [n for n, _ in items if n is not None]
        if len(names) != len(set(names)):
            raise JuliaParseError("named tuple with a repeated field name", t.line)
        return N("ntuple", items, line=t.line)

    def primary(self):
        t = self.next()
        k = t.kind
        if k == "num":
            return N("num", t.text, line=t.line)
        if k == "id":
            return N("id", t.text, line=t.line)
        if k in ("str", "chr"):
            return N("str", t.text, line=t.line)
        if k == "macro":
            return self.macrocall(t)
        if k == "op":
            if t.text == "(":
                self.skip_newlines_only()
                if self.at_op(")"):
                    self.next()
                    return N("tuple", [], line=t.line)
                if self.at_op(";"):
                    # v4 A5: `(; a, b = x)` (a NamedTuple, or a by-name destructuring target)
                    self.next()
                    return self.named_tuple([], t)
                nt = self.try_named_tuple(t)
                if nt is not None:
                    return nt
                first = self.assignment()
                self.skip_newlines_only()
                if self.at_op(","):
                    items = [first]
                    while self.at_op(","):
                        self.next()
                        self.skip_newlines_only()
                        if self.at_op(")"):
                            break
                        items.append(self.expr())
                        self.skip_newlines_only()
                    self.expect_op(")")
                    return N("tuple", items, line=t.line)
                if self.at_op(";"):
                    stmts = [first]
                    while self.at_op(";"):
                        self.next()
                        self.skip_newlines_only()
                        if self.at_op(")"):
                            break
                        stmts.append(self.assignment())
                    self.expect_op(")")
                    return N("block", stmts, line=t.line)
                if self.at("kw", "for"):
                    self.skip_generator(")")
                    self.expect_op(")")
                    return N("comprehension", first, N("block", [], line=t.line), line=t.line)
                self.expect_op(")")
                return N("paren", first, line=t.line)
            if t.text == "[":
                self.skip_newlines_only()
                items = []
                while not self.at_op("]"):
                    e = self.expr()
                    if self.at("kw", "for"):
                        self.next()
                        rest = self.expr()
                        while not self.at_op("]"):
                            self.next()
                        self.next()
                        return N("comprehension", e, rest, line=t.line)
                    items.append(e)
                    self.skip_newlines_only()
                    if self.at_op(",") or self.at_op(";"):
                        self.next()
                        self.skip_newlines_only()
                    elif not self.at_op("]"):
                        raise JuliaParseError("matrix literal", t.line)
                self.next()
                return N("vect", items, line=t.line)
            if t.text == ":" and self.peek().kind in ("id", "kw") and not self.peek().ws:
                s = self.next()
                return N("symbol", s.text, line=t.line)
        if k == "kw":
            w = t.text
            if w in ("true", "false"):
                return N("bool", w == "true", line=t.line)
            if w == "return":
                # `cond && return x`: a return in expression position (the reader refuses the branch)
                if self.at("nl") or self.at("eof") or self.at_op(";", ")") or self.at("kw", "end"):
                    return N("return", None, line=t.line)
                return N("return", self.expr(), line=t.line)
            if w == "begin":
                b = self.block()
                self.expect_kw("end")
                return b
            if w == "let":
                binds = []
                while not (self.at("nl") or self.at_op(";")):
                    # one binding `x = expr` (not a tuple: `let a = 1, b = 2` is two bindings)
                    e = self.expr()
                    if self.at_op("="):
                        q = self.next()
                        self.skip_newlines_only()
                        e = N("assign", e, self.expr(), line=q.line)
                    binds.append(e)
                    if self.at_op(","):
                        self.next()
                    else:
                        break
                body = self.block()
                self.expect_kw("end")
                return N("let", binds, body, line=t.line)
            if w == "if":
                cond = self.expr()
                then = self.block(("elseif", "else", "end"))
                elifs, els = [], None
                while self.at("kw", "elseif"):
                    self.next()
                    c2 = self.expr()
                    elifs.append((c2, self.block(("elseif", "else", "end"))))
                if self.at("kw", "else"):
                    self.next()
                    els = self.block()
                self.expect_kw("end")
                return N("if", cond, then, elifs, els, line=t.line)
            if w in ("for", "while"):
                head = self.expr() if w == "while" else self.tuple_expr()
                body = self.block()
                self.expect_kw("end")
                return N(w, head, body, line=t.line)
            if w == "function":
                # nested or anonymous function: kept, the reader refuses it
                j = self.i
                e = match_end(self.t, j - 1)
                self.i = e
                return N("innerfunction", line=t.line)
            if w == "try":
                e = match_end(self.t, self.i - 1)
                self.i = e
                return N("try", line=t.line)
        raise JuliaParseError(f"unexpected {t.text!r}", t.line)

    def macrocall(self, t):
        name = t.text
        p = self.peek()
        if p.kind == "op" and p.text == "(" and not p.ws:
            self.next()
            args, kws = self.call_args(")")
            return N("macrocall", name, args, line=t.line)
        if self.at("nl") or self.at("eof") or self.at_op(")", "]", ",", ";"):
            return N("macrocall", name, [], line=t.line)
        arg = self.assignment()
        return N("macrocall", name, [arg], line=t.line)


def parse_body(fd: FuncDef) -> Node:
    """AST of a function's body (a block; the one-line form gives a one-statement block)."""
    a, b = fd.body_range
    p = Parser(fd.toks, a, b)
    if fd.oneline:
        p.skip_newlines_only()
        e = p.assignment()
        p.skip_nl()
        if p.i < b:
            raise JuliaParseError("trailing tokens after one-line definition", p.peek().line)
        return N("block", [e], line=e.line)
    blk = p.block(stop=())
    if p.i < b:
        raise JuliaParseError(f"unexpected {p.peek().text!r}", p.peek().line)
    return blk


def walk_nodes(node):
    """Every Node under node (pre-order), including node."""
    stack = [node]
    while stack:
        x = stack.pop()
        if isinstance(x, Node):
            yield x
            stack.extend(reversed(x.args))
        elif isinstance(x, (list, tuple)):
            stack.extend(reversed(x))
