# Round 7, G1 feasibility spike: Trixi.jl PERK members (2026-12-08)

Question (from `DIAG_RESOLUTION_R7.md`, G1 and "Risks, not checked"): can the docs-named members of Trixi.jl #0
(`Trixi.PairedExplicitRK2(6, tspan, semi)`) and #1 (`Trixi.PairedExplicitRK3(8, tspan, semi)`) be installed, built
and stepped in our probe setting on this VM, and what do their coefficients satisfy?

Labels: **[tested]** = run on this VM and the output read; **[record]** = a committed file; **[code]** = read from
the Trixi source at the record commit; **[conjecture]** = not run.

Nothing in the probe environment was used or changed: all work ran in a scratch directory with its own Julia depot,
using a separate copy of the same Julia 1.13.4 tarball (`exec_r2/scripts/env.sh` URL, sha256 checked) and the Trixi
source exported from the harvest clone at the record commit (`population_archives.json`, Project.toml version
0.18.7-DEV). No writer, rewrite, clean-room session or probe ran; no pipeline file, adapter, manifest or prereg was
edited. The scripts are in `spike_g1/` (they use the fixed scratch path `/tmp/w0933_g1`; run `setup.sh`, then
`install.sh <committed Trixi Manifest>`, then `construct.sh`).

## Answers

### 1. Install [tested]

Recipe (`spike_g1/install.jl`): Project.toml with the round 3 direct deps (Trixi developed from the source path, SHA),
the committed `benchmark/stepmap/out/harvest_env/logs/trixi-framework__Trixi.jl.Manifest.toml` (sha256
`edc683b6858927a13be658064b41a57fe74861b2a975cfe2d8af6df45fc101f9`) copied in with only Trixi's `path` changed to the
scratch source, `Pkg.instantiate()` (no resolve), then `Pkg.add(["Convex", "ECOS", "NLsolve"];
preserve = PRESERVE_ALL)`.

- **PRESERVE_ALL succeeded on the first try.** No version or tree hash of any of the 255 locked entries moved, and
  none was removed (`spike_g1/mdiff.py` over the manifests before and after). One locked entry changed form but not
  content: `InverseFunctions` 0.1.18 writes its weakdeps as `weakdeps = ["Dates", "Test"]` instead of a
  `[deps.InverseFunctions.weakdeps]` table, because `Test` is now itself in the manifest. Same version, same tree.
  **The change is additive.**
- **Added: 21 entries (3 direct, 18 transitive)**: Convex 0.16.7, ECOS 1.2.0, NLsolve 5.0.2; AMD 0.5.4,
  AbstractTrees 0.4.5, BenchmarkTools 1.8.0, Bzip2_jll 1.0.10, CodecBzip2 0.8.5, Distances 0.10.12, ECOS_jll
  200.0.801+0, FiniteDiff 2.33.0, JSON 1.13.4, LDLFactorizations 0.10.2, LineSearches 7.8.2, MathOptInterface 1.56.1,
  MutableArithmetics 1.9.5, NLSolversBase 8.0.1, Parsers 3.0.6, StructUtils 2.12.1, and the stdlibs Profile and Test.
  Git tree hashes are in `spike_g1/perk_env.Manifest.toml` (the resolved manifest, sha256
  `6d739753acce1c8c5482e79aa6cf246a120f170902630fb9b445c9c2153f3dd0`, 92 KB). The versions came from today's General
  registry: a fresh `Pkg.add` elsewhere may resolve newer ones, so a real change should copy this manifest, not
  re-add.
- **ECOS_jll: a prebuilt binary.** Pkg installed the `ECOS` artifact (62.8 KiB) with no build step. The library is an
  x86-64 ELF `lib/libecos.so` in the depot's `artifacts/` directory. The missing C++ compiler did not matter.
- Both extensions load: `TrixiConvexECOSExt` and `TrixiNLsolveExt` were loaded after `using Convex, ECOS, NLsolve,
  Trixi`.
