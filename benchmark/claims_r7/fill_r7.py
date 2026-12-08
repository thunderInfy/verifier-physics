"""Round 7 closed-list order fill: fill only when the evidence does not contradict the name (R7 fix of R5-2).

Why: the round 5 fill (benchmark/claims_r5/resolve.py `fill`, R5-2) set a null order from a closed-list name in the
scheme string without reading the evidence. mberto79/XCALibre.jl #5 (scheme "RK4") got order 4, while the docstring
the writers cited says the scheme is a Jameson multistage scheme that is "not time accurate" (order at most 2).
See benchmark/claims_r7/AUDIT_FILL_R7.md and docs/FAULTS.md ("Faults of our claims pipeline").

Versioning: resolve.py is not edited. It is a pinned input of round 5 (inputs_hash.DECISION_CODE, run_r5.py's STAGE A
INPUTS pin, the pins_*.json records of the round 5 and round 6 runs), so any byte change there would break the
records of rounds 5 and 6. Rounds 5 and 6 keep resolve.resolve_repo and resolve.fill. From round 7 on, resolution is
`resolve_repo_r7` here: the same matching, agreement and field-wise resolution (resolve.match / resolve_pair /
single), with `fill_r7` in place of resolve.fill.

THE RULE (fill_r7). The claim's order is null and its scheme string names exactly one closed-list name
(resolve.list_names, unchanged). Then:
  1. The claim must cite evidence. No evidence item -> not filled (nothing to check the name against).
  2. Every evidence item is read in the committed docs bundle: the cited lines and their context. The context is the
     whole docstring entry for a file under `_docstrings/` (from the `[docstring: ` line at or above the first cited
     line to the line before the next `[docstring: ` line), and otherwise the paragraph (the cited lines extended up
     and down to the nearest blank line). The quote itself is read too. A file that is missing, outside the bundle,
     or whose cited lines are outside it -> not filled (UNREADABLE): we cannot tell whether it contradicts.
  3. CONTRADICTION. A line of that text contradicts the fill if any of these holds:
     (a) STATED ORDER: it states an order (ORDER_PATTERNS: "order 2", "order of accuracy 2", "second-order",
         "2nd order", "4th-order", "O(dt^2)", ...) different from the list value;
     (b) NOT TIME ACCURATE: it contains a phrase of NOT_TIME_ACCURATE ("not time accurate", "steady-state",
         "pseudo-time", "local time stepping", ...): the scheme is described as one whose time steps are not meant to
         be accurate, so no time order can be read from its name;
     (c) OTHER NAME: it names a different closed-list name (resolve.list_names on the line) whose order differs from
         the list value: the evidence of this very claim points at another scheme;
     (d) NAME FAMILY: it contains a phrase of NAME_FAMILY ("jameson"): a scheme family known to reuse the names of
         classical schemes (RK3/RK4/RK5) for methods of a different order;
     (e) UNDECIDABLE ORDER: it speaks of an order we cannot read as a number (UNDECIDABLE_ORDER: "high order",
         "low-order", "order p", "nth order", "arbitrary order", ...). Fail-closed: we cannot tell, so no fill.
     Any contradicting line -> not filled: order stays null, order_fill = NOT_FILLED_CONTRADICTED, and
     fill_evidence lists every contradicting line as (path in the bundle, line number, text, criterion).
  4. Otherwise -> filled: order from the list, order_source = resolve.ORDER_VIA_LIST (so the round 5 report and
     verdict code still count it separately), order_fill = FILLED_FROM_NAME; fill_evidence lists the lines that state
     the same order, if any (a consistent statement), else it is empty (the evidence is silent).
A stated order is never overridden; a null scheme, no list name, or two list names are not filled, as in round 5.
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field, fields, replace
from pathlib import Path, PurePosixPath

HERE = os.path.dirname(os.path.abspath(__file__))
R5 = os.path.join(os.path.dirname(HERE), "claims_r5")
sys.path.insert(0, R5)

import resolve as RS  # noqa: E402  (puts benchmark/stepmap on sys.path)

FILLED_FROM_NAME = "filled from name"
NOT_FILLED_CONTRADICTED = "not filled: the evidence contradicts the name's order"
NOT_FILLED_UNREADABLE = "not filled: the cited evidence could not be read, so a contradiction cannot be ruled out"
NOT_FILLED_NO_EVIDENCE = "not filled: the claim cites no evidence to check the name against"

STATED_ORDER = "(a) the evidence states a different order"
NOT_TIME_ACCURATE_C = "(b) the evidence says the scheme is not time accurate"
OTHER_NAME = "(c) the evidence names another closed-list name of a different order"
NAME_FAMILY_C = "(d) the evidence names a scheme family that reuses classical names"
UNDECIDABLE = "(e) the evidence speaks of an order that is not a number (cannot tell)"
SAME_ORDER = "the evidence states the same order"

_WORDS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
          "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
_NUM = r"(\d+|" + "|".join(_WORDS) + r")"
# (a) an order stated as a number. Each pattern's group 1 is the order.
ORDER_PATTERNS = (
    r"\b" + _NUM + r"(?:st|nd|rd|th)?[- ]order\b",              # second-order, 2nd order, 4th-order, first order
    r"\border(?: of accuracy| of convergence)?(?: is| =|:)? " + _NUM + r"\b",   # order 2, order of accuracy is 2
    r"\bo\((?:h|dt|δt|Δt|\\delta t|\\Delta t|tau|τ|k)\^\{?(\d+)\}?\)",        # O(dt^2), O(h^4)
)
# (b) the scheme's time steps are not meant to be accurate (steady-state / pseudo-time solvers)
NOT_TIME_ACCURATE = ("not time accurate", "not time-accurate", "not accurate in time", "time inaccurate",
                     "time-inaccurate", "steady-state", "steady state", "steady problems", "pseudo-time",
                     "pseudo time", "pseudotime", "local time stepping", "local time-stepping", "localtimestepping")
# (d) scheme families whose members reuse the classical names RK3/RK4/RK5 for methods of other orders
NAME_FAMILY = ("jameson",)
# (e) an order that is not a number
UNDECIDABLE_ORDER = (r"\b(?:high|higher|highest|low|lower|arbitrary|variable|reduced|any)[- ]order\b",
                     r"\border[- ](?:n|p|k|s|q)\b", r"\b(?:n|p|k|s|q)-?th[- ]order\b")


@dataclass(frozen=True)
class ResolvedClaimR7(RS.ResolvedClaim):
    order_fill: str | None = None        # FILLED_FROM_NAME / NOT_FILLED_* / None (no fill was attempted)
    fill_evidence: tuple = field(default=())   # ((path, line, text, criterion), ...)


def _r7(rc) -> ResolvedClaimR7:
    return rc if isinstance(rc, ResolvedClaimR7) else ResolvedClaimR7(**{f.name: getattr(rc, f.name)
                                                                          for f in fields(rc)})


def _num(s: str) -> int:
    return int(s) if s.isdigit() else _WORDS[s]


def stated_orders(line: str) -> set[int]:
    low = line.lower()
    return {_num(m.group(1)) for p in ORDER_PATTERNS for m in re.finditer(p, low)}


def judge_line(line: str, value: int, name: str) -> list[str]:
    """The criteria by which this line contradicts a fill of `value` from list name `name` ([] = none)."""
    low = re.sub(r"\s+", " ", line.lower())
    out = []
    if any(o != value for o in stated_orders(low)):
        out.append(STATED_ORDER)
    if any(p in low for p in NOT_TIME_ACCURATE):
        out.append(NOT_TIME_ACCURATE_C)
    if any(n != name and p != value for n, p in RS.report_r4.method_names(line)):
        out.append(OTHER_NAME)
    if any(p in low for p in NAME_FAMILY):
        out.append(NAME_FAMILY_C)
    if any(re.search(p, low) for p in UNDECIDABLE_ORDER):
        out.append(UNDECIDABLE)
    return out


class Unreadable(Exception):
    pass


def evidence_lines(bundle_dir, ev) -> list[tuple[int, str]]:
    """[(line number, text)]: the cited lines of one Evidence with their context (docstring entry or paragraph).
    Raises Unreadable when the file or the line range cannot be read in the bundle."""
    rel = PurePosixPath(ev.file)
    if bundle_dir is None or rel.is_absolute() or ".." in rel.parts:
        raise Unreadable(f"{ev.file}: not a path inside the bundle")
    path = Path(bundle_dir) / rel
    if not path.is_file():
        raise Unreadable(f"{ev.file}: not in the bundle")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        first, last = int(ev.lines[0]), int(ev.lines[1])
    except (UnicodeDecodeError, ValueError, TypeError, IndexError) as e:
        raise Unreadable(f"{ev.file}: {e}") from e
    if not 1 <= first <= last <= len(lines):
        raise Unreadable(f"{ev.file}: lines {first}-{last} outside the file ({len(lines)} lines)")
    lo, hi = first - 1, last - 1                      # 0-based, inclusive
    if "_docstrings" in rel.parts:
        while lo > 0 and not lines[lo].startswith("[docstring: "):
            lo -= 1
        while hi + 1 < len(lines) and not lines[hi + 1].startswith("[docstring: "):
            hi += 1
    else:
        while lo > 0 and lines[lo - 1].strip():
            lo -= 1
        while hi + 1 < len(lines) and lines[hi + 1].strip():
            hi += 1
    return [(i + 1, lines[i]) for i in range(lo, hi + 1)]


def fill_r7(rc, bundle_dir) -> ResolvedClaimR7:
    """The round 7 fill of one resolved claim (the rule in the module docstring). bundle_dir: the committed docs
    bundle of the claim's repository (inputs_hash.bundle_dir(repo))."""
    rc = _r7(rc)
    if rc.order is not None:
        return rc                      # a stated order is never overridden
    if rc.scheme is None:
        return replace(rc, fill_note=RS.NULL_SCHEME_NO_FILL)
    names = RS.list_names(rc.scheme)
    if not names:
        return replace(rc, fill_note="no closed-list name in the scheme: not filled (null order, not scorable)")
    if len(names) > 1:
        return replace(rc, fill_note=f"two different closed-list names {[n for n, _ in names]}: no fill (Q4)")
    n, p = names[0]
    if not rc.evidence:
        return replace(rc, order_fill=NOT_FILLED_NO_EVIDENCE, fill_note=f"'{n}' -> order {p}: {NOT_FILLED_NO_EVIDENCE}")
    against, same, seen = [], [], set()
    for _writer, ev in rc.evidence:
        try:
            text = evidence_lines(bundle_dir, ev)
        except Unreadable as e:
            return replace(rc, order_fill=NOT_FILLED_UNREADABLE,
                           fill_note=f"'{n}' -> order {p}: {NOT_FILLED_UNREADABLE} ({e})")
        # the quote occurs in the cited lines (check_evidence), so reading the lines reads it
        crits_in_lines = set()
        for ln, line in text:
            crits = judge_line(line, p, n)
            crits_in_lines.update(crits)
            if (ev.file, ln) in seen:
                continue
            seen.add((ev.file, ln))
            for crit in crits:
                against.append((ev.file, ln, line.strip(), crit))
            if p in stated_orders(line):
                same.append((ev.file, ln, line.strip(), SAME_ORDER))
        # a phrase broken across a line end ("not time\naccurate") is caught on the joined text
        joined = " ".join(line.strip() for _, line in text)
        span = f"{text[0][0]}-{text[-1][0]}"
        for crit in judge_line(joined, p, n):
            if crit not in crits_in_lines and (ev.file, span, crit) not in seen:
                seen.add((ev.file, span, crit))
                against.append((ev.file, span, joined, crit))
    if against:
        by_line = {}
        for path, ln, line, crit in against:
            by_line.setdefault((path, ln, line), []).append(crit.split(" ", 1)[0])
        where = "; ".join(f"{path}:{ln} \"{line}\" {''.join(c)}" for (path, ln, line), c in by_line.items())
        return replace(rc, order_fill=NOT_FILLED_CONTRADICTED, fill_evidence=tuple(against),
                       fill_note=f"'{n}' -> order {p}: {NOT_FILLED_CONTRADICTED}: {where}")
    return replace(rc, order=p, order_source=RS.ORDER_VIA_LIST, order_fill=FILLED_FROM_NAME,
                   fill_evidence=tuple(same),
                   fill_note=f"{FILLED_FROM_NAME}: '{n}' -> order {p}; "
                             + (f"the evidence states the same order ({len(same)} line(s))" if same
                                else "the evidence states no order and nothing in it contradicts the name"))


