# Round 7 scoping: a compiled route for the moose and anuga claims (read-only)

Status: scoping note, 2026-12-08. Nothing here changes a record, a rule or a count. We installed, built and probed
nothing. Every statement carries one label:

- **[tested]**: a command we ran and whose output we read (the commands are in the appendix);
- **[source]**: a file:line we read, in the upstream tree at the record commit (paths under the upstream root);
- **[conjecture]**: an estimate or expectation we did not check, with its basis.

Upstream trees read: anuga_core at the `record_commit` of the four anuga `attempt.json` files (the merge whose subject
is "Merge pull request #303 from GeoscienceAustralia/sync/main-4.2.0", 2026-11-15), and moose at the `record_commit`
of the seven moose `attempt.json` files (the merge of the `packages_nov26` branch, PR #34452, 2026-12-01). Both were
shallow-fetched by that commit id into a scratch folder, which we deleted afterwards [tested].

## 0. The 13 claims

Removed by the compiled pre-check in round 6 (`benchmark/claims_r6/REACH_BASELINE.md`, "the 13 round 5
adapter-stage reclassifications"). Function, scheme and order come from the round 5 claims resolved with
`run_r5.load_repos()` and `resolve.resolve_repo()`; the claim number is the index `i` of `report_r5.claim_key(repo, i)`
[tested].

| claim | round 5 key (function) | scheme | order | step site in the resolution |
|---|---|---|---|---|
| anuga_core#3 | evolve_one_rk2_step | Heun's predictor–corrector | 2 | quantity_openmp.c:634 (C) |
| anuga_core#11 | evolve_one_rk2_step | RK | 2 | same key as #3 |
| anuga_core#4 | evolve_one_rk3_step | SSP-RK3 | 3 | quantity_openmp_ext.pyx:84 (Cython) |
| anuga_core#12 | evolve_one_rk3_step | RK | 3 | same key as #4 |
| anuga_core#7 | DE1 | Heun's predictor–corrector | 2 | gpu/core_kernels.c:2400 (C) |
| anuga_core#9 | DE2 | SSP-RK3 | 3 | sw_domain_openmp_ext.pyx:1637 (Cython) |
| moose#1 | ExplicitEuler | explicit Euler | 1 | ExplicitEuler.C:44 (C++) |
| moose#2 | ActuallyExplicitEuler | forward/explicit Euler | 1 | ActuallyExplicitEuler.C:64 |
| moose#5 | ExplicitMidpoint | explicit midpoint | 2 | ExplicitRK2.C:68 |
| moose#6 | Heun | Heun's (or "improved Euler") | 2 | ExplicitRK2.C:68 |
| moose#7 | Ralston | Ralston's | 2 | ExplicitRK2.C:68 |
| moose#20 | ExplicitTVDRK2 | None | None | ExplicitTVDRK2.C:72 |
| moose#21 | ExplicitTVDRK2 | ExplicitTVDRK2 | None | ExplicitTVDRK2.C:72 |

(anuga_core = GeoscienceAustralia/anuga_core, moose = idaholab/moose.) moose#11-#13 (ExplicitSSPRungeKutta) are not
among the 13: they are NOT REACHED (resolution) because no order is named; if that is ever resolved they fall under
the moose route of section 3.3.

## 1. Where the stepping arithmetic lives

### 1.1 anuga `evolve_one_rk2_step` / `evolve_one_rk3_step` (claims #3, #11, #4, #12)

The scheme is in Python; the arithmetic on the state is in C.

- **Python (the scheme).** `Generic_Domain.evolve_one_rk2_step`, `abstract_2d_finite_volumes/generic_domain.py:2179`:
  backup (2188), RHS `compute_fluxes` (2201), fixed step via `update_timestep` (2207), Euler stage
  `update_conserved_quantities` (2210), stage time `t + dt` (2216), second RHS (2236) and Euler stage (2242), then the
  combination `saxpy_conserved_quantities(0.5, 0.5)` (2250) [source]. `evolve_one_rk3_step` (2258): stages at 2292,
  2323, 2359; combinations `saxpy_conserved_quantities(0.25, 0.75)` (2331) and `(2.0, 1.0, 3.0)` (2372); stage times
  `t + dt` (2298), `t + dt/2` (2337) [source]. So the stage order, the weights and the stage times are Python
  literals in the shipped code.
- **Python glue.** `saxpy_conserved_quantities` (generic_domain.py:2408-2415) calls `Q.saxpy_centroid_values(a, b)`
  per quantity and, when `c` is given, divides in numpy: `Q.centroid_values[:] = Q.centroid_values / c` (2415)
  [source]. `update_conserved_quantities` (2685-2698) calls `Q.update(timestep)` [source]. `Quantity.update`,
  `backup_centroid_values`, `saxpy_centroid_values` (quantity.py:2456-2468, 2544-2552) call the Cython module
  `quantity_openmp_ext` in every mode [source].
- **Compiled (the state updates).** `quantity_openmp_ext.pyx` takes `np.ndarray[double, ndim=1, mode="c"]` buffers
  (lines 70, 91, 107) and calls C: `_update` (pyx:84 -> quantity_openmp.c:613; the stage is
  `centroid_values[k] += timestep * explicit_update[k]`, c:634, followed by a semi-implicit division that is exactly
  `/ 1.0` when no semi-implicit forcing is set, c:631-641), `_backup_centroid_values` (pyx:103 -> c:581, a copy) and
  `_saxpy_centroid_values` (pyx:119 -> c:596; `a*Q + b*Q_backup`, c:606) [source].
- **RHS.** `Generic_Domain.compute_fluxes` is abstract (generic_domain.py:2527-2529 raises "must be overridden by
  Domain subclass") [source]. anuga itself ships a subclass that overrides it, `Advection_Domain(Generic_Domain)`
  (advection/advection.py:29, `compute_fluxes` at 128) [source]. Forcing functions appended to `domain.forcing_terms`
  are called by `compute_forcing_terms` (generic_domain.py:2673-2683) [source]. A fixed dt is available through
  `set_fixed_flux_timestep` (2551) and is used as is by `update_timestep` (2577-2579) unless it would cross the
  yield or final time (2627) [source].

**Is the combination in Python with compiled parts only supplying the RHS?** No. The weights and stage sequence are
Python, but the compiled parts are not only the RHS: every operation on the state (the Euler stage update, the copy,
the saxpy) is C on `double*` [source, above]. Our Python probe values (LinearForm in an object array) cannot enter
those typed buffers; we expect Cython's buffer check to raise a dtype mismatch before any arithmetic [conjecture:
standard Cython typed-buffer behaviour; not run]. So the existing Python probe route does **not** reach these claims
as is. It is still the cheapest of the 13, because the compiled part is three generic vector primitives with no
scheme knowledge in them (section 3.1).

### 1.2 anuga DE1 / DE2 (claims #7, #9)

- `set_flow_algorithm('DE1')` -> `_set_DE1_defaults` -> timestepping method 'rk2' -> the shallow-water override
  `Domain.evolve_one_rk2_step` (shallow_water/shallow_water_domain.py:6748); DE2 -> 'rk3' ->
  `Domain.evolve_one_rk3_step` (7902) [source; call paths from the round 5 resolutions]. Same Python structure as
  1.1: backup (6776 / 7923), stages (6799, 6833 / 7948, 7981, 8019), weights `saxpy_conserved_quantities(0.5, 0.5)`
  (6841), `(0.25, 0.75)` (7993), `(2.0, 1.0, 3.0)` (8030) [source].
- Default mode is 'legacy' (mode 1, OpenMP CPU) unless `ANUGA_DEFAULT_COMPUTE_MODE=unified` is set
  (shallow_water_domain.py:690-698) [source]. Mode 2 dispatches to a whole-step C loop instead (6758-6764,
  7916-7917) [source]; the claims as resolved are on the mode 1 path.
- In mode 1 the state updates are shallow-water specific C, not the generic primitives:
  `update_conserved_quantities` calls `sw_domain_openmp_ext.update_conserved_quantities` (6216-6229) ->
  `_openmp_update_conserved_quantities` (sw_domain_openmp.c:402-408) -> `core_update_conserved_quantities`
  (gpu/core_kernels.c:2400). Its stage update is `stage_c + timestep * stage_eu[k]` (2438) followed by
  `if (stage_c != 0.0 && num * stage_c > 0.0) stage_new = stage_new * stage_c / num` (2452-2453), which runs even
  when the semi-implicit term is zero (then `num == stage_c`, so the line computes `x * c / c`) [source]. The saxpy is
  `core_saxpy_conserved_quantities` (core_kernels.c:2714; `a*Q + b*Q_backup` at 2743, the division by `c` at 2763)
  [source].
- **RHS.** `Domain.compute_fluxes` is the shallow-water flux in compiled code (shallow_water_domain.py:5584,
  5612-5621) [source]. Forcing terms are still called from Python in mode 1 (`compute_forcing_terms`, 5816-5845:
  `for f in self.forcing_terms: f(self)`) [source].

**Python combination with compiled RHS only?** No, for two reasons: the state updates are compiled (as in 1.1), and
the update kernel is not a plain linear primitive (the `x * c / c` line is a product of two state values divided by a
third; on exact linear forms it would be a nonlinear op) [source; the consequence for LinearForm is our reading of
physverify/stepmap/forms.py's rules].

### 1.3 moose ExplicitMidpoint, Heun, Ralston (claims #5, #6, #7)

All C++, inside a finite-element nonlinear solve.

- One step is `ExplicitRK2::solve()` (framework/src/timeintegrators/ExplicitRK2.C:68-118): stage time
  `time_old + a() * _dt` (72), a nonlinear system solve (87), `advanceState()` (97), a second solve (106) [source].
- The weights enter the residual, not a state combination: `postResidual` (121-170) assembles
  `residual.add(1., *_Re_time); residual.add(a(), *_residual_old)` at stage 2 (146-147) and
  `add(1., *_Re_time); add(b1(), *_residual_old); add(b2(), *_Re_non_time)` at stage 3 (163-165). The time
  derivative is `u_dot = (u - u_old)/dt` or `(u - u_older)/dt` (ExplicitRK2.h:95-105) [source]. The PETSc solve with
  the mass matrix turns that residual into the new state.
- The weights are C++ literals in virtual functions: ExplicitMidpoint `a=.5, b1=0., b2=1.` (ExplicitMidpoint.h:35-37),
  Heun `a=1., b1=.5, b2=.5` (Heun.h:34-36), Ralston `a=2./3., b1=.25, b2=.75` (Ralston.h:34-36) [source].
- The state is `NumericVector<Number>` (ExplicitRK2.h:82; ExplicitRK2.C:53) [source]. The helper template
  `computeTimeDerivativeHelper<T, T2, T3>` (ExplicitRK2.h:76-77) is instantiated with `ADReal` for the AD residual
  path (ExplicitRK2.C:59-65), but the stage combination and solve are on `NumericVector<Number>` [source].
- The RHS is the user's kernels marked `implicit = false` (ExplicitRK2.h:48-52 comment) [source]. moose ships a
  scalar-ODE test input whose `TimeIntegrator` block lists ExplicitEuler, ExplicitMidpoint, Heun and Ralston as
  options, with the RHS given as a `ParsedODEKernel` expression (test/tests/time_integrators/scalar/scalar.i) [source].

### 1.4 moose ExplicitTVDRK2 (claims #20, #21)

`ExplicitTVDRK2::solve()` (ExplicitTVDRK2.C:72-122), stage time `time_old + _dt` (76), two solves (91, 110);
`postResidual` (125-170): stage 2 `add(1.0, Re_time); add(1.0, residual_old)` (150-151), stage 3
`add(1.0, Re_time); add(0.5, Re_non_time)` (167-168); time derivative at stage 3
`u_dot = (2u - u_old - u_older) * 0.5/dt` (ExplicitTVDRK2.h:81-93) [source]. C++, same structure as 1.3.

### 1.5 moose ExplicitEuler, ActuallyExplicitEuler (claims #1, #2)

- ExplicitEuler: `u_dot = (u - u_old)/dt` (ExplicitEuler.C:36-47, ExplicitEuler.h:43-46), residual
  `Re_time + Re_non_time` (ExplicitEuler.C:57-63), then the nonlinear solve; it is explicit only when the non-time
  kernels are `implicit = false` [source]. So whether "ExplicitEuler" is explicit depends on the input file, not only
  on the class.
- ActuallyExplicitEuler: `solve()` (ActuallyExplicitEuler.C:64-114) evaluates the residual at the old time (73-79),
  negates it (82), builds the mass matrix (87-95), `performExplicitSolve` (98; ExplicitTimeIntegrator.C:197-245:
  consistent PETSc linear solve, or lumped `reciprocal` and `pointwise_mult`), then
  `solution = solution_old + solution_update` (101-102) [source].

No Python or Julia entry exists for any of the moose claims (round 5 resolutions, `notes`) [source: records].

## 2. What a build or a prebuilt install would need

### 2.1 The VM now [tested]

- 4 CPUs, 15 GiB RAM (+7 GiB swap), x86_64, Ubuntu 24.04.5 LTS, glibc 2.39, system Python 3.12.3.
- `/` 145G, 101G used, **45G free**.
- Present: gcc, g++ and gfortran 13.3.0, cmake 3.28.3, make, docker (client; daemon access needs an approval we did
  not ask for, so untested). Absent: mpicc/mpicxx, clang, ninja, meson, conda/mamba/micromamba, podman, apptainer.
  No Python headers (`/usr/include/python3.12/Python.h` absent), no MPI or PETSc under `/usr` (checked with
  `os.path.exists`).
- Note: an older team note said the VM had no C++ compiler; g++ 13.3.0 is there now.

### 2.2 anuga

- **Prebuilt (recommended).** PyPI `anuga` 4.2.0 (2026-11-13), requires Python >=3.10,<3.16, has
  `anuga-4.2.0-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` (9 613 497 bytes, sha256
  `043ad166b1ca8218f3696f079e5fcfcf89e21eaca5f48a1ae16cff4b72169df3`) [tested]. We downloaded it (not installed) and
  compared it with the record tree: **all 539 `.py` files in the wheel are byte-identical to the record commit**; the
  wheel holds 21 compiled `.so` files (including `quantity_openmp_ext` and `sw_domain_openmp_ext`) and no `.c`/`.pyx`
  [tested]. The 4.2.0 sdist (`anuga-4.2.0.tar.gz`, sha256
  `1ac32027dfddb6f38f08186050c360fd6c61a923342c4758dbdfc00d34405453`): **all 1144 `.py/.pyx/.pxd/.c/.h/meson.build`
  files are byte-identical to the record commit** [tested]. So the record commit is the 4.2.0 source; that the wheel's
  `.so` files were built from exactly that source is [conjecture] (same release; not rebuilt to compare).
- Dependencies (`requires_dist`): numpy>=2, dill, matplotlib, netCDF4, scipy, meshpy, pymetis, pyproj, xarray. Each
  has a binary wheel usable here: numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2 (cp312 manylinux), netCDF4 1.7.5.1.post1
  (cp311-abi3 manylinux_2_28), meshpy 2026.1.1, pymetis 2025.2.2, pyproj 3.8.0 (cp312 manylinux), dill 0.4.1 and
  xarray 2026.12.0 (pure) [tested: PyPI JSON]. glibc 2.39 covers manylinux_2_28 [tested].
- Install cost: a fresh `uv venv` + the wheels, ~0.3-0.6 GB, a few minutes [conjecture: wheel sizes plus usual
  unpack ratio]. It must be a separate environment, not this repository's.
- **From source** needs meson-python, Cython, a C and **C++** compiler (`project('anuga', 'c', 'cpp', 'cython')`,
  meson.build:9) and Python headers [source]; the headers are missing, so a source build is blocked without an apt
  install [tested: headers absent]. No reason to build: the wheel matches.

### 2.3 moose

- **Prebuilt conda.** The INL channel (`conda.software.inl.gov/public`, linux-64) has a `moose` package with built
  executables: latest `moose-2026.11.27-mpich.conda` (410 389 158 bytes, sha256
  `6f6c6307303d1126a671482b97631b7870308eab8c4a071872020c5fd91deee5`, published 2026-12-01; earlier
  `moose-2026.11.13-mpich.conda`) [tested: repodata.json]. Its recipe builds `moose_test-opt` and `combined-opt`
  (symlinked as `moose`, `moose-opt`) (conda/moose/build.sh) [source]. It pins 334 run dependencies, among them
  python 3.14, mpich, `moose-libmesh 2026.10.21_69c4f84` (345.7 MB), `moose-petsc 3.26.0` (40.1 MB),
  `moose-libmesh-vtk` (48.4 MB); the INL-hosted part alone is 845 MB compressed [tested]. A conda client is not on the
  VM (micromamba would be one static binary) [tested: absent].
- Disk for that environment: 5-10 GB unpacked; wall time 15-45 min, mostly download and unpack [conjecture: 845 MB
  INL + an estimated 1-2 GB of conda-forge packages (compilers, LLVM, Arrow, GTK are in the pins), 3-4x unpack].
- **Which moose source is in the package** is not recorded in the repodata. The record commit's integrator files last
  changed on 2026-10-22 ("Address review of the multistage time integrator Jacobian weighting"; earlier 2026-10-20,
  2026-10-18, 2026-09-15); framework changes after 2026-11-26 up to the record commit touch only
  `framework/src/constraints` and `meshgenerators` [tested: `git log` over a blob-less history fetch]. So a package
  built from a commit of 2026-11-26 or later would run the same integrator code [conjecture: that the version date is
  the source commit date; checkable after download by diffing the installed `include/moose` headers against the
  record tree].
- **Docker Hub** `idaholab/moose`: the newest tag is `2026.08.12-167ee97` (1.92 GB, amd64) [tested: Hub API]. That
  predates the 2026-09-15 and 2026-10 integrator changes above, so it would test a different version of three of the
  files involved. Not recommended.
- **From source** at the record commit: libMesh, PETSc, MPI, a C++17 compiler. With the INL `moose-dev` environment
  (prebuilt libMesh/PETSc/MPI and conda compilers) the remaining build is the framework (1941 `.C` files) and the test
  app (511 `.C` files) [tested: `git ls-tree` counts]: 2-4 h wall at `make -j4`, 5-15 GB [conjecture: ~10-20 s per
  translation unit per core for MOOSE's template-heavy sources; 15 GiB RAM allows 4 jobs]. Building libMesh and
  PETSc ourselves adds several hours and needs MPI [conjecture]. This is the only way to run exactly the record
  commit.

## 3. Can our probe types reach it?

Our probes inject exact types (Julia LinearForm/ExactNum; Python `physverify.stepmap` LinearForm in a ProbeArray). The
Python probe stops when the state is a plain number ("is a number or other non-form", physverify/stepmap/probe.py:52-57)
[source]. The adapter contract forbids redefining package internals and arithmetic in the wrapper
(benchmark/adapters_r5/CONTRACT.md step 2, "contains no other arithmetic"; step 1 keeps y's element type) [source].

Grades under our rules if only doubles come back: a coefficient whose roundings the trace cannot count is FLOATING with
no countable bound (n = None), `table_kind` COMPUTED-WITHIN-BOUND, never VERIFIED, and its radius falls back to
`rk_round2`'s ulp/2 "and the result says so" (physverify/stepmap/recognise.py:40-56) [source]. `rk_round2` itself
says ulp/2 is not a bound for an entry computed by several rounded operations (physverify/rk_round2.py, "THE COMPUTED
BOUND") [source]. So a black-box double probe gives **COMPUTED-WITHIN-BOUND at most, with a radius we cannot justify**;
honestly it needs its own evidence grade and a preregistration entry, as PREREG_R7.md item 4 already says for any
coefficient-level adapter [source]. None of the routes below exists today: each is a new probe kind.

### 3.1 anuga generic RK2/RK3 (#3, #11, #4, #12)

- (a) Python-level combination with our types: **not as shipped**. The weights and stages run in Python, but the state
  must pass through the three Cython primitives on `double` buffers (1.1) [source].
- (b) **Shadow trace at the Python/C boundary** (best available). Subclass `Generic_Domain` the way
  `Advection_Domain` does, with `compute_fluxes` writing `explicit_update = f(t, centroid_values)` (a calling-convention
  adapter, the designed extension point), fix dt with `set_fixed_flux_timestep`, and run the shipped
  `evolve_one_rk2_step` / `evolve_one_rk3_step` on doubles, so the shipped C does the arithmetic. Wrap, without
  replacing, the three methods `Quantity.update`, `backup_centroid_values` and `saxpy_centroid_values` to record their
  call order and arguments (dt, a, b) and the numpy `/ c` at generic_domain.py:2415. Replay the trace on LinearForms
  with a transcription of the three C loops (quantity_openmp.c:581-641; with no semi-implicit forcing the
  `x == 0.0` branch and the `/ 1.0` do not change the value), giving exact A, b and c. Then require that the
  transcription evaluated in IEEE doubles reproduces the shipped C outputs **bit for bit** on the same inputs (dyadic
  y, h and k values; for RK3 the `/ 3.0` rounds, so compare against the double transcription, not the exact one). The
  table is then the shipped Python's, the arithmetic ran in the shipped C, and the only thing of ours is a 3-line
  transcription that was checked against the C on the probed inputs. It violates CONTRACT.md step 1 (y is
  converted to double) and needs a new grade; it never redefines a package method [conjecture on cost and on the
  argument; nothing run].
- (b') Replacing the three primitives by Python versions so LinearForms flow through: the existing probe would then
  run unchanged on the shipped Python orchestration. Cheapest, but it **redefines package internals** (contract
  step 2) and the C never runs. Listed for completeness; we do not recommend it over (b).
- (c) Black-box on doubles through the same `compute_fluxes` subclass, coefficients recovered from designed inputs:
  COMPUTED-WITHIN-BOUND at most (above). Dominated by (b), which costs little more.
- Re-implementing the scheme: excluded.

### 3.2 anuga DE1/DE2 (#7, #9)

- (a): no (1.2).
- (b): the shadow replay fails: the shallow-water update kernel's `x * c / c` (core_kernels.c:2453) is a product of
  state values; a faithful transcription on LinearForms is nonlinear, and dropping the line is not faithful [source +
  our reading of forms.py].
- (c): possible through public hooks only if we can get a state with zero flux: a flat bed, zero momentum and a
  spatially uniform stage on a small mesh, with the RHS supplied as a `forcing_terms` function (called from Python in
  mode 1, 5844-5845) that writes `stage.explicit_update = f(t, stage)`. Whether `compute_fluxes` returns exactly zero
  on such a state, and whether DE1's defaults add other forcing (friction is zero at zero momentum), is
  [conjecture]; it must be tested before anything is preregistered. Grade: COMPUTED-WITHIN-BOUND at most, with the
  extra `x * c / c` rounding in every stage.
- Overriding `Domain.compute_fluxes` itself would redefine the shallow-water physics, i.e. package internals, so DE1
  and DE2 look like candidates for "OUT OF DOMAIN: no injectable right-hand side" (PREREG_R7 item 2). But the
  `forcing_terms` hook is a public way to add a right-hand side; a writer pair asked about DE1/DE2 should be shown it,
  and if (c) works the classification would be wrong [conjecture].

### 3.3 moose (#1, #2, #5, #6, #7, #20, #21)

- (a): no. No Python entry; the combination is a residual assembly plus a PETSc solve (1.3-1.5) [source].
- (b): no practical form. The state vectors are `NumericVector<Number>` and PETSc `Vec`s, whose scalar type is fixed
  when libMesh and PETSc are configured (double or complex); `ADReal` reaches only the AD time-derivative helper, not
  the stage combination [source for the types in the moose files; conjecture for the libMesh/PETSc configure-time
  fact]. Rebuilding the whole stack in another floating type would still give floats. Reading `a()`, `b1()`, `b2()`
  from the headers is reading literals, not running the step.
- (c): **feasible without writing C++.** Run `moose_test-opt` (or `combined-opt`) on a scalar ODE input like the
  shipped `scalar.i`: `ODETimeDerivative` + `ParsedODEKernel` with `implicit = false`, `solve_type = NEWTON` (not
  PJFNK, whose finite-difference Jacobian adds a non-rounding error), fixed `dt`, one step, output at full precision.
  Linear and time-forced right-hand sides recover the tableau of a two-stage method from three numbers
  (sum b, sum b c, sum b c^2 determine c2 = a, b2 and b1); for example sum b c^2 is 1/2 (Heun), 1/3 (Ralston), 1/4
  (midpoint), so the members are distinguishable [arithmetic; the moose run is conjecture]. Open points, all
  [conjecture]: whether `ParsedODEKernel` exposes `t`; whether the explicit integrators accept a scalar variable with
  `implicit = false` (`scalar.i` only lists them in comments); whether CSV output can carry 17 significant digits
  (otherwise use a binary or JSON output). Grade: COMPUTED-WITHIN-BOUND at most, rounding through PETSc uncountable.
- ExplicitEuler (#1) is explicit only with `implicit = false` kernels (1.5): the input file makes it explicit, so a
  probe result would hold for that configuration only.

## 4. Table

Costs are hours of our work (writing adapters, a probe kind, a preregistration entry and tests), not machine time,
and are all [conjecture]: they assume no surprises in the open points of section 3. "Shared" means it reuses a
harness built for an earlier row.

| key | claims | where the arithmetic is | route | prerequisites | cost (h) | confidence |
|---|---|---|---|---|---|---|
| anuga evolve_one_rk2_step | #3, #11 | weights, stages, stage times in Python (generic_domain.py:2179-2250); state updates in C `_update`, `_saxpy_centroid_values`, `_backup_centroid_values` (quantity_openmp.c:581-641) via Cython typed double buffers | (b) shadow trace, C runs on doubles, exact table from the Python-recorded trace, bitwise check of the transcription | anuga 4.2.0 cp312 wheel + 8 dependency wheels in a separate venv (~0.5 GB); new probe kind + grade + prereg entry | 8-12 for both anuga generic keys | medium-high that it works; the grade is new |
| anuga evolve_one_rk3_step | #4, #12 | same; weights 0.25/0.75 and (2, 1)/3 in Python (2331, 2372), `/ 3` in numpy (2415) | (b) as above | as above | shared with rk2: +1-2 | medium-high |
| anuga DE1 | #7 | weights in Python (shallow_water_domain.py:6841); state update `core_update_conserved_quantities` (core_kernels.c:2400-2457, with an `x*c/c` line); RHS = compiled SW flux | (c) black-box via `forcing_terms` on a zero-flux state; else (d) | same wheel; a zero-flux state must be shown to exist first | 6-10 alone, 3-5 after the moose (c) harness | low-medium |
| anuga DE2 | #9 | same, weights at 7993, 8030 | (c) as DE1; else (d) | as DE1 | shared with DE1: +1 | low-medium |
| moose ExplicitEuler | #1 | C++ residual `Re_time + Re_non_time` + nonlinear solve (ExplicitEuler.C:36-63) | (c) scalar ODE input, `implicit = false`, NEWTON | conda client + `moose` 2026.11.27 package (5-10 GB), header diff against the record tree; or a source build (2-4 h wall) | 10-16 for the first moose key (env, runner, output parsing, coefficient recovery, prereg) | medium |
| moose ActuallyExplicitEuler | #2 | C++ `solve()` + mass-matrix solve (ActuallyExplicitEuler.C:64-114, ExplicitTimeIntegrator.C:197-245) | (c) | as above | +1 | medium |
| moose ExplicitMidpoint | #5 | C++ `ExplicitRK2::solve` / `postResidual` (ExplicitRK2.C:68-170); a=.5, b1=0, b2=1 (ExplicitMidpoint.h:35-37) | (c) | as above | +1 | medium |
| moose Heun | #6 | same; a=1, b=.5/.5 (Heun.h:34-36) | (c) | as above | +0.5 | medium |
| moose Ralston | #7 | same; a=2./3., b=.25/.75 (Ralston.h:34-36) | (c) | as above | +0.5 | medium |
| moose ExplicitTVDRK2 | #20, #21 | C++ `ExplicitTVDRK2::solve` / `postResidual` (ExplicitTVDRK2.C:72-170, .h:81-93) | (c); #20 has no scheme or order, so even a run only reports what the code does | as above | +1 | medium (#21), low (#20: nothing stated to check) |

No row is (a). Routes (b) and (c) both need a new evidence grade and a preregistration entry before any result is
counted as reached.

## 5. Recommended order (claims reached per hour of our work)

Rates use the midpoint of each cost range, then the same weighted by our confidence (high 0.8, medium 0.6, low-medium
0.4); all [conjecture].

| order | block | claims | hours | claims/h | weighted |
|---|---|---|---|---|---|
| 1 | anuga generic RK2+RK3 by (b) | 4 | ~12 | 0.33 | 0.27 |
| 2 | moose, all 6 keys by (c) | 7 | ~17 | 0.41 | 0.25 |
| 3 | anuga DE1+DE2 by (c), after block 2 | 2 | ~5 | 0.40 | 0.16 |

By raw rate moose comes first; we still put anuga generic first because (i) it is the only block whose result is an
exact table attributable to the shipped code (the shipped Python sets every weight and the shipped C does the
arithmetic), (ii) its prerequisites are one wheel whose Python sources we have already shown to equal the record
commit, and (iii) its cost estimate has the fewest unknowns. moose second: seven claims, no C++ to write, but a 5-10 GB
environment, a provenance check of the package, and a weaker grade. DE1/DE2 last, and only after a cheap check that a
zero-flux state with a forcing-term RHS exists; if it does not, they are (d) and are candidates for the
no-injectable-RHS classification.

## 6. What surprised us

- The anuga record commit is exactly the 4.2.0 release: the sdist matches it in all 1144 source files and the wheel
  in all 539 Python files. No build is needed for anuga.
- For anuga, everything that defines the scheme (stage order, weights, stage times) is Python; only three
  scheme-free vector loops are C. The round 5 resolutions were right that the step site is compiled, but the scheme
  itself is not.
- The shallow-water update kernel applies `x * c / c` even with no semi-implicit forcing (core_kernels.c:2453), an
  extra rounding per stage and a nonlinear op on exact forms; that is what separates DE1/DE2 from the generic keys.
- moose's RK2 weights never multiply state vectors directly: they weight residual vectors, and a PETSc mass-matrix
  solve produces the state. A black-box run tests the whole path, including the stage times of
  `implicit = false` kernels, which a source reading would not settle.
- moose's own scalar-ODE test input already names ExplicitEuler, ExplicitMidpoint, Heun and Ralston, so route (c)
  needs no C++ of ours.
- The newest moose Docker image is from 2026-08-12, older than three integrator-file changes; the conda package is
  the only prebuilt option near the record commit.
- g++ 13.3.0 is installed now; an older team note says it was not.

## Appendix: commands run (all read-only; scratch deleted afterwards)

- Records: `benchmark/adapters_r5/adapters/{GeoscienceAustralia__anuga_core,idaholab__moose}__*/attempt1/{attempt,resolution}.json`
  read with a short Python script; claims from `run_r5.load_repos()` + `resolve.resolve_repo()` under `uv run`.
- Sources: `git init; git fetch --depth 1 <github url> <record_commit>; git checkout FETCH_HEAD` for anuga_core; the
  same with `--filter=blob:none` and a sparse checkout (framework time integrators, systems, executioners, conda,
  test/tests/time_integrators) for moose; then `git fetch --filter=blob:none --shallow-since=2026-06-01` and
  `git log` for the history and `git ls-tree -r --name-only` for the file counts.
- VM: `which ...`, `gcc/g++/gfortran/cmake --version`, `nproc`, `free -g`, `df -h /`, `uname -m`,
  `platform.libc_ver()`, `os.path.exists` on header and MPI paths.
- Indexes: `https://pypi.org/pypi/<name>/json` for anuga and its dependencies; anuga 4.2.0 wheel and sdist downloaded
  with `urllib`, sha256 compared with PyPI, members compared byte for byte in memory (`zipfile`, `tarfile`; nothing
  extracted or executed); `https://conda.software.inl.gov/public/linux-64/repodata.json`;
  `https://hub.docker.com/v2/repositories/idaholab/moose/tags`.
