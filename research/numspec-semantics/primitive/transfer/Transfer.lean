/-! From one Burgers flux at all ratios to primitive bounds at each fixed ratio. -/

namespace NumSpec.Primitive.Transfer

variable {F : ℝ → ℝ → ℝ} {lam r : ℝ} {P : ℤ → ℝ}

theorem consistent (hf : Rigidity.Consistent F) : Consistent F := hf

theorem monoAt (h : Rigidity.UnderCFL F 1) (hl : 0 < lam) : MonoAt F lam := h lam hl

/-- Comparing with the two local constant rows preserves pointwise strictness.
There is no uniform gap from the box boundary in the hypotheses. -/
theorem strict_step (hl : 0 < lam) (hm : MonoAt F lam)
    (hs : ∀ i, lam * |D P i| < 1) (j : ℤ) :
    lam * |D (T F lam P) j| < 1 := by
  let a := D P (j - 1)
  let b := D P j
  let d := D P (j + 1)
  let l := min (min a b) d
  let u := max (max a b) d
  let R := 1 / lam
  have inside (i : ℤ) := abs_lt.mp ((lt_div_iff₀' hl).mpr (hs i))
  have lo : -R < l := lt_min (lt_min (inside _).1 (inside _).1) (inside _).1
  have hi : u < R := max_lt (max_lt (inside _).2 (inside _).2) (inside _).2
  have left : ordered (l, l, l) (a, b, d) :=
    ⟨(min_le_left _ _).trans (min_le_left _ _), (min_le_left _ _).trans (min_le_right _ _),
      min_le_right _ _⟩
  have right : ordered (a, b, d) (u, u, u) :=
    ⟨(le_max_left _ _).trans (le_max_left _ _), (le_max_right _ _).trans (le_max_left _ _),
      le_max_right _ _⟩
  have lu : l ≤ u := left.1.trans right.1
  have box {x : ℝ} (hx : l ≤ x) (hx' : x ≤ u) : inBox lam 1 (x, x, x) := by
    have bound := (le_div_iff₀' hl).mp (abs_le.mpr ⟨lo.le.trans hx, hx'.trans hi.le⟩)
    exact ⟨bound, bound, bound⟩
  have row : inBox lam 1 (a, b, d) := ⟨(hs _).le, (hs _).le, (hs _).le⟩
  have low := hm _ _ (box le_rfl lu) row left
  have high := hm _ _ row (box lu le_rfl) right
  have const (x : ℝ) : update F lam (x, x, x) = x := by simp [update]
  rw [const] at low high
  rw [D_T, ← lt_div_iff₀' hl, abs_lt]
  exact ⟨lo.trans_le low, high.trans_lt hi⟩

theorem strict_iterate (hl : 0 < lam) (hm : MonoAt F lam)
    (hs : ∀ j, lam * |D P j| < 1) (n : ℕ) :
    ∀ j, lam * |D ((T F lam)^[n] P) j| < 1 := by
  induction n with
  | zero => exact hs
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    exact strict_step hl hm ih

section FixedFlux

variable (hf : Rigidity.Consistent F) (h : Rigidity.UnderCFL F 1) (hl : 0 < lam)
include hf h hl

private theorem box_bounds {p q : ℝ} (hp : lam * |p| ≤ 1) (hq : lam * |q| ≤ 1) :
    let M := max (max p 0) (max (-q) 0)
    0 ≤ F p q ∧ F p q ≤ M ^ 2 ∧ lam * M ≤ 1 ∧ lam * M ^ 2 ≤ M := by
  let X := max p 0
  let Y := max (-q) 0
  let M := max X Y
  have hx : 0 ≤ X := le_max_right _ _
  have hy : 0 ≤ Y := le_max_right _ _
  have hm : 0 ≤ M := hx.trans (le_max_left _ _)
  have hb : M ≤ 1 / lam := max_le
    ((max_le (le_abs_self p) (abs_nonneg p)).trans ((le_div_iff₀' hl).mpr hp))
    ((max_le (neg_le_abs q) (abs_nonneg q)).trans ((le_div_iff₀' hl).mpr hq))
  have hc := (le_div_iff₀' hl).mp hb
  obtain ⟨lo, hi⟩ := Shock.bounds hf h p q
  refine ⟨(div_nonneg (sq_nonneg M) zero_le_two).trans lo, hi.trans ?_, hc, ?_⟩
  · have x := (sq_le_sq₀ hx hm).mpr (le_max_left X Y)
    have y := (sq_le_sq₀ hy hm).mpr (le_max_right X Y)
    change (X ^ 2 + Y ^ 2) / 2 ≤ M ^ 2
    linarith only [x, y]
  · rw [sq, ← mul_assoc]
    exact (mul_le_mul_of_nonneg_right hc hm).trans_eq (one_mul _)

theorem cost : Cost F lam := by
  intro p q hp hq
  obtain ⟨lo, hi, _, cap⟩ := box_bounds hf h hl hp hq
  rw [max_assoc p 0, max_eq_right (le_max_right (-q) 0), ← max_assoc] at hi cap
  exact ⟨mul_nonneg hl.le lo, (mul_le_mul_of_nonneg_left hi hl.le).trans cap⟩

/-- Condition (2.13a) of Ignat, Pozo and Zuazua. -/
theorem flux_zero {u v : ℝ} (hu : -(1 / lam) ≤ u) (hu' : u ≤ 0)
    (hv : 0 ≤ v) (hv' : v ≤ 1 / lam) : F u v = 0 := by
  have bu := (le_div_iff₀' hl).mp (abs_le.mpr ⟨hu, hu'.trans (hv.trans hv')⟩)
  have bv := (le_div_iff₀' hl).mp (abs_le.mpr ⟨(hu.trans hu').trans hv, hv'⟩)
  obtain ⟨lo, hi⟩ := cost hf h hl u v bu bv
  rw [max_eq_right (max_le hu' (neg_nonpos.mpr hv))] at hi
  exact (mul_eq_zero.mp (le_antisymm hi lo)).resolve_left hl.ne'

/-- Condition (2.13b) on the shock diagonal, including the CFL endpoint. -/
theorem shock_nonneg {ξ : ℝ} (hx : 0 ≤ ξ) (hx' : ξ ≤ 1 / lam) :
    0 ≤ ξ - lam * F ξ (-ξ) := by
  have b : lam * |ξ| ≤ 1 := by rw [abs_of_nonneg hx]; exact (le_div_iff₀' hl).mp hx'
  have hi := (cost hf h hl ξ (-ξ) b (by rwa [abs_neg])).2
  rwa [neg_neg, max_self, max_eq_left hx, ← sub_nonneg] at hi

/-- A positive decrement attaining a common bound for both inward slopes
forces both slopes to saturate the CFL box. -/
private theorem saturation {p q d : ℝ} (bp : lam * |p| ≤ 1) (bq : lam * |q| ≤ 1)
    (hd : 0 < d) (hp : p ≤ d) (hq : -q ≤ d) (he : d = lam * F p q) :
    let R := 1 / lam
    d = R ∧ p = R ∧ q = -R ∧ F R (-R) = R ^ 2 := by
  let X := max p 0
  let Y := max (-q) 0
  let M := max X Y
  obtain ⟨_, hi, box, cap⟩ := box_bounds hf h hl bp bq
  have hm : M = d := le_antisymm (max_le (max_le hp hd.le) (max_le hq hd.le))
    (he.le.trans ((mul_le_mul_of_nonneg_left hi hl.le).trans cap))
  have pos : 0 < M := hm.symm ▸ hd
  have full : F p q = M ^ 2 :=
    le_antisymm hi (le_of_mul_le_mul_left (cap.trans_eq (hm.trans he)) hl)
  have hR : M = 1 / lam := by
    have eq : lam * M ^ 2 = M := by rw [← full, ← he, hm]
    rw [sq, ← mul_assoc] at eq
    exact le_antisymm ((le_div_iff₀' hl).mpr box) ((div_le_iff₀' hl).mpr
      (le_of_mul_le_mul_right (by rw [one_mul, eq]) pos))
  have avg : M ^ 2 ≤ (X ^ 2 + Y ^ 2) / 2 := full.ge.trans (Shock.bounds hf h p q).2
  have unclip {a b : ℝ} (ha : max a 0 ≤ M) (hb : max b 0 ≤ M)
      (hab : M ^ 2 ≤ (max a 0 ^ 2 + max b 0 ^ 2) / 2) : a = M := by
    have sb := (sq_le_sq₀ (le_max_right b 0) pos.le).mpr hb
    have ha' := (sq_le_sq₀ pos.le (le_max_right a 0)).mp
      (show M ^ 2 ≤ max a 0 ^ 2 by linarith only [hab, sb])
    exact le_antisymm ((le_max_left _ _).trans ha) ((le_max_iff.mp ha').resolve_right pos.not_ge)
  have px : p = M := unclip (le_max_left X Y) (le_max_right X Y) avg
  have qy : -q = M := unclip (le_max_right X Y) (le_max_left X Y) (by rwa [add_comm])
  have pR := px.trans hR
  have qR := neg_eq_iff_eq_neg.mp (qy.trans hR)
  refine ⟨hm.symm.trans hR, pR, qR, ?_⟩
  rw [pR, qR, hR] at full
  exact full

variable (hp : Admissible lam P)
include hp

theorem lower_iterate (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j :=
  Primitive.lower_iterate hl (consistent hf) (monoAt h hl) (cost hf h hl) hp n r

theorem upper_iterate (n : ℕ) (C r : ℝ) :
    (∀ j : ℤ, C - (T F lam)^[n] P (j - 1) ≤ r) ↔ ∀ j : ℤ, C - P (j - 1) ≤ r :=
  Primitive.upper_iterate hl (consistent hf) (monoAt h hl) (cost hf h hl) hp n C r

theorem minimum_fixed (i : ℤ) (hi : ∀ j, P i ≤ P j) (n : ℕ) :
    (T F lam)^[n] P i = P i :=
  Primitive.minimum_fixed hl (consistent hf) (monoAt h hl) (cost hf h hl) hp i hi n

/-- A site reaches any given lower bound exactly when it was already there
or it is a full-height peak over two contacts and the flux saturates. -/
theorem eq_lower_iff (hr : ∀ i, r ≤ P i) (j : ℤ) :
    T F lam P j = r ↔ P j = r ∨
      (P (j - 1) = r ∧ P (j + 1) = r ∧ P j = r + 1 / lam ∧
        F (1 / lam) (-(1 / lam)) = (1 / lam) ^ 2) := by
  let R := 1 / lam
  constructor
  · intro he
    rcases (hr j).eq_or_lt with hold | hnew
    · exact Or.inl hold.symm
    right
    have left : D P j ≤ P j - r := sub_le_sub_left (hr _) _
    have right : -D P (j + 1) ≤ P j - r := by
      rw [D, add_sub_cancel_right, neg_sub]
      exact sub_le_sub_left (hr _) _
    unfold T at he
    obtain ⟨hd, hp', hq', hf'⟩ := saturation hf h hl (hp j) (hp (j + 1))
      (sub_pos.mpr hnew) left right (by linarith only [he])
    simp only [D, add_sub_cancel_right] at hp' hq'
    refine ⟨?_, ?_, ?_, hf'⟩ <;> linarith only [hd, hp', hq']
  · rintro (hold | ⟨left, right, peak, sat⟩)
    · exact le_antisymm ((step_bounds (cost hf h hl) hp j).2.trans_eq hold)
        ((lower_step (cost hf h hl) hp r).mpr hr j)
    have p : D P j = R := by rw [D, peak, left, add_sub_cancel_left]
    have q : D P (j + 1) = -R := by rw [D, add_sub_cancel_right, peak, right, sub_add_cancel_left]
    rw [T, p, q, sat, sq, ← mul_assoc, show lam * R = 1 from mul_div_cancel₀ _ hl.ne',
      one_mul, peak, add_sub_cancel_right]

/-- Apply the classification at any step using only initial admissibility and bounds. -/
theorem eq_lower_succ_iff (hr : ∀ i, r ≤ P i) (n : ℕ) (j : ℤ) :
    (T F lam)^[n + 1] P j = r ↔ (T F lam)^[n] P j = r ∨
      ((T F lam)^[n] P (j - 1) = r ∧ (T F lam)^[n] P (j + 1) = r ∧
        (T F lam)^[n] P j = r + 1 / lam ∧ F (1 / lam) (-(1 / lam)) = (1 / lam) ^ 2) := by
  rw [Function.iterate_succ_apply']
  exact eq_lower_iff hf h hl (admissible_iterate hl (consistent hf) (monoAt h hl) hp n)
    ((lower_iterate hf h hl hp n r).mpr hr) j

/-- Either obstruction to a saturated peak suffices at every later step. -/
theorem eq_lower_iterate_iff (hr : ∀ i, r ≤ P i)
    (avoid : (∀ i, lam * |D P i| < 1) ∨ F (1 / lam) (-(1 / lam)) < (1 / lam) ^ 2)
    (n : ℕ) (j : ℤ) : (T F lam)^[n] P j = r ↔ P j = r := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [eq_lower_succ_iff hf h hl hp hr, ih]
    refine or_iff_left ?_
    rintro ⟨left, _, peak, sat⟩
    rcases avoid with hs | gap
    · have strict := strict_iterate hl (monoAt h hl) hs n j
      rw [D, peak, left, add_sub_cancel_left, abs_of_pos (div_pos zero_lt_one hl),
        mul_div_cancel₀ _ hl.ne'] at strict
      exact lt_irrefl _ strict
    · exact gap.ne sat

private theorem minimizers
    (avoid : (∀ i, lam * |D P i| < 1) ∨ F (1 / lam) (-(1 / lam)) < (1 / lam) ^ 2)
    (n : ℕ) :
    {i | ∀ j, (T F lam)^[n] P i ≤ (T F lam)^[n] P j} = {i | ∀ j, P i ≤ P j} := by
  apply Set.ext
  intro i
  constructor
  · intro hi
    have low := (lower_iterate hf h hl hp n ((T F lam)^[n] P i)).mp hi
    have eq := (eq_lower_iterate_iff hf h hl hp low avoid n i).mp rfl
    exact fun j => eq.le.trans (low j)
  · intro hi
    exact fun j => (minimum_fixed hf h hl hp i hi n).le.trans
      ((lower_iterate hf h hl hp n (P i)).mpr hi j)

omit hp in
theorem minimizers_of_strict (hs : ∀ i, lam * |D P i| < 1) (n : ℕ) :
    {i | ∀ j, (T F lam)^[n] P i ≤ (T F lam)^[n] P j} = {i | ∀ j, P i ≤ P j} :=
  minimizers hf h hl (P := P) (fun i => (hs i).le) (.inl hs) n

theorem minimizers_of_flux_lt (gap : F (1 / lam) (-(1 / lam)) < (1 / lam) ^ 2) (n : ℕ) :
    {i | ∀ j, (T F lam)^[n] P i ≤ (T F lam)^[n] P j} = {i | ∀ j, P i ≤ P j} :=
  minimizers hf h hl hp (.inr gap) n

end FixedFlux

/-- At the upper endpoint for θ = 1, a single full-height peak disappears. -/
theorem endpoint_peak (hl : 0 < lam) :
    let R := 1 / lam
    let F := Shock.liftFlux (Envelope.U 1)
    let P : ℤ → ℝ := fun j => if j = 0 then R else 0
    Admissible lam P ∧ 0 < P 0 ∧ T F lam P = fun _ => 0 := by
  let R := 1 / lam
  let F := Shock.liftFlux (Envelope.U 1)
  let P : ℤ → ℝ := fun j => if j = 0 then R else 0
  have hR : 0 < R := div_pos zero_lt_one hl
  have endpoint : Shock.WithDiagonal 1 F := (Shock.endpoints zero_le_one le_rfl).2
  have sat : F R (-R) = R ^ 2 := by
    change Shock.quadrant F R R = _
    rw [endpoint.diagonal hR.le]
    ring
  have hp : Admissible lam P := by
    intro j
    have full : lam * R = 1 := mul_div_cancel₀ _ hl.ne'
    unfold D P
    split_ifs <;> simp [abs_of_pos hR, full]
  have low (j : ℤ) : 0 ≤ P j := by
    unfold P
    split
    · exact hR.le
    · exact le_rfl
  refine ⟨hp, by simpa only [P, if_true] using hR, ?_⟩
  funext j
  apply (eq_lower_iff endpoint.consistent endpoint.cfl hl hp low j).mpr
  by_cases hj : j = 0
  · subst j
    exact Or.inr ⟨by norm_num [P], by norm_num [P], by simp [P, R], sat⟩
  · exact Or.inl (if_neg hj)

end NumSpec.Primitive.Transfer
