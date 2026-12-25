"""Added AFTER seeing run_fv.log; not part of the decision rule. Does the outcome depend on the frame?

The middle state is Galilean invariant, the run is not. Same runs as run_fv.py with a common velocity c added to both
states, 21 values in [-2.5, 2.5]. (A large |c| tests nothing: every face is then supersonic and the middle state is
not used.) Prints the smallest q at step 1 and later over all frames.
Usage: uv run python run_fv_frames.py [part]   part 0..1 splits the data sets in two halves.
"""
import sys
import numpy as np
import run_fv as R

R.exact_speeds = lambda r, u, p: (u[:-1], u[1:])        # not needed here and slow
shifts = [round(c, 2) for c in np.linspace(-2.5, 2.5, 21)]
sets = [(n, W) for n, W in R.data().items() if n[0] != "B"]      # B is A in another frame
if len(sys.argv) > 1:
    sets = sets[int(sys.argv[1])::2]
for name, W in sets:
    for solver in ("HLL", "HLLC"):
        for est in R.EST:
            out = []
            for cfl in (1., .9, .5):
                res = [(c, R.run(solver, est, (W[0], W[1] + c, W[2], W[3], W[4] + c, W[5]), cfl)) for c in shifts]
                a, ca = min((r[0], c) for c, r in res)
                b, cb = min((r[1], c) for c, r in res)
                neg = sum(r[5] > 0 for _, r in res)
                f = lambda q, c: "ok" if q >= 1 - 1e-10 else f"{q:.6f} (c={c})"
                out.append(f"CFL {cfl}: step 1 {f(a, ca)}, later {f(b, cb)}" + (f", NEG in {neg} frames" if neg else ""))
            print(f"{name[0]} {solver:4} {est:9} " + " | ".join(out), flush=True)
