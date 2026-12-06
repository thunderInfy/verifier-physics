"""Round 5 agreement and resolution (benchmark/ARTIFACT_PREREG.md s15, 15.A4, R5-2; ANSWERS Q3-Q7, Q15).

resolve_repo(repo, writer_a, writer_b) -> RepoResolution. writer_a / writer_b are the loaded claim tuples of the two
writers (claims_v0.ClaimFile.claims), or None for a void writer (Q15). In order:
1. MATCH across the writers by (function, scheme), exact strings. A claim with function null matches on scheme alone
   (Q6). A null scheme is a value here (s15 CLARIFICATION); a claim with function and scheme both null is never
   matched (single-writer).
2. AGREEMENT on the RAW values (Q3, Q7): matched pairs with identical {order, contract, time_dependence,
   method_class} / the union of claims (a matched pair counts once). Before resolution, before the fill, before R5-1.
3. RESOLUTION, field-wise conservative (15.A4, Q5): unstated over a value; for order, the lower of two stated orders
   only if both cite doc_evidence, else unstated; two different stated values -> unstated; a method_class
   disagreement -> 'other', with reason METHOD_CLASS_DISAGREE (domain.py makes it OUT OF DOMAIN, counted).
   Unmatched claims are kept, labelled single-writer. A repository with one void writer is single-writer (labelled);
   with both void it is excluded (reported).
4. THE CLOSED-LIST FILL (R5-2, Q3, Q4), on the resolved claim only: order null and the scheme string contains exactly
   one name of the closed R4-(i) DATA list as a whole token (report_r4.method_names, the one source of the list and
   its matching rule) -> order from the list, labelled ORDER_VIA_LIST. Two different list names -> no fill. A stated
   order is never overridden. A null scheme is never filled (s15 CLARIFICATION).
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field, replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stepmap"))

import report_r4  # noqa: E402  (STANDARD_METHOD_NAMES and method_names(): the R4-(i) DATA list and matching rule)
from claims_v0 import UNSTATED, Claim, TableauSource  # noqa: E402

AGREEMENT_FIELDS = ("order", "contract", "time_dependence", "method_class")
METHOD_CLASS_DISAGREE = "other: writers disagree on method_class"
ORDER_VIA_LIST = "order via closed list"
ORDER_STATED = "docs-stated"
NULL_SCHEME_NO_FILL = "null scheme: the closed-list fill never applies (s15 CLARIFICATION); null order, not scorable"

BOTH = "both writers"
SINGLE_WRITER = "single-writer"                       # an unmatched claim of a two-writer repository
SINGLE_WRITER_REPO = "single-writer repository"       # Q15: one writer void twice
EXCLUDED_REPO = "excluded (both writers void twice)"  # Q15


@dataclass(frozen=True)
class ResolvedClaim:
    repo: str
    function: str | None
    scheme: str | None
    tableau_source: TableauSource
    order: int | None
    contract: str
    eltype: str
    time_dependence: str
    method_class: str
    provenance: str                      # BOTH / SINGLE_WRITER / SINGLE_WRITER_REPO
    writers: tuple[str, ...]             # which writers' claims went in ('A', 'B')
    order_source: str | None = None      # ORDER_STATED / ORDER_VIA_LIST / None (no order)
    method_class_reason: str | None = None   # METHOD_CLASS_DISAGREE when the writers disagreed
    fill_note: str | None = None         # why the fill did or did not apply
    notes: tuple[str, ...] = field(default=())
    evidence: tuple = field(default=())  # (writer, Evidence) pairs, both writers' lines

    @property
    def id(self):
        return f"{self.repo}|{self.function}|{self.scheme}"


@dataclass(frozen=True)
class RepoResolution:
    repo: str
    status: str                          # BOTH / SINGLE_WRITER_REPO / EXCLUDED_REPO
    claims: tuple[ResolvedClaim, ...]
    matched: int
    union: int
    agreeing: int
    agreement: float | None              # agreeing / union; None for a single-writer or excluded repository
    pairs: tuple = field(default=())     # (claim_a, claim_b) matched pairs, raw


# ---------------------------------------------------------------- 1. matching (15.A4, Q6)

def match(a, b):
    """(pairs, unmatched_a, unmatched_b). Exact (function, scheme) first, in file order; then a claim with function
    null is matched on scheme alone with a remaining claim of the other writer (Q6).
    S15-OPEN: keys are compared as exact strings (no case or whitespace folding). Duplicate keys within one writer
    are paired one-to-one in file order. Q6 'match on scheme alone' is read as: a null-function claim may match a
    claim of the other writer whose function is null OR named, same scheme, exact-key matches made first."""
    a, b = list(a), list(b)
    # s15 CLARIFICATION: a null scheme is a value for matching; a claim with function AND scheme both null is never
    # matched across writers (kept single-writer).
    used_b = [unmatchable(cb) for cb in b]
    pairs, left_a = [], []
    for ca in a:
        if unmatchable(ca):
            left_a.append(ca)
            continue
        j = next((j for j, cb in enumerate(b) if not used_b[j] and (cb.function, cb.scheme) == (ca.function, ca.scheme)),
                 None)
        if j is None:
            left_a.append(ca)
        else:
            used_b[j] = True
            pairs.append((ca, b[j]))
    still_a = []
    for ca in left_a:
        if unmatchable(ca):
            still_a.append(ca)
            continue
        j = next((j for j, cb in enumerate(b) if not used_b[j] and cb.scheme == ca.scheme
                  and (ca.function is None or cb.function is None)), None)
        if j is None:
            still_a.append(ca)
        else:
            used_b[j] = True
            pairs.append((ca, b[j]))
    return pairs, still_a, [cb for j, cb in enumerate(b) if not used_b[j] or unmatchable(cb)]


def unmatchable(c) -> bool:
    """s15 CLARIFICATION: function and scheme both null -> never matched across writers."""
    return c.function is None and c.scheme is None


# ---------------------------------------------------------------- 2. agreement (Q3, Q7: raw values)

def agrees(ca: Claim, cb: Claim) -> bool:
    return all(getattr(ca, f) == getattr(cb, f) for f in AGREEMENT_FIELDS)


# ---------------------------------------------------------------- 3. field-wise conservative resolution (15.A4, Q5)

def _same_or_unstated(x, y, unstated):
    return x if x == y else unstated


def resolve_pair(ca: Claim, cb: Claim) -> ResolvedClaim:
    notes = []
    # order: unstated over a value; the lower of two stated orders only if both cite doc_evidence (for order), else
    # unstated. (The loader's R5-3 already requires evidence for a stated order, so 'else' cannot occur on loaded
    # claims; it is kept for claims built in memory.)
    if ca.order is None or cb.order is None:
        order = None
    elif ca.order == cb.order:
        order = ca.order
    elif ca.traced("order") and cb.traced("order"):
        order = min(ca.order, cb.order)
        notes.append(f"order: writers state {ca.order} and {cb.order}; the lower ({order}) taken, both cite evidence")
    else:
        order = None
        notes.append(f"order: writers state {ca.order} and {cb.order}, not both cited; unstated")
    if ca.method_class == cb.method_class:
        mc, mc_reason = ca.method_class, None
    else:
        mc, mc_reason = "other", METHOD_CLASS_DISAGREE
        notes.append(f"method_class: writers state {ca.method_class} and {cb.method_class}")
    ts = ca.tableau_source if ca.tableau_source == cb.tableau_source else TableauSource(UNSTATED, None)
    # S15-OPEN: function is resolved by the same field-wise rule; it differs only in a Q6 match (null vs a name),
    # where 'unstated over a value' gives null (and domain.py then gives OUT OF DOMAIN, no_function_named).
    function = ca.function if ca.function == cb.function else None
    for f, x, y in (("contract", ca.contract, cb.contract), ("time_dependence", ca.time_dependence,
                                                              cb.time_dependence), ("eltype", ca.eltype, cb.eltype)):
        if x != y:
            notes.append(f"{f}: writers state {x!r} and {y!r}; unstated")
    if ts != ca.tableau_source or ts != cb.tableau_source:
        notes.append("tableau_source: writers differ; unstated")
    if function != ca.function or function != cb.function:
        notes.append(f"function: {ca.function!r} vs {cb.function!r} (matched on scheme alone, Q6); null")
    return ResolvedClaim(
        repo=ca.repo, function=function, scheme=ca.scheme, tableau_source=ts, order=order,
        contract=_same_or_unstated(ca.contract, cb.contract, UNSTATED),
        eltype=_same_or_unstated(ca.eltype, cb.eltype, UNSTATED),
        time_dependence=_same_or_unstated(ca.time_dependence, cb.time_dependence, UNSTATED),
        method_class=mc, method_class_reason=mc_reason, provenance=BOTH, writers=("A", "B"),
        order_source=ORDER_STATED if order is not None else None, notes=tuple(notes),
        evidence=tuple(("A", e) for e in ca.doc_evidence) + tuple(("B", e) for e in cb.doc_evidence))


def single(c: Claim, writer: str, provenance: str) -> ResolvedClaim:
    return ResolvedClaim(repo=c.repo, function=c.function, scheme=c.scheme, tableau_source=c.tableau_source,
                         order=c.order, contract=c.contract, eltype=c.eltype, time_dependence=c.time_dependence,
                         method_class=c.method_class, provenance=provenance, writers=(writer,),
                         order_source=ORDER_STATED if c.order is not None else None,
                         evidence=tuple((writer, e) for e in c.doc_evidence))


# ---------------------------------------------------------------- 4. the closed-list fill (R5-2, Q3, Q4)

def list_names(scheme: str):
    """The distinct closed-list names in the scheme string, [(name, order)], by report_r4.method_names.
    S15-OPEN: a list name that is itself part of another matched list name ('rk4' inside 'classical RK4') is not
    counted as a second name: otherwise 'classical RK4', a name on the list, would never fill (Q4 'two different list
    names'). Overlapping names neither of which contains the other ('explicit midpoint method' matches 'explicit
    midpoint' and 'midpoint method') stay two names: no fill."""
    hits = report_r4.method_names(scheme)
    names = [n for n, _ in hits]
    inner = {n for n in names for m in names if m != n and n in [x for x, _ in report_r4.method_names(m)]}
    return [(n, p) for n, p in hits if n not in inner]


def fill(rc: ResolvedClaim) -> ResolvedClaim:
    if rc.order is not None:
        return rc                      # a stated order is never overridden
    if rc.scheme is None:
        return replace(rc, fill_note=NULL_SCHEME_NO_FILL)
    names = list_names(rc.scheme)
    if not names:
        return replace(rc, fill_note="no closed-list name in the scheme: not filled (null order, not scorable)")
    if len(names) > 1:
        return replace(rc, fill_note=f"two different closed-list names {[n for n, _ in names]}: no fill (Q4)")
    n, p = names[0]
    return replace(rc, order=p, order_source=ORDER_VIA_LIST, fill_note=f"{ORDER_VIA_LIST}: '{n}' -> order {p}")


# ---------------------------------------------------------------- one repository

def resolve_repo(repo, writer_a, writer_b) -> RepoResolution:
    """writer_a / writer_b: sequences of claims_v0.Claim, or None for a void writer (Q15)."""
    if writer_a is None and writer_b is None:
        return RepoResolution(repo, EXCLUDED_REPO, (), 0, 0, 0, None)
    if writer_a is None or writer_b is None:
        w, cs = ("B", writer_b) if writer_a is None else ("A", writer_a)
        out = tuple(fill(single(c, w, SINGLE_WRITER_REPO)) for c in cs)
        return RepoResolution(repo, SINGLE_WRITER_REPO, out, 0, len(out), 0, None)
    pairs, la, lb = match(writer_a, writer_b)
    union = len(pairs) + len(la) + len(lb)
    agreeing = sum(agrees(x, y) for x, y in pairs)
    out = ([resolve_pair(x, y) for x, y in pairs] + [single(c, "A", SINGLE_WRITER) for c in la]
           + [single(c, "B", SINGLE_WRITER) for c in lb])
    return RepoResolution(repo, BOTH, tuple(fill(c) for c in out), len(pairs), union, agreeing,
                          (agreeing / union) if union else None, tuple(pairs))
