"""A plain rendering of the Lean statements lean_cert writes, for a human reader: hypotheses, conclusion, the scheme
and the claims each belongs to. Generated, untrusted: it is evidence for the reader, not a proof, and next to each
rendering stands the exact Lean text that the kernel checks.

The statement text is parsed back (`parse`, a small reader for the fragment lean_cert emits: binders, implication,
conjunction, negation, relations, arithmetic, application, `fun`, type ascriptions) and printed with fewer
brackets. `lean_tokens(parse(s))` gives back the tokens of s, so the parse keeps every symbol of the statement; the
plain form then changes notation only (the list is in LEGEND)."""

from __future__ import annotations

import re

TOKEN = re.compile(r"\s*(=>|⁻¹|[()\[\],:→∧∨¬≤≥≠<=+\-*/^∀]|\d+|[^\s()\[\],:→∧∨¬≤≥≠<=+\-*/^∀⁻]+)")
# operator -> (precedence, associativity), Lean's: → 25 right, ∨ 30, ∧ 35, relations 50, + - 65, * / 70, ^ 75 right
BIN = {"→": (25, "r"), "∨": (30, "r"), "∧": (35, "r"), "=": (50, "n"), "≤": (50, "n"), "<": (50, "n"),
       "≥": (50, "n"), "≠": (50, "n"), "+": (65, "l"), "-": (65, "l"), "*": (70, "l"), "/": (70, "l"), "^": (75, "r")}
NOT_ATOM = set(BIN) | {")", "]", ",", ":", "=>", "⁻¹", "∀", "fun", "¬"}
# the cell states of a scalar scheme (lean_cert.SLOTS, and `q` of the consistency statement): q0 0 is u_j
STATE = {"q": "u", "q0": "u_j", "qm1": "u_{j-1}", "qp1": "u_{j+1}", "qm2": "u_{j-2}", "qp2": "u_{j+2}"}
SCALAR = ("bin", "→", ("app", ("id", "Fin"), [("num", "1")]), ("id", "ℝ"))
PREDICATES = {
    "Conserves D g": "on every periodic grid whose cells all lie in D, the changes g(u_{j-2}, ..., u_{j+2}) = "
                     "H - u_j sum to 0 over the cells (PhysVerify.Scheme.Conserves)",
    "MonotoneOn3 C H": "H(u_{j-1}, u_j, u_{j+1}) is non-decreasing in each argument on the states satisfying C "
                       "(PhysVerify.Scheme.MonotoneOn3)",
    "NonnegComb H": "H is a combination of its five stencil values with non-negative weights",
    "TVD H": "one step of H never increases the total variation, on any periodic grid",
    "LocalMaxPrinciple H": "H lies between any bounds of its stencil values",
    "MonotoneVec H": "H is non-decreasing in every stencil value"}
LEGEND = """How to read an entry. The heading names the theorem; then the scheme, the check whose exact verdict the
theorem would certify, the guarantee label certify gives that check when the kernel accepts every theorem of its
group (the check's own caveats kept), and the named claims of the scheme whose rows in
the relation table (physverify/schemes/claims.py) read that check. "Statement" is the plain form; "Lean" is the text
the kernel is given, which is what counts. The generator runs no Lean: nothing here says whether the kernel accepted
a statement (`python -m physverify.schemes --lean` on the scheme rows does that).

The plain form only changes notation: type ascriptions are dropped ((1 : ℝ) is 1), brackets that the precedence of
the operators makes redundant are dropped, Real.sqrt is sqrt, (-1)*x is -x, * is ·, a `fun` applied to arguments is
applied ((fun q => True) u is True), hypotheses that are True are dropped, the namespaces PhysVerify.Scheme. and
PhysVerify. are dropped, and the cell states of a scalar scheme are named by their cell: qm2 0, qm1 0, q0 0, qp1 0,
qp2 0 (vectors of one component, Fin 1 → ℝ) are u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}, and q 0 is u. A variable
v_x of a per-cell statement is x: there lam is dt/dx and w_m1, w_0, w_p1 stand for lam·u_{j-1}, lam·u_j,
lam·u_{j+1} (checks._scaled). A name is renamed only where its new name is no other name of the statement, and a
`fun` is applied only where no name of an argument would be captured by a binder of its body. A theorem ending in _sqrt says that every square-root argument of its companion is >= 0
on the companion's domain (Lean's sqrt is 0 below 0, so the companion alone could say less than it seems).

Generated, untrusted: this rendering is evidence for a human reader, not a proof."""


def tokens(text: str) -> list[str]:
    out, i = [], 0
    while i < len(text.rstrip()):
        m = TOKEN.match(text, i)
        if not m:
            raise ValueError(f"cannot read the statement at {text[i:i + 20]!r}")
        out.append(m.group(1))
        i = m.end()
    return out


