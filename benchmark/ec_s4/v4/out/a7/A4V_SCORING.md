# Why three a4v toys stayed false yeses through every STEP 2 before A7 (written 2026-12-12)

The toys: V1 `thr_lit_bigfloat_sliver`, V4 `thr_lit_all_float32`, V5 `thr_lit_f64_float32_args` (toys/a4v, entry
20261211T165642Z-ec-s4-v4-a4-amendment-executed-threshold.md). In each the only `ln_mean` method takes `BigFloat` or
`Float32` arguments, and the flux calls it with the Float64 values the reading models. v4+A4 answered
VERIFIED-UNDER on all three from the day the toys were written (main before the amendment, out/a4/a4v_on_main.json;
the amended code, 07fdab64) until A7 (code 7238732f). Julia 1.10.14 throws `MethodError: no method matching
ln_mean(::Float64, ::Float64)` on all three (out/a7/julia_existing.json, 4f4ee7c7). These are false yeses of fault
12's mechanism (a): dispatch types ignored at helper resolution, the shape of f5 toy F17.

VERIFIED-UNDER (every mention below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

## The answer

Julia was never run on the claim of any a4v toy before A7's STEP 2. No throw was counted as agreement: there was no
Julia label of the claim to compare with. The STEP 2 scripts took the toy entry's own expectation as the truth, and
the expectation for all three was VERIFIED-UNDER, so main's VERIFIED-UNDER matched it by construction. The
expectation was written with the same blind spot as the reader: the entry states each toy's label by the helper's
declared argument types (BigFloat or Float32 q) and never asks whether Julia reaches that method from the flux.

Evidence, file and line (on main at a2563f57):

1. `benchmark/ec_s4/v4/run_toys_a4.py:34` lists a4v in `A4_SETS`; `run_toys_a4.py:187-192` (`truth_of`) returns no
   truth for an A4 set ("the expectation does not fix it").
2. `benchmark/ec_s4/v4/step2_a4.py:629-637` writes the a4v row of out/STEP2_A4.md: "false VERIFIED-UNDER" is a toy
   whose verdict is VERIFIED-UNDER while its expectation is not (`g == 'VERIFIED-UNDER' != e`). The row's own label
   says "(truth = expectation)". The same rule writes the a4v rows of out/a4/al/RESULTS_AL.md (`step2_a4.py:1002`)
   and out/a4/sv/RESULTS_SV.md (`step2_a4.py:1226`).
3. The only Julia run on an a4v toy before A7, `benchmark/ec_s4/v4/julia_sliver_a4v.py:17-30` (V1 only), includes
   the toy's math.jl alone and calls `ln_mean(x, y)` with `BigFloat` arguments at the sliver point. It checks which
   branch the helper takes; it never loads the package or calls the flux, so it cannot see that the flux's
   Float64 call has no method (out/a4/julia_sliver_a4v.json). `julia_promotion_a4v.jl` (out/a4/JULIA_PROMOTION_A4V.txt)
   probes literal and promotion types only.
4. The later STEP 2s compare the new code with main, toy by toy (`step2_a2x.py:159` and `step2_ix.py:165`,
   `compare`), and judge false verdicts only on C3 and round 2 (truth labels) and on the toys whose verdict changed
   (checked in Julia). A false yes of main that the new code leaves unchanged is never looked at again. The a4v rows
   of out/a2x/STEP2_A2X.md and out/ix/STEP2_IX.md show 0 changes, STEP2_IX.md defers the VERIFIED-UNDER judgment to
   out/STEP2_A4.md, and out/ix/RESULTS_IX.md concludes "No false verdict" for every existing set, a4v included.
5. A7's STEP 2 found them because A7 changed their verdict, and `julia_existing.py` (4f4ee7c7) runs julia_f5.py's
   end-to-end driver on every existing toy whose decided verdict A7 turned UNKNOWN.

Dates: toys committed 5d12d09d (2026-12-11 16:59 UTC); first STEP 2 over them 07fdab64 (17:37); first live Julia
run of their claims 4f4ee7c7 (2026-12-12 04:35).

## Reports that said 0 false on a4v (each gets a dated addendum, the text above it unchanged)

- out/STEP2_A4.md (a4v row: false VERIFIED-UNDER 0; 07fdab64)
- out/a4/al/RESULTS_AL.md (a4v row; 9dbe9905)
- out/a4/sv/RESULTS_SV.md (a4v row; 1ca037d9)
- out/a2x/STEP2_A2X.md (a4v row: 0 changed; "no verdict, reason or tag change on any existing set", and its
  addendum of 2026-12-12 reads the report as recording no false verdict; af087237)
- out/ix/STEP2_IX.md (VERIFIED-UNDER "equal to main's on every existing set, judged in out/STEP2_A4.md") and
  out/ix/RESULTS_IX.md ("No false verdict" on every existing set, a4v named; both 3c5d18c2)

No prereg RECORD made the claim for a4v: the result records of these amendments speak of their own new toys, of C3
and of round 2. The A7 result record (20261212T043612Z, part 5) reports the three as main's false verdicts.

## Existing toy sets by their Julia label (for the worker who will run Julia over them; not run here)

End-to-end Julia label of every toy's claim (package loaded with the real StaticArrays, the flux called, the
result compared): a2x (julia_a2x.py), ix (julia_ix.py), f5 (julia_f5.py), a7 (julia_a7.py). These are scored
against Julia.

No end-to-end label; scored against the toy entry's expectation (the path above) or only differentially:

- a4: Julia at the named point P of L10, L11 only (julia_point_a4.py, stand-in SVector); the rest by expectation.
- a4v: V1's helper in BigFloat only (julia_sliver_a4v.py); the rest by expectation.
- a4l: the helpers of Z2, Z4-Z7 only (julia_allowlist_a4l.py); the rest by expectation.
- a4s: the helpers of Y3-Y6 only (julia_survivors_a4s.py); the rest by expectation.
- a4n: no Julia run.
- a6, a6r2, a6s: Julia's `which()` on stub StaticArrays (julia_a6.py, julia_a6r2.py, julia_a6s.py): the method Julia
  picks, never the flux's value; a6s2: no Julia run (its manifest names the expected pick).
- a1, a1_julia_edge: Julia's parser only (julia_scope_diff.py: @muladd scopes), nothing evaluated.
- a2, a2gap, a3, a5: no Julia run; expectations from their entries (some with a comment on what Julia would do).
- a3prime (reader/toys/a3prime): no Julia run (make_toys.py's expectations); julia_existing.py found
  lnmean_promote_forward is not loadable as a package.
- The frozen reader's toy files (reader/toys/*.jl, 58 keys): no Julia label; STEP 2 compares verdicts only.
- C3 (a3prime/mutation_a3/CASES.json): truth labels by construction of each case, no Julia run.

Every one of these is scored by the expectation path or differentially, so a false yes that every later rule
leaves alone stays invisible on it, as on a4v.
