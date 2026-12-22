import Systems
import Face

/-!
# From an accepted tree to the flux in the file, for every sign case at once

`strict_of_passes` reads the system of a case in real numbers. `right_of_passes` and `left_of_passes` are the links: a tree
that passes under `Case.system` proves inequality (R) or (L) of ROE_BOUND.md, section 5, for the depth flux read from the
file, at one state with these signs. `wave_cases` says that no combination of signs is missing from the list `cases`.
All of it is in normalised coordinates (middle depth 1, gravity 1).
-/

namespace OneStep
open Cone Cone.Poly

/-- The signs of the smaller wave speed `lo` and the larger one `hi`. -/
def Wave.Holds : Wave → ℝ → ℝ → Prop
  | .mixed, lo, hi => lo < 0 ∧ 0 < hi
  | .neg, lo, hi => lo < 0 ∧ hi < 0
  | .pos, lo, hi => 0 < lo ∧ 0 < hi
  | .crossed, lo, hi => 0 < lo ∧ hi < 0

theorem sg_mul_self (s : Bool) : (sg s : ℝ) * sg s = 1 := by cases s <;> norm_num [sg]

/-! ## The constraints in real numbers -/

theorem slack_pos {s : Bool} {t z u : Poly} {e : ℕ → ℝ} {q : ℝ} (h1 : 0 < t.eval e - z.eval e - sg s * u.eval e)
    (h2 : 0 < t.eval e - z.eval e + sg s * u.eval e) : ∀ c ∈ slack s t z u, 0 < c.eval e q := by
  cases s <;> simp only [slack, sg, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true] at * <;>
    push_cast at h1 h2 <;> constructor <;> simp only [Surd.eval, eval_add, eval_smul, eval_c] <;> push_cast <;> linarith

theorem pm_eval (s t : Bool) (u y : Poly) (e : ℕ → ℝ) : (pm s t u y).eval e = sg s * u.eval e + sg t * y.eval e := by
  cases s <;> cases t <;> simp only [pm, sg, eval_add, eval_smul] <;> push_cast <;> ring

theorem waves_pos {s t : Bool} {w : Wave} {f : ℕ → Poly} {e : ℕ → ℝ} {q W B : ℝ}
    (hW : W = 2 * (sg s * ((f 0).eval e * (f 1).eval e) + sg t * ((f 4).eval e * (f 5).eval e)))
    (hB : B = ((f 0).eval e + (f 4).eval e) * q) (hq : 0 ≤ B) (h : w.Holds (W - B) (W + B)) :
    ∀ c ∈ waves s t w f, 0 < c.eval e q := by
  cases w <;> obtain ⟨h1, h2⟩ := h <;> cases s <;> cases t <;>
    simp only [waves, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true] <;>
    (try constructor) <;> simp only [speed, sg, Surd.eval, eval_add, eval_smul, eval_mul] at * <;> push_cast at * <;>
    linarith

/-! ## The inequality in real numbers -/

/-- What `goal` says in real numbers. `z` and `a` are the square roots of the two depths, `U` and `V` the velocities with
their signs, `φ` is `2^20` times the flux value of the cell, and `q` is twice the mean sound speed. -/
noncomputable def Case.value (k : Case) (z U T φ a V q : ℝ) : ℝ :=
  match k.right, k.wave with
  | true, .mixed => 1048576 * ((z + a) * (a ^ 4 - z ^ 4) + 2 * z * a * (U - V) * (-(a * V) - z * U)) +
      q * ((z + a) * (z ^ 2 * (2 * φ - 1048576 * U) - 1048576 * (a ^ 2 * V)))
  | true, .crossed => -1048576 * ((z + a) * (a ^ 4 - z ^ 4) + 2 * z * a * (U - V) * (-(a * V) - z * U)) +
      q * ((z + a) * (z ^ 2 * (2 * φ - 1048576 * U) - 1048576 * (a ^ 2 * V)))
  | true, .pos => φ - 1048576 * U
  | true, .neg => z ^ 2 * φ - 1048576 * (a ^ 2 * V)
  | false, .mixed => 873005580288 * ((z + a) * (a ^ 4 - z ^ 4) + 2 * z * a * (U - V) * (-(a * V) - z * U)) +
      q * ((z + a) * (z ^ 2 * (2097152000000 * T - 1665126 * φ + 873005580288 * U) + 873005580288 * (a ^ 2 * V)))
  | false, .crossed => -873005580288 * ((z + a) * (a ^ 4 - z ^ 4) + 2 * z * a * (U - V) * (-(a * V) - z * U)) +
      q * ((z + a) * (z ^ 2 * (2097152000000 * T - 1665126 * φ + 873005580288 * U) + 873005580288 * (a ^ 2 * V)))
  | false, .pos => (1048576000000 * T - 832563 * φ) * z ^ 2 + 873005580288 * (a ^ 2 * V)
  | false, .neg => 1048576000000 * T - 832563 * φ + 873005580288 * U

