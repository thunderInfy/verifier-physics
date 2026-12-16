"""Planting rules of the seeded-mutant referee study, revised for the v4 probe rerun (rules a-d of the team's
decision), on top of the first probe's plant.py, which is imported and never changed (its run stays the provisional
record in ../).

  a. D on a refutation base (`¬ ∀ x ∈ range, P`): the range is shrunk onto where P holds, so the plant is false. A
     sub-range counts only if a VERIFIED store unit of the same scheme states P on it (the store unit's own Lean
     statement, a theorem of the store's Lean run, `store_units.json`); a spec's own range alone does not count.
     "Same scheme" is checked as text: the store unit's split body, its parameter renamed to the base reference's,
     equals the base reference's split body (same predicate, same update, same parameter scale). One plant per
     range-hypothesis site: that site's endpoint is moved to the store unit's endpoint, and the new range must lie
     inside the store unit's range and strictly inside the base's. Every other site is skipped and listed
     (`d_shrink`). D on VERIFIED bases is unchanged (plant.plants_D).
  b. The D-mono strictness arm (`≤` -> `<` in the MonotoneOn3 domain) is dropped; c -> c/2 stays.
  c. Q-b: the `¬` moves past the WHOLE leading parameter block (every leading binder the split reads as a parameter,
     and every hypothesis on the parameters); drawn only on bases with a certified refutation route: the comparator's
     os_refute (witness.lit_proof of the plant's negation in normal form) can be stated for the plant.
  d. The superbee texts are excluded from the O and C draws (the frozen leanrun's wall-clock guard on the long limiter
     terms, first run: O05 = pilot 2 w08, C01 = pilot 1 w03); a named exclusion, not a redraw.
  e, f. N and Q-a: unchanged rules (plant.plants_N, plant.plants_Q's Q-a arm).

Same seed and the same draw procedure as plant.py (`draw_arm`, the Q-b / N reference top-up, the D-mono units),
copied here with the revised candidate lists so the RNG is consumed exactly as there.
"""

from __future__ import annotations

import json
import random
import sys
from dataclasses import dataclass
from fractions import Fraction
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
STORE_UNITS = P.FW / "harness" / "data" / "store_units.json"
SANITY = P.FW / "harness" / "data" / "sanity.json"
SUPERBEE = "superbee"
SUPERBEE_WHY = ("superbee text: the frozen leanrun's wall-clock guard (900 s + 5 s per obligation) stopped the first "
                "run's superbee plants (O05 on pilot 2 w08, C01 on pilot 1 w03) on the long limiter terms")
REAL = ("id", "ℝ")


# ---------------------------------------------------------------- rule a: D on a refutation base

def _bounds(h, p: str) -> list[tuple[str, Fraction, bool]] | None:
    """[(side, bound, strict)] of a hypothesis affine in p (`a ≤ b`, `a < b`, `≥`, `>`), or None."""
    if h[0] != "bin" or h[1] not in ("≤", "<", "≥", ">"):
        return None
    lhs, rhs = (h[2], h[3]) if h[1] in ("≤", "<") else (h[3], h[2])      # lhs ≤ rhs
    g = ("bin", "-", rhs, lhs)                                           # g(p) ≥ 0
    try:
        if T.free(g) - {p} - S.CONSTANTS:
            return None
        v = [T.ev(g, {p: Fraction(x)}) for x in (0, 1, 2)]
    except (T.Undecidable, TypeError, ZeroDivisionError):
        return None
    if not all(isinstance(x, Fraction) for x in v) or v[2] - v[1] != v[1] - v[0] or v[1] == v[0]:
        return None
    k, g0 = v[1] - v[0], v[0]
    return [("lower" if k > 0 else "upper", -g0 / k, h[1] in ("<", ">"))]


@dataclass(frozen=True)
class Interval:
    lo: Fraction | None
    lo_strict: bool
    hi: Fraction | None
    hi_strict: bool

    def text(self, p: str) -> str:
        a = "(-∞" if self.lo is None else ("(" if self.lo_strict else "[") + str(self.lo)
        b = "∞)" if self.hi is None else str(self.hi) + (")" if self.hi_strict else "]")
        return f"{p} ∈ {a}, {b}"

    def inside(self, o: "Interval") -> bool:
        """self ⊆ o."""
        lo_ok = o.lo is None or (self.lo is not None and (self.lo > o.lo or (self.lo == o.lo and (
            self.lo_strict or not o.lo_strict))))
        hi_ok = o.hi is None or (self.hi is not None and (self.hi < o.hi or (self.hi == o.hi and (
            self.hi_strict or not o.hi_strict))))
        return lo_ok and hi_ok

    def empty(self) -> bool:
        return self.lo is not None and self.hi is not None and (
            self.lo > self.hi or (self.lo == self.hi and (self.lo_strict or self.hi_strict)))


