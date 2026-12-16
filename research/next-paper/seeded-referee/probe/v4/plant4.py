"""Planting rules of the seeded-mutant referee study, revised for the v4 probe rerun (rules a-d of the team's
decision), on top of the first probe's plant.py, which is imported and never changed (its run stays the provisional
record in ../).

  a. (dropped, team decision of 16 Dec: one site in the whole population, D01, and no refutation route to certify
     it.) D has no plant on a refutation base; D on VERIFIED bases is unchanged (plant.plants_D).
  b. The D-mono strictness arm (`≤` -> `<` in the MonotoneOn3 domain) is dropped; c -> c/2 stays.
  c. Q-b: the `¬` moves past the WHOLE leading parameter block (every leading binder the split reads as a parameter,
     and every hypothesis on the parameters); drawn only on bases with a certified refutation route: the comparator's
     os_refute (witness.lit_proof of the plant's negation in normal form) can be stated for the plant.
  d. The superbee texts are excluded from the O and C draws (the frozen leanrun's wall-clock guard on the long limiter
     terms, first run: O05 = pilot 2 w08, C01 = pilot 1 w03); a named exclusion, not a redraw.
  e, f. N and Q-a: unchanged rules (plant.plants_N, plant.plants_Q's Q-a arm).
  g. O-swap (team decision, 16 Dec): no swap of two names bound by one ∀ / ∃ binder group (`∀ uL uR, ...`, every
     occurrence of both in the leaf): that is a bound-variable rename, never an error (the first rerun's O08,
     BINDER-ORDER). Swapping two arguments of one `fun` group stays: it changes the function.
  h. Every plant of every rule is checked not to be alpha-equivalent to its base (`alpha_equivalent`, on the parsed
     tree: equal up to renaming bound variables, the names of one ∀ / ∃ binder group read as a set). A hit is a
     rule bug.

Same seed and the same draw procedure as plant.py (`draw_arm`, the Q-b / N reference top-up, the D-mono units),
copied here with the revised candidate lists so the RNG is consumed exactly as there.
"""

from __future__ import annotations

import functools
import itertools
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE1 = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(PROBE1))
import plant as P  # noqa: E402  (the first run's rules; puts the frozen harness's leanterm/structure on sys.path)

ROOT = P.ROOT
V4_HARNESS = PROBE1.parent / "harness"            # the v4 comparator (seeded-referee/harness)
sys.path.insert(0, str(V4_HARNESS))                # witness / equiv / leanrun / store_units from the v4 tree
import witness as W  # noqa: E402

T, S, CEN = P.T, P.S, P.CEN
assert Path(W.__file__).resolve().parent == V4_HARNESS, "witness must be the v4 harness's"

SEED = P.SEED
TARGET = dict(P.TARGET)
PER_CLUSTER, MIN_CLUSTERS, MAX_REF_CHARS = P.PER_CLUSTER, P.MIN_CLUSTERS, P.MAX_REF_CHARS
SANITY = P.FW / "harness" / "data" / "sanity.json"
SUPERBEE = "superbee"
SUPERBEE_WHY = ("superbee text: the frozen leanrun's wall-clock guard (900 s + 5 s per obligation) stopped the first "
                "run's superbee plants (O05 on pilot 2 w08, C01 on pilot 1 w03) on the long limiter terms")
REAL = ("id", "ℝ")


def sanity_accepted() -> dict:
    return {k: v.get("accepted") for k, v in json.loads(SANITY.read_text())["units"].items()}


# rule a (D on a refutation base, the range shrunk onto a store unit's) was dropped on 16 Dec: one site in the whole
# population (D01) and no refutation route to certify it.

# ---------------------------------------------------------------- rule g: no O-swap of one ∀ / ∃ binder group

def _leaf_binders(t, scope: dict, out: list) -> None:
    """plant._scope_walk's leaves, in its order, each with {name: (binder node id, kind, group index)} of the binders
    in scope."""
    if T.is_arith(t):
        out.append((t, dict(scope)))
        return
    if t[0] == "bind":
        inner = dict(scope)
        for gi, (names, _, br) in enumerate(t[2]):
            if br != "[":
                for n in names:
                    inner[n] = (id(t), t[1], gi)
        _leaf_binders(t[3], inner, out)
        return
    for x in P.children(t):
        _leaf_binders(x, scope, out)


