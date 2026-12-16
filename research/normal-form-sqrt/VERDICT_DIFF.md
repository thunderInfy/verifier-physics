# Verdicts before and after the exact square root in the normal form (2026-12-16)

The change is in `physverify/schemes/poly.py`, function `sqrt`. If its argument p is the square of a polynomial r
over plain variables, found exactly by `square_root` and checked by r * r == p, then:

- sqrt(p) = r when r is non-negative by form (positive coefficients, even exponents);
- otherwise sqrt(p) = c * sqrt(r0^2), with r = c * r0, c > 0 and r0 primitive with a positive leading coefficient.

Nothing else changes. Before the change, an exact square that was not obviously non-negative was refused; that
argument is now accepted. In every other case sqrt does what it did before.

## How we compared

1. **Corpus.** We ran `schemes.load` and `schemes.check` on every tracked JSON file that has an `update`,
   `numerical_flux`, `stated_identity` or `scheme` key: 499 files. We ran it once with the old `sqrt` (main's body,
   switched in by an environment variable in a scratch copy, never committed) and once with the new one. We
   compared every claim verdict, every check status and every check detail text, file by file.
2. **Lean store.** We recomputed the 131 units of the Lean store (`papers/scheme-claims/measure_lean.py units`),
   with Lean answered from `lean_measured_key_c06c175f9ee3.json`, and compared them with that store's records
   (`verdict_changes`, `claims_diff` for claims and checks).
3. **Trace.** During the targeted test run we logged every call where the old and new `sqrt` gave different
   results. The old `sqrt` never refused in any of them. Every difference is one of two kinds:
   - an atom put in canonical form: sqrt(4u^2) became 2 sqrt(u^2), and sqrt((uL + uR)^2/4) became
     1/2 sqrt(uL^2 + 2 uL uR + uR^2);
   - sqrt(u^4/4) became u^2/2.

## Result

No load or check error appeared or went away. No check detail text moved where its status did not. No verdict
went from VERIFIED to REFUTED or back. No check status moved, except out of UNKNOWN.

Claim verdicts (5 moves in 3 files):

| file | claim | before | after |
|---|---|---|---|
| `benchmark/published/specs/mfa-godunov-burgers-cc.json` | consistent | UNKNOWN | VERIFIED |
| `benchmark/scheme-claims/specs/burgers-godunov.json` | consistent | UNKNOWN | VERIFIED |
| `specs/generated/burgers/godunov-max-form.json` | consistent | UNKNOWN | VERIFIED |
| `specs/generated/burgers/godunov-max-form.json` | correct_shock_speed | NOT_REFUTED | VERIFIED |
| `specs/generated/burgers/godunov-max-form.json` | selects_entropy_solution | NOT_REFUTED | VERIFIED |

Check statuses (10 moves, all of the `consistency` check, all UNKNOWN to VERIFIED):

| file | check | before | after |
|---|---|---|---|
| `benchmark/outside_v2/specs/chen-shu-godunov-burgers.json` | consistency | UNKNOWN | VERIFIED |
| `benchmark/published/specs/gs98-fe-muscl-minmod-godunov-burgers.json` | consistency | UNKNOWN | VERIFIED |
| `benchmark/published/specs/mfa-godunov-burgers-cc.json` | consistency | UNKNOWN | VERIFIED |
| `benchmark/published/specs/mfa-godunov-burgers-monotone-1.json` | consistency | UNKNOWN | VERIFIED |
| `benchmark/published/specs/mfa-godunov-burgers-monotone-1_2.json` | consistency | UNKNOWN | VERIFIED |
| `benchmark/scheme-claims/specs/burgers-godunov.json` | consistency | UNKNOWN | VERIFIED |
| `research/milestone/scalar-riemann-l1/specs/burgers-godunov-riemann.json` | consistency | UNKNOWN | VERIFIED |
| `specs/generated/burgers/flux-equality-godunov-max-form-square-form.json` | consistency | UNKNOWN | VERIFIED |
| `specs/generated/burgers/flux-equality-godunov-max-form.json` | consistency | UNKNOWN | VERIFIED |
| `specs/generated/burgers/godunov-max-form.json` | consistency | UNKNOWN | VERIFIED |

All ten are a Godunov flux for Burgers written with max/min through |a - b|. F(u, u) - f(u) used to keep the atom
sqrt(u^4/4), which is now u^2/2, so the difference normalises to 0. In seven of these files no claim moves:
consistency was not what decided them, or the claim the check feeds is not listed.

**Two moves are not out of UNKNOWN: NOT_REFUTED to VERIFIED.** They are `correct_shock_speed` and
`selects_entropy_solution` of `godunov-max-form`. Both have a sufficiency row through monotonicity that requires
consistency. With consistency UNKNOWN, those rows did not apply, and the claims rested on an empirical study:
NOT_REFUTED means no counterexample was found. With consistency VERIFIED, the monotonicity row applies and the
claims are proved exactly. The same rows already give VERIFIED for the `godunov` row, the same flux written in its
square form. An empirical answer was replaced by an exact proof; nothing that had been decided was reversed. We
flag both moves for review because the brief names every move that is not out of UNKNOWN.

Lean store (131 units): one claim moves, `consistent` of `benchmark/scheme-claims ["specs/burgers-godunov.json",
{}]`, UNKNOWN to VERIFIED. The `consistency` check behind it asks Lean for two new theorems (`s0_consistency_0`
and `s0_consistency_0_sqrt`), so the store cannot be carried: it needs a real run. No other unit changes.

The real run, in two passes on the lean-build VM. The first, with the normal form alone, had 687 of 688 theorems
accepted: Lean rejected `s0_consistency_0`, since its simp set and `ring` cannot show sqrt(u^4/4) = u^2/2. That
was a gap in the untrusted Lean planner, not in the verdict. The planner now tries, before `ring`, to rewrite each
sqrt(arg) whose normal form is r^2 with r non-negative by form (the case where `poly.sqrt` returns r): arg = r^2 by
`ring`, then `Real.sqrt_sq` with `positivity`, each step inside `try` (`lean_planner._exact_root_steps`). The rerun
with that step accepted all 688 theorems and all 24 registry theorems (`lean_measured_61e36eb.json`, 131 specs,
5,103 Lean-seconds). The store on main is carried from it at the same key (`lean_measured_key_9df7d9435cbd.json`:
688 theorems, 0 re-run, 0 claims and 0 checks differ). The 686 theorem files of the previous run on main are all
among the 688, and the registry is unchanged.

## Unchanged, and why

`entropy_stable_tadmor` and `selects_entropy_solution_semidiscrete` of `godunov-max-form` stay UNKNOWN. Tadmor's
sign cells 2 to 5 get no certificate:

- cells 2 and 5 are degenerate (uL = 0 or uR = 0);
- cells 3 and 4 would need uL^2 >= uR^2 to show uL/3 + uR/6 >= 0.

This is a limit of the cells, not of the normal form. Tadmor's check takes square roots through its own sign-cell
hook, not through `poly.sqrt`.

Frozen result records that name the moved specs were not rewritten. They are the outputs of their pinned runs:
`benchmark/published/run/results.json`, `benchmark/outside_v2/verdicts_*.json`,
`research/milestone/scalar-riemann-l1/RESULTS.md` and others.
