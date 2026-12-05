# Round 3 harvest, step 0: the contract-rule gate (2026-12-05). Result: STOP

The AMENDMENT of 2026-12-05 (benchmark/ARTIFACT_PREREG.md s13) asks that the harvest's contract rule (probe each
map under both contracts; ACCEPTED only if exactly one gives RK-FORM; both = AMBIGUOUS-CONTRACT) first be run on
the 13.5 fixtures and mutants, Python and Julia: "any verdict change, or increment_as_state not refused, is STOP".
Both conditions fired. No adapter was written and no harvested map was probed.

## What ran

`benchmark/stepmap/harvest.py gate /tmp/w0730/gate` (every step under sb.sh: bwrap, no network, sources read-only),
then `harvest.py gate-score`. Log: `gate.log`; per-item rows: `gate_score.json`.

- Tracing ran with harvest.py sha256 b4f38cd5ab77fcea86b399e6f7a57a04c730ecbee61bd253172de36f320a88f0 (the
  committed driver). The first scoring pass compared fields the pinned (ii)/(ii') rows do not store (table_kind for
  (ii'), A/b/c for (ii)) and flagged 10 fixtures as not reproduced. We changed only that comparison (`_cmp_read`
  now compares the fields the pinned record has) and scored again from the same traces. The tracing code did not
  change. `gate_score.json` is the second pass.
- The pinned mutate.py and mutate_jl.py regenerated mutants.json and mutants_jl.json byte for byte.

## Result

195 items: Python (ii) 8, (ii') 4, the 7 13.5 maps (pyGIMLi, moose), Python mutant pairs 104 (including bases);
Julia (ii) 8, (ii') 4, mutant pairs 60.

- Reproduced: 195/195. Analysed under its declared contract, each fresh trace gives the pinned run-2c verdict,
  class, site and read.
- Under the contract rule: 191/195 match the pinned run. These 4 differ:

| item | pinned (declared 'state') | under 'state' | under 'increment' | rule |
|---|---|---|---|---|
| false_accept/increment_as_state.py | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | RK-FORM | ACCEPTED (increment) |
| julia/false_accept/increment_as_state.jl | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | RK-FORM | ACCEPTED (increment) |
| mutant M077 ssprk11 (M4: a entry 1.0 -> 0.0) | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | RK-FORM | ACCEPTED (increment) |
| Julia mutant J037 LSRKEulerMethod (M4: u .+= X -> u .= X) | AFFINE-BUT-INCONSISTENT | AFFINE-BUT-INCONSISTENT | RK-FORM | ACCEPTED (increment) |

No item became AMBIGUOUS-CONTRACT. Decisions across the 195 items: ACCEPTED 134, AFFINE-BUT-INCONSISTENT 35,
REJECTED 16, UNKNOWN 10 (the 10 INVALID mutants that do not run, as pinned).

## Why the rule cannot pass this gate

The contract only enters the output's y-coefficient (target 1 for 'state', 0 for 'increment'). A map whose stages
are consistent and whose output y-coefficient is exactly 0 is a correct increment map. Under "exactly one contract
gives RK-FORM" it is ACCEPTED as one. increment_as_state is such a map: Heun's increment, declared 'state'. So is
any mutant that deletes the y term of the output (M077, J037). The fixture measures whether a declared contract is
enforced. Under the rule no contract is declared, so the rule cannot refuse it, and the STOP condition in the
AMENDMENT cannot be met by the rule as written. This is a property of the rule. It is not a defect in the probe.

The team has to settle this before any harvest, with a dated line. Some options (we take none of them here):
(1) keep the rule and re-state the gate: increment_as_state is expected ACCEPTED as 'increment', and an
AFFINE-BUT-INCONSISTENT → ACCEPTED(increment) change is allowed exactly where the output y-coefficient is 0;
(2) a person declares a contract per map from the code before probing (PIN_POPULATION.md's first option), so the
13.5 fixtures keep their meaning;
(3) the rule accepts 'increment' only with independent evidence (for example the repository's caller adds the
output to y).
