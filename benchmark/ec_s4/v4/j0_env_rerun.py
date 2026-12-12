"""J0 correction 20261212T101500Z: run 1's depot held StaticArrays only, so every package that does
`using MuladdMacro` failed to load for that reason alone. With MuladdMacro added to the depot (StaticArrays unchanged),
this moves exactly those run-1 Julia results (outcome 'failed to load', error 'Package MuladdMacro not found') to
out/j0/run/julia_run1/ (kept on record) and reruns j0_gate's Julia side, which runs only the packages without a result,
then the report. Nothing else is rerun; j0_gate.py is unchanged.

    uv run python benchmark/ec_s4/v4/j0_env_rerun.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE / "out" / "j0" / "run"
MARK = "Package MuladdMacro not found"


def env_failures() -> list:
    out = []
    for p in sorted((RUN / "julia").glob("*.json")):
        j = json.loads(p.read_text())["julia"]
        if j["outcome"] == "failed to load" and MARK in j.get("error", ""):
            out.append(p)
    return out


def main() -> int:
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    import j0_report as RP  # noqa: PLC0415
    keep = RUN / "julia_run1"
    keep.mkdir(exist_ok=True)
    moved = env_failures()
    for p in moved:
        p.rename(keep / p.name)
    print("moved", len(moved), flush=True)
    rows = G.scope()
    G.run_julia_side(rows)
    RP.write(G.results(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