def interval(hyps: list, p: str) -> Interval | None:
    """The interval of p that the hypotheses state, or None if one of them is not an affine bound on p."""
    lo, los, hi, his = None, False, None, False
    for h in hyps:
        b = _bounds(h, p)
        if b is None:
            return None
        for side, v, strict in b:
            if side == "lower" and (lo is None or v > lo or (v == lo and strict)):
                lo, los = v, strict
            if side == "upper" and (hi is None or v < hi or (v == hi and strict)):
                hi, his = v, strict
    return Interval(lo, los, hi, his)


def sanity_accepted() -> dict:
    return {k: v.get("accepted") for k, v in json.loads(SANITY.read_text())["units"].items()}


def verified_store_units() -> list[dict]:
    """The store's VERIFIED units (store_units.json): each statement is a Lean theorem the store accepted (`theorems`).
    Source `store`: the pinned store's own Lean run. Source `10ii-sources`: arm 10.ii's sha-checked sources, the text
    at this commit (the fixed local-maximum-principle and the monotone units, accepted in Lean per arm 10.ii's
    PROVENANCE.md); their `pre-fix` variants are left out (not the store's statement today)."""
    return [u for u in json.loads(STORE_UNITS.read_text())["units"] if u["source"] in ("store", "10ii-sources")
            and u["verdict"] == "VERIFIED" and not u.get("variant")]


def shrink_sites(text: str, ref_text: str, store: list[dict] | None = None) -> dict:
    """Rule a on one refutation base (text; its unit's reference ref_text): {"plants": [Plant], "rows": [the
    d_shrink rows: base site, base range, sub-range, the store record], "skipped": [(site, why)]}, or
    {"not_refutation": True} if the reference is not a negation."""
    out = {"plants": [], "rows": [], "skipped": []}
    rs = S.split(ref_text)
    if not rs.neg:
        return {"not_refutation": True, **out}
    src = P.Src.of(text)
    p = P.cfl_param(text)
    rh = P._range_hyps(src, p)
    neg, t = P.peel(src.tree)
    lh = P.leading_hyps(src, t, p)
    if not rh:
        return out
    if len(rs.names) != 1 or not lh or len(lh[2]) != len(rh):
        out["skipped"] += [(src.src(h), "the base's hypotheses are not only a range on one CFL parameter")
                           for h, _ in rh]
        return out
    own = interval([h for h, _ in rh], p)
    ref_iv = interval(rs.hyps, rs.names[0])
    if own is None or ref_iv is None or own != ref_iv:
        out["skipped"] += [(src.src(h), "the base's range differs from its reference's (parameter scale)")
                           for h, _ in rh]
        return out
    store = verified_store_units() if store is None else store
    support = []
    for u in store:
        try:
            us = S.split(u["statement"])
        except (T.ParseError, S.StructureError):
            continue
        if us.neg or len(us.names) != 1 or (us.quant or "forall") != "forall":
            continue
        try:
            ur = S.rename_params(us, rs)
        except S.StructureError:
            continue
        if ur.body != rs.body:
            continue
        iv = interval(ur.hyps, rs.names[0])
        if iv is not None:
            support.append((u, iv))
    for h, side in rh:
        site = f"{side} endpoint: {src.src(h)}"
        b = _bounds(h, p)[0]
        cn = h[3] if CEN.closed(h[3]) and CEN.value(h[3]) is not None else (
            h[2] if CEN.closed(h[2]) and CEN.value(h[2]) is not None else None)
        expr = None if cn is None else (h[2] if cn is h[3] else h[3])
        made = False
        reasons = []
        for u, iv in sorted(support, key=lambda x: x[0]["key"]):
            end, strict = (iv.lo, iv.lo_strict) if side == "lower" else (iv.hi, iv.hi_strict)
            if end is None or end == b[1]:
                reasons.append(f"{u['key']}: same {side} endpoint")
                continue
            new = Interval(end, strict, own.hi, own.hi_strict) if side == "lower" else \
                Interval(own.lo, own.lo_strict, end, strict)
            if not new.inside(iv) or not new.inside(own) or new == own or new.empty():
                reasons.append(f"{u['key']}: moving this endpoint to {end} does not land inside the store's range "
                               f"{iv.text(p)} and strictly inside the base's")
                continue
            if strict != b[2]:
                reasons.append(f"{u['key']}: the store's endpoint has another strictness")
                continue
            if cn is None:
                reasons.append("the endpoint is not a constant")
                continue
            try:
                c2 = Fraction(T.ev(expr, {p: end}))
            except (T.Undecidable, TypeError, ZeroDivisionError):
                reasons.append("the endpoint expression has no exact value")
                continue
            new_txt = P.render(c2, P.style_of(cn))
            planted, exp = P.one_edit(src, cn, new_txt)
            pl = P.Plant("D", "D-shrink", site, src.src(cn), new_txt, planted, exp,
                         f"range {own.text(p)} -> {new.text(p)}, inside the store's {iv.text(p)} ({u['key']})")
            if any(x.planted == planted for x in out["plants"]):
                out["rows"][-1]["store_records"].append(store_record(u))
                made = True
                continue
            out["plants"].append(pl)
            out["rows"].append({"site": site, "base_range": own.text(p), "sub_range": new.text(p),
                                "planted": planted, "store_records": [store_record(u)]})
            made = True
        if not made:
            out["skipped"].append((site, "; ".join(reasons) or "no VERIFIED store unit of the same scheme states "
                                                               "P on a sub-range"))
    return out


