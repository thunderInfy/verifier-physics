# Can the Burgers convergence theorem be proved in Lean instead of cited?

Probe of 2026-12-28. The cited theorem is Crandall and Majda (1980), Theorem 1 (CONVERGENCE_SCOPE.md): conservative,
consistent, Lipschitz and monotone implies convergence in L1 to the entropy solution. Labels: **[compiled]** Lean
accepted it here; **[read]** we read the source, and compiled nothing; **[judgement]** our opinion.

## Verdict: feasible with the named lemmas below, after a toolchain change

- **[read]** A public library, PaperLib, has the PDE half for any C1 flux and bounded data: the usual Kruzkov definition,
  existence, uniqueness, cone contraction, a compactness theorem. Its scheme half is for Lax-Friedrichs only.
- **[compiled]** The estimates on the grid hold for ANY monotone three-point flux: `MonotoneEstimates.lean`. Its
  two hypotheses are H4 and H5 of `Godunov.lean`, which that file proves for the Godunov flux.
- **[judgement]** The rest is one long lemma (E1), several routine ones, and a move of our Lean pin. No step looks open.
- **The jump of setup_fixed_step.py does not need the general theorem.** `FanRate.lean` already proves convergence to the
  fan, with a rate. What stays cited there is one sentence, "the fan is the entropy solution". See "Short route".
  (Since then, 2026-12-28: `EntropySolution.lean` proves that the fan and the shock are entropy solutions, by the direct way
  there. That each is the only one is still cited.)

**The library was not built.** Cloning it was refused in this session, so its axioms are unknown to us and every
statement about it is [read]. Building it is the first thing to do before relying on it.

## Sources

| | commit | licence |
|---|---|---|
| google-deepmind/formal-papers (PaperLib), tag v4.36.0 | `73c76b4ba5589d4214cc55baeacc7d3984d29c86` | Apache 2.0 |
| google-deepmind/formal-papers-2026, `arxiv/2604.26383` | `f9d1bd914e884d4f49573abc7aa3f2ba82fec413` | paper text CC BY 4.0; code licence not checked |

It uses Lean v4.36.0 and Mathlib v4.36.0 (`fc4f59e5`), plus TauCeti (`d91980bd`) and cslib (`22b39634`). We pin Lean
v4.30.0-rc1 and Mathlib `f369f66e`. The library uses the module system and newer names, so we must move our pin or
back-port [judgement]. We saw no olean cache for PaperLib or TauCeti, so expect to compile those from source [judgement].

## Axioms

Library theorems (`tendsto_l1_lfApprox_kruzkov`, `kruzkov_uniqueness_ae_proof`, `exists_diag_subseq_l1_cauchy`): **not
obtained**. The paper package's README claims the three standard ones. The nine files we read contain no `sorry`, `admit`,
`axiom` or `native_decide`. Our file, on our pin, verbatim (record: `MonotoneEstimates.check.txt`):

```
'MonotoneEstimates.entropy_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'MonotoneEstimates.entFlux_consistent' depends on axioms: [propext, Classical.choice, Quot.sound]
'MonotoneEstimates.run_contraction' depends on axioms: [propext, Classical.choice, Quot.sound]
'MonotoneEstimates.run_variation' depends on axioms: [propext, Classical.choice, Quot.sound]
'MonotoneEstimates.step_sub_self' depends on axioms: [propext, Classical.choice, Quot.sound]
```

## Is the library's statement the usual one? Yes [read]

- `IsKruzkovEntropySolution1D` (KruzkovBridge 96): bounded; the entropy inequality for every real k and every nonnegative
  smooth compactly supported test function on t > 0; `u 0 = u0` a.e.; t -> u(t) continuous in L1 on compact sets, t = 0
  included. It is not empty: solutions exist for all bounded data (KruzkovExistence 648), and it has a negative example.
- `tendsto_l1_lfApprox_kruzkov` (LaxFriedrichsBridge 640): no hypothesis is always false or hides the conclusion. It is
  narrower than Crandall and Majda: Lax-Friedrichs only, lambda set by the bound on the data; C1 flux; Lipschitz data of
  compact support; point samples, not cell averages; error integrated over a bounded box in (t, x), not uniform in t.

## The steps of the proof

Files are `PaperLib/Analysis/NonlinearKineticDecoupling/<File>.lean`, and `PaperLib/Analysis/PDE/ScalarLaxOleinik/` for
KruzkovBridge. Line numbers are of our extracted copies, about 3 more than in the repository. "LF": stated for
Lax-Friedrichs only. "Ours": `MonotoneEstimates.lean` [compiled].

