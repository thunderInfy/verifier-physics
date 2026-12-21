namespace NumSpec.Edge

def range424Sum (a z X : ℤ) : ℤ :=
  range424Round a (z^2+X^2)

def range424Face (e a f z X : ℤ) : ℤ :=
  range424Round f (range424Sum a z X - 2*z*(e*(X-z)))

def range424Far (e z Y : ℤ) : ℤ :=
  z^2+Y^2 - 2*z*((-e)*(Y-z))

def range424Diff (e a f d z X Y : ℤ) : ℤ :=
  range424Round d (e*(range424Face e a f z X - range424Far e z Y))

def range424Corr (k e a f d w z X Y : ℤ) : ℤ :=
  range424Round w (k * range424Diff e a f d z X Y)

def range424Out (k e a f d w z X Y : ℤ) : ℤ :=
  32*(2^106)^2*z - range424Corr k e a f d w z X Y

def range424Exact (k e z X Y : ℤ) : ℤ :=
  32*(2^106)^2*z - k*(e*(X^2-Y^2)+2*z*(2*z-X-Y))

/-- The center and far neighbor translate each rounding by an even number of cells. -/
theorem compactDyadic_424_trace {k e a f d w z X Y : ℤ}
    (side : e = -1 ∨ e = 1) (hz : 64 ∣ z) (hy : 64 ∣ Y)
    (ha : 0 < a ∧ a ∣ 32) (hf : 0 < f ∧ f ∣ 32)
    (hd : 0 < d ∧ d ∣ 32) (hw : 0 < w ∧ w ∣ 32) :
    w ∣ range424Out k e a f d w z X Y ∧
    range424Out k e a f d w z X Y - range424Exact k e z X Y =
      range424Error k e a f d w X := by
  constructor
  · exact dvd_sub (dvd_mul_of_dvd_left (dvd_mul_of_dvd_left hw.2 _) _) ⟨_, rfl⟩
  have shift {u b : ℤ} (hu : 0 < u ∧ u ∣ 32) (hb : 64 ∣ b) (x : ℤ) :
      range424Round u (x + b) = range424Round u x + b :=
    compactDyadic_424_translate hu.1 (dvd_trans (mul_dvd_mul_left 2 hu.2) hb)
  have sq : (64 : ℤ) ∣ z^2 := by rw [sq]; exact dvd_mul_of_dvd_left hz z
  have twice := dvd_mul_of_dvd_right hz 2
  have face := dvd_sub sq (dvd_mul_of_dvd_left twice (e*(X-z)))
  have far : (64 : ℤ) ∣ range424Far e z Y := by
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

/-- A strict comparison mismatch requires motion, a covered signed gap or an
exact tie, and residues that are not opposites. -/
theorem compactDyadic_424_candidate {k e a f d w z t X n Y V G : ℤ}
    {errors gaps : List ℤ}
    (side : e = -1 ∨ e = 1) (hz : 64 ∣ z) (ht : 64 ∣ t)
    (hy : 64 ∣ Y) (hv : 64 ∣ V) (hn : 0 ≤ n)
    (ha : 0 < a ∧ a ∣ 32) (hf : 0 < f ∧ f ∣ 32)
    (hd : 0 < d ∧ d ∣ 32) (hw : 0 < w ∧ w ∣ 32)
    (mem : ∀ i : ℤ, range424Error k e a f d w i ∈ errors)
    (cover : range424Cover w errors gaps = true)
    (gap : G = range424Exact k e t (X+n) V - range424Exact k e z X Y)
    (bad : ¬ (range424Out k e a f d w t (X+n) V < range424Out k e a f d w z X Y ↔ G < 0)) :
    0 < n ∧ (G = 0 ∨ -G ∈ gaps) ∧ (X+n) % 32 ≠ (-X) % 32 := by
  obtain ⟨lo, errLo⟩ := compactDyadic_424_trace (k := k) (X := X) side hz hy ha hf hd hw
  obtain ⟨hi, errHi⟩ := compactDyadic_424_trace (k := k) (X := X+n) side ht hv ha hf hd hw
  let Z := range424Out k e a f d w t (X+n) V - range424Out k e a f d w z X Y
  have change : ¬ (Z < 0 ↔ G < 0) := by rwa [show Z < 0 ↔ _ from sub_neg]
  have delta : Z = G + range424Error k e a f d w (X+n) - range424Error k e a f d w X := by
    dsimp only [Z]
    omega
  have different : range424Error k e a f d w (X+n) ≠ range424Error k e a f d w X := by
    intro equal
    rw [equal, add_sub_cancel_right] at delta
    exact change (by rw [delta])
  refine ⟨?_, compactDyadic_424_cover cover (mem X) (mem (X+n)) (dvd_sub hi lo) delta change, ?_⟩
  · exact hn.lt_of_ne fun h => different (by rw [← h, add_zero])
  · exact fun h => different (compactDyadic_424_period ha hf hd hw (.inr h))

end NumSpec.Edge
