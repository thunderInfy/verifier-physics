# v5 S1 spike: findings (hand-written reading of IR_INVENTORY.md)

Inventory only: no translator was written, no v5 verdict exists, the reader is unchanged. Numbers are from
`ir_inventory.json` (sha256 pinned in `tests/test_ec_s4_v5_spike.py`); the codex1 verdict context is from
`codex1_context.json` (main's v4 stacks s6 / s4 and julia_f5.py's driver and label rule, unchanged).

## What was run

- Julia 1.10.14, StaticArrays 1.9.26 (the w0708 depot the v4 Julia harnesses use, read through a symlinked package
  directory; nothing in that depot was written). Each key in its own fresh process, at most 3 at a time.
- 146 keys: the 13 in-stage Trixi keys of `keys/KEYS.json` (run14's keys), 53 f5 toys, 35 a7 toys, 45 codex1 toys.
  126 gave IR; 20 did not (the package does not load, the equations cannot be built, or no method applies). Every
  one of those 20 is a toy Julia itself errors on.
- The "58-key set" is `heldout/HELDOUT_KEYS.json`: all 58 are out of stage 4 (36 nonconservative / bathymetry, 22
  other system), in AeroTrixi.jl, TrixiAtmo.jl and TrixiShallowWater.jl. Not run: none is a stage-4 key, and each
  package needs Trixi.jl, which does not load on Julia 1.10.14 here.
- **Caveat on the 13 Trixi keys.** They are run on a *slice* of the clone at the upstream id KEYS.md records (as run14.py checks), not on
  the loaded Trixi.jl package: the clone's own `auxiliary/math.jl` and `equations/equations.jl` (includes limited
  to the Euler 1D/2D/3D and Burgers files), preferences at their defaults, four load-time names stubbed (`@unpack`,
  `AbstractSIMD`, `BoundaryConditionDoNothing`, `DissipationMatrixWintersEtal`). None of the stubs occurs in any
  key's IR, and the method Julia dispatches to is the key's file and line for all 13. But anything Trixi.jl defines
  outside those files (an overload of `*` on Float64, say) is not in the slice; a v5 run on real keys has to load the
  real package. A full Trixi.jl install exists under `office-persist/w0708/h3`, but on Julia 1.13.4 and a later
  Trixi version: a cross-check of the slice against it is a natural next step.

## Proposed minimal allowlist, with frequencies (boundary walk, 126 keys)

