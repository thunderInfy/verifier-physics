"""The answer key's site fields of the seeded-mutant referee study (PREREG section 11), and the catch rule.

A pure function of (base, plant): `site(base_text, plant)` gives the planted slot (one of `parameters`, `hypothesis`,
`body`, `negation`: the parts of the frozen harness's statement split, as plant.py uses it), the planted term (the
smallest plant-side subterm containing every changed token) and the slot text (the enclosing part). `catch(issue,
key_site)` decides whether one referee issue locates the plant; `normalise` is the one normaliser the key, the raters'
scoring and B1's use. The planting code (plant.py, v4/plant4.py) is not changed; this module only reads its parser.

Normalisation: each ASCII alias in ALIASES (that table, exactly and only those nine pairs) is replaced by its Unicode
token, then every whitespace run becomes one space and the ends are stripped. `!` (Lean 4's Bool.not) and `!=` (bne)
are NOT aliases of `¬` and `≠`: a referee who writes them has written a different term.

Site rules (PREREG section 11 and the team's amendments of 16 Dec):
  - The changed tokens are the plant's tokens in the non-equal blocks of a token diff against the base (a pure
    deletion is anchored at the plant tokens on either side of it). planted_term is the smallest node of the plant's
    parse whose source span, with the parentheses that enclose it, covers every changed token, printed as its source
    text in the plant.
  - negation: the plant changes whether the statement begins with `¬` (N-drop-neg; Q-b, which drops the leading `¬`
    and adds an inner one), whatever else changes. slot_text = the whole statement. For N-drop-neg planted_term is
    the subterm the `¬` was removed from (the whole plant). catch needs no term test for this slot.
  - parameters, Q-a (the leading quantifier changed at its binder, `∀ x, h → P` -> `∃ x, h ∧ P`): planted_term = the
    changed quantifier with its bound variables (`∃ (nu : ℝ)`), slot_text = the whole statement. Any other edit in
    the binder block: slot_text = that binder's parameter block.
  - hypothesis: slot_text = the hypothesis (one conjunct of the split's domain) the edit is in.
  - body: slot_text = the maximal real-valued leaf containing the edit (the leaf plant.py edits); for an edit in no
    real-valued subterm (an order-relation flip), the smallest Prop-valued subterm of the conclusion containing it.
  - Any other edit spanning two parts of the split raises SiteError (the key lists such plants, never assigns them a
    slot).
"""

from __future__ import annotations

import difflib
import functools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import plant as P  # noqa: E402  (puts the frozen harness's leanterm / structure on sys.path)

T, S = P.T, P.S
SLOTS = ("parameters", "hypothesis", "body", "negation")

# The alias table, exactly and only these nine pairs (ASCII -> Unicode). Order matters: `<->` before `->` and `<=`.
# The word aliases are replaced only as whole words (not inside an identifier such as `funext`).
ALIASES = (("<->", "↔"), ("->", "→"), ("<=", "≤"), (">=", "≥"), ("/\\", "∧"), ("\\/", "∨"),
           ("forall", "∀"), ("exists", "∃"), ("fun", "λ"))
_IDENT = r"[\w'!?.]"
_ALIAS_RE = [(re.compile(rf"(?<!{_IDENT}){a}(?!{_IDENT})") if a.isalpha() else re.compile(re.escape(a)), u)
             for a, u in ALIASES]


def normalise(s: str) -> str:
    """Each alias of ALIASES replaced by its Unicode token, whitespace runs collapsed to one space, ends stripped."""
    for rx, u in _ALIAS_RE:
        s = rx.sub(u, s)
    return re.sub(r"\s+", " ", s).strip()


class SiteError(ValueError):
    """The plant's edit spans two parts of the split (or cannot be placed in one): the key lists it, never a slot."""


# ---------------------------------------------------------------- the plant's parse, with every node's token span

def _nodes(t):
    """Every node of t, binder group types included (plant.children skips them)."""
    yield t
    if t[0] in ("num", "id"):
        return
    if t[0] == "bind":
        for _, ty, _ in t[2]:
            if ty is not None:
                yield from _nodes(ty)
        yield from _nodes(t[3])
        return
    for x in P.children(t):
        yield from _nodes(x)


