# A general theorem beside our exact limits

A public Lean library has a CFL theorem for every scalar three-point monotone flux. This note says what the theorem
states, checked in its source, and which CFL number it gives for the Burgers fluxes whose exact limit we certify.

All CFL numbers are `M dt/dx`, for Burgers (`f(u) = u^2/2`) with states in `[-M, M]`.

| flux | L1 | L2 | general theorem, `M/(L1+L2)` | our exact limit |
|---|---|---|---|---|
| Rusanov, local speed `max(abs uL, abs uR)` | 2M | 2M | 1/4 | 1/3 |
| Engquist-Osher | M | M | 1/2 | 1 |
| Godunov, square form (max form: the same values) | M | M | 1/2 | 1 |

- **Not equally proven.** L1 and L2 are derived by hand below and checked on grids. They are not proved in Lean. Our exact
  limits are proved in Lean, and are read from `runs.json`.
- **1/4 is not a number the library states.** It is their general theorem with our slopes. Their own Rusanov instance has a
  constant speed. That is a different flux, and for it their theorem gives 1/2 on Burgers.
- **The gap is no weakness of their theorem.** It is sharp for the class of all fluxes with given L1 and L2. A single
  flux in the class can do better.
- **The better number is not new mathematics.** On paper, one supremum over the shared middle state gives 1/3, 1 and 1
  too (last section). We do not claim that condition. What we add: a program computes the number from the file, with a
  Lean proof that it is exact. For a broken flux the command also prints a failing pair of states: that pair is found and
  checked by exact Python, while Lean proves that one exists above the limit.

## The source

- Library: google-deepmind/formal-papers (Lean 4). Licence: Apache License 2.0, from the repository's `LICENSE` and README.
  The Lean file has no licence header of its own.
- File: `PaperLib/NumericalAnalysis/FiniteVolume/ScalarRiemannEntropy.lean`, at revision
  `91adefe6461210c45db016e24d90cbff62062886` (5 December 2026), read on 23 December 2026 from
  <https://raw.githubusercontent.com/google-deepmind/formal-papers/91adefe6461210c45db016e24d90cbff62062886/PaperLib/NumericalAnalysis/FiniteVolume/ScalarRiemannEntropy.lean>
- 92,530 bytes, sha256 `c77041a181a9c2d8bd42ec42c12f28bb6172a989c265d77b39a2b60e671715c7`, git blob
  `687cf349ca505c8211252e615e97c24e2aebe82d`. The text reached us through a page-extraction service, so we computed the git
  blob id of our copy. It is the id the repository lists for the file.

We read it as text. We did not compile it, and did not ask Lean for its axioms.

## The statements

Quoted from that file, proofs left out. (c) the authors of formal-papers, Apache License 2.0.

