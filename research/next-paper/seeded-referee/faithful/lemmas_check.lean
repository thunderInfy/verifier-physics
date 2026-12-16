import PhysVerify.Scheme
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000

theorem conserves_lift (D : ℝ → Prop) (g : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ) :
    Scheme.Conserves D g ↔
      Scheme.Conserves (fun q : Fin 1 → ℝ => D (q 0))
        (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => g (qm2 0) (qm1 0) (q0 0) (qp1 0) (qp2 0)) := by
  constructor
  · intro h n u hu
    exact h n (fun i => u i 0) hu
  · intro h n u hu
    exact h n (fun i _ => u i) hu

theorem fin1_state_unlift (P : (Fin 1 → ℝ) → Prop) :
    (∀ q : Fin 1 → ℝ, (fun _ : Fin 1 → ℝ => True) q → P q) ↔ ∀ u : ℝ, P (fun _ => u) := by
  constructor
  · intro h u
    exact h _ trivial
  · intro h q _
    have hq : (fun _ : Fin 1 => q 0) = q := funext fun i => by rw [Subsingleton.elim i 0]
    exact hq ▸ h (q 0)

theorem courant_rescale (a : ℝ) (ha : a ≠ 0) (P : ℝ → Prop) : (∀ nu : ℝ, P nu) ↔ ∀ lam : ℝ, P (a * lam) := by
  constructor
  · intro h lam
    exact h _
  · intro h nu
    have e : a * (nu / a) = nu := by field_simp
    have := h (nu / a)
    rw [e] at this
    exact this

theorem abs_min (x y : ℝ) : ((x + y) - |x - y|) / (2 : ℝ) = min x y := by
  rcases le_total x y with h | h
  · rw [min_eq_left h, abs_of_nonpos (by linarith)]; ring
  · rw [min_eq_right h, abs_of_nonneg (by linarith)]; ring

theorem abs_max (x y : ℝ) : ((x + y) + |x - y|) / (2 : ℝ) = max x y := by
  rcases le_total x y with h | h
  · rw [max_eq_right h, abs_of_nonpos (by linarith)]; ring
  · rw [max_eq_left h, abs_of_nonneg (by linarith)]; ring


-- Seeded-referee faithful items, RULES.md section 5: every name the Lean proof route uses, checked once against
-- the harness header above (leanrun.py: same import, same opens, same preamble at HEARTBEATS = 4000000).
-- Names only: no base, no rewrite, no obligation of rewrite.py. A missing lemma is an error at its #check; a
-- missing or renamed tactic is an error in its example.

