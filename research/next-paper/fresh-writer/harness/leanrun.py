"""One Lean batch for a list of obligations, through physverify.lean_backend.check_batch (one file, one import).

The heartbeat cap is a global `set_option maxHeartbeats N` in the preamble: Lean counts heartbeats per declaration,
so this is the same limit as `set_option maxHeartbeats N in` before each theorem (check_batch's sanitizer refuses
`set_option` inside a proof). The wall-clock timeout is a crash guard only: a batch that hits it raises BatchFailed
and the run is failed, never read as verdicts.
"""

from __future__ import annotations

import json
from pathlib import Path

HEARTBEATS = 400_000          # N; the dry runs are repeated at 2N (NOTES.md, "Heartbeats")
MODULE = "PhysVerify.Scheme"
OPENS = "PhysVerify PhysVerify.Scheme"


class BatchFailed(Exception):
    pass


def preamble(heartbeats: int) -> str:
    return f"set_option linter.all false\nset_option maxHeartbeats {heartbeats}"


def run(items: list[tuple[str, str, str]], heartbeats: int = HEARTBEATS, timeout: int | None = None,
        log: Path | None = None) -> dict[str, bool]:
    """{name: accepted} for (name, statement, proof) items, all in one Lean file."""
    from physverify import lean_backend
    if not items:
        return {}
    timeout = timeout or 900 + 5 * len(items)
    res = lean_backend.check_batch(items, preamble=preamble(heartbeats), timeout=timeout, module=MODULE, opens=OPENS)
    if any(r.log in ("timeout",) or r.log.startswith(("Lean not available", "Mathlib not built")) for r in res.values()):
        raise BatchFailed(next(r.log for r in res.values() if not r.ok)[:500])
    if log is not None:
        spans = _spans(items, heartbeats)
        first = {n: _own_errors(r.log, *spans[n]) for n, r in sorted(res.items()) if not r.ok}
        log.write_text(json.dumps(first, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    return {n: r.ok for n, r in res.items()}


def _spans(items, heartbeats: int) -> dict[str, tuple[int, int]]:
    """Each theorem's first and last line in the file check_batch writes (its own layout, rebuilt)."""
    from physverify import lean_backend
    src, spans = f"import {MODULE}\nopen {OPENS}\n\n{preamble(heartbeats)}\n", {}
    for name, statement, proof in items:
        start = src.count("\n") + 1
        src += lean_backend._theorem(name, statement, proof) + "\n"
        spans[name] = (start, src.count("\n"))
    return spans


def _own_errors(log: str, a: int, b: int) -> list[str]:
    """The error lines of a rejected theorem that fall inside its own lines (for reading only, never a verdict)."""
    import re
    out = []
    for m in re.finditer(r":(\d+):(\d+): error: ?(.*)", log):
        if a <= int(m.group(1)) <= b:
            out.append(f"line {int(m.group(1)) - a + 1}: {m.group(3)[:200]}")
    return out[:3] or ["no error inside the declaration (rejected for its axioms or a stray error)"]
