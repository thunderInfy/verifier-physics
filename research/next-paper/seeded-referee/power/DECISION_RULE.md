# Seeded referee: decision rule for the confirmatory stratum and cap

Team decision, dated 16 Dec 2026. Fixed before any simulation code was written or run, and before any referee
output exists. The power simulation (`sim.py`, `SIM.md`) applies this rule mechanically; this file is not changed
after it is committed.

## Strata, narrowest first

- (S1) TRUE-only: certified-MISMATCH plants Lean-proved TRUE and not EQUIVALENT.
- (S2) not-known-false: certified-MISMATCH plants that are Lean-TRUE or UNKNOWN of the exhausted kind, from atoms
  O, C, D, D-mono only.
- (S3) all certified-MISMATCH plants of the confirmatory atoms.

N and Q-b are 0 TRUE by construction (the negation of a Lean-proved statement is false), so they are never in S1 or
S2; known-FALSE plants are a secondary, descriptive stratum.

## Caps

- (K1) default: at most 1 plant per base per atom (rounds over bases as PREREG section 8 draws them).
- (K2) ladder: at most 2 sites per base per atom, further rounds by the same hash; cluster bootstrap and effective n
  stated.

## Non-inferiority margin

NI margin 0.15, fixed. It encodes the difference that matters and is never moved to rescue power.

## Planning cell

True catch p = 0.7 for both rater and B1 (true difference 0), rater-B1 per-plant correlation rho = 0.3,
within-spec-file intraclass correlation 0.1. Other cells are reported, never used for the decision.

## Rule (verbatim)

'The confirmatory stratum is chosen from S1 (TRUE-only) and S2 (not known false; S1 is a subset of S2) at the
planning cell (p 0.7 for rater and B1, rho 0.3, spec-file ICC 0.1, NI margin 0.15). It is the narrowest of S1, S2
with planning power >= 0.8 under K1 (at most 1 plant per base per atom); if neither reaches 0.8 under K1, the
narrowest that reaches it under K2 (at most 2 sites per base per atom); if neither reaches it under K2, S2 under K2
with a smaller-n confirmatory test whose power is printed in the abstract. S3 (all certified) is computed and
reported, never selected. Every other cell is reported, never decisive.'

## Removed from supply before the simulation

- Plants graded EQUIVALENT (from supply.json / results.json; C's consistency identities).
- Same-binder O-swaps (bound-variable renames, e.g. O08).
- Every D rule-a plant (rule a is being dropped).