- **Wall times** (2 CPUs, one detached job, `/usr/bin/time` total 38 min 42 s, max RSS 1.7 GB):
  - stdlib caches into the empty depot (Julia rebuilds them when `JULIA_DEPOT_PATH` names only the scratch depot, as
    the probe env does): about 7 min;
  - locked `instantiate` (download of the 255 locked entries' packages and 34 artifacts): 43.5 s;
  - `add` with PRESERVE_ALL (resolve plus download): 22.8 s;
  - `Pkg.precompile()` of the whole environment from an empty depot: 1795.8 s (about 30 min; Trixi itself took
    139.4 s);
  - only the additions and the newly triggered extensions: about 850 s, summed from Pkg's per-package lines and
    measured under 2-way parallel load. The largest are MathOptInterface 438 s, Parsers 184 s, JSON 128 s,
    MutableArithmetics 44 s, BenchmarkTools 36 s, ECOS 22 s, Convex 22 s, TrixiConvexECOSExt 20 s and
    TrixiNLsolveExt 17 s. In an env whose existing caches are valid, that is the expected incremental cost, about
    8-15 min wall [conjecture: not measured as an incremental install];
  - first `using Convex, ECOS, NLsolve, Trixi` after precompile: 21 s (9-19 s in the later runs).
- Newly triggered extensions of locked packages, compiled because their trigger is now in the manifest:
  `InverseFunctionsTestExt`, `AbstractFFTsTestExt`, `Accessors.TestExt` (trigger `Test`),
  `DifferentiationInterfaceFiniteDiffExt` (trigger FiniteDiff, loaded by NLsolve) and
  `MathOptInterfaceBenchmarkToolsExt`. An extension loads only when its trigger is loaded, so an adapter that does
  not load NLsolve or Test runs the same locked code as before [code: Julia extension semantics; conjecture for our
  adapters].

### 2. Construct [tested]

`spike_g1/construct.jl` runs the tutorial verbatim: docs/src/time_integration.md line 92 (`using Convex, ECOS,
NLsolve`), lines 99-118 (100-cell `StructuredMesh` on [0, 1], periodic; `LinearScalarAdvectionEquation1D(1.0)`;
`initial_condition_convergence_test`; `DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)`;
`SemidiscretizationHyperbolic`), line 144 (`tspan = (0.0, 1.0)`), then line 165 and line 192. The callbacks
(lines 120-135) and `semidiscretize` (line 147) are not needed to construct and were not run. The line numbers were
checked against the exported source.

Both calls return. The types are fixed by the structs (methods_PERK2.jl:139-149, methods_PERK3.jl:142-149 [code]):
`a_matrix::Matrix{Float64}` (2 x (S-2)), `c::Vector{Float64}`, and for PERK2 `b1, bS, cS::Float64`.

`PairedExplicitRK2(6, tspan, semi)`: c = (0, 0.1, 0.2, 0.3, 0.4, 0.5), b1 = 0.0, bS = 1.0, cS = 0.5, dt_opt =
0.0062178922817111015, and

| stage i | a_matrix[1, i-2] (on k1) | a_matrix[2, i-2] (on k_{i-1}) |
|---|---|---|
| 3 | 0.08412687311471549 | 0.11587312688528452 |
| 4 | 0.11278975234113883 | 0.18721024765886116 |
| 5 | 0.12190492632237565 | 0.27809507367762437 |
| 6 | 0.08904472680614367 | 0.41095527319385633 |

`PairedExplicitRK3(8, tspan, semi)`: c = (0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.0, 0.5), dt_opt = 0.008727616630494595, and

| stage i | a_matrix[1, i-2] | a_matrix[2, i-2] |
|---|---|---|
| 3 | 0.33273688608479407 | 0.06726311391520597 |
| 4 | 0.4928972718643402 | 0.10710272813565977 |
| 5 | 0.645266002065959 | 0.15473399793404108 |
| 6 | 0.78455932445986 | 0.21544067554014 |
| 7 | 0.7501067398273001 | 0.24989326017269986 |
| 8 | 0.312473315043175 | 0.18752668495682503 |

(The bit patterns of every entry are in the run output, `coefficients.txt`, sha256
`e2304b98bc41993cde451423fd67bfd6ef5360f611d768e8e043cc09b9960bb9`; not committed.)

**Wall time**: the first PERK2 construction in a fresh process took 65.4 s and 38.0 s in the two runs, which includes
compiling `jacobian_ad_forward`, `eigvals` of the 400 x 400 Jacobian and the ECOS bisection. The first PERK3 took
19.6 s and 14.3 s. A second construction in the same process took 0.6-1.4 s (PERK2) and 0.8-1.2 s (PERK3). Whole
script: 133 s and 84 s.

**Deterministic on this VM**: a second construction in the same process gives `isequal` fields for both members, and
the two separate processes wrote byte-identical `coefficients.txt`, `order_conditions.txt` and `number_types.txt`
(same sha256). Not tested: other machines, BLAS thread counts or CPU feature sets. `eigvals` (OpenBLAS) feeds ECOS's
bisection, so the doubles could differ elsewhere [conjecture].

### 3. Order conditions on the coefficients [tested]

Where PERK keeps its tableau [code]: there is no stored A or b. `PERK_k2!` (paired_explicit_runge_kutta.jl:96-105)
forms stage 2 as `u + c[2] dt k1`. `PERK_ki!` (:108-120) forms stage i >= 3 as
`u + dt (a_matrix[1, i-2] k1 + a_matrix[2, i-2] k_{i-1})` and evaluates f at `t + c[i] dt`. So
A[2,1] = c[2], A[i,1] = a_matrix[1,i-2], A[i,i-1] = a_matrix[2,i-2], and every other entry is 0. The weights live in
the update lines: PERK2 uses `dt (b1 k1 + bS k_S)` (methods_PERK2.jl:270-272), so b = (b1, 0, ..., 0, bS) =
(0, ..., 0, 1). PERK3 uses `dt (k1 + k_{S-1} + 4.0 k_S) / 6.0` (methods_PERK3.jl:272-279), so
b = (1/6, 0, ..., 0, 1/6, 2/3). The nodes c are a separate stored vector. They are built as `c[i] - a` and `a`
(methods_PERK2.jl:42-61, methods_PERK3.jl:58-62), so the row sum equals c[i] only up to the rounding of that
subtraction.

Check: every stored double converted exactly to `Rational{BigInt}`, conditions evaluated exactly (`order_conditions.txt`,
sha256 `a8e5dc8618225e9bc1f4867b100304041a51f81de3c8e34fcc9a3cd3b497232d`). "Row sums" means c_i := sum_j a_ij (what
the step does on an autonomous problem); "stored c" means the time arguments.

| condition | PERK2(6), row sums | PERK2(6), stored c | PERK3(8), row sums | PERK3(8), stored c |
|---|---|---|---|---|
| sum b = 1 | 0 | 0 | 0 | 0 |
| b.c = 1/2 | 0 | 0 | 1.85e-17 (2^-55.6) | 0 |
| b.c^2 = 1/3 | (not claimed: -0.0833) | (-0.0833) | 1.85e-17 (2^-55.6) | 0 |
| b.(A c) = 1/6 | (not claimed: -0.00228) | (-0.00228) | -1.16e-18 (2^-59.6) | 0 |
| c_i = sum_j a_ij, all i | 0 at every i | | nonzero at i = 3, 4, 6, 8: -1.39e-17, 2.78e-17, 2.78e-17, -2.78e-17 (2^-56 / 2^-55) | |

- **PERK2(6): the order-2 conditions hold exactly** in the stored doubles, and every row sum equals its stored node
  exactly. Order 3 fails by a wide margin (b.c^2 - 1/3 = -1/12), so the computed order is exactly 2, matching the
  docs' "second order". That is expected: b = e_S and c_S = cS = 0.5 is a dyadic double, so order 2 does not depend
  on the optimised values at all.
- **PERK3(8): the conditions hold only to rounding.** With the stored c, all four conditions are exactly zero.
  `TrixiNLsolveExt`'s own third-order equation 1 - 4 a_{8,7} - a_{7,6} also comes out exactly 0 here, by
  luck of rounding, since NLsolve stops at ftol 4e-16. But the stage rows are not consistent: c_i - sum_j a_ij is
  about 2^-55 at four rows. The step on an autonomous problem uses the row sums, and against those both b.c = 1/2 and
  the order-3 conditions miss by 2^-55.6 / 2^-59.6, which is rounding size (the doubles carry about 2^-53 relative).
- What our grading would make of this [conjecture, from `physverify/rk_round2.py` and `physverify/stepmap/recognise.py`
  docstrings; nothing was run]: the probe reads A and b from the forms (doubles taken exactly, entries COMPUTED with a
  rounding radius) and c from the time arguments. For PERK2 the exact pass of rk_round2 holds at p = 2, autonomous
  and non-autonomous, so **VERIFIED at order 2 is reachable**. For PERK3 the exact pass fails at p = 2 and 3
  (autonomous) and at the stage-time rows (non-autonomous), so the best outcome is **COMPUTED-WITHIN-BOUND**, never
  VERIFIED. The y-coefficients are all exactly 1 (the float coefficients multiply k terms only), so the table kind
  would be COMPUTED, not CWB; the within-bound outcome comes from the order verdict.

### 4. Number types in Trixi's own init / step! [tested for three types; conjecture for the probe's types]

The probe's types are `StepProbe.jl`'s `LinearForm <: Number` (state elements) and `ExactNum <: Real` (t and h)
[record]. The contract describes the state element as supporting only +, - and * / by reals (`CONTRACT_R6.md`
lines 7-10). Running the probe itself was out of scope, so `construct.jl` tried Trixi's own
`Trixi.ODEProblem` -> `Trixi.init(prob, alg; dt = h, callback = nothing)` -> `Trixi.step!` (methods_PERK2.jl:217 /
244, methods_PERK3.jl:212 / 241), with the constructed 6- and 8-stage members, on y' = M y with M =
[-1 2; -3 1/2], two components, t0 = 0. Each result was compared with the exact step of the tableau from item 3
(`number_types.txt`, sha256 `196b5095a6f8603896d390e1fcd21d7500b351a7a713be4e1061950fce675fd6`):

| state / t, h | PERK2(6) | PERK3(8) |
|---|---|---|
| Float64 / Float64, h = 1/64 | runs; off by 2.7e-17 (float rounding) | runs; 5.2e-17 |
| BigFloat / BigFloat | runs; eltype kept; off by 3.6e-78 | runs; 4.0e-78 |
| Rational{BigInt} / Rational{BigInt}, h = 1/64 and 1/10 | runs; eltype kept; off by 3.6e-78 / 2.7e-78 | runs; 4.0e-78 / 3.1e-78 |
| our type V (only +, -, * and / by reals; every real operand converted exactly to a rational) / Rational{BigInt}, h = 1/64 | runs; **exact** (0) | runs; **exact** (0) |
| V / Rational{BigInt}, h = 1/10 | runs; off by 1.9e-85 | runs; off by 4.5e-88 |

In every case dt stayed h, t advanced by h, and the state element type was kept.

- **The API accepts non-Float64 states.** The integrators are parametric in `uType` and `RealT <: Real`. `init` builds
  its registers with `zero(u0)` and `copy`. `step!` needs only +, -, * / by reals on the state, plus `isnan(dt)`, `sign`
  and `limit_dt!` comparisons on t and dt. For V it needed only two glue methods, because Trixi's files are inside
  `@muladd`: `muladd(::Real, ::V, ::V)` and `muladd(::V, ::Real, ::V)`. StepProbe.jl already defines those for
  LinearForm (`muladd(::FormScalar, ::LinearForm, ::LinearForm)`, FormScalar including AbstractFloat; s14 R4-(ii-b))
  [record].
- **Unexpected: Rational{BigInt} t and h are not exact here.** `alg.c[i] * dt` and `a_matrix[.] * dt` with a Float64
  coefficient and a `Rational{BigInt}` dt promote to `BigFloat` (Julia's promotion of Rational{BigInt} with Float64),
  so 256-bit rounding enters. That explains the 1e-78 errors and the 1e-85 error of V at h = 1/10, where the
  `c[2] * dt` product in `PERK_k2!` is not dyadic. At h = 1/64 every product is dyadic and V is exact. A caller with
  plain `Rational{BigInt}` t and h therefore does not get an exact step from PERK. The probe's `ExactNum` is its own
  Real type: Float64 times ExactNum goes through `scalar()`, which takes the double exactly and records its float
  metadata, so this promotion does not arise there [record: StepProbe.jl lines 121, 217-223; conjecture that no other
  promotion path appears].
- **Probe types [record + conjecture].** Round 4 already stepped Trixi's `PairedExplicitRK2Integrator` with
  LinearForm state and ExactNum t / h, using the file-free member `PairedExplicitRK2(2, "")`. The result was ACCEPTED,
  COMPUTED exact (`benchmark/stepmap/harvest_report_r4.md` lines 29, 199-201; the failures that led to the probe
  extensions are in `benchmark/stepmap/r4_exactnum_diagnosis.md` "Failure 3"). The 6- and 8-stage members add only
  `PERK_ki!` and, for PERK3, the `kS1` copy and the `(k1 + kS1 + 4.0 du) / 6.0` update. Under `@muladd` these are
  `muladd(Float64, form, form)`, `ExactNum * form`, `form / Float64` and `muladd(Float64, ExactNum, ExactNum)` for
  the time argument, all of which the probe defines. We expect the 6- and 8-stage steps to run on the probe's types.
  This was not run, by the scope rule (no probe run).

## What a real environment change needs

1. Rebuild the Trixi h3 project. It is **not** in the current rebuild: `rebuild_env_r6.sh` builds ClimaTimeSteppers,
   pyGIMLi and moose by default (`ENV_REBUILD_R6.md` line 41). Build it from the committed lockfile with
   `jl_locked trixi-framework__Trixi.jl Trixi`.
2. Then add exactly these three direct dependencies to that project's Project.toml `[deps]`:
   `Convex = "f65535da-76fb-5f13-bab9-19810c17039a"`, `ECOS = "e2685f51-7e38-5353-a97d-a921fd2c8199"`,
   `NLsolve = "2774e3e8-f4cf-5e23-947b-6d7e65073b56"` (UUIDs from Trixi's own `[weakdeps]`). Use the manifest entries
   of `spike_g1/perk_env.Manifest.toml` for the 21 added packages, rather than a fresh `Pkg.add`, which would resolve
   against a newer registry. That gives a new committed lockfile: our manifest with Trixi's `path` set to the
   `/tmp/w0708/h3/src/trixi-framework__Trixi.jl` path of the round 3 lockfile. Then `Pkg.instantiate()`, the
   project-hash check (`jl_locked` compares it with the lockfile's; the hash changes, because the project gains three
   deps and our scratch project used a different `[sources]` path, so it has to be recomputed there) and
   `Pkg.precompile()`.
3. That is a prereg-visible environment change: a new lockfile, the round 3 Trixi lockfile kept as the record of
   round 3, and an `ENV_REBUILD` comparison line for the new lockfile.

## Would the 13.5 gate environments be touched?

No version moves, so no existing lockfile entry changes [tested]. The gate runs Julia with StepProbe.jl and no
repository project (`harvest.py` `gate`: `run_probe.jl` / `run_mutants.jl` without `--project`) and Python on venv-py
[record]. Neither reads the Trixi h3 project, so the additions are outside both [record]. The shared depot does gain
new package, artifact and cache directories. Julia never overwrites a cache built for another dependency set, so the
existing caches and the gate's code are unchanged [conjecture: Julia cache-slot behaviour, not tested against the
real depot]. `Pkg.add` also updates the depot's General registry, which matters only to later fresh resolves, never
to a locked `instantiate`. Copying the manifest, as in step 2 above, avoids the registry update [conjecture].
Re-running the gate after the change would confirm all of this cheaply.

## Recommendation

**Feasible for #0. Feasible with "within bound" only for #1.**

- Install: additive, no version moves, prebuilt ECOS binary, about 15 min of extra precompile on this VM.
- Construct: both docs calls work, are deterministic on this VM, and cost about 1 s per construction once compiled
  (38-65 s for the first in a process). The contract rebuilds everything at every `step` call, so a probe process pays
  the compile once and about 1 s per call after that.
- PERK2(6): order 2 holds exactly in the doubles, including every stage-time row, so a VERIFIED order-2 verdict is
  reachable [conjecture for the verdict; the conditions are tested].
- PERK3(8): order 3 (and 2) hold only to rounding, about 2^-55, against the row sums. The stage-time rows are off by
  the same size. The best reachable outcome is COMPUTED-WITHIN-BOUND, never VERIFIED [conjecture for the verdict; the
  residuals are tested].
- Number types: Trixi's own init/step! take non-Float64 states [tested]. The probe's types should go through the 6-
  and 8-stage paths as they did for the 2-stage member in round 4 [conjecture].

Remaining risks, not checked: the coefficients' bytes on another machine or BLAS setting; the incremental precompile
time inside the real depot; and the member channel itself (G1 fix steps 1-2: `MEMBER.txt`, the prereg entry), which
this spike does not touch. A writer still has to construct `semi` from the docs lines inside the adapter, which goes
past the contract's "five inputs" and is exactly what the member channel has to permit.

## Part 2 (2026-12-08): coefficient source, spectrum determinism, versions

Labels as above, plus **[read from source]** = the Trixi source at the record commit (same as [code]).

**Headline: the docs-named members are not fixed objects. Their coefficients depend on the OpenBLAS thread count,
which Julia sets from the CPU count by default. On this VM we found three different PERK2(6) members and three
different PERK3(8) members (BLAS threads 1, 2, 4). Each one is reproducible byte for byte at its own setting.
Part 1's tables are the BLAS = 1 member.** Part 1 ran on 2 CPUs. Since the reboot this VM has 4 CPUs, so the default
is now 2 BLAS threads and the default member differs from part 1's.

Setup. The VM rebooted and the harvest clones were gone, so we cloned https://github.com/trixi-framework/Trixi.jl
into our scratch directory and checked out the record commit. `git rev-parse HEAD` printed
bf8b8f74d37311527e0cd5a83a212543689bb077 and Project.toml line 3 reads `version = "0.18.7-DEV"`. `spike_g1/setup.sh`
now takes the clone path as its argument and reads the scratch directory from `G1_SCRATCH`. We rebuilt the env from
part 1's resolved manifest with no resolve step (`spike_g1/install_pinned.{sh,jl}`): all 276 entries came out equal
to `perk_env.Manifest.toml` (same version and tree hash, none missing, none extra), Julia 1.13.4 from the same
sha256-checked tarball. Wall times on 4 CPUs: the whole install took 24 min 4 s (max RSS 2.0 GB), of which the
locked `instantiate` took 26.0 s, `Pkg.precompile()` 1124.9 s and the first `using Convex, ECOS, NLsolve, Trixi`
9.1 s. The probe environment was neither used nor changed.

Reproduction: `G1_SCRATCH=<dir> setup.sh <clone>`, `install_pinned.sh perk_env.Manifest.toml`, then `spectrum.sh`.
It runs `spectrum.jl` in fresh processes under each variation, then part 1's `construct.jl` and `compare.jl`.

### (a) Where the coefficients come from [read from source; the rounding claims tested]

Both docs calls compute the spectrum the same way, `eig_vals = eigvals(jacobian_ad_forward(semi))`
(methods_PERK2.jl:170, methods_PERK3.jl:167). `filter_eig_vals` (polynomial_optimizer.jl:4-22) then keeps only
eigenvalues with real part < 0, imaginary part > 0 and modulus >= 1e-12. Here that is 199 of 400 in every run.

**Optimiser, both members** (ext/TrixiConvexECOSExt.jl:113-213). The code bisects on dt in [0, tspan length] until
the interval is under 1e-9 (:146-192). At each midpoint, Convex + ECOS minimise max_k |P(dt lambda_k)| over the
filtered spectrum, where P(z) = sum_{j<=p} z^j/j! + sum_{j>p} gamma_j z^j/j!. The Taylor terms up to the consistency
order p are fixed constants added outside the variables (`polynomial_exponential_terms!`, :30-41). They are not
constraints, so the optimiser chooses only the free monomial coefficients gamma: S - p of them, which is 4 for
PERK2(6) (degrees 3-6) and 5 for PERK3(8) (degrees 4-8). Three details matter for determinism:
- The ECOS termination status is never checked. `abs_p = problem.optval` (:178) alone decides the bisection branch
  (:187-191).
- The returned gamma is the solution from the last ECOS solve (:199). That last midpoint may have been on the
  unstable side.
- The returned `dt_opt` is that last midpoint `dt` (:212), not `dtmin`. It is a dyadic number, which is why
  part 1's dt_opt bit patterns end in zeros.

The gammas are divided by factorials (:23-28) before they are returned.

**PERK2(6): closed form after the optimiser.**
- c: `c[k] = cS * (k - 1) / (S - 1)` with cS = 0.5 (methods_PERK2.jl:8-15). The stored c[2..5] are the roundings
  of 1/10, 1/5, 3/10, 2/5, off by 2^-57.3 to 2^-55.3. c[6] = 0.5 is exact.
- a_{i,i-1}: computed from gamma in closed form by `compute_a_coeffs` (:19-30). Each step is a division by the stage
  scaling factor `bS * c` and by the earlier a's. There is no root solve.
- a_matrix: `a_matrix[1, :] = c[3:end]` (:43), then `a_matrix[1, :] -= A` (:60) and `a_matrix[2, :] = A` (:61). So
  the k1 weight is fl(c_i - a_{i,i-1}).
- Order 2 does not depend on the optimiser. b = (1 - bS, 0, ..., 0, bS) = e_S and c_S = 0.5 are constants, so
  b.1 = 1 and b.c = 1/2 hold for any gamma. Optimised values enter order 2 only through the row sum
  r_S = fl(c_S - a_{S,S-1}) + a_{S,S-1}.
- **Tested**: in all three members, every subtraction fl(c_i - a_{i,i-1}) is exact. That follows from Sterbenz's
  lemma, since c_i/2 <= a_{i,i-1} <= 2 c_i holds at every row. So every row sum equals its stored c_i and order 2
  is exact in all three. This is luck of the values, not a guarantee: a member with a_{6,5} < 0.25 could round.
- In the BLAS = 2 member, a_{6,5} = 0.5034, so the k1 weight of stage 6 is negative (-0.0034). PERK2 has no
  nonnegativity check, unlike PERK3 (TrixiNLsolveExt.jl:111-113).

**PERK3(8): an optimiser, then a root solve.**
- c: closed form, `c[i] = cS2 * (i - 1) / (S - 3)` for i = 2..6 (rounded: 0.2, 0.4, 0.6, 0.8; c[6] = 1.0 exact),
  with c[7] = 1 and c[8] = 0.5 (methods_PERK3.jl:9-23, cS2 = 1.0).
- a_{i,i-1}, i = 3..8: from `nlsolve` (TrixiNLsolveExt.jl:76-126) with trust region, `ftol = 4e-16`,
  `xtol = 1e-13`, from a seeded random start (`StableRNG(555)`, :93-99). It restarts until every a >= 0 and every
  c_i - a >= 0 (:111-121). The 6 equations (:30-70) are: 5 that match the stability polynomial's free monomials to
  ECOS's gamma, and the order-3 condition `1 - 4 a_{8,7} - a_{7,6} = 0` (:68-69).
- **So the one order-3 condition that involves optimised values is an equation in a floating-point root solve. It
  holds only to the solver's tolerance, not by construction.** The other conditions hold by construction:
  - b = (1/6, 0, ..., 0, 1/6, 2/3) is fixed in the update (methods_PERK3.jl:272-279).
  - With c7 = 1 and c8 = 1/2, b.1 = 1, b.c = 1/6 + 1/3 = 1/2 and b.c^2 = 1/6 + 1/6 = 1/3 hold for any solver output.
  - b.(A c) = (a_{7,6} c_6 + 4 a_{8,7} c_7)/6 = (a_{7,6} + 4 a_{8,7})/6 because c_1 = 0 and c_6 = c_7 = 1. That is
    exactly the NLsolve equation.
- a_matrix: `a_matrix[1, :] = c[3:end]`, `-= a_unknown`, `a_matrix[2, :] = a_unknown` (methods_PERK3.jl:59-62).
- **The rounding subtraction is fl(c_i - a_{i,i-1}) in `a_matrix[1, :] -= a_unknown` (line 61).** Sterbenz does
  not apply at any row (a_{i,i-1} < c_i/2), so each row rounds or not by chance. Its error is exactly
  r_i - c_i, the row-sum residual part 1 saw. The products in the stored c also round, but they never enter the
  row consistency, which compares against the stored double.
- Which rows matter. The autonomous order-3 conditions are b.r = 1/2, b.r^2 = 1/3 and
  b.(A r) = (a_{7,6} r_6 + 4 a_{8,7} r_7)/6 = 1/6. They read only rows 6, 7 and 8. Errors in rows 3-5 never reach
  order 3.

Per member [tested, exact rationals of the stored doubles, `trace.txt` from `spectrum.jl`]:

| BLAS threads | rows where fl(c_i - a_{i,i-1}) rounds (log2 of error) | NLsolve eq. 1 - 4a87 - a76 | order-<=3 conditions, stored c | order-<=3 conditions, row sums (autonomous) |
|---|---|---|---|---|
| 1 (part 1's member) | 3 (-56), 4 (-55), 6 (-55), 8 (-55) | 0 | all 0 | b.r - 1/2 = b.r^2 - 1/3 = 2^-55.6, b.(A r) - 1/6 = -2^-59.6 |
| 2 (default on this 4-CPU VM) | 3 (-56), 4 (-56), 5 (-54) | 0 | all 0 | **all 0**: the method is exactly order 3 in the doubles |
| 4 | 4 (-55), 5 (-55), 7 (-54), 8 (-55) | **2^-54** | **b.(A c) - 1/6 = -2^-56.6** | b.r - 1/2 = -2^-56.6, b.r^2 - 1/3 = 2^-109.6, b.(A r) - 1/6 = -2^-58.6 |

The full set of order-3 conditions for y' = f(t, y) with time nodes c and row sums r includes b.r, b.r^2 and
b.(A r), which read only A and b. **So no choice of c fixes the BLAS = 1 or BLAS = 4 member.** With the stored c,
the c-only conditions are exact for BLAS = 1, but the autonomous ones stay about 2^-55 off. Taking c := r makes c and
r agree but leaves the same autonomous residuals. For BLAS = 4, even the stored-c condition b.(A c) misses, because
NLsolve stopped 2^-54 short on its own order-3 equation. Only the BLAS = 2 member has every subtraction in rows 6-8
exact and the NLsolve equation exactly 0, so all eight conditions are exact with either c. That is luck, not
construction. **Consequence for part 1's conjecture:** the reachable PERK3 outcome (VERIFIED at order 3 vs
COMPUTED-WITHIN-BOUND) depends on which member a run gets [conjecture for the verdicts; the residuals are tested].
PERK2's order 2 is exact in all three members.

### (b) Spectrum determinism [tested]

`spectrum.jl` builds the tutorial `semi`, computes `J = jacobian_ad_forward(semi)` and `eigvals(J)` as the
constructors do, constructs both members from `semi`, and also constructs them from its own eigenvalues. In every
run the two constructions were `isequal`, which ties each member to that process's spectrum. Every run was a fresh
process. The first six rows below ran in two complete passes of `spectrum.sh`, with identical results. BLAS 4 ran
once, in the second pass, which also ran BLAS 1 a third time with the same bytes. Comparisons are
against the run with no thread settings ("default": `Threads.nthreads()` = 1, `BLAS.get_num_threads()` = 2,
OpenBLAS 0.3.30 ILP64 through libblastrampoline, Intel Xeon @ 2.20 GHz, 4 CPUs):

| variation | J (400 x 400) | eigenvalues (400) | PERK2(6) coefficients (18 doubles) | PERK3(8) coefficients (21 doubles) |
|---|---|---|---|---|
| default, second fresh process | identical | identical | identical | identical |
| `JULIA_NUM_THREADS=1` | identical | identical | identical | identical |
| `JULIA_NUM_THREADS=4` | identical | identical | identical | identical |
| BLAS threads 1 | identical | **all 400 differ, max abs 1.02e-11** | **9 differ, max abs 0.0925** | **13 differ, max abs 2.04e-7** |
| BLAS threads 1 + `JULIA_NUM_THREADS=4` | identical | same bytes as BLAS 1 | same as BLAS 1 | same as BLAS 1 |
| BLAS threads 4 | identical | **all 400 differ, max abs 1.10e-11** | **9 differ, max abs 0.0494** | **13 differ, max abs 4.81e-7** |
| BLAS 4 vs BLAS 1 | identical | all differ, max abs 1.01e-11 | 9 differ, max abs 0.0430 | 12 differ, max abs 2.77e-7 |

(Coefficient vectors: a_matrix, c, and the Float64 fields: b1, bS, cS and dt_opt for PERK2, dt_opt for PERK3. The
differing entries are all 8 or 12 a_matrix entries plus dt_opt, except that PERK3's dt_opt agrees between BLAS 1 and
BLAS 4. The eigenvalue differences are the same max when both lists are sorted, so this is not only a reordering. The
largest |lambda| is about 965, so 1e-11 is about 1e-14 relative.)

- **The Jacobian is bitwise stable** under every variation, including Julia threads 4, where Trixi's `@threaded`
  loops run in parallel. It is the LAPACK eigensolver under multithreaded OpenBLAS that changes the last bits of
  the spectrum.
- **The optimiser amplifies those 1e-14 relative changes into large coefficient changes.** PERK2's dt_opt is
  0.0062179 with BLAS 1, 0.0039062 (just under 2^-8) with BLAS 2 and 0.0052984 with BLAS 4. Its a_{i,i-1} move by up
  to 0.09 on values of 0.12-0.5. Two plausible causes:
  - Part of this is bisection branches flipping: ECOS's `optval` sits near 1 at the optimal dt, and its status is
    not checked [read from source].
  - Part is a flat minimax optimum, so gamma is not unique [conjecture].

  PERK3 moves less (a changes up to 5e-7, dt_opt changes at about 2e-9), but enough to change which rows round, per
  the table in (a).
- `JULIA_NUM_THREADS` alone changes nothing. Our probe launcher sets `JULIA_NUM_THREADS=1` and no BLAS variable
  (`benchmark/stepmap/population_r4.py:774`) [record]. So under the probe, the BLAS thread count comes from Julia's
  default, `max(1, Sys.EFFECTIVE_CPU_THREADS ÷ 2)` (LinearAlgebra.jl:904 in the 1.13.4 stdlib), unless
  `OPENBLAS_NUM_THREADS`, `GOTO_NUM_THREADS` or `OMP_NUM_THREADS` is set (:900). In practice, the member a probe
  run gets depends on the machine's CPU count [read from source]. Part 1's 2-CPU VM gives 1 BLAS thread, which
  matches its table: our BLAS = 1 run reproduces every value in part 1's two coefficient tables, and the shortest
  round-trip decimals match. Part 1's `coefficients.txt` sha256 (e2304b98...) differs from today's default run of
  part 1's own `construct.jl` (27e2c15f6132b9b3e54e16ea362ffae15bc8f43fd3ce1da049347ab5d214a555), as expected.
- **Plainly: `PairedExplicitRK2(6, tspan, semi)` and `PairedExplicitRK3(8, tspan, semi)` do not name one fixed
  method each.** They name a function of the BLAS thread count, and almost certainly also of the OpenBLAS build and
  the CPU kernel it picks [conjecture: not tested across machines]. A fixed member needs the BLAS thread count (and
  the OpenBLAS version) pinned, or the coefficient bytes frozen into the member record. The member channel should
  record the coefficients, not only the constructor call.
- Wall times: each `spectrum.jl` run took 64-86 s, with one outlier of 264 s (a BLAS 1 repeat; probably load from another job on
  the VM, not checked). In the first default run, `jacobian_ad_forward` took 8.1 s, `eigvals` 1.7 s, the first PERK2
  33.4 s and the first PERK3 16.1 s. Part 1's `construct.jl` took 73-100 s. Each full `spectrum.sh` pass took about
  10-15 min.

### (c) Versions [record for ours; read from source for the docs build; differences partly conjecture]

Our scratch env pins (`spike_g1/perk_env.Manifest.toml`, verified equal after today's rebuild): Julia 1.13.4; Trixi
0.18.7-DEV at the record commit (path source); Convex 0.16.7, ECOS 1.2.0, ECOS_jll 200.0.801+0, NLsolve 5.0.2,
NLSolversBase 8.0.1, LineSearches 7.8.2, MathOptInterface 1.56.1, MutableArithmetics 1.9.5, FiniteDiff 2.33.0;
ForwardDiff 1.5.0, ADTypes 1.24.0, DifferentiationInterface 0.7.22, StableRNGs 1.1.0, Polyester 0.7.19, DiffEqBase
7.23.0, SciMLBase 3.58.0; stdlibs LinearAlgebra 1.13.0, OpenBLAS_jll 0.3.30+1, libblastrampoline_jll 5.15.0+0.

The docs tutorial's build environment, from the record commit:
- **There is no docs Manifest.** `docs/` has only `Project.toml`, and `.gitignore` line 14 ignores
  `**/Manifest.toml`. `git ls-files` lists no manifest anywhere.
- `docs/Project.toml` gives compat ranges only: Convex "0.16", ECOS "1.1.2" (meaning [1.1.2, 2)), NLsolve "4.5.1, 5",
  ForwardDiff "0.10, 1", ADTypes "1.16", julia "1.10". Trixi's own Project.toml has the same ranges for Convex,
  ECOS and NLsolve, plus StableRNGs "1.0.2", Polyester "=0.7.16, 0.7.18" and ForwardDiff "0.10.38, 1".
- The docs workflow (`.github/workflows/Documenter.yml`) runs on `ubuntu-latest` with `julia-actions/setup-julia`,
  version '1.10' (the newest 1.10.x at build time). It then runs
  `Pkg.develop(PackageSpec(path=pwd())); Pkg.instantiate()` in `docs/`, which is a fresh resolve against the
  registry on the day of the build, and `docs/make.jl`.

Match or not:
- Our pins satisfy every docs compat bound. So the docs build could have resolved the same versions of the Julia
  packages, but nothing records what it did resolve [read from source].
- **Julia differs for certain: 1.13.4 here vs 1.10.x there.** That brings different stdlibs: LinearAlgebra, and the
  OpenBLAS_jll bundled with 1.10 (an older 0.3.2x series), against 0.3.30 here [conjecture on the exact 1.10
  OpenBLAS version; not checked].
- The GitHub runner's CPU count, and so its default BLAS thread count, is also unknown to us [conjecture].
- By (b), both differences are enough to change the coefficients. So the tutorial output on the published docs page
  almost certainly shows a different member from any of our three [conjecture].
- The docs page prints the constructed `ode_algorithm` (Documenter `@example` blocks at time_integration.md:162-166
  and 190-193). Its coefficients and the docs build's CI log (with the resolved versions) are online, but we did not
  fetch them: this task allowed network access only for Julia packages and the clone.

### What changes in part 1's conclusions

- Part 1's "Deterministic on this VM" holds only at a fixed BLAS thread count. Part 1's "Remaining risks: the
  coefficients' bytes on another ... BLAS setting" is now tested and real.
- **#0 (PERK2(6)) is still feasible:** order 2 is exact in all three members we built, by Sterbenz at every row
  [tested]. But which member counts has to be fixed by recording its coefficients.
- **#1 (PERK3(8)): the reachable outcome depends on the member.** The BLAS 2 member is exactly order 3 in the
  doubles. The BLAS 1 member (part 1's) and the BLAS 4 member are order 3 only to about 2^-55. For BLAS 4 this is
  true even with the stored c [tested residuals; conjecture for the verdicts].
- Before any prereg entry names these members, it has to say how the member is fixed: frozen coefficient bytes in
  `MEMBER.txt`, or a pinned BLAS thread count, OpenBLAS version and CPU class.