def bound_rename_swap(text: str, p, leaves: list | None = None) -> bool:
    """An O-swap of two names bound by one ∀ / ∃ binder group (plant.plants_O's named-state swap, `a ↔ b` in the
    slot `leaf <i>: ...`). Stencil swaps (`w 1 ↔ w 2`) swap numerals, not names, and are kept."""
    if p.rule != "O-swap":
        return False
    a, b = p.original_term.split(" ↔ ")
    if " " in a or " " in b:
        return False
    if leaves is None:
        leaves = []
        _leaf_binders(P.Src.of(text).tree, {}, leaves)
    _, scope = leaves[int(p.slot.split(":")[0].split()[1])]
    return scope[a] == scope[b] and scope[a][1] in ("forall", "exists")


def plants_O(text: str) -> list:
    return split_O(text)[0]


def split_O(text: str) -> tuple[list, list]:
    """plant.plants_O's plants: (those rule g keeps, the O-swaps of one ∀ / ∃ binder group it removes)."""
    leaves: list = []
    _leaf_binders(P.Src.of(text).tree, {}, leaves)
    keep, gone = [], []
    for p in P.plants_O(text):
        (gone if bound_rename_swap(text, p, leaves) else keep).append(p)
    return keep, gone


# ---------------------------------------------------------------- check h: a plant is not alpha-equivalent to its base

def _db(t, env: dict, depth: int, perm: dict):
    """t with every bound name replaced by its binder's (depth, group, position) (de Bruijn style); free names and
    constants kept. perm {(binder id, group): order} gives a ∀ / ∃ group's names another order."""
    k = t[0]
    if k == "id":
        return ("bv", env[t[1]]) if t[1] in env else t
    if k == "num":
        return t
    if k == "bind":
        inner = dict(env)
        groups = []
        for gi, (names, ty, br) in enumerate(t[2]):
            ty2 = None if ty is None else _db(ty, inner, depth, perm)
            order = perm.get((id(t), gi), range(len(names)))
            for j, n in zip(order, names):
                inner[n] = (depth, gi, j)
            groups.append((len(names), ty2, br))
        return ("bind", t[1], tuple(groups), _db(t[3], inner, depth + 1, perm))
    out = [k]
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out.append(_db(x, env, depth, perm))
        elif isinstance(x, tuple):
            out.append(tuple(_db(y, env, depth, perm) if isinstance(y, tuple) and y and isinstance(y[0], str) else y
                             for y in x))
        else:
            out.append(x)
    return tuple(out)


def _quant_groups(t, out: list) -> list:
    """(binder id, group, size) of every ∀ / ∃ group of two or more names (their order is free: `∀ x y` is
    `∀ y x`)."""
    if t[0] == "bind":
        for gi, (names, ty, _) in enumerate(t[2]):
            if t[1] in ("forall", "exists") and len(names) > 1:
                out.append((id(t), gi, len(names)))
            if ty is not None:
                _quant_groups(ty, out)
        _quant_groups(t[3], out)
    elif t[0] not in ("num", "id"):
        for x in P.children(t):
            _quant_groups(x, out)
    return out


def alpha_equivalent(a: str, b: str) -> bool:
    """The two statements' parses are equal up to renaming bound variables, a ∀ / ∃ group's names in any order (the
    names of one group are renamed among themselves: `∀ x y, P x y` is `∀ x y, P y x`; `∀ x y, P x x` is not)."""
    return alpha_equivalent_trees(T.parse(a), T.parse(b))


def _names_only(a, b) -> bool:
    """a and b differ at most in names (identifiers, binder names): necessary for alpha-equivalence. A shared
    subtree (a rule's tree reuses the base's off the edit) is equal at once."""
    if a is b:
        return True
    if a[0] != b[0] or len(a) != len(b):
        return False
    if a[0] == "id":
        return True
    if a[0] == "num":
        return a == b
    if a[0] == "bind":
        if a[1] != b[1] or len(a[2]) != len(b[2]):
            return False
        for (na, ta, ba), (nb, tb, bb) in zip(a[2], b[2]):
            if len(na) != len(nb) or ba != bb or (ta is None) != (tb is None) or (
                    ta is not None and not _names_only(ta, tb)):
                return False
        return _names_only(a[3], b[3])
    for x, y in zip(a[1:], b[1:]):
        xn = isinstance(x, tuple) and bool(x) and isinstance(x[0], str)
        if xn:
            if not (isinstance(y, tuple) and y and isinstance(y[0], str)) or not _names_only(x, y):
                return False
        elif isinstance(x, tuple):
            if not isinstance(y, tuple) or len(x) != len(y) or not all(_names_only(u, v) for u, v in zip(x, y)):
                return False
        elif x != y:
            return False
    return True


