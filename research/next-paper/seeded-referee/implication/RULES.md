# Closed-implication sensitivity check: rule file (PREREG.md, Record 2026-12-17)

This file fixes, before any target obligation is run, how the check decides for one target (a planted statement and
its unit's reference statement) whether the match rule's implication "plant implies reference" holds for every
scheme, i.e. without unfolding the update or the flux. The code is `abstract.py` (abstraction, matcher, obligations,
classes) and `run.py` (the run over `key/key.json`); the battery was chosen on the synthetic pairs of `synthetic.py`
alone (`SYNTHETIC.md`). Its results are sensitivity and descriptive only: no confirmatory row and no decision of
PREREG sections 14 or 16 reads them.

## 1. Normalization

Both statements, the reference and the plant, are put through the harness normaliser identically, by import
(`harness/normalize.py`, `harness/leanterm.py`, unchanged): parse; N1 with the state binder `normalize.state_binder`
picks; N2 when the statement leads with `∀ nu`, with `a` from the unit's spec (`normalize.spec_a`, as
`equiv.normalization` reads it, never from the statement); then `leanterm.normalize` (`>`/`≥` turned round, `∉` as
`¬ ∈`, beta reduction). A parse or normalisation failure, or a leading `∀ nu` with no `a`, is class
`not shown: abstraction failed` with the reason.

## 2. The abstraction

A **scheme site** is an application of a library predicate whose update argument is a lambda over the stencil:
`NonnegComb`, `TVD`, `LocalMaxPrinciple`, `MonotoneVec` (one binder `w : Fin 5 → ℝ`; stencil values `w 0` ..
`w 4`), `MonotoneOn3 C (fun um1 u0 up1 : ℝ => ...)` (three real binders; the binders themselves) and
`Conserves D (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => ...)` (after N1; stencil values `qm2 0` .. `qp2 0`). Sites are
found in preorder and not searched inside.

In the reference, each site's lambda body (the update H, and with it the numerical flux F, which occurs only there)
is replaced by `H_i p_1 .. p_k s_1 .. s_n`: a fresh universally quantified opaque function `H_i : ℝ → .. → ℝ`
applied to the outer real binders the body reads (`lam`, params; in scope order) and to the stencil values, in
stencil order. Everything outside the sites stays concrete: the PDE flux where it occurs outside a site, the range
of `lam` / `nu`, `c`, the params, the CFL parameter, literals, arithmetic, and the library predicates, which a
tactic may unfold.

The abstraction fails (class `not shown: abstraction failed`, with the reason) when: the reference has no scheme
site (a consistency or entropy reference, whose flux is inlined at its arguments); a site body reads a stencil
binder other than as its stencil values (e.g. `w (k + 1)`); a site body reads an outer binder not typed `ℝ`; a
site lambda does not have its predicate's binder shape; the plant's sites are not the reference's (number, order
and predicate); or the plant already uses an `H_i` name it cannot avoid.

## 3. The matcher (one rule, mechanical)

The plant is expressed over the same `H_i` by first-order syntactic matching, site by site: the plant's site
binders are renamed positionally to the reference's; the reference's site body is the pattern, whose variables
are the inputs of `H_i` (the stencil values and the outer parameters the body reads); every other node (numerals,
names, operators, ascriptions, binders, predicate heads) must be equal, node for node, after the normalisation of
section 1 has been applied to both sides. A variable already bound must meet an equal term; a value may not mention
a name bound inside the body; plant binder names inside the body are renamed to the pattern's. The substitution
`σ` found gives `plant[H]`: the plant with each site body replaced by `H_i σ(p_1) .. σ(s_n)` (an input `σ` does
not bind stays itself).

There is no algebraic rewriting, no `ring_nf`, no search over forms, no item-by-item choice, no manual mapping and
no rescue. A failure to match is class `not shown: edit inside the scheme`. (So `(2 : ℝ) * (H)` against `H` is an
edit, and `x * lam` against `lam * x` is an edit; `lam / 2` in place of `lam` is a binding `σ(lam) = lam / 2`.)

## 4. The obligations

For `H_1 .. H_m` the target's opaque functions:

- **main**: `∀ H_1 .. H_m, plant[H] → ref[H]`;
- **vacuity guard**: `∀ H_1 .. H_m, ¬ plant[H]` (the plant fails for every scheme, so it implies anything);
- **converse**: `∀ H_1 .. H_m, ref[H] → plant[H]`, descriptive only: it sets the flag `closed-equivalent` on a
  `match-rule-ambiguous: proved` target and decides nothing else.

Each is printed by `leanterm.pr` and identified by the sha256 of its text.

## 5. The tactic battery and budgets

Every obligation gets the same proof, this fixed ordered list (`abstract.BATTERY`), chosen on the synthetic pairs
of `synthetic.py` only and committed before any target obligation ran:

```
first | (intro H h; exact h) | (intro H h; simpa using h) | (intro H h; grind) | (intro H h; simp only [LocalMaxPrinciple, MonotoneVec, MonotoneOn3, NonnegComb, TVD, Conserves] at *; aesop) | (intro H h; apply h; intros; linarith) | (intro H h; apply h; intros; exfalso; linarith) | (intro H; push_neg; grind)
```

On the synthetic pairs (`SYNTHETIC.md`) it decides every pair as expected but one: a rescaling with its range
rescaled (`rescale-with-range`) is implied, but its proof needs a witness (`2 * lam`) and a rewrite under the
opaque function, which no generic tactic here supplies, so it is `not shown: rejected`. Rescalings are therefore
expected to be under-counted as implied; the battery is not given per-item witnesses.

If the battery is broken (a Lean error on every obligation of the run), the run stops and is reported; the battery
is not patched. Budgets are faithful/prover.py's, by import (unchanged): 4000000 heartbeats, one retry at 8000000
for heartbeat errors only; a batch that raises BatchFailed is run solo, and a solo wall-clock failure is a timeout.
The prover's pin (Lean toolchain, harness modules) is recorded in `implication.json` and `IMPLICATION.md`.

## 6. Classes

Exactly one per target, in this order:

1. `not shown: abstraction failed` (with the reason), decided before Lean;
2. `not shown: edit inside the scheme`, decided before Lean;
3. `vacuous: plant fails for every scheme`, when the vacuity guard is proved;
4. `match-rule-ambiguous: proved`, when the main obligation is proved (flag `closed-equivalent` when the converse
   is proved too);
5. otherwise `not shown: rejected`, `not shown: heartbeat` or `not shown: timeout`, by the main obligation's prover
   reason.

A target in any class but `match-rule-ambiguous: proved` is only not shown to be implied. No output calls it
"not ambiguous", "meaning-changing" or "genuine".

## 7. Outputs and use

`python implication/run.py --targets key/key.json --out implication/` (resumable: decided obligations are kept in
`records.jsonl` by sha256) writes `implication.json` (per target: item_id, run, atom, stratum, truth, slot, unit_key;
the class; per obligation its text, sha256, prover reason, heartbeats and how it was decided; the flag),
`IMPLICATION.md` (counts by run x atom and by stratum, the proved and vacuous targets), and `SHA256SUMS`.

`abstract.drop_ambiguous(item_ids)` returns the item set of a SENSITIVITY row: the ids without the
`match-rule-ambiguous: proved` targets (fail closed on a missing file or an unrecorded target). The collector applies
it to every per-atom rate and to S2, pilot and main separately, beside the counts of every class; the scorer is not
changed.
