EXPLORATORY: execution-extraction spike, short report. Nothing here is a round-2 result.

Question: can we read Runge-Kutta coefficients by running the repository's own code with exact or symbolic
values, instead of reading source text? Population: the 74 type-T artifacts of the landed adjudicated records, each
at its pinned commit. Rules: RULES.md (committed before any adapter ran). Details: agreement.md, results.json,
COST.md, RUN.md.

## Counts

| | n |
|---|---|
| type-T artifacts | 74 |
| in Python files | 15 (anuga_core 9, pyGIMLi 3, moose 3) |
| in Julia files | 24 (RootedTrees.jl 11, XCALibre.jl 9, ClimaTimeSteppers.jl 3, Trixi.jl 1) |
| in Fortran / C / C++ files: not attempted (brief, part C) | 35 (C/C++ headers and sources 27, Fortran 8) |
| attempted | 38 (all 15 Python, 23 Julia; Trixi.jl's one artifact is outside the brief's Julia list) |
| extracted exactly by execution | 21 (Python 6, Julia 15) |
| not executable with exact types | 8 |
| not code (docstring prose or commented out) | 9 |

How the 21 were extracted:
- Tagging probe on step code (6): pyGIMLi RungeKutta.step orders 1, 3, 4 and moose SSPRK.solveStep for SSPRK11/22/33.
  Only the right-hand side was replaced (pyGIMLi: `solver.explicitRHS` on a bare object; moose: the `f` argument).
  The step code itself ran and the Shu-Osher alpha/beta and the Butcher A, b, c were read from the result.
- Repository constructor (3): ClimaTimeSteppers `ExplicitTableau(::SSP22Heuns | ::SSP33ShuOsher | ::RK4)`.
- Statement evaluation + repository constructor (9): RootedTrees.jl tables built inline in tests, a benchmark, a
  precompile workload and one doctest. The cited statements were parsed from the file and evaluated unchanged, then
  `RungeKuttaMethod` stored the table. This is weaker than a function call: the adapter chooses which statements run.
- Function call, values only (3): XCALibre `_rk_alpha(::RKJST{3,4,5})`. The positions (tuple element k ->
  beta[k][k-1]) are the record's own mapping, because the step that uses them could not run (next list).

Why the other 17 were not extracted:
- Compiled extension does the stage arithmetic (7, anuga_core): every saxpy/update path is C/OpenMP/GPU code over
  float64 arrays (shallow_water_domain.py:8054-8070, quantity.py:2566; GPU paths 7315, 7771, 7791; test script
  cdac_script/test_DE_gpu.py calls the compiled functions directly). The anuga build at the commit also failed
  because the VM has no C++ compiler (meson.build:9).
- Float-typed kernels (1, XCALibre T0010.1): step!(::RK2) runs KernelAbstractions kernels that write in place into
  the mesh-float field arrays and clamp with `max(rho, TF(1e-10))` (Solvers_4_Godunov.jl:843-859, 890-902).
- Not code (9): docstring prose (anuga T0055.1, XCALibre T0007.1-4, T0010.2) and commented-out code (anuga T0056.2,
  RootedTrees.jl T0013.1, T0013.2). Running these would need an edit.

## Control (rule 5): not fully met as written

Round 1 typed 3 RootedTrees.jl artifacts:
- T0015.1 (doctest): reproduced exactly, 6/6 positions.
- T0019.1 (test): all 12 positions equal as doubles (rule 3). As exact rationals only 9/12 match. The code writes
  `1 / 6`, `2 / 3`, which Julia evaluates to Float64. Round 1 typed the exact quotients 1/6, 1/6, 2/3, which is the
  intended value, not what the code computes (0.16666666666666666 = 6004799503160661/36028797018963968).
- T0013.2: commented-out code in src/precompile.jl:60-80. It cannot run without uncommenting it, which is an edit.

No position disagrees, but the control asked for all 3 to be reproduced exactly, and one of them cannot run at all.
We judged that a comment that cannot execute says nothing against the method, so we continued with ClimaTimeSteppers
and XCALibre. If the rule is read strictly, discard the Julia results after the control. They are kept in separate
files (out/CliMA__*.json, out/mberto79__*.json) so they are easy to drop.

## Agreement with the text route (rule 3)

199 record positions compared across 21 artifacts, 199 agree, 0 mismatch, 0 not comparable. 25 positions appear
only in the execution, and all of them are c: either computed by a constructor from row sums, or read from the time
argument of a step. The text route mostly does not record c. No other execution-only coefficient appeared.

Facts that only execution shows:
- Float values: 39 executed coefficients are doubles that are not the written fraction (1/6, 1/3, 2/3, 0.1481, 0.4,
  ...). Each exact binary value is listed in agreement.md, not rounded back. Rule 3 counts them as agreeing because
  it compares the nearest double.
- pyGIMLi order 3 (solver.py:2775-2781) passes the same `self.time` to all three stages, so its stage times are all
  0 instead of SSPRK3's 0, 1, 1/2. No record lists these c, so this is reported, not counted as a mismatch.
- ClimaTimeSteppers SSP22Heuns stores `a` as Int64 and b, c as Float64. RootedTrees' constructor promotes all three to
  one element type.

## Guard false alarms (rule 7, small n, not a random subset)

All 21 extracted artifacts had record values that equal execution, so every refusal among them was a false alarm for
values: maximal_literal_refusal (G10) 5/5, outside_input_form 2/2, schema_refusal 9/9 (these refuse the record's
fields, not its values), incomplete (G8) 3/3. 0 real mismatches. n is small, and the subset is selected by "the code
can run", which favours plain tables and simple steps. It says nothing about the 35 compiled-language artifacts.

## Cost

Python: seconds (wheels only); anuga's build failed immediately. Julia 1.13.4: 14 s to download and install; first
environment 5:45 (registry); precompile 0:42 / 4:50 / 3:00 for RootedTrees / ClimaTimeSteppers / XCALibre, with peak
RSS at most 1.16 GB. No precompile came near the 5 GB / 60 min stop rule. Disk is about 2.6 GB of scratch. Each
adapter run takes under 10 s.

## Limits

- The tagging probe models coefficient arithmetic with Python's own numbers: integers are exact, and a float
  coefficient is rounded at each operation in the order the expression tree combines coefficients. That models what
  the code does to the coefficients, but it is not a claim about any float run on data.
- Only 6 of the 21 extractions executed step code. The other 15 read tables that the text route could in principle
  read too. Their main gain is the Julia type question (Rational vs Float64) and c.
- Julia dependencies were resolved in December 2026, not at each commit's date. pyGIMLi ran against the PyPI pgcore
  1.6.0 wheel, not a core built at the commit.

## Next

- Trixi.jl T1007.2 (SimpleSSPRK33, methods_SSP.jl:41-47) is the one Julia artifact left. Its precompile is the
  largest of these packages, so measure it first.
- Fortran / C / C++ (35) would need compilers, and in-place double buffers make exact execution unlikely. A different
  method would fit better: run in float64 with chosen linear right-hand sides and solve for the coefficients from the
  outputs. That is a separate brief, and it can only recover doubles.
- anuga needs g++ (root). Even then its saxpy is compiled over float64, so it would need the float-probing method
  above, not exact types.