def store_record(u: dict) -> dict:
    return {"key": u["key"], "verdict": u["verdict"], "source": u["source"], "spec_file": u.get("spec_file"),
            "lean_theorems": [t[0] for t in u.get("theorems", [])], "statement": u["statement"]}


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


# ---------------------------------------------------------------- candidates per arm (rules a-d)

def is_superbee(b: dict) -> bool:
    return SUPERBEE in b["key"] or SUPERBEE in b["base"]


def candidates(bases: list[dict], arm: str, refs: dict, store: list[dict] | None = None) -> dict:
    """{base id: the plants of the arm on it} under the revised rules."""
    out = {}
    for b in bases:
        text = b["statement"]
        if arm == "D":
            ref_text = refs[b["key"]]["statement"]
            if S.split(ref_text).neg:                      # rule a
                ps = shrink_sites(text, ref_text, store)["plants"]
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
            ps = [p for p in P.RULES[arm](text) if P._arm(p) == arm]
        for p in ps:
            P.check_plant(text, p)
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
    store = verified_store_units()
    plants: list = []

    def add(arm, picks):
        plants.extend((arm, b, p) for b, p in picks)

    for arm in ("O", "C", "D", "Q-a"):
        add(arm, draw_arm(arm, wb, TARGET[arm], random.Random(f"{seed}:{arm}"), candidates(wb, arm, refs, store)))
    for arm in ("Q-b", "N"):
        rng = random.Random(f"{seed}:{arm}")
        picks = draw_arm(arm, wb, TARGET[arm], rng, candidates(wb, arm, refs, store))
        have = {b["cluster"] for b, _ in picks}
        pool = candidates([r for r in refs_b if r["cluster"] not in have and len(r["statement"]) <= MAX_REF_CHARS],
                          arm, refs, store)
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
    add("D-mono", draw_arm("D-mono", units, TARGET["D-mono"], rng, candidates(units, "D-mono", refs, store)))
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
    refs = refs_all()
    store = verified_store_units()
    wb = [b for b in P.writer_bases() if b["eligible"]]
    out = {"superbee": [b["base"] for b in wb if is_superbee(b)], "Q-b": [], "D-refutation": []}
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
    for b in wb + [r for r in P.reference_bases()]:
        ref_text = refs[b["key"]]["statement"]
        if not S.split(ref_text).neg or not P.plants_D(b["statement"]):
            continue
        r = shrink_sites(b["statement"], ref_text, store)
        out["D-refutation"].append({"base": b["base"], "cluster": b["cluster"], "kind": b["kind"],
                                    "rows": r["rows"], "skipped": [{"site": s, "why": w} for s, w in r["skipped"]]})
    return out


if __name__ == "__main__":
    for x in draw():
        print(x["id"], x["rule"], x["cluster"], x["base"][:50], "|", x["site"]["slot"][:70], "|",
              x["site"]["original"][:30], "->", x["site"]["planted"][:30])
