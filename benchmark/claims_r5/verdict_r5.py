"""Round 5 verdict of one resolved claim against the checker's result for the map it reached (benchmark/
ARTIFACT_PREREG.md s15, 15.B1, 15.B3 CONTRACT, 15.B4; ANSWERS Q2, Q11; s14 RECORD round-4 hand check, errata 1 and 3).

verdict(claim, result) is pure: a resolve.ResolvedClaim (order non-null: the stage B population) and a CheckerResult
-> Verdict. The R4-(i) rules are carried unchanged: the vocabulary ACCEPTED / UNKNOWN (cause) / INCONCLUSIVE (reason)
/ CANDIDATE; CANDIDATE only with positive evidence; absence is never a value, so a map that is UNKNOWN or INCONCLUSIVE,
or an order side the checker did not decide, never produces a disagreement class.

Order meaning (15.B1, R5-1): time_dependence 'autonomous' selects the autonomous order; 'non-autonomous' and 'unstated'
select the non-autonomous order. The CheckerResult carries both.

Disagreement classes (15.B4), with their status:
* ORDER-BELOW, CANDIDATE: the selected order is decided exactly (order + 1 shown to fail) and is below the claim.
* ORDER-ABOVE, reported (not a defect): the selected order is above the claim.
* TABLEAU-MISMATCH, CANDIDATE: only for a scheme field naming exactly one closed-list name (Q11), against
  tableaux_r5's defining tableau, only on a table-exact read, by exact equality of A, b (and c where observed).
* CONTRACT-MISMATCH, reported, no verdict change: the claim's stated contract against the contract AMENDMENT C
  observed (harvest.py: STATE when the STATE analysis is RK-FORM, INCREMENT when only the INCREMENT one is).
* FUNCTION-NOT-A-STEP, reported: the probe showed the named function is not a one-step map (with what was seen).

Wording (errata 1): COMPUTED-WITHIN-BOUND is never called certified. An order is 'certified' in our text only when
every order up to it holds with VERIFIED or WITHIN-WRITTEN-PRECISION; otherwise it is 'within the rounding bound (not
certified)'. Errata 3: a Rosenbrock map run with J = 0 or an IMEX map run without its implicit part is named only
EXPLICIT_AS_RUN and its stated order is not compared.

DEFAULT-CONFIG (2026-12-06 s15 ADAPTER RULES): when the adapter ran a configuration the adapter writer chose because the
function string names no method or order (the resolution records a 'default method/order' choice; the manifest's
default_config), the verdict is labelled DEFAULT-CONFIG. Agreement counts (ACCEPTED, labelled). A disagreement that
would be a CANDIDATE (ORDER-BELOW, TABLEAU-MISMATCH) is not one: the finding's status is DC_UNCHECKED and the verdict
is INCONCLUSIVE with that reason, until a hand check ('model-session review, founder-recorded') confirms the documented
function runs that default (hand_checked=True), which restores CANDIDATE.

Self-comparisons of round 4 (AFFINE-BUT-INCONSISTENT, layer 1 vs layer 2, autonomous vs non-autonomous, stage times)
are computed without the claim by report_r4.lines_of on the harvest state, as in round 4; they are not repeated here.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stepmap"))

import report_r4  # noqa: E402
import tableaux_r5  # noqa: E402
from resolve import ORDER_VIA_LIST, list_names  # noqa: E402

ACCEPTED, UNKNOWN, INCONCLUSIVE, CANDIDATE = "ACCEPTED", "UNKNOWN", "INCONCLUSIVE", "CANDIDATE"
REPORTED = "reported"
ORDER_BELOW, ORDER_ABOVE = "ORDER-BELOW", "ORDER-ABOVE"
TABLEAU_MISMATCH, CONTRACT_MISMATCH, NOT_A_STEP = "TABLEAU-MISMATCH", "CONTRACT-MISMATCH", "FUNCTION-NOT-A-STEP"
CLASSES = (ORDER_BELOW, ORDER_ABOVE, TABLEAU_MISMATCH, CONTRACT_MISMATCH, NOT_A_STEP)
EXPLICIT_AS_RUN = "explicit tableau as run (J = 0 / no implicit part)"
CERTIFIED_LABELS = ("VERIFIED", "WITHIN-WRITTEN-PRECISION")
WITHIN_BOUND = "COMPUTED-WITHIN-BOUND"
DEFAULT_CONFIG = "DEFAULT-CONFIG"
DC_UNCHECKED = "DEFAULT-CONFIG disagreement, unchecked"
HAND_CHECK_LABEL = "model-session review, founder-recorded"


# ---------------------------------------------------------------- the checker result for one map

@dataclass(frozen=True)
class Order:
    """A decided order on one side: every order 1..order holds; at_least False = order + 1 is shown to fail."""
    order: int
    at_least: bool
    certified: bool      # every order 1..order holds with a certified label; False = some only within the bound
    basis: str


@dataclass(frozen=True)
class Undecided:
    reason: str


@dataclass(frozen=True)
class CheckerResult:
    verdict: str                          # harvest verdict: ACCEPTED, UNKNOWN, INCONCLUSIVE, REJECTED, ABI
    autonomous: Order | Undecided | None = None
    nonautonomous: Order | Undecided | None = None
    cause: str | None = None              # UNKNOWN cause / INCONCLUSIVE reason / rejection class
    table: dict | None = None             # {'A', 'b', 'c'} as strings (c None when not observed)
    table_exact: bool | None = None       # errata 2 table-exact reading (no WITHIN-BOUND label, no checker refusal)
    old_state_exact: bool | None = None   # harvest table_kind COMPUTED (no FLOATING y-coefficient)
    contract_observed: str | None = None  # STATE / INCREMENT (AMENDMENT C), None if not observed
    not_a_step: str | None = None         # what the probe saw, when it shows the function is not a one-step map
    explicit_as_run: bool = False         # errata 3
    label: str | None = None              # e.g. report_r4.TRIXI_LABEL


def _side_value(cfg, side):
    """Order | Undecided from a harvest config record, by report_r4.profile_value / nonautonomous_value (the round-4
    rules), with our own basis text and certified flag (errata 1)."""
    v = report_r4.nonautonomous_value(cfg) if side == "nonautonomous" else report_r4.profile_value(cfg, side)
    if isinstance(v, report_r4.Inconclusive):
        return Undecided(v.reason)
    rk = cfg.get("rk_round2") or {}
    prof = rk.get("orders") or {}
    labels = [prof[q][side] for q in sorted(prof, key=int) if int(q) <= v.order] if side in (
        "autonomous", "nonautonomous") and prof else []
    floating = rk.get("table_kind_y_rule") == WITHIN_BOUND
    if side == "nonautonomous" and rk.get("nonautonomous_within_bound_order") is not None:
        certified = rk.get("nonautonomous_exact_order") == rk.get("nonautonomous_within_bound_order") and not floating
        basis = (f"extended non-autonomous conditions: exactly up to {rk.get('nonautonomous_exact_order')}, within "
                 f"the rounding bound up to {rk.get('nonautonomous_within_bound_order')}")
    else:
        certified = bool(labels) and all(lab in CERTIFIED_LABELS for lab in labels)
        nxt = prof.get(str(v.order + 1), prof.get(v.order + 1, {})).get(side) if prof else None
        basis = f"{side} profile: orders 1..{v.order} {labels}" + (f", order {v.order + 1} {nxt}" if nxt else "")
    return Order(v.order, v.at_least, certified, basis)


def from_config(cfg, *, not_a_step=None, explicit_as_run=False, label=None) -> CheckerResult:
    """CheckerResult from one harvest configuration record (the dict harvest.py stores per configuration in
    state.json). Reads stored values only; runs nothing."""
    verdict = cfg["verdict"]
    rk = cfg.get("rk_round2") or {}
    prof = rk.get("orders") or {}
    observed = ("STATE" if verdict == report_r4.ACCEPTED else
                "INCREMENT" if cfg.get("flag") == report_r4.INCREMENT_ONLY else None)
    out = dict(verdict=verdict, cause=cfg.get("cause") or cfg.get("class"), contract_observed=observed,
               not_a_step=not_a_step, explicit_as_run=explicit_as_run, label=label)
    if verdict == report_r4.ACCEPTED:
        labels = [o[s] for o in prof.values() for s in ("autonomous", "nonautonomous")]
        out.update(autonomous=_side_value(cfg, "autonomous"), nonautonomous=_side_value(cfg, "nonautonomous"),
                   table={"A": cfg.get("A"), "b": cfg.get("b"), "c": cfg.get("c")},
                   table_exact=bool(rk) and "error" not in rk and WITHIN_BOUND not in labels,
                   old_state_exact=cfg.get("table_kind") == "COMPUTED")
    return CheckerResult(**out)


# ---------------------------------------------------------------- the verdict

@dataclass(frozen=True)
class Finding:
    cls: str
    status: str          # CANDIDATE / REPORTED
    text: str


@dataclass(frozen=True)
class Verdict:
    verdict: str                          # ACCEPTED / UNKNOWN / INCONCLUSIVE / CANDIDATE
    reason: str | None                    # the cause / reason of UNKNOWN / INCONCLUSIVE
    findings: tuple[Finding, ...]
    lines: tuple[str, ...]
    side: str                             # 'autonomous' / 'non-autonomous'
    order_source: str | None              # resolve.ORDER_STATED / ORDER_VIA_LIST
    name: str                             # the scheme as reported (EXPLICIT_AS_RUN under errata 3)
    notes: tuple[str, ...] = field(default=())
    default_config: bool = False          # s15 ADAPTER RULES: the adapter ran the writer's default choice
    hand_checked: bool = False            # a DEFAULT-CONFIG disagreement confirmed by a hand check

    @property
    def dc_unchecked(self):
        return any(f.status == DC_UNCHECKED for f in self.findings)

    @property
    def classes(self):
        return tuple(f.cls for f in self.findings)


def effective_time_dependence(td):
    """R5-1: unstated -> non-autonomous."""
    return "autonomous" if td == "autonomous" else "non-autonomous"


def show_order(v: Order) -> str:
    q = f"{'>= ' if v.at_least else ''}{v.order}"
    if v.certified:
        return f"certified order {q} ({v.basis})"
    return f"order {q} within the rounding bound, not certified ({v.basis})"


def _fracs(xs):
    return None if xs is None else [Fraction(x) for x in xs]


def compare_tableau(scheme, table, table_exact):
    """(finding or None, line) for Q11. Equivalence is exact equality of A, b and c, the notion of the 13.5 (ii')
    equivalent-tableau fixtures (benchmark/stepmap/fixtures.py run_equivalent).
    S15-OPEN: no reducibility, stage permutation or composition is treated as equivalent (the repository has no such
    notion): a padded, permuted or composed table of the same method is a TABLEAU-MISMATCH under this reading, and is
    traced like every CANDIDATE. A table that is not table-exact is not compared (a rounded 1/6 is not positive
    evidence of another tableau): reported, no class. A null scheme is never compared (s15 CLARIFICATION)."""
    if scheme is None:
        return None, "tableau: null scheme, TABLEAU-MISMATCH never applies (s15 CLARIFICATION)"
    names = list_names(scheme)
    if len(names) != 1:
        return None, None
    name = names[0][0]
    t = tableaux_r5.NAME_TO_TABLEAU[name]
    if table is None:
        return None, f"tableau: '{name}' named, no table read"
    A, b, c = [_fracs(r) for r in table["A"]], _fracs(table["b"]), _fracs(table.get("c"))
    same_ab = A == [list(r) for r in t.A] and b == list(t.b)
    same = same_ab and (c is None or c == list(t.c))
    if same:
        return None, (f"tableau: the table read equals the defining tableau of '{name}' ({t.reference})"
                      + ("; c not observed" if c is None else ""))
    if table_exact is not True:
        return None, (f"tableau: the table read differs from the defining tableau of '{name}' but is not table-exact; "
                      "not compared (no class)")
    return (Finding(TABLEAU_MISMATCH, CANDIDATE,
                    f"table read (exact) A = {table['A']}, b = {table['b']}, c = {table.get('c')} != defining "
                    f"tableau of '{name}' ({t.reference}) {tableaux_r5.as_strings(t)}"), None)


def verdict(claim, result: CheckerResult, *, default_config: bool = False, hand_checked: bool = False) -> Verdict:
    """default_config: the adapter's resolution records the configuration as the writer's default choice (the
    function string names no method/order). hand_checked: a DEFAULT-CONFIG disagreement has a hand-check record
    (s15 ADAPTER RULES); refused without default_config."""
    if hand_checked and not default_config:
        raise ValueError("a hand-check record applies only to a DEFAULT-CONFIG result")
    v = _verdict(claim, result)
    if not default_config:
        return v
    notes = v.notes + (DEFAULT_CONFIG,)
    gated = tuple(Finding(f.cls, DC_UNCHECKED, f.text) if f.status == CANDIDATE and not hand_checked else f
                  for f in v.findings)
    if any(f.status == DC_UNCHECKED for f in gated):
        return Verdict(INCONCLUSIVE, DC_UNCHECKED, gated, v.lines + (DC_UNCHECKED,), v.side, v.order_source, v.name,
                       notes, default_config=True)
    if hand_checked and v.verdict == CANDIDATE:
        notes += (f"hand check: {HAND_CHECK_LABEL}",)
    return Verdict(v.verdict, v.reason, gated, v.lines, v.side, v.order_source, v.name, notes, default_config=True,
                   hand_checked=hand_checked and v.verdict == CANDIDATE)


def _verdict(claim, result: CheckerResult) -> Verdict:
    if claim.order is None:
        raise ValueError("not in the stage B population: the claim has no order (stated or list-filled)")
    side = effective_time_dependence(claim.time_dependence)
    name = EXPLICIT_AS_RUN if result.explicit_as_run else claim.scheme
    notes = []
    if claim.time_dependence == "unstated":
        notes.append("R5-1: time dependence unstated, read as non-autonomous")
    if claim.order_source == ORDER_VIA_LIST:
        notes.append(f"{ORDER_VIA_LIST} (counted separately)")
    if result.label:
        notes.append(result.label)
    base = dict(side=side, order_source=claim.order_source, name=name, notes=tuple(notes))

    # absence is never a value: no class at all from an UNKNOWN or INCONCLUSIVE map
    if result.verdict == UNKNOWN:
        return Verdict(UNKNOWN, result.cause or "cause not recorded", (), (f"UNKNOWN: {result.cause}",), **base)
    if result.verdict == INCONCLUSIVE:
        return Verdict(INCONCLUSIVE, result.cause or "reason not recorded", (), (f"INCONCLUSIVE: {result.cause}",),
                       **base)

    findings, lines = [], []
    if result.not_a_step:
        findings.append(Finding(NOT_A_STEP, REPORTED, f"the probe shows '{claim.function}' is not a one-step map: "
                                                      f"{result.not_a_step}"))
    if claim.contract != "unstated" and result.contract_observed and claim.contract != result.contract_observed:
        findings.append(Finding(CONTRACT_MISMATCH, REPORTED, f"claim contract {claim.contract}, observed "
                                                             f"{result.contract_observed} (AMENDMENT C)"))
    if result.verdict != ACCEPTED:
        why = f"claim {claim.order}: no RK-FORM verdict ({result.verdict}" + (
            f", {result.cause}" if result.cause else "") + ")"
        return Verdict(INCONCLUSIVE, why, tuple(findings), (why,), **base)

    if result.explicit_as_run:
        lines.append(f"{EXPLICIT_AS_RUN}: the claim's order {claim.order} is not compared (errata 3)")
        return Verdict(ACCEPTED, None, tuple(findings), tuple(lines), **base)

    status, reason = ACCEPTED, None
    v = result.autonomous if side == "autonomous" else result.nonautonomous
    if not isinstance(v, Order):
        status = INCONCLUSIVE
        reason = f"claim {claim.order} ({side}): " + (v.reason if isinstance(v, Undecided) else "side not decided")
        lines.append(reason)
    elif not v.at_least and v.order < claim.order:
        findings.append(Finding(ORDER_BELOW, CANDIDATE, f"{side} {show_order(v)}, order {v.order + 1} shown to "
                                                        f"fail, < claim {claim.order}"))
    elif v.order > claim.order:
        findings.append(Finding(ORDER_ABOVE, REPORTED, f"{side} {show_order(v)} > claim {claim.order}"))
    elif v.order == claim.order:
        lines.append(f"{side} {show_order(v)} meets claim {claim.order}")
    else:
        status = INCONCLUSIVE
        reason = f"claim {claim.order} ({side}) is above the highest decided order: {show_order(v)}"
        lines.append(reason)

    f, line = compare_tableau(claim.scheme, result.table, result.table_exact)
    if f:
        findings.append(f)
    if line:
        lines.append(line)

    if any(x.status == CANDIDATE for x in findings):
        status, reason = CANDIDATE, None
    return Verdict(status, reason, tuple(findings), tuple(lines), **base)


def render(v: Verdict) -> list[str]:
    """Text lines of one verdict (report_r5 uses these)."""
    out = [f"{v.name}: {v.verdict}" + (f" ({v.reason})" if v.reason else "") + f"; compared side {v.side}"
           + (f"; {', '.join(v.notes)}" if v.notes else "")]
    out += [f"  {f.cls} [{f.status}]: {f.text}" for f in v.findings]
    out += [f"  {ln}" for ln in v.lines if ln != v.reason]
    return out
