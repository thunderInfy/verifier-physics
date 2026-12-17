# Closed-implication sensitivity check, v2 (revised after v1's class counts): rule file (PREREG.md, Amendment 5, 2026-12-17)

This file fixes, before any v2 run on a target, how rule v2 decides one target. v2 is v1 (`implication/RULES.md`)
with one addition, a printing pass; everything else is v1's, by import, unchanged: the harness normaliser, the
abstraction, the matcher, the three obligations, the tactic battery, the budgets, the classes and the vacuity guard.
The code is `printing.py` (the pass and one target's plan) and `run_v2.py` (the run over `key/key.json`, beside
v1); both import v1's `abstract.py` and `run.py`, which are not changed. The equivalence tactic was chosen on the
synthetic pairs of `test_v2.py` alone (section 6). This rule was revised after v1's class counts were seen. Those
counts are an output of the matcher, not of any rater, B1 or scored file, none of which was read.

Its results are a second SENSITIVITY set, labelled "v2 (revised after v1's class counts)", printed beside v1's,
never instead of them. No confirmatory row, bar or decision of PREREG sections 14 or 16 reads them. The proved count
is still a lower bound.

## 1. Where the pass runs

For each target, both statements go through v1's section 1 (`abstract.prepare`: the harness normaliser, N1, N2 with
`a` from the unit's spec). The printing pass then runs on the two normalised terms, and v1's abstraction and matcher
(v1 sections 2 and 3) run on the printed terms. A normaliser failure is v1's class with v1's reason; the pass is not
applied.

## 2. The printing steps

Applied in this order (`printing.STEPS` lists them by name):

- **P3** (both statements): a leading `∃ nu` (the first binder of a leading `∃`, under at most one leading `¬`),
  typed `ℝ` or untyped, becomes `∃ (lam : ℝ)` with `nu := a * lam` in the body: the harness's N2 step for `∀ nu`,
  applied the same way to `∃ nu`, with the same `a` (the unit's spec). No `a`, or the name `lam` already used in the
  statement: no change.
- **P4** (the plant only): an untyped binder of a plant scheme site gets the reference's binder type at the same site
  and position. It applies only when the plant's site predicates are the reference's, in order, the two site lambdas
  bind as many names, no binder is in brackets, and every reference binder is typed.
- **P2** (both): `((1 : ℝ) * x)` and `(x * (1 : ℝ))` become `x`.
- **P1** (both): numeral ascriptions go to one printed form, the bare one. `(n : ℝ)` and `(n : ℕ)` become `n` for a
  numeral `n`, and `((p / q) : ℝ)` becomes `(p / q)`; so `((p : ℝ) / q)` and `((p / q) : ℝ)` both print `(p / q)`.
  Ascriptions to other types, and of non-numerals, stay.

P3 comes before P2 so that the `(1 : ℝ) * lam` P3 writes when `a = 1` goes; P2 comes before P1 so that it sees
`(1 : ℝ)`. A step that leaves a term unchanged is not recorded for it.

## 3. Soundness: what Lean must prove before the pass is used

The pass is not trusted. For each statement it changes, Lean proves `original ↔ printed` (original: the normalised
statement as v1 reads it; both printed by `leanterm.pr`), separately for the plant and for the reference, with the
one fixed tactic of section 4 and v1's budgets (faithful/prover.py, by import: 4000000 heartbeats, one retry at
8000000 for heartbeat errors, a failed batch run solo). When P4 typed a binder, the plant with P4 alone applied must
elaborate: Lean proves `S → S` for it with `intro h; exact h`.

