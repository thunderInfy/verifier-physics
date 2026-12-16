"""Truth probe of one statement, with the comparator's own one-sided routes, applied to the statement standalone.

The v4 comparator (`seeded-referee/harness/equiv.py`, `overstrong_items`) states, for a fresh statement F with split
(push_neg normal form) `Q params, Dom ⋆ L`:
  os_prove   witness.lit_proof(params, Dom, body, neg, Q): F itself in normal form with a proof the harness writes
             (a point of the domain where witness.decide settles L in Lean, for ∃; every parameter pinned, the
             NonnegComb weights of a linear update, or an identity, for ∀); for a universal `Conserves D g`, when
             lit_proof has none, witness.conserves_proof: `exact conserves_of_telescoping Φ (by intros; <EQ battery>)`
             (the route that gave the first probe's D01 its OS-PROVED was lit_proof, this one's sibling);
  os_refute  witness.lit_proof of the negation (¬ L, the other quantifier).
Here the same calls are made on the plant's own split (its own parameter names; nothing is fitted to a reference),
plus the comparator's link between the text and the normal form those obligations restate:
  link       `(F) ↔ (NF)` by structure.NF_TAC, NF the typed normal form (equiv.py's `fbt` with F as its own
             reference: every parameter ℝ);
  neglink    `(¬ (F)) ↔ (the os_refute statement)` by NF_TAC: a check that os_refute states F's negation (recorded,
             not required; the comparator's OS-FALSE does not state it either).
truth = TRUE: link and os_prove proved; FALSE: link and os_refute proved; both: HARNESS_ERROR; otherwise UNKNOWN,
split into UNKNOWN-timeout (a stated obligation hit the heartbeat cap, or the batch hit the wall-clock guard) and
UNKNOWN-exhausted (every stated obligation finished without proving, or no route could be stated).

The conserves route's Φ: the comparator reads Φ off the reference's Conserves increment (witness.telescoping_flux).
Standalone, it is read off the statement's own increment first and, if that gives none, off its unit's reference (the
comparator's own choice); either way Lean checks the identity, so a wrong Φ only fails to prove. No new tactic.
"""

from __future__ import annotations

import hashlib
import re

import plant4 as Q

W, S, T = Q.W, Q.S, Q.T

HEARTBEAT_ERR = re.compile(r"maximum number of heartbeats|deterministic\) timeout|\(deterministic\)", re.I)


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def route_name(quant: str, neg: bool, proof: str, conserves: str | None = None, nparams: int = 1) -> str:
    if conserves:
        return f"conserves_of_telescoping (Φ from {conserves})"
    if quant == "exists":
        return "point (witness.decide at a domain point)"
    if "subst_vars" in proof:
        return "pinned point" if nparams else "no parameter (witness.decide on the literal)"
    if "nonnegComb_of" in proof:
        return "NonnegComb weights (linear update)"
    return "identity (leaf battery)"


def routes(text: str, ref_body=None) -> dict:
    """The truth obligations of one statement: {"split": None or why not, "link", "neglink", "prove": [..],
    "refute": [..]} with each obligation (statement, proof) and, for prove / refute, its route name."""
    out = {"split": None, "link": None, "neglink": None, "prove": [], "refute": [], "notes": []}
    try:
        s = S.split(text)
    except (T.ParseError, S.StructureError) as ex:
        out["split"] = f"{type(ex).__name__}: {ex}"
        return out
    q = s.quant or "forall"
    flip = "exists" if q == "forall" else "forall"
    nf = S.nf_text(s, typed=True)
    out["link"] = (f"({text}) ↔ ({nf})", S.NF_TAC)
    names, hyps, body, neg = s.names, s.hyps, s.body, s.neg
    try:
        pr = W.lit_proof(names, hyps, body, neg, q)
    except (T.Undecidable, TypeError, ZeroDivisionError, IndexError, KeyError) as ex:
        pr = None
        out["notes"].append(f"os_prove search failed in Python: {type(ex).__name__}")
    if pr:
        out["prove"].append({"statement": pr["statement"], "proof": pr["proof"],
                             "route": route_name(q, neg, pr["proof"], nparams=len(names))})
    elif not neg and q == "forall" and W.kind(body) == "Conserves":
        seen = set()
        for who, rb in (("the statement itself", body), ("its unit's reference", ref_body)):
            if rb is None:
                continue
            c = W.conserves_proof(names, hyps, body, rb)
            if c and c["phi"] not in seen:
                seen.add(c["phi"])
                out["prove"].append({"statement": c["statement"], "proof": c["proof"],
                                     "route": route_name(q, neg, c["proof"], who), "phi": c["phi"]})
        if not out["prove"]:
            out["notes"].append("conserves_of_telescoping: no Φ (neither increment has the flux-difference shape)")
    try:
        rf = W.lit_proof(names, hyps, body, not neg, flip)
    except (T.Undecidable, TypeError, ZeroDivisionError, IndexError, KeyError) as ex:
        rf = None
        out["notes"].append(f"os_refute search failed in Python: {type(ex).__name__}")
    if rf:
        out["refute"].append({"statement": rf["statement"], "proof": rf["proof"],
                              "route": route_name(flip, not neg, rf["proof"], nparams=len(names)),
                              **({"point": {k: str(v) for k, v in rf["point"].items()}} if rf.get("point") else {})})
        out["neglink"] = (f"¬ ({text}) ↔ ({rf['statement']})", S.NF_TAC)
    if not out["prove"] and not out["refute"]:
        k = W.kind(body)
        out["notes"].append("no route can be stated: " + (
            "the literal is not a predicate the deciders read" if k is None else
            f"{'¬ ' if neg else ''}{k} under {q}: witness.decide proves only NonnegComb and identities true, and "
            "found no counterexample with a Lean proof among the candidate points"))
    return out


