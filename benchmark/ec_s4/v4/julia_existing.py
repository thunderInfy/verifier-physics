"""Amendment A7, STEP 2 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, part 7(c)): the
existing toys (not f5 / a7) whose counted decided verdict A7 turns UNKNOWN in STEP 2 (out/a7/step2_toys.json), each
run in Julia by julia_f5.py's driver and label rule unchanged, so the report can say whether main's verdict there was
false (Julia errors or is not EC) or a refusal of a true verdict. A toy the driver cannot load as a package (no
src/ToyPkg.jl) is recorded as such.

    uv run python benchmark/ec_s4/v4/julia_existing.py     # out/a7/julia_existing.json
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT = HERE / "out" / "a7"
DIRS = {"a3prime": EC / "reader" / "toys" / "a3prime"}


def cases():
    t = json.loads((OUT / "step2_toys.json").read_text())
    out = []
    for k, s in t.items():
        w = k.split("/")[1]
        if w in ("f5", "a7"):
            continue
        for c in s["changed"]:
            if c["main"][0] != c["new"][0] and (w, c["id"]) not in out:
                out.append((w, c["id"]))
    return out


def main() -> int:
    sys.path.insert(0, str(HERE))
    import julia_f5 as JF  # noqa: PLC0415
    jl = JF.julia_bin()
    ver = subprocess.run([jl, "--startup-file=no", "-e",
                          "using StaticArrays; print(VERSION, \" StaticArrays \", pkgversion(StaticArrays))"],
                         capture_output=True, text=True, timeout=600) if jl else None
    if not jl or ver.returncode != 0:
        print("no Julia or StaticArrays: skipped")
        return 0
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for w, tid in cases():
            d = DIRS.get(w, HERE / "toys" / w)
            t = next(x for x in json.loads((d / "MANIFEST.json").read_text())["toys"] if x["id"] == tid)
            if not (d / tid / "src" / "ToyPkg.jl").exists():
                got = {"label": "not a package", "why": "no src/ToyPkg.jl: the toy is a fragment Julia cannot load "
                                                        "as written"}
            else:
                got = JF.run_toy(jl, d / tid, "float64", Path(td), system=t["key"]["system"])
            rows.append({"set": w, "id": tid, "got": got})
            print(w, tid, got["label"], got.get("error") or got.get("tadmor") or got.get("why") or "", flush=True)
    (OUT / "julia_existing.json").write_text(json.dumps({"julia": ver.stdout.strip(), "rows": rows}, indent=1)
                                             + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
