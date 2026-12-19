/-! Exact equality on finitely many whole-grid Burgers trajectories at ratio one. -/

namespace NumSpec.Primitive.Trajectories

open NumSpec.Primitive.Finite Filter Topology

noncomputable section

/-- Keep the perturbation away from the small slopes in summable tails. -/
def a : ℝ := 1 / 4

def profile (b s : ℝ) : ℝ := max (h0 s) (min (s - a ^ 2 / 2) (h0 b))

theorem profile_controlled (b : ℝ) : Controlled (profile b) := by
  intro x y hx hxy hy
  obtain ⟨hm, hl⟩ := h0_controlled hx hxy hy
  unfold profile
  refine ⟨max_le_max hm (min_le_min (sub_le_sub_right hxy _) le_rfl),
    sub_le_iff_le_add.mpr (max_le ?_ ?_)⟩
  · exact (sub_le_iff_le_add.mp hl).trans (add_le_add le_rfl (le_max_left _ _))
  · refine le_trans ?_ (add_le_add le_rfl (le_max_right _ _))
    rw [← min_add_add_left]
    exact min_le_min (by linarith) (le_add_of_nonneg_left (sub_nonneg.mpr hxy))

theorem profile_left (b : ℝ) {s : ℝ} (hs : 0 ≤ s) (ha : s ≤ a) :
    profile b s = h0 s := by
  refine max_eq_left ((min_le_left _ _).trans ?_)
  unfold h0
  linarith only [pow_le_pow_left₀ hs ha 2]

theorem profile_zero (b : ℝ) : profile b 0 = 0 :=
  (profile_left b le_rfl (by norm_num [a])).trans h0_zero

theorem uniform_bound {b : ℝ} (hb : a < b) (h1 : b < 1 / 2) (p q : ℝ) :
    |flux (profile b) p q - F0 p q| ≤ b - a := by
  unfold F0 flux G
  rw [add_sub_add_left_eq_sub]
  change |profile b (z p q) - h0 (z p q)| ≤ b - a
  obtain ⟨hz, hz1⟩ := z_bounds p q
  rcases le_total (z p q) a with h | h
  · rw [profile_left b hz h, sub_self, abs_zero]
    exact sub_nonneg.mpr hb.le
  have ha : 0 ≤ a := by norm_num [a]
  have hlow := (h0_controlled ha h hz1).1
  have hhigh := (h0_controlled ha hb.le (by linarith : b ≤ 1)).2
  unfold profile
  rw [abs_of_nonneg (sub_nonneg.mpr (le_max_left _ _)), sub_le_iff_le_add]
  refine max_le (le_add_of_nonneg_left (sub_nonneg.mpr hb.le)) ((min_le_right _ _).trans ?_)
  linarith only [hlow, hhigh]

/-- Any fixed collection of finitely many flux queries is eventually unchanged as b ↓ a. -/
theorem eventually_samples {S : Set (ℝ × ℝ)} (hs : S.Finite) :
    ∀ᶠ b in 𝓝[>] a, ∀ s ∈ S, flux (profile b) s.1 s.2 = F0 s.1 s.2 := by
  refine hs.eventually_all.mpr ?_
  rintro ⟨p, q⟩ _
  change ∀ᶠ b in 𝓝[>] a, flux (profile b) p q = F0 p q
  obtain ⟨hz, hz1⟩ := z_bounds p q
  suffices ∀ᶠ b in 𝓝[>] a, profile b (z p q) = h0 (z p q) from
    this.mono fun b h => congrArg (fun s => max (max p 0) (max (-q) 0) ^ 2 / 2 + s) h
  rcases le_or_gt (z p q) a with h | h
  · exact Eventually.of_forall fun b => profile_left b hz h
  have hlo : ∀ᶠ b in 𝓝[>] a, a < b := eventually_mem_nhdsWithin
  refine (hlo.and ((eventually_lt_nhds h).filter_mono nhdsWithin_le_nhds)).mono ?_
  rintro b ⟨hb, hbz⟩
  have hb0 : 0 ≤ b := (show 0 ≤ a by norm_num [a]).trans hb.le
  exact max_eq_left ((min_le_right _ _).trans (h0_controlled hb0 hbz.le hz1).1)

variable {P : ℤ → ℝ}

/-- Outside finitely many sites the slopes lie in the smaller box. -/
def SmallTail (P : ℤ → ℝ) : Prop := ∀ᶠ j in cofinite, |D P j| ≤ a

theorem smallTail_of_summable (hs : Summable (D P)) : SmallTail P := by
  have h := Metric.tendsto_nhds.mp hs.tendsto_cofinite_zero a (by norm_num [a])
  simp only [Real.dist_eq, sub_zero] at h
  exact h.mono fun _ hj => hj.le

