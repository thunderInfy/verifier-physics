"""J0 macro rerun (prereg entry 20261212T*-ec-s4-v4-j0-macro-rerun.md): the 14 rows J0 refused because Julia threw
UndefVarError for a macro (12 `@load_preference`, 2 `@muladd`) were not rerun after the depot correction
(20261212T101500Z, which added MuladdMacro and Preferences). This moves exactly the Julia results of those 14 rows
(8 package contents) to out/j0/run/julia_pre14/ (kept on record) and reruns j0_gate's Julia side, which runs only
the packages without a result, with the corrected depot, then the report. Nothing else is rerun; j0_gate.py is
unchanged.

    uv run python benchmark/ec_s4/v4/j0_macro_rerun.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE / "out" / "j0" / "run"
PREF = ("c2_pref_bool_default", "pref_default_selects_true_sqrt")
# (set, id) of the 14 rows; each holds in two stacks except a3prime's (a6 only), so 2 + 5x2 + 1x2 = 14.
KEYS = ([("a3prime", i) for i in PREF] + [("c3", f"pref_ok_{i}") for i in range(5)]
        + [("frozen-toys", "euler_1d_muladd.jl:flux_ranocha:S")])
MARKS = ("`@load_preference` not defined", "`@muladd` not defined")


def result_names() -> list:
    """The Julia result file names (julia/<name>.json) of the 14 rows, from packages.json."""
    names = set()
    for x in json.loads((RUN / "packages.json").read_text()):
        if (x["k"][0], x["k"][1]) in KEYS and x["mat"] is None:
            names.add(f"{x['content_sha256']}__{x['flux']}__{x['eq_type']}")
    return sorted(names)


def main() -> int:
    sys.path.insert(0, str(HERE))
    import j0_gate as G  # noqa: PLC0415
    import j0_report as RP  # noqa: PLC0415
    keep = RUN / "julia_pre14"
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
    print("results of the 14 rows", len(names), "kept in julia_pre14", len(list(keep.glob("*.json"))), flush=True)
    rows = G.scope()
    G.run_julia_side(rows)
    RP.write(G.results(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
