"""The nesting measurement again, after the walks share subtrees (benchmark/differential/fix1/nesting_after.json).

usage: uv run python benchmark/differential/fix1/nesting_after.py [--state <jsonl>]    # about 10 to 30 minutes

nesting_bound.py measured, per depth d of abs/min/max/minmod and for the sweep's balanced minmod tree, whether
each probe of the no-answer sweep (tools/no_answer_sweep.py: its own subprocess, 10 s from the end of the
imports, 2 GiB of address space) gets a verdict or a refusal: minmod failed from depth 4, and on the balanced
tree. This script runs the very same probes (nesting_bound.inputs) on this tree, which shares repeated subtrees
in its walks (expr, schemes/poly, defined, units, tools/eulerlagrange), compares the sort keys of the normal
form without writing them out, refuses a Lean term past limits.MAX_LEAN_TERM_CHARS and answers UNKNOWN past
checks.MAX_SIGN_CELLS. It is measured with the depth bound set to 8, above every depth here, so that no probe is
refused for its depth; the table gives, per depth, the probes without a verdict before (nesting_bound.json)
and after, and the largest depth d such that every depth up to d is good.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nesting_bound as B  # noqa: E402

S = B.S
OUT = HERE / "nesting_after.json"


def main(argv: list[str]) -> int:
    state = Path(argv[argv.index("--state") + 1]) if "--state" in argv else None
    done = {}
    if state and state.is_file():
        for row in map(json.loads, state.read_text().splitlines()):
            done[row["carrier"], row["input"]] = row["outcome"]
    from physverify import limits
    assert limits.MAX_PIECEWISE_DEPTH >= max(B.DEPTHS), "measure with a bound above every depth measured"
    rows = []
    for d, f, text in B.inputs():
        for carrier in S.CARRIERS:
            if (carrier, text) not in done:
                done[carrier, text] = S.probe(B.ROOT, carrier, text)["outcome"]
                if state:
                    with state.open("a") as fh:
                        fh.write(json.dumps({"carrier": carrier, "input": text, "outcome": done[carrier, text]}) + "\n")
                print(d, f, carrier, done[carrier, text][:80], flush=True)
            rows.append({"depth": d, "function": f, "input": text, "carrier": carrier,
                         "outcome": done[carrier, text], "kind": S.kind(done[carrier, text])})
    ok = lambda r: r["kind"] in ("answer", "refusal")
    before = json.loads(B.OUT.read_text())
    old = {(r["carrier"], r["input"]): r for r in before["probes"]}
    chains = [r for r in rows if r["function"] in B.FUNCTIONS]
    balanced = [r for r in rows if r["function"] not in B.FUNCTIONS]
    table = {str(d): {"probes": sum(r["depth"] == d for r in chains),
                      "no verdict before": sum(r["depth"] == d and not ok(old[r["carrier"], r["input"]]) for r in chains),
                      "no verdict after": sum(r["depth"] == d and not ok(r) for r in chains),
                      "refusals after": sum(r["depth"] == d and r["kind"] == "refusal" for r in chains)}
             for d in B.DEPTHS}
    good = [d for d in B.DEPTHS if all(ok(r) for r in chains if r["depth"] == d)]
    OUT.write_text(json.dumps({
        "about": "nesting_after.py (never edited by hand): the probes of nesting_bound.json (each as the no-answer "
                 "sweep runs it, 10 s, 2 GiB) on this tree, with the depth bound at 8; before = nesting_bound.json.",
        "limits": {"wall_seconds": S.WALL, "address_space_bytes": S.MEMORY},
        "depths": list(B.DEPTHS), "functions": list(B.FUNCTIONS),
        "by_depth": table,
        "balanced_tree": {"input": B.BALANCED, "probes": len(balanced),
                          "no verdict before": sum(not ok(old[r["carrier"], r["input"]]) for r in balanced),
                          "no verdict after": sum(not ok(r) for r in balanced)},
        "good_depths": good,
        "largest_good_depth": max((d for d in B.DEPTHS if all(x in good for x in B.DEPTHS if x <= d)), default=None),
        "outcomes_changed_on_answered_probes": [
            {"input": r["input"], "carrier": r["carrier"], "before": old[r["carrier"], r["input"]]["outcome"],
             "after": r["outcome"]}
            for r in rows if ok(old[r["carrier"], r["input"]]) and old[r["carrier"], r["input"]]["outcome"] != r["outcome"]],
        "probes": rows}, indent=1) + "\n")
    print(json.dumps({"by_depth": table, "good": good}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
