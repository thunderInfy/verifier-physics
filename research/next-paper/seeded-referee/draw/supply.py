"""Seeded draw supply check (PREREG section 8, "the supply check"; section 12, "the same simulation resampled on the
ACTUAL draw's spec-file structure is a post-signing record (section 17), printed beside it; it never changes n or the
test"). Writes `SUPPLY.md`.

It reads the committed draw (`plants.json`), the pre-signing simulation's output (`power/sim_out.json`) and the
relabelled bases (`bases/relabel-a1/labels.json`), and reruns `power/sim.py`'s outcome model and test with the
structure fixed to the realised S2 plants (their spec files and counts) instead of a draw of the expected structure.
Everything else is sim.py's own code and constants: seed, R, B, grid, margin, latent correlations, the study's
bootstrap draws and the order statistic.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/draw/supply.py            # write SUPPLY.md
  uv run python research/next-paper/seeded-referee/draw/supply.py --check    # exit 1 if SUPPLY.md would differ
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

HERE = Path(__file__).resolve().parent
SR = HERE.parent
PLANTS = HERE / "plants.json"
SIM_PY = SR / "power" / "sim.py"
SIM_OUT = SR / "power" / "sim_out.json"
LABELS = SR / "bases" / "relabel-a1" / "labels.json"
OUT = HERE / "SUPPLY.md"
DATE = "2026-12-16"
ATOMS = ("O", "C", "D")

_spec = importlib.util.spec_from_file_location("sr_power_sim", SIM_PY)
sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def realised() -> dict:
    plants = json.loads(PLANTS.read_text())["plants"]
    s2 = [p for p in plants if "S2" in p["strata"]]
    s1 = [p for p in plants if "S1" in p["strata"]]
    specs = sorted({p["spec_file"] for p in s2})
    return {"n": len(s2), "s1_n": len(s1), "specs": specs,
            "spec_idx": np.array([specs.index(p["spec_file"]) for p in s2]),
            "per_atom": {a: sum(p["atom"] == a for p in s2) for a in ATOMS},
            "clusters": len({p["cluster"] for p in s2}),
            "per_spec": sorted((sum(p["spec_file"] == s for p in s2) for s in specs), reverse=True)}


def resample(spec: np.ndarray, grid: dict) -> list[dict]:
    """sim.simulate's outcome model and test on one fixed plant structure (spec file of each S2 plant). Per
    replicate: SeedSequence(SEED, spawn_key=(rep,)), then the four latent draws in sim.py's order (u_r, u_b per spec
    file, e_r, e_b per plant). With no realize() step before them the stream is not sim.py's own."""
    B, R = grid["B"], grid["R"]
    boot = sim.Boot(B)
    cells = [(p, rho, icc) for p in grid["p"] for rho in grid["rho"] for icc in grid["icc"]]
    lat = {(p, rho): sim.latent_rho(p, rho) for p in grid["p"] for rho in grid["rho"]}
    thr = {p: sim.nquantile(p) for p in grid["p"]}
    nspec, nrow = int(spec.max()) + 1, len(spec)
    passes = dict.fromkeys(cells, 0)
    counts = np.bincount(spec, minlength=nspec)
    for rep in range(R):
        rng = np.random.default_rng(np.random.SeedSequence(sim.SEED, spawn_key=(rep,)))
        ur, ub = rng.standard_normal(nspec), rng.standard_normal(nspec)
        er, eb = rng.standard_normal(nrow), rng.standard_normal(nrow)
        sc = []
        for p, rho, icc in cells:
            rl = lat[(p, rho)]
            ubr = rl * ur + math.sqrt(1 - rl * rl) * ub
            ebr = rl * er + math.sqrt(1 - rl * rl) * eb
            zr = math.sqrt(icc) * ur[spec] + math.sqrt(1 - icc) * er
            zb = math.sqrt(icc) * ubr[spec] + math.sqrt(1 - icc) * ebr
            d = (zr < thr[p]).astype(float) - (zb < thr[p]).astype(float)
            sc.append(np.bincount(spec, weights=d, minlength=nspec) / counts)
        lb = sim.lower_bound(np.array(sc), boot)
        for ci, c in enumerate(cells):
            if lb[ci] > sim.MARGIN + 1e-12:
                passes[c] += 1
    out = []
    for c in cells:
        pw = passes[c] / R
        out.append({"p": c[0], "rho": c[1], "icc": c[2], "passes": passes[c], "power": round(pw, 4),
                    "mcse": round(math.sqrt(pw * (1 - pw) / R), 4)})
    return out


def eligible_bases() -> dict:
    rows = json.loads(LABELS.read_text())["rows"]
    usable = sum(r["class"] == "usable" and r["copy_of"] is None for r in rows)
    binder = sum(r["label"] == "BINDER-ORDER" and r["copy_of"] is None for r in rows)
    copies = sum(r["class"] == "usable" and r["copy_of"] is not None for r in rows)
    n = usable + binder
    return {"usable": usable, "binder": binder, "copies": copies, "eligible": n,
            "faithful_n": 100 if n >= 50 else 2 * n}