theorem goal_eval (k : Case) (f : ℕ → Poly) (e : ℕ → ℝ) (q : ℝ) : (goal k f).eval e q =
    k.value ((f 0).eval e) (sg k.mid * (f 1).eval e) ((f 2).eval e) ((f 3).eval e) ((f 4).eval e)
      (sg k.nb * (f 5).eval e) q := by
  obtain ⟨right, mid, nb, wave⟩ := k
  cases right <;> cases wave <;> cases mid <;> cases nb <;>
    simp only [goal, goal.rootR, goal.rootL, rest, Case.value, sg, Surd.eval, eval_add, eval_smul, eval_mul, eval_c,
      Bool.true_beq, Bool.false_beq, Bool.not_true, Bool.not_false] <;> push_cast <;> ring

/-- An accepted tree proves the polynomial inequality of its case where all constraints are strict. `x` and `y` are `|U|` and
`|V|`. It is not asked that `x` is positive, so `U = 0` needs no limit. -/
theorem strict_of_passes {k : Case} {C : Cell} (h : Passes k.system C.root) {x T φ a y q : ℝ} (hC : C.Holds x T φ)
    (ha : 0 ≤ a) (hy : 0 ≤ y) (hq : 0 ≤ q) (hq2 : q ^ 2 = 2 + 2 * a ^ 2)
    (c0 : 0 < T - 1 - sg k.mid * x) (c1 : 0 < T - 1 + sg k.mid * x) (c2 : 0 < T - a - sg k.nb * y)
    (c3 : 0 < T - a + sg k.nb * y) (c4 : 0 < 2 * (1 + a) + sg k.right * (sg k.mid * x - sg k.nb * y))
    (c5 : k.wave.Holds (2 * (sg k.mid * x + a * (sg k.nb * y)) - (1 + a) * q)
      (2 * (sg k.mid * x + a * (sg k.nb * y)) + (1 + a) * q)) :
    0 ≤ k.value 1 (sg k.mid * x) T (φ * 1048576) a (sg k.nb * y) q := by
  obtain ⟨tree, h⟩ := h
  obtain ⟨l1, l2, l3, h1, h2, h3, e0, e1, e2, e3⟩ := hC
  let e : ℕ → ℝ := fun k => match k with
    | 0 => l1 | 1 => l2 | 2 => l3 | 3 => a | 4 => y | _ => 0
  have he : ∀ k, 0 ≤ e k := fun k => by
    rcases k with _ | _ | _ | _ | _ | k <;> simp [e, *]
  have p0 : point C.root e 0 = 1 := by
    rw [e0]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p1 : point C.root e 1 = x := by
    rw [e1]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p2 : point C.root e 2 = T := by
    rw [e2]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p3 : point C.root e 3 = φ * 1048576 := by
    rw [e3]; simp [point, form, Cell.root, lin, eval, e]; ring
  have p4 : point C.root e 4 = a := by simp [point, form, Cell.root, lin, eval, e]
  have p5 : point C.root e 5 = y := by simp [point, form, Cell.root, lin, eval, e]
  have key := check_sound k.system
    (Q := fun x => 2 * x 0 ^ 2 + 2 * x 4 ^ 2)
    (T := fun x q => k.value (x 0) (sg k.mid * x 1) (x 2) (x 3) (x 4) (sg k.nb * x 5) q)
    (C := fun x q => 0 < x 2 - x 0 - sg k.mid * x 1 ∧ 0 < x 2 - x 0 + sg k.mid * x 1 ∧ 0 < x 2 - x 4 - sg k.nb * x 5 ∧
      0 < x 2 - x 4 + sg k.nb * x 5 ∧ 0 < 2 * (x 0 + x 4) + sg k.right * (sg k.mid * x 1 - sg k.nb * x 5) ∧
      0 ≤ (x 0 + x 4) * q ∧ k.wave.Holds (2 * (sg k.mid * (x 0 * x 1) + sg k.nb * (x 4 * x 5)) - (x 0 + x 4) * q)
        (2 * (sg k.mid * (x 0 * x 1) + sg k.nb * (x 4 * x 5)) + (x 0 + x 4) * q))
    (fun f e => by simp only [Case.system, eval_add, eval_smul, eval_mul]; push_cast; ring)
    (fun f e q => goal_eval k f e q)
    (fun f e q hc s hs => by
      obtain ⟨d0, d1, d2, d3, d4, d5, d6⟩ := hc
      simp only [Case.system, List.mem_append, List.mem_cons] at hs
      rcases hs with hs | hs | rfl | hs
      · exact slack_pos d0 d1 s hs
      · exact slack_pos d2 d3 s hs
      · have r1 : (sg (k.right == k.mid) : ℝ) = sg k.right * sg k.mid := by
          cases k.right <;> cases k.mid <;> norm_num [sg]
        have r2 : (sg (k.right != k.nb) : ℝ) = -(sg k.right * sg k.nb) := by
          cases k.right <;> cases k.nb <;> norm_num [sg]
        simp only [Surd.eval, eval_add, eval_smul, eval_c, pm_eval, r1, r2]
        push_cast
        linarith
      · exact waves_pos rfl rfl d5 d6 s hs)
    tree C.root h e he q hq
    (by simp only [p0, p4]; rw [hq2]; ring)
    (by
      simp only [p0, p1, p2, p4, p5]
      refine ⟨c0, c1, c2, c3, c4, by positivity, ?_⟩
      convert c5 using 1 <;> ring)
  simpa only [p0, p1, p2, p3, p4, p5] using key