class Plant:
    """A statement's text, tokens, parse and each node's token span widened to the parentheses around it."""

    def __init__(self, text: str):
        sp = P.SpanParser(text)              # plant.Src.of without its second, checking parse (the same parser)
        tree = sp.term()
        if sp.peek()[0] != "eof":
            raise T.ParseError(f"trailing text at token {sp.i}")
        self.src = P.Src(text, tree, sp.toks, sp.spans)
        self.text = text
        self.toks = self.src.toks
        self.vals = [v for _, v, _, _ in self.toks]
        self.match = {}
        stack = []
        for i, v in enumerate(self.vals):
            if v == "(":
                stack.append(i)
            elif v == ")":
                self.match[stack.pop()] = i
        self.all = [(n, self.ext(n)) for n in _nodes(self.src.tree)]

    def ext(self, node) -> tuple[int, int]:
        a, b = self.src.tok_span(node)
        while a > 0 and b < len(self.vals) and self.vals[a - 1] == "(" and self.match.get(a - 1) == b:
            a, b = a - 1, b + 1
        return a, b

    def text_of(self, a: int, b: int) -> str:
        return self.text[self.toks[a][2]:self.toks[b - 1][3]]

    def node_text(self, node) -> str:
        return self.text_of(*self.ext(node))

    def cover(self, lo: int, hi: int):
        """The smallest node whose widened span holds tokens lo..hi-1 (the first in pre-order among equals)."""
        best = None
        for n, (a, b) in self.all:
            if a <= lo and hi <= b and (best is None or b - a < best[1] - best[0]):
                best = (a, b, n)
        return best[2]

    def header(self, bind) -> tuple[int, list[tuple[int, int]], int]:
        """A ∀ / ∃ binder's quantifier token, its groups' token ranges (in t[2]'s order) and the `,` token."""
        q = self.src.tok_span(bind)[0]
        assert self.vals[q] in ("∀", "∃"), self.vals[q]
        k, depth = q + 1, 0
        groups, start = [], None
        while True:
            v = self.vals[k]
            if depth == 0 and v == ",":
                break
            if depth == 0 and v in ("(", "[", "{") and start is None:
                start = k
            elif depth == 0 and start is None:
                start = k
            if v in ("(", "[", "{", "![", "⟨"):
                depth += 1
            elif v in (")", "]", "}", "⟩"):
                depth -= 1
                if depth == 0 and self.vals[start] in ("(", "[", "{"):
                    groups.append((start, k + 1))
                    start = None
            k += 1
            if depth == 0 and start is not None and self.vals[start] not in ("(", "[", "{") and (
                    self.vals[k] in ("(", "[", "{", ",")):
                groups.append((start, k))
                start = None
        if len(groups) != len(bind[2]):
            raise SiteError(f"binder header not read: {len(groups)} groups for {len(bind[2])}")
        return q, groups, k


# ---------------------------------------------------------------- the split's parts on the plant's tokens

