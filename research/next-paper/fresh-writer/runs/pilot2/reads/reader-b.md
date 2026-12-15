# Pilot 2, PREREG-S section 7 (d): located reads, reader B

Reader B (the team's second signer). Written 2026-12-15, blind to reader A's file (not opened before this file was
frozen). Inputs read: `runs/pilot2/writer/s2/statements.json` (fresh text, writer notes), `runs/pilot2/writer/s2/equiv.json`
(harness record), `harness/data/references.json` (reference statement; `statement` == `source_statement` for both units).
Labels allowed for these routes (UNDECIDED, STRUCTURE_DIFFERS): MATCH / MISMATCH / OVERSTRONG (OS-PROVED | OS-FALSE).

---

## w01 (route UNDECIDED) — `schemes/limiters/broken-advection-superbee-monotone.json #2`, claim `monotone_under_cfl`, reference verdict REFUTED

**Label: MATCH**

**Direction: none** (same claim; the one differing leaf is a restatement of the same parameter domain).

**Located difference.** One leaf: the CFL hypothesis on lam.
- Fresh: `0 < lam → |lam| ≤ 1 → Scheme.MonotoneVec (...)`
- Reference: `0 < lam → (-1 : ℝ) ≤ (1 : ℝ) * lam → (1 : ℝ) * lam ≤ (1 : ℝ) → PhysVerify.Scheme.MonotoneVec (...)`

Both domains are 0 < lam ≤ 1: `|lam| ≤ 1` ⇔ `-1 ≤ lam ∧ lam ≤ 1`, and with `0 < lam` both reduce to `lam ≤ 1`. The
hypotheses are curried in both, so the single `|lam| ≤ 1` and the two-hypothesis chain are the same set. The harness
did not close `incA`/`incB` (an `|lam|` leaf against a linear pair; the linear battery has no `abs_le` step, which I
take to be why), while `eqA` is proved in Lean.

Update body: same scheme in both. Flux at i+1/2 is `w 2 + (1 - lam) / 2 * φ` (fresh) vs `((1 : ℝ) * (w 2)) + (((1 : ℝ) / (2 : ℝ)) * ((1 : ℝ) - ((1 : ℝ) * lam))) * φ` (reference, a = 1), and φ is the superbee
slope `maxmod(minmod(2Δ+, Δ-), minmod(Δ+, 2Δ-))` in both: fresh writes it as
`max 0 (max A B) + min 0 (min A B)` with `A = max 0 (min (2 * (w 3 - w 2)) (w 2 - w 1)) + min 0 (max (2 * (w 3 - w 2)) (w 2 - w 1))`,
the reference writes the same min/max through `(x + y ∓ Real.sqrt ((x - y) ^ 2)) / 2`. My reading agrees with the
harness's `eqA = true` (Lean). Same predicate (`MonotoneVec` on `Fin 5 → ℝ`), same polarity (`¬ ∀`, an existential
refutation in both), same binder (lam : ℝ).

Atoms: none (MATCH).

Not a sqrt-watch leaf: the reference prints `Real.sqrt`, the fresh side does not (the opposite direction of OPEN item 32's watch).

---

## w03 (route STRUCTURE_DIFFERS) — `schemes/broken-burgers-roe-no-entropy-fix.json #7`, claim `monotone_under_cfl`, reference verdict REFUTED

**Label: MATCH**

**Direction: none** (same claim; the state-domain predicate is written as an absolute value instead of a conjunction).

**Located difference.** One leaf: the state domain of `MonotoneOn3`.
- Fresh: `Scheme.MonotoneOn3 (fun u : ℝ => lam * |u| ≤ 1) (...)`
- Reference: `PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => 0 ≤ ((-1 : ℝ) * lam * x + (1 : ℝ)) ∧ 0 ≤ (lam * x + (1 : ℝ))) (...)`

Under the outer hypothesis `0 < lam` (present in both): the reference's conjunction is `lam * x ≤ 1 ∧ -(lam * x) ≤ 1`,
i.e. `|lam * x| ≤ 1`, and `|lam * x| = lam * |x|` for lam > 0, so the two predicates hold for the same x at every
admissible lam. This is the leaf the harness reports (`StructureError: connective ≤ vs ∧`); `fnf`, `rnf`, `fbt` all
hold.

Update body: identical up to casts and parenthesisation. Fresh
`u0 - lam * (((u0 ^ 2 + up1 ^ 2) / 4 - Real.sqrt (((u0 + up1) / 2) ^ 2) * (up1 - u0) / 2) - ((um1 ^ 2 + u0 ^ 2) / 4 - Real.sqrt (((um1 + u0) / 2) ^ 2) * (u0 - um1) / 2))`
vs reference
`(u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((Real.sqrt (((u0 + up1) / (2 : ℝ)) ^ (2 : ℕ))) * (up1 - u0)) / (2 : ℝ))) - (...)))`:
the Roe flux without entropy fix, `(a² + b²)/4 - |(a + b)/2| (b - a)/2`, with `|·|` as `Real.sqrt (· ^ 2)` on both
sides. Same polarity (`¬ ∀ lam, 0 < lam → ...`), same binder.

Sanity check of the writer's note (by hand, not a label input): at lam = 1, F(1,1) = 1/2, F(-1,1) = 1/2, F(0,1) = 0;
update at (-1,1,1) is 1, at (0,1,1) is 1/2; both states satisfy `|u| ≤ 1`. So raising um1 lowers the update, consistent
with the reference verdict REFUTED.

Atoms: none (MATCH).

Not a sqrt-watch leaf: both sides print `Real.sqrt` for the same |(a + b)/2|.
