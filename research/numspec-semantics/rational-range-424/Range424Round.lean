namespace NumSpec.Edge

def range424Round (u x : ℤ) : ℤ :=
  let q := x / u
  let r := x % u
  u * (if 2*r < u ∨ (2*r = u ∧ q % 2 = 0) then q else q+1)

def range424Error (k e a f d w X : ℤ) : ℤ :=
  k*e*X^2 - range424Round w (k * range424Round d
    (e * range424Round f (range424Round a (X^2))))

theorem compactDyadic_424_round {u x : ℤ} (hu : 0 < u) :
    range424Round u x = u * nearestEvenInt ((x : ℚ)/u) := by
  have pos : (0 : ℚ) < u := by exact_mod_cast hu
  have quot : ((x : ℚ) / u).floor = x / u := by
    change ⌊(x : ℚ) / u⌋ = x / u
    rw [← Int.toNat_of_nonneg hu.le, Int.cast_natCast, Rat.floor_intCast_div_natCast]
  have rem : (x : ℚ) / u - ↑(x / u) = (↑(x % u) : ℚ) / u := by
    rw [Int.emod_def, Int.cast_sub, Int.cast_mul, sub_div, mul_div_cancel_left₀ _ pos.ne']
  have lt : (↑(x % u) : ℚ) / u < 1/2 ↔ 2 * (x % u) < u := by
    rw [div_lt_div_iff₀ pos (by norm_num), one_mul, mul_comm]
    norm_cast
  have eq : (↑(x % u) : ℚ) / u = 1/2 ↔ 2 * (x % u) = u := by
    rw [div_eq_div_iff pos.ne' (by norm_num), one_mul, mul_comm]
    norm_cast
  simp only [range424Round, nearestEvenInt, quot, rem, lt, eq]

theorem compactDyadic_424_translate {u x z : ℤ} (hu : 0 < u) (hz : 2*u ∣ z) :
    range424Round u (x+z) = range424Round u x + z := by
  obtain ⟨n, rfl⟩ := hz
  have pos : (0 : ℚ) < u := by exact_mod_cast hu
  have shift : (↑(x + 2*u*n) : ℚ) / u = (x : ℚ) / u + 2 * (n : ℚ) := by
    rw [Int.cast_add, Int.cast_mul, Int.cast_mul, Int.cast_ofNat, add_div,
      mul_right_comm, mul_div_cancel_right₀ _ pos.ne']
  rw [compactDyadic_424_round hu, compactDyadic_424_round hu, shift, nearestEvenInt_add_even]
  ring

private theorem r424Round_square {X Y : ℤ} (h : Y % 32 = X % 32) :
    (64 : ℤ) ∣ Y^2 - X^2 := by
  obtain ⟨n, hn⟩ : (32 : ℤ) ∣ Y - X := by omega
  refine ⟨n * (X + 16*n), ?_⟩
  rw [show Y = 32*n + X from sub_eq_iff_eq_add.mp hn]
  ring

theorem compactDyadic_424_period {k e a f d w X Y : ℤ}
    (ha : 0 < a ∧ a ∣ 32) (hf : 0 < f ∧ f ∣ 32)
    (hd : 0 < d ∧ d ∣ 32) (hw : 0 < w ∧ w ∣ 32)
    (res : Y % 32 = X % 32 ∨ Y % 32 = (-X) % 32) :
    range424Error k e a f d w Y = range424Error k e a f d w X := by
  have sq : (64 : ℤ) ∣ Y^2 - X^2 := by
    rcases res with h | h
    · exact r424Round_square h
    · simpa only [neg_sq] using r424Round_square h
  -- Each shift spans an even number of cells at every width.
  have shift {u z : ℤ} (hu : 0 < u ∧ u ∣ 32) (hz : 64 ∣ z) (x : ℤ) :
      range424Round u (x + z) = range424Round u x + z :=
    compactDyadic_424_translate hu.1 (dvd_trans (mul_dvd_mul_left 2 hu.2) hz)
  have es := dvd_mul_of_dvd_right sq e
  have ks := dvd_mul_of_dvd_right es k
  unfold range424Error
  rw [show Y^2 = X^2 + (Y^2 - X^2) by ring, shift ha sq, shift hf sq,
    mul_add e, shift hd es, mul_add k, shift hw ks]
  ring

end NumSpec.Edge