With `plant ↔ plant'` and `ref ↔ ref'` proved, an implication proved between the printed terms for every scheme is
one between the originals (instantiate the opaque functions with the reference's site bodies: plant → plant' →
ref' → ref), and likewise for the vacuity guard and the converse.

The pass is applied to a target only when every check it needs is proved. Otherwise the target keeps v1's class,
v1's obligations and v1's reason, and the printing reason is recorded:

- `binder does not elaborate`: the P4 elaboration check is not proved (it is read first);
- `printing step unproved`: an equivalence is not proved;
- `no printing step changes either statement`: nothing to check; v1's class stands and nothing is sent to Lean.

When the pass is applied, the printed terms go through v1's abstraction and matcher. A class decided there before
Lean (`not shown: abstraction failed`, `not shown: edit inside the scheme`) is the v2 class; otherwise the three
obligations go through v1's battery and v1's classes (v1 section 6) decide.

## 4. The equivalence tactic

Every `original ↔ printed` check gets the same proof (`printing.EQUIV_TACTIC`):

```
first | exact Iff.rfl | (simp only [one_mul, mul_one]; done)
```

`Iff.rfl` closes every step that only changes how a term is printed, not what it elaborates to: P1 (a numeral in a
real or natural position elaborates the same with or without its ascription), P4 (the binder's type is what Lean
infers from the predicate) and P3 when `a = 1` together with P2 on a plant (the result is the original up to the
bound name). `simp only [one_mul, mul_one]` closes P2 on a statement whose `(1 : ℝ) * x` is a real product
(`1 * x` is not `x` by definition in `ℝ`): on the synthetic pairs, `Iff.rfl` alone fails the reference checks of
`p2-one-mul` and `p3-exists-nu`, and the simp branch alone proves every check the tactic proves. Nothing else: no
`ring_nf`, no `norm_num`, no `push_cast`. A printing that changes the meaning is not proved: in `meaning-change`,
P1 turns the real hypothesis `(0 : ℝ) < (1 : ℝ) / 2` into the bare `0 < 1 / 2`, which Lean elaborates in `ℕ`, where
it is false, so the equivalence is false (both statements elaborate; `Iff.rfl` fails and `simp` makes no progress).
Neither is P3 with `a ≠ 1` (a rescaling of the bound variable, which needs a witness: `p3-exists-nu-a2`). Those
targets keep v1's class. The P4 elaboration check's proof is `intro h; exact h` (`printing.ELAB_TACTIC`).

v1's battery, for the obligations, is unchanged:

```
first | (intro H h; exact h) | (intro H h; simpa using h) | (intro H h; grind) | (intro H h; simp only [LocalMaxPrinciple, MonotoneVec, MonotoneOn3, NonnegComb, TVD, Conserves] at *; aesop) | (intro H h; apply h; intros; linarith) | (intro H h; apply h; intros; exfalso; linarith) | (intro H; push_neg; grind)
```

## 5. Outputs

`python implication/v2/run_v2.py --targets key/key.json --out implication/v2/` (resumable: decided printing checks
are kept in `printing-records.jsonl`, decided obligations in `records.jsonl`, both by sha256) first recomputes v1's
decision for every target and stops if it is not the one in `implication/implication.json` (v1's obligations by
sha256, or v1's pre-Lean class and reason). It writes:

- `implication.json`: read by `abstract.drop_ambiguous` like v1's (`target_ids`, `targets` with `item_id` and
  `class`); per target also v1's class, the printing steps of each statement, the printed terms, each check's text,
  sha256, tactic and prover reason, whether the pass was applied and why not, and the obligations as v1 records them;
- `IMPLICATION.md`: v1's layout on the v2 classes, then the v1 class → v2 class table, the printing checks proved /
  not proved, the steps that changed each side, one row per target, and the printed statements of the proved and
  vacuous targets;
- `SHA256SUMS`.

## 6. The synthetic pairs and their Lean results

The pairs are in `test_v2.py` (written there from the library's predicates; none from key.json or a rater's output).
`test_synthetic_pairs_in_lean_match_the_committed_table` runs them through `run_v2.py` with Lean and checks this
table. It is deselected in the merge gate's wrapper and run locally.

| pair | v1 class | v2 class | printing |
|---|---|---|---|
| p1-real | not shown: edit inside the scheme | match-rule-ambiguous: proved | applied |
| p1-fraction | not shown: edit inside the scheme | match-rule-ambiguous: proved | applied |
| p1-nat | not shown: edit inside the scheme | match-rule-ambiguous: proved | applied |
| p2-one-mul | not shown: edit inside the scheme | match-rule-ambiguous: proved | applied |
| p3-exists-nu | not shown: edit inside the scheme | match-rule-ambiguous: proved | applied |
| p3-exists-nu-a2 | not shown: edit inside the scheme | not shown: edit inside the scheme | printing step unproved |
| p4-untyped | not shown: abstraction failed | match-rule-ambiguous: proved | applied |
| meaning-change | not shown: edit inside the scheme | not shown: edit inside the scheme | printing step unproved |
| binder-does-not-elaborate | not shown: abstraction failed | not shown: abstraction failed | binder does not elaborate |
| identity | match-rule-ambiguous: proved | match-rule-ambiguous: proved | no printing step changes either statement |

Every proved check is proved by each branch alone except the reference checks of `p2-one-mul` and `p3-exists-nu`,
which need the simp branch. In `binder-does-not-elaborate` the plant's untyped site binders are used as scalars
(`c - lam * (c - b)`); P4 gives them the reference's type `Fin 1 → ℝ`, the plant then does not elaborate, and the
elaboration check fails with `synthInstanceFailed`.
