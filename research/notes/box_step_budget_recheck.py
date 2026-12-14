"""Rerun our order kernel (physverify/rk_box.py as checked out) on every stored row of benchmark/crosscheck_rk at
S = 4, 6, 10 (the row's typed input, and the raw input where the row has an `ours_raw`) and compare verdict, reason,
text, method and witness_search with results_S4/S6/S10.jsonl. The second method is not rerun. Rows reused from
S = 6 are rerun on their stored typed input (the same input as the S = 6 row).

    uv run python research/notes/box_step_budget_recheck.py [processes]

Written for the step-budget preregistration entry of 2026-12-14 (benchmark/prereg/, slug
rk-box-step-budget-retire-max-seconds); see research/notes/box-step-budget.md.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmark" / "crosscheck_rk"))
import run as X  # noqa: E402  (benchmark/crosscheck_rk/run.py)

FIELDS = ("verdict", "reason", "text", "method", "witness_search")


def job(a):
    item, S, kind, stored = a
    if kind == "raw":
        given, old = item["raw"], stored["ours_raw"]
    else:
        given, old = stored["typed"], stored["ours"]
        if not stored.get("reused_from_S6") and X.typed_input(item, S)[0] != given:
            return item["id"], S, kind, "typed input differs from the stored one", False
    new = X.run_ours(item["form"], given, item["property"])[0]
    diff = {f: (old.get(f), new.get(f)) for f in FIELDS if old.get(f) != new.get(f)}
    return item["id"], S, kind, diff or None, "limit" in str(new.get("reason"))


def main():
    items = {}
    for line in (ROOT / "benchmark/crosscheck_rk/items.jsonl").open():
        it = json.loads(line)
        items[it["id"]] = it
    jobs = []
    for S in (4, 6, 10):
        for line in (ROOT / f"benchmark/crosscheck_rk/results_S{S}.jsonl").open():
            rec = json.loads(line)
            jobs.append((items[rec["id"]], S, "typed", rec))
            if rec.get("ours_raw"):
                jobs.append((items[rec["id"]], S, "raw", rec))
    n = diffs = limits = 0
    by = {}
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        for iid, S, kind, diff, lim in pool.imap_unordered(job, jobs, chunksize=4):
            n += 1
            by[(S, kind)] = by.get((S, kind), 0) + 1
            limits += lim
            if diff:
                diffs += 1
                print("DIFF", iid, S, kind, diff, flush=True)
    print("verdicts by (S, input):", sorted(by.items()))
    print(f"verdicts {n}; differences {diffs}; reasons containing 'limit' {limits}")


if __name__ == "__main__":
    main()