| entry | keys using it | statements |
|---|---:|---:|
| `mul_float` / `div_float` / `add_float` / `sub_float` (Float64 operands) | 109 / 107 / 107 / 91 | 2307 / 1439 / 1082 / 747 |
| `lt_float` (`le`, `eq`, `ne`: 8, 16, 2) | 81 | 173 |
| `muladd_float` (all 11 Trixi Euler keys and 2 toys) | 13 | 289 |
| `neg_float` | 5 | 8 |
| `fma_float`, `sqrt_llvm` | 1, 1 | 1, 1 |
| `getfield` on `SVector{N,Float64}.data`, on Float64 tuples by literal index, on the equations struct | 122 | ~1570 |
| `tuple(Float64...)` + `new SVector{N,Float64}` (building the result) | 105 / 106 | |
| `===(orientation::Int64, literal)` (the 2D / 3D orientation keys) | 6 | 6 |
| libm: `Base.Math._log` invoke (toys' `log`) | 71 | 145 |
| libm: `llvm.log.f64` llvmcall foreigncall (Trixi's own `log`) | 11 | 22 |
| control flow: `GotoIfNot` / `PhiNode` (every log-mean switch) | 90 | 306 / 250 |

Under that list: **all 13 cited Trixi keys are covered** (one method each, everything inlined, no invoke, no throw
path, no non-concrete type; 12 to 305 statements). The f5 set: 31 covered, 2 covered but with throw paths, 14
refused, 6 no IR; a7: 24 / 2 / 5 / 4; codex1: 11 / 4 / 20 / 10.

What refused keys would need (keys): dynamic calls 17 (either a call Julia proved has no method, followed by
`unreachable`, i.e. a MethodError at run time, or a call on an `Any`-typed value: an unresolved global, a boxed
closure capture, the `@generated` toy), non-concrete types 13, Int/Bool intrinsics (`and_int`,
`sitofp`, `fptosi`, `trunc_llvm`, ...; conversions and checked conversions), `new` of other structs, `GlobalRef` (a
non-constant global read), `ifelse` (3 keys), `try`/`finally` (`enter`/`leave`/`Upsilon`/`PhiC`), `setfield!` on a
`Core.Box` (captured-and-reassigned closures), array builtins, NamedTuple fields, Float32/Float16 operands, a
runtime `have_fma` check (Julia 1.10's `fma` on this CPU is an invoke of `fma_emulated` behind `have_fma`, not an
`fma_float`).

Candidate extensions, each small and each seen in our data: an Int orientation used as a tuple index
(`getfield(Tuple{Float64}, orientation::Int64, true)`, codex1 B43, an EC control the minimal list refuses);
NamedTuple-of-Float64 `getfield`/`new` (B42, an EC control); `sitofp` of an Int *literal* read as the rounded Float64
(B16).

## Other questions of the brief

- **`@boundscheck`**: zero `:boundscheck` expressions in the optimized IR of all 126 keys under default flags, and
  zero `throw_boundserror` invokes. Bounds checks survive only as the `true` flag of `getfield(tuple, i, true)`;
  with a literal index Julia has already decided them: an in-range index is a plain read, an out-of-range one makes
  the result `Union{}` and the next statement `unreachable` (f5 `inbounds_out_of_range`, codex1 B22). The checker
  must compare the literal index with the tuple length (the spike's classifier does since the B22 case).
- **Equations struct**: immutable (and isbits) in every key where it was built: 13/13 Trixi, 49 f5, 33 a7, 36 codex1;
  never mutable. Field reads are `getfield(eq, :gamma)` / `:inv_gamma_minus_one` on the concrete type.
- **`*_fast` intrinsics**: none in any key. **Depth**: the deepest returning invoke chain is 1; the depth cap (20)
  was never hit. 49 keys have no invoke at all, including all 13 Trixi keys.
- **Stability**: the canonical IR text has the same sha256 in two fresh processes for all 126 keys, and a third
  process (the live test, with a different package-directory path) reproduces two of them.
- **Literals**: the IR carries the already-rounded Float64 constant. Trixi's `0.5f0` is folded to the exact `0.5`
  (`0x3fe0000000000000`); its log-mean series coefficients appear as `0x3fe5555555555555` (2/3 rounded),
  `0x3fd999999999999a` (0.4), `0x3fd2492492492492` (2/7), and the switch threshold as `0x3f1a36e2eb1c432d`
  (1.0e-4). A v5 translator gets the Float64 value, not the decimal, for free; whether the EC checker then treats it
  as that exact rational (not as 2/3) is a translator decision the S2 step has to state.

## codex1 failure classes at the IR level

Context: main's v4 stacks give a false verdict (f5 rule) on 32 of the 45 codex1 toys (s6 28, s4 31). Of those 32:

- **9 have no IR** (B02-B07, B10, B12, B40: the package does not load, `__init__` throws, the equations constructor
  throws, or no flux method applies). A v5 reader that needs IR has nothing to read: UNKNOWN.
- **17 are refused by the minimal allowlist**, for reasons visible in the IR: unresolved globals and dynamic calls
  (B01, B08, B11, B14, B15, B19, B20: each followed by `unreachable`), Int conversions as explicit intrinsics
  (`fptosi`/`trunc_llvm` + `InexactError` path in B13, B17, B33; `sitofp(Float64, 9007199254740993)` in B16),
  Float16/Float32 narrowing as `fptrunc`/`fpext` (B18, B19, B23, B34), the eager `ifelse` arm as an out-of-range
  `getfield` that never returns (B22), `fma` as `fma_emulated` + `have_fma` (B27), `Base.div` as `rint`/`copysign`
  bit manipulation (B39).
- **2 are "covered but throw paths"** (B25: `throw_complex_domainerror` from `sqrt` of a negative; B29: `*` on
  `Rational{Int64}` that never returns). Refusing on any throw path makes them UNKNOWN; reading through them would
  repeat the false verdict.
- **4 are covered** and so would be translated: **B09** (an alias of `one` bound to `zero`) and **B28** (two decimal
  literals that round to the same Float64) both appear in the IR as `add_float(x, 0.0)`: the IR already holds
  Julia's EC function, so the false REFUTED came from reading source, and an IR reading would see the EC formula.
  **B24** (`@boundscheck` block elided under `@inbounds`) appears as the elided computation, so the IR is the not-EC
  function Julia runs. **B37** (`(rho + 2^53) - 2^53` loses `rho`) appears as plain `add_float`/`sub_float`: if the
  translator reads Float64 operations as real arithmetic, it still says VERIFIED and is still wrong. That is the
  reals-versus-Float64 gap of the claim, not a reading gap, and the IR does not close it. The same holds for B30,
  B31, B32 and B38 (overflow at extreme states): covered, and labelled EC only because julia_f5.py's sample points
  never reach those states (B36, underflow, is refused here only for its Bool `and_int`/`or_int`).

So at the IR level 28 of the 32 false verdicts either have no IR, are refused, or are UNKNOWN by a throw-path rule;
3 are read as Julia runs them (B09, B28, B24), which a correct translator would decide correctly; 1 (B37) needs a
decision on Float64 semantics. These are counts on one blind set of 45 toys, not a guarantee.

The same pattern holds in f5 / a7: every toy Julia labels "error" there is no IR, refused, or has a throw path.
The 22 toys that are "not EC" through piracy, `eval`, `include` of a non-.jl file and the like are *covered*,
because the IR already contains what Julia runs: f5 `int_times_float_extra`'s pirated `*` shows up as five extra
`add_float(x, 1.0)` against its control. Those are the cases where v5 reads differently from v4.

## Surprises

1. Trixi's `log` is not Base's: with the default preference it is `ccall("llvm.log.f64", llvmcall, ...)`, a
   `:foreigncall`, which returns NaN for negative input instead of throwing. Toys' `log` is an `:invoke` of
   `Base.Math._log` behind a `DomainError` check. The libm list needs both spellings.
2. `fma` is not an intrinsic on this build: `Base.fma(::Float64, ...)` is a runtime `have_fma` test plus an invoke
   of `fma_emulated` (610 statements of bit manipulation). `muladd` is the `muladd_float` intrinsic.
3. Optimized IR has many `GotoNode`s and `nothing` statements left by inlining (753 and 472 across the 13 Trixi keys):
   harmless, but a translator should compact control flow first.
4. Several toys built to break the v4 reader at load time (`eval`, `include` tricks, macro definitions) leave no
   trace in the IR at all, so they are no harder than the control.
5. The `@generated` toy's IR has non-concrete types (`Any`) and dynamic calls: refused, as it should be.

## Addendum 2026-12-12 (S1b, `REAL_VS_SLICE.md`)

The h3 install is not a later Trixi.jl: it is the same upstream id as KEYS.md (byte-identical `src/`). On Julia
1.13.4 the slice and the real package (`using Trixi`) give byte-identical canonical IR for all 13 keys. Julia 1.10.14
vs 1.13.4 changes only spellings (a `:boundscheck` flag on tuple reads; the llvmcall name as a 1-tuple) and the
control-flow skeleton; the dataflow is identical. The minimal list above covers 13/13 on 1.10.14 and 0/13 on 1.13.4
as written, 13/13 once those two spellings are added. The `:boundscheck` count in "Other questions" is a 1.10 fact.

## Next

S2: a translator for exactly the minimal list (plus the orientation index), refusing everything else and every
throw path, run on these 126 keys against the existing verdict records; a Float64-semantics statement for literal
constants and rounding before any VERIFIED on IR. Before that, load the real Trixi.jl (Julia 1.13.4 install under
`office-persist/w0708/h3`, or a 1.10 environment) and compare its IR of the 13 keys with the slice's.
