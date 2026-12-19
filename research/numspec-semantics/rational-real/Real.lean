namespace NumSpec

open Filter

private noncomputable def realBoundMax (lam : ℝ) (u v : Triple ℝ) : ℝ :=
  max (max (lam * |u.1|) (max (lam * |u.2.1|) (lam * |u.2.2|)))
      (max (lam * |v.1|) (max (lam * |v.2.1|) (lam * |v.2.2|)))

private theorem realBoundMax_le {lam c : ℝ} {u v : Triple ℝ} :
    realBoundMax lam u v ≤ c ↔ inBox lam c u ∧ inBox lam c v := by
  simp only [realBoundMax, max_le_iff, inBox]

private theorem realBoundZero {lam c : ℝ} (hl : 0 < lam) (hc : c ≤ 0)
    {u : Triple ℝ} (hu : inBox lam c u) : u = (0, 0, 0) := by
  have zero (x : ℝ) (hx : lam * |x| ≤ c) : x = 0 :=
    abs_nonpos_iff.mp (le_of_mul_le_mul_left (by simpa using hx.trans hc) hl)
  exact Prod.ext (zero _ hu.1) (Prod.ext (zero _ hu.2.1) (zero _ hu.2.2))

/-- Every real failure already occurs at a strictly smaller rational bound. -/
theorem real_failure_iff (f : Flux) (c : ℝ) :
    ¬ MonotoneUnderCFL f c ↔ ∃ q : ℚ, (q : ℝ) < c ∧ ∃ w : Witness, check ⟨f,q⟩ w = true := by
  constructor
  · intro h
    unfold MonotoneUnderCFL at h
    push Not at h
    obtain ⟨lam, hl, u, v, hu, hv, ho, hd⟩ := h
    have hc : 0 < c := by
      by_contra! hle
      rw [realBoundZero hl hle hu, realBoundZero hl hle hv] at hd
      exact lt_irrefl _ hd
    -- Approach the ratio from below until the drop persists.
    obtain ⟨r, _, hr, ht⟩ := Rat.denseRange_cast.exists_seq_strictMono_tendsto_of_lt
      Rat.cast_strictMono.monotone hl
    have hlim (w : Triple ℝ) := tendsto_H f ht (tendsto_const_nhds (x := w))
    obtain ⟨n, drop⟩ := ((hlim v).eventually_lt (hlim u) hd).exists
    have step (x : ℝ) (hx : lam * |x| ≤ c) : (r n : ℝ) * |x| < c := by
      rcases (abs_nonneg x).eq_or_lt with hz | hz
      · simpa [← hz] using hc
      · exact (mul_lt_mul_of_pos_right (hr n).2 hz).trans_le hx
    have hmax : realBoundMax (r n) u v < c := by
      simp only [realBoundMax, max_lt_iff]
      exact ⟨⟨step _ hu.1, step _ hu.2.1, step _ hu.2.2⟩,
             ⟨step _ hv.1, step _ hv.2.1, step _ hv.2.2⟩⟩
    obtain ⟨q, hq, hqc⟩ := exists_rat_btwn hmax
    obtain ⟨bu, bv⟩ := realBoundMax_le.mp hq.le
    refine ⟨q, hqc, (check_complete _).mp ?_⟩
    intro mono
    exact drop.not_ge (mono _ (hr n).1 u v bu bv ho)
  · rintro ⟨q, hq, w, hw⟩ mono
    apply sound ⟨f,q⟩ w hw
    intro lam hl u v hu hv ho
    obtain ⟨bu, bv⟩ := realBoundMax_le.mp ((realBoundMax_le.mpr ⟨hu, hv⟩).trans hq.le)
    exact mono lam hl u v bu bv ho

/-- Smaller rational claims characterize the real bound, including its boundary. -/
theorem real_holds_iff (f : Flux) (c : ℝ) :
    MonotoneUnderCFL f c ↔ ∀ q : ℚ, (q : ℝ) < c → (⟨f,q⟩ : Claim).holds := by
  apply not_iff_not.mp
  simp only [real_failure_iff, not_forall, exists_prop, check_complete]

/-- An increase in the flux difference would reverse the order at a large ratio. -/
private theorem realBoundImbalance {f : Flux} (h : ∀ c : ℝ, MonotoneUnderCFL f c)
    {a b d a' b' d' : ℝ} (ha : a ≤ a') (hb : b ≤ b') (hd : d ≤ d') :
    eval b' d' f - eval a' b' f ≤ eval b d f - eval a b f := by
  by_contra! hlt
  let gap := (eval b' d' f - eval a' b' f) - (eval b d f - eval a b f)
  have hg : 0 < gap := sub_pos.mpr hlt
  let lam := (b' - b + 1) / gap
  have hl : 0 < lam := div_pos (add_pos_of_nonneg_of_pos (sub_nonneg.mpr hb) one_pos) hg
  obtain ⟨hu, hv⟩ := realBoundMax_le.mp (le_refl (realBoundMax lam (a,b,d) (a',b',d')))
  have hmono := h _ lam hl _ _ hu hv ⟨ha, hb, hd⟩
  have heq : lam * gap = b' - b + 1 := div_mul_cancel₀ _ hg.ne'
  unfold gap at heq
  simp only [H] at hmono
  linarith only [hmono, heq]

private theorem realBoundPair {f : Flux} (h : ∀ c : ℝ, MonotoneUnderCFL f c)
    {x y : ℝ} (hxy : x ≤ y) :
    eval x y f = eval x x f ∧ eval y x f = eval y y f ∧ eval x x f = eval y y f := by
  -- Each diagonal lies between the two off-diagonal values.
  have belowX := realBoundImbalance h (le_refl x) (le_refl x) hxy
  have aboveX := realBoundImbalance h hxy (le_refl x) (le_refl x)
  have belowY := realBoundImbalance h hxy (le_refl y) (le_refl y)
  have aboveY := realBoundImbalance h (le_refl y) (le_refl y) hxy
  simp only [sub_self, sub_nonpos, sub_nonneg] at belowX aboveX belowY aboveY
  -- Raising just the center reverses the inequality between the endpoints.
  have center : eval y x f ≤ eval x y f := by
    simpa only [sub_self, sub_nonpos] using realBoundImbalance h (le_refl x) hxy (le_refl x)
  exact ⟨belowX.antisymm (aboveX.trans center), (center.trans belowY).antisymm aboveY,
    (aboveX.trans (center.trans belowY)).antisymm (aboveY.trans (center.trans belowX))⟩

/-- Exactly the semantically constant fluxes work at every real bound. -/
theorem unbounded_iff_constant (f : Flux) :
    (∀ c : ℝ, MonotoneUnderCFL f c) ↔ ∀ p q : ℝ, eval p q f = eval (0 : ℝ) 0 f := by
  constructor
  · intro h p q
    have row (x y : ℝ) : eval x y f = eval x x f := by
      rcases le_total x y with hxy | hyx
      · exact (realBoundPair h hxy).1
      · exact (realBoundPair h hyx).2.1
    have diag : eval p p f = eval (0 : ℝ) 0 f := by
      rcases le_total p 0 with hp | hp
      · exact (realBoundPair h hp).2.2
      · exact (realBoundPair h hp).2.2.symm
    exact (row p q).trans diag
  · intro h c lam _ u v _ _ ho
    simp only [H, h, sub_self, mul_zero, sub_zero]
    exact ho.2.1

end NumSpec
