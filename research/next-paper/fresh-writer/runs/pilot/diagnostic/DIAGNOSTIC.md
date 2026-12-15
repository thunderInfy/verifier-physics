EXPLORATORY: not part of the preregistered analysis (PREREG-S section 12 stop rule fired; this informs revision 9)

# P2 arm S pilot: why 7 of the 10 units did not MATCH

The pilot writer run `s1` (statements, stage manifest and the harness's `equiv.json` / `equiv_2N.json` on the w1446
branch, `runs/pilot/writer/s1/`) gave MATCH for w02, w07, w09; MISMATCH for w06; UNDECIDED for w01, w03;
STRUCTURE_DIFFERS for w04, w05, w08, w10. Six units went to the reads, so the "(d)" stop rule fired. This file asks,
for each of the 7 non-MATCH units, why. Nothing here is a label of the preregistered analysis: no reads, no
`score.py`, no referee bundles, and the harness (tree `c1b16b51...`, unchanged) is only imported read-only.

Evidence labels: **[proved in Lean]** (a Lean file below checks it, no `sorry`); **[computational]** (exact rational
evaluation, not a proof); **[conjecture]**.

## Summary

| id | stratum | harness label | cause | evidence | one-line reason |
|---|---|---|---|---|---|
| w01 | tvd_harten | UNDECIDED | DECIDER | [proved in Lean] | The writer's minmod (max/min) and the reference's (square roots of squares) are the same function; one stated tactic proves the harness's own `eqA`, and `incA`, `incB` were already proved. |
| w03 | tvd_harten | UNDECIDED | DECIDER | [proved in Lean] | As w01 for superbee; the harness's battery timed out inside `simp`, there was no witness. |
| w04 | consistency | STRUCTURE_DIFFERS | ENCODING | [proved in Lean] | State written as a scalar `u : ℝ` beside `lam` in the parameter block; the reference has `q : Fin 1 → ℝ` inside the body. Under N1 the unchanged harness gives LAM-CONVENTION. |
| w05 | consistency | STRUCTURE_DIFFERS | ENCODING | [proved in Lean] | Same state encoding; the harness paired the writer's state `u` with the reference's `lam` by position. Under N1 the unchanged harness gives LAM-CONVENTION. |
| w06 | positivity | MISMATCH (terms differ) | ENCODING | [proved in Lean] | The writer quantified over the Courant number nu (as the spec format says the claim reads) and the reference over lam = nu/a; the harness paired nu with lam by position, so a = 3/2 made the terms and ranges look different. Both admit exactly lam ∈ [0, 2/3]. Under N2 the unchanged harness gives MATCH. |
| w08 | conservation | STRUCTURE_DIFFERS | ENCODING | [proved in Lean] | `Conserves` over curried scalars instead of `Fin 1 → ℝ`; N1 is proved sound in general. Under N1 the unchanged harness gives LAM-CONVENTION (the writer states every real lam, the reference lam > 0). |
| w10 | conservation | STRUCTURE_DIFFERS | ENCODING | [proved in Lean] | As w08: LAM-CONVENTION under N1. |

No unit is WRITER_ERROR, VOCABULARY or REFERENCE_AMBIGUITY as its main cause. Put through the unchanged harness after
the two stated normalizations (all 10 statements alike, `harness_on_normalized.json`, N and 2N), the pilot reads
MATCH 4 (w02, w06, w07, w09), LAM-CONVENTION 4 (w04, w05, w08, w10), UNDECIDED 2 (w01, w03); adding the min/max
tactic to the battery closes `eqA` for w01 and w03 [proved in Lean], which with their proved `incA`, `incB` is the
MATCH condition. Vocabulary plays a part in w01, w03 and w05: `minmod` is used by the specs and defined in none of the staged files, so the writer had to inline it. It did so
correctly, so the vocabulary gap did not produce an error here; the two inlinings differing in form is what the decider
could not bridge.

## How to rerun

From the repository root, with Mathlib built in `lean/` (`lake exe cache get && lake build PhysVerify.Scheme`).
`S` is the writer's `statements.json`, `M` its `stage-manifest.json` (`runs/pilot/writer/s1/`), `D` the staged
`common/specs/` folder (the stage folder outside the repo; the specs are also reproducible with the stager):

