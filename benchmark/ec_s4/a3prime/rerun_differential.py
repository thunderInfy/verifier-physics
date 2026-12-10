"""A3' draft: the Julia differential (benchmark/ec_s4/differential/, unchanged harness, same prereg: same toys, seed
string, 20 points, thresholds, D5-D7) on the DRAFT reader. Phases as diff_run.py; outputs go to
benchmark/ec_s4/a3prime/rerun/differential/out unless --out is given. D2's verdict check is made against the A3'
mutation rerun (crosscheck), as the refreeze rerun did (ADDENDUM_READER_2.md B1).

    uv run python benchmark/ec_s4/a3prime/rerun_differential.py all --batch A --work W --skip-freeze-check
    uv run python benchmark/ec_s4/a3prime/rerun_differential.py crosscheck --batch A --work W --r2-out M/r2_A.jsonl
    uv run python benchmark/ec_s4/a3prime/rerun_differential.py counts --work W --markdown .../COUNTS.md
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draft_env  # noqa: E402  (the draft reader under the reader's module names)

import os  # noqa: E402

_OFFICE_JULIA = Path.home() / "office-persist" / "julia" / "bin" / "julia"
if "JULIA_BIN" not in os.environ and _OFFICE_JULIA.exists():
    os.environ["JULIA_BIN"] = str(_OFFICE_JULIA)          # the office's Julia 1.10.14, as in the earlier runs
sys.path.insert(0, str(HERE.parent / "differential"))
import diff_run  # noqa: E402

OUT = HERE / "rerun" / "differential" / "out"


def main(argv):
    if "--out" not in argv:
        argv = argv + ["--out", str(OUT)]
    OUT.mkdir(parents=True, exist_ok=True)
    if argv and argv[0] == "counts":
        import tripwire_a3 as TW
        h = TW.A2.files_tree_hash(draft_env.DRAFT)
        a = diff_run.argparse.ArgumentParser()
        a.add_argument("phase")
        a.add_argument("--work")
        a.add_argument("--markdown")
        a.add_argument("--out")
        ns = a.parse_args(argv)
        txt = diff_run.counts_md(Path(ns.out), Path(ns.work), frozen=h, title_extra=" (A3' DRAFT reader)")
        # counts_md names HEAD:benchmark/ec_s4/reader (the frozen reader); the reader that ran is the draft
        txt = txt.replace("reader tree `HEAD:benchmark/ec_s4/reader` =",
                          "frozen reader tree `HEAD:benchmark/ec_s4/reader` (NOT used) =")
        txt = txt.replace("\n## Batch A", f"\nReader that ran: the A3' draft, benchmark/ec_s4/a3prime/reader, files "
                                           f"tree {h} (NOT frozen), loaded by a3prime/draft_env.py.\n\n## Batch A", 1)
        if ns.markdown:
            Path(ns.markdown).write_text(txt)
        print(txt)
    else:
        diff_run.main(argv)
    draft_env.check()


if __name__ == "__main__":
    main(sys.argv[1:])
