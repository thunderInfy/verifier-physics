namespace NumSpec

open Filter
open scoped Topology

private theorem tendsto_eval (f : Flux) {p q : ℕ → ℝ} {x y : ℝ}
    (hp : Tendsto p atTop (𝓝 x)) (hq : Tendsto q atTop (𝓝 y)) :
    Tendsto (fun n => eval (p n) (q n) f) atTop (𝓝 (eval x y f)) := by
  induction f <;> simp only [eval]
  case lit => exact tendsto_const_nhds
  case L => exact hp
  case R => exact hq
  case add ih₁ ih₂ => exact ih₁.add ih₂
  case sub ih₁ ih₂ => exact ih₁.sub ih₂
  case mul ih₁ ih₂ => exact ih₁.mul ih₂
  case square ih => exact ih.pow 2
  case scale ih => exact tendsto_const_nhds.mul ih
  case abs ih => exact (continuous_id.abs.tendsto _).comp ih
  case max ih₁ ih₂ => exact ih₁.max ih₂

private theorem tendsto_H (f : Flux) {r : ℕ → ℝ} {lam : ℝ} {a : ℕ → Triple ℝ} {u : Triple ℝ}
    (hr : Tendsto r atTop (𝓝 lam)) (ha : Tendsto a atTop (𝓝 u)) :
    Tendsto (fun n => H f (r n) (a n)) atTop (𝓝 (H f lam u)) := by
  have hb := ha.snd_nhds.fst_nhds
  exact hb.sub (hr.mul ((tendsto_eval f hb ha.snd_nhds.snd_nhds).sub
    (tendsto_eval f ha.fst_nhds hb)))

/-- Approach each state from the side of zero so closed box constraints persist. -/
private theorem exists_inward_seq (x : ℝ) :
    ∃ q : ℕ → ℚ, Tendsto (fun n => (q n : ℝ)) atTop (𝓝 x) ∧ ∀ n, |(q n : ℝ)| ≤ |x| := by
  rcases lt_trichotomy x 0 with hx | rfl | hx
  · obtain ⟨q, _, hq, ht⟩ := Rat.denseRange_cast.exists_seq_strictAnti_tendsto_of_lt
      Rat.cast_strictMono.monotone hx
    refine ⟨q, ht, fun n => ?_⟩
    rw [abs_of_neg (hq n).2, abs_of_neg hx]
    exact neg_le_neg (hq n).1.le
  · exact ⟨fun _ => 0, by simp, by simp⟩
  · obtain ⟨q, _, hq, ht⟩ := Rat.denseRange_cast.exists_seq_strictMono_tendsto_of_lt
      Rat.cast_strictMono.monotone hx
    refine ⟨q, ht, fun n => ?_⟩
    rw [abs_of_pos (hq n).1, abs_of_pos hx]
    exact (hq n).2.le

/-- A strict drop at a positive rational ratio has a rational witness at that ratio. -/
theorem fixed_ratio_witness (s : Claim) (lam : ℚ) (hl : 0 < lam)
    (u v : Triple ℝ) (hu : inBox (lam : ℝ) (s.bound : ℝ) u)
    (hv : inBox (lam : ℝ) (s.bound : ℝ) v) (ho : ordered u v)
    (hd : H s.flux (lam : ℝ) v < H s.flux (lam : ℝ) u) :
    ∃ a b : Triple ℚ, check s ⟨lam,a,b⟩ = true := by
  have hpos : 0 < (lam : ℝ) := by exact_mod_cast hl
  -- Use the same sequence for equal coordinates, including ties across the two triples.
  choose q ht habs using exists_inward_seq
  let approx (w : Triple ℝ) (n : ℕ) : Triple ℚ := (q w.1 n, q w.2.1 n, q w.2.2 n)
  have hlim (w : Triple ℝ) :
      Tendsto (fun n => H s.flux (lam : ℝ) (toReal (approx w n))) atTop
        (𝓝 (H s.flux (lam : ℝ) w)) :=
    tendsto_H s.flux tendsto_const_nhds
      ((ht w.1).prodMk_nhds ((ht w.2.1).prodMk_nhds (ht w.2.2)))
  have hbox (w : Triple ℝ) (hw : inBox (lam : ℝ) (s.bound : ℝ) w) (n : ℕ) :
      inBox (lam : ℝ) (s.bound : ℝ) (toReal (approx w n)) := by
    have step (x : ℝ) := mul_le_mul_of_nonneg_left (habs x n) hpos.le
    exact ⟨(step _).trans hw.1, (step _).trans hw.2.1, (step _).trans hw.2.2⟩
  have hle {x y : ℝ} (h : x ≤ y) : ∀ᶠ n in atTop, (q x n : ℝ) ≤ (q y n : ℝ) := by
    rcases h.eq_or_lt with rfl | hlt
    · exact Eventually.of_forall fun _ => le_rfl
    · exact ((ht x).eventually_lt (ht y) hlt).mono fun _ hxy => hxy.le
  have horder : ∀ᶠ n in atTop, ordered (toReal (approx u n)) (toReal (approx v n)) :=
    (hle ho.1).and ((hle ho.2.1).and (hle ho.2.2))
  obtain ⟨n, ord, drop⟩ := (horder.and ((hlim v).eventually_lt (hlim u) hd)).exists
  exact ⟨approx u n, approx v n, (check_iff s _).mpr
    ⟨hpos, hbox u hu n, hbox v hv n, ord, drop⟩⟩

/-- Every false claim admits a finite rational refutation by the existing checker. -/
theorem check_complete (s : Claim) : (¬ s.holds) ↔ ∃ w : Witness, check s w = true := by
  constructor
  · intro h
    unfold Claim.holds MonotoneUnderCFL at h
    push Not at h
    obtain ⟨lam, hl, u, v, hu, hv, ho, hd⟩ := h
    -- Smaller positive ratios only enlarge the box.
    obtain ⟨r, _, hr, ht⟩ := Rat.denseRange_cast.exists_seq_strictMono_tendsto_of_lt
      Rat.cast_strictMono.monotone hl
    have hlim (w : Triple ℝ) :=
      tendsto_H s.flux ht (tendsto_const_nhds (x := w))
    obtain ⟨n, drop⟩ := ((hlim v).eventually_lt (hlim u) hd).exists
    have hbox (w : Triple ℝ) (hw : inBox lam (s.bound : ℝ) w) :
        inBox (r n : ℝ) (s.bound : ℝ) w := by
      have step (x : ℝ) := mul_le_mul_of_nonneg_right (hr n).2.le (abs_nonneg x)
      exact ⟨(step _).trans hw.1, (step _).trans hw.2.1, (step _).trans hw.2.2⟩
    obtain ⟨a, b, accepted⟩ := fixed_ratio_witness s (r n) (by exact_mod_cast (hr n).1)
      u v (hbox u hu) (hbox v hv) ho drop
    exact ⟨⟨r n, a, b⟩, accepted⟩
  · rintro ⟨w, hw⟩
    exact sound s w hw

end NumSpec
