"""Usage: python -m physverify THEORY.json [EVIDENCE.json ...] [--json] [--alpha=0.01]
       python -m physverify SCHEME.json [SCHEME.json ...] [--json] [--lean-packages=DIR]
--alpha is the family-wise error budget of the statistical channel (default 0.01). Schemes go to tools/sharp_bound.py."""

import json, runpy, sys
from dataclasses import asdict
from pathlib import Path
from fractions import Fraction

from . import registry
from .judge import judge, render
from .planner import plan
from .theory import Malformed, load_theory


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    alpha = next((Fraction(a.split("=", 1)[1]) for a in argv if a.startswith("--alpha=")), registry.DEFAULT_ALPHA)
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    try:
        th = load_theory(args[0])
    except Malformed as ex:
        tool = Path(__file__).parents[1] / "tools/sharp_bound.py"                       # absent in an installed package
        code = runpy.run_path(str(tool))["main"](argv) if tool.exists() else None      # None: not a scheme spec
        return code if code is not None else print(f"MALFORMED: {ex}") or 3
    evidence = registry.load(args[1:], alpha)
    report = judge(th, evidence, plan(th, evidence))
    print(json.dumps(asdict(report), indent=2, default=str) if as_json else render(report))
    return {"REFUTED": 1, "MALFORMED": 3, "EXCLUDED": 4}.get(report.verdict, 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