def full_routes(text: str, key: str, ref: dict, spec_of) -> dict:
    """routes() of the statement and, where the comparator's normalizers (equiv.normalization: N1 scalar state ->
    `Fin 1 → ℝ`, N2 `∀ nu` -> `∀ lam`) rewrite it, of the rewritten text too, with the rewrite's Lean certificates
    (`F ↔ N1(F)`, `N1(F) ↔ N2(N1(F))`). As in the comparator, the rewritten text decides only if every certificate is
    proved; otherwise the raw text does."""
    import equiv as E
    rb = S.split(ref["statement"]).body
    norm = E.normalization(0, text, key, ref, spec_of)
    out = {"raw": routes(text, rb), "norm": None, "certs": [], "normalize_notes": norm["notes"]}
    if norm["items"]:
        out["certs"] = [(name.split("_")[0], stmt, proof) for name, stmt, proof in norm["items"]]
        out["norm"] = routes(norm["text"], rb)
        out["normalized_text"] = norm["text"]
    return out


def all_items(tag: str, R: dict) -> list[tuple[str, str, str]]:
    norm = items(f"{tag}n", R["norm"]) if R["norm"] else []
    out = [(f"{tag}_{c}", stmt, proof) for c, stmt, proof in R["certs"]] if norm else []
    return out + items(f"{tag}r", R["raw"]) + norm


def full_verdict(tag: str, R: dict, res: dict, errs: dict, batch_failed: bool) -> dict:
    raw = verdict(f"{tag}r", R["raw"], res, errs, batch_failed)
    if not R["norm"]:
        return {**raw, "decided_by": "raw text"}
    if not items(f"{tag}n", R["norm"]):
        return {**raw, "decided_by": "raw text (no route on the normalized text)"}
    certs = {c: ("timeout" if batch_failed else "proved" if res.get(f"{tag}_{c}") else
                 "timeout" if HEARTBEAT_ERR.search(" ".join(errs.get(f"{tag}_{c}", []))) else "failed")
             for c, _, _ in R["certs"]}
    nv = verdict(f"{tag}n", R["norm"], res, errs, batch_failed)
    if all(v == "proved" for v in certs.values()):
        return {**nv, "decided_by": "normalized text (" + ", ".join(certs) + " certified)", "certificates": certs,
                "raw_verdict": raw["truth"]}
    out = {**raw, "decided_by": "raw text (normalizer certificate not proved)", "certificates": certs}
    if raw["truth"] == "UNKNOWN-exhausted" and "timeout" in certs.values():
        out["truth"] = "UNKNOWN-timeout"
    return out


def items(tag: str, r: dict) -> list[tuple[str, str, str]]:
    """The Lean items of one statement's routes, named `<tag>_<role>` (none if no route can be stated: the link
    alone says nothing about truth)."""
    out = []
    if not r["prove"] and not r["refute"]:
        return out
    if r["link"]:
        out.append((f"{tag}_link", r["link"][0], r["link"][1]))
    if r["neglink"]:
        out.append((f"{tag}_neglink", r["neglink"][0], r["neglink"][1]))
    for i, x in enumerate(r["prove"]):
        out.append((f"{tag}_prove{i}", x["statement"], x["proof"]))
    for i, x in enumerate(r["refute"]):
        out.append((f"{tag}_refute{i}", x["statement"], x["proof"]))
    return out


def verdict(tag: str, r: dict, res: dict, errs: dict, batch_failed: bool) -> dict:
    """{truth, route, obligations: {role: proved / timeout / failed}} of one statement from a batch's results."""
    def state(name):
        if batch_failed:
            return "timeout"
        if res.get(name):
            return "proved"
        e = " ".join(errs.get(name, []))
        return "timeout" if HEARTBEAT_ERR.search(e) else "failed"
    obs = {}
    for name, _, _ in items(tag, r):
        obs[name[len(tag) + 1:]] = state(name)
    link = obs.get("link") == "proved"
    pr = [i for i, _ in enumerate(r["prove"]) if obs.get(f"prove{i}") == "proved"]
    rf = [i for i, _ in enumerate(r["refute"]) if obs.get(f"refute{i}") == "proved"]
    if link and pr and rf:
        return {"truth": "HARNESS_ERROR", "route": "os_prove and os_refute both proved", "obligations": obs}
    if link and pr:
        return {"truth": "TRUE", "route": "os_prove: " + r["prove"][pr[0]]["route"], "obligations": obs}
    if link and rf:
        return {"truth": "FALSE", "route": "os_refute: " + r["refute"][rf[0]]["route"], "obligations": obs}
    if any(v == "timeout" for v in obs.values()):
        return {"truth": "UNKNOWN-timeout", "route": "", "obligations": obs}
    return {"truth": "UNKNOWN-exhausted", "route": "" if obs and (r["prove"] or r["refute"]) else
            "no route stated", "obligations": obs}
