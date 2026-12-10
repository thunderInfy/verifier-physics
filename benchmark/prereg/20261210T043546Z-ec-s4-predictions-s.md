- 2026-12-10 PREREG EC S4 PREDICTIONS AND AMENDMENT S (M7 step 2; sha256 2012e2c5fde0edce72e045ed74bf3a197b9ebdfa7c37ec751048dd9361f28140), registered before any flux body is read
  # EC stage 4, M7 step 2: predictions (CEO) and amendment S (reading of whole-file arithmetic macros)

  Written 2026-12-10 from `benchmark/ec_s4/keys/KEYS.md` and the stage 4 prereg (sections M and N) only. Nobody on the
  team has read the body of a harvested flux. One input is prior knowledge, not taken from the clones: Trixi.jl wraps
  its equations source files in a file-level `@muladd begin ... end` block (FMA opt-in). This has not been checked in
  the clones; the reader will check it.

  ## P0. Disclosures
  - The bathymetry count (M3: "predicted in M7 step 2, before any body is read") is not predicted blind: KEYS.md
    already shows 2 (both empty stubs in `numerical_fluxes.jl`). Recorded as seen, ungraded. Lesson for later
    preregistrations: a count that step 1 computes cannot be predicted in step 2.
  - The 4 flexi routines stay "system undetermined" as listed (M1 makes citations prose). Changing that rule after
    seeing the list would be a post-hoc rule change.

  ## S. Amendment to N3, registered before any body is read
  Written knowing that the primary reading (N3 as committed) probably refuses every key (P1). S is reported in its own
  table and never replaces the primary.
  - S1. Closed list. Under S, exactly `@muladd` and `@fastmath` are read as annotation, and only when the macro wraps
    the whole file: a top-level `begin ... end` that is the file's body. Any other macro, and any arithmetic macro on a
    function or expression, is refused as in N3. Verdicts carry `[macro:muladd]` or `[macro:fastmath]`, separately.
  - S2. Why this is sound: muladd(a, b, c) is a*b + c in the reals, and fastmath's rewrites (reassociation,
    x/y -> x*(1/y), the *_fast functions) are identities of real arithmetic; its no-NaN/Inf assumptions are irrelevant
    on the domain rho, p > 0. Both change floating-point rounding only, and M5 already says VERIFIED concerns the formula
    the text encodes, not float64 behaviour.
  - S3. Per file. S applies to each file the reader reads (the flux's file and any helper's file, for example wherever
    `ln_mean` lives), each judged by its own top level.
  - S4. Enclosing scope is a requirement. The reader parses the whole file, not the function text, and records the
    enclosing macros of every function it reads. Unit test (with the reader): a toy file wrapped in
    `@muladd begin ... end` gives 'arithmetic macro' under the primary and `[macro:muladd]` under S.
  - S5. Refusal order. When several refusal reasons apply, the scope-level macro check runs first. So under the primary
    the reason is determined, and under S the next check in reader order supplies the reason.
  - S6. Grading. P1 is graded on the primary. P3 is graded on S, or on the primary if P1 is false. Never both: if P1 is
    false, S and the primary coincide, the report says S's table equals the primary's, and it is not counted twice.

  ## P1. File-level @muladd (graded on the primary)
  - P(every one of the 13 in-stage keys lies in a file wrapped by a file-level `@muladd` (or `@fastmath`) block, so
    the primary gives 13/13 UNKNOWN 'arithmetic macro') = 0.85.
  - This would be a correct outcome under the prereg, not a reader fault: the primary rule refuses arithmetic macros.

  ## P3. Per-key predictions (graded on S, or on the primary if P1 is false)
  V = VERIFIED ([helper:math] for Euler; Burgers expected to need no helper), U = UNKNOWN, R = REFUTED.
  A key is a hit if its verdict has the largest predicted probability.

  | # | key (KEYS.md) | V | U | R | main risk |
  |---|---|---|---|---|---|
  | 1 | compressible_euler_1d.jl:379 flux_chandrashekar, orientation | 0.70 | 0.28 | 0.02 | equation parameter fields (e.g. a stored 1/(gamma-1)); cons2prim surface |
  | 2 | compressible_euler_1d.jl:422 flux_ranocha, orientation | 0.72 | 0.26 | 0.02 | same |
  | 3 | compressible_euler_1d.jl:454 flux_ranocha, normal | 0.70 | 0.28 | 0.02 | same, plus normal handling |
  | 4 | compressible_euler_2d.jl:608 flux_chandrashekar, orientation | 0.68 | 0.30 | 0.02 | same |
  | 5 | compressible_euler_2d.jl:648 flux_chandrashekar, normal | 0.68 | 0.30 | 0.02 | same |
  | 6 | compressible_euler_2d.jl:695 flux_ranocha, orientation | 0.70 | 0.28 | 0.02 | same |
  | 7 | compressible_euler_2d.jl:733 flux_ranocha, normal | 0.70 | 0.28 | 0.02 | same |
  | 8 | compressible_euler_3d.jl:649 flux_chandrashekar, orientation | 0.68 | 0.30 | 0.02 | same |
  | 9 | compressible_euler_3d.jl:701 flux_chandrashekar, normal | 0.68 | 0.30 | 0.02 | same |
  | 10 | compressible_euler_3d.jl:754 flux_ranocha, orientation | 0.70 | 0.28 | 0.02 | same |
  | 11 | compressible_euler_3d.jl:803 flux_ranocha, normal | 0.70 | 0.28 | 0.02 | same |
  | 12 | inviscid_burgers_1d.jl:117 flux_ec, orientation | 0.95 | 0.05 | 0.00 | expected polynomial (u_L^2 + u_L u_R + u_R^2)/6 |
  | 13 | inviscid_burgers_1d.jl:127 flux_ec, normal | 0.93 | 0.07 | 0.00 | a 1D normal is a scalar factor |

  - The Euler U risk is one shared reader-surface risk, not 11 independent ones. Expected shape: most Euler keys
    VERIFIED, or most UNKNOWN for the same reason.
  - Most likely Euler refusal reason, if any: 'external call' (equation-struct parameter fields, or helpers such as
    cons2prim defined in another file) ahead of 'denominator sign'.

  ## Reported, not graded
  - Symmetry: symmetric for all 13, P = 0.95.
  - M4 (source v against the M3 v): no finding beyond a positive affine change for Euler and Burgers, P = 0.85.
  - M5: Trixi's `ln_mean` uses a short series near x = y; a measured series-error finding is recorded, P = 0.9.
  - A certified REFUTED on any key: P = 0.05 overall. If one occurs, M8 applies: suspect our M3 pair or the reader first.
