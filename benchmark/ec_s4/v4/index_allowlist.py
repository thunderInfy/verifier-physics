"""EC s4 reader v4, the reader-wide index rule IX, an allowlist (entry
benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md, generalising A2's condition (viii) of amendment
20261211T212426Z).

A non-literal index `x[n]` in a read function is admitted only if (a) n is a parameter declared with an Integer type
(the reader's own C3, Scanner.scan, unchanged and not re-checked here) and (b) every occurrence of n in the function's
body is a READ: an `id` node reached from the body's root through the positions listed in READS only, the body
parses, no part of it is dropped by the parser (a nested function or a try block keeps no tokens), and every `id`
token spelled n in the body is such a node. Anything else is a failure with a named cause. The rule lists what is
good; it does not list bad binding forms.

  failures(J, fd, body=None) -> [{"cls", "why", "where"}]
      J: the caller's ec_jl module (the reader's parser); body: J.parse_body(fd) when the caller has it.
      Nodes are walked by duck typing (anything with .kind and .args), so the module holds no reader state.

Used by svector_ctor.py twice: as A2's condition (viii) (A2 active) and reader-wide (A2 inactive).
"""
from __future__ import annotations

ANNOT_MACROS = {"inline", "inbounds", "propagate_inbounds", "noinline", "boundscheck"}   # ec_reader.ANNOT_MACROS
LEAVES = {"id", "num", "str", "bool", "symbol"}
DROPPED = {"innerfunction", "try"}       # the parser keeps no tokens of these: an index inside is invisible

# classes of a failure (the entry, part 2)
BIND, SCOPE, MACRO, UNMOD, TOKEN, PARSE = "binding", "scope", "macro", "unmodelled", "token", "parse"
PHRASE = {BIND: "rebound in the body", SCOPE: "in a nested scope", MACRO: "inside a macro the rule does not read "
          "through", UNMOD: "in a position the rule does not model", TOKEN: "in a token the parser does not keep"}
BINDING_KINDS = {"local", "global", "const"}
SCOPE_KINDS = {"let", "for", "while", "comprehension", "lambda"}


def reads(nd):
    """The READ positions of node nd (the allowlist): its children whose `id` nodes are reads, and the other
    children, each with the class of a failure for an occurrence inside it. Returns (read_children, [(child, cls,
    what)])."""
    k, a = nd.kind, nd.args
    if k in LEAVES:
        return [], []
    if k == "block":
        return list(a[0]), []
    if k == "paren":
        return [a[0]], []
    if k in ("tuple", "vect"):
        return list(a[0]), []
    if k == "return":
        return ([a[0]] if a[0] is not None else []), []
    if k == "assign":
        return [a[1]], [(a[0], BIND, "assign target")]
    if k == "opassign":
        return [a[2]], [(a[1], BIND, f"{a[0]} target")]
    if k == "binop":
        return [a[1], a[2]], []
    if k == "unop":
        return [a[1]], []
    if k == "range":
        return [a[0], a[1]], []
    if k == "call":
        return list(a[1]), [(a[0], UNMOD, "callee")] + [(v, UNMOD, "keyword argument") for _, v in a[2]]
    if k == "index":
        return [a[0]] + list(a[1]), []
    if k == "field":
        return [a[0]], []
    if k == "typeassert":
        return [a[0]], [(a[1], UNMOD, "type annotation")]
    if k == "compare":
        return list(a[1]), []
    if k in ("and", "or"):
        return [a[0], a[1]], []
    if k == "if":
        cond, then, elifs, els = a
        out = [cond, then] + [x for c, b in elifs for x in (c, b)] + ([els] if els is not None else [])
        return out, []
    if k == "macrocall":
        name, args = a
        if name in ANNOT_MACROS and len(args) == 1:
            return [args[0]], []
        return [], [(x, MACRO, f"macro @{name}") for x in args]
    if k == "ntuple":
        return [v for _, v in a[0]], []
    if k in BINDING_KINDS:
        return [], [(x, BIND, k) for x in a if _node(x)]
    if k in SCOPE_KINDS:
        return [], [(nd, SCOPE, k)]
    return [], [(nd, UNMOD, k)]


def _node(x):
    return hasattr(x, "kind") and hasattr(x, "args")


def walk(node):
    """Every node under node (pre-order), including node (as ec_jl.walk_nodes, by duck typing)."""
    stack = [node]
    while stack:
        x = stack.pop()
        if _node(x):
            yield x
            stack.extend(reversed(x.args))
        elif isinstance(x, (list, tuple)):
            stack.extend(reversed(x))


def _occurrences(nd, n):
    return [x for x in walk(nd) if x.kind == "id" and x.args[0] == n]


def classify(body, n):
    """(the number of `id` nodes named n that are reads, [(cls, what, line)] for every other `id` node named n)."""
    n_reads, bad = 0, []
    stack = [body]
    while stack:
        nd = stack.pop()
        if nd.kind == "id":
            n_reads += nd.args[0] == n
            continue
        ok, other = reads(nd)
        for child, cls, what in other:
            for x in _occurrences(child, n):
                bad.append((cls, what, x.line or nd.line))
        stack.extend(reversed([c for c in ok if _node(c)]))
    return n_reads, bad


def failures(J, fd, body=None) -> list:
    where0 = fd.loc
    if body is None:
        try:
            body = J.parse_body(fd)
        except J.JuliaParseError as e:
            return [{"cls": PARSE, "why": f"the function does not parse ({e})", "where": where0}]
    out = []
    nodes = list(walk(body))
    for nd in nodes:
        if nd.kind in DROPPED:
            out.append({"cls": TOKEN, "why": f"a {'nested function' if nd.kind == 'innerfunction' else 'try block'} "
                                             f"the parser keeps no tokens of ({nd.kind} at {fd.file}:{nd.line})",
                        "where": f"{fd.file}:{nd.line}"})
            break
    names = sorted({ix.args[0] for nd in nodes if nd.kind == "index" for ix in nd.args[1] if ix.kind == "id"})
    a, b = fd.body_range
    toks = fd.toks[a:b]
    for n in names:
        n_reads, bad = classify(body, n)
        if bad:
            cls, what, line = bad[0]
            where = f"{fd.file}:{line or fd.line}"
            out.append({"cls": cls, "why": f"index name {n} {PHRASE[cls]} ({what} at {where})", "where": where})
            continue
        spelled = [t for t in toks if t.kind == "id" and t.text == n]
        if len(spelled) > n_reads:
            extra = spelled[-1].line
            where = f"{fd.file}:{extra}"
            out.append({"cls": TOKEN, "why": f"index name {n} {PHRASE[TOKEN]} ({len(spelled)} tokens, {n_reads} "
                                             f"reads, at {where})", "where": where})
    return out
