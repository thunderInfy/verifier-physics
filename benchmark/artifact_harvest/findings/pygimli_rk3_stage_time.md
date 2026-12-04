EXPLORATORY — possible finding, checked 2026-12-04

# pyGIMLi `RungeKutta.step`, order 3: every stage is evaluated at the same time

Not a round-2 result and not part of any preregistered count. Nothing was reported to the pyGIMLi project.

## Verdict: CONFIRMED (order loss), with a narrow reachability

- Numerical: the order-3 option converges at order 3 on y' = -y and at order 1 on two time-dependent problems
  (y' = cos t, y' = -y + t). On y' = cos t its errors are identical, to every printed digit, to explicit Euler's.
  The order-4 and order-5 options pass the right stage times and keep order 4 on all three problems.
- Reachability: `RungeKutta` is importable from the installed package (`pygimli.solver.solver.RungeKutta`, and
  `pygimli.solver.RungeKutta` through `from .solver import *`), and `run()`/`start()`/`step()` are public. The
  order is chosen only through the instance attribute `order` (default 5); the constructor has no order argument.
  The class has no documentation (docstrings are "TODO DOCUMENT ME") and no caller anywhere in the repository at
  the commit. So the path is reachable, but not "as documented": there is no documentation of it either way. The
  brief's CONFIRMED asks for both; the second half holds only in this weaker sense, and the reader may prefer to
  file this as CONFIRMED-in-code, unused-in-repo.

## Source

Repository gimli-org/pyGIMLi, revision `70fbea8fa9422657524123203b232416d6af2627` (the revision of
`extracted/gimli-org__pyGIMLi__c1of1/adjudicated.json`), read with `git -C /tmp/harvest/clones/gimli-org__pyGIMLi
show <commit>:pygimli/solver/solver.py`. sha256 of that file: `74eada56517239d8ed3a5a2ed2091d404489bc366d2ecb2ab00811fd54477113`.

`pygimli/solver/solver.py` at that commit:

- 2709 `class RungeKutta(object):`, 2710 docstring `"""TODO DOCUMENT ME"""`; 2711-2725 the low-storage 5-stage
  coefficients `rk4a`, `rk4b`, `rk4c`.
- 2727-2737 `__init__(self, solver, verbose=False)`: `self.order = 5`, `self.time = 0`.
- 2739-2746 `run(u0, dt, tMax=1)`: `start(...)`, then `step()` `nSteps` times. 2748-2761 `start`: `nSteps =
  int(np.ceil(tMax/dt))`, `time = 0`, copies of u0.
- 2763 `step()`. Orders supported: 1 (2768-2772, explicit Euler), 3 (2774-2783), 4 (2785-2795, "classical 4 step
  Runge-Kutta rk4"), 5 (2797-2812, "low storage Version of rk4", stage time `self.time + self.rk4c[jRK] * self.dt`
  at 2800). Any other value of `order` does nothing but advance `time` (2814).
- The order-3 branch:

```
2774        elif self.order == 3:
2775            k1 = self.solver.explicitRHS(self.u, self.time)
2776            k1 = self.u + self.dt * k1
2777
2778            k2 = self.solver.explicitRHS(k1, self.time)
2779            k2 = (3*self.u + k1 + self.dt*k2)/4
2780
2781            k3 = self.solver.explicitRHS(k2, self.time)
2782
2783            self.u = (self.u + 2*k2 + 2*self.dt*k3)/3
```

The state updates are those of the three-stage, third-order SSP Runge-Kutta method (Shu-Osher form), whose stage
times are c = (0, 1, 1/2). All three RHS calls pass `self.time`, i.e. c = (0, 0, 0). The RHS signature is
`explicitRHS(u, t)`, so time-dependent right-hand sides are expressible.

Current upstream HEAD: not checked. The local clone is a shallow graft at the record commit (`git log` shows only
70fbea8f, "grafted"), and this session had no permission for a GitHub lookup.

## Docs and claims at the commit

- solver.py:2710, 2728, 2740, 2749, 2764: the class and every method have only "TODO DOCUMENT ME" / "TODO
  DOCUMENT_ME" docstrings. No order, no statement about time-dependent right-hand sides.
