"""Round 5 claim language v0 (benchmark/ARTIFACT_PREREG.md s15, 15.A1 and the reading rules R5-1..R5-3 of 15.A2).

load(path) reads one writer's claims.json (a JSON list of claim objects, one per claim; 15.A1 'one JSON object per
claim') and returns a ClaimFile of typed Claim records, or raises Refused. Refusal is of the whole file (R5-3: 'off-
schema fields => file refused (as G1)').

What is refused:
* an unknown field in a claim or in an evidence item; a missing field;
* an off-schema value (a value outside a field's enum, a wrong type, an order that is not a positive integer);
* R5-3: a field that no doc_evidence line traces but that holds a stated value (it must be unstated / null);
* the optional evidence checker returning problems for a claim.

What is not done here: quote text is not compared with the documentation. That is check_evidence(claim, bundle_dir)
-> problems, a separate module; load() takes it as `evidence_checker` (default None: skipped, and ClaimFile says so in
`evidence_check`). R5-1 (unstated time dependence read as non-autonomous) and R5-2 (the closed-list order fill) are
NOT applied at load time: the agreement figure needs the raw values (ANSWERS Q3, Q7), so R5-2 is applied after
resolution (resolve.py) and R5-1 where an order is compared (verdict_r5.py).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Callable

UNSTATED = "unstated"

CLAIM_FIELDS = ("repo", "function", "scheme", "tableau_source", "order", "contract", "eltype", "time_dependence",
                "method_class", "doc_evidence")
TABLEAU_SOURCE_KINDS = ("cited", "in_docs", UNSTATED)
CONTRACTS = ("STATE", "INCREMENT", UNSTATED)
TIME_DEPENDENCE = ("autonomous", "non-autonomous", UNSTATED)
METHOD_CLASSES = ("explicit_rk", "low_storage_rk", "imex", "implicit", "multistep", "other")
QUOTE_MAX = 200

# S15-OPEN: 15.A1 gives an evidence item as {file, line range, quote <= 200 chars} and R5-3 asks whether a FIELD has a
# doc_evidence line, which a bare {file, line range, quote} cannot tell. Narrowest reading we could implement: every
# evidence item also names the claim fields it traces ("fields", a non-empty list of names from TRACEABLE_FIELDS),
# and the line range is "lines": [first, last] (1-based, first <= last). The writer prompt and check_evidence.py must
# use the same keys; change EVIDENCE_FIELDS here if the team picks others.
EVIDENCE_FIELDS = ("file", "lines", "quote", "fields")
# 'repo' is fixed by us (15.A1), so it needs no evidence and is not traceable.
TRACEABLE_FIELDS = ("function", "scheme", "tableau_source", "order", "contract", "eltype", "time_dependence",
                    "method_class")


class Refused(ValueError):
    """The file is refused (R5-3 / G1). The message names the claim index and the field."""


@dataclass(frozen=True)
class Evidence:
    file: str
    lines: tuple[int, int]
    quote: str
    fields: tuple[str, ...]


@dataclass(frozen=True)
class TableauSource:
    kind: str            # cited / in_docs / unstated
    text: str | None     # citation or doc location; None iff kind is unstated


@dataclass(frozen=True)
class Claim:
    repo: str
    function: str | None
    scheme: str
    tableau_source: TableauSource
    order: int | None
    contract: str
    eltype: str
    time_dependence: str
    method_class: str
    doc_evidence: tuple[Evidence, ...]

    def traced(self, name: str) -> bool:
        """True iff some doc_evidence line names this field."""
        return any(name in e.fields for e in self.doc_evidence)

    def stated(self, name: str) -> bool:
        """True iff the field holds a stated value (not null / unstated)."""
        v = getattr(self, name)
        if name == "tableau_source":
            return v.kind != UNSTATED
        return v is not None and v != UNSTATED


@dataclass(frozen=True)
class ClaimFile:
    path: str
    writer: str | None
    claims: tuple[Claim, ...]
    evidence_check: str          # 'skipped (no evidence checker given)' or 'passed: <checker name>'
    notes: tuple[str, ...] = field(default=())


def _refuse(i, msg):
    raise Refused(f"claim {i}: {msg}")


def _str(i, name, v, allow_none=False):
    if v is None and allow_none:
        return None
    if not isinstance(v, str) or not v.strip():
        _refuse(i, f"{name} must be a non-empty string{' or null' if allow_none else ''}, got {v!r}")
    return v


def _enum(i, name, v, allowed):
    if not isinstance(v, str) or v not in allowed:
        _refuse(i, f"{name} must be one of {list(allowed)}, got {v!r}")
    return v


def _evidence(i, k, e):
    if not isinstance(e, dict):
        _refuse(i, f"doc_evidence[{k}] must be an object, got {type(e).__name__}")
    extra = sorted(set(e) - set(EVIDENCE_FIELDS))
    missing = [f for f in EVIDENCE_FIELDS if f not in e]
    if extra:
        _refuse(i, f"doc_evidence[{k}]: unknown field(s) {extra}")
    if missing:
        _refuse(i, f"doc_evidence[{k}]: missing field(s) {missing}")
    f = _str(i, f"doc_evidence[{k}].file", e["file"])
    ln = e["lines"]
    if (not isinstance(ln, list) or len(ln) != 2 or not all(type(x) is int for x in ln)
            or ln[0] < 1 or ln[1] < ln[0]):
        _refuse(i, f"doc_evidence[{k}].lines must be [first, last] with 1 <= first <= last, got {ln!r}")
    q = e["quote"]
    if not isinstance(q, str) or not q or len(q) > QUOTE_MAX:
        _refuse(i, f"doc_evidence[{k}].quote must be a string of 1..{QUOTE_MAX} characters")
    fs = e["fields"]
    if not isinstance(fs, list) or not fs or any(x not in TRACEABLE_FIELDS for x in fs) or len(set(fs)) != len(fs):
        _refuse(i, f"doc_evidence[{k}].fields must be a non-empty list of distinct names from "
                   f"{list(TRACEABLE_FIELDS)}, got {fs!r}")
    return Evidence(f, (ln[0], ln[1]), q, tuple(fs))


def parse_claim(i, obj) -> Claim:
    """One claim object -> Claim, or Refused. Applies R5-3 (a field no evidence line traces must be unstated/null)."""
    if not isinstance(obj, dict):
        _refuse(i, f"a claim must be a JSON object, got {type(obj).__name__}")
    extra = sorted(set(obj) - set(CLAIM_FIELDS))
    missing = [f for f in CLAIM_FIELDS if f not in obj]
    if extra:
        _refuse(i, f"unknown field(s) {extra}")
    if missing:
        _refuse(i, f"missing field(s) {missing}")
    repo = _str(i, "repo", obj["repo"])
    if repo.count("/") != 1:
        _refuse(i, f"repo must be owner/name, got {repo!r}")
    function = _str(i, "function", obj["function"], allow_none=True)
    # S15-OPEN: 15.A1 types scheme as a string with no null / unstated value; we refuse null (and, by R5-3, a scheme
    # no evidence line traces). A docs page that gives an order but no scheme name cannot be written as a v0 claim.
    scheme = _str(i, "scheme", obj["scheme"])
    ts = obj["tableau_source"]
    # S15-OPEN: 'enum cited / in_docs / unstated, plus a string' is read as {"kind": <enum>, "text": <string>}, text
    # null iff kind is unstated.
    if not isinstance(ts, dict) or set(ts) != {"kind", "text"}:
        _refuse(i, f"tableau_source must be {{'kind', 'text'}}, got {ts!r}")
    kind = _enum(i, "tableau_source.kind", ts["kind"], TABLEAU_SOURCE_KINDS)
    text = _str(i, "tableau_source.text", ts["text"], allow_none=kind == UNSTATED)
    if kind == UNSTATED and text is not None:
        _refuse(i, "tableau_source.text must be null when kind is unstated")
    order = obj["order"]
    if order is not None and (type(order) is not int or order < 1):
        _refuse(i, f"order must be a positive integer or null, got {order!r}")
    contract = _enum(i, "contract", obj["contract"], CONTRACTS)
    eltype = _str(i, "eltype", obj["eltype"])
    td = _enum(i, "time_dependence", obj["time_dependence"], TIME_DEPENDENCE)
    mc = _enum(i, "method_class", obj["method_class"], METHOD_CLASSES)
    ev = obj["doc_evidence"]
    if not isinstance(ev, list):
        _refuse(i, "doc_evidence must be a list")
    c = Claim(repo, function, scheme, TableauSource(kind, text), order, contract, eltype, td, mc,
              tuple(_evidence(i, k, e) for k, e in enumerate(ev)))
    # R5-3. S15-OPEN: scheme and method_class have no unstated value in 15.A1, so for them 'must be unstated' cannot
    # be met: an untraced scheme or method_class refuses the file (the narrowest reading).
    for name in TRACEABLE_FIELDS:
        always = name in ("scheme", "method_class")
        if (always or c.stated(name)) and not c.traced(name):
            _refuse(i, f"R5-3: {name} = {getattr(c, name)!r} has no doc_evidence line (it must be unstated/null"
                       + (", and this field has no unstated value" if always else "") + ")")
    return c


def load(path, *, writer=None, repo=None, evidence_checker: Callable | None = None, bundle_dir=None) -> ClaimFile:
    """Load one writer's claims.json. repo: if given, every claim's repo must equal it (15.A1: fixed by us).
    evidence_checker(claim_dict, bundle_dir) -> list of problems (check_evidence.py's signature); any problem refuses
    the file. None: the quote check is skipped and ClaimFile.evidence_check says so."""
    with open(path, encoding="utf-8") as fh:
        try:
            doc = json.load(fh)
        except json.JSONDecodeError as e:
            raise Refused(f"not JSON: {e}") from None
    return parse(doc, path=str(path), writer=writer, repo=repo, evidence_checker=evidence_checker,
                 bundle_dir=bundle_dir)


def parse(doc, *, path="<memory>", writer=None, repo=None, evidence_checker=None, bundle_dir=None) -> ClaimFile:
    if not isinstance(doc, list):
        raise Refused("a claims file is a JSON list of claim objects")
    claims = []
    for i, obj in enumerate(doc):
        c = parse_claim(i, obj)
        if repo is not None and c.repo != repo:
            _refuse(i, f"repo {c.repo!r} is not this file's repository {repo!r}")
        if evidence_checker is not None:
            problems = list(evidence_checker(obj, bundle_dir))
            if problems:
                _refuse(i, "evidence check: " + "; ".join(map(str, problems)))
        claims.append(c)
    how = ("skipped (no evidence checker given)" if evidence_checker is None
           else f"passed: {getattr(evidence_checker, '__module__', '?')}.{getattr(evidence_checker, '__name__', '?')}")
    return ClaimFile(path, writer, tuple(claims), how)