def resolve_repo_r7(repo, writer_a, writer_b, bundle_dir) -> RS.RepoResolution:
    """resolve.resolve_repo with fill_r7 in place of resolve.fill (round 7 on)."""
    if writer_a is None and writer_b is None:
        return RS.RepoResolution(repo, RS.EXCLUDED_REPO, (), 0, 0, 0, None)
    if writer_a is None or writer_b is None:
        w, cs = ("B", writer_b) if writer_a is None else ("A", writer_a)
        out = tuple(fill_r7(RS.single(c, w, RS.SINGLE_WRITER_REPO), bundle_dir) for c in cs)
        return RS.RepoResolution(repo, RS.SINGLE_WRITER_REPO, out, 0, len(out), 0, None)
    pairs, la, lb = RS.match(writer_a, writer_b)
    union = len(pairs) + len(la) + len(lb)
    agreeing = sum(RS.agrees(x, y) for x, y in pairs)
    out = ([RS.resolve_pair(x, y) for x, y in pairs] + [RS.single(c, "A", RS.SINGLE_WRITER) for c in la]
           + [RS.single(c, "B", RS.SINGLE_WRITER) for c in lb])
    return RS.RepoResolution(repo, RS.BOTH, tuple(fill_r7(c, bundle_dir) for c in out), len(pairs), union, agreeing,
                             (agreeing / union) if union else None, tuple(pairs))