- Comments: 2769 "explicit Euler", 2786 "classical 4 step Runge-Kutta rk4", 2798 "low storage Version of rk4".
  The order-3 branch has no comment; "order 3" is only the value of the switch.
- `git grep -n -i -E 'runge|rk4|rk3|ssprk' <commit> -- ':!pygimli/solver/solver.py'`: no text matches (four binary
  files under doc/_static match by chance). The docs say nothing about this class.

## Callers at the commit

`git grep -n -E 'RungeKutta|explicitRHS' <commit>`: only solver.py itself (the class at 2709 and its own
`explicitRHS` calls). No module, example, test or doc instantiates `RungeKutta`, and no class in the repository
defines `explicitRHS`. So there is no in-repo caller to classify as time-dependent or not. Exposure:
`pygimli/solver/__init__.py:9` `from .solver import *` (solver.py has no `__all__`, so `RungeKutta` becomes
`pygimli.solver.RungeKutta`); `__init__.py:14` sets `__all__ = []` for the package.

## Convergence study

Script: `pygimli_rk3_stage_time.py` (sha256 `7f68e8014e6c9d067d7243c70bdbd366b4cd4b90a4f2fafe30c3d070972d1634`), raw
output: `pygimli_rk3_stage_time_output.txt` (stdout, verbatim). It was run twice: before and after a one-word
docstring edit ("commit" to "pyGIMLi revision"); both runs printed byte-identical stdout. It calls pyGIMLi's own `RungeKutta.run(u0, dt,
tMax=1)` after setting `rk.order`; the only thing we supply is the `solver` object, a `types.SimpleNamespace` with
`explicitRHS(u, t)`, the interface the exec spike's adapter used (it called `step()` directly with a tagging RHS;
here `run()` and `start()` are used as written). u0 is a float64 numpy array of length 1. No pyGIMLi file was
edited or patched. Error = |y_n - y(1)|; observed order = log2(e(dt)/e(dt/2)).

Stage times seen by `explicitRHS` in the first step (as fractions of dt): order 1: 0; order 3: 0, 0, 0; order 4: 0,
0.5, 0.5, 1; order 5: 0, 0.149659, 0.370401, 0.622256, 0.958282.

Problems: (a) y' = -y, y(0) = 1, y(1) = e^-1; (b1) y' = cos t, y(0) = 0, y(1) = sin 1; (b2) y' = -y + t, y(0) = 1,
y(1) = 2 e^-1 (exact solution t - 1 + 2 e^-t). dt = 1/10 ... 1/160.

Error at T = 1:

| problem | order | dt=1/10 | 1/20 | 1/40 | 1/80 | 1/160 |
|---|---|---|---|---|---|---|
| a | 1 | 1.920100e-02 | 9.393519e-03 | 4.647001e-03 | 2.311297e-03 | 1.152626e-03 |
| a | 3 | 1.660682e-05 | 1.994295e-06 | 2.443451e-07 | 3.023905e-08 | 3.761024e-09 |
| a | 4 | 3.332411e-07 | 1.997610e-08 | 1.222742e-09 | 7.562884e-11 | 4.702350e-12 |
| a | 5 | 1.299561e-07 | 7.890440e-09 | 4.860380e-10 | 3.015682e-11 | 1.877609e-12 |
| b1 | 1 | 2.228354e-02 | 1.131713e-02 | 5.702394e-03 | 2.862154e-03 | 1.433816e-03 |
| b1 | 3 | 2.228354e-02 | 1.131713e-02 | 5.702394e-03 | 2.862154e-03 | 1.433816e-03 |
| b1 | 4 | 2.922644e-08 | 1.826244e-09 | 1.141330e-10 | 7.133516e-12 | 4.466427e-13 |
| b1 | 5 | 3.685680e-10 | 2.170275e-11 | 1.314726e-12 | 8.093526e-14 | 3.330669e-15 |
| b2 | 1 | 3.840200e-02 | 1.878704e-02 | 9.294003e-03 | 4.622594e-03 | 2.305253e-03 |
| b2 | 3 | 3.213825e-02 | 1.593531e-02 | 7.934502e-03 | 3.958993e-03 | 1.977436e-03 |
| b2 | 4 | 6.664821e-07 | 3.995219e-08 | 2.445484e-09 | 1.512579e-10 | 9.404144e-12 |
| b2 | 5 | 2.599122e-07 | 1.578088e-08 | 9.720758e-10 | 6.031353e-11 | 3.755218e-12 |

Observed order (between consecutive dt):

| problem | order | 1/10→1/20 | 1/20→1/40 | 1/40→1/80 | 1/80→1/160 |
|---|---|---|---|---|---|
| a | 1 | 1.031 | 1.015 | 1.008 | 1.004 |
| a | 3 | 3.058 | 3.029 | 3.014 | 3.007 |
| a | 4 | 4.060 | 4.030 | 4.015 | 4.007 |
| a | 5 | 4.042 | 4.021 | 4.011 | 4.006 |
| b1 | 1 | 0.977 | 0.989 | 0.994 | 0.997 |
| b1 | 3 | 0.977 | 0.989 | 0.994 | 0.997 |
| b1 | 4 | 4.000 | 4.000 | 4.000 | 3.997 |
| b1 | 5 | 4.086 | 4.045 | 4.022 | 4.603 |
| b2 | 1 | 1.031 | 1.015 | 1.008 | 1.004 |
| b2 | 3 | 1.012 | 1.006 | 1.003 | 1.002 |
| b2 | 4 | 4.060 | 4.030 | 4.015 | 4.008 |
| b2 | 5 | 4.042 | 4.021 | 4.011 | 4.006 |

The last b1/order-5 value (4.603) is at an error of 3.3e-15, near float64 rounding at y ≈ 0.84; it is not a
convergence rate. The final time reached by `run()` is 1 to within 3e-15 in every run (printed in the raw output),
from repeated `time += dt` in floating point.

## Environment and commands

All under `/tmp/w0649` (scratch, not committed), cwd = the worktree root.

1. `bash /tmp/w0649/setup.sh` (network on), exit 0:
   - `git -C /tmp/harvest/clones/gimli-org__pyGIMLi archive --format=tar 70fbea8fa9422657524123203b232416d6af2627 | tar -x -C /tmp/w0649/src/gimli-org__pyGIMLi`
   - `uv venv --python 3.12 /tmp/w0649/venv-py` (CPython 3.12.3)
   - `VIRTUAL_ENV=/tmp/w0649/venv-py uv pip install pgcore scooby "numpy>=2.4.0" setuptools matplotlib scipy`
     (PyPI; the same install line as the exec spike's mkvenv.sh). Resolved: pgcore 1.6.0, numpy 2.5.5, scipy 1.18.1,
     matplotlib 3.11.2, scooby 0.12.1, setuptools 84.2.1 (plus their dependencies). `pygimli` itself is not
     installed; it is imported from the archived tree via the path argument.
2. `bash /tmp/w0649/run.sh`, exit 0. It runs, under bubblewrap without network (same flags as exec_spike RUN.md):

```
bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
  --ro-bind /tmp/w0649 /tmp/w0649 --bind /tmp/w0649-out /tmp/w0649-out --chdir /tmp/w0649-out \
  --setenv HOME /tmp/w0649-out --setenv MPLCONFIGDIR /tmp/w0649-out/.mpl \
  /tmp/w0649/venv-py/bin/python -I <worktree>/benchmark/artifact_harvest/findings/pygimli_rk3_stage_time.py \
  /tmp/w0649/src/gimli-org__pyGIMLi
```

   stderr held one line from pyGIMLi's import: `pygimli/utils/cache.py:427: SyntaxWarning: invalid escape sequence
   '\*'`. stdout was copied verbatim to `pygimli_rk3_stage_time_output.txt`.

## What we did NOT check

- Whether the code differs at upstream's current default branch (no history in the clone; no network lookup).
- Whether any code outside this repository (user scripts, other packages) uses `RungeKutta` with `order = 3`.
- List-valued `u` (the `isinstance(self.resU, list)` path of order 5) and vector or PDE right-hand sides; only
  scalar ODEs held in a length-1 array.
- The intent of the authors: the branch could have been written for autonomous right-hand sides only. Nothing in
  the repository says so either way.
- pgcore was taken from the 1.6.0 wheel, not built from this commit; the stepper is pure Python and does not call
  pgcore, but the import of `pygimli` does load it.