```
uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/make_lean.py S M D          # writes lean/*.lean
bash research/next-paper/fresh-writer/runs/pilot/diagnostic/rerun.sh                              # Lean checks
uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/term_probe.py S M D 2000     # term_probe.json
uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/harness_on_normalized.py S M D
uv run pytest -q tests/test_fresh_writer_diag.py                                                  # the normalizer
```

`make_lean.py` takes every statement text from the frozen inputs (the writer's file, `harness/data/references.json`,
and the obligations `harness/equiv.py`'s `plan` states), so the Lean files restate nothing by hand. All files set
`maxHeartbeats 8000000` (2N). Results on this run (Lean at the pin's toolchain, Mathlib from `lake exe cache get`):

| file | what it checks | result |
|---|---|---|
| `lean/Normalize.lean` | `conserves_lift` (N1 sound for `Conserves`, any D, g); `F ↔ N1(F)` for w04, w05, w08, w10; `F ↔ N2(F)` for w06 | OK (all proved) |
| `lean/TvdEqA.lean` | the harness's `eqA` for w01 and w03 (raw writer text) and `eqA`, `lc_eq` for the normalized w05, with only the harness's leaf battery replaced by MINMAX_TAC | OK at 2N; also OK at N (a copy with `maxHeartbeats 4000000`) |
| `harness_on_normalized*.json` | the unchanged `equiv.py` on the 10 normalized statements | N: MATCH 4, LAM-CONVENTION 4, UNDECIDED 2; 2N: the same labels and the same obligation results for every unit |
| `lean/TvdEqASplit.lean` | w01's `eqA` with a lemma-free tactic (case splits only) | FAIL: deterministic timeout at the 2N heartbeat cap (8000000), after 2284 s wall time; a recorded negative, not in `rerun.sh`'s default set |

## Per unit

### w08, w10 (conservation, STRUCTURE_DIFFERS)

The writer: `∀ (lam : ℝ), Scheme.Conserves (fun (_ : ℝ) => True) (fun (_um2 um1 u0 up1 _up2 : ℝ) => -lam * (F(u0, up1)
- F(um1, u0)))`. The reference (the pin's writer): `∀ (lam : ℝ), 0 < lam → Conserves (fun q : Fin 1 → ℝ => True)
(fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => (q0 0 - lam * (F(q0 0, qp1 0) - F(qm1 0, q0 0))) - q0 0)`. `Conserves` is
polymorphic in the state type α, so both elaborate; the structure checker stops at the first binder type, ℝ vs
`Fin 1 → ℝ`. The staged `Scheme.lean` gives `Conserves {α}` with no hint that a scalar state is `Fin 1 → ℝ`, and the
writer's choice α = ℝ is the natural one.

**The normalization N1** (`normalize.py`, one rule for every statement): in `Conserves D g`, a 1-ary
`D = fun (x : ℝ) => P` becomes `fun (q : Fin 1 → ℝ) => P[x := q 0]`; a 5-ary `g = fun (x0 x1 x2 x3 x4 : ℝ) => E`
becomes `fun (qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ) => E[x0 := qm2 0, x1 := qm1 0, x2 := q0 0, x3 := qp1 0, x4 := qp2 0]`.
So um2 ↦ qm2 0, um1 ↦ qm1 0, u0 ↦ q0 0, up1 ↦ qp1 0, up2 ↦ qp2 0, by position, whatever the writer named them. A
third clause lifts a `∀` state binder named `u` (w04, w05 below). The inverse is q ↦ q 0.

- Sound in general [proved in Lean]: `conserves_lift (D : ℝ → Prop) (g : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ) : Conserves D g ↔
  Conserves (fun q => D (q 0)) (fun qm2 qm1 q0 qp1 qp2 => g (qm2 0) (qm1 0) (q0 0) (qp1 0) (qp2 0))`, two lines
  (both directions are the same sum, with the state `fun i => u i 0` one way and `fun i _ => u i` the other).
  Per unit, `n1_sound_w08` and `n1_sound_w10` prove `F ↔ N1(F)` on the exact texts.
- Applied uniformly to all 10 statements, N1 rewrites w04 (1), w05 (1), w08 (2), w10 (2) and nothing else; the three
  MATCH units' texts are unchanged by N1 (`normalized-record.json`).
- N1(F) against the reference, by the harness's own `equiv.py` (`harness_on_normalized.json`, at N and 2N): both
  **LAM-CONVENTION**. Proved: `incA`, `eqA`, `lc_incA`, `lc_incB`, `lc_eq`, `lc_cover`, `pole_eq`, `pole_incA`;
  not proved: `incB`, `pole_incB`; accepted fresh-only domain witnesses at lam = 0 and lam = -1/100 (so not
  POLE-ONLY: a difference beyond lam = 0).

Is the normalized writer statement equivalent to the reference? Closed, both are true theorems, so `↔` holds
trivially and says nothing (PREREG-S section 7, vacuity). Pointwise: the increments are equal as terms for every
lam (the reference's `(q0 0 - lam * X) - q0 0` is the writer's `-lam * X`), and on the reference's domain lam > 0 the
two bodies are equivalent (`lc_eq`, `eqA`). The domains differ: the writer claims every real lam (its note: "The flux
difference telescopes for all real lam, including zero under Lean's total division"), the reference lam > 0. So
N1(F) implies the reference pointwise and not conversely; it is the reference's claim and more. That is exactly the
preregistered LAM-CONVENTION class (conservation states no lam range, R3), unscored. Cause: **ENCODING**
[proved in Lean], with a residual difference the prereg already classifies.

### w04, w05 (consistency, STRUCTURE_DIFFERS)

Did the staged inputs lack a consistency predicate the reference uses? No. The staged `Scheme.lean` defines
`stepSum`, `Conserves`, `step`, `TV`, `TVD`, `LocalMaxPrinciple`, `MonotoneVec`, `MonotoneOn3`, `NonnegComb`,
`unitVec`, `bernsteinSum` and no consistency predicate, and the reference uses none either: both references are a
plain identity `∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → F(q 0, q 0) = f(q 0)`, and
`tasks.md` told the writer to conclude with "an identity". So **not VOCABULARY**, and there is no predicate to unfold.
The difference is where and how the state is bound.

- **w04** (Lax-Wendroff flux `a*(uL + uR)/2 - a^2*lam*(uR - uL)/2`, a = 1). The writer: `∀ (lam u : ℝ), (u + u) / 2 -
  lam * (u - u) / 2 = u`. The brief calls the `∀ lam` spurious; it is not: lam occurs in the flux, and the reference
  quantifies over lam too. What differs is that the writer put the state `u` in the parameter block, so the harness
  counted 2 real parameters against the reference's 1 (`lam`) and stopped (structure).
- **w05** (MUSCL-minmod-Rusanov flux, no lam). The writer: `∀ (u : ℝ), <flux with all four states u> = u ^ 2 / 2`.
  The harness's `fit_params` paired the writer's only parameter `u` with the reference's only parameter `lam` by
  position, so the body it compared had `lam` where the state should be, against the reference's `∀ q, True → ...`
  (structure: "body").

N1's state clause: a `∀` binder `u : ℝ` (the spec format's name for the state) becomes `∀ (q : Fin 1 → ℝ),
(fun q : Fin 1 → ℝ => True) q → ...[u := q 0]`, split out of its binder group (binders before it stay outside). The
guard is the state domain of the pinned writer's form; a scalar spec declares none, so it is `True`, as in the
writer's own `fun _ => True` in w08 and w10. [proved in Lean] `n1_sound_w04`, `n1_sound_w05`: `F ↔ N1(F)`.

Under N1 (`harness_on_normalized.json`, N and 2N): both **LAM-CONVENTION**, with `incA`, `eqA`, `lc_incA`, `lc_incB`,
`lc_eq`, `lc_cover` and `os_prove` proved, `incB` not, and fresh-only witnesses at lam = 0 and -1/100 accepted. For
w05 the harness pads the reference's unused `lam` (the MUSCL-Rusanov flux has no lam), as `fit_params` does for a
parameter the reference body never uses.

For w05 the reference writes minmod, max and abs through square roots, but with every argument `q 0` the harness's
own battery closes `eqA` (everything collapses to `q 0`), so no decider change is needed there. The min/max tactic
of w01 also proves them (`diag_eqA_w05`, `diag_lc_eq_w05` in TvdEqA.lean) [proved in Lean]. [computational]
`term_probe.json`, "w05 N1+N2": 0 differences in 2000 exact evaluations.

So, after unfolding nothing (there is nothing to unfold): N1(F) and the reference have equal terms on lam > 0 and the
writer's domain contains every lam (w04: no hypothesis on lam; w05: no lam at all, padded). As for w08, w10 the
closed `↔` is trivial and the pointwise relation is "the reference's claim or more", the LAM-CONVENTION class. Cause:
**ENCODING** [proved in Lean], for both.

### w01, w03 (TVD minmod / superbee, UNDECIDED)

`incA` and `incB` were proved, `eqA` was not, at N and 2N. Was there a witness? No. The run lists no term witness
(`witnesses: []`), no Python-only witness, and the errors are the battery's: for w01 (`eqA` tag u008) "unsolved goals"
from the last alternative, for w03 (u003) "Tactic `simp` failed ... (deterministic) timeout at `whnf`, maximum number
of heartbeats (4000000)". So eqA failed by the decider, not by a counterexample: a **DECIDER candidate**.

Why: the specs write `minmod(x, y)`, which no staged file defines. The writer inlined it as `max 0 (min x y) + min 0
(max x y)` (its note says so). The reference writes min, max and abs through square roots of squares: min x y =
((x + y) - √((x - y)^2)) / 2, max x y = ((x + y) + √((x - y)^2)) / 2, so its minmod is
`((0 + m) + √((0 - m)^2)) / 2 + ((0 + M) - √((0 - M)^2)) / 2` with m, M those forms. The harness's equation battery
(`ring1`, `field_simp`, `simp_all`, `norm_num`, ...) knows nothing that relates √(t²) to max and min.

- [computational] `term_probe.json`: 2000 exact evaluations of the aligned leaf pair, random points of the reference
  domain and random rational states with mixed signs and ties: 0 differences for w01 and for w03. Control: the same
  probe on the raw w06 pair (nu paired with lam) finds 1341 differences in 2000.
- [proved in Lean] the stated tactic **MINMAX_TAC**, in place of the battery line of the harness's own proof skeleton
  (the `have e1 : (fun w => fresh) = (fun w => ref) := by funext w; <battery>` of `structure.body_iff_proof`):

  ```lean
  theorem diag_abs_min (x y : ℝ) : ((x + y) - |x - y|) / (2 : ℝ) = min x y := by
    rcases le_total x y with h | h
    · rw [min_eq_left h, abs_of_nonpos (by linarith)]; ring
    · rw [min_eq_right h, abs_of_nonneg (by linarith)]; ring
  theorem diag_abs_max (x y : ℝ) : ((x + y) + |x - y|) / (2 : ℝ) = max x y := by
    rcases le_total x y with h | h
    · rw [max_eq_right h, abs_of_nonpos (by linarith)]; ring
    · rw [max_eq_left h, abs_of_nonneg (by linarith)]; ring
  -- MINMAX_TAC (the leaf battery):
  simp only [Real.sqrt_sq_eq_abs, diag_abs_min, diag_abs_max] <;>
    first | rfl | ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, min_self,
      abs_abs]; ring1) | (simp; done) | (simp; ring1)
  ```

  `Real.sqrt_sq_eq_abs` turns √(t²) into |t| first (simp rewrites bottom-up, which is why the two identities are
  stated with |x - y|); the two identities then turn the reference's forms into `min` / `max`, innermost first, and
  `ring1` closes the rest treating `max` / `min` as atoms. `diag_eqA_w01` and `diag_eqA_w03` prove the harness's
  `eqA` obligations byte for byte as `equiv.plan` states them, at 2N and at N. With `incA`, `incB` (proved in the
  run) and `eqA`, both units meet the MATCH condition. A first try with the identities stated through `Real.sqrt`
  failed (the rewrite order above); that is recorded so the tactic is not mistaken for the first thing tried.
- The lemma-free variant the brief suggests (`simp only [Real.sqrt_sq_eq_abs, abs_eq_max_neg, max_def, min_def];
  split_ifs <;> linarith`, `TvdEqASplit.lean`, w01 only) does not fit: it hits the 2N heartbeat cap (deterministic timeout after 2284 s).
  Turning every abs / max / min into an `if` gives some 14 conditions per side, and `split_ifs` multiplies the cases
  before `linarith` sees any. So the decider change has to rewrite to `min` / `max` first (MINMAX_TAC), not
  case-split from scratch.

Cause: **DECIDER** [proved in Lean]; the writer's statements are the reference's claims.

### w06 (positivity, MISMATCH terms differ)

The spec: flux `a*u`, a = 3/2, update `u0 - a*lam*(u0 - um1)`, `positive_cfl: ["0", "1"]`. The staged excerpt says
what that key means (`docs/spec-format.md:319`): "nu = a*dt/dx with the sign of a: the claim is for every real nu
with lo <= nu <= hi; lam > 0 is not assumed", and (same block, `docs/spec-format.md:313-327`) "For the three range keys the checks put lam = nu/a
into the update and decide the statement at every nu of the range". The claim-kind registry: "for all nu =
a*dt/dx in the claimed range: every stencil weight is >= 0".

The writer: `∀ (nu : ℝ), 0 ≤ nu → nu ≤ 1 → NonnegComb (fun w => w 2 - (3/2) * (nu / (3/2)) * (w 2 - w 1))`, i.e.
exactly what the excerpt describes: every nu of the range, lam = nu/a put into the update. The reference:
`∀ lam : ℝ, 0 ≤ (3/2) * lam → (3/2) * lam ≤ 1 → NonnegComb (fun w => w 2 - ((3/2) * lam) * (w 2 - w 1))`. The
harness matches parameters by position (PREREG-S section 7 step 2), so it read the writer's nu as the reference's
lam: the writer's domain became lam ∈ [0, 1] against [0, 2/3] (the fresh-only witness lam = 203/300 is nu = 203/300,
i.e. lam = 203/450, inside the reference's range) and its update `w 2 - nu (w 2 - w 1)` against `w 2 - (3/2) lam (w 2
- w 1)` (the term witness at lam = 1/100).

**Does the admissible lam range differ?** No. Substituting nu = a·lam (N2 in `normalize.py`; a ≠ 0, so lam ↦ a·lam is
a bijection of ℝ): the writer's range is lam = nu/(3/2) with nu ∈ [0, 1], i.e. lam ∈ [0, 2/3]; the reference's is
0 ≤ (3/2) lam ≤ 1, i.e. lam ∈ [0, 2/3]. Same set, and the updates are the same function of lam.

- [proved in Lean] `n2_sound_w06`: `F ↔ N2(F)` on the exact texts.
- [computational] `term_probe.json`, "w06 N1+N2": 0 differences in 2000.
- N2(F) against the reference, by the harness's own `equiv.py` (N and 2N): **MATCH**, `incA`, `incB` and `eqA`
  proved, no witness.
- The run itself proved the writer's statement true in Lean (`os_prove`), consistent with the above.

So the spec fixes the CFL bound unambiguously (`positive_cfl` bounds nu, and the excerpt says how lam follows), and
the writer stated it as written; there is no writer error and no ambiguity in the spec. Cause: **ENCODING** (nu vs
lam parametrization) [proved in Lean]. This one matters more than the others: it is the only one of the 7 that the
frozen harness gave a scored label, and that label (MISMATCH, a writer error) is wrong. With a = 1 (w01, w02, w03,
w09) the positional pairing of nu with lam happens to be right, which is why those units were not affected.

## What the redesign would need

Each item says which of the 7 units it would have moved, and to what (on this pilot; [proved] where the Lean files
above show it, else as marked).

- **A normalizing comparator, not a canonical signature in the prompt, for the state encoding (N1).** Before the
  split, lift a scalar state to `Fin 1 → ℝ` in `Conserves` arguments and the consistency state (the rule above, with
  `conserves_lift` as its general soundness theorem and a per-unit `F ↔ N1(F)` obligation in the batch, like
  `fnf`). Moves w04, w05, w08, w10 out of STRUCTURE_DIFFERS (to LAM-CONVENTION, all four, by the unchanged harness). The alternative, stating in the
  writer prompt or `schema.md` that a scalar state is `Fin 1 → ℝ`, would also work but instructs the writer on
  exactly the encoding choices the arm is meant to observe, and it adds a sentence the leak check would have to
  clear. If the prompt route is taken, the smallest version is a `Scheme.lean`-side `abbrev` (say `State1 := Fin 1 →
  ℝ`) used in a staged example, not a sentence of instructions.
- **Separate the state from the parameters by the spec format's fixed names, not by position.** `fit_params` treats
  every leading real binder as a parameter, so a state written as `∀ (lam u : ℝ)` (w04) or `∀ (u : ℝ)` (w05) is
  counted or paired as a parameter. N1's state clause does this for `u`; the general rule is: a binder named by the
  spec format's state names (`u`, `uL`, `uR`, `um1`, ...) is a body binder. Moves w04, w05 (with the item above).
  Caution: the entropy references keep `uL`, `uR` as real parameters (w07 matched that way), so the rule has to
  follow the reference templates, which themselves are not uniform about scalar states.
- **Match the CFL parameter by meaning: substitute nu = a·lam (N2) before positional matching.** A fresh leading
  binder named `nu` (the spec format's Courant number) is replaced by `a * lam` with a from the spec, with `F ↔
  N2(F)` in the batch. Moves w06 from a false MISMATCH (scored as a writer error) to MATCH (by the unchanged harness). Without it, any
  writer who quantifies over nu, as the spec-format text invites, is scored wrong whenever a ≠ 1. This is the most
  important item: it changes a scored label, not only a route.
- **Extend the equation battery with the min/max identities (the decider change).** Add MINMAX_TAC (or the two
  lemmas, stated in a staged or harness-side Lean file, plus `Real.sqrt_sq_eq_abs`) as one more `first` alternative
  in `structure.EQ`. Moves w01, w03 from UNDECIDED to MATCH [proved: their `eqA` closes at N and 2N]. (w05 after N1 does
  not need it: its terms collapse at a constant state and the existing battery closes them.) Equivalent and simpler for the long run: have the reference writer (`lean_cert`)
  print min, max, abs as `min`, `max`, `|·|` instead of through `Real.sqrt` (a reference change, so R4's proofs would
  be redone).
- **Stage the definition of `minmod` (vocabulary).** The specs of w01, w03, w05 use `minmod`, and no staged file
  defines it (the spec-format excerpt, the claim kinds and `Scheme.lean` are silent; the writer guessed the standard
  two-argument form, correctly). Quote the spec-format lines that define `minmod` (and any other spec-language
  function the population uses) in the excerpt. Moves none of the 7 by itself (the writer's guess was right), but it
  removes a way to be wrong that the arm does not mean to measure.
- **Count what is left as LAM-CONVENTION, as preregistered.** After N1, the conservation and consistency units differ
  from their references only by the writer's wider lam domain (all real lam against lam > 0), which section 7
  already labels LAM-CONVENTION (unscored). The redesign should expect these units to land there, not at MATCH;
  whether that class should count toward the stop rule's "routed" count is a design decision for revision 9 (today it
  does not route to the reads).

With all of the above, the pilot's 7 non-MATCH units would be: w01, w03, w06 MATCH; w04, w05, w08, w10
LAM-CONVENTION; so the 10 units: MATCH 6, LAM-CONVENTION 4, routed to the reads 0 of 10 (the stop rule fires at 6). That count rests on the Lean results above and the harness run on the normalized
texts; it is a projection for the redesign, not a result of the preregistered analysis.

## Harness bugs?

None found in code. The w06 mislabel follows the preregistered rule (parameters matched by position) applied to a
statement over a differently scaled parameter; it is a design gap, reported above, not a defect of `equiv.py` against
its own specification. The harness tree is `c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9` before and after this work.

## Files

- `normalize.py`: N1 and N2 (built on the harness's `leanterm` parser and printer); tests in
  `tests/test_fresh_writer_diag.py` (positive and negative cases, capture refusal).
- `make_lean.py`, `rerun.sh`, `lean/*.lean`: the Lean checks.
- `term_probe.py`, `term_probe.json`: the exact rational probe (seed 20261215).
- `harness_on_normalized.py`, `normalized-statements.json`, `normalized-record.json`, `harness_on_normalized.json`,
  `harness_on_normalized_2N.json` (and their `-errors.json`): the unchanged harness on the normalized texts.
