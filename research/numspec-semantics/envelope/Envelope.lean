import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-! Pointwise envelopes on the nonnegative quadrant with a prescribed diagonal. -/

namespace NumSpec.Envelope

noncomputable section

def Slots (G : ℝ → ℝ → ℝ) : Prop :=
  ∀ ⦃a b y : ℝ⦄, 0 ≤ a → a ≤ b → 0 ≤ y →
    G b y - G a y ∈ Set.Icc 0 (max b y * (b - a)) ∧
    G y b - G y a ∈ Set.Icc 0 (max b y * (b - a))

def Axes (G : ℝ → ℝ → ℝ) : Prop :=
  ∀ ⦃t : ℝ⦄, 0 ≤ t → G t 0 = t ^ 2 / 2 ∧ G 0 t = t ^ 2 / 2

def Diagonal (θ : ℝ) (G : ℝ → ℝ → ℝ) : Prop :=
  ∀ ⦃t : ℝ⦄, 0 ≤ t → G t t = (1 + θ) * t ^ 2 / 2

structure Admissible (θ : ℝ) (G : ℝ → ℝ → ℝ) : Prop where
  slots : Slots G
  axes : Axes G
  diagonal : Diagonal θ G

def L (θ x y : ℝ) : ℝ :=
  max (max x y ^ 2 / 2) (x * y - (1 - θ) * max x y ^ 2 / 2)

def U (θ x y : ℝ) : ℝ :=
  (max x y ^ 2 + θ * min x y ^ 2) / 2

variable {θ x y : ℝ} {G : ℝ → ℝ → ℝ}

private theorem L_symm (θ x y : ℝ) : L θ x y = L θ y x := by
  rw [L, L, max_comm x y, mul_comm x y]

private theorem U_symm (θ x y : ℝ) : U θ x y = U θ y x := by
  rw [U, U, max_comm x y, min_comm x y]

/-- Bisecting repeatedly makes a one-sided quadratic increment bound vanish. -/
theorem quadratic_increment {g : ℝ → ℝ} {m M : ℝ} (hm : m ≤ M)
    (h : ∀ ⦃a b⦄, m ≤ a → a ≤ b → b ≤ M → g b - g a ≤ (b - a) ^ 2 / 2) :
    g M ≤ g m := by
  have bound (n : ℕ) : ∀ ⦃a b⦄, m ≤ a → a ≤ b → b ≤ M →
      2 ^ n * (g b - g a) ≤ (b - a) ^ 2 / 2 := by
    induction n with
    | zero => simpa using h
    | succ n ih =>
      intro a b ha hab hb
      have hl : a ≤ (a + b) / 2 := by linarith
      have hr : (a + b) / 2 ≤ b := by linarith
      rw [pow_succ]
      linarith only [ih ha hl (hr.trans hb), ih (ha.trans hl) hr hb]
  by_contra! hpos
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt ((M - m) ^ 2 / 2 / (g M - g m))
    (show (1 : ℝ) < 2 by norm_num)
  exact (bound n le_rfl hm le_rfl).not_gt ((div_lt_iff₀ (sub_pos.mpr hpos)).mp hn)

theorem axis_bound (hs : Slots G) (ha : Axes G) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    max x y ^ 2 / 2 ≤ G x y := by
  rcases le_total x y with h | h
  · rw [max_eq_right h, ← (ha hy).2]
    exact sub_nonneg.mp (hs le_rfl hx hy).1.1
  · rw [max_eq_left h, ← (ha hx).1]
    exact sub_nonneg.mp (hs le_rfl hy hx).2.1

private theorem ordered {m M : ℝ} (h : Admissible θ G) (hm : 0 ≤ m) (hmM : m ≤ M) :
    L θ M m ≤ G M m ∧ G M m ≤ U θ M m := by
  have hM := hm.trans hmM
  refine ⟨max_le (axis_bound h.slots h.axes hM hm) ?_, ?_⟩
  · have cost := (h.slots hm hmM hM).2.2
    rw [max_self, h.diagonal hM] at cost
    rw [max_eq_left hmM]
    linarith only [cost]
  · have step : G M m - M ^ 2 / 2 ≤ G m m - m ^ 2 / 2 := by
      apply quadratic_increment (g := fun t => G t m - t ^ 2 / 2) hmM
      intro a b ha hab _
      have cost := (h.slots (hm.trans ha) hab hm).1.2
      rw [max_eq_left (ha.trans hab)] at cost
      linarith only [cost]
    rw [h.diagonal hm] at step
    rw [U, max_eq_left hmM, min_eq_right hmM]
    linarith only [step]