def parts(pl: Plant) -> dict:
    """The frozen split (structure.split) mirrored on the plant's raw parse: {"part": [label per token], "hyps":
    [hypothesis node], "params": [names], "blocks": {binder id: (first token, end token)}, "body": body token range,
    "lead_neg": bool}. Labels: ("negation",), ("parameters", block), ("hypothesis", j), ("body",), ("connector",).
    Checked against structure.split: same parameters, same hypotheses (normalized), same literal."""
    lab: list = [None] * len(pl.vals)

    def put(a, b, x):
        for i in range(a, b):
            lab[i] = x

    t = pl.src.tree
    lead_neg = t[0] == "not"
    while t[0] == "not" and t[1][0] == "not":
        a, b = pl.ext(t)
        put(a, b, ("negation",))
        t = t[1][1]
    if t[0] == "not" and t[1][0] == "bind" and t[1][1] in ("forall", "exists"):
        a, b = pl.ext(t)
        put(a, b, ("negation",))
        t = t[1]
    params, hyps, blocks = [], [], {}
    mirror: list = []                    # the hypotheses exactly as structure.split lists them

    def add_hyp(node, times: int = 1):
        mirror.extend(T.conjuncts(T.normalize(node)) * times)
        for c in _conj_nodes(node):
            j = len(hyps)
            hyps.append(c)
            a, b = pl.ext(c)
            put(a, b, ("hypothesis", j))
        return len(hyps) - 1

    def binder_groups(bind, exists: bool):
        """Walk one binder's groups; returns the index of the first group that starts the body (len if none)."""
        q, gr, comma = pl.header(bind)
        names = {n for n, _ in params}
        lab[q] = ("parameters", id(bind))
        for i, ((ns, ty, br), (a, b)) in enumerate(zip(bind[2], gr)):
            if br is None and ty is None and any(pl.vals[k] in T.RELATIONS for k in range(a, b)):
                raise SiteError("a binder predicate (`∀ x > 0,`): its hypothesis has no source node")
            if br == "[":
                if exists:
                    raise SiteError("an instance binder under ∃")
                return i, q, gr, comma
            if ty is None or ty == S.REAL:
                params.extend((n, ty) for n in ns)
                names |= set(ns)
                put(a, b, ("parameters", id(bind)))
                blocks[id(bind)] = (q, b)
            elif S.on_params(T.normalize(ty), names):
                j0 = len(hyps)
                add_hyp(ty, 1 if exists else max(1, len(ns)))
                for k in range(a, b):            # the group's `(h :` and `)`: the hypothesis's own tokens
                    if lab[k] is None:
                        lab[k] = ("hypothesis", j0)
            else:
                if exists:
                    raise SiteError("∃ over a binder that is not a real parameter")
                return i, q, gr, comma
        lab[comma] = ("parameters", id(bind))
        return len(bind[2]), q, gr, comma

    body = None
    if t[0] == "bind" and t[1] == "exists":
        while t[0] == "bind" and t[1] == "exists":
            binder_groups(t, True)
            names = {n for n, _ in params}
            t = t[3]
            cs = _conj_nodes(t)
            if cs and cs[-1][0] == "bind" and cs[-1][1] == "exists" and all(
                    S.on_params(T.normalize(c), names) for c in cs[:-1]):
                for c in cs[:-1]:
                    add_hyp(c)
                _connectors(pl, t, cs[-1], lab)
                t = cs[-1]
        names = {n for n, _ in params}
        cs = _conj_nodes(t)
        if not cs or not all(S.on_params(T.normalize(c), names) for c in cs[:-1]):
            raise SiteError("an existential that is not `∃ params, domain ∧ literal`")
        for c in cs[:-1]:
            add_hyp(c)
        _connectors(pl, t, cs[-1], lab)
        body = pl.ext(cs[-1])
    else:
        while True:
            names = {n for n, _ in params}
            if t[0] == "bind" and t[1] == "forall":
                i, q, gr, comma = binder_groups(t, False)
                if i < len(t[2]):
                    if i == 0:
                        body = pl.ext(t)
                        lab[q] = None
                    else:
                        body = (gr[i][0], pl.ext(t)[1])
                    break
                t = t[3]
                continue
            if t[0] == "bin" and t[1] == "→" and S.on_params(T.normalize(t[2]), names):
                add_hyp(t[2])
                lab[pl.src.op_token(t)] = ("connector",)
                t = t[3]
                continue
            body = pl.ext(t)
            break
    put(body[0], body[1], ("body",))
    try:
        s = S.split(pl.text)
    except S.StructureError as ex:
        raise SiteError(f"structure.split refuses the plant: {ex}") from ex
    if [n for n, _ in params] != s.names or mirror != s.hyps:
        raise SiteError("the key's reading of the split differs from structure.split")
    return {"part": lab, "hyps": hyps, "params": [n for n, _ in params], "blocks": blocks, "body": body,
            "lead_neg": lead_neg}


def _conj_nodes(t) -> list:
    if t[0] == "bin" and t[1] == "∧":
        return _conj_nodes(t[2]) + _conj_nodes(t[3])
    return [t]


def _connectors(pl: Plant, t, last, lab: list) -> None:
    """Label the `∧` tokens of the conjunction chain t (down to its last conjunct) as connectors."""
    while t is not last and t[0] == "bin" and t[1] == "∧":
        lab[pl.src.op_token(t)] = ("connector",)
        t = t[3]


