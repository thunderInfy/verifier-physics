"""The step control of NotebookCfl.lean, looked at on the notebook's recorded runs (table in NOTEBOOK_RUNS_STATEMENT.md).

    uv run python research/milestone-burgers/notebook_control.py

TESTED: float64 runs of the vendored PyClaw solver, the 12 runs of notebook_runs.py. The steps and the cells are the
floats of the run, read as exact rationals; every excess below is computed exactly and no tolerance is used. With
lam_k = dt_k/dx and s_k the largest |cell| of the window at the start of step k, the conditions of `Control` are

    accepted   lam_k * s_k <= 1
    first      lam_k * s_(k-1) <= kappa   for k >= 1
    time       sum of lam_k * dx <= T

`replay` repeats PyClaw's own choice of each step (get_dt, get_dt_new in pyclaw/solver.py) in floats, to tell a step that
was lengthened to land on an output time from one that is only rounded. No file is written.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from notebook_runs import DATA, GRIDS, KAPPA, S, params  # noqa: E402


def replay(p, run):
    """PyClaw's own step choice in floats. Returns, for each step, (first attempt, t before the step); the time at the end;
    the steps that end on an output time; and the steps whose PyClaw speed is not the largest |cell|.

    The first attempt is `dt * cfl_desired / cfl` of the step before, with PyClaw's speed: the largest |mean of two
    neighbours|, ghost cells included. It is None at step 0, where the accepted step is a second attempt."""
    dx, t, cfl, out, other = float(run["dx"]), 0.0, None, [], []
    targets, last = [float(v) for v in np.linspace(0.0, float(p["t_end"]), p["outputs"] + 1)[1:]], []
    for k, ((dt, _), cells) in enumerate(zip(run["log"], run["cells"])):
        first = None if k == 0 else min(p["dt_max"], float(run["log"][k - 1][0]) * p["cfl_desired"] / cfl)
        out.append((first, t))
        u = np.array([float(v) for v in cells])
        speed = 0.5 * (np.append(u, u[-1]) + np.insert(u, 0, u[0]))
        if np.max(np.abs(speed)) != np.max(np.abs(u)):
            other.append(k)
        cfl = float(np.max(np.abs(float(dt) / dx * speed)))
        t += float(dt)
        if t >= targets[len(last)]:
            last.append(k)
    return out, t, last, other


def excesses(p, run):
    """The three excesses (largest left side minus right side, exact), and what makes up the second one."""
    dx, dts = run["dx"], [dt for dt, _ in run["log"]]
    s = [max(abs(v) for v in cells) for cells in run["cells"]]
    assert s == [v for _, v in run["log"]] and run["complete"]
    steps, t, last, other = replay(p, run)
    accepted = max(dt / dx * v for dt, v in zip(dts, s)) - Fraction(p["cfl_max"])
    first = [dts[k] / dx * s[k - 1] - KAPPA for k in range(1, len(dts))]
    # dt_k - (PyClaw's first attempt): 0 for a free step, negative for a cut one, positive for a lengthened one
    change = [dts[k] - Fraction(steps[k][0]) for k in range(1, len(dts))]
    rounding = [Fraction(steps[k][0]) / dx * s[k - 1] - KAPPA for k in range(1, len(dts))]
    longer = [k for k in range(1, len(dts)) if change[k - 1] > 0]
    top = 1 + max(range(len(first)), key=first.__getitem__)
    return {"steps": len(dts), "accepted": accepted, "first": first[top - 1], "first at": top,
            "from lengthening": max(change[top - 1], 0) / dx * s[top - 1], "rounding": max(rounding),
            "above kappa": sum(v > 0 for v in first), "longer": longer, "cut": sum(v < 0 for v in change),
            "changed off an output": [k for k in range(1, len(dts)) if change[k - 1] != 0 and k not in last],
            "lengthening / t": max((change[k - 1] / Fraction(steps[k][1]) for k in longer), default=Fraction(0)),
            "time": sum(dts) - Fraction(p["t_end"]), "end": t, "other speed": other}


def row(a, b, n, e):
    f = lambda v: "0" if v == 0 else f"{float(v):.2g}"  # noqa: E731
    return (f"| ({a}, {b}) | {n} | {e['steps']} | {f(e['accepted'])} | {f(e['first'])} | {f(e['from lengthening'])} | "
            f"{f(e['rounding'])} | {e['above kappa']} | {len(e['longer'])} | {f(e['lengthening / t'])} | {f(e['time'])} |")


def case(job):
    a, b, n = job
    p = params(a, b, n)
    e = excesses(p, S.logged_run(p, keep_cells=True))
    assert not e["changed off an output"] and not e["other speed"] and e["end"] == float(p["t_end"])
    return row(a, b, n, e)


def main():
    print("| data | N | steps | max λ_k·s_k − 1 | max λ_k·s_(k−1) − κ | of it, lengthening | same max over the first attempts | "
          "steps above κ | lengthened steps | largest lengthening / t | Σλ_k·Δx − T |")
    print("|" + "---|" * 11)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for line in pool.map(case, [(a, b, n) for a, b in DATA for n in GRIDS]):
            print(line)


if __name__ == "__main__":
    main()
