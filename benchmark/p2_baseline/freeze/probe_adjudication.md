# Paper 2 baseline: per-item adjudication of the synthetic probe

**Drafted by a worker, to be checked by the team, no specialist.** The probe (`benchmark/p2_baseline/probe/probe.json`)
is synthetic, written from the spec by a clean-room model session, not outside text. Its key was not edited.

Source of the outcomes: `benchmark/p2_baseline/freeze_run.py` (report in `freeze/report.txt`). The baseline's
claims are typed by `benchmark/reading_layer_b.py` (`apply`, R1a) and sorted by `score.py` (`outcome_layer_a`). An
item agrees with the key when the baseline states it in full and every claim has the key's layer-A fields
(`scope`, `class_family`, `instance_name`, `class_params`, `property`, `property_params`, `quantifier`,
`polarity`, `direction`, `hypotheses`) and the key's layer-B kind (ties in `alternative`, `sub_checks`, `quote`
and `note` are not compared). No item agrees (raw 0/20), so all 20 are
adjudicated.

## How a verdict is given

The question is who is wrong about the disagreement, read against `benchmark/READING_POLICY.md` (cited as
"policy", section and rule) and the frozen layer B (rows cited as B<nn>), not against the meaning of the sentence
alone:

- **baseline-wrong**: the sentence, read by the policy, has a claim layer B types, and the baseline did not state
  it in full with the right fields. If the key also has a field the policy reads differently, but the corrected
  reading keeps a kind, the verdict stays baseline-wrong and the key's field error is listed as a note.
- **key-field-error**: the key has a field the sentence does not print (or the policy reads differently), and the
  baseline has the policy's reading, so it matched the corrected key.
- **kind-unreachable-under-frozen-layer-B**: the sentence is a spec-correct in-full sentence, but its claim gets no
  kind from our frozen registry and layer B, so "none" is the frozen pipeline's right outcome. This is a gap in OUR
  registry / layer B, not an error in the key; it is reported next to the translator's `no-kind` as "our
  omissions" (its own row, never summed with class-of-schemes).
- **ambiguous**: the policy allows readings that lead to different outcomes.

Each corrected reading was checked with `reading_layer_b.lookup` (and `reading_schema.validate_claim`).
Key-field-error, kind-unreachable and ambiguous items leave the rate-B denominator.

The freeze entry (`benchmark/prereg/20261211T045214Z-paper2-nonmodel-baseline-freeze.md`) gave these five items
one label, "key-wrong"; the freeze relabel entry (`benchmark/prereg/*-paper2-nonmodel-baseline-freeze-relabel.md`)
split it into the two labels above. The items, the outcomes and every count are unchanged.

## Rows

