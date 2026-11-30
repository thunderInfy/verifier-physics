# The comparison, fixed before the first run

Written and committed on 2026-11-30, before any solver was asked about any sentence of `cases.json`. What had
been run before this commit: one hand-written query to see that the two wheels import and answer (is
`0 <= nu <= 101/100, u >= 0, (1 - nu)*u < 0` satisfiable: both said yes), and `encode.py` on a few specs
without a solver, to read the sentences it prints. The checker's verdicts (pin `dbcf669` and main) were known
for most cases from the documents and the sweep table.

## What is compared

For each case of `cases.json`: the checker's verdict of the kind's claim, at the pin and on main, against the
outcome of each solver (z3, cvc5) on the sentence of `ENCODING.md`. A solver outcome is `holds` (the negation
is unsatisfiable), `fails` (satisfiable, with a model), `unknown`, `timeout` (60 s wall clock), `memory`
(2 GB of address space) or `not_encoded`.

Only the `holds` column is compared. `well_formed` (section 2 of `ENCODING.md`) is reported beside it and
enters no agreement count.

## Agreement and disagreement

By the relation of the sentence to the claim (the last column of the table of kinds):

| Relation | Checker | Solver | Counted as |
|---|---|---|---|
| equivalent | `VERIFIED` | `holds` | agreement |
| equivalent | `REFUTED` | `fails` | agreement |
| equivalent | `VERIFIED` | `fails` | DISAGREEMENT |
| equivalent | `REFUTED` | `holds` | DISAGREEMENT |
| necessary | `VERIFIED` | `fails` | DISAGREEMENT |
| necessary | `REFUTED` | `fails` | agreement |
| necessary | `VERIFIED` | `holds` | consistent (the sentence is weaker than the claim; not an agreement) |
| necessary | `REFUTED` | `holds` | not compared (the claim can fail on a grid the sentence does not have) |
| sufficient | `VERIFIED` | `holds` | agreement |
| sufficient | `REFUTED` | `holds` | DISAGREEMENT |
| sufficient | any | `fails` | not compared |

- `UNKNOWN`, `NOT_APPLICABLE` and an exception of the checker: not compared; the solver outcome is reported.
- `NOT_REFUTED`, `REFUTED_EMPIRICALLY`, `SUSPICIOUS`: float studies; none of the encoded kinds is decided by
  one. If one appears it is not compared.
- `INCONSISTENT`: reported as a fault of the checker, whatever the solver says.
- `unknown`, `timeout`, `memory`, `not_encoded`: their own outcomes, never an agreement and never a
  disagreement.
- A `fails` whose model is rational and does NOT violate the sentence on exact substitution is a fault of the
  solver or of our reading of its model: reported as such, and counted as `unknown`.
- A `fails` whose model is not rational is counted as `fails`, marked "witness not checked".

## When the two solvers differ

`holds` from one and `fails` from the other on the same text: reported as a solver disagreement, the case is
compared with neither, and the witness of the `fails` is substituted exactly to say which one is wrong if it
can be said. One decided and the other `unknown` / `timeout` / `memory`: the decided one is compared, and the
case is counted as decided by one solver.

## The known faults

For the inputs of the empty-set family (`positive_cfl`, `tvd_cfl` reversed; `monotone_cfl`,
`entropy_stability.cfl` negative) we expect `well_formed: no` and `holds: holds`, hence an AGREEMENT with the
pin's wrong `VERIFIED` in the compared column: the solver cannot see the fault, the well-formedness rule does.
For the empty list of `hypotheses` we expect `well_formed: no` and `fails` (no hypothesis is a larger domain,
not an empty one), hence a disagreement with the pin. If a run shows otherwise the report says so first.

## No retuning

A disagreement is reported as found. The encoding is not changed after a run to remove one, except for an
encoding ERROR (the sentence did not say what `ENCODING.md` says, or `ENCODING.md` misread the kind's
statement), and every such change is listed in `RESULTS.md` with the case, the old and the new sentence and the
outcome before and after. The cases are not changed after the first run either, except to add cases; a removed
case is listed with the reason.
