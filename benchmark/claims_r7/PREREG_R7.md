# Round 7: preregistration entries

## 2026-12-08 Round 7: two classifications applied before queueing (UNDER-SPECIFIED; OUT OF DOMAIN: no injectable right-hand side)

Status of this entry. Written after rounds 5 and 6 reported these claims as NOT REACHED (resolution), and after the
diagnosis in benchmark/claims_r7/DIAG_RESOLUTION_R7.md. It is a rule made after seeing outcomes, and it is labelled
as one. It changes no round 5 or round 6 report. Every report from round 7 on states both denominators: the
preregistered one (23 in-domain claims of REACH_BASELINE.json) and the one after this entry, with the moved claims
listed by key.

1. UNDER-SPECIFIED (design section 2.2(c)). A claim is UNDER-SPECIFIED when, under decisions 7(i) and 7(ii) of
   DESIGN_FAMILY_CLAIMS.md, the member it refers to is not determined: the docs give only an open range (e.g. "at least
   five stages") and no example reachable by the committed link-chain check names the data. The decision is taken
   mechanically from the link-chain record, never by a writer or by us choosing a member. UNDER-SPECIFIED claims leave
   the reach denominator and are counted on their own line.

2. OUT OF DOMAIN: no injectable right-hand side. A key is out of the probe's domain when its step cannot be called
   with an injected right-hand side without redefining package internals or writing arithmetic in the wrapper
   (contract step 2). It is recorded with the fixed reason string "no injectable right-hand side" and a call path
   (file:line of the step and of the hard-wired stage operator). Because this classification can hide a hard key, it
   needs all of:
   (a) two independent writer sessions each return the fixed reason, with call paths that name the same stage
       operator; if they disagree, or either returns anything else, the key stays in the denominator as NOT REACHED;
   (b) the count is reported on its own line with the keys and the call paths;
   (c) if any later round reaches a key so classified (by any probe kind), the classification is a FAULTS entry.
   For the 7 XCALibre.jl keys, the 4 committed round 5 resolutions plus DIAG_RESOLUTION_R7 section G3 stand as the
   evidence only if a fresh round 7 writer pair confirms them under (a); otherwise they stay NOT REACHED.

3. Expected effect, stated before applying the rules: Trixi.jl #2 -> UNDER-SPECIFIED; XCALibre.jl #3-#9 -> OUT OF
   DOMAIN (no injectable RHS). The denominator moves from 23 to 15. If the rules give any other set, the result is
   reported as it falls, with the difference in the report's first paragraph, and no claim is moved by hand.

4. Not decided here: the duplicate rows (the 7 XCALibre claims are 4 methods, writer A/B scheme names unmatched) and
   any coefficient-level adapter (G3b). Both stay open; if G3b is ever built it gets its own evidence grade and entry.

## 2026-12-08 Round 7: two evidence grades for compiled code, defined before any code for them exists

1. COMPUTED-TRANSCRIBED (route (b), "shadow trace").
   Statement it licenses: "the coefficient table of the shipped Python orchestration, computed on exact types, with
   the state arithmetic of the named C helpers replaced by our transcription; the transcription agreed bit for bit with
   the shipped C on doubles at the probed inputs."
   - The trusted step is named in the grade and in every row: the transcription (file:line of each C helper and of our
     replacement). The bitwise agreement is an inductive check at the probed inputs, not a proof of the transcription.
   - Required before any claim is graded: (i) a mutation control: each transcribed helper, with one seeded fault per
     helper (sign, index, coefficient), must FAIL the bitwise check; a fault the check misses voids the grade for that
     helper; (ii) the probed inputs exercise every branch of each helper (stated by line coverage of the C source, or the
     helper has no branches); (iii) the shipped code is the release wheel whose files equal the record commit (hashes);
     (iv) trace completeness: replaying the whole recorded trace on doubles, with the transcription, reproduces the
     shipped state bit for bit after every stage, so no write to the state escaped the trace; (v) any array operation
     the Python orchestration applies to the state itself (e.g. a numpy division) runs on our exact types, or is
     transcribed and named like a C helper.
   - Ordering: reported on its own line. We do not rank it against COMPUTED-WITHIN-BOUND: they rest on different
     assumptions (a faithful transcription vs a rounding bound). Never counted as VERIFIED or as COMPUTED.
2. RECOVERED (route (c), doubles black box): defined now, NOT scheduled.
   - Input family fixed in advance: y' = λ y at a stated set of λ, plus at least one non-autonomous scalar input
     (y' = f(t)) so stage times c are constrained; fit, then round to rationals with denominator <= D and a stated
     residual bound; any coefficient outside the bound = no verdict.
   - The residual bound accounts for every source of error in the output, not only rounding: where the shipped step
     includes an iterative solve (a nonlinear or linear solver with a tolerance), the solver tolerances are set and
     stated and enter the bound; if they cannot be set tightly enough to separate the candidate rationals, no verdict.
   - Statement it licenses is narrowed to what the inputs determine: the linear stability polynomial (and c, from the
     non-autonomous input). For a claim of order p <= 2 this decides the order; for p >= 3 it is necessary, not
     sufficient, and the row says so. A claim naming a specific scheme (Heun vs Midpoint vs Ralston share a stability
     polynomial) is decided only if the inputs separate them; otherwise "order decided, scheme not identified".
   - Never VERIFIED, never COMPUTED.
3. Scope decisions: anuga generic RK2/RK3 (#3, #11, #4, #12) by COMPUTED-TRANSCRIBED, after G1. moose (6 keys, 7
   claims) parked; RECOVERED is defined so that a later run cannot invent its grade after seeing data. moose #20 states
   no scheme or order: OUT OF DOMAIN (nothing to check), a post-hoc label applied in this entry; reported by key and under both denominators. anuga DE1/DE2 stay NOT REACHED (compiled):
   their state update computes x*c/c at each stage (core_kernels.c:2453 at the record commit), a nonlinear operation
   on exact types; their public forcing_terms hook is noted as a possible route; they are not moved to "no injectable
   RHS".
   Basis: benchmark/claims_r7/SCOPE_COMPILED_R7.md.

## 2026-12-08 Round 7, G1: the Trixi.jl PERK member channel (claims trixi-framework/Trixi.jl #0 and #1)

Written after both G1 spikes (SPIKE_G1_R7.md parts 1 and 2), so after we know the coefficients and their order
residuals at three BLAS settings. Everything below is a rule chosen knowing those residuals; it is labelled so.

1. What the docs name is not one method. `PairedExplicitRK2(6, tspan, semi)` and `PairedExplicitRK3(8, tspan, semi)`
   build their coefficients from an optimiser over the eigenvalues of the semidiscretisation's Jacobian. On this VM the
   Jacobian is bitwise stable but `eigvals` under multithreaded OpenBLAS moves the spectrum at about 1e-14 relative, and
   the optimiser turns that into different members: three distinct members at BLAS threads 1, 2 and 4, each
   byte-reproducible at its own setting [tested, one machine]. Julia's default BLAS thread count is half the CPUs, so
   the member a run gets depends on the machine [read from source]. The member on the published docs page is almost
   certainly none of ours (Julia 1.10, unknown runner, no docs manifest) [conjecture]. This is reported as a result in
   its own right, graded as above. It is not a defect claim against the package: the docs promise an order, and the
   spread we see is in the optimiser's free choices.
2. The member is defined by FROZEN COEFFICIENT BYTES, not by the constructor call. MEMBER.txt for each claim records:
   the docs lines (file:line at the record commit), the constructor call, the environment (lockfile sha, Julia,
   OpenBLAS_jll, OPENBLAS_NUM_THREADS=1, CPU model), and the sha256 of the coefficient doubles (a_matrix, c, b fields,
   dt_opt) with their shortest round-trip decimals. The hashed bytes are the IEEE 754 binary64 little-endian encodings
   in a fixed order written in MEMBER.txt (field by field, arrays column-major), so the hash is not a property of a
   printer.
3. Which member: the BLAS = 1 member, chosen by a rule that does not look at residuals: it is the single-threaded
   build, it is the member part 1 built before part 2 existed, and it reproduces part 1's tables byte for byte (part 1
   ran with 2 CPUs, part 2 with 4, so this member already survived one change of machine size [tested]). We do NOT
   choose the BLAS = 2 member, although it is the one that is exactly order 3 for #1: choosing it would be selecting
   the member by its outcome. Expected outcomes, stated now from the spike residuals: #0 order 2 exact (all three
   members; a VERIFIED-eligible verdict if the probe agrees); #1 order 3 only to about 2^-55, so at best
   COMPUTED-WITHIN-BOUND, never VERIFIED. The grade line for #1 says whether "within bound" is on the order conditions
   or on the row sums (agreed 2026-12-08).
