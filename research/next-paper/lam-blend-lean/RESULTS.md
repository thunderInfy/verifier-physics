# The exact time-step limit for monotone blends of Richtmyer and Lax-Friedrichs, in Lean

**Take the three-point scheme for u_t + f(u)_x = 0 whose flux is w times Richtmyer's plus 1 − w times that of
Lax-Friedrichs, with a constant weight w in [0, 1] and lam = dt/dx > 0. For every C^1 flux f, it is monotone on an
interval I if and only if lam |f'| ≤ 1 and w (1 + lam |f'|) ≤ 1 everywhere on I, or lam f' = 1 everywhere on I, or
lam f' = −1 everywhere on I.** In the last two cases the scheme is an exact shift by one cell.

"Monotone on I" means: for all states in I, the new value is nondecreasing in each of its three states, the other two
held fixed in I. The weight 0 is Lax-Friedrichs, 1/2 is FORCE, 1 is Richtmyer. Real arithmetic. Lean 4.30.0-rc1,
2026-12-23.

The general test for a monotone scheme with a two-point flux is standard: Lemma 4.8, page 50, of the
[lecture notes by Mishra, Fjordholm and Abgrall](https://www.uio.no/studier/emner/matnat/math/MAT4301/h23/numcl_notes.pdf),
where the proof is left to the reader. The theorem here works out what that test means for this family. The threshold is
known too. Chen and Toro (2004, section 2.7.1) derive 0 ≤ w ≤ 1/(1 + |c|), for |c| < 1, for linear advection from
non-negative coefficients, with c the Courant number. Toro and Titarev (2006, section 3) draw the same boundary for
linear advection, and for systems define GFORCE by taking the weight from a prescribed Courant number. We found no
condition for a general flux in either paper. Both were read in full by a language-model reader; the statements used
were checked on the page images. A summary page of Toro, *Riemann Solvers*, 3rd ed. 2009, section 18.2.2, gives the same
limit for linear advection. We read the summary, not the book. We have not found a source that states the exact condition
for a general f, but that is one search.

## The scheme

We wrote these definitions in Lean by hand. They are not read from a spec file, and the spec reader and the bound tool
are not involved. From `Blend.lean`:

```lean
noncomputable def mid (lam : ℝ) (f : ℝ → ℝ) (a b : ℝ) : ℝ := (a + b) / 2 - lam / 2 * (f b - f a)

noncomputable def flux (lam w : ℝ) (f : ℝ → ℝ) (a b : ℝ) : ℝ :=
  w * f (mid lam f a b) + (1 - w) * ((f a + f b) / 2 - (b - a) / (2 * lam))

noncomputable def update (lam w : ℝ) (f : ℝ → ℝ) (a b c : ℝ) : ℝ :=
  b - lam * (flux lam w f b c - flux lam w f a b)

def MonotoneIn (S : Set ℝ) (H : ℝ → ℝ → ℝ → ℝ) : Prop :=
  (∀ b ∈ S, ∀ c ∈ S, MonotoneOn (fun a => H a b c) S) ∧
  (∀ a ∈ S, ∀ c ∈ S, MonotoneOn (fun b => H a b c) S) ∧
  (∀ a ∈ S, ∀ b ∈ S, MonotoneOn (fun c => H a b c) S)
```

## The main statement

From `OnlyIf.lean`. `Icc lo hi` is the closed interval [lo, hi].

```lean
theorem monotone_iff (lam w lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1)
    (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam w f) ↔
      (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1)
```

`f` is C^1 on the whole line, not only on I, because `mid` can leave I when lam |f'| > 1.

The first case has no division, because Lean's 1/0 = 0 would make (1 − w)/w wrong at w = 0. As a quotient, from
`Cases.lean`:

```lean
theorem limit_of_pos (lam w lo hi : ℝ) (f : ℝ → ℝ) (hw : 0 < w) :
    (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ↔
      ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ min 1 ((1 - w) / w)

theorem limit_of_zero (lam lo hi : ℝ) (f : ℝ → ℝ) :
    (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ (0 : ℝ) * (1 + lam * |deriv f u|) ≤ 1) ↔
      ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1
```

The exact shifts, from `Enough.lean`, for any real `w`, `lo` and `hi`. Here `f` only has to be differentiable:

```lean
theorem shift_right (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = 1) :
    ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, ∀ c ∈ Icc lo hi, update lam w f a b c = a

theorem shift_left (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = -1) :
    ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, ∀ c ∈ Icc lo hi, update lam w f a b c = c
```

## Fixed weights, and Burgers

From `Cases.lean`: Lax-Friedrichs, FORCE, Richtmyer, the weight 1/(1 + c) with a prescribed Courant number c, and
Burgers' equation on [−M, M] with any weight. For Burgers there is no exact shift, because f' is not constant.

```lean
theorem lax_friedrichs (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam 0 f) ↔ ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1

theorem force (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam (1 / 2) f) ↔ ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1

theorem richtmyer (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam 1 f) ↔
      (∀ u ∈ Icc lo hi, deriv f u = 0) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1)

theorem prescribed_courant (lam c lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hc : 0 < c) (hc1 : c ≤ 1)
    (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam (1 / (1 + c)) f) ↔
      (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ c) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1)

theorem burgers (lam w M : ℝ) (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1) (hM : 0 < M) :
    MonotoneIn (Icc (-M) M) (update lam w fun u => u ^ 2 / 2) ↔ lam * M ≤ 1 ∧ w * (1 + lam * M) ≤ 1
```

## Axioms and proof

For all ten theorems above, Lean prints `depends on axioms: [propext, Classical.choice, Quot.sound]`. There is no
`sorry` and no `native_decide`, and we add no axiom.

Write s = lam f'(b), p = lam f'(mid(b,c)), q = lam f'(mid(a,b)). `Blend.lean` proves the three derivatives of the
update H:

- H_a = (1 + lam f'(a))/2 · (w q + 1 − w)
- H_b = w (1 − (1 + s)/2 · p + (1 − s)/2 · q)
- H_c = (1 − lam f'(c))/2 · (1 − w − w p)

**Enough.** If lam |f'| ≤ 1 on I, then |lam (f(b) − f(a))| ≤ |b − a| by the mean value inequality, so mid(a,b) lies
between a and b. Then the limit holds at all points used above, and the three derivatives are ≥ 0.

**Nothing more.** At a = b = c = u the three derivatives must be ≥ 0. That gives |s| ≤ 1, and w (1 + |s|) ≤ 1 or
|s| = 1, at every u in I. In Lean this includes the end points, by the derivative within the interval. If
w (1 + |s|) > 1 at some u, then |s| = 1 there and w > 1/2. The value 1/(2w) lies strictly between (1 − w)/w and 1, so
lam |f'| never takes it, and by continuity lam |f'| = 1 on all of I. The value 0 is then not taken either, so lam f'
has one sign.

## The recorded run

`check.json`: four modules, one Lean process at a time, 33.1 s in all, peak 2.72 GiB.

Each change below is made in the main statement and keeps the proof. Lean rejects all three, with an error in
`monotone_iff`.

| change | the error |
|---|---|
| w (1 + lam \|f'\|) at most 11/10 | both directions no longer fit |
| exact shifts dropped | both directions no longer fit |
| lo < hi dropped | the proof uses `hI`, which is gone |

Such an error shows that the proof does not fit the changed statement, not that the statement is false. But all three
are false, each by a linear flux with lam = 1 and w = 1. These examples are by hand and tested in exact fractions, not
in Lean:

| change | flux and interval | why the changed statement is false |
|---|---|---|
| at most 11/10 | f u = u/10 on [0, 1] | the right side holds, but H(0,0,1) = −9/200 < 0 = H(0,0,0) |
| exact shifts dropped | f u = u on [0, 1] | H = a is monotone, but w (1 + lam f') = 2 |
| lo < hi dropped | f u = 2u on [0, 0] | one state, so monotone, but lam f' = 2 |

The test also tries Burgers on [−1, 1] in exact fractions, for w = 0, 1/4, 1/2, 2/3 and 9/10. At the largest allowed
lam, 3000 random increases in each state never lower H. At that lam plus 1/50 an explicit increase does. For w = 1 an
explicit increase lowers H at lam = 1/50.

[The referee's report](referee/referee.json) is a check of the statement by another model (gpt-6.3-astra, high effort)
that had been told the claim. It is not a second proof.

## Not covered

- A weight that depends on the states. GFORCE as Toro and Titarev define it uses a prescribed Courant number, so its
  weight is a constant. We infer that the theorem applies to one step of it for a scalar law with fixed dt/dx. A variant
  whose weight uses a local wave speed is not covered, and neither is the multistage use of GFORCE (MUSTA).
- Floating-point arithmetic.
- Fluxes that are not C^1 on the whole line, and systems.
- Any code. The definitions above are ours, and no solver was compared with them.

## How to run it

You need `uv`, Lean through `elan`, and GNU time at `/usr/bin/time`. From the top of the repository:

```
cd lean && lake exe cache get && cd ..     # the prebuilt Mathlib, several GB; a full `lake build` is not needed
uv run python research/next-paper/lam-blend-lean/check.py
```

With a built Mathlib of the same version elsewhere, skip the first line and add `--packages DIR`, where DIR is its
`.lake/packages`. With `--write` the script records the run. `tests/test_lam_blend_lean.py` compares the record with
the files, without Lean. CI does not run Lean on this proof.
