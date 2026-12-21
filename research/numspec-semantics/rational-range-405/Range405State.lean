namespace NumSpec.Edge

set_option exponentiation.threshold 323 in
theorem compactDyadic_405_state {p : ℕ} (hp : 405 ≤ p)
    {u : Triple ℚ} {r R T y : ℚ} {k e z X Y : ℤ}
    (kl : 3 ≤ k) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (hT : T = R+89/(20*(k : ℚ)))
    (cu : CompactDyadicStates u) (hu : u = range423State e X z Y)
    (speed : |u.1| ≤ u.2.1 ∧ |u.2.2| ≤ u.2.1)
    (place : (e = -1 ∧ u.2.2 = y) ∨ (e = 1 ∧ u.1 = y))
    (low : T-6010 < u.2.1) (high : u.2.1 ≤ T) (yu : y < -T+9010)
    (hz : 2^82 ∣ z) (hy : 2^82 ∣ Y) :
    let s := u.2.1
    let x := (X : ℚ)/2^106
    let S := s^2+x^2
    let A := (RN p S+2*(e : ℚ)*s*(s-x))/4
    let D := (e : ℚ)*RN p A-((e : ℚ)*(s^2+y^2)-2*s*(s-y))/4
    let C := r*RN p D
    let O := s-RN p C
    s = (z : ℚ)/2^106 ∧ y = (Y : ℚ)/2^106 ∧
    5*(k : ℚ)*R = 16*2^106 ∧ 0 < r ∧ r*R = 2/5 ∧
    |s-R| ≤ 6010 ∧ (0 ≤ s+y ∧ s+y ≤ 9010) ∧
    2^323 * H Paper.localFlux r u = (range424Exact k e z X Y : ℚ) ∧
    HRounded p Paper.localFlux r u = RN p O := by
  let x := (X : ℚ)/2^106
  have hs : u.2.1 = (z : ℚ)/2^106 := by
    rw [hu, range423State]
    split <;> rfl
  have layout : y = (Y : ℚ)/2^106 ∧
      ((e = -1 ∧ u.1 = x ∧ u.2.2 = y) ∨ (e = 1 ∧ u.1 = y ∧ u.2.2 = x)) := by
    rcases place with ⟨he, h⟩ | ⟨he, h⟩
    · rw [range423State, if_pos he] at hu
      exact ⟨h.symm.trans (by rw [hu]), .inl ⟨he, by rw [hu], h⟩⟩
    · rw [range423State, if_neg (by omega)] at hu
      exact ⟨h.symm.trans (by rw [hu]), .inr ⟨he, h, by rw [hu]⟩⟩
  obtain ⟨hy', side⟩ := layout
  have fields : (e = -1 ∧ u = (x,u.2.1,y)) ∨ (e = 1 ∧ u = (y,u.2.1,x)) := by
    rcases side with ⟨he, hl, hd⟩ | ⟨he, hl, hd⟩
    · exact .inl ⟨he, by rw [← hl, ← hd]⟩
    · exact .inr ⟨he, by rw [← hl, ← hd]⟩
  have bounds : |x| ≤ u.2.1 ∧ |y| ≤ u.2.1 := by
    rcases side with ⟨_, hl, hd⟩ | ⟨_, hl, hd⟩ <;> rw [hl, hd] at speed
    · exact speed
    · exact speed.symm
  have hk : 3 ≤ (k : ℚ) := by exact_mod_cast kl
  have pos : 0 < (k : ℚ) := by linarith only [hk]
  have delta : 0 < 89/(20*(k : ℚ)) := by positivity
  have cap : 89/(20*(k : ℚ)) ≤ 2 := by
    apply (div_le_iff₀ (by positivity)).2
    linarith only [hk]
  dsimp only
  refine ⟨hs, hy', ?_, ?_, ?_, ?_, ⟨?_, ?_⟩, ?_, ?_⟩
  · rw [hR]
    field_simp
  · rw [hr]
    positivity
  · rw [hr, hR]
    field_simp
    ring
  · exact abs_le.mpr ⟨by linarith only [low, hT, delta], by linarith only [high, hT, cap]⟩
  · linarith only [(abs_le.mp bounds.2).1]
  · linarith only [high, yu]
  · rw [hy'] at side
    exact r57GapFace (B := 2^106) rfl hr hs speed side
  · exact compactDyadic_405_faces hp cu fields bounds.1 bounds.2 ⟨z, hs, hz⟩ ⟨Y, hy', hy⟩

end NumSpec.Edge