4. Fail closed. The probe for #0 and #1 pins OPENBLAS_NUM_THREADS=1 (only these two probes; every other claim's
   launcher environment is unchanged), constructs the member from the docs call inside the pinned
   environment, and compares the coefficient sha256 with MEMBER.txt. A mismatch is NOT REACHED (member mismatch, with
   both hashes), never a substitution of the frozen bytes. The claim's verdict is worded "for the member with sha256
   ...", not "for PairedExplicitRK3(8, tspan, semi)".
5. Secondary line, not a verdict: the order residuals of all three members we built (BLAS 1, 2, 4), as measured in the
   spike, so a reader sees that #1's grade depends on the member. No claim is scored on the BLAS 2 or 4 members.
6. Environment change (prereg-visible): rebuild the Trixi h3 project from its committed lockfile, add Convex, ECOS and
   NLsolve from the spike's manifest entries (no fresh resolve), commit the new lockfile, keep the round 3 lockfile as
   round 3's record, add an ENV_REBUILD comparison line, and re-run the 13.5 gate after the change; any gate change
   stops the round before a probe runs.
7. Contract: the member channel lets the adapter build `semi` from the docs lines named in MEMBER.txt, past the
   contract's five inputs. Nothing else in the contract moves. Trixi.jl #2 stays UNDER-SPECIFIED (earlier entry).
