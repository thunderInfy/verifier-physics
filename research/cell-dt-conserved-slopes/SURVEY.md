# Conserved slopes with a time step from cell averages: who does it?

**Verdict.** Yes, but mostly small or teaching codes: amerta, centpy/CentPack and ShallowWaterGPU use the exact combination; FUNWAVE-TVD and NHWAVE use a close relative. The other codes whose slopes and time step we could both read avoid it: conserved slopes come with a face-state time step, a cell-average time step comes with primitive slopes.
Run unmodified, amerta, centpy and FUNWAVE-TVD all lose positivity on the failing data, but on more ordinary starting data only amerta showed this failure (for example a double rarefaction with one cell at rest).

**Prior statement.** We found no paper or code comment that states this failure. Nearest: Calgaro, Creusé, Goudon and Penel (JCP 234, 2013, <https://hal.science/hal-00768479v2>) say positivity CFL conditions for MUSCL "are more restrictive than usual ones" and that whether they are practically necessary "remains open". The search was short, so this is "not found", not "does not exist".

Labels: **proved** = by hand here, and where noted checked in exact fractions; no Lean. **tested** = we ran it. **read** = seen in the source at the id given; not run. "Not checked" = we did not find or read it.

## Survey

All rows are *read*; the last column says what was also run. Ids are abbreviated upstream revisions. `h` depth, `c` wave speed.

| Code | Slopes on | dt from | Default CFL | Guards | Combination? |
|---|---|---|---|---|---|
| [amerta](https://github.com/sandyherho/amerta) a666252c, `src/amerta_sv/core/solver.py` | h, hu, minmod (74-80); HLLC (38-62) | cells, max(\|u\|+c) (119-125), once per step (206) | 0.9 (`io/config_manager.py`) | face depth floor 1e-8 (81-82); reset h to 1e-8 and q to 0 after each stage (101-104); no velocity cap, no rejected step | **Yes. Run.** |
| [centpy](https://github.com/anilzen/centpy) 0.1 (PyPI) | conserved vector (`solver1d.py` 90-99) | cells (`solver1d.py` 185-188) | 0.9, scheme sd3 (`parameters.py`) | none found | **Yes, with Rusanov flux** (38-52). **Run.** |
| [CentPack](https://github.com/olekravchenko/centpack) mirror c2b762ac, `src/1d/` | conserved, minmod3 (`SD2/reconstruction_1d_SD2.cc:47-55`) | cells (`common/time_step_1d.cc:15-26`) | from input; not checked | none found | **Yes, with Rusanov flux** (`SD2/H_flux_1d_SD2.cc`). Not run |
| [ShallowWaterGPU](https://github.com/babrodtk/ShallowWaterGPU) e43d7de7, `GPUSimulators/` (water and Euler) | conserved, minmod (`cuda/SWE2D_HLL2.cu:~168-230`, `SWE2D_KP07.cu:99-125`, `EE2D_KP07_dimsplit.cu:182-218`) | cells (`cuda/SWECommon.h:482-507`, `cuda/EulerCommon.h:27-49`), refreshed every 100 steps (`Simulator.py:~192-197`) | 0.9 times 0.5 (`HLL2.py:60,133`) | no depth clip or positivity limiter found; velocity desingularised only in WAF ratios (`SWECommon.h:193-195`) | **Yes** (HLL2: MUSCL-Hancock + HLL). Needs CUDA, not run |
| [FUNWAVE-TVD](https://github.com/fengyanshi/FUNWAVE-TVD) b4c322e7 | surface, U **and** HU, each limited separately (`src/fluxes.F`, DelxyFun) | cells (`src/misc.F:243,259`), once per step | 0.5 (`src/io.F:2864`) | depth floored at 0.1 m only when dividing and in dt (`io.F:2921,2935`, `misc.F:243`); Froude cap 3 (`io.F:2900`); dry mask; surface not reset; no rejected step | **Partial**: mass flux uses the sloped HU, wave speeds the sloped U. **Run.** |
| [NHWAVE](https://github.com/JimKirby/NHWAVE) 1483007f, `src/nhwave.F` | surface, U, DU separately (1425-1433) | cells (3721-3760) | from input, no default (`initialize.F:349`) | face and cell depth clipped at MinDep (1451-1455, 626); surface reset (5431-5433); Froude cap (1247) | **Partial.** Not run |
| [1DWaveTank](https://github.com/dutykh/1DWaveTank) 0539960a | default: characteristic (`+cfg/default_config.m:61-65`); conserved is an option (`+reconstruct/muscl.m:~143-178`) | cells (`+utils/calculate_dt_cfl.m:79-101`) | 0.5 (`default_config.m:94`) | dry tolerance 1e-6 (:45); dry faces reset (`muscl.m:180-194`) | Only as an option. Not run |
| [Kestrel](https://github.com/JakeLangham/kestrel) 9432d0a5, `src/` | surface and momenta (`RunSettings.f90:356-360`), also Hn, u, v (361-366) | **faces** (`HydraulicRHS.f90:1078-1100`) | 0.5 / 0.25 (`SolverSettings.f90:49-50`) | slope correction for positivity (`HydraulicRHS.f90:108-122`); desingularised velocity; step redone (`TimeStepper.f90:436-441,498-502`) | No |
| [TorchSWE](https://github.com/piyueh/TorchSWE) 3faa18d8, `torchswe/` | surface, hu, hv (`kernels/cython_reconstruction.pyx:267-269`) | **faces** (`fvm.py:73-78`) | 0.5 (`__main__.py:248`) | face depth fix (`cython_reconstruction.pyx:147-192`); dry tolerance 1e-4 (`utils/config.py:349`) | No |
| [RDycore](https://github.com/RDycore/RDycore) 6cafd7a0 | h, hu, hv (`docs/theory/muscl.md:27-28`) | **faces**: Roe speeds of the last step (`src/swe/swe_muscl_fluxes_ceed.h:67-85`, `src/rdyadvance.c:303-330`) | not checked | face depth floored at 0; small-depth velocity (61-67) | No |
| [ANUGA](https://github.com/anuga-community/anuga_core) 5e918a80, `anuga/` | velocity instead of momentum by default (`config.py:84`; `shallow_water/gpu/core_kernels.c:28,94,592`) | **faces** (`core_kernels.c:3606-3675,3748-3754`), first substep | 1.0 (`config.py:125`) | gradients reduced near dry (354-355); minimum height 1e-5 (`config.py:193`); velocity protection (:18) | No |
| [GeoClaw](https://github.com/clawpack/geoclaw) 9e9f6c49, `src/2d/shallow/` | limits waves, not states | Riemann wave speeds, previous step (`flux2fw.f:168-173`, `step2.f90:112-114,155-157`) | not checked | dry tolerance 1e-3 (`data.py:73`) | No |
| [Basilisk](http://basilisk.fr/src/saint-venant.h) `saint-venant.h`, `riemann.h` (web page, no revision or line numbers) | h, surface, **u** ("gradients ({h, eta, u}...") | **faces** (`dt = CFL*Delta/a` in the Riemann solver) | not checked | dry = 1e-10; hydrostatic reconstruction | No |
| [gpuocean](https://github.com/gpuocean/gpuocean) 9f05977b | CDKLM16: **u, v** and potentials (`gpu_kernels/CDKLM16_kernel.cu:690-691,796-797`). KP07: conserved | CDKLM16: cells (`SWEsimulators/CDKLM16.py:814-862`). KP07: given by the user (`KP07.py:236,296`) | CDKLM16 0.8 (:76) | CDKLM16 adjusts potentials to avoid h<0 (156, 207, 731, 836). KP07 positivity slopes (`KP07_kernel.cu:166-223`), desingularised velocity | No |
| [Celeris WebGPU](https://github.com/plynett/plynett.github.io) ebca435d | surface, hu, hv (`shaders/Pass1.wgsl:124-132`) | still-water depth only, fixed (`js/main.js:2328,2331`) | not checked | near-dry limiter (116-120); h=max(h,0) (136); desingularised (146-147); Froude cap 3 (152-159) | No (dt is fixed and ignores the flow) |
| [SynxFlow](https://github.com/synxflow/synxflow) 91688ba3, `cuda_flood_solvers.cu` | none for h, hu (first order; bed only, 216-217, 290) | cells (316) | not checked | not checked | No |
| [pyro2](https://github.com/python-hydro/pyro2) adaf5c59 (water and Euler) | **primitive** (`swe/unsplit_fluxes.py:175,202`, `compressible/unsplit_fluxes.py:169,196`) | cells (`swe/simulation.py:152-171`, `compressible/simulation.py:267-288`) | 0.8 (`_defaults:2`) | density floor, off by default (`compressible/_defaults:24`); 1e-10 in the Riemann solver (`riemann.py:378,418`) | No |
| [Athena++](https://github.com/PrincetonUniversity/athena) 5756e631 (Euler) | **primitive**, projected (`src/reconstruct/plm.cpp:40-64,143`) | cells (`src/hydro/new_blockdt.cpp:97-120,193`) | from input; not checked | floors on face states (`plm.cpp:160`) | No |
| [MPI-AMRVAC](https://github.com/amrvac/amrvac) 574fc6e3 (Euler) | **primitive** (`src/mod_finite_volume.t:49-65,161,198`) | cells (`src/mod_dt.t:160-252`) | not checked | not checked | No |
| [RAMSES](https://github.com/ramses-organisation/ramses) 2ed218ef, `hydro/` (Euler) | **primitive** (`umuscl.f90:61,161,289`) | cells (`courant_fine.f90:123,164-285`) | not checked | density floors (`courant_fine.f90:185`, `umuscl.f90:201,213`, `godunov_utils.f90:182`) | No |
| [OpenFOAM-10](https://github.com/OpenFOAM/OpenFOAM-10) `rhoCentralFoam` (Euler; master, revision not recorded) | rho, rhoU, 1/psi (`rhoCentralFoam.C`) | **faces**, previous step (`centralCourantNo.H`) | not checked | no density fix found | No |

Textbook: Toro's MUSCL-Hancock. We could not read the book, so its slopes, time step and Courant number are **not checked**; the algorithm itself is worked out below. A recent [MUSCL-Hancock paper](https://arxiv.org/abs/2612.16830) (Suryaraj B. and Sudarshan Kumar) slopes surface and velocities, takes the smaller of a cell and a face time step, and adds limiters to prove positivity (read; Secs. 3.2, 3.6, 4.2). It states no failure.
Also not checked: FullSWOF, SERGHEI, Castro, PLUTO, fluxcell, euler-python.

## The failing data, re-derived

g = dx = 1. Depths M, M, **1**, M, M with M = r²; velocities F·r·(-1, -1, 0, 1, 1).

- **Your two claims hold.** With F = 1 the new middle depth is 1 - nu M/2, and M = 16, nu = 9/20 gives -13/5. With face speeds nu ≤ 1/2 keeps depth nonnegative for any slopes that leave face depths nonnegative. (*Proved; checked in exact fractions, `rederive.py`.*)
  Face-speed proof: with a the largest face wave speed, the HLL mass flux out through a face is at most a times the inner face depth. The two face depths of a cell sum to 2h, so the depth lost is at most 2 nu h.
- For F ≥ 1 the new depth is 1 - nu M F/(F+1), negative for M > (F+1)/(F nu). (*Proved; 285 exact cases.*)
- **One correction.** The family does not need F of about 1. For F < 1 and large M the depth tends to 1 - nu M (3F-2)/(F+1), so it fails exactly when **F > 2/3**. At nu = 9/20 the smallest failing M is 21.7 at F = 0.7 and 10.8 at F = 0.75; none up to 10000 at F = 1/2 or 2/3. This is for Davis speeds; amerta's Roe-type speeds fail at F = 1/2 too.
- **MUSCL-Hancock does not cure it.** For F ≥ 1 the half-step gives the same new depth in 370 exact cases; in 863 more the predicted depth is already ≤ 0. (*Tested, exact.*)

### A face-speed time step is not a full cure

On this data it keeps the depth positive but **the run stalls**. The middle cell is empty after a finite time, so the time step shrinks towards zero, tenfold per step at nu = 0.45. At M = 16, F = 1, nu = 0.45 the middle depth is 1.3e-60 after 60 steps, and time never passes 0.273 of one cell-based step. (*Tested in our own scheme, `stall.py`.*) FUNWAVE does the same, below.

**It is not a time-step problem.** With slopes on (h, hu) the face discharge does not go to zero with the depth: in our runs the net outflow of the middle cell never falls below its starting value of 64. So the scheme with continuous time already empties the cell at a finite time, and a smaller nu cannot pass it. (*Tested, not proved: the stall time settles as nu goes down.*) Stall times at M = 16, F = 1, in units g = dx = 1, stopping when the middle depth is below 1e-100 (*tested*, `stall.py`):

| nu | 0.01 | 0.05 | 0.25 | 0.45 |
|---|---|---|---|---|
| time of stall | 0.01307 | 0.01329 | 0.01438 | 0.01535 |

A separately written scheme of ours on 41 cells gives the same four times to all digits shown (its code is not in this folder). The estimate 1/(M r) = 1/64 = 0.015625 assumes the face discharge stays constant. It does not: at nu = 0.01 the net outflow has grown from 64 to 105 by the time the depth is 0.1. So the gap at small nu (0.01307 against 0.015625) is real; we have not derived its size.

**Slopes on (h, u) fix the cause.** Same data, no negative depth and no stall with either time step: at all four nu the run reaches t = 1, which is 64 times 1/64, and the depth stays above 0.68 (*tested on this data only, not proved*). Reason (*proved, by hand only, 1D shallow water with Davis speeds*): limited face values of h and u stay between neighbouring cell averages, so no face wave speed exceeds twice the largest cell speed, and a cell-average time step is safe for nu ≤ 1/4. With slopes on hu, the face velocity (hu)/h has no such bound. This is why the primitive-slope codes above are not hits.

## Runs of unmodified code

The data sit in a larger strictly wet domain, with velocities scaled by sqrt(g). The FUNWAVE control restarts the unmodified code every step with its CFL input lowered to match the face speeds (dispersion off, depths scaled up 100 times).

| Code | M, F | Default CFL | Outcome | Control, dt from face speeds |
|---|---|---|---|---|
| amerta | 16, 1 | 0.9 | Raw first-stage depth **-6.20**. (b) **Reset adds water**: 1.1 % after 1 step, then runaway, 2.4e8 % after 20 | -0.745 at step 1, 0.11 % added: 0.9 is above 1/2, so face speeds do not save it |
| amerta | 16, 1 | 0.45 (not default) | Raw depth **-2.60**. (b) 0.39 % after 1 step, 1.0e8 % after 20 | -8e-8 at worst (second RK stage, whose dt is the first stage's), 2.8e-8 % added |
| amerta | 5, 1 | 0.9 | Raw depth **-1.25**. (b) runaway, 1e8 % | 0.16 % added |
| centpy sd3 (default) | 16, 1 | 0.9 | First-stage depth **-13.2** in the *neighbours*, then nan in step 1. (a) | See sd2 |
| centpy sd2 | 16, 1 | 0.9 | First-stage depth **-13.6**, then nan. (a) | Positive for 200 steps |
| FUNWAVE-TVD | 16, 1 | 0.5 | Depth **-0.42 m** after 1 step, -1.17 m at worst. (a) **stays negative, unclipped**; the cell is masked dry; water conserved to 1e-5 % | Stays positive but stalls: 0.002 of its starting depth after 12 steps, covering 0.63 of one default step |
| FUNWAVE-TVD | 5, 1 | 0.5 | -0.053 m at step 3. (a) | Stays positive: 0.007 of its starting depth after 12 steps, 2.2 default steps |

No guard saved any run, so outcome (c) never occurred. Boundaries stay undisturbed or closed in these runs, so all added water in amerta comes from the reset. FUNWAVE also fails with dispersion off and with second-order reconstruction.

**Smallest failing M (one step, default integrator and limiter):**

| Code, CFL | F = 0.5 | F = 0.75 | F = 1 | F = 2 | F = 20 |
|---|---|---|---|---|---|
| amerta, default 0.9 | 4.29 | 2.59 | 2.22 | 1.67 | 1.17 |
| amerta, 0.45 | 6.67 | 5.19 | 4.44 | 3.33 | 2.33 |
| amerta, 0.45, face dt | none to 400 | none | none | none | 329 |
| centpy sd3, default 0.9 | 7.04 | 5.21 | 4.45 | 1.88 | ≤1.02 |
| centpy sd2, 0.45 | not run | 15.8 | 13.3 | 9.87 | not run |
| FUNWAVE, default 0.5 | none to 60 | none to 60 | 9.87 | 4.01 | not run |
| FUNWAVE, 0.5, within 20 steps | none to 60 | none to 60 | 4.40 | 1.30 | not run |

- **At a default of 0.9 much of the failure is plain CFL > 1/2**: amerta fails there at nearly the same M with face speeds. The 0.45 rows isolate the cell-average time step.
- **centpy differs in detail.** With a Rusanov flux the shallow cell *gains* water and its neighbours go negative. centpy sd2 with face speeds at 0.45 never failed in 20 steps (F = 0.75, 1, 2; M to 400).
- centpy's third scheme, fully discrete fd2, did not fail in one step for F ≤ 1.

**Euler (centpy; our choice of pressure).** With p = 1 everywhere and F = 1, sd2 fails from M = 1.33 at 0.9 with *either* time step, so that is ordinary CFL > 1/2. At 0.75 the cell time step fails from M = 2.19 and the face one not at all up to 14; at 0.45 neither fails. With p = rho^gamma the sloped *pressure* is already negative for M above about 3, whatever the time step: a different, known problem. So we have **no clean Euler failure below CFL 1/2**.

## How special is the data?

The notch is extreme: a one-cell minimum, a depth jump, and flow leaving at about the wave speed on both sides. But the depth ratio can be modest (2 to 5).

- **amerta: it does arise from ordinary data.** Depth uniform, u = -Fc on the left, +Fc on the right and **one cell at rest between them**: raw depth goes negative within 7 to 17 steps for every F tested from 1.2 to 4 at CFL 0.45 (about +1e5 % water 30 steps later), against at most 3e-7 % with face speeds. F = 0.5 and 1 do not fail. At amerta's default 0.9 it fails after 3 to 6 steps, but at the *same step* with either time step, so there the first negative depth is ordinary CFL > 1/2. The cell time step still makes it far worse: from F = 1.4 the water added runs away (1e4 to 1e6 %), against 0.03 % or less with face speeds.
- It needs that one cell. With the jump at a cell face, including amerta's own double-rarefaction case, depth never went negative in 300 steps (F = 0.5 to 2.5).
- Two blocks moving apart (F = 1) over a thin layer 7 or 15 cells wide, depth 0.1 or 0.02, also fail (step 11 at CFL 0.45); 3 cells wide do not.
- Smooth data: a dip in depth to 0.3 or less in a diverging flow fails only when its half width is a few cells (1 for depth 0.3, up to 4 for depth 0.02), so it is barely resolved. Wider dips, smooth uniform-depth flows, dam breaks and random smooth fields never failed.
- **FUNWAVE: only the contrived data trigger it.** Rest-cell, smooth and dip cases stayed positive for 60 steps. A jump at a face with F ≥ 1.6 gives depths of -0.3 to -0.9 mm in 10 m of water, but they are still there (-0.1 to -0.2 mm) at about a quarter of the CFL (0.12), so we do not count them as this failure.
- **centpy: rest-cell data did not trigger it.** At 0.45 it stayed positive in 100 steps; at 0.9 it failed at F = 2.5 with both time steps.

## What we would do

Keep it as a short remark, not a headline. The exact statement is sharp (no positive CFL limit), but most of the established codes surveyed avoid the pairing, and FUNWAVE failed this way only on contrived data. The more useful form is a design rule: **slope the velocity, not the momentum, whichever time step you use.** Face speeds alone trade the negative depth for a stalled run. "Depth stays nonnegative" is a safety statement: it says nothing about whether the run finishes.

We do not claim the stall is new, and related remedies are in print (*read*). [Bollermann, Chen, Kurganov and Noelle](https://arxiv.org/abs/1412.3580) limit the outflow of a cell by its draining time (Sec. 4), so that nearly empty cells do not force a smaller global time step. [Skevington](https://arxiv.org/abs/2106.11273) reduces the slope of the discharge in cells much shallower than their neighbours, which bounds the face velocities (Theorem 4.2). We ran neither on this data.

## Repeating the runs

From the repository root; `S=research/cell-dt-conserved-slopes`. Third-party code is not included.

```
python3 $S/rederive.py
uv run --no-project --with numpy python $S/stall.py
uv run --no-project --with centpy==0.1 --with numpy==2.5.5 python $S/run_centpy.py
uv run --no-project --with numpy --with numba --with tqdm python $S/run_amerta.py <amerta>/src/amerta_sv/core/solver.py
uv run --no-project --with numpy --with numba --with tqdm python $S/natural.py <amerta>/src/amerta_sv/core/solver.py
uv run --no-project --with numpy python $S/run_funwave.py <funwave binary> <new empty dir> notch
```

`run_funwave.py` also takes `threshold` and `natural`; give each its own directory. The binary is FUNWAVE-TVD's stock serial double-precision build.
