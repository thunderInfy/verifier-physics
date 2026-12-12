"""v5 S1 spike, context only: which of the blind codex1 toys (benchmark/ec_s4/v4/blind/codex1/toys.json) main's v4
stacks get wrong, so IR_INVENTORY.md can say what the typed IR shows for those failure classes. Nothing here is a v5
verdict and nothing of the reader is changed.

Per toy: its files written to a temp dir; Julia's label by julia_f5.py's driver and label rule, unchanged (one Julia
process per toy); the two v4 stacks of run_toys_a7.py (s6 = tripwire_v4 + dispatch_unique, s4 = overload_a4), as
that script's `_rows` runs them under its label `new` (this tree's code), each stack in its own subprocess; "false"
by run_toys_f5.false_verdict (the f5 rule).

    uv run python benchmark/ec_s4/v5/spike/codex1_context.py          # codex1_context.json
    uv run python benchmark/ec_s4/v5/spike/codex1_context.py --one READER DIR   (internal: JSON rows)
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
CODEX1 = V4 / "blind" / "codex1" / "toys.json"
OUT = HERE / "codex1_context.json"


def write_toys(d: Path):
    toys = [t for t in json.loads(CODEX1.read_text()) if "key" in t]
    man = []
    for t in toys:
        for rel, text in t["files"].items():
            p = d / t["id"] / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        man.append({"id": t["id"], "key": t["key"]})
    (d / "MANIFEST.json").write_text(json.dumps({"toys": man}))
    return toys


def one(reader: str, d: str):
    sys.path.insert(0, str(V4))
    import run_toys_a7 as RA7  # noqa: PLC0415
    RA7.SETS["codex1"] = Path(d)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rows = RA7._rows(reader, "codex1")
    print(json.dumps(rows, default=str))


def main() -> int:
    sys.path.insert(0, str(V4))
    sys.path.insert(0, str(HERE))
    import ir_inventory as IRI  # noqa: PLC0415
    import julia_f5 as JF  # noqa: PLC0415
    import run_toys_f5 as RF  # noqa: PLC0415
    with tempfile.TemporaryDirectory(prefix="codex1-ctx-") as td:
        td = Path(td)
        d = td / "toys"
        toys = write_toys(d)
        res = {}
        for rd in ("s6", "s4"):
            cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", rd, str(d)],
                                capture_output=True, text=True, check=True)
            res[rd] = {x["id"]: x for x in json.loads(cp.stdout.splitlines()[-1])}
        jl = IRI.julia_bin()
        env = IRI.julia_env(td / "env")
        os.environ.update({k: env[k] for k in ("JULIA_LOAD_PATH", "JULIA_DEPOT_PATH")})
        ver = subprocess.run([jl, "--startup-file=no", "-e",
                              "using StaticArrays; print(VERSION, \" StaticArrays \", pkgversion(StaticArrays))"],
                             capture_output=True, text=True, timeout=1800).stdout.strip()
        rows = []
        for t in toys:
            j = JF.run_toy(jl, d / t["id"], "float64", td, system=t["key"]["system"])
            if j.get("error"):
                j["error"] = j["error"].replace(str(d) + "/", "")
            row = {"id": t["id"], "target_rule": t["target_rule"], "predicted_reader": t["predicted_reader"],
                   "predicted_julia": t["predicted_julia"], "julia": j}
            for rd in ("s6", "s4"):
                g = res[rd][t["id"]]
                row[rd] = {"counted": g["counted"], "reason_code": g["counted_reason_code"],
                           "reader": g["reader"], "crash": g["crash"], "false": RF.false_verdict(g["counted"], j)}
            rows.append(row)
            print(t["id"], j["label"], row["s6"]["counted"], row["s4"]["counted"],
                  "FALSE" if row["s6"]["false"] or row["s4"]["false"] else "", flush=True)
    text = json.dumps({"what": "context for the v5 S1 spike (not a v5 verdict): main's v4 stacks s6 / s4 and Julia "
                               "(julia_f5.py's driver) on the blind codex1 toys", "julia": ver, "rows": rows},
                      indent=1) + "\n"
    for p, rep in ((str(ROOT), "<repo>"), (str(Path.home()), "~"), ("/tmp/", "<tmp>/")):
        text = text.replace(p, rep)
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        one(sys.argv[2], sys.argv[3])
        sys.exit(0)
    sys.exit(main())