/-- Compare with the two constant triples whenever all three inputs are small. -/
theorem SmallTail.step (ht : SmallTail P) (hp : Admissible 1 P) : SmallTail (T F0 1 P) := by
  have hl := (sub_left_injective (b := (1 : ℤ))).tendsto_cofinite.eventually ht
  have hr := (add_left_injective (1 : ℤ)).tendsto_cofinite.eventually ht
  refine (hl.and (ht.and hr)).mono ?_
  rintro j ⟨hm, h, hp'⟩
  let row := (D P (j - 1), D P j, D P (j + 1))
  have hb : inBox 1 1 row := ⟨hp _, hp _, hp _⟩
  have hlo : 1 * |-a| ≤ 1 := by norm_num [a]
  have hhi : 1 * |a| ≤ 1 := by norm_num [a]
  have fixed (x : ℝ) : update F0 1 (x, x, x) = x := by simp [update]
  rw [D_T, abs_le]
  constructor
  · exact (fixed (-a)).symm.le.trans (F0_monoAt _ row ⟨hlo, hlo, hlo⟩ hb
      ⟨(abs_le.mp hm).1, (abs_le.mp h).1, (abs_le.mp hp').1⟩)
  · exact (F0_monoAt row (a, a, a) hb ⟨hhi, hhi, hhi⟩
      ⟨(abs_le.mp hm).2, (abs_le.mp h).2, (abs_le.mp hp').2⟩).trans (fixed a).le

theorem finite_range_step (hr : (Set.range (D P)).Finite) :
    (Set.range (D (T F0 1 P))).Finite := by
  refine ((hr.prod (hr.prod hr)).image (update F0 1)).subset ?_
  rintro _ ⟨j, rfl⟩
  exact ⟨(D P (j - 1), D P j, D P (j + 1)),
    ⟨Set.mem_range_self _, Set.mem_range_self _, Set.mem_range_self _⟩, (D_T _ _ _ _).symm⟩

/-- Only pairs whose first slope escapes the small box need a separate query. -/
theorem eventually_step (ht : SmallTail P ∨ (Set.range (D P)).Finite) :
    ∀ᶠ b in 𝓝[>] a, T (flux (profile b)) 1 P = T F0 1 P := by
  let pair (j : ℤ) := (D P j, D P (j + 1))
  let S := pair '' {j | ¬ |D P j| ≤ a}
  have hs : S.Finite := by
    rcases ht with ht | hr
    · exact (eventually_cofinite.mp ht).image pair
    · refine (hr.prod hr).subset ?_
      rintro _ ⟨j, _, rfl⟩
      exact ⟨Set.mem_range_self j, Set.mem_range_self (j + 1)⟩
  refine (eventually_samples hs).mono ?_
  intro b hb
  funext j
  suffices flux (profile b) (D P j) (D P (j + 1)) = F0 (D P j) (D P (j + 1)) by
    rw [T, T, this]
  by_cases hj : |D P j| ≤ a
  · have hz : z (D P j) (D P (j + 1)) ≤ a :=
      (min_le_left _ _).trans ((min_le_left _ _).trans
        (max_le ((le_abs_self _).trans hj) ((abs_nonneg _).trans hj)))
    unfold F0 flux G
    exact congrArg (_ + ·) (profile_left b (z_bounds _ _).1 hz)
  · exact hb (pair j) ⟨j, hj, rfl⟩

/-- At each step the common input to the two updates is the reference row. -/
theorem eventually_iterate (hp : Admissible 1 P)
    (ht : SmallTail P ∨ (Set.range (D P)).Finite) (n : ℕ) :
    ∀ᶠ b in 𝓝[>] a, (T (flux (profile b)) 1)^[n] P = (T F0 1)^[n] P := by
  induction n generalizing P with
  | zero => exact Eventually.of_forall fun _ => rfl
  | succ n ih =>
    have hp' := admissible_step zero_lt_one F0_consistent F0_monoAt hp
    have ht' := ht.imp (fun h => h.step hp) finite_range_step
    refine ((eventually_step ht).and (ih hp' ht')).mono ?_
    rintro b ⟨hstep, hn⟩
    rw [Function.iterate_succ_apply, Function.iterate_succ_apply, hstep, hn]

/-- The affine part is active at the midpoint of the perturbation interval. -/
theorem peak_loss {b : ℝ} (hb : a < b) (h1 : b < 1 / 2) :
    ∃ t : ℝ, a < t ∧ t < 1 / 2 ∧
      T (flux (profile b)) 1 (Peak.peak t) 0 = -(t ^ 2 - a ^ 2) / 2 ∧
      T (flux (profile b)) 1 (Peak.peak t) 0 < 0 := by
  let t := (a + b) / 2
  have hat : a < t := by unfold t; linarith
  have htb : t < b := by unfold t; linarith
  have ha : 0 ≤ a := by norm_num [a]
  have ht := ha.trans_lt hat
  have ht1 : t ≤ 1 := by linarith
  have hsq := (sq_lt_sq₀ ha ht.le).mpr hat
  have hcap : t - a ^ 2 / 2 ≤ h0 b := by
    have hs : a + b ≤ 1 := by unfold a; linarith
    unfold t h0
    linarith only [mul_nonneg (sub_nonneg.mpr hb.le) (sub_nonneg.mpr hs)]
  have hline : h0 t ≤ t - a ^ 2 / 2 := by unfold h0; linarith only [hsq]
  have hflux : flux (profile b) t (-t) = t ^ 2 / 2 + (t - a ^ 2 / 2) := by
    simp only [flux, G, neg_neg, max_eq_left ht.le, max_self, min_self, min_eq_left ht1,
      profile, min_eq_left hcap, max_eq_right hline]
  have he : T (flux (profile b)) 1 (Peak.peak t) 0 = -(t ^ 2 - a ^ 2) / 2 := by
    simp [T, D, Peak.peak, hflux]
    ring
  exact ⟨t, hat, htb.trans h1, he, he.trans_lt (by linarith only [hsq])⟩

/-- One globally close flux matches all selected trajectories and extra samples.
The counterexample peak has height strictly between one quarter and one half. -/
theorem finite_trajectories {initial : Set (ℤ → ℝ)} (hi : initial.Finite)
    (hdata : ∀ P ∈ initial, Admissible 1 P ∧
      (Summable (D P) ∨ (Set.range (D P)).Finite))
    (N : ℕ) {samples : Set (ℝ × ℝ)} (hs : samples.Finite) {ε : ℝ} (hε : 0 < ε) :
    ∃ F : ℝ → ℝ → ℝ,
      (∀ P ∈ initial, ∀ n ≤ N, (T F 1)^[n] P = (T F0 1)^[n] P) ∧
      (∀ s ∈ samples, F s.1 s.2 = F0 s.1 s.2) ∧
      (∃ η < ε, ∀ p q, |F p q - F0 p q| ≤ η) ∧
      Consistent F ∧ MonoAt F 1 ∧ (∀ p q, p ≤ 0 → 0 ≤ q → F p q = 0) ∧
      ¬ Cost F 1 ∧
      ∃ t : ℝ, 1 / 4 < t ∧ t < 1 / 2 ∧ Peak.peak t ∉ initial ∧
        Admissible 1 (Peak.peak t) ∧
        (∀ j, |D (Peak.peak t) j| < 1) ∧ (∀ j, 0 ≤ Peak.peak t j) ∧
        T F 1 (Peak.peak t) 0 = -(t ^ 2 - (1 / 4) ^ 2) / 2 ∧ T F 1 (Peak.peak t) 0 < 0 := by
  have rows : ∀ᶠ b in 𝓝[>] a, ∀ P ∈ initial, ∀ n ∈ Set.Iic (max N 1),
      (T (flux (profile b)) 1)^[n] P = (T F0 1)^[n] P := by
    refine hi.eventually_all.mpr fun P hP =>
      (Set.finite_Iic (max N 1)).eventually_all.mpr fun n _ => ?_
    obtain ⟨hp, ht⟩ := hdata P hP
    exact eventually_iterate hp (ht.imp_left smallTail_of_summable) n
  have lo : ∀ᶠ b in 𝓝[>] a, a < b := eventually_mem_nhdsWithin
  have hi' : ∀ᶠ b in 𝓝[>] a, b < 1 / 2 :=
    (eventually_lt_nhds (by norm_num [a] : a < 1 / 2)).filter_mono nhdsWithin_le_nhds
  have tol : ∀ᶠ b in 𝓝[>] a, b < a + ε :=
    (eventually_lt_nhds (lt_add_of_pos_right a hε)).filter_mono nhdsWithin_le_nhds
  obtain ⟨b, hb, h1, he, hrows, hsample⟩ :=
    (lo.and (hi'.and (tol.and (rows.and (eventually_samples hs))))).exists
  obtain ⟨t, hat, ht1, hcenter, hneg⟩ := peak_loss hb h1
  have ht : 0 < t := (show 0 < a by norm_num [a]).trans hat
  have hstrict (j : ℤ) : |D (Peak.peak t) j| < 1 :=
    (Peak.peak_slopes ht j).trans_lt (by linarith only [ht1])
  have hp : Admissible 1 (Peak.peak t) := fun j => by rw [one_mul]; exact (hstrict j).le
  refine ⟨flux (profile b), fun P hP n hn => hrows P hP n (hn.trans (le_max_left _ _)),
    hsample, ⟨b - a, by linarith only [he], uniform_bound hb h1⟩,
    consistent (profile_zero b), monoAt (profile_controlled b), fun _ _ => vanishes (profile_zero b),
    ?_, t, hat, ht1, ?_, hp, hstrict, Peak.peak_lower ht, hcenter, hneg⟩
  · exact fun hk => hneg.not_ge ((lower_step hk hp 0).mpr (Peak.peak_lower ht) 0)
  · intro hmem
    have heq : T (flux (profile b)) 1 (Peak.peak t) = T F0 1 (Peak.peak t) :=
      hrows _ hmem 1 (Set.mem_Iic.mpr (le_max_right N 1))
    rw [heq] at hneg
    exact hneg.not_ge ((lower_step F0_cost hp 0).mpr (Peak.peak_lower ht) 0)

end

end NumSpec.Primitive.Trajectories