```lean
-- line 530
def IsMonotoneConservativeFlux (f : ℝ → EuclideanSpace ℝ (Fin d))
    (h : ℝ → ℝ → EuclideanSpace ℝ (Fin d) → ℝ) (m M L₁ L₂ : ℝ)
    (n : EuclideanSpace ℝ (Fin d)) : Prop :=
  0 ≤ L₁ ∧ 0 ≤ L₂ ∧
    (∀ u ∈ Set.Icc m M, h u u n = ⟪f u, n⟫_ℝ) ∧
    (∀ uL ∈ Set.Icc m M, ∀ uR ∈ Set.Icc m M, h uL uR n = -h uR uL (-n)) ∧
    (∀ uL₁ ∈ Set.Icc m M, ∀ uL₂ ∈ Set.Icc m M, ∀ uR ∈ Set.Icc m M,
      uL₁ ≤ uL₂ → h uL₁ uR n ≤ h uL₂ uR n) ∧
    (∀ uL ∈ Set.Icc m M, ∀ uR₁ ∈ Set.Icc m M, ∀ uR₂ ∈ Set.Icc m M,
      uR₁ ≤ uR₂ → h uL uR₂ n ≤ h uL uR₁ n) ∧
    (∀ uL₁ ∈ Set.Icc m M, ∀ uL₂ ∈ Set.Icc m M, ∀ uR ∈ Set.Icc m M,
      |h uL₁ uR n - h uL₂ uR n| ≤ L₁ * |uL₁ - uL₂|) ∧
    (∀ uL ∈ Set.Icc m M, ∀ uR₁ ∈ Set.Icc m M, ∀ uR₂ ∈ Set.Icc m M,
      |h uL uR₁ n - h uL uR₂ n| ≤ L₂ * |uR₁ - uR₂|)

-- line 672
noncomputable def threePointStep (h : ℝ → ℝ → EuclideanSpace ℝ (Fin d) → ℝ)
    (uL u uR : ℝ) (n : EuclideanSpace ℝ (Fin d)) (α : ℝ) : ℝ :=
  u - (h u uR n - h uL u n) / (2 * α)

-- line 694
theorem threePointStep_mono {f : ℝ → EuclideanSpace ℝ (Fin d)}
    {h : ℝ → ℝ → EuclideanSpace ℝ (Fin d) → ℝ} {m M L₁ L₂ α : ℝ}
    {n : EuclideanSpace ℝ (Fin d)} (hf : IsMonotoneConservativeFlux f h m M L₁ L₂ n)
    (hα_pos : 0 < α) (hCFL : L₁ + L₂ ≤ 2 * α)
    {uL₁ u₁ uR₁ uL₂ u₂ uR₂ : ℝ}
    (hL₁ : uL₁ ∈ Set.Icc m M) (hM₁ : u₁ ∈ Set.Icc m M) (hR₁ : uR₁ ∈ Set.Icc m M)
    (hL₂ : uL₂ ∈ Set.Icc m M) (hM₂ : u₂ ∈ Set.Icc m M) (hR₂ : uR₂ ∈ Set.Icc m M)
    (hL : uL₁ ≤ uL₂) (hM : u₁ ≤ u₂) (hR : uR₁ ≤ uR₂) :
    threePointStep h uL₁ u₁ uR₁ n α ≤ threePointStep h uL₂ u₂ uR₂ n α

-- line 1097
theorem isMonotoneConservativeFlux_godunovDirFlux_of_mul_norm
    {f : ℝ → EuclideanSpace ℝ (Fin d)} {Lf : ℝ≥0} {m M : ℝ}
    (hLip : LipschitzOnWith Lf f (Set.Icc m M)) (n : EuclideanSpace ℝ (Fin d)) :
    IsMonotoneConservativeFlux f (godunovDirFlux f) m M ((Lf : ℝ) * ‖n‖)
      ((Lf : ℝ) * ‖n‖) n

-- line 1133
noncomputable def rusanovDirFlux (f : ℝ → EuclideanSpace ℝ (Fin d)) (α uL uR : ℝ)
    (n : EuclideanSpace ℝ (Fin d)) : ℝ :=
  (⟪f uL, n⟫_ℝ + ⟪f uR, n⟫_ℝ) / 2 - (α / 2) * (uR - uL)

-- line 1201
theorem isMonotoneConservativeFlux_rusanovDirFlux
    {f : ℝ → EuclideanSpace ℝ (Fin d)} {Lf : ℝ≥0} {m M : ℝ}
    (hLip : LipschitzOnWith Lf f (Set.Icc m M)) {n : EuclideanSpace ℝ (Fin d)} (hn : ‖n‖ = 1) :
    IsMonotoneConservativeFlux f (rusanovDirFlux f (Lf : ℝ)) m M (Lf : ℝ) (Lf : ℝ) n

-- line 1330
theorem threePointStep_cfl_sharp_counterexample {L₁ L₂ α : ℝ}
    (hL₁ : 0 ≤ L₁) (hL₂ : 0 ≤ L₂) (hα_pos : 0 < α) (hα_lt : α < (L₁ + L₂) / 2) :
    ∃ (f : ℝ → EuclideanSpace ℝ (Fin 1)) (h : ℝ → ℝ → EuclideanSpace ℝ (Fin 1) → ℝ)
      (n : EuclideanSpace ℝ (Fin 1)) (uL u uR : ℝ), ‖n‖ = 1 ∧
      IsMonotoneConservativeFlux f h 0 1 L₁ L₂ n ∧
      uL ∈ Set.Icc (0 : ℝ) 1 ∧ u ∈ Set.Icc (0 : ℝ) 1 ∧ uR ∈ Set.Icc (0 : ℝ) 1 ∧
      threePointStep h uL u uR n α ∉ Set.Icc (0 : ℝ) 1
```