/-! ## The flux -/

/-- What both faces need about the mean velocity `s` and sound speed `c` between depth 1, velocity `U` and depth `d`,
momentum `m`: with `a = √d` and `V = m / d`, `s (1 + a) = U + a V`. -/
theorem mean_right {d : ℝ} (hd : 0 < d) (U m : ℝ) : uRoe 1 U d m * (1 + √d) = U + √d * (m / d) := by
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have hv : m / √d = √d * (m / d) := by
    rw [div_eq_iff ha.ne']
    calc m = d * (m / d) := by field_simp
      _ = √d ^ 2 * (m / d) := by rw [Real.sq_sqrt hd.le]
      _ = √d * (m / d) * √d := by ring
  rw [uRoe, Real.sqrt_one, div_one, hv, div_mul_cancel₀ _ (by linarith)]

theorem uRoe_swap (h m h' m' : ℝ) : uRoe h m h' m' = uRoe h' m' h m := by
  rw [uRoe, uRoe, add_comm, add_comm √h]

theorem cRoe_swap (g h h' : ℝ) : cRoe g h h' = cRoe g h' h := by rw [cRoe, cRoe, add_comm h]

theorem wave_scaled {w : Wave} {lo hi b : ℝ} (hb : 0 < b) (h : w.Holds lo hi) : w.Holds (b * lo) (b * hi) := by
  cases w <;> obtain ⟨h1, h2⟩ := h <;>
    exact ⟨by first | exact mul_neg_of_pos_of_neg hb h1 | exact mul_pos hb h1,
      by first | exact mul_neg_of_pos_of_neg hb h2 | exact mul_pos hb h2⟩

/-- The polynomial inequality at a state with real velocities `U` and `V = m / d`, for both faces. -/
theorem value_nonneg {k : Case} {C : Cell} (h : Passes k.system C.root) {d m U T φ : ℝ} (hC : C.Holds (sg k.mid * U) T φ)
    (hd : 0 < d) (hs1 : p.speedAt 1 (d, m) < T) (hs2 : p.speedAt 1 (1, U) < T) (hm : 0 ≤ sg k.nb * m)
    (hpair : 0 < 2 * (1 + √d) + sg k.right * (U - m / d))
    (hw : k.wave.Holds (uRoe 1 U d m - cRoe 1 1 d) (uRoe 1 U d m + cRoe 1 1 d)) :
    0 ≤ k.value 1 U T (φ * 1048576) (√d) (m / d) (2 * cRoe 1 1 d) := by
  rw [speed_eq] at hs1 hs2
  simp only [one_mul, div_one, Real.sqrt_one] at hs1 hs2
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  have hc2 : cRoe 1 1 d ^ 2 = 1 * (1 + d) / 2 := Real.sq_sqrt (by linarith)
  have eU : (sg k.mid : ℝ) * (sg k.mid * U) = U := by rw [← mul_assoc, sg_mul_self, one_mul]
  have eV : (sg k.nb : ℝ) * (sg k.nb * (m / d)) = m / d := by rw [← mul_assoc, sg_mul_self, one_mul]
  have hy : 0 ≤ sg k.nb * (m / d) := by rw [← mul_div_assoc]; exact div_nonneg hm hd.le
  have hu := mean_right hd U m
  have key := strict_of_passes h hC ha.le hy (q := 2 * cRoe 1 1 d) (by linarith)
    (by rw [mul_pow, hc2, Real.sq_sqrt hd.le]; ring)
    (by rw [eU]; linarith [le_abs_self U]) (by rw [eU]; linarith [neg_abs_le U])
    (by rw [eV]; linarith [le_abs_self (m / d)]) (by rw [eV]; linarith [neg_abs_le (m / d)])
    (by rw [eU, eV]; exact hpair)
    (by
      rw [eU, eV, ← hu]
      convert wave_scaled (show 0 < 2 * (1 + √d) by linarith) hw using 1 <;> ring)
  rwa [eU, eV] at key

/-- **The link for the right face, for every case.** `U` has the sign `k.mid`, the momentum `m` of the right cell the sign
`k.nb`, and the wave speeds have the signs `k.wave`. Then `φ - F ≥ 0`. -/
theorem right_of_passes {k : Case} (hk : k.right = true) {C : Cell} (h : Passes k.system C.root) {d m U T φ : ℝ}
    (hC : C.Holds (sg k.mid * U) T φ) (hd : 0 < d) (hpair : p.Pair 1 (1, U) (d, m)) (hs1 : p.speedAt 1 (d, m) < T)
    (hs2 : p.speedAt 1 (1, U) < T) (hm : 0 ≤ sg k.nb * m)
    (hw : k.wave.Holds (uRoe 1 U d m - cRoe 1 1 d) (uRoe 1 U d m + cRoe 1 1 d)) : 0 ≤ φ - p.F 1 (1, U) (d, m) := by
  rw [pair_iff] at hpair
  simp only [one_mul, div_one, Real.sqrt_one] at hpair
  have key := value_nonneg h hC hd hs1 hs2 hm (by rw [hk]; norm_num [sg]; linarith) hw
  have hu := mean_right hd U m
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  have hc2 : cRoe 1 1 d ^ 2 = 1 * (1 + d) / 2 := Real.sq_sqrt (by linarith)
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have ha2 : √d ^ 2 = d := Real.sq_sqrt hd.le
  have hmd : m = √d ^ 2 * (m / d) := by rw [ha2]; field_simp
  rw [depth_flux]
  generalize uRoe 1 U d m = s at *
  generalize cRoe 1 1 d = c at *
  generalize m / d = v at *
  generalize √d = a at *
  subst ha2 hmd
  obtain ⟨right, mid, nb, wave⟩ := k
  subst hk
  have hU : U = s * (1 + a) - a * v := by linarith
  cases wave <;> obtain ⟨h1, h2⟩ := hw <;> simp only [Case.value] at key
  · rw [min_eq_left h1.le, min_eq_right h2.le, zero_mul, zero_div, add_zero]
    subst hU
    have : 0 ≤ (φ - (s * (1 + a) - a * v)) * (2 * c) -
        (s - c) * (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + c) * (a ^ 2 - 1)) := by
      refine nonneg_of_mul_nonneg_right (a := 1048576 * (2 * (1 + a))) ?_ (by linarith)
      refine key.trans_eq ?_
      linear_combination (1048576 * (-2 * (1 + a) * (a ^ 2 - 1))) * hc2
    have e : φ - (s * (1 + a) - a * v + (s - c) *
        (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + c) * (a ^ 2 - 1)) / (2 * c)) =
        ((φ - (s * (1 + a) - a * v)) * (2 * c) -
          (s - c) * (-(a ^ 2 * v - (s * (1 + a) - a * v)) + (s + c) * (a ^ 2 - 1))) / (2 * c) := by
      field_simp
      ring
    rw [e]
    positivity
  · rw [min_eq_left h1.le, min_eq_left h2.le]
    have e : U + (s - c) * (-(a ^ 2 * v - U) + (s + c) * (a ^ 2 - 1)) / (2 * c) +
        (s + c) * (a ^ 2 * v - U - (s - c) * (a ^ 2 - 1)) / (2 * c) = a ^ 2 * v := by
      field_simp
      ring
    rw [e]
    linarith
  · rw [min_eq_right h1.le, min_eq_right h2.le]
    simp only [zero_mul, zero_div, add_zero]
    linarith
  · linarith

