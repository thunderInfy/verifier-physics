"""Usage: python -m physverify.schemes SPEC.json [SPEC.json ...] [--json] [--lean]

--lean kernel-checks the exact verdicts in scope (lean_cert.py) in one Lean run for all specs and
upgrades their guarantee to "proven (Lean)"; without Lean, or if a proof fails, they keep the
exact-Python label. Lean never changes a verdict.

A file with "claim" and "spec" keys is a parametric claim (parametric/*.json, schemes.check_parametric): its one
row is checked like the others, --lean included.

Exit code 1 if any named claim is refuted (exactly or empirically), suspicious or INCONSISTENT
(for a spec with no named claims: if any raw check is). Exit code 3 if any claim is INCONSISTENT,
which is a checker, spec or claims-table bug, not a physics result, and if any claim is MALFORMED (ill-posed
input: an empty range, a bound of the wrong sign, no entropy pair, an expression with a value at no state), as
for a MALFORMED theory (README, Verdicts)."""

import json
import sys
from pathlib import Path

from . import check, check_parametric, claims, failed, load, malformed, render


def main(argv: list[str]) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        print(__doc__)
        return 2
    bad = inconsistent = ill = False
    runs = [check_parametric(raw) if "claim" in raw and "spec" in raw else (spec, check(spec))
            for raw, spec in ((json.loads(Path(p).read_text()), load(p)) for p in paths)]
    if "--lean" in argv:
        from .lean_cert import certify
        certify(runs)
    for spec, report in runs:
        bad |= bool(failed(report))
        inconsistent |= any(v["verdict"] == claims.INCONSISTENT for v in report["claims"])
        ill |= bool(malformed(report))
        print(json.dumps({"scheme": spec["name"], **report}, indent=1)
              if "--json" in argv else render(spec, report))
    return 3 if inconsistent or ill else 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