def alpha_equivalent_trees(ta, tb, want=None) -> bool:
    """alpha_equivalent on two parses (want: _db of ta, if already made)."""
    if not _names_only(ta, tb):
        return False
    want = _db(ta, {}, 0, {}) if want is None else want
    groups = _quant_groups(tb, [])
    orders = [list(itertools.permutations(range(n))) for _, _, n in groups]
    if math.prod(len(o) for o in orders) > 5040:
        raise ValueError("too many binder-group orders to try")
    return any(_db(tb, {}, 0, {(g[0], g[1]): o for g, o in zip(groups, combo)}) == want
               for combo in itertools.product(*orders))


@functools.lru_cache(maxsize=4)
def _base_tree(base: str):
    return T.parse(base)


def _plant_tree(p):
    return p.expect if p.expect is not None else T.parse(p.planted)


def check_not_alpha(base: str, p) -> None:
    """Check h on one plant (after plant.check_plant, so its tree `expect`, when it has one, is its parse)."""
    if alpha_equivalent_trees(_base_tree(base), _plant_tree(p)):
        raise AssertionError(f"{p.rule} ({p.slot}): the plant is alpha-equivalent to its base")


def every_plant(text: str, o: list | None = None) -> list:
    """Every plant every rule of this rerun allows on a statement (all arms, before any draw; o: its O plants, if
    already made)."""
    return ((plants_O(text) if o is None else o) + P.plants_C(text) + P.plants_D(text)
            + [p for p in P.plants_D_mono(text)
            if p.rule == "D-mono-half"] + [p for p in P.plants_Q(text) if p.rule == "Q-a"] + plants_Qb(text)
            + P.plants_N(text))


def alpha_hits(bases: list[dict]) -> list[dict]:
    """Every plant of every rule on the bases that is alpha-equivalent to its base, with (for the record) plant.py's
    O-swaps that rule g removes: [{base, rule, slot, rules}]. A plant's tree is the one its rule built (`expect`, which
    plant.check_plant requires to be its parse, on every candidate of every draw); parsed when it has none."""
    out = []
    for b in bases:
        text = b["statement"]
        ta = _base_tree(text)
        keep, old = split_O(text)
        for rules, ps in (("plant4", every_plant(text, keep)), ("plant.py O-swap, excluded by rule g", old)):
            for p in ps:
                if alpha_equivalent_trees(ta, _plant_tree(p)):
                    out.append({"base": b["base"], "rule": p.rule, "slot": p.slot, "rules": rules})
    return out


# ---------------------------------------------------------------- rule c: Q-b past the whole parameter block

def param_block(t):
    """The leading parameter block of t (no leading `¬`): every leading ∀ binder the split reads as a real parameter
    (typed ℝ or untyped), every `(h : P)` binder and `→` hypothesis on the parameters; returns (names, the conclusion
    node, number of hypotheses) or None (no parameter, or the block ends inside one binder group list)."""
    names: list[str] = []
    nh = 0
    node = t
    while True:
        if node[0] == "bind" and node[1] == "forall":
            groups = node[2]
            k = 0
            for ns, ty, br in groups:
                if br == "[":
                    break
                if ty is None or ty == REAL:
                    names += list(ns)
                elif S.on_params(T.normalize(ty), set(names)):
                    nh += 1
                else:
                    break
                k += 1
            if k == 0:
                break
            if k < len(groups):
                return None
            node = node[3]
            continue
        if node[0] == "bin" and node[1] == "→" and S.on_params(T.normalize(node[2]), set(names)):
            nh += 1
            node = node[3]
            continue
        break
    if not names or node is t:
        return None
    return names, node, nh