/-- **The link for the left face, for every case.** Here `m` is the momentum of the left cell, and `T/C1 - φ + F ≥ 0` with
`C1 = 832563/1000000`. -/
theorem left_of_passes {k : Case} (hk : k.right = false) {C : Cell} (h : Passes k.system C.root) {d m U T φ : ℝ}
    (hC : C.Holds (sg k.mid * U) T φ) (hd : 0 < d) (hpair : p.Pair 1 (d, m) (1, U)) (hs1 : p.speedAt 1 (d, m) < T)
    (hs2 : p.speedAt 1 (1, U) < T) (hm : 0 ≤ sg k.nb * m)
    (hw : k.wave.Holds (uRoe d m 1 U - cRoe 1 d 1) (uRoe d m 1 U + cRoe 1 d 1)) :
    0 ≤ T / (832563 / 1000000) - φ + p.F 1 (d, m) (1, U) := by
  rw [pair_iff] at hpair
  simp only [one_mul, div_one, Real.sqrt_one] at hpair
  rw [uRoe_swap, cRoe_swap] at hw
  have key := value_nonneg h hC hd hs1 hs2 hm (by rw [hk]; norm_num [sg]; linarith) hw
  have hu := mean_right hd U m
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  have hc2 : cRoe 1 1 d ^ 2 = 1 * (1 + d) / 2 := Real.sq_sqrt (by linarith)
  have ha : 0 < √d := Real.sqrt_pos.2 hd
  have ha2 : √d ^ 2 = d := Real.sq_sqrt hd.le
  have hmd : m = √d ^ 2 * (m / d) := by rw [ha2]; field_simp
  rw [depth_flux, uRoe_swap, cRoe_swap]
  generalize uRoe 1 U d m = s at *
  generalize cRoe 1 1 d = c at *
  generalize m / d = v at *
  generalize √d = a at *
  subst ha2 hmd
  obtain ⟨right, mid, nb, wave⟩ := k
  subst hk
  have hU : U = s * (1 + a) - a * v := by linarith
  cases wave <;> obtain ⟨h1, h2⟩ := hw <;> simp only [Case.value] at key
  · rw [min_eq_left h1.le, min_eq_right h2.le, zero_mul, zero_div, add_zero]
    subst hU
    have : 0 ≤ (T / (832563 / 1000000) - φ + a ^ 2 * v) * (2 * c) +
        (s - c) * (-(s * (1 + a) - a * v - a ^ 2 * v) + (s + c) * (1 - a ^ 2)) := by
      refine nonneg_of_mul_nonneg_right (a := 873005580288 * (2 * (1 + a))) ?_ (by linarith)
      refine key.trans_eq ?_
      linear_combination (873005580288 * (-2 * (1 + a) * (a ^ 2 - 1))) * hc2
    have e : T / (832563 / 1000000) - φ + (a ^ 2 * v + (s - c) *
        (-(s * (1 + a) - a * v - a ^ 2 * v) + (s + c) * (1 - a ^ 2)) / (2 * c)) =
        ((T / (832563 / 1000000) - φ + a ^ 2 * v) * (2 * c) +
          (s - c) * (-(s * (1 + a) - a * v - a ^ 2 * v) + (s + c) * (1 - a ^ 2))) / (2 * c) := by
      field_simp
      ring
    rw [e]
    positivity
  · rw [min_eq_left h1.le, min_eq_left h2.le]
    have e : a ^ 2 * v + (s - c) * (-(U - a ^ 2 * v) + (s + c) * (1 - a ^ 2)) / (2 * c) +
        (s + c) * (U - a ^ 2 * v - (s - c) * (1 - a ^ 2)) / (2 * c) = U := by
      field_simp
      ring
    rw [e]
    linarith
  · rw [min_eq_right h1.le, min_eq_right h2.le]
    simp only [zero_mul, zero_div, add_zero]
    linarith
  · linarith