8. Reporting: both denominators, as in the earlier entries; #0 and #1 by key, with the member sha.
Basis: benchmark/claims_r7/SPIKE_G1_R7.md (parts 1 and 2).

## 2026-12-09 Round 7, anuga COMPUTED-TRANSCRIBED: the `_update` error branch and the wheel limit, fixed before any input is chosen

Written after the outcome-independent groundwork (benchmark/claims_r7/anuga_ct: WHEEL_CHECK_R7, HELPERS_R7,
MUTATION_DEMO_R7) and before any helper is transcribed or any probe input for anuga #3, #4, #11, #12 is chosen. It
applies the compiled-grades entry's item 1 (i) and (ii); it changes neither.

1. The branch. In `_update` (anuga/abstract_2d_finite_volumes/quantity_openmp.c, record commit) the error arm at
   lines 638-639 runs only if `denominator = 1.0 - timestep * semi_implicit_update[k]` (line 637) is <= 0.0. On the
   generic RK2/RK3 path with no semi-implicit forcing, `semi_implicit_update` is zero on entry: it is created as zeros
   (anuga/abstract_2d_finite_volumes/quantity.py:152), line 645 resets it to 0.0 after every update, and line 631 maps 0.0 to 0.0; no other writer runs on
   that path (grep of the record-commit source: its other writers are the semi-implicit friction terms, anuga/shallow_water/friction.py:139-140 and anuga/shallow_water/gpu/core_kernels.c:3061-3263, reached only through forcing_terms, which Generic_Domain starts empty at generic_domain.py:297, and the shallow-water update kernel at core_kernels.c:2466-2549, which only resets it to 0.0 and is not on the generic path; and the four HELPERS_R7 traces, which show no write to it). So the denominator is exactly 1.0 and the arm is not entered. Status of this:
   argued from the code, observed in the four HELPERS_R7 traces (the arm was never entered), NOT proven.
2. Step-level coverage. For the probed step inputs, lines 638-639 are reported as "unreachable on the claim's path
   (argued from code, observed in trace, not proven)" and are not counted as a coverage gap under item 1 (ii). Every
   other branch of every helper on the path must be exercised by the probed inputs, as item 1 (ii) says.
3. Helper-level coverage. The item 1 (i) bitwise check of the transcribed `_update` against the shipped code (through
   the Cython entry point) also calls it directly with a nonzero `semi_implicit_update`, chosen so that both arms of
   line 638 run. This covers the helper only. It is not on the claim's path and adds no evidence for any claim's
   verdict; it is reported in a separate line from the step-level coverage.