/-- The comparison imposes no symmetry on the competing function. -/
theorem bounds (h : Admissible θ G) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    L θ x y ≤ G x y ∧ G x y ≤ U θ x y := by
  rcases le_total y x with hxy | hxy
  · exact ordered h hy hxy
  have flip : Admissible θ (fun a b => G b a) :=
    ⟨fun _ _ _ ha hab hb => (h.slots ha hab hb).symm, fun _ ht => (h.axes ht).symm,
      fun _ ht => h.diagonal ht⟩
  rw [L_symm, U_symm]
  exact ordered flip hx hxy

-- Join the two slot estimates at the diagonal, then reflect the result.
private theorem slots_of_pieces (symm : ∀ x y, G x y = G y x)
    (low : ∀ ⦃a b y⦄, 0 ≤ a → a ≤ b → b ≤ y → G b y - G a y ∈ Set.Icc 0 (y * (b - a)))
    (high : ∀ ⦃a b y⦄, 0 ≤ y → y ≤ a → a ≤ b → G b y - G a y ∈ Set.Icc 0 (b * (b - a))) :
    Slots G := by
  intro a b y ha hab hy
  rw [symm y b, symm y a, and_self]
  rcases le_total b y with h | h
  · rw [max_eq_right h]
    exact low ha hab h
  rw [max_eq_left h]
  rcases le_total y a with k | k
  · exact high hy k hab
  obtain ⟨l₁, l₂⟩ := low ha k le_rfl
  obtain ⟨r₁, r₂⟩ := high hy le_rfl h
  have cost := mul_le_mul_of_nonneg_right h (sub_nonneg.mpr k)
  constructor <;> linarith

private theorem square_cost {a b : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) :
    b ^ 2 / 2 - a ^ 2 / 2 ∈ Set.Icc 0 (b * (b - a)) := by
  constructor
  · linarith only [(sq_le_sq₀ ha (ha.trans hab)).mpr hab]
  · linarith only [sq_nonneg (b - a)]

private theorem L_slots (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) : Slots (L θ) := by
  apply slots_of_pieces (L_symm θ)
  · intro a b y ha hab hby
    rw [L, L, max_eq_right hby, max_eq_right (hab.trans hby)]
    have cost := mul_nonneg ((ha.trans hab).trans hby) (sub_nonneg.mpr hab)
    constructor
    · exact sub_nonneg.mpr (max_le_max le_rfl (by linarith only [cost]))
    · rw [sub_le_iff_le_add, add_comm, ← max_add_add_right]
      exact max_le_max (by linarith only [cost]) (by linarith only)
  · intro a b y hy hya hab
    have ha := hy.trans hya
    obtain ⟨sq₁, sq₂⟩ := square_cost ha hab
    rw [L, L, max_eq_left (hya.trans hab), max_eq_left hya]
    constructor
    · apply sub_nonneg.mpr
      refine max_le (le_trans (sub_nonneg.mp sq₁) (le_max_left _ _)) ?_
      -- If the second branch falls, its initial value is at most (1-θ)ab/2.
      rcases le_total y ((1 - θ) * (a + b) / 2) with h | h
      · apply le_trans _ (le_max_left _ _)
        linarith only [mul_le_mul_of_nonneg_left h ha,
          mul_nonneg h₀ (mul_nonneg ha (ha.trans hab)),
          mul_le_mul_of_nonneg_right hab (ha.trans hab)]
      · apply le_trans _ (le_max_right _ _)
        linarith only [mul_le_mul_of_nonneg_right h (sub_nonneg.mpr hab)]
    · rw [sub_le_iff_le_add, add_comm, ← max_add_add_right]
      refine max_le_max (by linarith only [sq₂]) ?_
      linarith only [mul_nonneg (sub_nonneg.mpr h₁) sq₁,
        mul_le_mul_of_nonneg_right (hya.trans hab) (sub_nonneg.mpr hab)]

theorem L_admissible (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) : Admissible θ (L θ) := by
  refine ⟨L_slots h₀ h₁, ?_, ?_⟩
  · intro t ht
    rw [L_symm θ 0 t, and_self, L, max_eq_left ht, max_eq_left]
    linarith only [mul_nonneg (sub_nonneg.mpr h₁) (sq_nonneg t), sq_nonneg t]
  · intro t _
    rw [L, max_self, max_eq_right]
    · ring
    · linarith only [mul_nonneg h₀ (sq_nonneg t)]