| id | baseline outcome | key | verdict | reason |
|---|---|---|---|---|
| probe:01 | none: whole refusal, unparsed (`no-property-word`) | in full, `consistent` (B13) | baseline-wrong | "collapses to the physical flux: F(w, w) = w^2/2" has no listed wording (policy 4.3 picks the tag by wording), so it reads as `consistency` by definition or as `stated_formula` (equality) by the display; both readings are typed (B13 `consistent`, B31 `stated_identity`), so the refusal is wrong either way. |
| probe:02 | none: whole, unparsed (`no-property-word`) | in full, `conservative` (B12) | baseline-wrong | "leaves the discrete mass unchanged" is the policy's `conservation` wording ("without changing the (cell) average", 4.3); the periodic mesh gives `boundary_condition` (4.4: "periodic or zero boundary conditions"), as the key has it. Key note: `dimension` 1 is not printed (2.11: "Burgers' equation" and an update in f(u) are not a printed PDE; policy gives `unspecified`); the kind is unchanged. |
| probe:03 | none: whole, unparsed (`no-property-word`) | in full, `positive_under_cfl` (B24) | kind-unreachable-under-frozen-layer-B | The name `lax_friedrichs` is a mark of `central_scheme` (policy 2.8, 2.3 takes the first family that fits: 13 before 17); B24 asks for `linear_scheme`, and no row types `positivity` on a `central_scheme` instance (lookup: `claim-kind-missing`, `no_row`). The policy's reading has no kind, so "none" is the right outcome (the baseline's reason, `unparsed`, is not the right reason). Also `points` 3 is not printed (4.2). |
| probe:04 | none: claim untyped (`claim-kind-missing`) | in full, `monotone_under_cfl` (B25) | baseline-wrong | The baseline missed the printed bound "λ max_j \|u_j^n\| ≤ 1" (policy 1.3: `universal_range`, `cfl_bound`; it wrote `unstated`/`unstated:cfl`), the name (4.2: `other:engquist_osher`, not `unnamed`), the dimension printed in the `scheme` field PDE (2.11) and the direction; with them B25 types it. Key note: `points` 3 is arguable ("the three arguments"). |
| probe:05 | none: whole, unparsed (`condition-untagged`) | in full, `selects_entropy_solution_semidiscrete` | kind-unreachable-under-frozen-layer-B | The key's layer-A claim (`convergence`, `limit: entropy_solution`) is the policy's reading ("converge ... to the entropy solution" claims convergence; `limit_entropy_solution` is for a limit whose convergence is assumed, 4.3), but the frozen layer B gives it no kind (`claim-kind-missing`): B27 asks for `limit_entropy_solution`. The key's kind is one layer B never gives this claim, so "none" is the right outcome. |
| probe:06 | none: whole, unparsed (`no-property-word`) | in full, `consistent_order_p` (B15) | baseline-wrong | "local truncation error of size O(Δx^2)" is `order_of_accuracy` wording (4.3: "truncation error"); B15 types it. Key notes (fixed-Δt tagging): "with ν kept fixed" prints no number, so `quantifier.cfl` is `not_applicable` (1.3 has no row; 1.4 lists `order_of_accuracy`) with the tag `mesh_condition` ("fixed dt/dx", 4.4), not `fixed`; `points` and `order` are not printed (4.2). The kind is unchanged with these corrections. |
| probe:07 | none: whole, unparsed (`negation`) | in full, `exact_order_p` | kind-unreachable-under-frozen-layer-B | `exact_order_p` is a kind no row of layer B reaches (module docstring of `reading_layer_b.py`); an `order_of_accuracy` claim with `bound: exactly` gets `claim-kind-missing`. "None" is the right outcome under R1a. |
| probe:08 | none: whole, no-kind (`property-without-kind:stated_formula`) | in full, `von_neumann_stable_under_cfl` (B19) | baseline-wrong | "ℓ²-stable in the sense of von Neumann" is `stability`, sense `l2` (4.3), under the printed range −1 ≤ ν ≤ 1 (`universal_range`, `cfl_bound`); the baseline read the display \|g(θ)\| ≤ 1 instead of the property word. Key note: `points` 3 not printed. |
| probe:09 | none: whole, class-of-schemes (`generic-bare-subject`) | in full, `stable_for_small_cfl` (B20) | baseline-wrong | "Fromm's scheme" is one named scheme whose update the `scheme` field prints (policy 2.7: `instance`, `other:fromm`), not a bare generic subject; "once the Courant number is small enough" is `existential_bound`/`cfl_some` (1.3). Key note: `points` 4 not printed. |
| probe:10 | none: whole, unparsed (`no-property-word`) | in full, `converges_order_p` (B18) | baseline-wrong | "converges ... with global error O(Δx^2)" is `convergence_rate` wording (4.3: "error is O(h^p)"); "for every fixed ratio" is `unconditional` (1.3: "for any dt"). Key notes: `points` 3 not printed; "fixed ratio" also gives `mesh_condition` (4.4), which the key omits; the kind is unchanged. |
| probe:11 | none: whole, unparsed (`no-property-word`) | in full, `correct_shock_speed` (B30) | baseline-wrong | The sentence states the shock speed of the limit (`shock_speed`, 4.3 by definition) or, by the printed speed, a `stated_formula` equality; both are typed (B30, B31). Key notes (fixed-Δt tagging): "Δt/Δx held fixed" prints no number, so `cfl` is `unstated` with `unstated:cfl` (1.4, 3.3) and the tag `mesh_condition`, not `fixed`; `points` not printed. The kind is unchanged. |
| probe:12 | none: whole, unparsed (`negation`) | in full, `tvd_under_cfl` (B21) | baseline-wrong | "does not increase the total variation" is `tvd` wording ("total variation non-increasing", 4.3), under the printed range 0 ≤ ν ≤ 1; periodic data → `boundary_condition` (4.4), as the key has it. The key's family `limited_scheme` is arguable (the minmod limiter is fixed, not free, 4.1 row 14), but B21 takes any family (lookup gives `tvd_under_cfl` for `limited_scheme`, `conservative_scheme` and `general_scheme`). |
| probe:13 | none: claim untyped (`claim-kind-missing`) | in full, `local_max_principle_under_cfl` (B22) | baseline-wrong | The baseline missed the printed bound "When 0 ≤ ν ≤ 1" (`universal_range`, `cfl_bound`; it wrote `unstated`) and read the bounds as `unspecified` where "min(u_{j−1}, u_j) ≤ ... ≤ max(...)" is `stencil` (4.3). Key note: `points` 2 not printed. |
| probe:14 | none: whole, no-kind (`property-without-kind:stated_formula`) | in full, `truncation_order_smooth_data` (B14) | baseline-wrong | "pointwise truncation error O(Δx^2)" at every grid point is `order_of_accuracy`, region `everywhere`; B14 types it. Key notes (fixed-Δt tagging): "at fixed Courant number" with no number is `cfl` `not_applicable` plus `mesh_condition`, not `fixed`; `points`/`order` not printed. The kind is unchanged. |
| probe:15 | none: claim untyped (`claim-kind-missing`) | in full, `converges_order_p_l1` (B16) | baseline-wrong | "the discrete L1 error ... decays like Δx" is `convergence_rate`, order 1, norm `l1`, at the printed ν = 0.8 (`fixed`, 1.3) on a named test (`data: specific`, 1.6); the baseline read a `stated_formula` on a `conservative_scheme` with no problem. Key notes (periodicity): "On the periodic test" gives `boundary_condition` (4.4), which the key omits; `points` 2 not printed. The kind is unchanged. |
| probe:16 | in full: `stated_identity` (B31) | in full, `stated_identity` (B31) | key-field-error | The only difference is the key's `class_params.points` 3, which the sentence does not print (4.2: present only when the sentence prints it as an attribute, "three-point"; 2.12). The baseline's reading is the policy's. |
| probe:17 | none: claim untyped (`claim-kind-missing`) | in full, `ssp_coefficient` (B11) | baseline-wrong | "has strong-stability-preserving coefficient C = 0" is `ssp_coefficient`, `claim: value` (4.3); the baseline read `stability` from "stability". Key note: for families 1-4 only the words "explicit"/"implicit" fix `time` (4.2, 2.10), so `time` is `unspecified`, not `explicit`; the kind is unchanged. |
| probe:18 | none: claim untyped (`class_kind_missing`) | in full, `eno_sign_property` (B08) | baseline-wrong | The `scheme` field prints the interpolant's formula, so the subject is one reconstruction (2.7: `instance`), and "the jump ... has the sign of w_{i+1} − w_i" is the `sign_property` definition (4.3); the baseline read a class (`quantifier.scheme` universal) `stated_formula` of family `eno`, which no row types. |
| probe:19 | none: whole, unparsed (`no-property-word`) | in full, `cell_average_max_principle` (B04) | baseline-wrong | "lies in [m, M]" is `maximum_principle` wording (4.3, bounds `global`) under the printed 0 ≤ λ ≤ 1/6; B04 types it at either scope (`scope` instance or class: the free quadratics p_j could make it a class by 2.1), so the outcome is in full either way. |
| probe:20 | none: claim untyped (`class_kind_missing`) | in full, `discrete_momentum_conserved` | kind-unreachable-under-frozen-layer-B | `discrete_momentum_conserved` is a kind of the variational layer, which no row of layer B reaches (module docstring); the key's own claim (`conserves_functional`) gets `claim-kind-missing`. "None" is the right outcome under R1a. |

