"""Round 7: the FAULTS check of PREREG_R7.md, first entry, item 2(c).

  "if any later round reaches a key so classified (by any probe kind), the classification is a FAULTS entry."

`no_rhs_keys` reads the keys classified OUT OF DOMAIN: no injectable right-hand side from the committed
REPORT_RECLASS_R7.json (its `no_injectable_rhs.claims`, as decided by rhs_r7.decide). `faults_2c` takes those keys and
a list of later-round outcome records and returns one FAULTS entry per record that reached a classified key. Both are
pure apart from the file read; nothing here runs a probe or writes a file.

Not wired into any run yet. Where a round 8 (or later) runner must call it: once its outcome records for the round
are final (after every probe kind has run, before its report is written), as

    entries = faults_2c(no_rhs_keys(), outcome_records)

and, if `entries` is not empty, the report states each entry on its own line and each becomes a row of
docs/FAULTS.md (the classification of that key was wrong). An empty list means no classified key was reached; it is
not evidence that the classification is right.

Outcome record (one per key, round and probe kind; the runner builds these from its own results):
  {"key": "<repo>#<i>", "round": <int>, "probe_kind": "<str>", "outcome": "<str>", "reached": true | false}
`reached` must be a bool: a record of a classified key without one is refused (ValueError), so a runner that forgets
to say whether the key was reached cannot pass the check silently. Records of other keys are not looked at.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT_JSON = os.path.join(HERE, "REPORT_RECLASS_R7.json")
FIELDS = ("key", "round", "probe_kind", "outcome")


def no_rhs_keys(path: str = REPORT_JSON) -> set[str]:
    """The keys REPORT_RECLASS_R7.json classifies as no injectable right-hand side."""
    with open(path) as fh:
        rep = json.load(fh)
    return {c["claim"] for c in rep["no_injectable_rhs"]["claims"]}


def faults_2c(classified: set[str] | frozenset[str], outcomes: list[dict]) -> list[dict]:
    """[{key, round, probe_kind, outcome}] for every outcome record that reached a classified key, in the order of
    `outcomes`. A record of a key not in `classified` (unknown or not classified) gives no entry."""
    entries = []
    for rec in outcomes:
        if rec.get("key") not in classified:
            continue
        reached = rec.get("reached")
        if not isinstance(reached, bool):
            raise ValueError(f"outcome record of classified key {rec.get('key')!r} has no bool 'reached': {rec!r}")
        missing = [f for f in FIELDS if f not in rec]
        if missing:
            raise ValueError(f"outcome record of classified key {rec['key']!r} lacks {missing}: {rec!r}")
        if reached:
            entries.append({f: rec[f] for f in FIELDS})
    return entries