## What we checked in the source

| | question | answer |
|---|---|---|
| a | Are the Lipschitz and monotonicity hypotheses on `[m, M]` only? | Yes. All six conditions on `h` ask for states in `Set.Icc m M`. |
| b | Is the step `u - (h u uR - h uL u)/(2α)`, with `L₁ + L₂ ≤ 2α`? | Yes, and `0 < α`. With `dt/dx = 1/(2α)` this is `dt/dx (L₁ + L₂) ≤ 1`. |
| c | Has their Rusanov flux a constant speed, with `L₁ = L₂ = Lf` at `α = Lf`? | Yes. `α` is a number that does not depend on the states. The comment above the definition says "Rusanov / local Lax–Friedrichs", but the speed is not local. |
| d | Has their Godunov flux `L₁ = L₂ = Lf`? | Yes, times `‖n‖`. |
| e | Is the counterexample for the class, not for each flux? | Yes. For given `L₁`, `L₂` and too small an `α`, *some* flux fails: in the proof a linear one. It says nothing about a given nonlinear flux. It says that the step leaves `[0, 1]`; since a constant state stays put, that step is not monotone either (our remark). |
| f | Is there an Engquist-Osher or a local-speed Rusanov instance in the directory? | No instance of either, see below. |
| g | Do these theorems rest on a visible `axiom` or `sorry`? | None visible, see below. |

**(f)** We fetched all 81 `.lean` files of the directory `FiniteVolume` and its subdirectories at that revision, each with
its git blob id checked, and searched the text.
- Engquist-Osher: no hit in any spelling. "Osher" occurs only in other names, such as Shu-Osher.
- `IsMonotoneConservativeFlux` and `threePointStep` occur only in `ScalarRiemannEntropy.lean`. So no other file there has an
  instance of the theorem.
- Rusanov occurs in two other files. `RiemannSolver.lean` uses a constant speed. `PathConservative/Fluctuations.lean`
  defines Rusanov *fluctuations* for systems, with a speed `α uL uR` that is any function of the two states. A local speed can be put there.
  What is proved about them is an identity and a consistency property, with no monotonicity and no CFL condition.
- This was a search by names, with the definitions of the hits read. We did not read all 81 files. A flux under
  another name could be missed.

**(g)** The words `sorry`, `axiom`, `admit`, `native_decide` and `megatheorem` (the library's tag for a result taken as an
axiom) are absent from `ScalarRiemannEntropy.lean` and from the two library files it needs, `GodunovFlux.lean` and
`TimeIntegration/OperatorSplitting.lean`. In the other files of the directory only two comments have the word "axiom".
The last of the three files imports Mathlib and four modules of the library TauCeti, which we did not check. Only a build with
`#print axioms` could settle it, and we made none.

## The slopes, by hand

For a flux `F(uL, uR)`, L1 is the largest `|∂F/∂uL|` and L2 the largest `|∂F/∂uR|` on `[-M, M]^2`. The fluxes are continuous and
made of finitely many polynomial pieces, so these are the smallest Lipschitz constants. All three fluxes satisfy
`F(uL, uR) = F(-uR, -uL)`, so L2 = L1 and only L1 needs work. All three rise in `uL` and fall in `uR`.

The theorem also asks for `h uL uR n = -h uR uL (-n)`. In one dimension that defines `h` for the direction `-1` from `h` for
the direction `+1`, and restricts nothing.

