namespace NumSpec.Edge

-- Signed error in quarters. The two midpoints go to the even indices 0 and 2.
private def stripQuarterError (g n : ℤ) : ℤ :=
  if g = 1 then 0 else
    let r := n % 8 % (2*g)
    if 2*r ≤ g then -r else if 2*r < 3*g then g-r else 2*g-r

private theorem stripQuarterRound (g n : ℤ) (hg : g = 2 ∨ g = 4) :
    nearestEvenInt ((n : ℚ) / g) * g = n + stripQuarterError g n := by
  have rows : ∀ r : Fin 8, ∀ h ∈ ([2,4] : List ℤ),
      nearestEvenInt ((r.val : ℚ) / h) * h =
        (r.val : ℤ) + stripQuarterError h r.val := by decide +kernel
  let r : Fin 8 := ⟨(n % 8).toNat, by omega⟩
  have hr : (r.val : ℤ) = n % 8 := by dsimp [r]; omega
  have row := rows r g (by simp [hg])
  rw [← Int.cast_natCast, hr] at row
  have he : stripQuarterError g (n % 8) = stripQuarterError g n := by
    simp [stripQuarterError]
  rw [he] at row
  obtain ⟨q, hq⟩ : ∃ q : ℤ, 2*q*g = n - n%8 := by
    rcases hg with rfl | rfl
    · exact ⟨2*(n/8), by omega⟩
    · exact ⟨n/8, by omega⟩
  have h : (n : ℚ) / g = ((n%8 : ℤ) : ℚ) / g + 2 * (q : ℚ) := by
    have nz : (g : ℚ) ≠ 0 := by rcases hg with rfl | rfl <;> norm_num
    have eq : 2*(q : ℚ)*g = n - ((n%8 : ℤ) : ℚ) := by exact_mod_cast hq
    field_simp
    linarith only [eq]
  rw [h, nearestEvenInt_add_even, add_mul, row, hq]
  omega

-- The argument is the binary exponent of the spacing in original units.
private def stripQuarterMesh (e : ℤ) : ℤ :=
  if e ≤ -2 then 1 else if e = -1 then 2 else 4

