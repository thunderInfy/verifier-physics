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
