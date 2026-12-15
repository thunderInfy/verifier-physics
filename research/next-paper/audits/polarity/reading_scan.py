"""Polarity audit, reading-agreement scores (READING_AGREEMENT.md): every reader-pair disagreement behind an agreement
number that papers/scheme-claims cites, checked for a difference in polarity (layer A: the `polarity` field; the
named-claims format of outside sets 1-3: a component's `negated` flag).

Usage, from the repository root (the cross-family rows import benchmark/crossfamily/measures.py, which needs the
project environment): uv run python research/next-paper/audits/polarity/reading_scan.py

Standard library only; reads committed files, writes nothing, runs no checker. Deterministic output.

For each cited number, over the pairs that number counts as disagreements:
  (i)   the two readings differ in polarity: both readers give claims (components), and the multiset of polarity
        values differs, or, claim by claim in the scorer's own pairing, a polarity value differs;
  (ii)  (i), and the two readings are the same claims up to a polarity change and what it compensates (RULE_E);
  (iii) (i), and not (ii): a genuine disagreement.
A pair in which one reader gives claims and the other a reason code (or nothing) has no polarity pair; it is
counted apart ("no pair"), and so is the scorer's per-slot count, which marks every slot of such an item.

RULE_E (layer A). Two claims are equivalent up to polarity iff they are equal in every compared field, or equal in
every compared field but `polarity` and `property_params.order` / `.bound`, where the property is an order
property (order_of_accuracy, convergence_rate), the orders are integers (or one symbol with an integer offset,
"r-1", "m+1"), and one of
    negative at_least p   <->   positive at_most  p-1     (not order >= p  iff  order <= p-1, orders integral)
    negative at_most  p   <->   positive at_least p+1     (not order <= p  iff  order >= p+1)
holds. Two readings (items) are equivalent iff they have the same number of claims and some one-to-one pairing
makes every pair equal or equivalent. Two claims that differ in polarity and nothing else are B and not-B: never
equivalent. The schema has no other slot that a polarity change can compensate: strict and non-strict bounds
appear only inside free text (`other:` values, hypothesis tags), which a polarity change does not reach, and the
quantifier slots never carry a negation (READING_POLICY.md rule 1.2). Named-claims components (outside sets 1-3):
the same with `negated` for polarity; no checker claim in those files is the negation of another, so a component
pair that differs in `negated` is B against not-B unless its claim names differ, and then it is read by hand.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path.cwd()
B = ROOT / "benchmark"


def load_module(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def jload(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


schema = load_module("benchmark/reading_schema.py", "reading_schema")
ORDER_PROPS = schema.ORDER_PROPERTIES

# ------------------------------------------------------------------ RULE_E, layer A

_SYM = re.compile(r"^([A-Za-z]\w*)?([+-]\d+)?$")


def _order(v):
    """An order as (symbol or None, integer offset), or None if it is not of that shape ("high", "2r-1", ...)."""
    if isinstance(v, int) and not isinstance(v, bool):
        return (None, v)
    if isinstance(v, str):
        m = _SYM.match(v.replace(" ", ""))
        if m and (m.group(1) or m.group(2)):
            return (m.group(1), int(m.group(2) or 0))
    return None


def claims_equivalent(a: dict, b: dict) -> str:
    """'equal', 'equivalent' (RULE_E), or 'differ'."""
    if a == b:
        return "equal"
    if a["polarity"] == b["polarity"] or a["property"] != b["property"] or a["property"] not in ORDER_PROPS:
        return "differ"
    rest = lambda c: {k: v for k, v in c.items() if k not in ("polarity", "property_params")}
    pa, pb = dict(a["property_params"]), dict(b["property_params"])
    oa, ob = _order(pa.pop("order")), _order(pb.pop("order"))
    ba, bb = pa.pop("bound"), pb.pop("bound")
    if rest(a) != rest(b) or pa != pb or oa is None or ob is None or oa[0] != ob[0]:
        return "differ"
    neg, pos = (a, b) if a["polarity"] == "negative" else (b, a)
    (bn, on), (bp, op) = ((ba, oa), (bb, ob)) if neg is a else ((bb, ob), (ba, oa))
    if bn == "at_least" and bp == "at_most" and op[1] == on[1] - 1:
        return "equivalent"
    if bn == "at_most" and bp == "at_least" and op[1] == on[1] + 1:
        return "equivalent"
    return "differ"


def forms_equivalent(fa: dict, fb: dict) -> bool:
    """Two item forms (schema.item_form) are the same claims up to RULE_E."""
    ca, cb = fa.get("claims"), fb.get("claims")
    if ca is None or cb is None or len(ca) != len(cb) or len(ca) > 8:
        return False
    return any(all(claims_equivalent(x, y) != "differ" for x, y in zip(ca, perm))
               for perm in itertools.permutations(cb))


def polarity_differs(fa: dict, fb: dict) -> bool:
    """(i) on two layer-A item forms."""
    ca, cb = fa.get("claims"), fb.get("claims")
    if ca is None or cb is None:
        return False
    neg = lambda cs: sum(c["polarity"] == "negative" for c in cs)
    if neg(ca) != neg(cb):
        return True
    return len(ca) == len(cb) and [c["polarity"] for c in ca] != [c["polarity"] for c in cb]


def self_test() -> list[str]:
    """RULE_E on made-up claims: the equivalent order pair and the literal negation."""
    base = {"scope": "class", "class_family": "weno", "instance_name": None, "property": "order_of_accuracy",
            "class_params": {"time": "unspecified", "problem": "unspecified", "dimension": "unspecified"},
            "property_params": {"order": 3, "bound": "at_least", "in": "unspecified", "norm": "unspecified",
                                "region": "unspecified"},
            "quantifier": {"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
            "polarity": "negative", "direction": "sufficient", "hypotheses": [], "alternative": [], "sub_checks": []}
    at_most = json.loads(json.dumps(base))
    at_most.update(polarity="positive")
    at_most["property_params"].update(order=2, bound="at_most")
    sym_n = json.loads(json.dumps(base))
    sym_n["property_params"]["order"] = "m+1"
    sym_p = json.loads(json.dumps(at_most))
    sym_p["property_params"]["order"] = "m"
    flipped = json.loads(json.dumps(base))
    flipped["polarity"] = "positive"
    cases = [("not >= 3 vs <= 2", base, at_most, "equivalent"), ("not >= m+1 vs <= m", sym_n, sym_p, "equivalent"),
             ("B vs not B", base, flipped, "differ"), ("not >= 3 vs <= 3", base, {**at_most, "property_params": {
                 **at_most["property_params"], "order": 3}}, "differ")]
    out = []
    for name, x, y, want in cases:
        got = claims_equivalent(x, y)
        assert got == want, (name, got)
        out.append(f"  self-test {name}: {got}")
    return out


# ------------------------------------------------------------------ report helpers

LINES: list[str] = []
TABLE: list[tuple] = []


def say(s: str = "") -> None:
    LINES.append(s)


def row(number: str, value: str, disagreements: int, nopair: int, i: int, ii: int, iii: int) -> None:
    TABLE.append((number, value, disagreements, nopair, i, ii, iii))


# ------------------------------------------------------------------ A. reading policy, rounds 1 and 2 (layer A)

def policy_round(tag: str, r1: str, r2: str, record: str, bar_ids: list[str], form_fn) -> dict:
    d = "benchmark/policy_dev/"
    A = {e["id"]: e for e in jload(d + r1)["items"]}
    Bm = {e["id"]: e for e in jload(d + r2)["items"]}
    pairs = [(i, form_fn(A[i]), form_fn(Bm[i])) for i in bar_ids]
    dis = [(i, a, b) for i, a, b in pairs if a != b]
    slot = [i for i, a, b in pairs if not __import__("compare").field_agrees(a, b, "polarity")]
    nopair = [i for i, a, b in dis if "claims" not in a or "claims" not in b]
    one = [(i, a, b) for i, a, b in dis if polarity_differs(a, b)]
    two = [x for x in one if forms_equivalent(x[1], x[2])]
    say(f"{tag}: bar subset {len(pairs)} items, identical {len(pairs) - len(dis)}, disagreements {len(dis)}")
    ones = {x[0] for x in one}
    say(f"  the scorer's polarity slot marks {len(slot)} items as differing; of them "
        f"{sum(i in nopair for i in slot)} are a reason code against a form and "
        f"{sum(i not in nopair and i not in ones for i in slot)} a different number of claims with no polarity "
        f"difference; (i) items outside the slot count: {sorted(ones - set(slot))}")
    say(f"  disagreements with no claim pair (a reason code on one side or both): {len(nopair)}")
    say(f"  (i) {len(one)}  (ii) {len(two)}  (iii) {len(one) - len(two)}")
    for i, a, b in one:
        say(f"  (i) {i}: {'(ii)' if (i, a, b) in two else '(iii)'}")
        for who, f in ((r1.split('_')[1][:2], a), (r2.split('_')[1][:2], b)):
            for c in f["claims"]:
                pp = c["property_params"]
                say(f"      {who}: {c['polarity']} {c['property']} {json.dumps(pp, sort_keys=True)} "
                    f"family {c['class_family']} quantifier {json.dumps(c['quantifier'], sort_keys=True)} "
                    f"hypotheses {c['hypotheses']}")
    neg_items = [i for i, a, b in pairs if any(c["polarity"] == "negative" for f in (a, b) for c in f.get("claims", []))]
    say(f"  bar items with a negative claim on either side: {len(neg_items)} "
        f"({sum(1 for i, a, b in pairs if i in neg_items and a == b)} of them identical): {', '.join(neg_items)}")
    return {"pairs": pairs, "dis": dis, "slot": slot, "nopair": nopair, "one": one, "two": two, "neg_items": neg_items}


def kappa_rows(tag: str, r: dict, recorded: dict) -> None:
    """The two kappa slots: items whose category (compare.category: the slot's values over the claims, or the
    reason code) differs between the readers, and (i) among them. The kappa is recomputed and must match."""
    C = __import__("compare")
    ones = {x[0]: x for x in r["one"]}
    for slot in ("property", "class_family"):
        cats = [(C.category(a, slot), C.category(b, slot)) for _, a, b in r["pairs"]]
        k = C.kappa(cats)
        assert f"{k['kappa']:.3f}" == recorded[slot], (tag, slot, k["kappa"])
        dis = [i for (i, a, b), (x, y) in zip(r["pairs"], cats) if x != y]
        one = [i for i in dis if i in ones]
        two = [i for i in one if ones[i] in r["two"]]
        nopair = sum(1 for i, a, b in r["pairs"] if i in dis and ("claims" not in a or "claims" not in b))
        say(f"  {tag} kappa {slot} {k['kappa']:.3f}: categories differ on {len(dis)} items; (i) {one}")
        row(f"{'policy' if tag == 'round 1' else 'policy2'}.kappa.{'family' if slot == 'class_family' else slot}",
            recorded[slot], len(dis), nopair, len(one), len(two), len(one) - len(two))


def policy() -> None:
    sys.path.insert(0, str(B / "policy_dev"))
    a = jload("benchmark/policy_dev/agreement.json")
    bar1 = [it["id"] for it in a["items"] if it["in_S"] and not it["excluded"]]
    assert len(bar1) == a["bar"]["n"] == 219
    # round 1's record: which canonical order reproduces it (the v1 sort key or the total one)
    rec1 = a["sets"]["S_minus_18"]["full"]["full_form"]["n_agree"]
    r = policy_round("round 1 (readings_a1 vs readings_a2, agreement.json)", "readings_a1.json", "readings_a2.json",
                     "agreement.json", bar1, schema.item_form)
    agree = len(r["pairs"]) - len(r["dis"])
    if agree != rec1:
        r = policy_round("round 1 (v1 order)", "readings_a1.json", "readings_a2.json", "agreement.json", bar1,
                         schema.item_form_v1)
        agree = len(r["pairs"]) - len(r["dis"])
    assert agree == rec1 == 133, agree
    assert len(r["slot"]) == 219 - a["sets"]["S_minus_18"]["full"]["fields"]["polarity"]["n_agree"]
    row("policy.agree, policy.rate (round 1, identical readings)", "133 of 219, 60.7%", len(r["dis"]),
        len(r["nopair"]), len(r["one"]), len(r["two"]), len(r["one"]) - len(r["two"]))
    kappa_rows("round 1", r, {"property": "0.914", "class_family": "0.847"})

    r2 = jload("benchmark/policy_dev/round2.json")
    bar2 = r2["subsets"]["bar"]["ids"]
    assert len(bar2) == 208
    q = policy_round("round 2 (readings_b1 vs readings_b2, round2.json)", "readings_b1.json", "readings_b2.json",
                     "round2.json", bar2, schema.item_form)
    assert len(q["pairs"]) - len(q["dis"]) == r2["subsets"]["bar"]["full"]["full_form"]["n_agree"] == 167
    assert len(q["slot"]) == 208 - r2["subsets"]["bar"]["full"]["fields"]["polarity"]["n_agree"]
    row("policy2.agreement / .smallest / .fewer (round 2)", "167 of 208 (80.3%)", len(q["dis"]), len(q["nopair"]),
        len(q["one"]), len(q["two"]), len(q["one"]) - len(q["two"]))
    kappa_rows("round 2", q, {"property": "0.950", "class_family": "0.945"})
    fields = r2["subsets"]["bar"]["full"]["fields"]
    say(f"  round 2 per-slot disagreements (policy2.dis.*; polarity is one of the 'rest', 7 to 11): polarity "
        f"{fields['polarity']['n'] - fields['polarity']['n_agree']}, items {sorted(q['slot'])}")
    s_one = [x for x in q["one"] if x[0] in q["slot"]]
    s_two = [x for x in q["two"] if x[0] in q["slot"]]
    row("policy2.dis.* (items differing per slot; the polarity slot's count is inside '7 to 11')",
        f"polarity slot {len(q['slot'])}", len(q["slot"]), sum(i in q["nopair"] for i in q["slot"]), len(s_one),
        len(s_two), len(s_one) - len(s_two))
    # secondary endpoint: claims sent to different layer-B entries; an entry carries `negated`
    by = {it["id"]: it for it in r2["items"]}
    dis_items = [i for i in bar2 if "disagree" in by[i]["secondary"]]
    n_dis = sum(by[i]["secondary"].count("disagree") for i in bar2)
    with_neg = [i for i in dis_items if i in q["neg_items"]]
    say(f"  secondary endpoint: {n_dis} claims sent to different entries, in {len(dis_items)} items; items among them "
        f"with a negative claim on either side: {len(with_neg)}")
    row("policy2.secondary (same layer-B entry)", "258 of 280 claims", n_dis, 0, 0, 0, 0)


# ------------------------------------------------------------------ B. outside sets 1-3, A1 vs A2 (named claims)

# tag -> (scorer module, A1 file, A2 file, the cited agreement as the scorer returns it)
V1 = {"heldout": ("benchmark/outside/run_heldout.py", "heldout_readings.json", "heldout_readings_a2.json",
                  {"same_statable_items": 22, "items": 24, "same_primary_reason": 31, "both_unformalized_fields": 40,
                   "same_kinds_quantifiers": 4, "both_formalized_fields": 4}),
      "v2": ("benchmark/outside_v2/run_v2.py", "readings.json", "readings_a2.json",
             {"same_statable_items": 18, "items": 22, "same_primary_reason": 27, "both_unformalized_fields": 33,
              "same_kinds_quantifiers": 0, "both_formalized_fields": 4}),
      "v3": ("benchmark/outside_v3/run_v3.py", "readings.json", "readings_a2.json",
             {"same_statable_items": 11, "items": 12, "same_primary_reason": 21, "both_unformalized_fields": 22,
              "both_formalized_fields": 0, "policy_disagreements": 2})}
FIELDS = ("alone", "with_hypotheses")
TAB: dict = {}


def outside_v1() -> None:
    """Each scorer's own `agreement` (asserted against the cited numbers), then, on the same pairing, every field
    both readers formalized: its `kinds` (claim, relation, negated, form, regime, n_cp) per reading."""
    for tag, (rel, f1, f2, cited) in V1.items():
        sys.path.insert(0, str((ROOT / rel).parent))
        m = load_module(rel, f"scan_{tag}")
        a1, a2 = m.load(f1), m.load(f2)
        ag = m.agreement(a1, a2, m.items()) if tag == "v3" else m.agreement(a1, a2)
        for k, v in cited.items():
            assert ag[k] == v, (tag, k, ag[k], v)
        fields_of = m.D.fields_of if tag == "heldout" else m.fields_of
        a2f = m.a2_formal if tag == "heldout" else (lambda e: e)
        unf = lambda e: {f for u in e["unformalized"] for f in fields_of(u)}
        by1 = {e["id"]: e for e in a1["items"]}
        kinds_dis, one, neg_rows = 0, [], []
        for e2 in a2["items"]:
            e1, e2f = by1[e2["id"]], a2f(e2)
            u1, u2 = unf(e1), unf(e2)
            for f in FIELDS:
                r1 = [r for r in e1["readings"] if f in fields_of(r)]
                r2 = [r for r in e2f["readings"] if f in fields_of(r)]
                if any(c.get("negated") for r in r1 + r2 for c in m.formal(r)):
                    neg_rows.append(f"{e2['id']} [{f}]: " + ("both formalized" if f not in u1 and f not in u2 else
                                                             "formalized by one reader only"))
                if f in u1 or f in u2:
                    continue
                k1, k2 = [m.kinds(r) for r in r1], [m.kinds(r) for r in r2]
                if k1 == k2:
                    continue
                kinds_dis += 1
                n1, n2 = (sum(k[2] for ks in kk for k in ks) for kk in (k1, k2))
                strip = lambda kk: sorted(json.dumps(k[:2] + k[3:]) for ks in kk for k in ks)
                if n1 != n2 or strip(k1) == strip(k2):
                    one.append((e2["id"], f, k1, k2))
        stat_dis = ag["items"] - ag["same_statable_items"]
        reason_dis = ag["both_unformalized_fields"] - ag["same_primary_reason"]
        assert kinds_dis == ag["both_formalized_fields"] - ag["same_kinds_quantifiers"]
        say(f"outside {tag} (A1 vs A2, {ag['items']} items; the scorer's agreement reproduces the cited numbers): "
            f"stated-or-not disagreements {stat_dis}, primary-reason disagreements {reason_dis} (neither compares a "
            f"polarity: one reader has no reading, or both give reason codes); fields both formalized "
            f"{ag['both_formalized_fields']}, kinds differ on {kinds_dis}")
        say(f"  fields with a negated component on either side: {len(neg_rows)}: {'; '.join(neg_rows) or '-'}")
        for i, f, k1, k2 in one:
            say(f"  (i) {i} [{f}]: {V1_HAND[(i, f)]}")
            say(f"      A1 kinds (claim, relation, negated, form, regime, n_cp): {json.dumps(k1)}")
            say(f"      A2 kinds: {json.dumps(k2)}")
        TAB[tag] = (stat_dis, len(ag["disagreements"]), kinds_dis, one)


# hand reading of every (i) pair of the named-claims sets (RULE_E cannot match two different claim names).
# barsukow_uzh_notes:01 (outside set 2, Theorem 6.1: upwind is "conditionally von-Neumann-stable", first order,
# under dt <= dx/|c|). A1: stable on its CFL range, consistent order 1, and its narrowing says explicitly that it
# does NOT read "conditionally" as instability beyond. A2: the same two, plus a third component, negated: "not von
# Neumann stable on all of [0, 2]" (relation sufficient), and consistency with relation `necessary`. The negated
# component has no counterpart in A1: A2 states one more claim (instability beyond the range), which A1 declined.
# Not the same claims; a genuine disagreement on whether "conditionally" asserts instability.
V1_HAND = {
    ("barsukow_uzh_notes:01", "alone"): "(iii): A2 adds a negated component A1 declined to read",
    ("barsukow_uzh_notes:01", "with_hypotheses"): "(iii): A2 adds a negated component A1 declined to read",
}


# ------------------------------------------------------------------ C. the cross-family reader (measure (a))

def crossfamily() -> None:
    sys.path.insert(0, str(B / "crossfamily"))
    import measures as M
    S = M.S
    ids, ex = S.set_ids(), set(S.exposed())
    R = M.reference_readers()
    raw = {tag: {e["id"]: e for e in M.typed(M._json(rel))["items"]} for tag, rel in M.LAYER_A.items()}
    X = {}
    for s in S.EVAL_SETS:
        o = M.load_output(s)
        X[s] = M.outcomes_layer_a(o["readings"], o["status"])
        raw[f"cross{s}"] = {e["id"]: e for e in M.typed(o["readings"])["items"]}
    v1_raw = {}
    for s in ("1", "2", "3"):
        for tag, rel in (("A1", M.PRIMARY_V1[s]), ("A2", M.SECOND_V1[s])):
            v1_raw[f"set{s}_{tag}"] = {e["id"]: e for e in M._json(rel)["items"]}

    def pols(tag, i):
        if tag in v1_raw:
            e = v1_raw[tag].get(i) or {}
            return ["negative" if c.get("negated") else "positive" for r in e.get("readings") or []
                    for c in r.get("formalization") or [] if c.get("claim")]
        e = raw[tag].get(i) or {}
        return [c["polarity"] for c in e.get("claims") or []]

    def scan(label, oa, ob, ta, tb, on, cited):
        ag = M.agreement(oa, ob, on)
        dis = [i for i in on if oa.get(i) in M.OUTCOMES and ob.get(i) in M.OUTCOMES and oa[i] != ob[i]]
        assert len(dis) == ag["n"] - ag["same"]
        one = []
        for i in dis:
            pa, pb = pols(ta, i), pols(tb, i)
            # (i): both readers give claims and their numbers of negative claims differ (an outcome compares no
            # claim pairing, so a polarity difference shows only in the counts)
            if pa and pb and pa.count("negative") != pb.count("negative"):
                one.append(i)
            say(f"  {label} disagreement {i}: {oa[i]} vs {ob[i]}; polarities {pa} vs {pb}")
        say(f"{label}: same {ag['same']} of {ag['n']}; disagreements {len(dis)}; (i) {len(one)}")
        if cited:
            assert not one, f"{cited}: a polarity difference to read by hand: {one}"
            nopair = sum(1 for i in dis if not pols(ta, i) or not pols(tb, i))
            row(cited, f"{ag['same']} of {ag['n']}", len(dis), nopair, 0, 0, 0)
        return one

    cited = {("4", "v4_r1"): "xfam.s4r1.same", ("4", "v4_r2"): "xfam.s4r2.same", ("3", "v3_r1"): "xfam.s3r1.same",
             ("3", "v3_r2"): "xfam.s3r2.same"}
    for s, ref, pinned, _ in M.comparisons():
        ro = R[ref][0]
        head = [i for i in ids[s] if i not in ex and i in ro]
        name = cited.get((s, ref))
        assert pinned == bool(name)
        scan(f"cross-family set {s} vs {ref}{'' if pinned else ' (unpinned, not cited)'}", X[s], ro, f"cross{s}",
             ref, head, name)
    # measure (b), same set of kinds: only its n is cited; its disagreements, for completeness
    for s, ref, pinned, _ in M.comparisons():
        if not pinned:
            continue
        ro, rk = R[ref]
        xk = {e["id"]: M.kinds_layer_a(e) for e in raw[f"cross{s}"].values()}
        head = [i for i in ids[s] if i not in ex and i in ro]
        kg = M.kind_agreement(xk, rk, X[s], ro, head)
        say(f"  (b) set {s} vs {ref}: same kinds {kg['same']} of {kg['n']}; differ {kg['differ']} "
            f"polarities {[(pols(f'cross{s}', i), pols(ref, i)) for i in kg['differ']]}")
    # the within-family pairs the "lower" rule compares with (not printed in the paper, but they decide xfam.sets.nd)
    for r in M.within_family():
        on = [i for i in ids[r["set"]] if i not in ex and i in R[r["a"]][0] and i in R[r["b"]][0]]
        scan(f"within-family set {r['set']} {r['a']} vs {r['b']}", R[r["a"]][0], R[r["b"]][0], r["a"], r["b"], on,
             None)
    row("xfam.c2.agree / .cp.agree / .c.agree (two leads' verdicts on candidate misses)", "11 of 15; 2 of 6; 9 of 9",
        4, 4, 0, 0, 0)


# ------------------------------------------------------------------ D. outside set 4 coverage bins

def bins() -> None:
    b = {k: jload(f"benchmark/later_readings/bins_v4_{k}.json")["entries"] for k in ("b1", "b2")}
    key = lambda e: (e["reader"], e["id"], e["claim_index"])
    k1, k2 = sorted(map(key, b["b1"])), sorted(map(key, b["b2"]))
    assert k1 == k2 and len(set(k1)) == len(k1) == 255
    dis = sum(1 for x, y in zip(sorted(b["b1"], key=key), sorted(b["b2"], key=key)) if x["bin"] != y["bin"])
    say(f"outside set 4 coverage bins: both binners bin the same {len(k1)} claims, keyed (reader, id, claim_index), "
        f"one bin each; bins differ on {dis}. A binner pair compares two bins of ONE claim, so there is no second "
        f"polarity to differ (F? is a flag on L, not a bin)")
    assert dis == 36
    row("v4.bins.raw / .kappa / .raw5 / .kappa5 / .disagree* (two binners, same claims)", "0.859 / 0.759; 36",
        36, 36, 0, 0, 0)


# ------------------------------------------------------------------ E. the rule-based baseline (freeze_run.claim_diff)

def baseline() -> None:
    probe = jload("benchmark/p2_baseline/probe/probe.json")
    txt = json.dumps(probe)
    neg_key = txt.count('"polarity": "negative"')
    fr = sorted((B / "p2_baseline" / "freeze").glob("*.json"))
    neg_out = {p.name: p.read_text(encoding="utf-8").count('"polarity": "negative"') for p in fr}
    say(f"p2 baseline probe: negative claims in probe.json {neg_key}; in freeze/*.json {neg_out}")
    row("p2base.stated / .of (rate A: outcome, not a reading comparison)", "8 of 31", 0, 0, 0, 0, 0)


# ------------------------------------------------------------------ main

def main() -> int:
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    say(f"commit {head}")
    LINES.extend(self_test())
    say()
    policy()
    say()
    outside_v1()
    stat = {"heldout": ("heldout.agree.statable / .reason", "22/24; 31/40"),
            "v2": ("v2.agree.statable / .reason", "18/22; 27/33"),
            "v3": ("v3.agree.statable / .reason / .disagreements / .policy", "11/12; 21/22; 3; 2")}
    kinds_cite = {"heldout": ("heldout.agree.kinds", "4/4"), "v2": ("v2.agree.kinds.same / .both", "0 of 4"),
                  "v3": ("v3.agree.both", "0")}
    for tag, (stat_dis, field_rows, kinds_dis, one) in TAB.items():
        n = f"items {stat_dis}, fields {field_rows}"
        row(stat[tag][0] + " (stated or not; reason codes)", stat[tag][1], n, n, 0, 0, 0)
        hand = [V1_HAND[(i, f)] for i, f, _, _ in one]
        ii = sum(h.startswith("(ii)") for h in hand)
        row(kinds_cite[tag][0], kinds_cite[tag][1], kinds_dis, 0, len(one), ii, len(one) - ii)
    say()
    crossfamily()
    say()
    bins()
    say()
    baseline()
    say()
    say("| cited number | value | disagreements scanned | no claim pair | (i) | (ii) | (iii) |")
    say("|---|---|---|---|---|---|---|")
    for t in TABLE:
        say("| " + " | ".join(map(str, t)) + " |")
    total_ii = sum(t[5] for t in TABLE)
    say()
    say(f"(ii) over every cited number: {total_ii}")
    print("\n".join(LINES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