| step | in the library [read] | for any monotone three-point flux |
|---|---|---|
| maximum bound | LF: `lfIter_mem_Icc`, KruzkovGrid 402 | ours: `run_mem` (Godunov also: H6 of Godunov.lean) |
| L1 contraction | LF: `lfIter_l1_contraction`, KruzkovGrid 503 | ours: `run_contraction` |
| BV in space | LF, Lipschitz data: `lfApprox_discrete_var_le`, KruzkovGrid 1208 | ours: `run_variation`, jumps allowed |
| L1 continuity in time | LF: `lfStep_sub_self_l1` 578, `lfApprox_time_diff_le` 1304, KruzkovGrid | ours for one step: `step_sub_self`; sum over steps missing (F2) |
| discrete entropy inequality | LF: `lfStep_entropy_le`, KruzkovGrid 523 | ours, every real k: `entropy_le`, `entFlux_consistent` |
| compactness | **reusable**: `exists_diag_subseq_l1_cauchy`, KruzkovCompactness 476; limit 566 | same; its hypotheses need F1, F2 |
| passage to the limit | LF: `lfApprox_limit_entropy_ineq`, KruzkovScheme 483. **Reusable** part: `tendsto_entropy_integral_of_l1_tendsto` 330 | missing: E1 |
| uniqueness | **reusable**: `kruzkov_uniqueness_ae_proof`, KruzkovContraction 1001; 1D: KruzkovBridge 403 | same |
| whole sequence | LF statement; the argument (LaxFriedrichsBridge 671-683) is generic | missing: G1, short |

## The statement to aim for: UNCHECKED

`approx G lam dx u0 t x` is to be defined: cell averages of `u0`, then `step G lam` iterated `⌊t / (lam * dx)⌋` times, read
on the cell of x. `MonoOn` and `LipOn` are those of `MonotoneEstimates.lean`.

```lean
theorem monotone_scheme_converges {f : ℝ → ℝ} (hf : ContDiff ℝ 1 f) {G : ℝ → ℝ → ℝ} {m M K lam : ℝ}
    (hlam : 0 < lam) (hK : 0 ≤ K) (hmono : MonoOn G m M lam) (hlip : LipOn G m M K)
    (hcons : ∀ a ∈ Icc m M, G a a = f a) {u₀ : ℝ → ℝ} (hint : Integrable u₀) (hbox : ∀ x, u₀ x ∈ Icc m M)
    {u : ℝ → ℝ → ℝ} (hu : IsKruzkovEntropySolution1D f u₀ u) :
    ∀ T > 0, ∀ ε > 0, ∃ δ > 0, ∀ dx, 0 < dx → dx < δ → ∀ t ∈ Icc 0 T,
      eLpNorm (fun x => approx G lam dx u₀ t x - u t x) 1 volume ≤ ENNReal.ofReal ε
```

This is row H7 of the scope with a C1 flux f (the library's uniqueness needs C1; Burgers has it). For data that are not
integrable, such as our jump, replace `hint` by measurability and `volume` by `volume.restrict (Icc (-R) R)`, for each R.

## Missing lemmas (sizes are judgement)

- **P. Port**: move our pin to v4.36.0 or back-port the library. It affects every Lean file and stored check we have.
- **E1. Limit of the entropy inequality** for general G and lam: `entropy_le` times a test function, summed by parts,
  tends to the Kruzkov inequality. The largest one; the Lax-Friedrichs version is about 600 lines.
- **F1. From grid to line**: `approx` is measurable, bounded and integrable, and its shift bound follows from
  `run_variation`. The library's `gridIndex` lemmas (KruzkovGrid 645-1006) are not tied to the scheme.
- **F2. Time bound**: sum `step_sub_self` over steps: ∫|approx t - approx s| ≤ 2 K TV(u0) (|t - s| + lam dx).
- **F3. Initial data**: cell averages of integrable data converge in L1 and do not increase box or variation.
- **G1. Assembly**, uniform in t on [0, T]: compactness, E1, uniqueness, then every subsequence has the same limit.
- **H1. Jump data**: cut `u0` off outside a window. On a smaller window the run is unchanged (scheme cone) and so is the
  entropy solution (KruzkovContraction 984, which also supplies what H10_REDUCTION.md calls standard but uncited).
  Cut-off data have bounded variation, so Lipschitz data are never needed: our estimates allow jumps.
- **D1. All of L1 ∩ L∞**: density of compactly supported BV data plus both contractions, and no mass escaping to infinity.
  Needed only for the full theorem, not for our jump.

## Short route for setup_fixed_step.py (data -1, 1; lambda 1/2; T 1/2)

`FanRate.lean` gives, in our checked Lean, |run - fan| ≤ (b - a)(√(max(|a|,|b|) t dx) + dx) in L1 on the window. To remove
the citation, prove `IsKruzkovEntropySolution1D (fun v => v^2/2) jump fan`. Two ways [judgement]: directly (the fan is
continuous and piecewise smooth for t > 0), or from the Lax-Oleinik formula (KruzkovBridge 419). Either is much smaller
than E1 to G1. The direct one could be done at our pin with our own definition; that the fan is the ONLY entropy solution
would then still be cited, until the library is used. The shock of `ShockRate.lean` needs the same for a moving jump.

## Not checked

- Nothing in the library was compiled; the files imported by the nine we read were not searched for `sorry`.
- That the Lax-Friedrichs lemmas are "LF" was judged from statements and names used, not by trying to generalise them.
- No missing lemma above was attempted, except the grid estimates. The target statement was not type-checked.

**Suggested order**: (1) the fan lemma, at our pin; (2) allow the clone, build the four library files, print the axioms;
(3) decide on P; (4) E1, then F, G1, H1. Stop after (1) if only the fixed-step example matters.
