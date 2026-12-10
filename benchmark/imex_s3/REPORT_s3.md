# IMEX stage 3: report

Date: 2026-12-10. Status labels as in stage 2: VERIFIED = exact or interval-certified and re-checked; CONDITIONAL
[c-tie] = holds only under the assumption c_E = c_I (T2); reading (b) VERIFIED = conditional on identification, as in
stage 2; UNKNOWN = the verifier declines to say. Every claim below is marked as tested (a committed run output),
derived (an argument, nothing run) or proven exactly (exact rational arithmetic in an exploratory script, section 6).

Abbreviations for the files cited:

- PLAN = `benchmark/imex_s3/out/LADDER_PLAN.json` (text: `LADDER_PLAN.md`)
- RUN1 = `benchmark/imex_s3/out/LADDER_run1.json` (text: `LADDER_run1.md`)
- TIE = `benchmark/imex_s3/out/RERUN_TIE.json` (text: `RERUN_TIE.md`)
- EDGE = `benchmark/imex_s3/exploratory/ssp433_edge.py` (exploratory script, section 6; output:
  `benchmark/imex_s3/exploratory/ssp433_edge_out.md`)

Key numbers are ClimaTimeSteppers.jl record numbers: #16/#53 ARS343, #21/#69 DBM453, #41/#77 SSP433.

## 1. What stage 3 asked

Three prereg entries define stage 3:

- (t), the tie rule: `benchmark/prereg/20261209T235959Z-imex-s3-addendum-t.md`. Two unnamed decimal literals of one
  key with the same normalised unsigned text are one variable. Before the ladder, all 59 graded stage 2 keys and the
  4 LIMIT keys are rerun under it and diffed against run 1 ((t)(4)). Predictions (5a)-(5e), graded as written ((t)(6)).
- (u), the ladder: `benchmark/prereg/20261209T235959Z-imex-s3-addendum-u.md`. Four rungs, each once per key:
  L1 float64 interval Krawczyk, L2 exact rational interval Krawczyk, L3 the identity route under T2, L4 reading (b).
  It fixes every numerical choice: the square subsystem, the box, the preconditioner, one Krawczyk step, no retries.
- (v), the erratum to (u)(1): `benchmark/prereg/20261210T040100Z-imex-s3-addendum-v.md` (sha256
  `3bd1c13ab6c04dee240e90cdca18f59cde619e6907f3ed6053a71f57923375a6`). Written after ladder run 1. See section 4.

Inputs, by sha256:

| file | sha256 |
|---|---|
| `benchmark/imex_s2/out/INPUTS.json` | `57964f690a16f4bc46073eae547babbbfc0f3805552b1eb77bc05361d018101a` |
| `benchmark/imex_s3/out/RERUN_TIE.json` | `5369ccbf938d5991d5abf85ad580b6bcc12b9d993f476199362dee6006342331` |
| `benchmark/imex_s3/out/LADDER_PLAN.json` | `ed2f0ed353829ac5c47e26ec207ac817e7a0ef93cfcaf048e07c1514e50bffaa` |
| `benchmark/imex_s3/out/LADDER_run1.json` | `7fb700190dc76c67c2dc55bee2545089efd12b9475c70b1f4947edf344b42851` |

The code each output ran is listed by sha256 in the Inputs section of `LADDER_PLAN.md`, `LADDER_run1.md` and
`RERUN_TIE.md`.

Commits on main, in order: 24fe965 (addenda (t) and (u), and the stage 2 run 1 erratum), fe43794 (tie rerun),
0addca1 (exploratory DBM453 row-sum test), ffd1a0a (ladder plan, committed before any Krawczyk step), b1c1e11 (run
script, re-check, unit tests on toy inputs only), 1148a52 (ladder run 1), af03e5e (test import fix), dff6965
(addendum (v)). This report and the exploratory script of section 6 are in the commit that adds
`benchmark/imex_s3/REPORT_s3.md` and `benchmark/imex_s3/exploratory/ssp433_edge.py`.

## 2. Tie rule rerun (tested)

Source: TIE field `summary`; text in `RERUN_TIE.md`, section Summary.

- n changed for 4 key-readings only: DBM453 #21 and #69, readings (a) and (b), n = 25 -> 21 (`summary.n_changed`).
  The four tie classes join each b_E entry with the matching entries of A_I row 5 and b_I (A_I row 5 repeats b_E in
  the source).
