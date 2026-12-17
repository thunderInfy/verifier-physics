# Brief-reading pilot: decision after the analysis

Written 2026-12-17, AFTER pilot_analyze.py produced pilot.md, by people who had seen the results (unblinded). It
records a decision about what to do next; it changes nothing in PILOT.md, the runs or pilot.md.

## The recorded outcome
PILOT.md section 6 gives G = 11, F = 2, R = 2, T = 6: **INCONCLUSIVE**. The record stays INCONCLUSIVE. We do not
relabel it because G looks large.

## Decision
1. A confirmatory study is worth building only on a fresh population of exactly refuted bases, and only if that
   population reaches **40 distinct bases**. Today's candidate pool (the broken schemes and broken identities in
   `specs/burgers.json`) is about 25, so the gate is not met. We will grow it in this order:
   1. mutation operators applied by rule to every correct scheme (scale the flux, flip a sign, widen the CFL bound,
      drop the entropy fix, ...), instead of hand-picked broken twins;
   2. a second PDE, later.

   Only bases the checker refutes on an exact path (not a float-only path such as a measured convergence order)
   count, and bases that refute the same claim in the same way count once. If the pool is still under 40, there
   is no confirmatory study, the pilot stands as exploratory only, and the next paper says so.
2. Why it is worth building: v2 caught 13/13 N clusters against 2/13 for the current brief, a gain of 11 against a
   repeat difference of R = 2 for the same brief run twice. Why nothing can be claimed from it: both F flags are
   faithful statements with a leading ¬ that are true, so v2 may only have moved the referee's threshold for a
   leading ¬ in both directions. That hypothesis is what a confirmatory study must rule out, so it is built in as a
   test (item 3).
3. Design of a confirmatory study, if the gate is met:
   - k >= 3 runs per arm per bundle; the unit of analysis is the bundle, averaging over its runs.
   - The faithful stratum of refuted claims with a leading ¬ is a co-primary guard with its own non-inferiority
     bound, not a secondary endpoint: trading missed negations for flagged true negations is not an improvement.
   - The power calculation sizes that stratum first. The pool generator emits the faithful ¬-claim for every
     refuted base, so the stratum grows with the pool.
4. The confirmatory preregistration states in its first line that the v2 brief asks the referee to judge truth,
   which makes it a different instrument from the SR referee.
5. Filler: the v2 differences on filler plants (r976563/C01, r976563/C18, r976563/O33) also appear in the repeat of
   the current brief, so we read them as run noise. We mention them and claim nothing.

## Disclosures
- The team's CTO saw part of one run's output (the tail of row 1's audit, r496990/v2) and per-run match/mismatch counts in
  worker reports while the runs came in, before the analysis.
- The team's CEO read only call 7 of row 11's audit (for the adjudication) before the analysis, and then the
  counts as reported from pilot.md.
