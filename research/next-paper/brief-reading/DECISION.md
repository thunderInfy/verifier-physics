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

## Step 2: linear advection (pre-registered)
Written 2026-12-17, after the Burgers pool (benchmark/pools/refuted-burgers.json: 37 distinct exact bases, 34 under
the coarse reading below, gate NOT MET) and BEFORE any advection mutant was generated or any advection file was
checked: no advection verdict had been seen. This is the "second PDE" of item 1.

(a) No new operators and no edits to `physverify/pools/refuted.py` (not one line). Operators whose precondition
    fails on a linear flux skip with their own recorded reason. If the operators cannot run on the `schemes/`
    format without changing that module, that is reported and they are NOT adapted.
(b) The dedup key stays as frozen (`refuted.dedup_key`), with NO PDE field. An advection base equal to a Burgers
    base on claim, checker path and class collapses into it (undercounting is the safe direction).
(c) The gate is MET only if BOTH readings reach >= 40 distinct exact bases over the union (Burgers mutants +
    Burgers existing + advection mutants + advection existing): the frozen reading (`refuted.dedup_key`) and the
    coarse reading (`physverify/pools/step2.py`, `coarse_key`: the frozen key, except that every base on claim
    `conservative` whose class is a conservation residual the rule could not parse into a normal form, recorded by
    refuted.py as "residual unparsed <text>", has the single class "non-conservative update"; on the committed
    Burgers union it gives 34 against the frozen 37, tested).
(d) This is the last extension. If either reading is under 40, the pilot closes as exploratory, the next paper
    says so, and there is no third PDE.
(e) The correct advection schemes are the non-broken `schemes/advection-*.json` files (read by glob, not a hand
    list); the existing pool is the `schemes/broken-advection-*.json` files (6 today, also read by glob), checked
    the same way as the Burgers broken rows (`refuted.judge`, operator "none (hand-written)"). The Burgers side of
    the union is the committed refuted-burgers.json as it stands (its sha256 is recorded in the output), not a
    rerun.

Outcome (2026-12-17, benchmark/pools/refuted-advection.json, generated with the rule above unchanged):
the union reaches 45 distinct exact bases under the frozen reading and 42 under the coarse reading, so the gate is
MET on both. Advection adds 12 distinct exact bases (12 coarse), of which 4 collapse into Burgers bases under (b);
11 mutants were made and 25 (scheme, operator) pairs skipped with their own reasons; 0 MALFORMED, 0 INCONSISTENT.
