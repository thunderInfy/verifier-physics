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


def read_object(path) -> dict:
    try: spec = json.loads(Path(path).read_text())
    except ValueError as ex: raise Malformed(f"{path} is not JSON: {ex}") from ex
    if not isinstance(spec, dict): raise Malformed(f"{path} holds no JSON object")
    return spec


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    alpha = next((Fraction(a.split("=", 1)[1]) for a in argv if a.startswith("--alpha=")), registry.DEFAULT_ALPHA)
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    try:
        th = load_theory(read_object(args[0]))
    except Malformed as ex:
        tool = Path(__file__).parents[1] / "tools/sharp_bound.py"                       # absent in an installed package
        code = runpy.run_path(str(tool))["main"](argv) if tool.exists() else None      # None: not a scheme spec
        if code is not None:
            return code
        print(json.dumps({"file": args[0], "refused": "MALFORMED", "reason": str(ex)}, indent=1) if as_json else f"MALFORMED: {ex}")
        return 3
    evidence = registry.load(args[1:], alpha)
    report = judge(th, evidence, plan(th, evidence))
    print(json.dumps(asdict(report), indent=2, default=str) if as_json else render(report))
    return {"REFUTED": 1, "MALFORMED": 3, "EXCLUDED": 4}.get(report.verdict, 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