-- Part A. Lemmas (#check @name prints the constant each name resolves to under the opens above).

-- F3
#check @forall_const
#check @exists_const
-- F3, F4, F6 (`exact Iff.rfl`)
#check @Iff.rfl
-- F1 (L)
#check @Real.sqrt_sq_eq_abs
#check @Real.sqrt_mul_self_eq_abs
#check @abs_eq_max_neg
-- F1 (B adds max_comm), F2 (L and B)
#check @min_comm
#check @max_comm
-- F2 (D, by rw only)
#check @max_min_distrib_left
#check @min_max_distrib_left
#check @max_min_distrib_right
#check @min_max_distrib_right
-- F2 (B)
#check @min_def
#check @max_def
-- F5
#check @and_comm
#check @and_left_comm
#check @and_assoc
#check @or_comm
#check @or_left_comm
#check @or_assoc
-- F6
#check @not_lt
#check @not_le
#check @gt_iff_lt
#check @ge_iff_le
-- EQ / EQ_SQRT (harness leaf batteries, structure.py), named in F1's and F2's B
#check @abs_min
#check @abs_max
#check @sub_self
#check @add_zero
#check @zero_add
#check @mul_zero
#check @zero_div
#check @max_self
#check @min_self
#check @abs_abs
-- heads the rewrite texts write (RULES.md section 2)
#check @Real.sqrt
#check @abs
#check @min
#check @max
#check @Min.min
#check @Max.max

-- Part B. Tactics, one trivial example each.

example (a b : ℝ) : ¬ (a < b) ↔ b ≤ a := by simp only [not_lt]                           -- simp only [..]
example : (fun x : ℝ => x) 1 = 1 := by simp only []                                       -- simp only []
example (p : Prop) (h : p) : p := by exact h                                              -- exact
example (a b : ℝ) : max a b = max b a := by rw [max_comm]                                 -- rw
example (a b c : ℝ) : min (max c a) (max c b) = max c (min a b) := by
  rw [← max_min_distrib_left]                                                             -- rw [← ..]
example : ∀ a : ℝ, a = a := by intros; rfl                                                -- intros
example : ∀ a : ℝ, a = a := by intro a; rfl                                               -- intro
example (p q : Prop) (hp : p) (hq : q) : p ∧ q := by
  constructor                                                                             -- constructor
  exact hp
  exact hq
example (p q : Prop) : (p ∧ q) ↔ (q ∧ p) := by constructor <;> intro h <;> aesop          -- <;>, aesop
example (p q : Prop) : (p ∨ q) ↔ (q ∨ p) := by tauto                                      -- tauto
example (a b : ℝ) (h : ¬ (a < b)) : b ≤ a := by push_neg at h; exact h                    -- push_neg
example (a b : ℝ) : min a b ≤ a := by
  simp only [min_def]; split_ifs <;> first | rfl | linarith                               -- split_ifs, first
example (a b : ℝ) (h : a < b) : a ≤ b := by linarith                                      -- linarith
example : True := by exact True.intro; done                                               -- done
example (a : ℝ) : a = a := by rfl                                                         -- rfl
example (a : ℝ) : a = a := by
  have h : a = a := rfl                                                                   -- have
  exact h
-- the leaf batteries EQ / EQ_SQRT
example (a b : ℝ) : (a + b) ^ 2 = a ^ 2 + 2 * a * b + b ^ 2 := by ring1                    -- ring1
example (a : ℝ) (h : a ≠ 0) : a / a = 1 := by field_simp                                  -- field_simp
example (a : ℝ) : a + a = 2 * a := by ring_nf                                             -- ring_nf
example (p : Prop) (h : p) : p := by simp_all                                             -- simp_all
example : (2 : ℝ) + 2 = 4 := by norm_num                                                  -- norm_num
example (a b : ℝ) (h : a = b) : b = a := by subst_vars; rfl                               -- subst_vars
example (a : ℝ) : a + 0 = a := by simp                                                    -- simp

-- Part C. The route's own shapes, on toy statements (not study bases or rewrites): the section 5 proof text for
-- each family with its L, B and D spelled out, so the combinator syntax (first | .., (..; done), have .. := (by ..))
-- is parsed and elaborated once. The first alternative that closes the goal ends the `first`.

-- F3
example : (∀ (z : ℝ), ∀ (x : ℝ), 0 ≤ x ^ 2) ↔ (∀ (x : ℝ), 0 ≤ x ^ 2) := by
  first | exact Iff.rfl | (simp only [forall_const, exists_const]; done) | (constructor <;> intro h <;> aesop)
-- F3 (forcing the third alternative: the first two cannot close an ∃ with a vacuous binder on one side only)
example : (∃ (z : ℝ), ∃ (x : ℝ), x = 0) ↔ (∃ (x : ℝ), x = 0) := by
  first | exact Iff.rfl | (constructor <;> intro h <;> aesop)
-- F4
example : (∀ (x : ℝ), (fun (y : ℝ) => y + 1) x ≤ x + 2) ↔ (∀ (x : ℝ), x + 1 ≤ x + 2) := by
  first | exact Iff.rfl | (simp only []; done)
-- F1 (abs -> sqrt), B = first | (simp only [L]; done) | (simp only [L, max_comm]; done) | (EQ_SQRT)
example : (∀ (y : ℝ), |y| ≤ 1) ↔ (∀ (y : ℝ), Real.sqrt (y ^ 2) ≤ 1) := by
  first | (have site : ∀ (y : ℝ), (|y|) = (Real.sqrt (y ^ 2)) := (by intros; first | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg]; done) | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg, max_comm]; done) | (first | (simp only [Real.sqrt_sq_eq_abs, abs_min, abs_max] <;> first | rfl | ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, min_self, abs_abs]; ring1) | (simp; done) | (simp; ring1)) | rfl | ring1 | (field_simp; ring1) | (field_simp; done) | (ring_nf; done) | (ring_nf; field_simp; ring1) | (simp_all; done) | (simp_all; ring1) | (norm_num; done) | (norm_num; ring1) | (subst_vars; ring1) | (subst_vars; norm_num; done))); simp only [site]; done) | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg]; done)
-- F1 (max (-x) x -> sqrt (x * x)), which needs max_comm inside B
example : (∀ (y : ℝ), max (-y) y ≤ 1) ↔ (∀ (y : ℝ), Real.sqrt (y * y) ≤ 1) := by
  first | (have site : ∀ (y : ℝ), (max (-y) y) = (Real.sqrt (y * y)) := (by intros; first | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg]; done) | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg, max_comm]; done) | (first | (simp only [Real.sqrt_sq_eq_abs, abs_min, abs_max] <;> first | rfl | ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, min_self, abs_abs]; ring1) | (simp; done) | (simp; ring1)) | rfl | ring1 | (field_simp; ring1) | (field_simp; done) | (ring_nf; done) | (ring_nf; field_simp; ring1) | (simp_all; done) | (simp_all; ring1) | (norm_num; done) | (norm_num; ring1) | (subst_vars; ring1) | (subst_vars; norm_num; done))); simp only [site]; done) | (simp only [Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg]; done)