class _Reader:
    """Recursive descent over the token list (a class for the cursor it carries)."""

    def __init__(self, toks: list[str]):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want is not None and tok != want):
            raise ValueError(f"expected {want!r} at token {self.i}, found {tok!r}")
        self.i += 1
        return tok

    def expr(self, min_prec=0):
        tok = self.peek()
        if tok == "∀":
            return self.forall()
        if tok == "fun":
            return self.fun()
        if tok == "¬":
            self.take()
            lhs = ("not", self.expr(40))
        elif tok == "-":
            self.take()
            lhs = ("neg", self.expr(75))
        else:
            lhs = self.app()
        while self.peek() in BIN and BIN[self.peek()][0] >= min_prec:
            op = self.take()
            p, assoc = BIN[op]
            lhs = ("bin", op, lhs, self.expr(p if assoc == "r" else p + 1))
        return lhs

    def names(self, stop):
        out = []
        while self.peek() != stop:
            out.append(self.take())
        self.take(stop)
        return out

    def forall(self):
        self.take("∀")
        groups = []
        while self.peek() != ",":
            if self.peek() == "[":
                self.take()
                groups.append(("[", self.expr(), None))
                self.take("]")
            elif self.peek() == "(":
                self.take()
                names = self.names(":")
                groups.append(("(", names, self.expr()))
                self.take(")")
            else:
                names = self.names(":")
                groups.append(("", names, self.expr()))
        self.take(",")
        return ("forall", groups, self.expr())

    def fun(self):
        self.take("fun")
        names = self.names(":")
        typ = self.expr()
        self.take("=>")
        return ("fun", names, typ, self.expr())

    def app(self):
        head = self.atom()
        args = []
        while self.peek() is not None and self.peek() not in NOT_ATOM:
            args.append(self.atom())
        return ("app", head, args) if args else head

    def atom(self):
        tok = self.take()
        if tok == "(":
            x = self.expr()
            if self.peek() == ":":
                self.take()
                x = ("ascr", x, self.expr())
            else:
                x = ("paren", x)
            self.take(")")
        elif tok in NOT_ATOM:
            raise ValueError(f"unexpected {tok!r} at token {self.i - 1}")
        else:
            x = ("num", tok) if tok.isdigit() else ("id", tok)
        while self.peek() == "⁻¹":
            self.take()
            x = ("inv", x)
        return x


def parse(text: str):
    r = _Reader(tokens(text))
    tree = r.expr()
    if r.peek() is not None:
        raise ValueError(f"unread tokens from {r.i}: {r.t[r.i:r.i + 5]}")
    return tree


def lean_tokens(n) -> list[str]:
    """The tokens of the Lean text of a parse tree (parse(s) gives back the tokens of s)."""
    k, a = n[0], n[1:]
    if k in ("id", "num"):
        return [a[0]]
    if k == "paren":
        return ["(", *lean_tokens(a[0]), ")"]
    if k == "ascr":
        return ["(", *lean_tokens(a[0]), ":", *lean_tokens(a[1]), ")"]
    if k == "app":
        return lean_tokens(a[0]) + [t for x in a[1] for t in lean_tokens(x)]
    if k == "bin":
        return [*lean_tokens(a[1]), a[0], *lean_tokens(a[2])]
    if k in ("not", "neg"):
        return [{"not": "¬", "neg": "-"}[k], *lean_tokens(a[0])]
    if k == "inv":
        return [*lean_tokens(a[0]), "⁻¹"]
    if k == "fun":
        return ["fun", *a[0], ":", *lean_tokens(a[1]), "=>", *lean_tokens(a[2])]
    out = ["∀"]
    for br, names, typ in a[0]:
        if br == "[":
            out += ["[", *lean_tokens(names), "]"]
        else:
            body = [*names, ":", *lean_tokens(typ)]
            out += ["(", *body, ")"] if br == "(" else body
    return out + [",", *lean_tokens(a[1])]


def _subst(n, env: dict):
    """n with the variables of env replaced (a binder that shadows one stops it below)."""
    if not env:
        return n
    k = n[0]
    if k == "id":
        return env.get(n[1], n)
    if k == "num":
        return n
    if k == "fun":
        inner = {v: x for v, x in env.items() if v not in n[1]}
        return ("fun", n[1], n[2], _subst(n[3], inner))
    if k == "forall":
        bound = {v for br, names, _ in n[1] if br != "[" for v in names}
        return ("forall", n[1], _subst(n[2], {v: x for v, x in env.items() if v not in bound}))
    if k == "app":
        return ("app", _subst(n[1], env), [_subst(x, env) for x in n[2]])
    if k == "bin":
        return ("bin", n[1], _subst(n[2], env), _subst(n[3], env))
    return (k, *(_subst(x, env) if isinstance(x, tuple) else x for x in n[1:]))


