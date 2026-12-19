/-! From a unit-radius file to infinite rows and contacts with prefix lower bounds. -/

namespace NumSpec.Primitive.Certified

open Cumulative
open Converse (peak)

/-- The parameter is unique already from the formula on the decoded semantics. -/
structure Solver (F : ℝ → ℝ → ℝ) (θ : ℚ) : Prop where
  lo : 0 ≤ θ
  hi : θ ≤ 1
  formula : F = UnitRadius.flux θ
  unique : ∀ η : ℚ, 0 ≤ η → η ≤ 1 → F = UnitRadius.flux η → η = θ
  consistent : Rigidity.Consistent F
  cfl : Rigidity.UnderCFL F 1

variable {bytes : List ℕ} {d : Rays.Certificate} {v : Option Bool}

theorem decoded_solver (run : Pipeline.run bytes = .certified d v) (radius : d.radius = 1) :
    ∃ flag t, Decode.decode bytes = some (flag, t) ∧
      ∃ θ, Solver (fun p q => t.meaning p q) θ := by
  obtain ⟨flag, t, hd, ha, _⟩ := Pipeline.certified_iff.mp run
  obtain ⟨θ, ⟨lo, hi, eq⟩, uniq⟩ := (UnitRadius.accepted_iff_formula ha).mp radius
  have semantics : (fun p q => t.meaning p q) = fun p q => eval p q t.compile :=
    funext fun p => funext fun q => (t.correct p q).symm
  refine ⟨flag, t, hd, θ, ?_⟩
  rw [semantics]
  refine ⟨lo, hi, funext fun p => funext (eq p), ?_, (Discover.accepts_iff.mp ⟨d, ha⟩).2,
    (Rigidity.underCFL_eval_iff _ _).mpr ((UnitRadius.radius_iff_mono ha).mp radius)⟩
  exact fun η h₀ h₁ he => uniq η ⟨h₀, h₁, fun p q => congrFun (congrFun he p) q⟩

/-- Equality at any original lower bound is preserved and reflected at each site. -/
def Stable (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ 1) →
    ∀ (n : ℕ) (r : ℝ), (∀ i, r ≤ P u i) → ∀ j, P ((S F lam)^[n] u) j = r ↔ P u j = r

/-- The additive constant is fixed by the left infinite sum. -/
theorem prefix_peak (R : ℝ) : P (D (peak R)) = peak R := by
  funext k
  unfold P
  rw [tsum_eq_sum (s := ({0, 1} : Finset ℤ))]
  · simp [Converse.D_peak, peak]
    split_ifs <;> first | omega | ring
  · intro j hj
    simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hj
    simp [Converse.D_peak, hj.1, hj.2]

