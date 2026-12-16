"""One Lean batch for a list of obligations, through physverify.lean_backend.check_batch (one file, one import).

The heartbeat cap is a global `set_option maxHeartbeats N` in the preamble: Lean counts heartbeats per declaration,
so this is the same limit as `set_option maxHeartbeats N in` before each theorem (check_batch's sanitizer refuses
`set_option` inside a proof). The wall-clock timeout is a crash guard only: a batch that hits it raises BatchFailed
and the run is failed, never read as verdicts.

Lean stops a file after 100 errors (`maxErrors`, read from the command line only: `set_option maxErrors` in the file
has no effect, tried), and a run of mutants fails far more than 100 obligations. So the batch is continued: the
theorems before the one where Lean stopped keep their results, and the rest go, in the same order, into a
continuation file, until every theorem has been reached. Any theorem that Lean did not reach for another reason (no
error of its own and no axiom report) makes the run fail (BatchFailed). The number of files is recorded.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HEARTBEATS = 4_000_000        # N, PREREG-S section 7 (a) (lean_cert's cap); every control is repeated at 2N.
                              # The first version's dry runs (dryrun/) used 400000 (recorded in each file).
MODULE = "PhysVerify.Scheme"
OPENS = "PhysVerify PhysVerify.Scheme"
STOPPED = "maximum number of errors"


class BatchFailed(Exception):
    pass


def preamble(heartbeats: int) -> str:
    """The options, then the harness-side lemmas (revision 9): the normalizers' certificate lemmas
    (normalize.LEMMAS) and MINMAX_TAC's two identities (structure.MINMAX_LEMMAS). They are checked in every batch
    under the same cap; if one fails, its error lies outside every obligation's lines and check_batch rejects every
    theorem of the file."""
    import normalize
    import structure
    return (f"set_option linter.all false\nset_option maxHeartbeats {heartbeats}\n{normalize.LEMMAS}"
            f"{structure.MINMAX_LEMMAS}")


def run(items: list[tuple[str, str, str]], heartbeats: int = HEARTBEATS, timeout: int | None = None,
        log: Path | None = None, stats: dict | None = None) -> dict[str, bool]:
    """{name: accepted} for (name, statement, proof) items, in one Lean file (continued where Lean stopped)."""
    out, errors, pending, files = {}, {}, list(items), 0
    while pending:
        res, logtext = _one(pending, heartbeats, timeout)
        files += 1
        spans = _spans(pending, heartbeats)
        k = _stop_index(pending, spans, logtext)
        for name, _, _ in pending[:k]:
            r = res[name]
            if not r.ok and r.log != "" and name in spans and _axioms(name, logtext) is None \
                    and not _own_errors(logtext, *spans[name]):
                raise BatchFailed(f"Lean did not reach {name} (no error of its own, no axiom report)")
            out[name] = r.ok
            if not r.ok:
                errors[name] = _own_errors(logtext, *spans[name]) if name in spans else [r.log[:200]]
        if k == 0:
            raise BatchFailed(f"Lean stopped before the first theorem of a continuation ({pending[0][0]})")
        pending = pending[k:]
    if log is not None:
        log.write_text(json.dumps({n: e or ["no error inside the declaration (rejected for its axioms)"]
                                   for n, e in sorted(errors.items())}, indent=1, ensure_ascii=False,
                                  sort_keys=True) + "\n")
    if stats is not None:
        stats["lean_files"] = files
    return out


def _one(items, heartbeats: int, timeout: int | None):
    from physverify import lean_backend
    res = lean_backend.check_batch(items, preamble=preamble(heartbeats), timeout=timeout or 900 + 5 * len(items),
                                   module=MODULE, opens=OPENS)
    bad = [r.log for r in res.values() if r.log == "timeout" or r.log.startswith(("Lean not available",
                                                                                   "Mathlib not built"))]
    if bad:
        raise BatchFailed(bad[0][:500])
    return res, next((r.log for r in res.values() if not r.ok and r.log), "")


def _stop_index(items, spans: dict, logtext: str) -> int:
    """How many items Lean got through: all of them, or those before the theorem where it stopped at maxErrors."""
    m = re.search(rf":(\d+):\d+: error: {STOPPED}", logtext)
    if not m:
        return len(items)
    line = int(m.group(1))
    for i, (name, _, _) in enumerate(items):
        a, b = spans.get(name, (0, -1))
        if line <= b:
            return i
    return len(items)


def _spans(items, heartbeats: int) -> dict[str, tuple[int, int]]:
    """Each theorem's first and last line in the file check_batch writes (its own layout, rebuilt; an item its
    sanitizer refuses is not in the file)."""
    from physverify import lean_backend
    src, spans = f"import {MODULE}\nopen {OPENS}\n\n{preamble(heartbeats)}\n", {}
    for name, statement, proof in items:
        if lean_backend._DENY.search(proof):
            continue
        start = src.count("\n") + 1
        src += lean_backend._theorem(name, statement, proof) + "\n"
        spans[name] = (start, src.count("\n"))
    return spans


def _axioms(name: str, logtext: str):
    from physverify import lean_backend
    return lean_backend._axioms(name, logtext)


def _own_errors(logtext: str, a: int, b: int) -> list[str]:
    """The error lines inside a theorem's own lines (for reading only, never a verdict).

    Amendment of 2026-12-16 (harness/CODED_ERRORS.md): Lean v4.30 prints a named error with its code,
    `file:L:C: error(lean.synthInstanceFailed): msg`; those lines are read too, the code kept in the line returned
    (`line 1: error(lean.synthInstanceFailed): msg`). Plain `error:` lines read as before. Lean's maxErrors line is
    always plain (its message is replaced by a string, which drops the code), so `_stop_index` is unchanged."""
    out = []
    for m in re.finditer(r":(\d+):(\d+): error(\([^)\s]+\))?: ?(.*)", logtext):
        if a <= int(m.group(1)) <= b and STOPPED not in m.group(4):
            code = f"error{m.group(3)}: " if m.group(3) else ""
            out.append(f"line {int(m.group(1)) - a + 1}: {code}{m.group(4)[:200]}")
    return out[:3]