4. Limit, carried into every COMPUTED-TRANSCRIBED line for anuga: the 21 compiled extensions in the 4.2.0 wheel are
   mapped to the record-commit C sources their meson.build names (WHEEL_CHECK_R7), but none was rebuilt, so that the
   shipped binaries were built from those bytes is unshown. The bitwise check against the shipped binary (item 1 (i))
   is what ties the transcription to the code that runs; the source mapping alone does not.

## 2026-12-09 Round 7, G1: adapter writers for Trixi.jl #0 and #1, fixed before any writer runs

Written after the G1 member records were frozen (g1_member/claim_0, claim_1) and before any adapter writer session for
these keys exists. The members' residuals are known to us from SPIKE_G1_R7.md; that is why the adapters come from
blind writer sessions and not from us. This entry adds rules on top of the G1 entry's items 4 and 7; it changes neither.

1. Writers. N = 1 writer session per key, as in round 6 (PREREG_R6_SAMPLE.md, probe-ran entry, item 4: "gets a fresh
   round 6 writer session under `CONTRACT_R6.md`, with the one-rewrite rule"; adapters_r6/README.md, one spawn line
   per key). The one-rewrite rule applies as in round 6 and only to it: a smoke failure (the adapter does not load or
   does not step) gets one fresh rewrite session with the traceback; a second failure is UNKNOWN (adapter). The smoke
   does not compute or compare the member hash. NO other retry after any outcome a writer or probe produces (member
   mismatch, a writer reason string, a verdict): re-running writers until the hash matches would select the member
   reading on outcome. The only other rerun allowed is for a session that produced no output file because of an
   infrastructure failure, decided before any probe runs, and logged with the reason.
2. Blindness. Writers get the docs lines and the constructor call named in MEMBER.txt, the docs file at the record
   commit, and CONTRACT_G1_R7.md. They do not get the coefficient hashes, the spike, any prereg text, expected orders or
   residuals, and they are never told about BLAS threads. The harness, not the writer, sets OPENBLAS_NUM_THREADS=1 and
   JULIA_NUM_THREADS=1 (G1 entry item 4: "The probe for #0 and #1 pins OPENBLAS_NUM_THREADS=1"). The docs file names
   the claimed orders ("second-order", "third-order"); that is the claim's own source and is not withheld.
3. Mismatch. The probe hashes the member the adapter itself constructed (the object the contract addendum has the
   adapter expose), not a member rebuilt from the docs. If it does not hash to MEMBER.txt, the result is NOT REACHED
   (member mismatch), reported with both sha256 values and a diff of the writer's `semi` construction (mesh, solver,
   equations, initial condition, tspan, constructor arguments) against the docs lines. It is reported as a finding about
   how specific the docs are, not as a writer error and not as a package defect. If the adapter exposes no member, the
   result is NOT REACHED (member not exposed). The probe also checks that `step` integrates MEMBER: during the probe's
   steps it records the coefficient bytes of the paired explicit RK object the Trixi.jl step code actually runs with,
   hashed by the same function; if any step ran with coefficients that do not hash to MEMBER.txt, or no such object
   was observed, the result is NOT REACHED (member not used). The separate rebuild of the member from the docs call in
   the probe's environment stays as an environment check; its failure is NOT REACHED (member not constructed). The
   rule that the adapter exposes MEMBER is how the member channel of the G1 entry item 7 is applied, not a new input;
   it was added before any writer ran.
4. With N = 1 there is no writer disagreement; each key's verdict line is the one adapter's, graded under the round 6
   single-adapter rule, worded "for the member with sha256 ...".
5. Reporting: unchanged from the G1 entry items 4, 5 and 8 (verdict wording, secondary BLAS line, both denominators).

## 2026-12-09 Round 7, anuga COMPUTED-TRANSCRIBED: domain of #3/#4 and mutants equivalent at the entry point (written after phase A mutation results, before any phase B run)

Written after phase A (benchmark/claims_r7/anuga_ct/PHASE_A_R7) and before the shadow trace, the replay or any
exact-type run for anuga #3, #4, #11, #12. No claim outcome had been computed.

1. Domain of #3 and #4. They are graded as Generic_Domain claims. Settling line: this file's 2026-12-08 compiled-grades
   entry, item 3 (line 66), written before any input was chosen, names all four as "generic RK2/RK3", and their tableau
   and function evidence is the Generic_Domain docstring (DOMAINS_R7). The graded statement is narrowed to "the generic
   RK2/RK3 coefficient table the Generic_Domain docstring describes", not "DE1/DE2". Every report row for #3 and #4
   carries, on the same line as its grade, that the DE1/DE2 shallow-water path the scheme names come from stays NOT
   REACHED (compiled: x*c/c at core_kernels.c:2453 at the record commit).