def plants_Qb(text: str) -> list:
    src = P.Src.of(text)
    neg, t = P.peel(src.tree)
    if not neg:
        return []
    blk = param_block(t)
    if not blk:
        return []
    names, concl, nh = blk
    a_not, b_not = src.char_span(src.tree)
    a_in, b_in = src.char_span(t)
    a_c, b_c = src.char_span(concl)
    pc = text[a_c:b_c]
    neg_c = f"¬ {pc}" if concl[0] == "app" else f"¬ ({pc})"
    planted = text[:a_not] + text[a_in:a_c] + neg_c + text[b_c:b_in] + text[b_not:]
    exp = P.replace_nodes(t, {id(concl): ("not", concl)})
    return [P.Plant("Q", "Q-b", f"¬ moved past the whole parameter block (∀ {' '.join(names)} and {nh} hypotheses)",
                    "¬ (∀ …, … → P)", "∀ …, … → ¬ P", planted, exp)]


def refutation_route(planted: str) -> dict | None:
    """The comparator's os_refute for a statement (witness.lit_proof of its negation in normal form), or None if it
    cannot be stated (the route the truth probe runs; here only asked whether it exists)."""
    try:
        s = S.split(planted)
    except (T.ParseError, S.StructureError):
        return None
    q = s.quant or "forall"
    return W.lit_proof(s.names, s.hyps, s.body, not s.neg, "exists" if q == "forall" else "forall")


# ---------------------------------------------------------------- candidates per arm (rules a-h)

def is_superbee(b: dict) -> bool:
    return SUPERBEE in b["key"] or SUPERBEE in b["base"]


def candidates(bases: list[dict], arm: str, refs: dict) -> dict:
    """{base id: the plants of the arm on it} under the revised rules."""
    out = {}
    for b in bases:
        text = b["statement"]
        if arm == "D":
            if S.split(refs[b["key"]]["statement"]).neg:  # rule a dropped: no D plant on a refutation base
                ps = []
            else:
                ps = [p for p in P.plants_D(text) if p.rule in ("D-open", "D-close", "D-half")]
        elif arm == "D-mono":
            ps = [p for p in P.plants_D_mono(text) if p.rule == "D-mono-half"]           # rule b
        elif arm == "Q-a":
            ps = [p for p in P.plants_Q(text) if p.rule == "Q-a"]
        elif arm == "Q-b":
            ps = [p for p in plants_Qb(text) if refutation_route(p.planted) is not None]   # rule c
        else:
            if arm in ("O", "C") and is_superbee(b):                                      # rule d
                continue
            fn = plants_O if arm == "O" else P.RULES[arm]                                 # rule g
            ps = [p for p in fn(text) if P._arm(p) == arm]
        for p in ps:
            P.check_plant(text, p)
            check_not_alpha(text, p)                                                      # check h
        if ps:
            out[b["base"]] = ps
    return out


def draw_arm(arm: str, bases: list[dict], target: int, rng: random.Random, cand: dict):
    """plant.draw_arm with the candidate lists given (the same RNG calls in the same order)."""
    by_cl: dict[str, list[dict]] = {}
    for b in bases:
        if b["base"] in cand:
            by_cl.setdefault(b["cluster"], []).append(b)
    clusters = sorted(by_cl)
    rng.shuffle(clusters)
    for c in clusters:
        by_cl[c].sort(key=lambda b: b["base"])
        rng.shuffle(by_cl[c])
    rules = sorted({p.rule for ps in cand.values() for p in ps})
    rng.shuffle(rules)
    picks, used = [], set()
    for rnd in range(PER_CLUSTER):
        for c in clusters:
            if len(picks) >= target:
                break
            bs = by_cl[c]
            b = bs[rnd % len(bs)]
            p = P._pick(rng, cand[b["base"]], rules[len(picks) % len(rules)], used)
            if p is None:
                continue
            used.add((p.rule, p.slot, p.planted))
            picks.append((b, p))
    return picks


def refs_all() -> dict:
    return json.loads((P.HARNESS / "data" / "references.json").read_text())["references"]