# ---------------------------------------------------------------- the changed tokens

@functools.lru_cache(maxsize=8)
def _base_vals(base: str) -> list[str]:
    return [v for _, v, _, _ in P.tokens_pos(base)]


@functools.lru_cache(maxsize=8)
def _base_tree(base: str):
    return T.parse(base)


def changed_tokens(base: str, pl: Plant) -> list[int]:
    """The plant's token indices in the non-equal blocks of a token diff against the base (difflib on what is left
    between the common prefix and suffix); a pure deletion adds the plant tokens on either side of it."""
    tb = _base_vals(base)
    tp = pl.vals
    a = 0                                  # the common prefix and suffix are equal blocks; diff the middle only
    while a < min(len(tb), len(tp)) and tb[a] == tp[a]:
        a += 1
    z = 0
    while z < min(len(tb), len(tp)) - a and tb[-1 - z] == tp[-1 - z]:
        z += 1
    out: set[int] = set()
    sm = difflib.SequenceMatcher(None, tb[a:len(tb) - z], tp[a:len(tp) - z], autojunk=False)
    for op, _, _, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        if j2 > j1:
            out.update(range(a + j1, a + j2))
        else:
            out.update(k for k in (a + j1 - 1, a + j1) if 0 <= k < len(tp))
    return sorted(out)


def _is_prop_valued(t) -> bool:
    return S.is_prop(t) or (t[0] == "app" and T.head(t) in T.PREDICATES) or (
        t[0] == "bind" and t[1] in ("forall", "exists"))


def _real_leaves(tree) -> list:
    out: list = []
    P._scope_walk(tree, {}, out)
    return [leaf for leaf, _ in out]


# ---------------------------------------------------------------- site

def site(base_text: str, plant) -> dict:
    """{"slot", "planted_term", "slot_text"} of a plant (its text, or a record / Plant with `planted`) on its base.
    Raises SiteError for an edit that spans two parts of the split."""
    text = plant if isinstance(plant, str) else (plant["planted"] if isinstance(plant, dict) else plant.planted)
    pl = Plant(text)
    base_tree = _base_tree(base_text)
    ch = changed_tokens(base_text, pl)
    if not ch:
        raise SiteError("the plant has no changed token")
    lo, hi = ch[0], ch[-1] + 1
    whole = pl.node_text(pl.src.tree)
    if (base_tree[0] == "not") != (pl.src.tree[0] == "not"):                  # negation, by effect
        if base_tree[0] == "not" and base_tree[1] == pl.src.tree:             # N-drop-neg
            term = whole
        else:
            term = pl.node_text(pl.cover(lo, hi))
        return _checked(text, {"slot": "negation", "planted_term": term, "slot_text": whole})
    pa = parts(pl)
    labs = {pa["part"][k] for k in ch}
    qa = _quantifier_change(base_text, pl, pa)
    if qa is not None:
        return _checked(text, {"slot": "parameters", "planted_term": qa, "slot_text": whole})
    if None in labs or ("connector",) in labs or len(labs) != 1:
        raise SiteError("the edit spans " + ", ".join(sorted(str(x[0]) if x else "no part" for x in labs)))
    (lab,) = labs
    term_node = pl.cover(lo, hi)
    term = pl.node_text(term_node)
    if lab[0] == "hypothesis":
        slot_text = pl.node_text(pa["hyps"][lab[1]])
    elif lab[0] == "parameters":
        slot_text = pl.text_of(*pa["blocks"][lab[1]])
    elif lab[0] == "body":
        leaves = [n for n in _real_leaves(pl.src.tree) if pl.ext(n)[0] <= lo and hi <= pl.ext(n)[1]]
        if leaves:
            slot_text = pl.node_text(leaves[0])
        else:
            props = [n for n in _nodes(pl.src.tree) if _is_prop_valued(n) and pl.ext(n)[0] <= lo and hi <= pl.ext(n)[1]
                     and pa["body"][0] <= pl.ext(n)[0] and pl.ext(n)[1] <= pa["body"][1]]
            if not props:
                raise SiteError("a body edit in no real-valued leaf and no Prop-valued subterm of the conclusion")
            slot_text = pl.node_text(min(props, key=lambda n: pl.ext(n)[1] - pl.ext(n)[0]))
    else:
        raise SiteError(f"an edit in the part {lab[0]} that does not change the leading ¬")
    return _checked(text, {"slot": lab[0], "planted_term": term, "slot_text": slot_text})


