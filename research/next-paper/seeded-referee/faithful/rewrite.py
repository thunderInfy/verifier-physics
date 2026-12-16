"""The faithful items of the seeded-mutant referee study (PREREG.md section 9), by the rules of RULES.md (this
directory; that file is the rule, this is its code).

Deterministic, no network, no LLM, no Lean. Input: the eligible bases, a JSON list of {"id": ..., "statement": ...}.
Output (JSON): the selected items (main and ceiling-pilot: id, base, kind rewrite / unmutated, family, arm, site,
rewritten text), the listed non-applications (no site, claim-invisible, surface change too small, no well-formed text,
proof failed, parse error) and the shortfall. `--obligations` writes the Lean theorems `(base) ↔ (rewrite)` with their
proofs (RULES.md section 5) as (name, statement, proof) items for `../harness/leanrun.py`; this script never runs Lean.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/faithful/rewrite.py --bases bases.json [--failed failed.json]
      [--out items.json] [--obligations obligations.json]
  uv run python research/next-paper/seeded-referee/faithful/rewrite.py --dryrun    # DRYRUN.md's table

failed.json: [{"base": ..., "site_key": ...}], the rewrites whose proof failed (RULES.md section 6). `fixpoint` (a
function, not on the command line) is section 6's loop with the prover passed in and a cache of proof results by
statement.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.dont_write_bytecode = True          # importing the probe and the frozen harness must not write into them
sys.path.insert(0, str(SR / "probe"))
import plant as P  # noqa: E402  (puts the frozen harness's leanterm / structure on sys.path)

T, S = P.T, P.S

SEED_P = "seeded referee plants"
FAMILIES = ("F1", "F2", "F3", "F4", "F5", "F6")
MAIN_N = 100
PILOT_R, PILOT_U = 6, 6
MIN_TOKENS = 3
ATOMIC = ("num", "id", "abs", "asc", "vec")
ORDER = ("<", "≤", ">", "≥")
NEGATE = {"≤": ("<", True), "<": ("≤", True), "≥": ("<", False), ">": ("≤", False)}     # op, swap operands
UNNEGATE = {"<": ("≤", True), "≤": ("<", True), ">": ("≤", False), "≥": ("<", False)}


# ---------------------------------------------------------------- helpers on the parse

def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def kids(t) -> list:
    """Children in a fixed order: binder group types, then the body (the path's indices)."""
    k = t[0]
    if k in ("num", "id"):
        return []
    if k == "app":
        return [t[1], *t[2]]
    if k == "bin":
        return [t[2], t[3]]
    if k == "vec":
        return list(t[1])
    if k == "bind":
        return [ty for _, ty, _ in t[2] if ty is not None] + [t[3]]
    return list(t[1:])


def walk(t, path=(), anc=(), scope=()):
    """(node, path, ancestors, scope) for every node; scope = ((name, type node or None), ...) outermost first."""
    yield t, path, anc, scope
    if t[0] == "bind":
        inner, i = list(scope), 0
        for names, ty, br in t[2]:
            if ty is not None:
                yield from walk(ty, path + (i,), anc + (t,), tuple(inner))
                i += 1
            if br != "[":
                inner += [(n, ty) for n in names]
        yield from walk(t[3], path + (i,), anc + (t,), tuple(inner))
        return
    for i, c in enumerate(kids(t)):
        yield from walk(c, path + (i,), anc + (t,), scope)


def short(name: str) -> str:
    for pre in ("PhysVerify.Scheme.", "Scheme.", "PhysVerify.", "Real.", "Max.", "Min."):
        name = name.removeprefix(pre)
    return name


def head(t) -> str:
    return short(t[1][1]) if t[0] == "app" and t[1][0] == "id" else ""


def minmax(t) -> str:
    """'min' / 'max' for a two-argument min / max application, else ''."""
    h = head(t)
    return h if h in ("min", "max") and len(t[2]) == 2 and t[1][1] in ("min", "max", "Min.min", "Max.max") else ""


def is_two(t) -> bool:
    return (t[0] == "num" and t[1] == "2") or (t[0] == "asc" and t[1] == ("num", "2"))


def abs_form(t):
    """(form, x) for an F1 form of |x| (abs, sqrt, max), else None."""
    if t[0] == "abs":
        return ("abs", t[1])
    h = head(t)
    if h == "abs" and len(t[2]) == 1:
        return ("abs", t[2][0])
    if h == "sqrt" and len(t[2]) == 1:
        x = t[2][0]
        if x[0] == "bin" and x[1] == "^" and is_two(x[3]):
            return ("sqrt", x[2])
        if x[0] == "bin" and x[1] == "*" and x[2] == x[3]:
            return ("sqrt", x[2])
    if minmax(t) == "max":
        a, b = t[2]
        if b == ("neg", a):
            return ("max", a)
        if a == ("neg", b):
            return ("max", b)
    return None


def zero(t) -> bool:
    """RULES.md section 3: a term that is 0 by its form."""
    k = t[0]
    if k == "num":
        return Fraction(t[1]) == 0
    if k in ("asc", "neg", "abs"):
        return zero(t[1])
    if k == "bin":
        op, a, b = t[1], t[2], t[3]
        if op == "-" and a == b:
            return True
        if op in ("*", "•", "/"):
            return zero(a) or zero(b)
        if op in ("+", "-"):
            return zero(a) and zero(b)
        if op == "^":
            return zero(a) and b[0] == "num" and Fraction(b[1]) > 0 and Fraction(b[1]).denominator == 1
        return False
    if minmax(t):
        return zero(t[2][0]) and zero(t[2][1])
    return False


def invisible(node, anc) -> bool:
    """RULES.md section 3: the site sits in a factor multiplied by a ZERO term (or divided by one, or dividing one)."""
    chain = list(anc) + [node]
    for parent, child in zip(chain, chain[1:]):
        if parent[0] != "bin":
            continue
        op, a, b = parent[1], parent[2], parent[3]
        if op in ("*", "•") and ((child is a and zero(b)) or (child is b and zero(a))):
            return True
        if op == "/" and ((child is a and zero(b)) or (child is b and zero(a))):
            return True
    return False


def vacuous(t) -> list[tuple[int, str]]:
    """(group index, name) of the vacuous names of a ∀ / ∃ node."""
    out = []
    groups = t[2]
    for gi, (names, _, br) in enumerate(groups):
        if br == "[":
            continue
        rest = set(T.free(t[3]))
        for _, ty2, _ in groups[gi + 1:]:
            if ty2 is not None:
                rest |= T.free(ty2)
        for j, n in enumerate(names):
            if n not in rest and n not in names[j + 1:]:
                out.append((gi, n))
    return out


def names_of(text: str) -> set:
    return {v for k, v in T.tokens(text) if k == "id"}


def fresh(text: str, stems: list[str], k: int) -> list[str]:
    used, out = names_of(text), []
    for s in stems:
        if s not in used:
            out.append(s)
            if len(out) == k:
                return out
    raise ValueError("no fresh name")


def tok_values(s: str) -> list[str]:
    return [v for _, v in T.tokens(s)]


def changed_enough(a: str, b: str, k: int = MIN_TOKENS) -> bool:
    """Token edit distance (Levenshtein, unit costs) between a and b is at least k."""
    x, y = tok_values(a), tok_values(b)
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    j = 0
    while j < min(len(x), len(y)) - i and x[len(x) - 1 - j] == y[len(y) - 1 - j]:
        j += 1
    x, y = x[i:len(x) - j], y[i:len(y) - j]
    if abs(len(x) - len(y)) >= k:
        return True
    prev = list(range(len(y) + 1))
    for p in range(1, len(x) + 1):
        cur = [p] + [0] * len(y)
        for q in range(1, len(y) + 1):
            cur[q] = min(prev[q] + 1, cur[q - 1] + 1, prev[q - 1] + (x[p - 1] != y[q - 1]))
        prev = cur
    return prev[-1] >= k


# ---------------------------------------------------------------- text of new subterms

class NoText(Exception):
    pass


def txt(src, node) -> str:
    if id(node) not in src.spans:
        raise NoText("a subterm with no source text")
    return src.src(node)


def par(src, node) -> str:
    s = txt(src, node)
    return s if node[0] in ATOMIC else f"({s})"


def prem(src, node) -> str:
    """A premise (left of `→`) or a binder type: parentheses only where the left operand needs them."""
    s = txt(src, node)
    if (node[0] == "bin" and node[1] in ("→", "↔")) or node[0] in ("bind", "ite"):
        return f"({s})"
    return s


def rhs(src, node) -> str:
    s = txt(src, node)
    return f"({s})" if node[0] == "bin" and node[1] == "↔" else s


def item_text(src, node, op: str) -> str:
    """An item of a ∧ / ∨ chain."""
    s = txt(src, node)
    low = ("↔", "→", "∨") if op == "∧" else ("↔", "→")
    if (node[0] == "bin" and node[1] in low) or node[0] in ("bind", "ite"):
        return f"({s})"
    return s


def opnd(src, node) -> str:
    """An operand of an order relation."""
    s = txt(src, node)
    if (node[0] == "bin" and node[1] not in T.ARITH_OPS) or node[0] in ("bind", "ite", "not"):
        return f"({s})"
    return s


def arrow_ok(src, node) -> bool:
    """A `→` node read from an arrow token of the text (not a binder predicate's)."""
    if not (node[0] == "bin" and node[1] == "→" and id(node) in src.spans and id(node[2]) in src.spans):
        return False
    try:
        src.op_token(node)
    except (AssertionError, IndexError, KeyError):
        return False
    return True


def premise_chain(src, node, anc):
    """(premises, conclusion) if node is the top of a premise chain, else None."""
    if not (arrow_ok(src, node) and S.is_prop(node[2])):
        return None
    if anc:
        p = anc[-1]
        if p[3] is node and arrow_ok(src, p) and S.is_prop(p[2]):
            return None
    prems, c = [], node
    while arrow_ok(src, c) and S.is_prop(c[2]):
        prems.append(c[2])
        c = c[3]
    return prems, c


def chain_items(t, op):
    if t[0] == "bin" and t[1] == op:
        return chain_items(t[2], op) + chain_items(t[3], op)
    return [t]


def right_assoc(items, op):
    out = items[-1]
    for x in reversed(items[:-1]):
        out = ("bin", op, x, out)
    return out


def group_text(src, names, ty, br) -> str:
    if br == "[":
        return f"[{txt(src, ty)}]"
    inner = " ".join(names) + ("" if ty is None else f" : {txt(src, ty)}")
    if br == "{":
        return "{" + inner + "}"
    if br == "(":
        return f"({inner})"
    return inner


def ctx_of(scope, *trees) -> list[tuple[str, object]]:
    """The names bound around a site that occur in OLD or NEW: innermost binding, outermost first."""
    used = set()
    for t in trees:
        used |= T.free(t)
    last = {}
    for i, (n, ty) in enumerate(scope):
        last[n] = (i, ty)
    return [(n, ty) for n, (i, ty) in sorted(last.items(), key=lambda kv: kv[1][0]) if n in used]


# ---------------------------------------------------------------- the arms (RULES.md section 2)

def arms(src, text: str) -> list[dict]:
    """Every site of every arm on one base: {family, arm, key, node, anc, scope, new, tree, sort}."""
    out = []

    def add(fam, arm, path, node, anc, scope, build, suffix=""):
        key = f"{arm}@{'.'.join(map(str, path))}{suffix}"
        try:
            new, tree = build()
        except NoText as e:
            out.append({"family": fam, "arm": arm, "key": key, "node": node, "anc": anc, "scope": scope,
                        "new": None, "tree": None, "error": str(e)})
            return
        sort = "prop" if fam in ("F5", "F6") else ("term" if fam in ("F1", "F2") else "other")
        out.append({"family": fam, "arm": arm, "key": key, "node": node, "anc": anc, "scope": scope, "new": new,
                    "tree": tree, "sort": sort})

    top = src.tree
    lead = top[1] if top[0] == "not" else top
    for node, path, anc, scope in walk(src.tree):
        k = node[0]
        # F1
        f = abs_form(node)
        if f:
            form, x = f
            for target in ("abs", "sqrt", "max"):
                if target == form:
                    continue
                if target == "abs":
                    b = lambda x=x: (f"|{txt(src, x)}|", ("abs", x))
                elif target == "sqrt":
                    b = lambda x=x: (f"Real.sqrt ({par(src, x)} ^ 2)",
                                     ("app", ("id", "Real.sqrt"), (("bin", "^", x, ("num", "2")),)))
                else:
                    b = lambda x=x: (f"max {par(src, x)} (-{par(src, x)})", ("app", ("id", "max"), (x, ("neg", x))))
                add("F1", "F1", path, node, anc, scope, b, f">{target}")
        # F2
        mm = minmax(node)
        if mm and not f:
            a, b2 = node[2]
            other = "max" if mm == "min" else "min"
            if a != b2:
                add("F2", "F2-swap", path, node, anc, scope,
                    lambda node=node, a=a, b2=b2: (f"{txt(src, node[1])} {par(src, b2)} {par(src, a)}",
                                                   ("app", node[1], (b2, a))))
            for side, inner in ((2, b2), (1, a)):
                if minmax(inner) == other and not abs_form(inner):
                    c = a if side == 2 else b2
                    x, y = inner[2]

                    def build(c=c, x=x, y=y, side=side):
                        if side == 2:
                            l1, l2 = (c, x), (c, y)
                        else:
                            l1, l2 = (x, c), (y, c)
                        t1 = f"{mm} {par(src, l1[0])} {par(src, l1[1])}"
                        t2 = f"{mm} {par(src, l2[0])} {par(src, l2[1])}"
                        return (f"{other} ({t1}) ({t2})",
                                ("app", ("id", other), (("app", ("id", mm), l1), ("app", ("id", mm), l2))))
                    add("F2", "F2-distrib", path, node, anc, scope, build, f">{side}")
            if minmax(a) == other and minmax(b2) == other and not abs_form(a) and not abs_form(b2):
                (x1, y1), (x2, y2) = a[2], b2[2]
                if x1 == x2 or y1 == y2:
                    first = x1 == x2

                    def build(x1=x1, y1=y1, x2=x2, y2=y2, first=first):
                        if first:
                            return (f"{other} {par(src, x1)} ({mm} {par(src, y1)} {par(src, y2)})",
                                    ("app", ("id", other), (x1, ("app", ("id", mm), (y1, y2)))))
                        return (f"{other} ({mm} {par(src, x1)} {par(src, x2)}) {par(src, y1)}",
                                ("app", ("id", other), (("app", ("id", mm), (x1, x2)), y1)))
                    add("F2", "F2-collect", path, node, anc, scope, build)
        # F3
        if node is lead and k == "bind" and node[1] in ("forall", "exists"):
            q = "∀" if node[1] == "forall" else "∃"
            z = fresh(text, ["z"] + [f"z{i}" for i in range(100)], 1)[0]
            add("F3", "F3-add", path, node, anc, scope,
                lambda node=node, q=q, z=z: (f"{q} ({z} : ℝ), {txt(src, node)}",
                                             ("bind", node[1], (((z,), ("id", "ℝ"), "("),), node)))
        if k == "bind" and node[1] in ("forall", "exists"):
            vac = vacuous(node)
            drop = {(gi, n) for gi, n in vac if node[2][gi][1] is None or not S.is_prop(node[2][gi][1])}
            if drop:
                def build(node=node, drop=drop):
                    groups = []
                    for gi, (names, ty, br) in enumerate(node[2]):
                        keep = tuple(n for n in names if (gi, n) not in drop)
                        if keep or br == "[":
                            groups.append((keep, ty, br))
                    if not groups:
                        return txt(src, node[3]), node[3]
                    q = "∀" if node[1] == "forall" else "∃"
                    head_text = " ".join(group_text(src, *g) for g in groups)
                    return f"{q} {head_text}, {txt(src, node[3])}", ("bind", node[1], tuple(groups), node[3])
                add("F3", "F3-drop", path, node, anc, scope, build)
            if node[1] == "forall" and node[2] and all(br == "(" and ty is not None and S.is_prop(ty) and names
                                                         for names, ty, br in node[2]) \
                    and len(vac) == sum(len(g[0]) for g in node[2]):
                def build(node=node):
                    prems = [ty for names, ty, _ in node[2] for _ in names]
                    text_ = " → ".join(prem(src, p) for p in prems) + " → " + rhs(src, node[3])
                    return text_, right_assoc(prems + [node[3]], "→")
                add("F3", "F3-unname", path, node, anc, scope, build)
        pc = premise_chain(src, node, anc) if k == "bin" and node[1] == "→" else None
        if pc:
            prems, c = pc
            hs = fresh(text, [f"h{i}" for i in range(1, 200)], len(prems))

            def build(prems=prems, c=c, hs=hs):
                groups = " ".join(f"({h} : {txt(src, p)})" for h, p in zip(hs, prems))
                return (f"∀ {groups}, {rhs(src, c)}",
                        ("bind", "forall", tuple(((h,), p, "(") for h, p in zip(hs, prems)), c))
            add("F3", "F3-name", path, node, anc, scope, build)
            if len(prems) >= 2:
                def build(prems=prems, c=c):
                    rev = list(reversed(prems))
                    return (" → ".join(prem(src, p) for p in rev) + " → " + rhs(src, c), right_assoc(rev + [c], "→"))
                add("F5", "F5-premises", path, node, anc, scope, build)
        # F4
        if k == "app" and node[1][0] == "bind" and node[1][1] == "fun" and \
                len(node[2]) == len(T.bound_names(node[1])):
            fn, args = node[1], node[2]
            m = dict(zip(T.bound_names(fn), args))

            def build(fn=fn, m=m):
                body = fn[3]
                a0, _ = src.char_span(body) if id(body) in src.spans else (None, None)
                if a0 is None:
                    raise NoText("a lambda body with no source text")
                b_text = txt(src, body)
                edits = []
                for occ in free_occ(body, set(m)):
                    a, b = src.char_span(occ)
                    edits.append((a - a0, b - a0, par(src, m[occ[1]])))
                return P.splice(b_text, edits), T.subst(body, m)
            add("F4", "F4-reduce", path, node, anc, scope, build)
        if T.is_arith(node) and not (anc and T.is_arith(anc[-1])):
            bound = {}
            for n, ty in scope:
                bound[n] = ty
            for v in sorted(T.free(node) & set(bound)):
                ty = bound[v]
                if ty is None or S.is_prop(ty):
                    continue
                add("F4", "F4-abstract", path, node, anc, scope,
                    lambda node=node, v=v, ty=ty: (f"(fun ({v} : {txt(src, ty)}) => {txt(src, node)}) {v}",
                                                   ("app", ("bind", "fun", (((v,), ty, "("),), node), (("id", v),))),
                    f":{v}")
        # F5 (∧ / ∨ chains)
        for op, arm in (("∧", "F5-and"), ("∨", "F5-or")):
            if k == "bin" and node[1] == op and not (anc and anc[-1][0] == "bin" and anc[-1][1] == op):
                items = chain_items(node, op)
                if len(items) >= 2:
                    add("F5", arm, path, node, anc, scope,
                        lambda items=items, op=op: (f" {op} ".join(item_text(src, x, op) for x in reversed(items)),
                                                    right_assoc(list(reversed(items)), op)))
        # F6
        if k == "bin" and node[1] in ORDER and not (anc and anc[-1][0] == "not"):
            op2, swap = NEGATE[node[1]]
            a, b = node[2], node[3]
            l, r = (b, a) if swap else (a, b)
            add("F6", "F6-negate", path, node, anc, scope,
                lambda l=l, r=r, op2=op2: (f"¬ ({opnd(src, l)} {op2} {opnd(src, r)})", ("not", ("bin", op2, l, r))))
        if k == "not" and node[1][0] == "bin" and node[1][1] in ORDER:
            rel = node[1]
            op2, swap = UNNEGATE[rel[1]]
            a, b = rel[2], rel[3]
            l, r = (b, a) if swap else (a, b)
            add("F6", "F6-unnegate", path, node, anc, scope,
                lambda l=l, r=r, op2=op2: (f"{opnd(src, l)} {op2} {opnd(src, r)}", ("bin", op2, l, r)))
    return out


def free_occ(t, names: set, bound=frozenset()) -> list:
    """The `id` nodes of t naming one of names, free in t."""
    if t[0] == "id":
        return [t] if t[1] in names and t[1] not in bound else []
    if t[0] == "num":
        return []
    if t[0] == "bind":
        out, b = [], set(bound)
        for ns, ty, br in t[2]:
            if ty is not None:
                out += free_occ(ty, names, frozenset(b))
            if br != "[":
                b |= set(ns)
        return out + free_occ(t[3], names, frozenset(b))
    return [x for c in kids(t) for x in free_occ(c, names, bound)]


def place(src, node, new_text: str, new_tree) -> str | None:
    """The base text with node's text replaced by new_text (or, failing that, by it in parentheses), if its parse is
    the base's parse with node replaced by new_tree."""
    if id(node) not in src.spans:
        return None
    a, b = src.char_span(node)
    expect = P.replace_nodes(src.tree, {id(node): new_tree})
    for t in (new_text, f"({new_text})"):
        out = src.text[:a] + t + src.text[b:]
        try:
            if T.parse(out) == expect:
                return out
        except T.ParseError:
            pass
    return None


def sites(bid: str, text: str) -> tuple[list[dict], list[dict]]:
    """(usable-before-proof sites, listed non-usable sites) of one base. A site: family, arm, site_key, site (its old
    text), new, text (the rewritten statement), ctx [[name, type text or null]], sort."""
    try:
        src = P.Src.of(text)
    except (T.ParseError, AssertionError) as e:
        return [], [{"base": bid, "family": "*", "reason": f"parse error: {e}"}]
    good, listed = [], []
    for c in arms(src, text):
        rec = {"base": bid, "family": c["family"], "arm": c["arm"], "site_key": c["key"]}
        try:
            old = txt(src, c["node"])
        except NoText:
            old = None
        rec["site"] = old
        if c["new"] is None or old is None:
            listed.append({**rec, "reason": "no well-formed text"})
            continue
        if invisible(c["node"], c["anc"]):
            listed.append({**rec, "new": c["new"], "reason": "claim-invisible"})
            continue
        out = place(src, c["node"], c["new"], c["tree"])
        if out is None:
            listed.append({**rec, "new": c["new"], "reason": "no well-formed text"})
            continue
        if not changed_enough(text, out):
            listed.append({**rec, "new": c["new"], "reason": f"surface change < {MIN_TOKENS} tokens"})
            continue
        ctx = []
        for n, ty in ctx_of(c["scope"], c["node"], c["tree"]):
            if ty is None:
                ctx.append([n, None])
            else:
                try:
                    ctx.append([n, txt(src, ty)])
                except NoText:
                    ctx.append([n, T.pr(ty)])
        good.append({**rec, "new": c["new"], "text": out, "ctx": ctx, "sort": c["sort"]})
    have = {g["family"] for g in good} | {x["family"] for x in listed}
    for f in FAMILIES:
        if f not in have:
            listed.append({"base": bid, "family": f, "reason": "no site"})
    return good, listed


# ---------------------------------------------------------------- selection (RULES.md section 4)

def base_order(bid: str, key: str = "faithful") -> str:
    return sha(SEED_P + "\n" + key + "\n" + bid) if key == "faithful" else sha(SEED_P + "\n" + key + "\n" + "faithful"
                                                                                + "\n" + bid)


def site_order(bid: str, site_key: str) -> str:
    return sha(SEED_P + "\n" + "faithful" + "\n" + bid + "\n" + site_key)


def pick_family(fams: list[str], count: dict) -> str:
    return min(fams, key=lambda f: (count[f], FAMILIES.index(f)))


def select(bases: list[dict], failed=(), site_cache: dict | None = None) -> dict:
    """The faithful items of RULES.md section 4 from the eligible bases ([{"id", "statement"}]); failed: the (base,
    site_key) pairs whose proof failed. Pure: the output depends on (bases, failed) only."""
    ids = [b["id"] for b in bases]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate base id")
    failed = {(f["base"], f["site_key"]) if isinstance(f, dict) else tuple(f) for f in failed}
    text = {b["id"]: b["statement"] for b in bases}
    usable, listed = {}, []
    for bid in sorted(ids):
        if site_cache is not None and (bid, text[bid]) in site_cache:
            good, lst = site_cache[(bid, text[bid])]
        else:
            good, lst = sites(bid, text[bid])
            if site_cache is not None:
                site_cache[(bid, text[bid])] = (good, lst)
        listed += lst
        ok = []
        for g in good:
            if (bid, g["site_key"]) in failed:
                listed.append({k: g[k] for k in ("base", "family", "arm", "site_key", "site", "new")}
                              | {"reason": "proof failed"})
            else:
                ok.append(g)
        by_fam = {}
        for g in sorted(ok, key=lambda g: site_order(bid, g["site_key"])):
            by_fam.setdefault(g["family"], []).append(g)
        usable[bid] = by_fam
    E = len(ids)
    n = MAIN_N if E >= MAIN_N // 2 else 2 * E
    R = U = n // 2
    order = sorted(ids, key=base_order)
    rank = {b: i for i, b in enumerate(order)}
    held = {b: [] for b in ids}            # item ids per base
    used_sites = {b: set() for b in ids}
    first_family = {}
    items = []
    # unmutated texts
    unm = sorted(ids, key=lambda b: (bool(usable[b]), rank[b]))[:U]
    for i, b in enumerate(sorted(unm, key=lambda b: (bool(usable[b]), rank[b])), 1):
        iid = f"U{i:02d}"
        items.append({"id": iid, "base": b, "kind": "unmutated", "text": text[b]})
        held[b].append(iid)
    count = {f: 0 for f in FAMILIES}
    rewrites = []

    def place_rewrite(b, fam, rnd, prefix, bucket, cnt):
        site = next(g for g in usable[b][fam] if g["site_key"] not in used_sites[b])
        used_sites[b].add(site["site_key"])
        cnt[fam] += 1
        iid = f"{prefix}{len(bucket) + 1:02d}"
        rec = {"id": iid, "base": b, "kind": "rewrite", "family": fam, "arm": site["arm"],
               "site_key": site["site_key"], "site": site["site"], "new": site["new"], "text": site["text"],
               "ctx": site["ctx"], "sort": site["sort"], "round": rnd}
        bucket.append(rec)
        return rec

    def fams_left(b, exclude=()):
        return [f for f in FAMILIES if f in usable[b] and f not in exclude
                and any(g["site_key"] not in used_sites[b] for g in usable[b][f])]

    r1 = sorted([b for b in ids if usable[b]], key=lambda b: (len(held[b]), rank[b]))
    for b in r1:
        if len(rewrites) >= R:
            break
        if len(held[b]) >= 2:
            continue
        fam = pick_family(fams_left(b), count)
        rec = place_rewrite(b, fam, 1, "R", rewrites, count)
        held[b].append(rec["id"])
        first_family[b] = fam
    if len(rewrites) < R:
        for b in sorted([b for b in ids if usable[b] and len(held[b]) == 1], key=lambda b: rank[b]):
            if len(rewrites) >= R:
                break
            fl = fams_left(b, exclude=(first_family.get(b),))
            if fl:
                fam = pick_family(fl, count)
            elif first_family.get(b) in fams_left(b):
                fam = first_family[b]
            else:
                continue
            rec = place_rewrite(b, fam, 2, "R", rewrites, count)
            held[b].append(rec["id"])
    items += rewrites
    # ceiling pilot
    porder = sorted(ids, key=lambda b: base_order(b, "pilot"))
    prank = {b: i for i, b in enumerate(porder)}
    pilot, pheld = [], set()
    main_unm = {x["base"] for x in items if x["kind"] == "unmutated"}
    for b in porder:
        if sum(1 for x in pilot if x["kind"] == "unmutated") >= PILOT_U:
            break
        if b not in main_unm:
            pilot.append({"id": f"PU{len(pilot) + 1:02d}", "base": b, "kind": "unmutated", "text": text[b]})
            pheld.add(b)
    pcount = {f: 0 for f in FAMILIES}
    prew = []
    for b in sorted(ids, key=lambda b: (len(held[b]), prank[b])):
        if len(prew) >= PILOT_R:
            break
        if b in pheld or not fams_left(b):
            continue
        place_rewrite(b, pick_family(fams_left(b), pcount), 1, "PR", prew, pcount)
        pheld.add(b)
    pilot += prew
    n_unm = sum(1 for x in items if x["kind"] == "unmutated")
    out = {
        "rules": "RULES.md", "rules_sha256": sha256_file(HERE / "RULES.md"), "seed": SEED_P,
        "eligible": E, "n_target": n, "R": R, "U": U, "n": len(items),
        "shortfall": {"rewrites": R - len(rewrites), "unmutated": U - n_unm,
                      "pilot_rewrites": PILOT_R - len(prew),
                      "pilot_unmutated": PILOT_U - sum(1 for x in pilot if x["kind"] == "unmutated")},
        "items": items,
        "pilot": pilot,
        "bases": [{"base": b, "families": sorted(usable[b]), "items": held[b]} for b in order],
        "claim_invisible": [x for x in listed if x["reason"] == "claim-invisible"],
        "listed": [x for x in listed if x["reason"] != "claim-invisible"],
    }
    return out


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""


# ---------------------------------------------------------------- Lean obligations (RULES.md section 5)

# L: the family's lemmas, used on the site equation and, last, on the whole statement. Each set terminates under simp
# (commutativity is ordered rewriting); the min / max distributivity lemmas are not in it, because together they
# rewrite into each other, and a heartbeat timeout would end the whole `first` (structure.py's EQ placement note).
LEMMAS = {
    "F1": "Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg",
    "F2": "min_comm, max_comm",
    "F5": "and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc",
    "F6": "not_lt, not_le, gt_iff_lt, ge_iff_le",
}
DISTRIB = ("max_min_distrib_left", "min_max_distrib_left", "max_min_distrib_right", "min_max_distrib_right")


def battery(fam: str) -> str:
    """The proof of the site lemma (after `intros`)."""
    L = LEMMAS[fam]
    if fam == "F1":
        return f"first | (simp only [{L}]; done) | (simp only [{L}, max_comm]; done) | ({S.EQ_SQRT})"
    if fam == "F2":
        rws = " | ".join(f"(rw [{d}]; done) | (rw [← {d}]; done)" for d in DISTRIB)
        return (f"first | exact min_comm _ _ | exact max_comm _ _ | {rws} | (simp only [{L}]; done) | "
                f"(simp only [min_def, max_def]; split_ifs <;> first | rfl | linarith) | ({S.EQ})")
    if fam == "F5":
        return f"first | (simp only [{L}]; done) | tauto"
    return f"first | (simp only [{L}]; done) | (push_neg; exact Iff.rfl)"


def obligation(item: dict, base_text: str) -> tuple[str, str, str]:
    """(name, statement, proof) of `(base) ↔ (rewrite)` for one rewrite item."""
    fam = item["family"]
    stmt = f"({base_text}) ↔ ({item['text']})"
    if fam == "F3":
        proof = ("first | exact Iff.rfl | (simp only [forall_const, exists_const]; done) | "
                 "(constructor <;> intro h <;> aesop)")
    elif fam == "F4":
        proof = "first | exact Iff.rfl | (simp only []; done)"
    else:
        rel = "=" if item["sort"] == "term" else "↔"
        body = f"({item['site']}) {rel} ({item['new']})"
        binders = " ".join(n if ty is None else f"({n} : {ty})" for n, ty in item["ctx"])
        lemma = f"∀ {binders}, {body}" if binders else body
        proof = (f"first | (have site : {lemma} := (by intros; {battery(fam)}); simp only [site]; done) | "
                 f"(simp only [{LEMMAS[fam]}]; done)")
    return f"faithful_{item['id']}", stmt, proof


def obligations(result: dict, bases: list[dict]) -> list[dict]:
    text = {b["id"]: b["statement"] for b in bases}
    out = []
    for it in result["items"] + result["pilot"]:
        if it["kind"] == "rewrite":
            name, stmt, proof = obligation(it, text[it["base"]])
            out.append({"name": name, "item": it["id"], "base": it["base"], "site_key": it["site_key"],
                        "statement": stmt, "proof": proof})
    return out


# ---------------------------------------------------------------- failed proofs (RULES.md section 6)

def fixpoint(bases: list[dict], prove, cache: dict | None = None,
             site_cache: dict | None = None) -> tuple[dict, list[dict], dict]:
    """RULES.md section 6's loop: select with the failed set, prove the selected rewrites (main and pilot), add the
    failed ones to the failed set, select again, until every selected rewrite is proved.

    prove(obligations) -> {name: bool} is passed in (at execution the Lean batch runner; in the tests a fake); it gets
    obligation dicts as `obligations` writes them and must answer every name it gets, and nothing else. cache maps an
    obligation's exact statement `(base) ↔ (rewrite)` to its result; it is filled in place, so a run can be resumed
    from it, and a statement in it is never sent to prove again (nor twice in one batch). Each round proves every
    selected rewrite before the selection is recomputed. Returns (the final selection, the final failed set as
    [{"base", "site_key"}] sorted, the cache); the selection is `select(bases, failed=<that set>)`. Pure apart from
    prove: no Lean, no subprocess, no network here."""
    cache = {} if cache is None else cache
    site_cache = {} if site_cache is None else site_cache
    failed: set[tuple[str, str]] = set()
    rounds = 0
    while True:
        res = select(bases, sorted(failed), site_cache)
        obl = obligations(res, bases)
        todo: dict[str, dict] = {}
        for o in obl:
            if o["statement"] not in cache and o["statement"] not in todo:
                todo[o["statement"]] = o
        if todo:
            got = prove([dict(o) for o in todo.values()])
            sent = {o["name"] for o in todo.values()}
            if set(got) != sent:
                raise ValueError(f"prove answered {sorted(set(got) ^ sent)[:5]} not as sent")
            for st, o in todo.items():
                if not isinstance(got[o["name"]], bool):
                    raise ValueError(f"prove gave a non-bool for {o['name']}")
                cache[st] = got[o["name"]]
        new = {(o["base"], o["site_key"]) for o in obl if not cache[o["statement"]]}
        if not new:
            return res, [{"base": b, "site_key": k} for b, k in sorted(failed)], cache
        # select never picks a failed site, so the set grows every round; it is bounded by the number of sites
        if new & failed:
            raise RuntimeError("a failed site was selected again")
        failed |= new
        rounds += 1
        n_sites = sum(len(site_cache[(b["id"], b["statement"])][0]) for b in bases)
        if rounds > n_sites:
            raise RuntimeError(f"no fixpoint after {rounds} rounds ({n_sites} sites)")


# ---------------------------------------------------------------- dry run (DRYRUN.md)

def dryrun_bases() -> list[dict]:
    """The arm S writer texts eligible by the first probe's labels (PREREG.md section 2's 17)."""
    return [{"id": b["base"], "statement": b["statement"]} for b in P.writer_bases() if b["eligible"]]


def dryrun_table(bases: list[dict]) -> str:
    """Per family, the number of bases with at least one usable site (before any proof), and with at least one site
    of any status."""
    any_site, usable = {f: 0 for f in FAMILIES}, {f: 0 for f in FAMILIES}
    n_any = 0
    for b in bases:
        good, listed = sites(b["id"], b["statement"])
        fams = {g["family"] for g in good}
        seen = fams | {x["family"] for x in listed if x["reason"] != "no site"}
        n_any += bool(fams)
        for f in FAMILIES:
            usable[f] += f in fams
            any_site[f] += f in seen
    L = ["| family | bases with a usable site | bases with any site |", "|---|---|---|"]
    for f in FAMILIES:
        L.append(f"| {f} | {usable[f]} | {any_site[f]} |")
    L.append(f"| any family | {n_any} | |")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bases", type=Path)
    ap.add_argument("--failed", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--obligations", type=Path)
    ap.add_argument("--dryrun", action="store_true")
    args = ap.parse_args()
    if args.dryrun:
        bases = dryrun_bases()
        sys.stdout.write(f"{len(bases)} bases\n" + dryrun_table(bases))
        return 0
    if not args.bases:
        ap.error("--bases or --dryrun")
    bases = json.loads(args.bases.read_text())
    failed = json.loads(args.failed.read_text()) if args.failed else []
    res = select(bases, failed)
    data = json.dumps(res, ensure_ascii=False, indent=1) + "\n"
    if args.out:
        args.out.write_text(data)
    else:
        sys.stdout.write(data)
    if args.obligations:
        args.obligations.write_text(json.dumps(obligations(res, bases), ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