def draw(seed: int = SEED) -> list[dict]:
    """Every plant of the rerun, in plant.draw's order and id scheme."""
    wb = [b for b in P.writer_bases() if b["eligible"]]
    refs_b = P.reference_bases()
    refs = refs_all()
    plants: list = []

    def add(arm, picks):
        plants.extend((arm, b, p) for b, p in picks)

    for arm in ("O", "C", "D", "Q-a"):
        add(arm, draw_arm(arm, wb, TARGET[arm], random.Random(f"{seed}:{arm}"), candidates(wb, arm, refs)))
    for arm in ("Q-b", "N"):
        rng = random.Random(f"{seed}:{arm}")
        picks = draw_arm(arm, wb, TARGET[arm], rng, candidates(wb, arm, refs))
        have = {b["cluster"] for b, _ in picks}
        pool = candidates([r for r in refs_b if r["cluster"] not in have and len(r["statement"]) <= MAX_REF_CHARS],
                          arm, refs)
        cl_units: dict[str, list[dict]] = {}
        for r in refs_b:
            if r["base"] in pool:
                cl_units.setdefault(r["cluster"], []).append(r)
        order = sorted(cl_units)
        rng.shuffle(order)
        for c in order:
            if len({b["cluster"] for b, _ in picks}) >= MIN_CLUSTERS and len(picks) >= TARGET[arm]:
                break
            us = sorted(cl_units[c], key=lambda r: r["base"])
            u = us[rng.randrange(len(us))]
            room = min(PER_CLUSTER, TARGET[arm] - len(picks))
            picks += draw_arm(arm, [u], room, rng, {u["base"]: pool[u["base"]]})
        add(arm, picks)
    rng = random.Random(f"{seed}:D-mono")
    units = []
    for c in P.MONO_CLUSTERS:
        us = sorted((r for r in refs_b if r["cluster"] == c), key=lambda r: r["base"])
        units.append(us[rng.randrange(len(us))])
    add("D-mono", draw_arm("D-mono", units, TARGET["D-mono"], rng, candidates(units, "D-mono", refs)))
    out = []
    count: dict[str, int] = {}
    for arm, b, p in plants:
        pre = {"Q-a": "Qa", "Q-b": "Qb", "D-mono": "Dm"}.get(arm, arm)
        count[pre] = count.get(pre, 0) + 1
        out.append({"id": f"{pre}{count[pre]:02d}", "atom": p.atom, "arm": arm, "rule": p.rule, "unit": b["key"],
                    "cluster": b["cluster"], "claims": b["claims"], "verdict": b["verdict"], "base": b["base"],
                    "base_kind": b["kind"], "base_label": b["base_label"], "original": b["statement"],
                    "planted": p.planted, "site": p.site(), "note": p.note})
    return out


# ---------------------------------------------------------------- the pools (exclusions, supply)

ARMS = ("O", "C", "D", "Q-a", "Q-b", "N", "D-mono")


def pool_bases(arm: str) -> list[dict]:
    """Every base the arm's draw may use: the eligible writer texts, plus (Q-b, N) the reference statements of at
    most MAX_REF_CHARS characters, (D-mono) the reference statements of the four MonotoneOn3 clusters."""
    wb = [b for b in P.writer_bases() if b["eligible"]]
    refs_b = P.reference_bases()
    if arm == "D-mono":
        return [r for r in refs_b if r["cluster"] in P.MONO_CLUSTERS]
    if arm in ("Q-b", "N"):
        return wb + [r for r in refs_b if len(r["statement"]) <= MAX_REF_CHARS]
    return wb


def exclusions() -> dict:
    """The bases each revised rule leaves out, and why (PROBE.md lists them)."""
    wb = [b for b in P.writer_bases() if b["eligible"]]
    out = {"superbee": [b["base"] for b in wb if is_superbee(b)], "Q-b": []}
    for b in pool_bases("Q-b"):
        ps = plants_Qb(b["statement"])
        if ps and refutation_route(ps[0].planted) is None:
            try:
                kind = W.kind(S.split(ps[0].planted).body) or "no predicate the deciders read"
            except (T.ParseError, S.StructureError) as ex:
                kind = f"no split ({ex})"
            out["Q-b"].append({"base": b["base"], "cluster": b["cluster"], "literal": kind,
                               "why": "no os_refute can be stated: the comparator cannot prove the literal true at a "
                                      "point of the range (witness.decide proves only NonnegComb and identities)"})
    return out


if __name__ == "__main__":
    for x in draw():
        print(x["id"], x["rule"], x["cluster"], x["base"][:50], "|", x["site"]["slot"][:70], "|",
              x["site"]["original"][:30], "->", x["site"]["planted"][:30])