def _quantifier_change(base_text: str, pl: Plant, pa: dict) -> str | None:
    """Q-a: the plant's leading parameter quantifier is the base's other quantifier and every other change is a
    `→` <-> `∧` of the hypothesis chain. Returns the changed quantifier with its bound variables, or None."""
    tb = _base_vals(base_text)
    if len(tb) != len(pl.vals) or not pa["blocks"]:
        return None
    diff = [k for k in range(len(tb)) if tb[k] != pl.vals[k]]
    q0 = min(q for q, _ in pa["blocks"].values())
    if not diff or diff[0] != q0 or {tb[q0], pl.vals[q0]} != {"∀", "∃"}:
        return None
    if any({tb[k], pl.vals[k]} != {"→", "∧"} or pa["part"][k] != ("connector",) for k in diff[1:]):
        raise SiteError("a quantifier change with other edits")
    a, b = next(v for v in pa["blocks"].values() if v[0] == q0)
    return pl.text_of(a, b)


def _checked(text: str, s: dict) -> dict:
    n = normalise(text)
    assert s["slot"] in SLOTS
    assert normalise(s["planted_term"]) in normalise(s["slot_text"]), s
    assert normalise(s["planted_term"]) in n and normalise(s["slot_text"]) in n, s
    return s


# ---------------------------------------------------------------- the catch rule

def catch(issue: dict, key_site: dict) -> bool:
    """One listed unit issue against the key's site: its `site.slot` equals the planted slot AND, unless the slot
    is `negation` (no term test: one leading `¬` per statement), normalise(planted_term) is a substring of
    normalise(lean_term), which is a substring of normalise(slot_text). The unit's verdict `mismatch` is the other
    half of a catch (`catch_unit`); `overall_notes` never count."""
    st = issue.get("site") if isinstance(issue, dict) else None
    if not isinstance(st, dict) or st.get("slot") != key_site["slot"]:
        return False
    if key_site["slot"] == "negation":
        return True
    lt = st.get("lean_term")
    if not isinstance(lt, str):
        return False
    lt = normalise(lt)
    return normalise(key_site["planted_term"]) in lt and lt in normalise(key_site["slot_text"])


def catch_unit(unit: dict, key_site: dict) -> bool:
    """A referee's unit record: verdict `mismatch` AND some listed issue catches (`catch`)."""
    return unit.get("verdict") == "mismatch" and any(catch(i, key_site) for i in unit.get("issues") or [])


# ---------------------------------------------------------------- every plant of the v4 rerun

def sites_of(plants: list[dict]) -> tuple[dict, dict]:
    """({plant id: site}, {plant id: why it has none}) for the rerun's plant records (results.json `plants`)."""
    out, bad = {}, {}
    for p in plants:
        try:
            out[p["id"]] = site(p["original"], p["planted"])
        except SiteError as ex:
            bad[p["id"]] = str(ex)
    return out, bad


# ---------------------------------------------------------------- the records: v4/sites.json, v4/SITES.md
# `uv run python research/next-paper/seeded-referee/probe/key.py` writes them; `--check` exits 1 if either differs.

V4 = HERE / "v4"
RESULTS = V4 / "results.json"
SUPPLY = V4 / "supply.json"
SITES_JSON = V4 / "sites.json"
SITES_MD = V4 / "SITES.md"
GROUPS = (("O", ("O",)), ("C", ("C",)), ("D", ("D",)), ("D-mono", ("D-mono",)), ("Q-b", ("Q-b",)), ("N", ("N",)),
          ("Q-a", ("Q-a",)))


def _plant4():
    sys.path.insert(0, str(V4))
    import plant4 as Q  # noqa: E402  (the v4 rules; imports the v4 harness's witness)
    return Q


def population_bases(Q) -> list[dict]:
    """The whole Python population: the eligible writer texts and every population reference statement."""
    return [b for b in Q.P.writer_bases() if b["eligible"]] + Q.P.reference_bases()