- Verdict changes: 0 (`summary.verdict_changed` is empty). Route changes: 0 (`summary.route_changed`).
- Hash-only changes: 28 key-readings (`summary.hash_only`). The only certificate field that differs is `tie`: every
  certificate under the rule records the tag `[tie:text]` and its tie classes.
- No change at all: 52 key-readings, all of them exact readings.
- Reading (a) re-check failures: 0.
- Every tie class has identical texts, so only exact repeats were tied. No exponent, Float32 or underscore forms occur
  in the inputs (TIE field `forms_in_inputs`).

Against the expectation in (t)(4): "the rule changes n only for keys with repeated unnamed decimal strings. Among
graded keys I expect that to be DBM453 (#21, #69) and no others, and no verdict to change except possibly DBM453's
(probability 0.85 that no other key's verdict changes)." Outcome: n changed only for DBM453, and no verdict changed,
DBM453's included. The expectation held. It was not one of the graded predictions (5a)-(5e).

The 4 LIMIT keys (#19, #20, #71, #72) have no table and no run 1 record, so there was nothing to rerun.

## 3. Ladder run 1, per key and rung (tested)

Source: RUN1 `keys[*].rungs.<L1..L4>.verdict` and `.reason`; certificate hashes in `.cert_sha256` (first 12 hex
digits below); re-check in `.recheck`. Six keys were laddered: every key with literal variables (n > 0). The others
have n = 0 (exact route) or no literal input, and are listed as not laddered in PLAN `not_laddered`.

| scheme | keys | n | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|---|
| ARS343 | #16, #53 | 2 | NOT RUN (conflict C1) | UNKNOWN: overdetermined: m' = 3 > n = 2, no square subsystem | UNKNOWN: overdetermined: m' = 3 > 2 variables | UNKNOWN: 1 of 2 literals not identified (a42 = 0.5529291480359398, no admissible candidate) |
| DBM453 | #21, #69 | 21 | NOT RUN (conflict C1) | UNKNOWN: the Krawczyk image is not strictly inside X | UNKNOWN: no fixed variable to close the gap (row 2, gap 1/100000000000000000) | UNKNOWN: 21 of 21 literals not identified |
| SSP433 | #41, #77 | 3 | NOT RUN (conflict C1) | UNKNOWN: the Krawczyk image is not strictly inside X | UNKNOWN: no fixed variable to close the gap (row 1, gap -24169426078821/100000000000000) | VERIFIED (reading (b)), 3 of 3 identified (α, β, η) |

Certificates and re-checks:

| key | L2 cert | L2 re-check | L4 cert | L4 re-check |
|---|---|---|---|---|
| #16, #53 | - | - | e9edced1d5f8 | NOT RECHECKED (UNKNOWN: nothing conditional to check) |
| #21 | f38df5a7e753 | ok | da39f1327982 | NOT RECHECKED |
| #69 | acfabb808b17 | ok | da39f1327982 | NOT RECHECKED |
| #41 | 8a3a1e81e660 | ok | c775b9630bb4 | RECHECKED |
| #77 | b344f3127b29 | ok | c775b9630bb4 | RECHECKED |

L2 re-checks are by `benchmark/imex_s3/ladder_recheck.py`, run on the failed Krawczyk attempts too. L4 re-checks are
by `physverify/identify_recheck.py`. The L4 certificate hashes equal the reading (b) hashes of the tie rerun (TIE,
`RERUN_TIE.md` per-key table), as expected: L4 is the same computation.

Duplicate pairs (RUN1 field `duplicates`): for each of the three pairs, verdicts and reasons agree on every rung. L2
certificates carry the key name, so their hashes differ between duplicates; L4 certificates do not, so theirs are
equal. The plans of the two keys in each pair also agree on everything but the key name (PLAN field `duplicates`).

### DBM453 plan facts (decided in the plan, before any Krawczyk step)

Source: PLAN `keys[1]` (#21; #69 is identical), fields `u2` and `L3`; text in `LADDER_PLAN.md`.

- L2 square subsystem (`u2`): n = 21, m = 20, m' = 10 (exact linear rank of the non-constant residual parts). This
  equals the 10 that (u)(2) states, so the STOP check did not fire. Kept: E, E[E], E[I], E[E,E], E[E,I], E[E[E]],
  E[E[I]], E[I,I], E[I[E]], E[I[I]]. The 10 dependent conditions (I, I[E], I[I], and the seven I[...] of order 3)
  are each a residual identity equal to the matching E condition, coefficient 1. Free variables (row-pivoted order):
  b_E_1, b_E_4, A_E_3_1, A_E_2_1, A_I_2_1, A_I_3_1, γ, A_E_5_4, A_E_4_1, A_I_4_3. Exact Jacobian rank at the printed
  point: 10. Complete pivoting, computed as a diagnostic only, picks a different set (A_E_3_2 in place of A_E_3_1).
- L3 identity route (`L3`): T2 eliminates A_E_2_1, A_E_3_1, A_E_4_1, A_E_5_1, leaving 17 variables. m' = 5, with 5
  kept and 15 dependent conditions, all residual identities. Pivots, chosen before any value is moved: b_E_1, b_E_4,
  A_I_2_1, A_I_4_1, γ.
- Row 2 of the gap rule (`L3.rows[1]`): gap at the printed values 1/100000000000000000; private variables: A_I_2_1
  only; movers: none, because A_I_2_1 is a pivot. (u)(3) says that case is UNKNOWN 'no fixed variable to close the
  gap'. The plan recorded that outcome; ladder.py ran no L3 Krawczyk step (`krawczyk_evaluated: false`).
- Rows 3, 4 and 5 had movers, and every moved value stayed inside its half-ulp box (`L3.rows[2..4].moves`). The
  pre-check on the partial fixed point (row 2 unmoved) fails, because the eliminated A_E_2_1 lands outside its box
  (`L3.eliminated_at_fixed_point`). The plan marks this a diagnostic only (`L3.note`).

SSP433 L3 (PLAN `keys[2].L3.rows[0]`): row 1 of A_E is zero and row 1 of A_I is (α, 0, 0, 0), so the row 1 gap is
c_E,1 - c_I,1 = -α at the printed α, about -0.24. Row 1 has no private variable. T2 is not close to holding at row 1.

## 4. L1 and the erratum (derived, not run)

Ladder run 1 recorded L1 as NOT RUN on every key (conflict C1 in `LADDER_PLAN.md`). Addendum (v) says, in plain words:

- (v)(1) The error. (u)(1) called L1 "the stage 2 routine, unchanged" and also a float64 outward-rounded interval
  Krawczyk on (u)(2)'s box. The stage 2 routine (`physverify/imex_box.py`, reusing `rk_box._Search.krawczyk`) is
  exact rational interval arithmetic. Its preconditioner is rounded to 200 bits, and it works on a sub-box of radius
  1e-12 times h around a Newton point, not on the printed box. No float64 interval Krawczyk exists in physverify. The
  two parts of (u)(1) cannot both hold. The error was ours, made when (u) was written without checking the code.
- (v)(2) The ruling. L1 is not run, and no float64 Krawczyk is written for it. L1 stays NOT RUN. No rung is added or
  rerun.
- (v)(3) What can be said, as a derivation. Take an outward-rounded float version of the (u)(2) step with the same box
  X and the same Y. The midpoint m must be exact, or enclosed by an outward-rounded interval [m] that contains the
  exact m. That enclosure is part of the condition: the printed decimal is generally not a binary64 number. Interval
  evaluation is inclusion-monotone, so the float image K'(X) contains the exact image K(X). If K(X) is not strictly
  inside X in some component, neither is K'(X). So L1 would be UNKNOWN 'K(X) not strictly inside X' wherever L2 was
  (DBM453 #21/#69, SSP433 #41/#77). For ARS343 (#16/#53), L1 meets the same structural outcome as L2 (m' = 3 > n = 2,
  no square system), decided before any arithmetic.

This implied L1 outcome is a derivation about a routine we did not write. It is not a result, and it is not counted
anywhere below.

## 5. Grades of (t)(5a)-(5e)

Graded as written ((t)(6)), with (v)(4) for (5a). Source for outcomes: RUN1 field `grades` and the per-key verdicts.
The probabilities are the ones written in (t)(5). With four graded predictions no calibration claim is made.

| item | prediction | p | outcome | grade |
|---|---|---|---|---|
| (5a) | DBM453, reading (a), float64 interval Krawczyk on 10 independent tied conditions: UNKNOWN | 0.8 | L1 NOT RUN. Beside it, the implied outcome from (v)(3): UNKNOWN 'K(X) not strictly inside X'. That is a derivation, not a run, and it is not counted. | not graded (rung not run) |
| (5b) | Same with exact rational arithmetic and any variable subset: VERIFIED | 0.35 | L2 UNKNOWN on the one (u)(2) subset ((u)(5): no retries with other subsets) | miss |
| (5c) | DBM453 under T2, identity route: CONDITIONAL [c-tie] VERIFIED | 0.6 | L3 UNKNOWN: no fixed variable to close the gap (row 2). Part (i), every dependent condition a residual identity, held. | miss |
| (5d) | DBM453 reading (b): 0 of the tied literal variables identified | 0.7 | L4: 0 of 21 identified | hit |
| (5e) | ARS343: L1 and L2 UNKNOWN ('overdetermined, dependences not identities'), p = 0.9; L4 a42 not identified, so UNKNOWN, p = 0.8 | 0.9 / 0.8 | L2 UNKNOWN, but every dependence is a residual identity (PLAN `keys[0].u2.dependent`), so the stated reason is false. L4 UNKNOWN, a42 not identified. | miss |

On (5e): the outcome UNKNOWN is right, but the stated reason "dependences not identities" is false. As written, that
is a miss. On (5b): the prediction says "any variable subset", but only the (u)(2) subset was run, and (5b) is graded
on that subset.

Count: 1 hit (5d), 3 misses (5b, 5c, 5e), 1 not graded (5a).

### (u)(7) expectations (the CTO's; listed, not graded)

| expectation | outcome (RUN1, `LADDER_run1.md` section (u)(7)) |
|---|---|
| L1 DBM453 UNKNOWN (near-singular minor) | L1 NOT RUN |
| L3 the step most likely to decide | DBM453 L3 UNKNOWN (no fixed variable to close the gap, row 2); it decided nothing |
| the closed-form fixed point passes the pre-check | not defined for DBM453 (row 2 has a gap and no mover); on the partial fixed point the diagnostic pre-check fails |
| feasibility does not imply Krawczyk success | no L3 Krawczyk step was run |

## 6. A method limit, seen on SSP433 (exploratory, written after run 1; exact rational arithmetic; not a rung, not a verdict)

Nothing here was run on a key, and nothing was added to any output. The numbers come from the committed L2
certificate of #41 (RUN1 `keys[2].rungs.L2.certificate`, fields `fixed`, `mid`, `X`, `K`, `f_mid`; #77 is identical).
The exploratory script `benchmark/imex_s3/exploratory/ssp433_edge.py` evaluated them in exact rational arithmetic
(Python `fractions`); its output is `benchmark/imex_s3/exploratory/ssp433_edge_out.md`.

- At the printed α = 24169426078821/100000000000000, both kept conditions E[I[E]] and E[I[I]] are affine in (β, η)
  (the mixed second difference is exactly 0). Their Jacobian is [[-2/3, -2/3], [-75830573921179/150000000000000,
  -2/3]], with determinant 8056475359607/75000000000000, which is not zero. So the kept system has exactly one root.
  The residuals at the box midpoint equal the certificate's `f_mid` exactly.
- The root is β = α/4 = 24169426078821/400000000000000 and η = (1 - 2α)/4 = 25830573921179/200000000000000.
- The L2 box for η is the closed half-ulp box of the printed `0.12915286960590`: X_η = [25830573921179/200000000000000,
  25830573921181/200000000000000], midpoint 1291528696059/10000000000000, half-width 1/200000000000000.
- The root η equals the lower edge of X_η exactly: η - lower edge = 0. This is an artefact of how the source printed
  η: it equals (1 - 2α)/4 = 0.129152869605895 (exact; the decimal terminates), computed from the printed α, rounded
  half up at the 14th digit (giving the printed 0.12915286960590), and our
  closed half-ulp box reading then puts the exact root on the edge of the box.
- The root β lies strictly inside its box (1/400000000000000 above the midpoint, half the half-width).
- The certificate's K_η has lower end 8724792231464084708680060108379231705067667/67553994410557440000000000000000000000000000.
  That is below the lower edge of X_η by 420768294932333/67553994410557440000000000000000000000000000 (about 6.2e-30).
  This is what "not strictly inside X" was on SSP433.

Why this matters. A Krawczyk test that succeeds only if K(X) is strictly inside X proves a root in the interior of X.
If K(X) is strictly inside X, the root is in K(X) and so in the interior, so a root on the boundary of X can never be
certified that way, whatever arithmetic is used. Here the root of the kept system is on the boundary. The kept system
is linear at the printed α. An exact linear solve with an exact membership test against the closed box would decide
whether the root is in the closed box. The exploratory script finds that it is (exact rational arithmetic, committed
at `benchmark/imex_s3/exploratory/ssp433_edge.py`), and that every order condition of the key vanishes at that point.
This is what would decide SSP433 at L2. We have not run it as a rung. (u) fixes L2 as one strict-inclusion Krawczyk
step ((u)(2), (u)(5)), and adding a method after seeing the result would not be preregistered. So the exploratory
computation is evidence about the method, not a verdict on the claim.

Exact linear solve: future work, not a test. The method: when the kept system, with the fixed variables at their printed
values, is affine in the free variables, solve it exactly and test the root for membership in the closed box. The
strict-inclusion Krawczyk test fixed in (u) cannot certify a root on the box boundary; this can. (A non-strict variant,
K(X) ⊆ X, would give existence of a root in the closed box but not uniqueness.) We propose the method but have no test
of it: its only candidate in our population (SSP433, two printings) was seen before the method was written, so the
exploratory result above is evidence that it works on that case, nothing more. By a structural count (no residual
evaluated), of the 89 IMEX keys, 83 are not laddered and none of them has a free variable left (20 have no variables
after the tie rule, 33 an exact reading only, 30 no committed table); among the 6 laddered keys only SSP433 (#41, #77)
has an affine kept system (DBM453 has degree-2 and degree-3 terms; ARS343 has no free set). A preregistered addendum
would have an empty test set, so we did not register one; a test needs a new population of printed tables.

## 7. Disclosures

- Before writing the plan, the ladder worker called `identify.decide_imex_b` on #16, #21 and #41 to learn its API.
  This is what the worker reported to the team; it is not recorded in the committed files. That call repeats the tie
  rerun's reading (b) computation, which was already on main (fe43794; the hashes e9edced1d5f8, da39f1327982 and
  c775b9630bb4 are in `RERUN_TIE.md`). So nothing unpublished was seen before the plan.
- Readings of (u) the ladder worker chose, from `LADDER_PLAN.md` section "Readings of (u) this plan takes":
  - A1 pivoting: row-by-row pivoting in registered condition order, largest |entry| among unchosen columns, ties to the
    earliest variable; complete pivoting computed as a diagnostic only.
  - A2 Y: the exact midpoint Jacobian rounded entrywise to float64, inverted by Gauss-Jordan in plain Python floats,
    converted exactly to rationals.
  - A3 L3 keys: the keys where neither c_exp nor c_imp is passed (from HARVEST.json); all six laddered keys qualify.
  - A4 T2 elimination: per row 2..s, solve d_i = 0 for A_E[i][1] when it is one literal variable and d_i is linear in
    it; nothing is eliminated where d_i is identically 0; row 1 goes through the gap rule.
  - A5 private: a variable in row i of A_E or A_I only, in no other row and no b entry; eliminated entries and named
    literals are never movers.
  - A6 movers: gap closed by the non-pivot private variables with coefficient ±1, each moved in proportion to its
    half-width; a gap with no mover gives UNKNOWN.
  - A7 L3 box and post-check: the printed half-ulp box of the L3 free variables; post-check by the natural interval
    extension of each elimination polynomial.
  - A8 non-identity at L3: uses (u)(2)'s reason string 'non-identity dependence'.
  - A9 ARS343 and (u)(6): all dependences are identities, so (u)(6)'s premise is false; the reason recorded is
    'overdetermined: m' = 3 > n = 2, no square subsystem'.
- The (u)(1) error: (u)(1) described a float64 L1 as "the stage 2 routine, unchanged", which does not exist. The
  ladder worker found the conflict while writing the plan, stopped, and reported it (conflict C1 in `LADDER_PLAN.md`)
  as its brief instructed, without resolving it. The team then wrote (v).

## 8. What stage 3 shows and does not show

- No VERIFIED from L1, L2 or L3 on any key. L1 was not run; L2 and L3 gave UNKNOWN on all six keys (tested).
- The only VERIFIED in stage 3 is SSP433 (#41, #77) at L4, reading (b). It is conditional on identification, as in
  stage 2: if α, β and η are the listed algebraic numbers, the pair has order 3. It is re-checked; the identification
  itself has no re-check.
- The tie rule changed n for DBM453 only and changed no verdict (tested).
- UNKNOWN is never evidence that a claim is false. Nothing in stage 3 refutes any claim.
- Section 6 shows a limit of the method on one key (proven exactly from committed numbers by the exploratory script
  `benchmark/imex_s3/exploratory/ssp433_edge.py`). It is not a verdict.
- SSP433: a point of the closed printed box satisfies every condition in exact arithmetic (exploratory, post-run 1;
  not a verdict; reading (a) stays UNKNOWN).
- Section 4's L1 outcome is a derivation about a routine we did not write, not a result.