-- F2 (distrib), B with D in the section 5 order; EQ written out last
example : (∀ (a b c : ℝ), max c (min a b) ≤ 5) ↔ (∀ (a b c : ℝ), min (max c a) (max c b) ≤ 5) := by
  first | (have site : ∀ (a : ℝ) (b : ℝ) (c : ℝ), (max c (min a b)) = (min (max c a) (max c b)) := (by intros; first | exact min_comm _ _ | exact max_comm _ _ | (rw [max_min_distrib_left]; done) | (rw [← max_min_distrib_left]; done) | (rw [min_max_distrib_left]; done) | (rw [← min_max_distrib_left]; done) | (rw [max_min_distrib_right]; done) | (rw [← max_min_distrib_right]; done) | (rw [min_max_distrib_right]; done) | (rw [← min_max_distrib_right]; done) | (simp only [min_comm, max_comm]; done) | (simp only [min_def, max_def]; split_ifs <;> first | rfl | linarith) | (first | rfl | ring1 | (field_simp; ring1) | (field_simp; done) | (ring_nf; done) | (ring_nf; field_simp; ring1) | (simp_all; done) | (simp_all; ring1) | (norm_num; done) | (norm_num; ring1) | (subst_vars; ring1) | (subst_vars; norm_num; done) | (simp only [Real.sqrt_sq_eq_abs, abs_min, abs_max] <;> first | rfl | ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, min_self, abs_abs]; ring1) | (simp; done) | (simp; ring1)))); simp only [site]; done) | (simp only [min_comm, max_comm]; done)
-- F2 (collect, shared argument second): reached through `rw [← max_min_distrib_right]`
example : (∀ (a b c : ℝ), min (max a c) (max b c) ≤ 5) ↔ (∀ (a b c : ℝ), max (min a b) c ≤ 5) := by
  first | (have site : ∀ (a : ℝ) (b : ℝ) (c : ℝ), (min (max a c) (max b c)) = (max (min a b) c) := (by intros; first | exact min_comm _ _ | exact max_comm _ _ | (rw [max_min_distrib_left]; done) | (rw [← max_min_distrib_left]; done) | (rw [min_max_distrib_left]; done) | (rw [← min_max_distrib_left]; done) | (rw [max_min_distrib_right]; done) | (rw [← max_min_distrib_right]; done) | (rw [min_max_distrib_right]; done) | (rw [← min_max_distrib_right]; done) | (simp only [min_comm, max_comm]; done) | (simp only [min_def, max_def]; split_ifs <;> first | rfl | linarith)); simp only [site]; done) | (simp only [min_comm, max_comm]; done)
-- F5 (and)
example : (∀ (x : ℝ), 0 < x ∧ x < 1 → x ≤ 1) ↔ (∀ (x : ℝ), x < 1 ∧ 0 < x → x ≤ 1) := by
  first | (have site : ∀ (x : ℝ), (0 < x ∧ x < 1) ↔ (x < 1 ∧ 0 < x) := (by intros; first | (simp only [and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc]; done) | tauto); simp only [site]; done) | (simp only [and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc]; done)
-- F5 (premises), whose B reaches tauto
example : (∀ (x : ℝ), 0 < x → x < 1 → x ≤ 1) ↔ (∀ (x : ℝ), x < 1 → 0 < x → x ≤ 1) := by
  first | (have site : ∀ (x : ℝ), (0 < x → x < 1 → x ≤ 1) ↔ (x < 1 → 0 < x → x ≤ 1) := (by intros; first | (simp only [and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc]; done) | tauto); simp only [site]; done) | (simp only [and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc]; done)
-- F6 (negate)
example : (∀ (x : ℝ), x ≤ 1) ↔ (∀ (x : ℝ), ¬ (1 < x)) := by
  first | (have site : ∀ (x : ℝ), (x ≤ 1) ↔ (¬ (1 < x)) := (by intros; first | (simp only [not_lt, not_le, gt_iff_lt, ge_iff_le]; done) | (push_neg; exact Iff.rfl)); simp only [site]; done) | (simp only [not_lt, not_le, gt_iff_lt, ge_iff_le]; done)
-- F6, B's second alternative alone (push_neg; exact Iff.rfl)
example (x : ℝ) : (¬ (x > 1)) ↔ (x ≤ 1) := by
  push_neg; exact Iff.rfl