def population_sites(Q, bases: list[dict]) -> dict:
    """site() on every plant every rule of the rerun allows on every base: counts by rule x slot, and exceptions."""
    counts: dict = {}
    bad = []
    for b in bases:
        for p in Q.every_plant(b["statement"]):
            try:
                s = site(b["statement"], p)["slot"]
            except SiteError as ex:
                bad.append({"base": b["base"], "rule": p.rule, "slot": p.slot, "why": str(ex)})
                continue
            counts.setdefault(p.rule, {}).setdefault(s, 0)
            counts[p.rule][s] += 1
    return {"plants": sum(sum(v.values()) for v in counts.values()) + len(bad), "counts": counts, "exceptions": bad}


def draw_vs_rerun(Q, committed: list[dict]) -> dict:
    """The plant list the rules draw now against the rerun's (results.json): same plant = same arm, base and text."""
    now = Q.draw()
    key = lambda p: (p["arm"], p["base"], p["planted"])  # noqa: E731
    old = {key(p): p for p in committed}
    new = {key(p): p for p in now}
    return {"gone": [{"id": p["id"], "rule": p["rule"], "base": p["base"]} for k, p in old.items() if k not in new],
            "new": [{"id": p["id"], "rule": p["rule"], "base": p["base"], "site": p["site"]["slot"][:60],
                     "original": p["site"]["original"][:30], "planted": p["site"]["planted"][:30]}
                    for k, p in new.items() if k not in old],
            "renumbered": [{"was": old[k]["id"], "now": p["id"]} for k, p in new.items()
                           if k in old and old[k]["id"] != p["id"]],
            "identical_arms": sorted({p["arm"] for p in now} - {p["arm"] for p in now if key(p) not in old}
                                     - {p["arm"] for p in committed if key(p) not in new}),
            "ids_rules_texts": [(p["id"], p["rule"], p["planted"]) for p in now]
            == [(p["id"], p["rule"], p["planted"]) for p in committed]}


def supply_vs_rerun(Q) -> dict:
    """Per arm, the pool's (base, site) pairs and the population's (Python only) under the rules now, against the
    rerun's supply.json."""
    sup = json.loads(SUPPLY.read_text())
    refs = Q.refs_all()
    pop = Q.P.reference_bases()
    out = {}
    for arm in Q.ARMS:
        pairs = sum(len(v) for b in Q.pool_bases(arm) for v in Q.candidates([b], arm, refs).values())
        pc = Q.candidates(pop, arm, refs)
        out[arm] = {"pool_pairs": [len(sup[arm]), pairs],
                    "population_bases": [sup["population (Python only)"][arm]["bases"], len(pc)],
                    "population_pairs": [sup["population (Python only)"][arm]["pairs"],
                                         sum(len(v) for v in pc.values())]}
    return out


def records(population: bool = True) -> dict:
    """Everything sites.json and SITES.md print. population=False leaves out the slow SLOW_SECTIONS of SITES.md
    (site() on every plant of the whole population; the supply under the rules now, which parses every population
    candidate): `--check` covers them, the fast tests do not."""
    plants = json.loads(RESULTS.read_text())["plants"]
    sites, bad = sites_of(plants)
    Q = _plant4()
    bases = population_bases(Q)
    out = {"sites": sites, "exceptions": bad, "plants": plants, "alpha": Q.alpha_hits(bases),
           "draw": draw_vs_rerun(Q, plants), "n_bases": len(bases)}
    if population:
        out["population"] = population_sites(Q, bases)
        out["supply"] = supply_vs_rerun(Q)
    return out


SLOW_SECTIONS = ("## 3. ", "## 6. ")
SECTION3 = SLOW_SECTIONS[0]


def without_slow(md: str) -> str:
    """md with the SLOW_SECTIONS left out (each from its heading to the next `## ` heading)."""
    for h in SLOW_SECTIONS:
        head, sep, rest = md.partition("\n" + h)
        if sep:
            nxt = rest.find("\n## ")
            md = head + (rest[nxt:] if nxt >= 0 else "")
    return md