/-! ## No combination of signs is missing -/

/-- If `U` and the momentum `m` of the neighbour are both not negative, the larger wave speed is not negative. -/
theorem not_neg {d m U : ℝ} (hd : 0 < d) (hU : 0 ≤ U) (hm : 0 ≤ m) : 0 < uRoe 1 U d m + cRoe 1 1 d := by
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  have : 0 ≤ uRoe 1 U d m := by rw [uRoe]; positivity
  linarith

/-- If both are not positive, the smaller wave speed is negative. -/
theorem not_pos {d m U : ℝ} (hd : 0 < d) (hU : U ≤ 0) (hm : m ≤ 0) : uRoe 1 U d m - cRoe 1 1 d < 0 := by
  have := not_neg hd (neg_nonneg.2 hU) (neg_nonneg.2 hm)
  have e : uRoe 1 (-U) d (-m) = -uRoe 1 U d m := by rw [uRoe, uRoe]; ring
  rw [e] at this
  linarith

/-- The smaller wave speed is never positive while the larger one is negative. -/
theorem not_crossed {d m U : ℝ} (hd : 0 < d) :
    ¬ (0 < uRoe 1 U d m - cRoe 1 1 d ∧ uRoe 1 U d m + cRoe 1 1 d < 0) := fun ⟨h1, h2⟩ => by
  have hc0 : 0 < cRoe 1 1 d := Real.sqrt_pos.2 (by linarith)
  linarith

