"""EXPLORATORY, written after the one route (b) run (run/route_b.jsonl): route (a) against route (b)'s executed
values, position by position, for every artifact route (a) typed that also has an adapter output.

Route (b) typed none of these artifacts. ClimaTimeSteppers.jl T0007.1-3 do not qualify because route (a) already types
them, so neither loader refuses them. moose T0030.1-3 have a G1 cause under both loaders, and route (a) did not type
them. So the pre-stated "agreement where both routes type" covers 0 artifacts. This script only describes what
execution reads beside what text reading typed, and it does not change any count. It changes no pinned file: it
imports run_route_b.equal (the pinned equality rule: exact == exact, a double == the nearest double of the rational).

    uv run python benchmark/artifact_harvest/exec_r2/run/agreement_ab.py   -> run/agreement_ab.json
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXEC = HERE.parent
AH = EXEC.parent
sys.path.insert(0, str(EXEC))
import run_route_b as RB  # noqa: E402


def a_table(item: dict) -> dict:
    """Route (a)'s typed item as {position: Fraction} (A, b, and c where (a) has it)."""
    t = {}
    for i, row in enumerate(item["A"], 1):
        for j, e in enumerate(row, 1):
            t[f"A[{i}][{j}]"] = Fraction(e["value"])
    for j, e in enumerate(item["b"], 1):
        t[f"b[{j}]"] = Fraction(e["value"])
    for i, e in enumerate(item.get("c") or [], 1):
        t[f"c[{i}]"] = Fraction(e["value"])
    return t


def main() -> int:
    rows = [json.loads(x) for x in (HERE / "route_b.jsonl").read_text().splitlines() if x.strip()]
    v2 = {(r["chunk"], r["artifact_id"]): r
          for r in map(json.loads, (AH / "round2_text" / "loader_v2.jsonl").read_text().splitlines()) if r}
    outs = RB.load_outs(EXEC / "out")
    res = []
    for r in rows:
        if not r["typed_a"]:
            continue
        out = outs.get((r["repository"], r["artifact_id"]))
        if out is None or not out.get("positions"):   # 'not code' rows carry no executed values
            continue
        lrow = v2[(r["chunk"], r["v2_artifact"])]
        a = a_table(lrow["items"][0])
        bu = dict(out.get("butcher") or {}) if out.get("form") != "butcher" else dict(out.get("positions") or {})
        bu.update(out.get("c") or {})
        pos = []
        for p in sorted(set(a) | {k for k in bu if not k.startswith("c[")}):
            ex = bu.get(p, {"value": "0", "kind": "exact"} if not p.startswith("c[") else None)
            av = a.get(p, Fraction(0) if not p.startswith("c[") else None)
            if ex is None or av is None:
                pos.append({"pos": p, "a": None if av is None else str(av),
                            "b": None if ex is None else ex["value"], "b_kind": None if ex is None else ex["kind"],
                            "agree": None, "note": "only one route has it"})
                continue
            pos.append({"pos": p, "a": str(av), "a_kind": "exact rational (INTENDED)", "b": ex["value"],
                        "b_kind": ex["kind"], "agree": RB.equal(ex, av)})
        # route (b)'s observed c beside (a)'s, if (a) has none
        c_b = {k: x["value"] for k, x in sorted((out.get("c") or {}).items())}
        res.append({"repository": r["repository"], "artifact_id": r["artifact_id"], "file": r["file"],
                    "lines": r["lines"], "manifest_status": r["status"], "adapter_status": out.get("status"),
                    "positions_from": out.get("positions_from"), "typed_b": r["typed_b"],
                    "why_not_b": r["why_not_b"], "a_c": lrow["items"][0].get("c_status"), "b_c": c_b,
                    "positions": pos,
                    "agree_all": all(x["agree"] for x in pos if x["agree"] is not None),
                    "n_compared": sum(x["agree"] is not None for x in pos),
                    "b_kinds": sorted({x["b_kind"] for x in pos if x.get("b_kind")})})
    (HERE / "agreement_ab.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    for x in res:
        print(x["repository"], x["artifact_id"], x["manifest_status"], "compared", x["n_compared"],
              "agree_all", x["agree_all"], "b kinds", x["b_kinds"], "c(b)", x["b_c"], "c(a)", x["a_c"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