def render() -> str:
    grid = sim.FULL
    real = realised()
    so = json.loads(SIM_OUT.read_text())
    exp = so["results"]["structure"]["S2 K2"]
    plan_cells = {(c["p"], c["rho"], c["icc"]): c for c in so["results"]["cells"]
                  if c["stratum"] == "S2" and c["cap"] == "K2"}
    res = resample(real["spec_idx"], grid)
    plan = sim.PLAN
    at = next(c for c in res if (c["p"], c["rho"], c["icc"]) == (plan["p"], plan["rho"], plan["icc"]))
    pre = plan_cells[(plan["p"], plan["rho"], plan["icc"])]
    eb = eligible_bases()
    within = exp["n_q05"] <= real["n"] <= exp["n_q95"]
    f = sim.fmt
    L = [f"# Seeded draw: supply check ({DATE})", "",
         "Written by `draw/supply.py`; do not edit. `uv run python research/next-paper/seeded-referee/draw/supply.py "
         "--check` reproduces it byte for byte. The draw is the committed `draw/plants.json` (assembled under "
         "Amendment 2); the expected values are the pre-signing simulation's (`power/sim_out.json`, cited by "
         "POWER_SIM_SHA).", "",
         "## Realised S2 supply under K2 (section 8)", "",
         "| | realised | expected (pre-signing, mean) | expected 5-95% |", "|---|---:|---:|---:|",
         f"| S2 plants, n | {real['n']} | {exp['n_mean']} | {exp['n_q05']}-{exp['n_q95']} |",
         f"| spec files (effective n, the analysis clusters) | {len(real['specs'])} | {exp['m_mean']} | "
         f"{exp['m_q05']}-{exp['m_q95']} |"]
    for a in ATOMS:
        L.append(f"| atom {a} | {real['per_atom'][a]} | {exp['per_atom_mean'][a]} | |")
    L += ["",
          f"Realised n {real['n']} against the expected {exp['n_mean']}: "
          + ("inside" if within else "outside") + f" the pre-signing 5-95% range ({exp['n_q05']}-{exp['n_q95']}), "
          + ("above" if real["n"] > exp["n_q95"] else "below" if real["n"] < exp["n_q05"] else "within") +
          f" it. The S2 plants fall in {len(real['specs'])} spec files and {real['clusters']} draw clusters; plants per "
          "spec file: " + ", ".join(str(x) for x in real["per_spec"]) + f". For reference, S1 (TRUE-only) has "
          f"{real['s1_n']} plants; S1 is not the selected stratum.", "",
          "## Supply step in force", "",
          "Step 3 of section 8 (the decision rule's fallback, taken at signing: S2 under K2, a smaller-n confirmatory "
          "test whose planning power is printed in the abstract, not in a footnote). The realised supply is not "
          f"short of the target ({real['n']} against the expected {exp['n_mean']}), so section 8's shortfall record "
          "is not triggered; this file records the realised n and the power beside the planning power all the same.",
          "",
          "## Planning power at the realised n (section 12, resampled on the actual draw)", "",
          f"`power/sim.py`'s model and test, unchanged (seed `{sim.SEED_TEXT}`, R = {grid['R']}, B = {grid['B']}, the "
          f"study's bootstrap draws, the {math.ceil(0.05 * grid['B'])}th smallest replicate, margin {sim.MARGIN}), "
          f"with only the structure changed: the {real['n']} realised S2 plants in their {len(real['specs'])} spec "
          "files, fixed in every replicate, in place of a draw of the expected structure. Per replicate the stream "
          "starts from the same SeedSequence as sim.py's, but without sim.py's structure draws before the outcome "
          "draws, so the two are not common random numbers. Section 12: this record never changes n or the test.", "",
          f"**Planning cell (p {plan['p']}, rho {plan['rho']}, ICC {plan['icc']}): power {f(at['power'])} (MC SE "
          f"{f(at['mcse'])}) at the realised n = {real['n']}, {len(real['specs'])} spec files; pre-signing "
          f"{f(pre['power'])} (MC SE {f(pre['mcse'])}) at the expected n {exp['n_mean']}, {exp['m_mean']} spec "
          "files.**", "",
          "| p | rho | ICC | power, realised draw | MC SE | power, pre-signing | MC SE |",
          "|---:|---:|---:|---:|---:|---:|---:|"]
    for c in res:
        q = plan_cells[(c["p"], c["rho"], c["icc"])]
        L.append(f"| {c['p']} | {c['rho']} | {c['icc']} | {f(c['power'])} | {f(c['mcse'])} | {f(q['power'])} | "
                 f"{f(q['mcse'])} |")
    L += ["", "## Faithful-item constraint (sections 8, 9)", "",
          f"Eligible bases (usable, plus BINDER-ORDER, `bases/relabel-a1/labels.json`, one row per base text; "
          f"{eb['copies']} usable copy row not counted): {eb['usable']} usable + {eb['binder']} BINDER-ORDER = "
          f"**{eb['eligible']}**, " + ("at least 50" if eb["eligible"] >= 50 else "fewer than 50") +
          f", so the faithful n is **{eb['faithful_n']}**. The four bases closed under Amendment 2 stay eligible: "
          "the amendment changes which plant sites are reached, not which bases are eligible.", "",
          "## Inputs (sha256)", ""]
    for p in (PLANTS, SIM_PY, SIM_OUT, LABELS):
        L.append(f"- `{p.relative_to(SR)}`: `{sha256(p)}`")
    return "\n".join(L) + "\n"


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
