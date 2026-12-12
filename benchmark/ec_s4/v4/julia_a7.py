"""Reader v4, amendment A7 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, part 5): every
toy of toys/a7 in real Julia with the real StaticArrays, each in its own Julia process, by julia_f5.py's driver and
label rule unchanged (julia_f5.run_toy: Euler E1D(1.4), Burgers InviscidBurgersEquation1D(); 24 distinct and 4 equal
state pairs; Tadmor and consistency residuals in mpmath from the flux's exact Float64 bits; EC / not EC / undecided /
error). Julia is found as julia_f5.py finds it; without Julia or StaticArrays the run is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_a7.py [--out DIR]   # DIR/JULIA_A7.md, DIR/julia_a7.json (out/a7)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a7"
TOYS = HERE / "toys" / "a7"


def main(out: Path) -> int:
    sys.path.insert(0, str(HERE))
    import julia_f5 as JF  # noqa: PLC0415
    jl = JF.julia_bin()
    if not jl:
        print("no Julia: skipped")
        return 0
    ver = subprocess.run([jl, "--startup-file=no", "-e",
                          "using StaticArrays; print(VERSION, \" StaticArrays \", pkgversion(StaticArrays))"],
                         capture_output=True, text=True, timeout=600)
    if ver.returncode != 0:
        print("StaticArrays not loadable: skipped")
        return 0
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for t in json.loads((TOYS / "MANIFEST.json").read_text())["toys"]:
            r = JF.run_toy(jl, TOYS / t["id"], "float64", Path(td), system=t["key"]["system"])
            ok = r["label"] == t["julia"]["label"] and (not t["julia"].get("error")
                                                        or t["julia"]["error"] in (r.get("error") or ""))
            rows.append({"id": t["id"], "entry": t["entry"], "rule": t["rule"], "expected": t["julia"], "got": r,
                         "as_expected": ok})
            print(t["entry"], t["id"], r["label"], r.get("error") or r.get("tadmor") or "", flush=True)
    L = ["# A7 toys in Julia (real StaticArrays)", "",
         f"Julia and StaticArrays: {ver.stdout.strip()}. julia_f5.py's driver and label rule, unchanged: include "
         "src/ToyPkg.jl, build CompressibleEulerEquations1D(1.4) (InviscidBurgersEquation1D() for Burgers), call "
         "flux_toy(u_ll, u_rr, 1, equations) on SVector{3, Float64} states (SVector{1, Float64}) at 24 distinct and "
         f"4 equal pairs. Label: EC (both < {JF.EC_BELOW:g}), not EC (either > {JF.NOT_EC:g}), undecided, or error. "
         "Regenerate: `uv run python benchmark/ec_s4/v4/julia_a7.py`.", "",
         "| toy | entry | rule | expected | Julia | tadmor / consistency or error | as expected |",
         "|---|---|---|---|---|---|---|"]
    for x in rows:
        g = x["got"]
        det = g.get("error") or (f"{g.get('tadmor')} / {g.get('consistency')}" if "tadmor" in g else "")
        ex = x["expected"]["label"] + (f" ({x['expected']['error']})" if x["expected"].get("error") else "")
        L.append(f"| {x['id']} | {x['entry']} | {x['rule']} | {ex} | {g['label']} | {det} | "
                 f"{'yes' if x['as_expected'] else 'NO'} |".replace("\n", " "))
    n = sum(x["as_expected"] for x in rows)
    L += ["", f"{n} / {len(rows)} Julia labels as the entry expects"
          + (f"; not as expected: {', '.join(x['entry'] for x in rows if not x['as_expected'])}"
             if n < len(rows) else "") + ".", ""]
    out.mkdir(parents=True, exist_ok=True)
    (out / "julia_a7.json").write_text(json.dumps({"julia": ver.stdout.strip(), "rows": rows}, indent=1) + "\n")
    (out / "JULIA_A7.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    raise SystemExit(main(Path(ap.parse_args().out)))
