/-
N rounded steps, by induction from the one-step theorem of StepBoundFamily.lean, for every program of the family.

`run_sound`: if `Cert.checkIter` and `Cert.checkStep` return `true`, and a run of N <= c.N rounded steps starts in the
windows with H <= 2 E, then after n steps H has changed by at most n c u E, u = 2^-53, for every n <= N. Every state has
H <= 2 E (1 + 2^-10) and the parameters of the start, and every check of the N steps holds: that no step overflows is a
conclusion. The start needs H <= 2 E. The gap to 2 E (1 + 2^-10) is what the N steps may use.

`run_exists`: from every start there is a run, if every literal of the text of `D` is a quotient of two doubles.
So `run_sound` does not speak of nothing.

The induction uses `step_sound`, `steps_margin` and one more fact, `energy_nonneg`: H >= 0 in the windows. Without it
H <= 2 E does not give H <= 2 E (1 + 2^-10), because the one-step theorem does not say that E >= 0.

This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-- The energy is not negative in the windows: `checkStep` asks for coefficients that are at least 0 there. -/
theorem energy_nonneg {P : Pot} {J : ℕ} {c : Cert} (hs : c.checkStep P J = true) {env : ℕ → ℝ} (hbox : c.InBox env) :
    0 ≤ P.H env := by
  unfold Cert.checkStep at hs
  split at hs
  swap
  · simp at hs
  next b₁ b₂ b₃ _ e₁ e₂ e₃ _ =>
  obtain ⟨⟨-, -, l₁, l₂, l₃, -⟩, -⟩ := of_decide_eq_true hs
  have l₁ : 0 ≤ val b₁.lo := by rw [← cast_valQ]; exact_mod_cast l₁
  have l₂ : 0 ≤ val b₂.lo := by rw [← cast_valQ]; exact_mod_cast l₂
  have l₃ : 0 ≤ val b₃.lo := by rw [← cast_valQ]; exact_mod_cast l₃
  have hB := fun i b h => And.intro (hbox.within i b h).1 (hbox.within i b h).2.1
  have n₁ := l₁.trans (evalB_range hB _ e₁).1
  have n₂ := l₂.trans (evalB_range hB _ e₂).1
  have n₃ := l₃.trans (evalB_range hB _ e₃).1
  have := mul_self_nonneg (env 0)
  unfold Pot.H famH famV
  positivity

/-- **N rounded steps.** -/
theorem run_sound {P : Pot} {J : ℕ} {c : Cert} (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ c.N) (hbox : c.InBox (z 0)) (hH : P.H (z 0) ≤ 2 * c.E)
    (r : ∀ n < N, RExec (prog P.D J) (z n) (z (n + 1)) (tr n)) :
    (∀ n ≤ N, |P.H (z n) - P.H (z 0)| ≤ n * (c.c * u * c.E) ∧ P.H (z n) ≤ 2 * c.E * (1 + 1 / 2 ^ 10) ∧
      c.InBox (z n) ∧ z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4) ∧
    ∀ n < N, AllOk (tr n) := by
  have hE : (0 : ℝ) ≤ c.E := by linarith [energy_nonneg hs hbox]
  have hm := steps_margin hs
  have key : ∀ n ≤ N, |P.H (z n) - P.H (z 0)| ≤ n * (c.c * u * c.E) ∧ P.H (z n) ≤ 2 * c.E * (1 + 1 / 2 ^ 10) ∧
      c.InBox (z n) ∧ z n 2 = z 0 2 ∧ z n 3 = z 0 3 ∧ z n 4 = z 0 4 := by
    intro n
    induction n with
    | zero => exact fun _ => ⟨by simp, by linarith, hbox, rfl, rfl, rfl⟩
    | succ n ih =>
      intro hn
      obtain ⟨d, b, x, k₂, k₃, k₄⟩ := ih (by omega)
      obtain ⟨s, -, j₂, j₃, j₄⟩ := step_sound hi hs x b (r n (by omega))
      have hpos := (abs_nonneg _).trans s
      have d' : |P.H (z (n + 1)) - P.H (z 0)| ≤ (n + 1 : ℕ) * (c.c * u * c.E) := by
        refine (abs_sub_le _ (P.H (z n)) _).trans ((add_le_add s d).trans (le_of_eq ?_))
        push_cast; ring
      have hle : ((n + 1 : ℕ) : ℝ) * (c.c * u * c.E) ≤ c.N * (c.c * u * c.E) :=
        mul_le_mul_of_nonneg_right (by exact_mod_cast hn.trans hN) hpos
      exact ⟨d', by linarith [(abs_le.mp d').2], by unfold Cert.InBox; rwa [j₂, j₃, j₄],
        j₂.trans k₂, j₃.trans k₃, j₄.trans k₄⟩
  exact ⟨key, fun n hn => (step_sound hi hs (key n hn.le).2.2.1 (key n hn.le).2.1 (r n hn)).2.1⟩