theorem U_admissible (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) : Admissible θ (U θ) := by
  refine ⟨slots_of_pieces (U_symm θ) ?_ ?_, ?_, ?_⟩
  · intro a b y ha hab hby
    obtain ⟨sq₁, sq₂⟩ := square_cost ha hab
    rw [U, U, max_eq_right hby, min_eq_left hby, max_eq_right (hab.trans hby),
      min_eq_left (hab.trans hby)]
    constructor
    · linarith only [mul_nonneg h₀ sq₁]
    · linarith only [mul_le_mul_of_nonneg_right h₁ sq₁, sq₂,
        mul_le_mul_of_nonneg_right hby (sub_nonneg.mpr hab)]
  · intro a b y hy hya hab
    obtain ⟨sq₁, sq₂⟩ := square_cost (hy.trans hya) hab
    rw [U, U, max_eq_left (hya.trans hab), min_eq_right (hya.trans hab),
      max_eq_left hya, min_eq_right hya]
    constructor <;> linarith only [sq₁, sq₂]
  · intro t ht
    simp [U, max_eq_left ht, min_eq_right ht, max_eq_right ht, min_eq_left ht]
  · intro t _
    rw [U, max_self, min_self]
    ring

/-- Both endpoints are attained by the same two functions throughout the quadrant. -/
theorem extrema (h₀ : 0 ≤ θ) (h₁ : θ ≤ 1) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    let values := {v | ∃ G, Admissible θ G ∧ G x y = v}
    IsLeast values (L θ x y) ∧ IsGreatest values (U θ x y) := by
  refine ⟨⟨⟨L θ, L_admissible h₀ h₁, rfl⟩, ?_⟩, ⟨⟨U θ, U_admissible h₀ h₁, rfl⟩, ?_⟩⟩
  · rintro _ ⟨G, h, rfl⟩
    exact (bounds h hx hy).1
  · rintro _ ⟨G, h, rfl⟩
    exact (bounds h hx hy).2

theorem Admissible.mix {H : ℝ → ℝ → ℝ} (h : Admissible θ G) (k : Admissible θ H)
    {r : ℝ} (hr : 0 ≤ r) (hr' : r ≤ 1) :
    Admissible θ (fun x y => (1 - r) * G x y + r * H x y) := by
  constructor
  · intro a b y ha hab hy
    have step {u v s t c : ℝ} (hu : u - v ∈ Set.Icc 0 c) (hs : s - t ∈ Set.Icc 0 c) :
        (1 - r) * u + r * s - ((1 - r) * v + r * t) ∈ Set.Icc 0 c := by
      have hr₀ := sub_nonneg.mpr hr'
      constructor
      · linarith only [mul_nonneg hr₀ hu.1, mul_nonneg hr hs.1]
      · linarith only [mul_le_mul_of_nonneg_left hu.2 hr₀, mul_le_mul_of_nonneg_left hs.2 hr]
    obtain ⟨hu, hv⟩ := h.slots ha hab hy
    obtain ⟨hs, ht⟩ := k.slots ha hab hy
    exact ⟨step hu hs, step hv ht⟩
  · intro t ht
    simp only [(h.axes ht).1, (k.axes ht).1, (h.axes ht).2, (k.axes ht).2, and_self]
    ring
  · intro t ht
    simp only [h.diagonal ht, k.diagonal ht]
    ring

theorem gap (h₁ : θ ≤ 1) : L θ 2 1 = 2 ∧ U θ 2 1 = 2 + θ / 2 := by
  have h : (1 : ℝ) ≤ 2 := by norm_num
  rw [L, U, max_eq_left h, min_eq_right h, max_eq_left (by linarith :
    2 * 1 - (1 - θ) * 2 ^ 2 / 2 ≤ 2 ^ 2 / 2)]
  constructor <;> ring

/-- Evaluate the extra-cut formula directly, without importing its update theory. -/
theorem intermediate :
    let E (x y : ℝ) := max x y ^ 2 / 2 + max (2 * min x y - max x y) 0 ^ 2 / 4
    Diagonal (1 / 2) E ∧ L (1 / 2) (3 / 2) 1 < E (3 / 2) 1 ∧
      E (3 / 2) 1 < U (1 / 2) (3 / 2) 1 := by
  constructor
  · intro t ht
    simp only [max_self, min_self, show 2 * t - t = t by ring, max_eq_left ht]
    ring
  · norm_num [L, U, max_def, min_def]

#print axioms quadratic_increment
#print axioms axis_bound
#print axioms bounds
#print axioms L_admissible
#print axioms U_admissible
#print axioms extrema
#print axioms Admissible.mix
#print axioms gap
#print axioms intermediate

end

end NumSpec.Envelope