## Counts

- baseline-wrong 15, key-field-error 1 (probe:16), kind-unreachable-under-frozen-layer-B 4 (probe:03, :05, :07,
  :20), ambiguous 0.
- Rate B (R6/C3 on the probe): in full and correct 0/15 (20 items minus 1 key-field-error minus 4
  kind-unreachable minus 0 ambiguous).
- Our omissions on the probe, each its own row and never summed with class-of-schemes: the translator's `no-kind`
  2 (probe:08, :14), kind-unreachable-under-frozen-layer-B 4.
- Fewer than half of the 15 remaining items are stated in full, so reading (a)'s in-full clause is **UNDERPOWERED**.
- Of the 5 items left out of the denominator, the baseline's outcome is the corrected key's in all 5: probe:16 in full with the
  policy's reading, and probe:03, :05, :07, :20 "none". In the four "none" cases the baseline refused for a reason
  that is not the right one (`unparsed`, or an untyped claim on the wrong family), so these are right outcomes for
  the wrong reason and say nothing for the baseline's competence. If probe:16 were counted against a corrected key,
  rate B would be 1/16; the rule leaves it out, and 1/16 is also below half.

## The expected key error patterns

- Fixed Δt tagging: the key writes `quantifier.cfl: fixed` for "ν kept fixed", "Δt/Δx held fixed" and "at fixed
  Courant number" (probe:06, :11, :14), where the policy keeps `fixed` for one printed CFL number (1.3) and tags a
  fixed ratio `mesh_condition` (4.4). This is a field error in the key, but it does not change the kind in any of
  the three, and the baseline refused all three, so none of them is a key-field-error.
- Periodicity: the key's convention (periodicity stated → `boundary_condition`) is the policy's (4.4). The key
  applies it on probe:02 and :12, and omits it on probe:15 (a note, the kind is unchanged).
- `points` 2-4 written where the sentence prints no stencil width (probe:03, :08, :09, :10, :11, :13, :15, :16, and
  `order` on :06, :14): the most frequent key error. It decides only probe:16.
- Kinds layer B never gives (probe:03 on a `central_scheme` instance, probe:05, :07, :20): the probe author worked
  from the claim-kinds spec without layer B, which R2a also withheld from the rule author. These sentences are
  correct by the spec; they are kind-unreachable-under-frozen-layer-B, our gap, not key errors.
