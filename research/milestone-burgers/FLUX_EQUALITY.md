# Burgers milestone: the claims stated as flux equalities (2026-12-16)

These statements were written after the claim list (`CLAIMS.md`, frozen before any check) and do not change it.
Each row is an entry of `identities` in `specs/burgers.json`. It is generated into `specs/generated/burgers/<slug>.json`
and checked by the `flux_equality` form of `stated_identity` (`physverify/schemes/flux_equality.py`, documented
in `docs/schemes.md`). Every expected verdict was written down before the checker ran. The verdicts are held by
`tests/test_stated_identity.py` (`FLUX_EQUALITY`). A `broken-` slug is a statement we expect to be false: a twin of
a true one, or the reading of a printed claim that turns out false.

"Single-wave flux" means F* = f(uL) if s >= 0 and f(uR) if s <= 0, with s = (uL + uR)/2, written as
(uL^2 + uR^2)/4 - |s| (uR - uL)/2 (the Roe/Murman flux, scheme `broken-roe-no-entropy-fix`). "Godunov" is the
target generated from pde.flux (the branch table in `docs/schemes.md`).

| claim | part, reading | identity | verdict | witness |
|---|---|---|---|---|
| BA-01 | part 1, reading B | `flux-equality-murman-godunov-shock` (domain uL > uR) | VERIFIED | |
| BA-01 | part 2 (also part 1 reading A: the two branches agree at s = 0) | `flux-equality-stationary-shock-flux` | VERIFIED | |
| BA-01 | twin: s = 0 dropped | `broken-flux-equality-stationary-shock-flux` | REFUTED | uL = 1, uR = 0 |
| BA-02 | part 1, reading A (at the flux level) | `flux-equality-murman-godunov-left-state-nonnegative`, `...-right-state-nonpositive` | VERIFIED, VERIFIED | |
| BA-02 | part 1, reading B (transonic included) | `broken-flux-equality-murman-godunov-rarefaction` | REFUTED | uL = -2, uR = 1 |
| BA-02 | part 3 (the flux by its branches) | `flux-equality-roe-single-wave` (the abs form equals the printed branches, all states) | VERIFIED | |
| BA-03 | reading A, the full HLL flux | `broken-flux-equality-hll-single-wave` | REFUTED | uL = -1/2, uR = 1 |
| BA-03 | twin of reading A | `flux-equality-hll-godunov-nonnegative-states` | VERIFIED | |
| BA-03 | reading B | `flux-equality-roe-single-wave`, `flux-equality-one-wave-hll-single-wave` | VERIFIED, VERIFIED | |
| BA-04 | part 1 (and BA-06 part 1) | `flux-equality-roe-average-rankine-hugoniot` | VERIFIED | |
| BA-04 | twin: the factor 1/2 dropped | `broken-flux-equality-roe-average-rankine-hugoniot` | REFUTED | uL = 0, uR = 1/5 |
| BA-04 | part 2 (Roe in wave form = single-wave flux) | `flux-equality-roe-single-wave` | VERIFIED | |
| BA-04 | twin: branches of F* swapped | `broken-flux-equality-roe-single-wave` | REFUTED | uL = 1, uR = 0 |
| BA-06 | part 2 (speed from conservation, written as the divided difference) | `flux-equality-one-wave-hll-single-wave` | VERIFIED | |
| BA-06 | twin: speed uR | `broken-flux-equality-one-wave-hll-single-wave` | REFUTED | uL = 2, uR = -1 |
| BA-07 | the HLL middle state is the average | `flux-equality-hll-middle-state` | VERIFIED | |
| BA-07 | twin: speeds uL/2, uR/2 | `broken-flux-equality-hll-middle-state` | REFUTED | uL = 0, uR = 1/5 |
| BA-08 | part 2, at the flux level (the printed claim says they differ) | `broken-flux-equality-murman-godunov-transonic` | REFUTED (the printed claim, at a point) | uL = -2, uR = 1: 1/2 against 0 |
| BA-09 | reading B; BA-10 part 3 (the fix's flux at x/t = 0) | `flux-equality-entropy-fix-godunov-transonic` | VERIFIED | |
| BA-09 | twin: q_m = (uL + uR)/2 | `broken-flux-equality-entropy-fix-godunov-transonic` | REFUTED | uL = -1, uR = 7/6 |
| BA-11 | speeds uL/2, uR/2 give q_m = 0 | `flux-equality-hll-sonic-speeds-middle-state` | VERIFIED | |
| BA-11 | twin: the usual speeds | `broken-flux-equality-hll-sonic-speeds-middle-state` | REFUTED | uL = -1, uR = 0 |
| BA-11 | as a solver: Godunov at a transonic rarefaction | `flux-equality-hll-sonic-speeds-godunov-transonic` | VERIFIED | |
| BA-11 | twin: on all states | `broken-flux-equality-hll-sonic-speeds-godunov-plane` | REFUTED | uL = 1/2, uR = 1 |
| (none) | the single-wave flux on all states | `broken-flux-equality-murman-godunov-plane` | REFUTED | uL = -2, uR = 1 |
| (item 7) | the written forms of the Godunov flux | `flux-equality-godunov-max-form`, `-square-form`, `-max-form-square-form` | VERIFIED (all three) | |
| (item 7) | twin: max replaced by min | `broken-flux-equality-godunov-min-form` | REFUTED | uL = 1/2, uR = 1 |

### Note: the normal form now closes the max form's UNKNOWNs

The item 7 row stays as it is. When it was written, the scheme `godunov-max-form` (the same flux, written with max)
had `consistent` UNKNOWN: F(u, u) - f(u) kept the atom sqrt(u^4/4), which the normal form did not reduce. Its
`correct_shock_speed` and `selects_entropy_solution` were NOT_REFUTED, because their monotonicity rows also require
consistency. The normal form now takes the square root of an exact square (`physverify/schemes/poly.py`, `sqrt`):
sqrt(u^4/4) = u^2/2, which is non-negative by form. So `consistent` is VERIFIED and those two claims are VERIFIED
too. `entropy_stable_tadmor` and the semi-discrete claim stay UNKNOWN: Tadmor's sign cells 2 to 5 get no
certificate. That is a limit of the cells, not of the normal form. The broken twins stay REFUTED. All before and
after verdicts are listed in `research/normal-form-sqrt/VERDICT_DIFF.md`.

## Not stated, and why

- BA-05 (all parts) and BA-12 (all parts): statements about runs, limits and convergence, with PyClaw's
  configuration. They are not flux equalities. BA-12 part 1 ("the fix has no effect off the transonic case") could
  be stated at the flux level once a spec writes PyClaw's entropy-fixed solver as one flux; no spec does yet.
- BA-02 part 2: an argument about one-step updates (both solutions conservative, one cell affected, a CFL bound
  that is not printed), not an identity between fluxes.
- BA-08 parts 1 and 3: part 1 is the structure of the exact Riemann solution (a PDE statement). The generated
  Godunov branches use it, but the form does not state it. Part 3 is convergence. Part 2 is stated as an equality,
  and its REFUTED shows that the fluxes differ at one transonic point. That they differ at every transonic point is
  an inequality, which the form cannot say.
- BA-09 reading A: a definition plus the conservation identity W1 + W2 = uR - uL, which holds by substitution
  and says nothing about the solver. We left it out rather than pad the list.
- BA-10 parts 1 and 2: PDE facts (f'(0) = 0; the fan takes the value 0 on x/t = 0). The Godunov generator computes
  the sonic point -b/(2a) but does not report it as a claim. Part 3: the substitutions W1 = -q_l, s1 = q_l/2, ...
  are trivially statable, but the signs s1 < 0 < s2 are inequalities, which the form does not state. The fix's flux
  at x/t = 0 is stated (`flux-equality-entropy-fix-godunov-transonic`).
- BA-03 and BA-04 readings about fluctuations (PyClaw's wave-propagation form) rather than fluxes: not stated.