def _ids(n, out: set) -> set:
    """Every name in the tree: variables, binders, function names."""
    if isinstance(n, tuple):
        if n[0] == "id":
            out.add(n[1])
        out |= _bound(n, set(), deep=False)
        for x in n[1:]:
            for y in (x if isinstance(x, list) else [x]):
                if isinstance(y, tuple):
                    _ids(y, out)
    return out


def _bound(n, out: set, deep: bool = True) -> set:
    """The names a binder in the tree binds (only at its root if not deep)."""
    if isinstance(n, tuple):
        if n[0] == "forall":
            out |= {v for br, names, _ in n[1] if br != "[" for v in names}
        if n[0] == "fun":
            out |= set(n[1])
        for x in n[1:] if deep else ():
            for y in (x if isinstance(x, list) else [x]):
                if isinstance(y, tuple):
                    _bound(y, out)
    return out


def context(tree) -> dict:
    """What the plain form renames in this statement: `scalar`, the names bound with type Fin 1 → ℝ, and `ren`, name
    -> shown name: a scalar cell state by its cell (STATE), v_x as x, each only if the shown name is no other name
    of the statement and no other rename's (so two names never print alike)."""
    ids, scalar, ren = _ids(tree, set()), _scalar_names(tree, set()), {}
    wanted = [(s, STATE[s]) for s in sorted(scalar) if s in STATE]
    wanted += [(s, s[2:]) for s in sorted(ids) if s.startswith("v_") and len(s) > 2]
    for s, shown in wanted:
        if shown not in ids and shown not in ren.values():
            ren[s] = shown
    return {"scalar": scalar, "ren": ren}


NONE = {"scalar": set(), "ren": {}}


def clean(n, ctx: dict = NONE):
    """The plain form's tree: no brackets or ascriptions, a `fun` applied to its arguments replaced by its body with
    the arguments put in (before anything is renamed, and not where a name in an argument would be captured by a
    binder of the body), (-1)*x as -x, a renamed scalar cell state applied to 0 as its shown name."""
    k = n[0]
    if k in ("paren", "ascr"):
        return clean(n[1], ctx)
    if k == "app":
        head = n[1]
        while head[0] == "paren":
            head = head[1]
        if head[0] == "fun" and len(n[2]) == len(head[1]):
            free = set().union(*(_ids(x, set()) for x in n[2]))
            if not free & _bound(head[3], set()):
                return clean(_subst(head[3], dict(zip(head[1], n[2]))), ctx)
        head, args = clean(n[1], ctx), [clean(x, ctx) for x in n[2]]
        if head[0] == "id" and head[1] in ctx["scalar"] and head[1] in ctx["ren"] and args == [("num", "0")]:
            return head
        return ("app", head, args)
    if k == "bin":
        a, b = clean(n[2], ctx), clean(n[3], ctx)
        if n[1] == "*" and a == ("neg", ("num", "1")):
            return ("neg", b)
        return ("bin", n[1], a, b)
    if k in ("not", "neg", "inv"):
        return (k, clean(n[1], ctx))
    if k == "fun":
        return ("fun", n[1], n[2], clean(n[3], ctx))
    if k == "forall":
        return ("forall", n[1], clean(n[2], ctx))
    return n


def _name(s: str, ctx: dict) -> str:
    if s in ctx["ren"]:
        return ctx["ren"][s]
    return {"Real.sqrt": "sqrt"}.get(s, s.removeprefix("PhysVerify.Scheme.").removeprefix("PhysVerify."))


def show(n, ctx: dict = NONE) -> tuple[str, int]:
    """(text, precedence) of a cleaned tree."""
    k = n[0]

    def wrap(x, p):
        text, q = show(x, ctx)
        return f"({text})" if q < p else text
    if k == "id":
        return _name(n[1], ctx), 100
    if k == "num":
        return n[1], 100
    if k == "neg":
        return "-" + wrap(n[1], 75), 75
    if k == "not":
        return "¬ " + wrap(n[1], 40), 40
    if k == "inv":
        return wrap(n[1], 100) + "⁻¹", 100
    if k == "bin":
        p, assoc = BIN[n[1]]
        if n[1] == "/" and n[2][0] == n[3][0] == "num":
            return f"{n[2][1]}/{n[3][1]}", p                    # a rational literal, ((1 : ℝ) / 3)
        op = {"*": " · ", "^": "^"}.get(n[1], f" {n[1]} ")
        rhs = wrap(n[3], 101 if n[3][0] == "neg" and p >= 65 else p + (assoc != "r"))      # 1 - (-1), not 1 - -1
        return wrap(n[2], p + (assoc != "l")) + op + rhs, p
    if k == "app":
        return f"{wrap(n[1], 100)}({', '.join(show(x, ctx)[0] for x in n[2])})", 100
    if k == "fun":
        return f"({', '.join(_name(v, ctx) for v in n[1])}) ↦ {show(n[3], ctx)[0]}", 0
    return "∀ " + _binders(n[1], ctx) + ", " + show(n[2], ctx)[0], 0


