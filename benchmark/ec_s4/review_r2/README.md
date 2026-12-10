# Stage 4 reader, review round 2: mutation testing with an independent ground truth (toys only)

Blind: written without opening any harvested source, the round-1 adversarial test file, or the history of the
reader's earlier commits. Every Julia text here is printed by our generator.

The question: on a large, systematic set of toy fluxes, how many does the reader call VERIFIED that are not entropy
conservative (or not consistent)? And how many does it call REFUTED that are?

## Files

- `r2_tree.py`: expression trees and their evaluation (exact `Fraction` where the formula is rational, mpmath at 60
  digits for log, sqrt and the log mean). Imports nothing from `../reader/`.
- `r2_seeds.py`: the seed fluxes, from the published formulas: Burgers (u_L^2 + u_L u_R + u_R^2)/6 (orientation and
  normal), Chandrashekar-type and Ranocha-type Euler fluxes in 1D and 2D (orientation, and normal in 2D), and the
  flat-bottom shallow-water flux of Fjordholm, Mishra and Tadmor in 1D and 2D (11 seeds).
- `r2_truth.py`: ground truth from the TREE: the Tadmor residual (v_R - v_L) . F - (psi_R - psi_L) and the consistency
  residual F(u, u) - f(u) at 24 seeded random admissible states (gamma, g and the normal drawn too; a distribution
  unrelated to the reader's witness grid). 'not EC' if any residual > 1e-30, 'EC' if all < 1e-40, else 'undecided'.
  Entropy pairs as in prereg M3.
- `r2_mutate.py`: mutation operators (sign flip, swap L/R, swap n1/n2, swap v1/v2, mean replacement among arithmetic /
  logarithmic / geometric / product, ln_mean <-> inv_ln_mean, constant change, drop term, duplicate term, gamma - 1 ->
  gamma / 0.4 / gamma - 2, a term vanishing at a special parameter value or on a submanifold, sqrt of a square,
  wrong component for one orientation) and equivalence-preserving rewrites (reassociate, commute, 0.5x / x/2 /
  x*inv(2), muladd / fma, swapped mean arguments, sqrt(x^2) of a positive x, x/(ab) -> x/a/b) and printing styles
  (rational / integer-division constants, (a+b)/2, a same-file avg helper, a cons2prim function, let block,
  destructuring, tuple returns, if-assign / ternary / ifelse branches).
- `r2_surface.py`: Julia surface variants where a reading slip changes the meaning; each records the Julia meaning as
  a tree. Semantics in `SEMANTICS.md`.
- `r2_printer.py`: prints a tree as Julia (minimal parentheses by Julia precedence).
- `r2_run.py`: builds the cases, labels them, prints them, runs the reader, tabulates.
- `r2c_seeds3d.py`, `r2c_mutate3d.py`: batch C, 3D compressible Euler (Chandrashekar-type and Ranocha-type, each in
  orientation 1/2/3 and normal form), written out per component; the batch A operators with 3D component swaps
  (n_i <-> n_j, v_i <-> v_j over 1..3) and a swap of two orientation bodies. `--batch C` (seed `GEN_SEED_C`) runs
  them with the batch A and B surface variants. Ismail-Roe is not covered.
- `COUNTS.md`: the counts before any fix, then after. `--retabulate JSONL --markdown FILE` rewrites the tables of
  an earlier run with the freeze lines (verdict splits, Julia-error rows, rule of three).

## Run

    uv run python benchmark/ec_s4/review_r2/r2_run.py --out /tmp/r2.jsonl --summary /tmp/r2-summary.json

(~15 min on the 2-CPU VM; `--quick` uses 4 seeds, ~5 min). `tests/test_ec_s4_review_r2.py` runs a fixed seeded
subset in well under a minute.
