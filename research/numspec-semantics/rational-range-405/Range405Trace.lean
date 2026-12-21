namespace NumSpec.Edge

/-- The final round is exact, and the signed update error depends only on the near neighbor. -/
theorem compactDyadic_405_trace {k e a f d w o z X Y : ℤ}
    (side : e = -1 ∨ e = 1) (hz : 2^82 ∣ z) (hy : 2^82 ∣ Y)
    (ha : 0 < a ∧ a ∣ 2^24) (hf : 0 < f ∧ f ∣ 2^24)
    (hd : 0 < d ∧ d ∣ 2^24) (hw : 0 < w ∧ w ∣ 2^24)
    (op : 0 < o) (ow : o ∣ w) :
    range424Round o (range424Out k e a f d w z X Y) =
      range424Exact k e z X Y + range424Error k e a f d w X := by
  have wz : w ∣ z := hw.2.trans ((pow_dvd_pow (2 : ℤ) (by decide : 24 ≤ 82)).trans hz)
  have out : w ∣ range424Out k e a f d w z X Y :=
    dvd_sub (dvd_mul_of_dvd_right wz _) ⟨_, rfl⟩
  rw [compactDyadic_424_fixed op (ow.trans out)]
  -- Even cell counts preserve the direction of ties at each of the four earlier rounds.
  have shift {u b : ℤ} (hu : 0 < u ∧ u ∣ 2^24) (hb : 2^82 ∣ b) (x : ℤ) :
      range424Round u (x + b) = range424Round u x + b := by
    have even : (2 : ℤ)*2^24 ∣ 2^82 := by decide
    exact compactDyadic_424_translate hu.1 ((mul_dvd_mul_left 2 hu.2).trans (even.trans hb))
  have sq : (2 : ℤ)^82 ∣ z^2 := by rw [sq]; exact dvd_mul_of_dvd_left hz z
  have twice := dvd_mul_of_dvd_right hz 2
  have face := dvd_sub sq (dvd_mul_of_dvd_left twice (e*(X-z)))
  have far : (2 : ℤ)^82 ∣ range424Far e z Y := by
    unfold range424Far
    rw [pow_two Y]
    exact dvd_sub (dvd_add sq (dvd_mul_of_dvd_left hy Y)) (dvd_mul_of_dvd_left twice _)
  have diff := dvd_mul_of_dvd_right (dvd_sub face far) e
  have corr := dvd_mul_of_dvd_right diff k
  unfold range424Out range424Corr range424Diff range424Face range424Sum
  rw [add_comm (z^2) (X^2), shift ha sq, add_sub_assoc, shift hf face,
    add_sub_assoc, mul_add e, shift hd diff, mul_add k, shift hw corr]
  unfold range424Far range424Exact range424Error
  rcases side with rfl | rfl <;> ring

end NumSpec.Edge