**Rusanov with local speed**, `F = (uL^2 + uR^2)/4 - max(|uL|, |uR|) (uR - uL)/2`. By which state has the larger size:
- `uL >= |uR|`: `∂F/∂uL = (3 uL - uR)/2`, at most 2M, **reached at `uL = M`, `uR = -M`**;
- `-uL >= |uR|`: `∂F/∂uL = (uR - uL)/2`, at most M;
- `|uR| >= |uL|`: `∂F/∂uL = (uL + |uR|)/2`, at most M.

None is negative. So L1 = 2M, and by the symmetry L2 = 2M, reached at the same pair. General theorem: `M/(4M) = 1/4`.

**Engquist-Osher**, `F = max(uL, 0)^2/2 + min(uR, 0)^2/2`: `∂F/∂uL = max(uL, 0)`, at most M, reached at `uL = M`.
`|∂F/∂uR| = |min(uR, 0)|`, at most M, reached at `uR = -M`. General theorem: 1/2.

**Godunov**, `F = max(max(uL, 0)^2, min(uR, 0)^2)/2`: where the first square is the larger, `∂F/∂uL = max(uL, 0)`, elsewhere it is
0. At most M, reached at `(M, 0)`; L2 = M is reached at `(0, -M)`. General theorem: 1/2. This is the same function in
square form and in max form, and Lean certifies both at 1.

**Their Rusanov flux**, for Burgers with constant speed M: `∂F/∂uL = (uL + M)/2` and `|∂F/∂uR| = (M - uR)/2`, both at most M.
General theorem: 1/2. Lines 1228 and following of their file have such an instance for Burgers on `[-1, 1]`, with `L₁ = L₂ = 1`.

## Grid check

    uv run python research/next-paper/spec-to-bound/slopes.py

It takes the flux formulas from the spec files, and computes the largest difference quotients between neighbours on the grid
of multiples of M/n, in exact fractions. It takes about 5 seconds.

| flux | n = 4 | n = 8 | n = 16 | n = 32 | by hand |
|---|---|---|---|---|---|
| Rusanov, L1 and L2 | 27/16 | 59/32 | 123/64 | 251/128 | 2 |
| Engquist-Osher and both Godunov forms, L1 and L2 | 7/8 | 15/16 | 31/32 | 63/64 | 1 |
| their Rusanov, constant speed, L1 and L2 | 15/16 | 31/32 | 63/64 | 127/128 | 1 |

A quotient never exceeds the true slope bound, so grid values are **lower bounds**. They stay below the values by hand and
tend to them. This is a check, not a proof.

## Why the exact limit is larger

The general theorem adds the largest slope in `uL` to the largest slope in `uR`, wherever each is reached. In a step
`u - λ (F(u, uR) - F(uL, u))` both slopes are taken at the same middle state `u`. For a monotone flux the step is monotone exactly
when `λ` times the largest value of

    ∂F/∂uL (u, uR)  +  |∂F/∂uR (uL, u)|        over u, uL, uR in [-M, M]

is at most 1. This is a pen-and-paper condition, and not ours.
- Rusanov: for `u >= 0` the first term is at most `max(2u, (u + M)/2)` and the second at most `max(u, (M - u)/2)`. The sum is largest at
  `u = M`: 2M + M = 3M, reached with `uL = uR = -M`. `u < 0` is the mirror image. Limit 1/3. The two slopes of size 2M need opposite signs of `u`.
- Engquist-Osher and Godunov: at most `max(u, 0) + |min(u, 0)| = |u|`, so M. Limit 1.

The grid script prints this sum as "shared": 47/16 for Rusanov and 63/64 for the others at n = 32, against 3 and 1. The numbers agree
with the limits Lean certified.

## Proven, tested, not covered

- **Proven in Lean, by us:** the column "our exact limit", for the bytes of the files (`RESULTS.md`).
- **By hand, tested on grids:** L1, L2, the general column and the shared sum.
- **Read, not compiled:** the library's statements. That they hold rests on the library's own build.
- **Not covered:** a Lean proof that our fluxes satisfy `IsMonotoneConservativeFlux`. We have none, so no Lean theorem states 1/4
  or 1/2 for our files. Files with `lam`, a parameter or limiters have no entry in either column.
