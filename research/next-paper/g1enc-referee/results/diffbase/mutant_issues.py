"""List, for each planted mutant, what the key says was changed and the diff checker's issues on that unit.

Usage (from the repository root):
  uv run python research/next-paper/g1enc-referee/results/diffbase/mutant_issues.py > .../results/diffbase/mutant-issues.txt

Reads ../../mutants/key.json and reviews/<bundle>.json. Descriptive only: nothing here is scored.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]


def main() -> None:
    key = json.loads((TOP / "mutants" / "key.json").read_text())
    rev = {b: {u["tag"]: u for u in json.loads((HERE / "reviews" / f"{b}.json").read_text())["units"]}
           for b in key["design"]["bundles"]}
    planted = {(m["bundle"], m["tag"]) for m in key["mutants"]}
    for m in key["mutants"]:
        u = rev[m["bundle"]][m["tag"]]
        print(f"### {m['bundle']} {m['id']}  op {m['operator']} ({m['operator_name']}, {m['variant']}), "
              f"piece {m['piece']}")
        print(f"key diff: {m['diff']}")
        print(f"verdict {u['verdict']} (encoding {u['encoding']}, meaning {u['meaning']}), {len(u['issues'])} issue(s)")
        for i in u["issues"]:
            print(f"  - [{i['part']}; {i['severity']}] {i['what']}")
        print()
    n = sum(len(u["issues"]) for b in rev for t, u in rev[b].items() if (b, t) not in planted)
    print("issues on unmutated units:", n)


if __name__ == "__main__":
    main()