private theorem stripQuarterGrid {p : ℕ} (hp : 214 ≤ p) {x : ℚ} (hx : 0 < x)
    (cap : x < 2^214) {n : ℤ} (hn : 4*x = n) :
    let g := stripQuarterMesh (binaryExponent x + 1 - (p : ℤ))
    4 * RN p x = ((n + stripQuarterError g n : ℤ) : ℚ) := by
  intro g
  have bounds := binaryExponent_bounds x hx.ne'
  rw [abs_of_pos hx] at bounds
  have h214 : x < (2 : ℚ)^(214 : ℤ) := by norm_cast
  have top := (zpow_lt_zpow_iff_right₀ (by norm_num : (1 : ℚ) < 2)).mp
    (bounds.1.trans_lt h214)
  by_cases fine : binaryExponent x + 1 - (p : ℤ) ≤ -2
  · have small : (n.natAbs : ℚ) < 2^p := by
      rw [Nat.cast_natAbs, Int.cast_abs, ← hn, abs_of_pos (by positivity : 0 < 4*x)]
      have h := mul_lt_mul_of_pos_left bounds.2 (by norm_num : (0 : ℚ) < 2^(2 : ℤ))
      rw [show (2 : ℚ)^(2 : ℤ) = 4 by norm_num] at h
      apply h.trans_le
      rw [show (4 : ℚ) = 2^(2 : ℤ) by norm_num, ← zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0),
        ← zpow_natCast]
      exact zpow_le_zpow_right₀ (by norm_num) (by omega)
    have fixed := RN_fixed_scaled_int (p := p) (by omega) n 2 (by exact_mod_cast small)
    rw [show (n : ℚ) / 2^2 = x by linarith only [hn]] at fixed
    rw [fixed, hn, show g = 1 from if_pos fine]
    simp [stripQuarterError]
  have coarse : binaryExponent x + 1 - (p : ℤ) = -1 ∨
      binaryExponent x + 1 - (p : ℤ) = 0 := by omega
  have hg : g = 2 ∨ g = 4 := by
    rcases coarse with h | h <;> norm_num [g, stripQuarterMesh, h]
  have mesh : (2 : ℚ)^(binaryExponent x + 1 - (p : ℤ)) = g / 4 := by
    rcases coarse with h | h <;> norm_num [g, stripQuarterMesh, h]
  have eq : x / ((g : ℚ) / 4) = (n : ℚ) / g := by rw [← hn]; ring
  rw [RN, if_neg hx.ne']
  dsimp only
  rw [mesh, eq, ← stripQuarterRound g n hg, Int.cast_mul]
  ring

private def stripQuarterTotal (u v X Y : ℤ) : ℤ :=
  let d := stripQuarterError u X
  d + stripQuarterError v (X+d-Y)

-- A single lower allowance for each k suffices for every i in the strip.
private def stripQuarterBase (k : ℤ) : ℤ :=
  if k = 2 then -4 else if k % 2 = 1 then -1 else 0

private theorem stripQuarterPeriod (u v b i k j : ℤ) :
    let E := fun z : ℤ => stripQuarterTotal u v ((2*z-j-k)^2 + 2*z^2) ((i+j)^2 - 2*z^2)
    E b = E (b%2) := by
  intro E
  let w := b%2
  let q := b/2
  have hb : b = w + 2*q := by unfold w q; omega
  have hx : (2*b-j-k)^2 + 2*b^2 = (2*w-j-k)^2 + 2*w^2 + 8*(q*(3*w+3*q-j-k)) := by
    rw [hb]
    ring
  have hy : (i+j)^2 - 2*b^2 = (i+j)^2 - 2*w^2 - 8*(q*(w+q)) := by
    rw [hb]
    ring
  have same (g m n : ℤ) (h : m%8 = n%8) : stripQuarterError g m = stripQuarterError g n := by
    simp only [stripQuarterError, h]
  change E b = E w
  unfold E stripQuarterTotal
  dsimp only
  rw [hx, hy, same u _ ((2*w-j-k)^2 + 2*w^2) (by omega)]
  congr 1
  apply same
  omega

private theorem stripQuarterTable {i k u v : ℤ} (hi : 0 ≤ i) (hk : 0 ≤ k) (few : i+k < 4)
    (hu : u ∈ ([1,2,4] : List ℤ)) (hv : v ∈ ([1,2,4] : List ℤ)) (ord : u ≤ v)
    (b : ℤ) :
    stripQuarterBase k ≤ stripQuarterTotal u v ((2*b-0-k)^2 + 2*b^2) ((i+0)^2 - 2*b^2) ∧
    stripQuarterTotal u v ((2*b-1-k)^2 + 2*b^2) ((i+1)^2 - 2*b^2) ≤
      stripQuarterBase k + 2*(i+k) := by
  have table : ∀ a ∈ ([0,1,2,3] : List ℤ), ∀ c ∈ ([0,1,2,3] : List ℤ), a+c < 4 →
      ∀ r ∈ ([1,2,4] : List ℤ), ∀ s ∈ ([1,2,4] : List ℤ), r ≤ s →
      ∀ w ∈ ([0,1] : List ℤ),
        stripQuarterBase c ≤ stripQuarterTotal r s ((2*w-0-c)^2 + 2*w^2) ((a+0)^2 - 2*w^2) ∧
        stripQuarterTotal r s ((2*w-1-c)^2 + 2*w^2) ((a+1)^2 - 2*w^2) ≤
          stripQuarterBase c + 2*(a+c) := by decide +kernel
  have h0 := stripQuarterPeriod u v b i k 0
  have h1 := stripQuarterPeriod u v b i k 1
  dsimp only at h0 h1
  rw [h0, h1]
  exact table i (by simp; omega) k (by simp; omega) few u hu v hv ord (b%2) (by simp; omega)

private theorem stripQuarterPair {p : ℕ} (hp : 214 ≤ p) {R L : ℚ} {X Y : ℤ}
    (x : 4*R = X) (y : 4*L = Y) (pos : 0 < R)
    (le : R ≤ RN p R - L) (cap : RN p R - L < 2^214) :
    ∃ u ∈ ([1,2,4] : List ℤ), ∃ v ∈ ([1,2,4] : List ℤ), u ≤ v ∧
      4 * (RN p (RN p R - L) - (R-L)) = (stripQuarterTotal u v X Y : ℚ) := by
  let A := RN p R - L
  have pa : 0 < A := pos.trans_le le
  have lr := (binaryExponent_bounds R pos.ne').1
  have ua := (binaryExponent_bounds A pa.ne').2
  rw [abs_of_pos pos] at lr
  rw [abs_of_pos pa] at ua
  have exp := (zpow_lt_zpow_iff_right₀ (by norm_num : (1 : ℚ) < 2)).mp
    ((lr.trans le).trans_lt ua)
  let mesh := fun z => stripQuarterMesh (binaryExponent z + 1 - (p : ℤ))
  have mem (z : ℚ) : mesh z ∈ ([1,2,4] : List ℤ) := by
    unfold mesh stripQuarterMesh
    split_ifs <;> simp
  refine ⟨mesh R, mem R, mesh A, mem A, ?_, ?_⟩
  · unfold mesh stripQuarterMesh
    split_ifs <;> omega
  let d := stripQuarterError (mesh R) X
  have first : 4 * RN p R = ((X + d : ℤ) : ℚ) := stripQuarterGrid hp pos (le.trans_lt cap) x
  have arg : 4*A = ((X+d-Y : ℤ) : ℚ) := by
    unfold A
    rw [mul_sub, first, y, Int.cast_sub]
  have last : 4 * RN p A =
      ((X+d-Y + stripQuarterError (mesh A) (X+d-Y) : ℤ) : ℚ) := stripQuarterGrid hp pa cap arg
  change 4 * (RN p A - (R-L)) = ((d + stripQuarterError (mesh A) (X+d-Y) : ℤ) : ℚ)
  push_cast at last ⊢
  linarith only [last, x, y]

private theorem stripQuarterEndpoint {p : ℕ} (hp : 214 ≤ p) {a b c t : ℚ}
    {B i k j : ℤ} (ia : ∃ n : ℤ, a = (n : ℚ)) (ib : b = (B : ℚ))
    (ai : a+b = (i : ℚ)+j) (ck : c+b = (k : ℚ)+j)
    (lo : (10 : ℚ)^28 < t) (hi : t ≤ 102/100 * (10 : ℚ)^32)
    (high : 99/100*t < b) (bt : b ≤ t)
    (left : a < -(99/100)*t) (right : c < -(99/100)*t)
    (ba : |a| ≤ b) (bc : |c| ≤ b) :
    let D := RN p (RN p (eval b c Paper.localFlux) - RN p (eval a b Paper.localFlux))
    ∃ u ∈ ([1,2,4] : List ℤ), ∃ v ∈ ([1,2,4] : List ℤ), u ≤ v ∧
      4*D = (2*b-j-k)^2 + 4*b^2 - ((i : ℚ)+j)^2 +
        (stripQuarterTotal u v ((2*B-j-k)^2 + 2*B^2) ((i+j)^2 - 2*B^2) : ℚ) := by
  intro D
  let L := eval a b Paper.localFlux
  let R := eval b c Paper.localFlux
  have ht : 0 < t := by linarith only [lo]
  have hb : 1 < b := by linarith only [lo, high]
  have nb : 0 ≤ b := by linarith only [hb]
  have bs := pow_le_pow_left₀ nb bt 2
  have big : 2*t^2 + 1 < 2^214 := by linarith only [pow_le_pow_left₀ ht.le hi 2]
  have fl : L = ((a+b)^2 - 2*b^2)/4 := by
    unfold L
    rw [local_eval, g_flip, threeG, abs_of_nonneg nb, max_eq_left ba]
    ring
  have fr : R = ((b-c)^2 + 2*b^2)/4 := by
    unfold R
    rw [local_eval, threeG, abs_of_nonneg nb, max_eq_left bc]
    ring
  have al : 0 ≤ a+b := by linarith only [(abs_le.mp ba).1]
  have au : a+b ≤ b := by linarith only [left, ht]
  have cl : 0 ≤ b-c := by linarith only [right, ht, nb]
  have cu : b-c ≤ 2*b := by linarith only [(abs_le.mp bc).1]
  have lb : 4 ≤ b^2 := by
    have h : 2 ≤ b := by linarith only [lo, high]
    linarith only [pow_le_pow_left₀ (by norm_num) h 2]
  have neg : L ≤ -1/2 := by linarith only [fl, pow_le_pow_left₀ al au 2, lb]
  have ls : |L| ≤ b^2/2 := by
    rw [abs_of_nonpos (by linarith only [neg] : L ≤ 0)]
    linarith only [fl, sq_nonneg (a+b)]
  have pos : 0 < R := by linarith only [fr, sq_nonneg (b-c), lb]
  have rs : R ≤ 3/2*t^2 := by linarith only [fr, pow_le_pow_left₀ cl cu 2, bs]
  obtain ⟨cap, q, hq, _, cost⟩ := grid214_cost hp (RN_abs_pow (by omega)) ht hi
  have fixed : RN p L = L := grid214_left hp ia ⟨B, ib⟩ fl ls (by linarith only [bs, cap])
  have err := abs_le.mp (cost R (by rw [abs_of_pos pos]; linarith only [rs, bs, lb]))
  have le : R ≤ RN p R - L := by linarith only [err.1, hq, neg]
  have top : RN p R - L < 2^214 := by
    linarith only [err.2, hq, rs, (abs_le.mp ls).1, bs, big]
  have diff : b-c = 2*b-j-k := by linarith only [ck]
  have x : 4*R = (((2*B-j-k)^2 + 2*B^2 : ℤ) : ℚ) := by
    rw [fr, diff, ib]
    push_cast
    ring
  have y : 4*L = (((i+j)^2 - 2*B^2 : ℤ) : ℚ) := by
    rw [fl, ai, ib]
    push_cast
    ring
  obtain ⟨u, hu, v, hv, ord, e⟩ := stripQuarterPair hp x y pos le top
  refine ⟨u, hu, v, hv, ord, ?_⟩
  change 4 * RN p (RN p R - RN p L) = _
  rw [fixed, ← e, fr, fl, diff, ai]
  ring

/-- A unit increase of the center with fewer than four units of combined slack. -/
theorem strip214_quarters {p : ℕ} (hp : 214 ≤ p) {a s t c : ℚ}
    (ia : ∃ n : ℤ, a = (n : ℚ)) (is' : ∃ n : ℤ, s = (n : ℚ))
    (it : ∃ n : ℤ, t = (n : ℚ)) (ic : ∃ n : ℤ, c = (n : ℚ))
    (unit : t-s = 1) (lo : (10 : ℚ)^28 < t) (hi : t ≤ 102/100 * (10 : ℚ)^32)
    (high : 99/100*t < s) (left : a < -(99/100)*t) (right : c < -(99/100)*t)
    (sa : |a| ≤ s) (sc : |c| ≤ s) (few : (a+s)+(c+s) < 4) :
    let D := fun b : ℚ => RN p (RN p (eval b c Paper.localFlux) - RN p (eval a b Paper.localFlux))
    D t - D s ≤ 3*t - 2 := by
  intro D
  obtain ⟨S, hS⟩ := is'
  obtain ⟨T, hT⟩ := it
  obtain ⟨i, ai⟩ : ∃ i : ℤ, a+s = i := by
    obtain ⟨n, hn⟩ := ia
    exact ⟨n+S, by rw [Int.cast_add, hn, hS]⟩
  obtain ⟨k, ck⟩ : ∃ k : ℤ, c+s = k := by
    obtain ⟨n, hn⟩ := ic
    exact ⟨n+S, by rw [Int.cast_add, hn, hS]⟩
  have ni : 0 ≤ i := by
    have h : 0 ≤ (i : ℚ) := by linarith only [ai, (abs_le.mp sa).1]
    exact_mod_cast h
  have nk : 0 ≤ k := by
    have h : 0 ≤ (k : ℚ) := by linarith only [ck, (abs_le.mp sc).1]
    exact_mod_cast h
  rw [ai, ck] at few
  have small : i+k < 4 := by exact_mod_cast few
  have st : s ≤ t := by linarith only [unit]
  obtain ⟨u, hu, v, hv, uv, es⟩ := stripQuarterEndpoint hp ia hS (i := i) (k := k) (j := 0)
    (by simpa using ai) (by simpa using ck) lo hi high st left right sa sc
  obtain ⟨r, hr, z, hz, rz, et⟩ := stripQuarterEndpoint hp ia hT (i := i) (k := k) (j := 1)
    (by push_cast; linarith only [ai, unit]) (by push_cast; linarith only [ck, unit])
    lo hi (high.trans_le st) le_rfl left right (sa.trans st) (sc.trans st)
  have lower := Int.cast_le (R := ℚ) |>.mpr (stripQuarterTable ni nk small hu hv uv S).1
  have upper := Int.cast_le (R := ℚ) |>.mpr (stripQuarterTable ni nk small hr hz rz T).2
  push_cast at upper es et
  unfold D
  rw [show s = t-1 by linarith only [unit]] at es ⊢
  linarith only [es, et, lower, upper]

end NumSpec.Edge