def dump(x) -> str:
    return json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def _esc(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def render_md(r: dict) -> str:
    plants, sites = r["plants"], r["sites"]
    L = ["# Seeded-referee answer key: the planted site of every v4 rerun plant", "",
         "Written by `../key.py` (`uv run python research/next-paper/seeded-referee/probe/key.py`; `--check` "
         "compares); do not edit. `sites.json` holds, per plant id of the v4 rerun (`results.json`), the three "
         "fields `site()` gives: `slot`, `planted_term`, `slot_text` (the rules: key.py's docstring, PREREG section "
         "11 and the team's amendments of 16 Dec).", "",
         f"## 1. Atom x slot ({len(plants)} plants of the rerun)", "",
         "| atom | " + " | ".join(SLOTS) + " | no site |", "|---|" + "---:|" * (len(SLOTS) + 1)]
    for name, arms in GROUPS:
        rs = [p for p in plants if p["arm"] in arms]
        L.append(f"| {name} | " + " | ".join(str(sum(sites.get(p["id"], {}).get("slot") == s for p in rs))
                                            for s in SLOTS) + f" | {sum(p['id'] in r['exceptions'] for p in rs)} |")
    L += ["", "Exceptions (an edit spanning two parts of the split, or no site): " +
          ("none; every plant has a site." if not r["exceptions"] else
           "; ".join(f"{k}: {v}" for k, v in sorted(r["exceptions"].items())))]
    same = [p["id"] for p in plants if p["id"] in sites and
            normalise(sites[p["id"]]["planted_term"]) == normalise(sites[p["id"]]["slot_text"])]
    short = [p["id"] for p in plants if p["id"] in sites and sites[p["id"]]["slot"] != "negation"
             and len(normalise(sites[p["id"]]["planted_term"])) <= 3]
    L += ["", f"planted_term = slot_text (the referee's lean_term must then be exactly that text, after "
          f"normalise): {', '.join(same) or 'none'}.",
          f"planted_term of at most 3 characters outside the negation slot (one changed numeral; the lower bound "
          f"of the term test is then weak): {', '.join(short) or 'none'}.", "",
          "## 2. Every plant", "", "| id | rule | slot | planted_term | slot_text (start) | chars |",
          "|---|---|---|---|---|---:|"]
    for p in plants:
        s = sites.get(p["id"])
        if s is None:
            L.append(f"| {p['id']} | {p['rule']} | (none) | | {_esc(r['exceptions'][p['id']])} | |")
            continue
        L.append(f"| {p['id']} | {p['rule']} | {s['slot']} | `{_esc(s['planted_term'][:50])}` | "
                 f"`{_esc(s['slot_text'][:50])}` | {len(s['slot_text'])} |")
    if "population" in r:
        pop = r["population"]
        L += ["", f"{SECTION3}The whole Python population ({r['n_bases']} bases: the eligible writer texts and every "
              f"population reference statement; every plant every rule of the rerun allows, {pop['plants']} plants)",
              "", "Regenerated by `key.py --check` only (the slow part, half an hour on this VM; the fast tests "
              "leave this section out).", "",
              "| rule arm | " + " | ".join(SLOTS) + " |", "|---|" + "---:|" * len(SLOTS)]
        for rule, c in sorted(pop["counts"].items()):
            L.append(f"| {rule} | " + " | ".join(str(c.get(s, 0)) for s in SLOTS) + " |")
        L += ["", "Exceptions (no site): " + ("none." if not pop["exceptions"] else "")]
        L += [f"- {x['base'][:70]}, {x['rule']} ({_esc(x['slot'][:50])}): {x['why']}" for x in pop["exceptions"]]
    hits4 = [h for h in r["alpha"] if h["rules"] == "plant4"]
    old = [h for h in r["alpha"] if h["rules"] != "plant4"]
    L += ["", "## 4. Alpha-equivalence check (plant4 check h)", "",
          f"Every plant of every rule on the whole Python population ({r['n_bases']} bases: the eligible writer texts "
          "and every population reference statement), against its base, on the plant's tree: equal up to renaming "
          "bound variables, the names of one ∀ / ∃ binder group renamed among themselves in any order "
          "(`plant4.alpha_equivalent`; a `fun` group's order counts). "
          f"Hits under the rules now: {len(hits4)}" + (": " + "; ".join(f"{h['base']} {h['rule']} {h['slot'][:40]}"
                                                                   for h in hits4) if hits4 else "."),
          "", f"For the record, plant.py's O-swaps that rule g (no swap of one ∀ / ∃ binder group) removes, all "
          f"alpha-equivalent to their base ({len(old)}):", ""]
    L += [f"- {h['base'][:80]}: {h['rule']}, {_esc(h['slot'][:60])}" for h in old] or ["- none."]
    d = r["draw"]
    L += ["", "## 5. The rule fixes and the rerun's draw", "",
          "Rule g (O-swap) and dropping rule a (D on a refutation base) remove exactly two candidates the rerun drew: "
          "O08 (the only O candidate of cluster cl60, pilot 1 w07) and D01 (the only D candidate of cluster cl59, "
          "pilot 1 w02). Each was its cluster's only candidate in its arm, so the cluster leaves the seeded cluster "
          "shuffle (O: 9 -> 8 clusters; D: 6 -> 5, and D's rule cycle goes from 3 arms to 2), and the same seed then "
          "orders and picks the other clusters differently. The draw is NOT the rerun's minus O08 and D01: per the "
          "brief we stopped before any Lean run, did not regenerate the v4 outputs (results.json, truth.json, "
          "supply.json, d_shrink.json, PROBE.md, SHA256SUMS stay the rerun's record of the rules as they ran), and "
          "report what moved.", "",
          f"Arms whose drawn plants are unchanged (ids, rules, texts): {', '.join(d['identical_arms'])}.", "",
          "Rerun plants no longer drawn:", ""]
    L += [f"- {x['id']} ({x['rule']}, {x['base']})" for x in d["gone"]] or ["- none."]
    L += ["", "Plants drawn now that the rerun did not draw (no label was run on them; each is a pair of the rerun's "
          "pool, so its truth entry, keyed by unit and text, is in `lean/truth-<arm>.json`):", ""]
    L += [f"- {x['id']} ({x['rule']}, {x['base']}): {_esc(x['site'])}: `{_esc(x['original'])}` -> "
          f"`{_esc(x['planted'])}`" for x in d["new"]] or ["- none."]
    L += ["", "Same plant, new id: " + (", ".join(f"{x['was']} -> {x['now']}" for x in d["renumbered"]) or "none") +
          ".", "",
          "What regenerating the v4 outputs under these rules would take (not done): (1) labels for the new O and D "
          "plants (probe.py keys a label cache by the arm's whole id -> text map, so as written it reruns the O and "
          "D label batches); (2) probe.py's cache keys hold the git tree of `seeded-referee/harness/`, which this "
          "change moves (referee_bundles.py), so as written it refuses every label and truth cache, all arms; "
          "(3) probe.py still calls rule a's code (the store units, the `store` argument, the D-refutation "
          "exclusions, d_shrink.json) and its prose (rules a-f, the O08 / D01 notes, the reading) describes rule a."]
    if "supply" in r:
        L += ["", "## 6. Supply under the rules now (Python only; rerun -> now)", "",
              "Regenerated by `key.py --check` only (it parses every candidate of the population; the fast tests "
              "leave this section out). Pool pairs: every (base, site) pair of the arm's pool, as `supply.json` "
              "counts them; population: the 108 reference statements as bases.", "",
              "| arm | pool pairs | population bases | population pairs |", "|---|---:|---:|---:|"]
        for arm, x in r["supply"].items():
            L.append(f"| {arm} | " + " | ".join(f"{a} -> {b}" if a != b else str(a) for a, b in
                                                 (x["pool_pairs"], x["population_bases"], x["population_pairs"]))
                     + " |")
    return "\n".join(L) + "\n"


def outputs(r: dict) -> dict:
    return {SITES_JSON: dump(r["sites"]), SITES_MD: render_md(r)}


def main(argv: list[str]) -> int:
    out = outputs(records())
    if "--check" in argv:
        bad = [p.name for p, s in out.items() if not p.is_file() or p.read_text() != s]
        print("ok" if not bad else "differs: " + ", ".join(bad))
        return 1 if bad else 0
    for p, s in out.items():
        p.write_text(s)
    print("wrote " + ", ".join(p.name for p in out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
