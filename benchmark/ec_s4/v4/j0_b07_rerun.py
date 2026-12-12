"""J0 B07 rerun (prereg entry 20261212T*-ec-s4-v4-j0-b07-rerun.md): blind1 B07 (both stacks, one package content)
was refused because Julia threw "`@muladd` not defined", the same kind as the 14 macro rows of entry
20261212T112203Z, but it was not among them. This is j0_macro_rerun.py's method for that one content: move its
Julia result to out/j0/run/julia_preb07/ (kept on record), rerun j0_gate's Julia side, which runs only the packages
without a result, with the corrected depot, then the report. Nothing else is rerun; j0_gate.py is unchanged.

    uv run python benchmark/ec_s4/v4/j0_b07_rerun.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE / "out" / "j0" / "run"
KEYS = [("blind1", "B07")]
MARKS = ("`@muladd` not defined",)


def result_names() -> list:
    """The Julia result file names (julia/<name>.json) of B07's rows, from packages.json."""
    names = set()
    for x in json.loads((RUN / "packages.json").read_text()):
        if (x["k"][0], x["k"][1]) in KEYS and x["mat"] is None:
            names.add(f"{x['content_sha256']}__{x['flux']}__{x['eq_type']}")
    return sorted(names)


def main() -> int:
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    import j0_report as RP  # noqa: PLC0415
    keep = RUN / "julia_preb07"
    keep.mkdir(exist_ok=True)
    names = result_names()
    for n in names:
        p = RUN / "julia" / f"{n}.json"
        if not p.exists():
            continue                     # resumable: already moved (and maybe already rerun)
        err = json.loads(p.read_text())["julia"].get("error", "")
        if (keep / p.name).exists() or not any(m in err for m in MARKS):
            continue                     # already rerun: never move a rerun result over the kept one
        p.rename(keep / p.name)
    print("results of B07", len(names), "kept in julia_preb07", len(list(keep.glob("*.json"))), flush=True)
    rows = G.scope()
    G.run_julia_side(rows)
    RP.write(G.results(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