def _binders(groups, ctx: dict) -> str:
    parts = []
    for br, names, typ in groups:
        if br == "[":
            parts.append(f"[{show(clean(names, ctx), ctx)[0]}]")
        elif typ == ("id", "ℝ"):
            parts.append("real " + ", ".join(_name(v, ctx) for v in names))
        elif typ == SCALAR:
            parts.append("states " + ", ".join(_name(v, ctx) for v in names))
        else:
            parts.append(", ".join(names) + " : " + show(clean(typ, ctx), ctx)[0])
    return "; ".join(parts)


def _scalar_names(n, out: set) -> set:
    """The names bound with type Fin 1 → ℝ anywhere in the tree."""
    if isinstance(n, tuple):
        if n[0] == "forall":
            out |= {v for br, names, typ in n[1] if br != "[" and typ == SCALAR for v in names}
        if n[0] == "fun" and n[2] == SCALAR:
            out |= set(n[1])
        for x in n[1:]:
            if isinstance(x, (tuple, list)):
                for y in (x if isinstance(x, list) else [x]):
                    _scalar_names(y, out)
    return out


def outline(n, ctx: dict, depth: int = 0, then: bool = False) -> list[str]:
    """The cleaned tree as indented lines: binders, each hypothesis ('if'), the conclusion ('then' after a
    hypothesis); a conjunction as a list of its parts; a negation as 'it is not the case that:'."""
    pad = "  " * depth
    if n[0] == "forall":
        return [f"{pad}for all {_binders(n[1], ctx)}:"] + outline(n[2], ctx, depth + 1, then)
    if n[0] == "not":
        return [f"{pad}it is not the case that:"] + outline(n[1], ctx, depth + 1)
    if n[0] == "bin" and n[1] == "→":
        rest = outline(n[3], ctx, depth, True)
        return rest if n[2] == ("id", "True") else [f"{pad}if {show(n[2], ctx)[0]}"] + rest
    if n[0] == "bin" and n[1] == "∧":
        parts, x = [], n
        while x[0] == "bin" and x[1] == "∧":
            parts.append(x[2])
            x = x[3]
        out = [f"{pad}{'then ' if then else ''}all of:"]
        for p in parts + [x]:
            sub = outline(p, ctx, depth + 2)
            out += [f"{pad}  - {sub[0].strip()}"] + sub[1:]
        return out
    return [f"{pad}{'then ' if then else ''}{show(n, ctx)[0]}"]


def statement(text: str) -> list[str]:
    """The plain lines of one Lean statement; if the reader cannot parse it, one line saying so (the Lean text is
    printed next to it in any case)."""
    try:
        tree = parse(text)
    except ValueError as ex:
        return [f"(no plain form: {ex})"]
    ctx = context(tree)
    return outline(clean(tree, ctx), ctx)


def render(statements: list[dict]) -> str:
    """The Markdown document: the legend, a count per scheme, then each statement under its scheme."""
    lines = ["# Lean statements of the scheme rows (generated, untrusted)", "", LEGEND, "",
             "Predicates (definitions in lean/PhysVerify/Scheme.lean):", ""]
    lines += [f"- `{k}`: {v}" for k, v in PREDICATES.items()]
    schemes = list(dict.fromkeys(s["scheme"] for s in statements))
    lines += ["", "| scheme | theorems | checks not stated |", "|---|---|---|"]
    for sc in schemes:
        mine = [s for s in statements if s["scheme"] == sc]
        lines.append(f"| {sc} | {sum('theorem' in s for s in mine)} | {sum('not_stated' in s for s in mine)} |")
    for sc in schemes:
        mine = [s for s in statements if s["scheme"] == sc]
        lines += ["", f"## {sc}: {mine[0]['scheme_name']}"]
        for s in mine:
            about = (f"scheme `{sc}`, check `{s['check']}` ({s['status']} in exact Python), label if every theorem "
                     f"of this check's group is accepted: \"{s['label']}\"; bears on: "
                     f"{', '.join(s['claims']) or 'no named claim'}")
            if "not_stated" in s:
                lines += ["", f"- check `{s['check']}` ({s['status']}): no Lean statement: {s['not_stated']}"]
                continue
            lines += ["", f"### {s['theorem']}", "", about, "", "Statement:", "", "```text",
                      *statement(s["statement"]), "```", "", "Lean:", "", "```lean", s["statement"], "```"]
    return "\n".join(lines) + "\n"