/-- The full peak is an admissible row of slopes whose entire prefix becomes zero. -/
def PeakErased (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  let R := 1 / lam
  let u := D (peak R)
  Summable u ∧ (∀ j, lam * |u j| ≤ 1) ∧
    (∀ j, u j = if j = 0 then R else if j = 1 then -R else 0) ∧
    P u = peak R ∧ (∀ j, 0 ≤ P u j) ∧ 0 < P u 0 ∧ P (S F lam u) = fun _ => 0

namespace Solver

variable {F : ℝ → ℝ → ℝ} {θ : ℚ} {lam r : ℝ} {u : ℤ → ℝ}
variable (h : Solver F θ) (hl : 0 < lam)
include h hl

theorem evolution (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ 1) (n : ℕ) :
    Evolution F lam u n :=
  Cumulative.iterate hl (Transfer.consistent h.consistent) (Transfer.monoAt h.cfl hl)
    (Transfer.cost h.consistent h.cfl hl) hu hb n

theorem corner :
    let R := 1 / lam
    (F R (-R) = R ^ 2 ↔ θ = 1) ∧ (θ < 1 → F R (-R) < R ^ 2) := by
  let R := 1 / lam
  have pos : 0 < R := one_div_pos.mpr hl
  have value : F R (-R) = (R ^ 2 + θ * R ^ 2) / 2 := by
    rw [h.formula]
    simp [UnitRadius.flux, max_eq_left pos.le]
  have gap (lt : θ < 1) : F R (-R) < R ^ 2 := by
    have cast : (θ : ℝ) < 1 := by exact_mod_cast lt
    rw [value]
    linarith only [mul_lt_mul_of_pos_right cast (sq_pos_of_pos pos)]
  refine ⟨⟨fun he => h.hi.eq_or_lt.resolve_right (fun lt => (gap lt).ne he), ?_⟩, gap⟩
  intro he
  rw [value, he, Rat.cast_one]
  ring

theorem eq_lower_iff (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ 1)
    (hr : ∀ i, r ≤ P u i) (j : ℤ) :
    P (S F lam u) j = r ↔ P u j = r ∨
      (P u (j - 1) = r ∧ P u (j + 1) = r ∧ P u j = r + 1 / lam ∧ θ = 1) := by
  have hp : Admissible lam (P u) := by rwa [Admissible, D_P hu]
  have step : P (S F lam u) = T F lam (P u) := (h.evolution hl hu hb 1).primitive
  rw [step, Transfer.eq_lower_iff h.consistent h.cfl hl hp hr, (h.corner hl).1]

theorem stable_of_lt (lt : θ < 1) : Stable F lam := by
  intro u hu hb n r hr j
  have hp : Admissible lam (P u) := by rwa [Admissible, D_P hu]
  rw [(h.evolution hl hu hb n).primitive]
  exact Transfer.eq_lower_iterate_iff h.consistent h.cfl hl hp hr
    (.inr ((h.corner hl).2 lt)) n j

theorem endpoint_peak (he : θ = 1) : PeakErased F lam := by
  let R := 1 / lam
  let u := D (peak R)
  have pos : 0 < R := one_div_pos.mpr hl
  have hu : Summable u := summable_of_hasFiniteSupport (Converse.peak_finite R)
  have hb : ∀ j, lam * |u j| ≤ 1 := Converse.peak_admissible hl pos.le le_rfl
  have hp : P u = peak R := prefix_peak R
  have low (j : ℤ) : 0 ≤ P u j := by
    rw [hp, peak]
    split <;> first | exact pos.le | exact le_rfl
  refine ⟨hu, hb, Converse.D_peak R, hp, low, ?_, ?_⟩
  · change 0 < P u 0
    rw [hp, peak, if_pos rfl]
    exact pos
  funext j
  apply (h.eq_lower_iff hl hu hb low j).mpr
  rw [hp]
  by_cases hj : j = 0
  · subst j
    exact .inr ⟨by norm_num [peak], by norm_num [peak], by simp [peak, R], he⟩
  · exact .inl (if_neg hj)

theorem lt_iff_stable : θ < 1 ↔ Stable F lam := by
  refine ⟨h.stable_of_lt hl, fun stable => h.hi.lt_of_ne ?_⟩
  intro he
  obtain ⟨hu, hb, _, _, low, pos, zero⟩ := h.endpoint_peak hl he
  exact pos.ne' ((stable _ hu hb 1 0 low 0).mp (congrFun zero 0))

end Solver

/-- All conclusions use the tree actually decoded from the certified bytes. -/
theorem certified_file (run : Pipeline.run bytes = .certified d v) (radius : d.radius = 1) :
    ∃ flag t, Decode.decode bytes = some (flag, t) ∧
      ∃ θ : ℚ, let F := fun p q => t.meaning p q
        Solver F θ ∧ ∀ lam : ℝ, 0 < lam →
          (∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ 1) → ∀ n, Evolution F lam u n) ∧
          (∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ 1) →
            ∀ r, (∀ i, r ≤ P u i) → ∀ j, P (S F lam u) j = r ↔ P u j = r ∨
              (P u (j - 1) = r ∧ P u (j + 1) = r ∧ P u j = r + 1 / lam ∧ θ = 1)) ∧
          (θ < 1 ↔ Stable F lam) ∧ (θ = 1 → PeakErased F lam) := by
  obtain ⟨flag, t, hd, θ, h⟩ := decoded_solver run radius
  exact ⟨flag, t, hd, θ, h, fun _ hl => ⟨fun _ => h.evolution hl,
    fun _ hu hb _ => h.eq_lower_iff hl hu hb, h.lt_iff_stable hl, h.endpoint_peak hl⟩⟩

end NumSpec.Primitive.Certified
