"""The measurement behind `physverify/limits.py` MAX_PIECEWISE_DEPTH (benchmark/differential/fix1/nesting_bound.json).

usage: uv run python benchmark/differential/fix1/nesting_bound.py [--state <jsonl>]    # about 10 to 40 minutes

The no-answer sweep (tools/no_answer_sweep.py) found that min, max and minmod nested inside the depth bound
can still give no answer: `expr.piecewise` writes each argument several times (minmod 8 times), and the walks
of the checker do not share subtrees, so the work grows as a power of the depth. The bound is a resource limit.
This script measures it: for each depth d in DEPTHS and each nesting function, the input nested d deep (the
sweep's own form, `f(` * d + `x` + `,1)` * d; abs with one argument), and the sweep's balanced minmod tree,
put on every carrier of the sweep, each probe as the sweep runs it (`no_answer_sweep.probe`: its own
subprocess, 10 s from the end of the imports, 2 GiB of address space), on this tree. The bound of the tree the
probes ran on was 8, above every depth here, so no input is refused for its depth. A depth d is good when every probe of
depth d is answered or refused; the bound would be the largest good depth, floor 5. Measured 2026-12-01: depths 2
and 3 are good and 4 to 7 are not (minmod), and the balanced tree of depth 3 fails, so no bound >= 5 is good
and limits.py keeps 8 (docs/FAULTS.md, the no-answer row).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import no_answer_sweep as S  # noqa: E402

DEPTHS = (2, 3, 4, 5, 6, 7)       # the brief asked for 5, 6, 7 (floor 5); 2 to 4 measured after 5 failed
FLOOR = 5
FUNCTIONS = ("minmod", "max", "min", "abs")
BALANCED = "minmod(minmod(minmod(x,1),minmod(x,2)),minmod(minmod(x,3),minmod(x,4)))"   # the sweep's, depth 3
OUT = HERE / "nesting_bound.json"


def nested(f: str, d: int) -> str:
    return f"{f}(" * d + "x" + (")" if f == "abs" else ",1)") * d


def inputs():
    for d in DEPTHS:
        for f in FUNCTIONS:
            yield d, f, nested(f, d)
    yield 3, "minmod (balanced: 7 minmods)", BALANCED


def main(argv: list[str]) -> int:
    state = Path(argv[argv.index("--state") + 1]) if "--state" in argv else None
    done = {}
    if state and state.is_file():
        for row in map(json.loads, state.read_text().splitlines()):
            done[row["carrier"], row["input"]] = row["outcome"]
    from physverify import limits
    assert limits.MAX_PIECEWISE_DEPTH >= max(DEPTHS), "measure with a bound above every depth measured"
    rows = []
    for d, f, text in inputs():
        assert len(text) <= S.MAX_CHARS, text
        for carrier in S.CARRIERS:
            if (carrier, text) not in done:
                done[carrier, text] = S.probe(ROOT, carrier, text)["outcome"]
                if state:
                    with state.open("a") as fh:
                        fh.write(json.dumps({"carrier": carrier, "input": text, "outcome": done[carrier, text]}) + "\n")
                print(d, f, carrier, done[carrier, text][:80], flush=True)
            rows.append({"depth": d, "function": f, "input": text, "carrier": carrier,
                         "outcome": done[carrier, text], "kind": S.kind(done[carrier, text])})
    ok = lambda r: r["kind"] in ("answer", "refusal")
    table = {d: {"probes": sum(r["depth"] == d for r in rows), "no verdict": sum(r["depth"] == d and not ok(r) for r in rows)}
             for d in sorted({r["depth"] for r in rows})}
    good = [d for d in DEPTHS if all(ok(r) for r in rows if r["depth"] == d and r["function"] in FUNCTIONS)]
    # the largest d >= FLOOR with every depth from FLOOR to d good; None when FLOOR itself is not good
    bound = max((d for d in DEPTHS if d >= FLOOR and all(x in good for x in DEPTHS if FLOOR <= x <= d)), default=None)
    OUT.write_text(json.dumps({
        "about": "nesting_bound.py (never edited by hand): per depth d, the inputs nested d deep on every carrier "
                 "of the no-answer sweep, each probe as the sweep runs it (10 s, 2 GiB), on a tree whose depth "
                 "bound (8) is above every depth measured; and the sweep's balanced minmod tree (depth 3).",
        "limits": {"wall_seconds": S.WALL, "address_space_bytes": S.MEMORY},
        "depths": list(DEPTHS), "functions": list(FUNCTIONS),
        "by_depth": {str(k): v for k, v in table.items()},
        "good_depths": good, "floor": FLOOR, "largest_good_depth_from_floor": bound,
        "largest_good_depth": max((d for d in DEPTHS if all(x in good for x in DEPTHS if x <= d)), default=None),
        "balanced_tree_no_verdict": sum(1 for r in rows if r["depth"] == 3 and not ok(r)),
        "probes": rows}, indent=1) + "\n")
    print(json.dumps({"by_depth": table, "good": good, "bound": bound}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