/-- **Every state with nonzero wave speeds is in one of the 24 cases**, and never in a crossed one. `mid` and `nb` are signs of
`U` and `m`; if one of these is 0, either sign will do. -/
theorem wave_cases {d m U : ℝ} (hd : 0 < d) (right : Bool) {mid nb : Bool} (hU : 0 ≤ sg mid * U) (hm : 0 ≤ sg nb * m)
    (h1 : uRoe 1 U d m - cRoe 1 1 d ≠ 0) (h2 : uRoe 1 U d m + cRoe 1 1 d ≠ 0) :
    ∃ w, w.Holds (uRoe 1 U d m - cRoe 1 1 d) (uRoe 1 U d m + cRoe 1 1 d) ∧ w ≠ .crossed ∧ ⟨right, mid, nb, w⟩ ∈ cases := by
  have three : (∀ r a, (⟨r, a, a, .mixed⟩ : Case) ∈ cases) ∧ (∀ r a, (⟨r, a, !a, .mixed⟩ : Case) ∈ cases) ∧
      (∀ r a, (⟨r, a, !a, .neg⟩ : Case) ∈ cases) ∧ (∀ r a, (⟨r, a, !a, .pos⟩ : Case) ∈ cases) ∧
      (∀ r, (⟨r, true, true, .pos⟩ : Case) ∈ cases) ∧ (∀ r, (⟨r, false, false, .neg⟩ : Case) ∈ cases) := by decide
  obtain ⟨i1, i2, i3, i4, i5, i6⟩ := three
  have crossed := not_crossed (m := m) (U := U) hd
  rcases lt_or_gt_of_ne h1 with h1 | h1 <;> rcases lt_or_gt_of_ne h2 with h2 | h2
  · refine ⟨.neg, ⟨h1, h2⟩, by decide, ?_⟩
    cases mid <;> cases nb
    · exact i6 right
    · exact i3 right false
    · exact i3 right true
    · have := not_neg hd (by simpa [sg] using hU) (by simpa [sg] using hm)
      linarith
  · refine ⟨.mixed, ⟨h1, h2⟩, by decide, ?_⟩
    cases mid <;> cases nb
    · exact i1 right false
    · exact i2 right false
    · exact i2 right true
    · exact i1 right true
  · exact absurd ⟨h1, h2⟩ crossed
  · refine ⟨.pos, ⟨h1, h2⟩, by decide, ?_⟩
    cases mid <;> cases nb
    · have := not_pos hd (by simpa [sg] using hU) (by simpa [sg] using hm)
      linarith
    · exact i4 right false
    · exact i4 right true
    · exact i5 right

#print axioms right_of_passes
#print axioms left_of_passes
#print axioms wave_cases
end OneStep