/-- **The same, relative to the energy 2 E of the window**: the change after n <= N steps is at most 2^-10 of it. -/
theorem run_relative {P : Pot} {J : ℕ} {c : Cert} (hi : c.checkIter P = true) (hs : c.checkStep P J = true)
    {z : ℕ → ℕ → ℝ} {tr : ℕ → List Check} {N : ℕ} (hN : N ≤ c.N) (hbox : c.InBox (z 0)) (hH : P.H (z 0) ≤ 2 * c.E)
    (r : ∀ n < N, RExec (prog P.D J) (z n) (z (n + 1)) (tr n)) :
    ∀ n ≤ N, |P.H (z n) - P.H (z 0)| ≤ 1 / 2 ^ 10 * (2 * c.E) := by
  intro n hn
  have h := ((run_sound hi hs hN hbox hH r).1 n hn).1
  have hm := steps_margin hs
  have hE : (0 : ℝ) ≤ c.E := by linarith [energy_nonneg hs hbox]
  rcases le_total 0 (c.c * u * c.E : ℝ) with hp | hp
  · have : (n : ℝ) * (c.c * u * c.E) ≤ c.N * (c.c * u * c.E) :=
      mul_le_mul_of_nonneg_right (by exact_mod_cast hn.trans hN) hp
    linarith
  · have := mul_nonpos_of_nonneg_of_nonpos (Nat.cast_nonneg (α := ℝ) n) hp
    have : (0 : ℝ) ≤ 1 / 2 ^ 10 * (2 * c.E) := by positivity
    linarith

/-- A literal whose numerator and denominator are integers below 2^53 is a quotient of two doubles. -/
lemma roundable_lit {q : ℚ} (h : |q.num| < 2 ^ 53 ∧ |(q.den : ℤ)| < 2 ^ 53) : (Expr.lit q).Roundable :=
  ⟨intCast_mem_F64 h.1, by simpa using intCast_mem_F64 h.2⟩

/-- **Runs exist**, from every start and for any number of steps. -/
theorem run_exists {D : Expr} (hD : D.Roundable) (J : ℕ) (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ n, RExec (prog D J) (z n) (z (n + 1)) (tr n) := by
  refine RExec.exists_run (prog D J) (fun s hs => ?_) env
  have hs' : s ∈ initStep ∨ s ∈ iter D ∨ s ∈ finalStep := by
    simp only [prog, List.mem_append, List.mem_flatten, List.mem_replicate] at hs
    rcases hs with (hs | ⟨l, ⟨-, rfl⟩, hs⟩) | hs
    · exact Or.inl hs
    · exact Or.inr (Or.inl hs)
    · exact Or.inr (Or.inr hs)
  simp only [initStep, iter, finalStep, List.mem_cons, List.not_mem_nil, or_false] at hs'
  rcases hs' with rfl | (rfl | rfl) | (rfl | rfl)
  · trivial
  · exact ⟨trivial, trivial, trivial⟩
  · exact ⟨trivial, ⟨roundable_lit (by decide +kernel), trivial⟩, hD⟩
  · exact ⟨trivial, trivial, trivial⟩
  · exact ⟨⟨roundable_lit (by decide +kernel), trivial⟩, trivial⟩

/-- A start with q = 0 and h = 1/8. All other variables are 1. -/
noncomputable def startAt (p : ℝ) : ℕ → ℝ
  | 0 => 0
  | 1 => p
  | 2 => 1 / 8
  | _ => 1

end PhysVerify.LagrangianToCode.StepBound
