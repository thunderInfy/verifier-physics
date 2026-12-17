"""The seeded-referee study's realised-draw power at the main run's S2 n (PREREG Amendment 3, "When"). Writes
`POWER93.md`.

Amendment 3 burns the ceiling pilot's 12 targets (all S2), so the main run's S2 n is 93, not 105. This recomputes
`draw/SUPPLY.md`'s realised-draw power on the 93 S2 plants of the main run in their spec files, with the supply
check's own resample (`draw/supply.py`'s `resample`, which runs `power/sim.py`'s model and test with sim.py's seed,
R, B, grid and margin). The 12 pilot targets are `build_key.pilot_pass` of `draw/plants.json` (Amendment 3's pass).
Nothing else changes; like SUPPLY.md, this record never changes n or the test (section 12).

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/key/power93.py            # write POWER93.md
  uv run python research/next-paper/seeded-referee/key/power93.py --check    # exit 1 if POWER93.md would differ
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SR = HERE.parent
OUT = HERE / "POWER93.md"
DATE = "2026-12-17"
ATOMS = ("O", "C", "D")

sys.path.insert(0, str(HERE))
import build_key as BK  # noqa: E402  (pilot_pass: Amendment 3's 12 targets)

_spec = importlib.util.spec_from_file_location("sr_supply", SR / "draw" / "supply.py")
supply = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(supply)
sim = supply.sim

PLANTS = SR / "draw" / "plants.json"
SUPPLY_PY = SR / "draw" / "supply.py"
SUPPLY_MD = SR / "draw" / "SUPPLY.md"
SIM_PY = SR / "power" / "sim.py"
SIM_OUT = SR / "power" / "sim_out.json"
PLANTS_SHA256 = BK.INPUTS[f"{BK.SR_REL}/draw/plants.json"]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main_s2() -> dict:
    if sha256(PLANTS) != PLANTS_SHA256:
        raise SystemExit("draw/plants.json is not the pinned file")
    plants = json.loads(PLANTS.read_text())["plants"]
    pilot = BK.pilot_pass(plants)["targets"]
    s2_all = [p for p in plants if "S2" in p["strata"]]
    s2 = [p for p in s2_all if p["id"] not in set(pilot)]
    specs = sorted({p["spec_file"] for p in s2})
    return {"pilot": pilot, "n_all": len(s2_all), "specs_all": len({p["spec_file"] for p in s2_all}),
            "n": len(s2), "specs": specs,
            "spec_idx": np.array([specs.index(p["spec_file"]) for p in s2]),
            "per_atom": {a: sum(p["atom"] == a for p in s2) for a in ATOMS},
            "per_spec": sorted((sum(p["spec_file"] == s for p in s2) for s in specs), reverse=True)}


def render() -> str:
    grid = sim.FULL
    m = main_s2()
    r105 = supply.realised()
    so = json.loads(SIM_OUT.read_text())
    exp = so["results"]["structure"]["S2 K2"]
    pre = {(c["p"], c["rho"], c["icc"]): c for c in so["results"]["cells"]
           if c["stratum"] == "S2" and c["cap"] == "K2"}
    res93 = supply.resample(m["spec_idx"], grid)
    res105 = supply.resample(r105["spec_idx"], grid)
    k = lambda c: (c["p"], c["rho"], c["icc"])  # noqa: E731
    at105 = {k(c): c for c in res105}
    plan = sim.PLAN
    pk = (plan["p"], plan["rho"], plan["icc"])
    a93 = next(c for c in res93 if k(c) == pk)
    f = sim.fmt
    L = [f"# Seeded study: realised-draw power at the main run's S2 n ({DATE})", "",
         "Written by `key/power93.py`; do not edit. `uv run python research/next-paper/seeded-referee/key/power93.py "
         "--check` reproduces it byte for byte. PREREG Amendment 3 (\"When\"): the 12 pilot targets are burned, so "
         f"the main run's S2 n is {m['n']}; this figure, not `draw/SUPPLY.md`'s at n = {r105['n']}, is the "
         "realised-draw power the abstract prints beside the planning power of sections 12 and 16. Section 12: this "
         "record never changes n or the test.", "",
         "## The main run's S2 plants", "",
         f"The {m['n_all']} S2 plants of `draw/plants.json` less Amendment 3's 12 pilot targets (`build_key.py`'s "
         "`pilot_pass`): " + ", ".join(f"`{i}`" for i in m["pilot"]) + ".", "",
         "| | main run | whole S2 draw |", "|---|---:|---:|",
         f"| S2 plants, n | {m['n']} | {r105['n']} |",
         f"| spec files (the analysis clusters) | {len(m['specs'])} | {len(r105['specs'])} |"]
    for a in ATOMS:
        L.append(f"| atom {a} | {m['per_atom'][a]} | {r105['per_atom'][a]} |")
    L += ["", "Plants per spec file (main run): " + ", ".join(str(x) for x in m["per_spec"]) + ".", "",
          "## Power", "",
          f"`draw/supply.py`'s `resample`, unchanged: `power/sim.py`'s model and test (seed `{sim.SEED_TEXT}`, "
          f"R = {grid['R']}, B = {grid['B']}, the study's bootstrap draws, the {math.ceil(0.05 * grid['B'])}th "
          f"smallest replicate, margin {sim.MARGIN}), with the structure fixed to the {m['n']} main-run S2 plants in "
          f"their {len(m['specs'])} spec files. The n = {r105['n']} column is the same resample on the whole S2 "
          "draw, run here again; it must equal `draw/SUPPLY.md`'s column (checked when this file is written).", "",
          f"**Planning cell (p {plan['p']}, rho {plan['rho']}, ICC {plan['icc']}): power {f(a93['power'])} (MC SE "
          f"{f(a93['mcse'])}) at the main run's n = {m['n']}, {len(m['specs'])} spec files; "
          f"{f(at105[pk]['power'])} (MC SE {f(at105[pk]['mcse'])}) at n = {r105['n']} (`draw/SUPPLY.md`); "
          f"pre-signing {f(pre[pk]['power'])} (MC SE {f(pre[pk]['mcse'])}) at the expected n {exp['n_mean']}.**", "",
          f"| p | rho | ICC | power, n = {m['n']} | MC SE | power, n = {r105['n']} | MC SE | power, pre-signing | "
          "MC SE |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for c in res93:
        b, q = at105[k(c)], pre[k(c)]
        L.append(f"| {c['p']} | {c['rho']} | {c['icc']} | {f(c['power'])} | {f(c['mcse'])} | {f(b['power'])} | "
                 f"{f(b['mcse'])} | {f(q['power'])} | {f(q['mcse'])} |")
    L += ["", "## Inputs (sha256)", ""]
    for p in (PLANTS, SUPPLY_PY, SUPPLY_MD, SIM_PY, SIM_OUT):
        L.append(f"- `{p.relative_to(SR)}`: `{sha256(p)}`")
    text = "\n".join(L) + "\n"
    supply_rows = {ln for ln in SUPPLY_MD.read_text().splitlines() if ln.startswith("| 0.")}
    for c in res105:
        q = pre[k(c)]
        row = (f"| {c['p']} | {c['rho']} | {c['icc']} | {f(c['power'])} | {f(c['mcse'])} | {f(q['power'])} | "
               f"{f(q['mcse'])} |")
        if row not in supply_rows:
            raise SystemExit(f"the n = {r105['n']} resample does not reproduce draw/SUPPLY.md: {row}")
    return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = render()
    if a.check:
        ok = OUT.is_file() and OUT.read_text() == text
        print("ok" if ok else "differs")
        return 0 if ok else 1
    OUT.write_text(text)
    print(f"wrote {OUT.name}; sha256 {hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
