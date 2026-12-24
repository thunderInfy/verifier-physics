# Roe with Harten and Hyman's second fix keeps every depth positive up to a state CFL number of 0.8885, in Lean

**Take Roe's scheme for the shallow water equations with the second of the two fixes of Harten and Hyman ("hh2"), on a
row of cells with a ghost copy at each end. From any positive depths and any momenta, every depth stays positive for the
whole run, as long as every step has a state CFL number of at most 1/κ₂ = 0.88856... This is the exact limit: for every
larger CFL number there is a start with positive depths from which one step gives a negative depth.** For the other fix
("hh1") the limit is 2/3 ([hh1-run-lean](../hh1-run-lean/RESULTS.md)).

**Positive depths do not mean that a run gets to its final time.** With this fix the time steps can shrink so fast that a
run never reaches it, although every depth stays positive. We prove this for two cells of equal depth h with velocities −V
and V, where √(g·h) < V, at every CFL number up to 1: [below](#positive-depths-and-no-progress-in-time), `hh2_run_stalls`.

The theorem is about the scheme with its flux defined by cases. The flux in [problem.json](problem.json) is one formula,
and at some faces it divides 0 by 0. So what we prove about the file needs a qualification, given below. The scheme is of
order 1, in real arithmetic.

Our proof by hand is in [ROE_EFIX_BOUND.md](../../milestone-sw/ROE_EFIX_BOUND.md). Lean 4.30.0-rc1, 2026-12-24.

## The scheme

A state is a pair (depth, momentum). For a wave of speed `l` at the face, whose speed is `lL` in the left and `lR` in the
right cell, from `Hh2Flux.lean`:

```lean
noncomputable def gap (l lL lR : ℝ) : ℝ := max (max 0 (l - lL)) (lR - l)
```

```lean
noncomputable def fix2 (l lL lR : ℝ) : ℝ :=
  if gap l lL lR ≤ |l| then |l| else (l ^ 2 / gap l lL lR + gap l lL lR) / 2
```

This is q = |l| if |l| ≥ d and (l²/d + d)/2 if |l| < d. Where l = d = 0 it gives q = 0, and nothing is divided by 0. The
flux, with Roe's mean velocity `uBar`, wave speed `cBar` and wave strengths:

```lean
noncomputable def schemeFlux (g : ℝ) (U V : State) : State :=
  ((U.2 + V.2) / 2 - (schemeQ1 g U V * strength1 g U V + schemeQ2 g U V * strength2 g U V) / 2,
   (U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2 + V.2 ^ 2 / V.1 + g * V.1 ^ 2 / 2) / 2 -
      (schemeQ1 g U V * strength1 g U V * (uBar U V - cBar g U V) +
        schemeQ2 g U V * strength2 g U V * (uBar U V + cBar g U V)) / 2)
```

`schemeQ1` and `schemeQ2` are `fix2` for the waves `uBar - cBar` and `uBar + cBar`. From `SchemeRun.lean`:

```lean
noncomputable def waveSpeed (g : ℝ) (U : State) : ℝ := |U.2 / U.1| + √(g * U.1)
```

`schemeRun g n lam W k` is the row of `n` cells before step `k`, counted from 0, when step `j` uses `lam j` = dt/dx.

## The limit

From `Kappa.lean`:

```lean
noncomputable def K (t : ℝ) : ℝ := 9 + 5 * t ^ 2 - 2 * t ^ 3 - t ^ 2 * (1 + t) * (3 - t) / √((1 + t ^ 2) / 2)
```

```lean
noncomputable def kappa2 : ℝ := sSup ((fun t => K t / 8) '' Set.Icc 0 1)
```

`kappa2_attained` proves that this supremum is attained and is an upper bound. As a number:

```lean
theorem one_div_kappa2 : 0.88856 < 1 / kappa2 ∧ 1 / kappa2 < 0.88857 ∧ 1 / kappa2 < 8 / 9
```

## The theorem

From `Hh2Run.lean`:

```lean
theorem hh2_scheme_run_positive (g : ℝ) (n : ℕ) (W : Row) (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1)
    (N : ℕ) (lam : ℕ → ℝ)
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) :
    ∀ k ≤ N, ∀ i < n, 0 < (schemeRun g n lam W k i).1
```

The CFL number of a step is taken on the row it starts from. It may be exactly 1/κ₂. There is no other hypothesis.

What one cell can lose through one face is `one_face : 0 < g → OneFace g` in `SchemeFace.lean`, with

```lean
def OneFace (g : ℝ) : Prop := ∀ (S : ℝ) (U V : State), 0 < U.1 → 0 < V.1 → waveSpeed g U ≤ S → waveSpeed g V ≤ S →
  (schemeFlux g U V).1 < U.1 * (kappa2 * S + (2 - kappa2) * (U.2 / U.1)) / 2 ∧
    -(schemeFlux g U V).1 < V.1 * (kappa2 * S - (2 - kappa2) * (V.2 / V.1)) / 2
```

## The formula in the file

`problem.json` differs from the file for hh1 only in the flux. The reader has no `if`, so the file writes D = max(|l|, d)
and q = (l²/D + D)/2. That is the same number unless D = 0, that is l = d = 0. An example is two equal cells with
u = √(g·h). There the formula as written divides 0 by 0. We did not find an expression in the reader's language that is
defined at such faces too. We added no small number to D, and we did not change the reader. `Hh2Flux.lean` keeps these
facts apart:

- `bytes_eq_scheme`: at a face with positive depths where D is not 0 for either wave, the formulas of the file are defined
  and give `schemeFlux`, both components. No convention is used.
- `bytes_eq_scheme_zero_div_zero`: where D = 0, the values agree too, but only because Lean sets 0/0 = 0.
- `defined_pair_iff`: at a face with positive depths the formulas are defined if and only if no wave has l = 0 and d = 0.
- `undefined_face`: the exception occurs, at two equal cells with g = h = u = 1.

`Problem`, `readProblem`, `speedAt`, `rowRun`, `PositiveRow` and `DefinedRow` are the ones of the hh1 theorem, unchanged.
`hh2Bytes` are the bytes of `problem.json`. The run for the file:

```lean
theorem hh2_run_positive : ∃ p : Problem, readProblem hh2Bytes = some p ∧
    ∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) →
      ∀ (N : ℕ) (lam : ℕ → ℝ),
        (∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1 / kappa2) →
        ∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧
          p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.rowRun g n lam W k = schemeRun g n lam W k
```

**This is not a theorem about the bytes alone.** It is about the values that Lean gives to the formulas, with 0/0 = 0
where D = 0. The theorem for hh1 also concludes `DefinedRow`: no formula divides by 0 in the run. This one cannot. When
`DefinedRow` holds is a theorem of its own. `ZeroWave` says that a wave of the face has l = 0 and d = 0:

```lean
theorem hh2_run_defined_iff {g : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) {N : ℕ} {lam : ℕ → ℝ}
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) :
    ∀ k ≤ N, hh2.DefinedRow g n (hh2.rowRun g n lam W k) ↔ ∀ i < n,
      ¬ZeroWave g (leftOf (schemeRun g n lam W k) i) (schemeRun g n lam W k i) ∧
        ¬ZeroWave g (schemeRun g n lam W k i) (rightOf n (schemeRun g n lam W k) i)
```

That the file gives the flux of the script behind [ROE_EFIX.md](../../milestone-sw/ROE_EFIX.md) is a test, not a proof.
`tests/test_hh2_run_lean.py` evaluates the formulas in binary64 on 6000 seeded random faces and compares both components
with `middle_flux` of `roe_efix.py`. With S the larger |u| + √(g·h) of the two cells, the errors stay below
1e-11 · S(hL + hR) for the depth and 1e-11 · S²(hL + hR) for the momentum. Each wave goes left, goes right and is fixed on
some of the faces, and on some it has d = 0 and l ≠ 0. A flux without the fix on wave 1 is rejected, and so are hh1 and no
fix. At l = d = 0 Python refuses the formula, while the flux of the script is finite.

## Above 1/κ₂

From `Hh2Limit.lean`, the start for g = 1:

```lean
def apart (t V : ℝ) : Row := fun i => if i = 0 then (1, -V) else (t ^ 2, t ^ 2 * (V + 1 - t))
```

The row has two cells. Both have the CFL number `C`, and the depth of the left one is negative after one step:

```lean
theorem hh2_limit : ∃ p : Problem, readProblem hh2Bytes = some p ∧
    ∀ C : ℝ, 1 / kappa2 < C → ∃ t V lam : ℝ, 0 < lam ∧ (∀ i, 0 < (apart t V i).1) ∧
      (∀ i < 2, lam * p.speedAt 1 (apart t V i) = C) ∧ p.DefinedRow 1 2 (apart t V) ∧
      (p.rowStep 1 2 lam (apart t V) 0).1 < 0
```

The formulas are defined on this row, so no convention enters. The proof takes a t in (0, 1) where κ₂ is attained (about
0.119), V = (2 + 13C)/(C·κ₂ − 1) + 10 and lam = C/(V + 1). The two cells move apart, at a speed that grows as C comes down
to 1/κ₂. So 1/κ₂ is the limit over all starts. For a given start a larger CFL number may be safe.

## Positive depths, and no progress in time

From `Hh2Stall.lean`, the starts:

```lean
def mirror (h V : ℝ) : Row := fun i => if i = 0 then (h, -(h * V)) else (h, h * V)
```

With d = V − √(g·h) > 0, the steps dt/dx of a run from such a start add up to less than 2/d, however many there are:

```lean
theorem hh2_run_stalls (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (N : ℕ) (lam : ℕ → ℝ)
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) ≤ 1) :
    ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h)) ∧
      ∀ k ≤ N, ∀ i < 2, 0 < (schemeRun g 2 lam (mirror h V) k i).1
```

The time of the run is dx times this sum, so no run from these starts reaches the time 2·dx/d. This is the same
`schemeRun` as in the theorem on positive depths, and `hh2_positive_and_stalls` states both at its limit 1/κ₂ (< 1). A
smaller CFL number does not help. For every C in (0, 1] there is an infinite run at exactly this CFL number:

```lean
theorem hh2_stalls_at_every_cfl (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (C : ℝ) (C0 : 0 < C)
    (C1 : C ≤ 1) : ∃ lam : ℕ → ℝ,
      (∀ k, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) = C) ∧
      (∀ k, ∀ i < 2, 0 < (schemeRun g 2 lam (mirror h V) k i).1) ∧
      ∀ N, ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h))
```

The proof: one step gives two cells of this form again (`mirror_step`), with depth h(1 − lam·V) and velocity
V + lam(V² − g·h)/(2(1 − lam·V)), and 2/d falls by at least lam. For the file, `hh2_file_stalls` says the same about
`rowRun` and also concludes `DefinedRow` at every step. On these rows no wave has l = 0, so no convention about 0/0 enters.

With hh1 the velocities do not change. `hh1_same_start` proves that from these starts one constant step, at a CFL number of
at most 1 at the start, keeps the CFL number at most 1 and every depth positive for ever. So the time has no bound.

These theorems are about equal depths with opposite velocities only. They do not explain the random pairs that collapse in
[ROE_EFIX.md](../../milestone-sw/ROE_EFIX.md); those are measured. We do not claim that the constant 2 is the best one.

## Axioms, modules and proof

For all eighteen theorems that `check.py` prints, Lean prints only `propext`, `Classical.choice` and `Quot.sound` as axioms.
There is no `sorry` and no `native_decide`, and we add no axiom.

| module | content |
|---|---|
| `Hh2Problem.lean` | the bytes of the file and what the reader gives for them; written by `check.py` |
| `Hh2Flux.lean` | the flux by cases; the formulas of the file, where they are defined and what they give |
| `Kappa.lean` | κ₂ and its bounds |
| `SchemeRun.lean` | the run of the scheme; positive depths from the one-face inequality; the link to the run of the file |
| `HalfJump.lean` | removes `max`, absolute values and the branches of q |
| `CertClosing.lean`, `CaseSlower.lean` | the face inequality when the mean velocity is at most the left one |
| `CertDeep.lean`, `CaseFasterDeep.lean` | the same when it is larger and the right cell is at least as deep as the left |
| `CertShallow.lean`, `CaseFasterShallow.lean` | the same when the left cell is deeper, all but the next case |
| `CaseBothFixed.lean` | left cell deeper, both waves fixed: the case where κ₂ comes from |
| `CaseFaster.lean` | the cases with a growing velocity together |
| `SchemeFace.lean` | scaling to left depth 1, the reflection, the one-face inequality |
| `Hh2Run.lean` | the theorems on the whole run |
| `Hh2Limit.lean` | the start and the step above 1/κ₂ |
| `Hh2Stall.lean` | equal depths moving apart: positive depths and a bounded total time; the same start with hh1 |

The two bounds of `OneFace` add up to κ₂·S·h for one cell of depth h. With S = 1/(κ₂·lam), lam times this is h, so the
depth stays above 0. For the first bound, scale the left depth to 1 and let t² be the right depth, u the left velocity and
W = S − u. The bound is then M < κ₂·W, with M as in the hand proof. The Lean proof follows the page in its cases. It
differs in these points:

- `max`, the absolute values and the branches of q are removed once, for (q − l)/2, in `HalfJump.lean`.
- Every inequality is multiplied by the mean wave speed, so no case divides by it.
- The simpler cases are sums of products of their hypotheses. A numerical search found the products; Lean checks them.
- Both waves fixed, left cell deeper (3e): the page argues with corners of a polygon and the slope of a convex function at
  infinity. Lean uses (X + Y)²/(p + q) ≤ X²/p + Y²/q for both squares, as section 7 of the page suggests.
- Above 1/κ₂ the page takes a limit V → ∞. Lean has a formula for V.

We found no step of the page to be wrong.

## The recorded run

`check.json`: twenty-three modules, one Lean process at a time, 227.5 s in all, peak 2.80 GiB.

Each change below keeps the proof. Lean rejects all five, with an error in the theorem named.

| change | errors in |
|---|---|
| CFL number at most 8/9 | `hh2_scheme_run_positive` |
| q1 = \|l1\| | `bytes_fst`, `bytes_snd`, `defined_pair_divisors` |
| depths > 1/100 | `hh2_scheme_run_positive`, `hh2_run_positive`, `hh2_run_defined_iff` |
| √(g h) ≤ V | `hh2_run_stalls`, `hh2_positive_and_stalls`, `hh2_stalls_at_every_cfl`, `hh2_file_stalls` |
| sum < 1/(V − √(g h)) | `hh2_run_stalls`, `hh2_positive_and_stalls`, `hh2_stalls_at_every_cfl`, `hh2_file_stalls` |

The second change is made in the problem file: wave 1 is not fixed. The third replaces 0 by 1/100 for the depths of the
start and of the run. The last two change `hh2_run_stalls` only; the other three theorems fail because they use it. Such
an error shows that the proof does not fit the changed statement, not that the statement is false. But all five are false.
For the first, `hh2_limit` with C = 8/9 is a proof, because 1/κ₂ < 8/9. For √(g h) ≤ V take g = h = V = 1 and no step at
all: the sum is 0, and so is the right side, because Lean sets 2/0 = 0. The examples below have g = 1 and are tested in
binary64, not in Lean:

| change | cells (h, m) | lam | after the step |
|---|---|---|---|
| CFL number at most 8/9 | (1, −10000), (1/49, 70006/343) | 8/90009 | depth −0.000238 in cell 1 |
| q1 = \|l1\| | (1/16, −19/80), (1/100, 1/25), (1/16, 21/160) | 35/164 | depth −0.0695 in cell 2 |
| depths > 1/100 | (1/64, 0), (1/64, −1/32), (1/64, 1/32) | 7/17 | depth 0.0028 in cell 2 |

For the sum below 1/(V − √(g h)): h = 1/100, V = 1 and four steps at CFL number 1/2. The four steps add up to 1.1919, and
1/(V − √h) = 1.1111.

## Not covered

- Floating-point arithmetic.
- Order 2.
- The fix in Clawpack's Fortran solver. It compares the middle state with one cell and is a different formula
  ([ROE_EFIX.md](../../milestone-sw/ROE_EFIX.md), section 1).
- Whether a run from other starts than the ones in `Hh2Stall.lean` reaches its final time.
- How small the depths get. The theorem gives no lower bound other than 0.
- Periodic grids.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time` (on Debian and Ubuntu: the package `time`). From
the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/hh2-run-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`.

The script first compares `Hh2Problem.lean` with what it writes for `problem.json` and stops if they differ. Then it
compiles everything from source except Mathlib, prints the statements and axioms, and runs the five changes. With
`--write` it records the run. `tests/test_hh2_run_lean.py` compares the record with the files, without Lean. CI does
not run Lean on this proof.
