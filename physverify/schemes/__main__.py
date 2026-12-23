"""Usage: python -m physverify.schemes SPEC.json [SPEC.json ...] [--json] [--lean]

--lean kernel-checks the exact verdicts in scope (lean_cert.py) in one Lean run for all specs and
upgrades their guarantee to "proven (Lean)"; without Lean, or if a proof fails, they keep the
exact-Python label. Lean never changes a verdict.

Exit code 1 if any named claim is refuted (exactly or empirically), suspicious or INCONSISTENT
(for a spec with no named claims: if any raw check is). Exit code 3 if any claim is INCONSISTENT,
which is a checker, spec or claims-table bug, not a physics result, and if any claim is MALFORMED (ill-posed
input: an empty range, a bound of the wrong sign, no entropy pair, an expression with a value at no state), as
for a MALFORMED theory (README, Verdicts). A file that cannot be read (a damaged formula, a name or a function
we do not know, a missing flux, an unknown claim name) gives the one line MALFORMED with the reason, and an input past the
checker's bounds the line NOT CHECKED; both exit 3. With --json the line is an object: file, refused, reason."""

import json
import sys

from . import check, claims, failed, malformed, read_spec, refusal, render


def main(argv: list[str]) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        return print(__doc__) or 2
    bad = inconsistent = ill = False
    runs = []
    for path in paths:
        try: runs.append((spec := read_spec(path), check(spec)))
        except ValueError as ex: return print(refusal(path, ex, "--json" in argv)) or 3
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
