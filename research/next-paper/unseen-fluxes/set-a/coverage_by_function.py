"""Coverage of set A over distinct functions, by author. The judge prints coverage over strings only.

The rule is in the preregistration (benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md): only strings the third
reader takes count; strings with equal values at the judge's 55 states are one function; a function is answered
(certified or inconsistent) if at least one of its spellings is. For one author, only that author's spellings count.

    uv run python research/next-paper/unseen-fluxes/set-a/coverage_by_function.py"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from judge import STATES, function  # noqa: E402

rows = json.loads((HERE / "A.json").read_text())
records = [json.loads((HERE / "A/results" / f"{i:04}.json").read_text()) for i in range(len(rows))]
assert [r["row"] for r in records] == rows and all("judged" in r for r in records)

print(f"distinct functions: equal values at {len(STATES)} states")
for author in ("claude", "codex", "both together"):
    some = [r for r in records if author in (r["row"]["author"], "both together")]
    answered = {}
    for r in some:
        f = function(r["row"]["flux"])
        if f is not None:
            answered[f] = answered.get(f, False) or r["answer"]["outcome"] in ("certified", "inconsistent")
    refused = sum(function(r["row"]["flux"]) is None for r in some)
    print(f"{author}: {sum(answered.values())} of {len(answered)} distinct functions answered; "
          f"the third reader does not take {refused} of {len(some)} strings")
