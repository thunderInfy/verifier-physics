"""Float evidence (not exact, not run in CI): PyClaw 5.15.0's classic solver, first order, Python kernel, Riemann
solver burgers_1D_py, run for real.

1. The stationary transonic Riemann problem uL = -1, uR = 1 on [-1, 1], extrapolation boundaries, efix True and
   False, t = 0.5. The entropy solution is the rarefaction u = x/t for |x| < t. With efix=False the jump at x = 0
   stays (an expansion shock: the Roe/Murman flux is f(-1) = f(1) = 1/2 on both sides).
2. What PyClaw's Courant-number check sees: periodic data alternating a, -a. Every interface has the Roe speed
   s = (uL + uR)/2 = 0, so the Courant number PyClaw measures is 0 whatever dt is, and dt_variable=True then takes
   dt = dt_max. The scheme is monotone only for dt/dx*max|u| <= 1.

Run with a Python that has clawpack 5.15.0 installed (not the project's environment):
    python research/milestone/clawpack-link/evidence.py > research/milestone/clawpack-link/evidence.txt
"""
import numpy as np
import clawpack
from clawpack import pyclaw, riemann


def riemann_run(efix, N=200, tfinal=0.5):
    solver = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)
    solver.order = 1
    solver.kernel_language = "Python"
    solver.bc_lower[0] = pyclaw.BC.extrap
    solver.bc_upper[0] = pyclaw.BC.extrap
    x = pyclaw.Dimension(-1.0, 1.0, N, name="x")
    domain = pyclaw.Domain([x])
    state = pyclaw.State(domain, 1)
    state.problem_data["efix"] = efix
    xc = state.grid.x.centers
    state.q[0, :] = np.where(xc <= 0, -1.0, 1.0)
    sol = pyclaw.Solution(state, domain)
    status = solver.evolve_to_time(sol, tfinal)
    return xc, sol.state.q[0, :].copy(), status


def checkerboard(efix, a=1.0, N=20, steps=3, dt_initial=0.3):
    solver = pyclaw.ClawSolver1D(riemann.burgers_1D_py.burgers_1D)
    solver.order = 1
    solver.kernel_language = "Python"
    solver.all_bcs = pyclaw.BC.periodic
    solver.dt_initial = dt_initial
    solver.dt = solver.dt_initial                      # what Controller.run does (pyclaw/controller.py:304)
    x = pyclaw.Dimension(0.0, 1.0, N, name="x")
    domain = pyclaw.Domain([x])
    state = pyclaw.State(domain, 1)
    state.problem_data["efix"] = efix
    state.q[0, :] = a * (-1.0) ** np.arange(N)
    sol = pyclaw.Solution(state, domain)
    dx = 1.0 / N
    rows = []
    for k in range(steps):
        solver.evolve_to_time(sol)                     # one step
        q = sol.state.q[0, :]
        rows.append((k + 1, solver.dt, solver.dt / dx, solver.cfl.get_cached_max(), q.min(), q.max()))
    return rows


print(f"clawpack {clawpack.__version__}; float64 runs: float evidence only\n")
print("1. Transonic Riemann problem uL = -1, uR = 1, N = 200 on [-1, 1], t = 0.5 (exact: u = x/t for |x| < t)")
xc, q_fix, st_fix = riemann_run(True)
_, q_nofix, st_nofix = riemann_run(False)
exact = np.clip(xc / 0.5, -1, 1)
print(f"   steps: efix=True {st_fix['numsteps']}, efix=False {st_nofix['numsteps']}; "
      f"max Courant number seen {st_fix['cflmax']:.3f} / {st_nofix['cflmax']:.3f}")
print("        x     exact  efix=True  efix=False")
for i in range(90, 110, 2):
    print(f"   {xc[i]:+.3f}  {exact[i]:+.4f}   {q_fix[i]:+.4f}    {q_nofix[i]:+.4f}")
print(f"   max |u - exact|: efix=True {np.abs(q_fix - exact).max():.4f}, efix=False {np.abs(q_nofix - exact).max():.4f}")
mid = len(xc) // 2
print(f"   jump across x = 0 (cells {mid - 1}, {mid}): efix=True {q_fix[mid] - q_fix[mid - 1]:.4f}, "
      f"efix=False {q_nofix[mid] - q_nofix[mid - 1]:.4f}")

print("\n2. Periodic data alternating a, -a (a = 1, N = 20, dx = 0.05), dt_variable=True (PyClaw's default), "
      "first step dt_initial = 0.3 (dt/dx*max|u| = 6). With efix=True one step maps a to a - (dt/dx)*a^2/2; "
      "monotone (and inside [-1, 1]) needs dt/dx*max|u| <= 1.")
for efix in (True, False):
    print(f"   efix={efix}")
    print("   step         dt     dt/dx  Courant number PyClaw measured      min u      max u")
    with np.errstate(all="ignore"):
        for k, dt, lam, cfl, lo, hi in checkerboard(efix):
            print(f"   {k:4d}  {dt:9.3g}  {lam:8.3g}  {cfl:30.3g}  {lo:9.3g}  {hi:9.3g}")