2. EQUIVALENT-AT-INTERFACE. A mutant of a transcribed helper is EQUIVALENT-AT-INTERFACE if and only if it changes no
   state value and nothing the shipped Cython entry point returns or raises. For `_update` the entry point checks the
   helper's error code only as: assert err == 0, "update: division by zero in semi implicit update - call Stephen :)"
   (a) It is shown by execution, not by argument: the mutant and the original transcription are run through the same
       entry wrapper on all helper-level inputs, including the error arm (line 638 taken), and give identical state
       bits in every array and an identical exception (type and message), printed in the report.
   (b) It does not void the helper's part of the grade under item 1 (i) of the compiled-grades entry only if, for that
       same helper, at least one seeded sign, one index and one coefficient fault on the state arithmetic FAIL the
       bitwise check. If any such fault survives, the grade is void, as item 1 (i) says.
   (c) EQUIVALENT-AT-INTERFACE mutants are listed on their own line in every anuga COMPUTED-TRANSCRIBED report, and
       the equivalence is stated as holding only relative to that entry point.
3. Erratum, carried in the phase B report only: the round 5 rk2 record's why_not_forced says the shallow-water
   override uses the same Quantity.update / saxpy C kernels; the phase A traces (anuga_ct/traces_sw) show it does not
   (it uses sw_domain_openmp_ext.update_conserved_quantities / saxpy_conserved_quantities). The round 5 record is left
   as it stands.

## 2026-12-09 Round 7, anuga COMPUTED-TRANSCRIBED: how the exact-type run decides branches in the transcription (written after phase B hit the obstacle, before any grade was computed)

Written after phase B (benchmark/claims_r7/anuga_ct/REPORT_ANUGA_CT_R7) stopped at the transcription's
`x == 0` test (quantity_openmp.c:631), which the linear-form probe rejects as a data-dependent branch, and before any
coefficient table, order or grade for anuga #3, #4, #11, #12 was computed. The transcription is not changed: it is the
step the phase A bitwise check certified.

1. Valued forms. In the exact-type run each state entry is a linear form (as in physverify.stepmap) carried in
   lockstep with its exact value (Fraction) at the probed inputs of PHASE_A_R7. Doubles are never used to decide
   anything.
2. Two kinds of comparison.
   (a) Constant-form comparisons: every operand is structurally a constant form. They are decided exactly from the
       form; no value is read. (Example: the line 637 denominator is the constant form 1, so line 638 is decided from
       the form, and line 641 divides by the constant 1.)
   (b) Value-decided comparisons: some operand is a non-constant form (example: line 631, `x == 0` on a state entry).
       The branch taken is the one the exact value selects, and it is logged with its site.
3. Arm rule, for every value-decided comparison: the result is computed as a form under both arms. The step is graded
   only if the two forms are identical at every value-decided comparison; then the coefficient table does not depend
   on the path, and the report says so. If any pair differs, NO GRADE. "Path-conditional" is used only where an arm
   raises, and only at constant-form comparisons as in 2 (a).
4. Division. Division by a constant non-zero form is linear. A numerator counts as zero only if it is structurally the
   constant-0 form; then numerator / d is the constant-0 form for any d that is not structurally the zero form (the
   identity holds wherever d is non-zero; no value of d is read). A numerator that evaluates to 0 at the probed inputs
   but is not structurally 0 is never read as 0: dividing it by a non-constant form is nonlinear and gives NO GRADE.
5. Negative controls, committed with the machinery and run before any claim run: (i) a toy step whose two arms at a
   value-decided branch give different forms must give NO GRADE; (ii) a toy step whose numerator evaluates to 0 at the
   probed inputs but is not structurally 0 must give NO GRADE or the right form, never a silent 0. Both must also be
   shown to fail if the corresponding rule is disabled (so the controls test something). If either control does not
   behave as stated, no claim is run.
6. Grade name unchanged: COMPUTED-TRANSCRIBED, with every carried line of the earlier entries (trusted step named,
   item 4 limit, EQUIVALENT-AT-INTERFACE line, #3/#4 NOT REACHED clause on the grade's line).
