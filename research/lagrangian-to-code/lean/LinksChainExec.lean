/-
`chainProg n D J` in exact arithmetic: J iterates of the discrete-gradient map `Gs` from m = p, then q' = q + h m and
p' = 2 m - p, for every n >= 1 and every J. No bound and no certificate here.

This file has no `import` lines: check_links_chain.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound.Links

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-! ### Loops -/

lemma exec_append (a b : Prog) (env : ℕ → ℝ) : exec (a ++ b) env = exec b (exec a env) := by
  induction a generalizing env with
  | nil => rfl
  | cons s a ih => obtain ⟨x, e⟩ := s; simp only [List.cons_append, exec_cons, ih]

lemma eval_rename (σ : ℕ → ℕ) (env : ℕ → ℝ) (e : Expr) : (rename σ e).eval env = e.eval fun i => env (σ i) := by
  induction e <;> simp_all [rename, Expr.eval]

/-- A loop whose turns do not read what earlier turns wrote: each variable gets the value of its expression at the start. -/
lemma exec_loop (k : ℕ) (x : ℕ → ℕ) (e : ℕ → Expr) (env : ℕ → ℝ) (hx : ∀ i < k, ∀ j < i, x j ≠ x i)
    (hv : ∀ i < k, ∀ j < i, x j ∉ (e i).vars) :
    (∀ i < k, exec (loop k x e) env (x i) = (e i).eval env) ∧
      ∀ a, (∀ i < k, a ≠ x i) → exec (loop k x e) env a = env a := by
  induction k with
  | zero => exact ⟨fun i hi => absurd hi (Nat.not_lt_zero i), fun a _ => rfl⟩
  | succ k ih =>
    obtain ⟨v, o⟩ := ih (fun i hi => hx i (by omega)) (fun i hi => hv i (by omega))
    have split : loop (k + 1) x e = loop k x e ++ [(x k, e k)] := by
      simp only [loop, List.range_succ, List.map_append, List.map_cons, List.map_nil]
    have ek : (e k).eval (exec (loop k x e) env) = (e k).eval env :=
      eval_congr _ fun j hj => o j fun i hi h => hv k (by omega) i hi (h ▸ hj)
    rw [split, exec_append, exec_cons, exec_nil, ek]
    refine ⟨fun i hi => ?_, fun a ha => ?_⟩
    · rcases Nat.lt_succ_iff_lt_or_eq.mp hi with h | rfl
      · rw [Function.update_of_ne (hx k (by omega) i h), v i h]
      · rw [Function.update_self]
    · rw [Function.update_of_ne (ha k (by omega)), o a fun i hi => ha i (by omega)]

/-! ### The bond lengths and the map read only the entries below n -/

lemma str_congr {n : ℕ} {x y : ℕ → ℝ} (h : ∀ i < n, x i = y i) {b : ℕ} (hb : b ≤ n) : str n x b = str n y b := by
  unfold str
  congr 1
  · split_ifs with c
    · exact h b c
    · rfl
  · split_ifs with c
    · exact h (b - 1) (by omega)
    · rfl

lemma Gs_congr (S : Springs) {n : ℕ} {h : ℝ} {q q' p p' m m' : ℕ → ℝ} (hq : ∀ i < n, q i = q' i) (hp : ∀ i < n, p i = p' i)
    (hm : ∀ i < n, m i = m' i) {i : ℕ} (hi : i < n) : Gs S n h q p m i = Gs S n h q' p' m' i := by
  have hy : ∀ i < n, q i + h * m i = q' i + h * m' i := fun i hi => by rw [hq i hi, hm i hi]
  unfold Gs
  rw [hp i hi, str_congr hq hi.le, str_congr hy hi.le, str_congr hq (b := i + 1) hi, str_congr hy (b := i + 1) hi]

lemma eval_stretchE {n : ℕ} (hn : 1 ≤ n) (x : ℕ → ℕ) (env : ℕ → ℝ) {b : ℕ} (hb : b ≤ n) :
    (stretchE n x b).eval env = str n (fun i => env (x i)) b := by
  unfold stretchE str
  rcases Nat.eq_zero_or_pos b with rfl | h0
  · simp [Expr.eval, show 0 < n by omega]
  rcases hb.lt_or_eq with h | rfl
  · simp [Expr.eval, h0.ne', h.ne, h, h0]
  · simp [Expr.eval, h0.ne', h0]

/-! ### One round -/

/-- One round of the iteration. It keeps q, p, h and the bond lengths r. -/
theorem exec_chainIter {n : ℕ} (hn : 1 ≤ n) (S : Springs) (env : ℕ → ℝ) (hr : ∀ b ≤ n, env (rV n b) = str n env b) :
    (∀ i < n, exec (chainIter n S.D) env (mV n i) = Gs S n (env (2 * n)) env (mom n env) (fun i => env (mV n i)) i) ∧
      ∀ a, a < 2 * n + 1 ∨ 4 * n + 1 ≤ a ∧ a < 5 * n + 2 → exec (chainIter n S.D) env a = env a := by
  have hvar : ∀ b, ∀ a ∈ (rename (springVar n b) S.D).vars, a = rV n b ∨ a = sV n b := fun b a ha => by
    rw [rename_vars, List.mem_map] at ha
    obtain ⟨k, hk, rfl⟩ := ha
    rcases S.reads k hk with rfl | rfl <;> simp [springVar]
  unfold chainIter
  rw [exec_append, exec_append, exec_append]
  obtain ⟨v₁, k₁⟩ := exec_loop n (yV n) (fun i => .add (.var i) (.mul (.var (2 * n)) (.var (mV n i)))) env
    (by simp only [yV]; omega) (by simp only [yV, mV, vars, List.mem_append, List.mem_singleton]; omega)
  set e₁ := exec (loop n (yV n) _) env
  obtain ⟨v₂, k₂⟩ := exec_loop (n + 1) (sV n) (stretchE n (yV n)) e₁ (by simp only [sV]; omega)
    (fun b hb j hj hv => by
      obtain ⟨i, hi, hEq⟩ := stretchE_vars hn (by omega) hv
      simp only [sV, yV] at hEq; omega)
  set e₂ := exec (loop (n + 1) (sV n) _) e₁
  obtain ⟨v₃, k₃⟩ := exec_loop (n + 1) (dV n) (fun b => rename (springVar n b) S.D) e₂ (by simp only [dV]; omega)
    (fun b hb j hj hv => by have := hvar b _ hv; simp only [rV, sV, dV] at this; omega)
  set e₃ := exec (loop (n + 1) (dV n) _) e₂
  obtain ⟨v₄, k₄⟩ := exec_loop n (mV n) (fun i => .sub (.var (n + i)) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var (2 * n)))
    (.sub (.var (dV n i)) (.var (dV n (i + 1)))))) e₃ (by simp only [mV]; omega)
    (by simp only [dV, mV, vars, List.mem_append, List.mem_singleton, List.not_mem_nil, false_or]; omega)
  simp only [yV] at k₁
  simp only [sV] at k₂
  simp only [dV] at k₃
  simp only [mV] at k₄
  have keep : ∀ a, a < 2 * n + 1 ∨ 4 * n + 1 ≤ a ∧ a < 5 * n + 2 → e₃ a = env a := fun a ha => by
    rw [k₃ a (by omega), k₂ a (by omega), k₁ a (by omega)]
  have hs : ∀ b ≤ n, e₂ (sV n b) = str n (fun i => env i + env (2 * n) * env (mV n i)) b := fun b hb => by
    rw [v₂ b (by omega), eval_stretchE hn _ _ hb]
    refine str_congr (fun i hi => ?_) hb
    rw [v₁ i hi]; rfl
  have hd : ∀ b ≤ n, e₃ (dV n b) = famD (S.a₁ : ℝ) S.a₂ S.a₃ (str n env b)
      (str n (fun i => env i + env (2 * n) * env (mV n i)) b) := fun b hb => by
    rw [v₃ b (by omega), eval_rename, ← S.hD]
    refine eval_congr _ fun k hk => ?_
    rcases S.reads k hk with rfl | rfl
    · simp only [springVar, springEnv, if_true]
      rw [k₂ _ (by simp only [rV]; omega), k₁ _ (by simp only [rV]; omega), hr b hb]
    · simp only [springVar, springEnv]
      exact hs b hb
  refine ⟨fun i hi => ?_, fun a ha => by rw [k₄ a (by omega), keep a ha]⟩
  rw [v₄ i hi]
  simp only [Expr.eval]
  rw [keep _ (by omega), keep _ (by omega), hd i hi.le, hd (i + 1) hi]
  unfold Gs mom
  push_cast; ring

/-! ### The program -/

/-- The iterates in exact arithmetic, from m = p. -/
noncomputable def iterate (S : Springs) (n : ℕ) (h : ℝ) (q p : ℕ → ℝ) (j : ℕ) : ℕ → ℝ := (Gs S n h q p)^[j] p

lemma exec_rounds {n : ℕ} (hn : 1 ≤ n) (S : Springs) (env : ℕ → ℝ) (hr : ∀ b ≤ n, env (rV n b) = str n env b)
    (hm : ∀ i < n, env (mV n i) = env (n + i)) (J : ℕ) :
    (∀ i < n, exec (List.replicate J (chainIter n S.D)).flatten env (mV n i)
        = iterate S n (env (2 * n)) env (mom n env) J i) ∧
      ∀ a, a < 2 * n + 1 ∨ 4 * n + 1 ≤ a ∧ a < 5 * n + 2 →
        exec (List.replicate J (chainIter n S.D)).flatten env a = env a := by
  induction J with
  | zero => exact ⟨fun i hi => hm i hi, fun a _ => rfl⟩
  | succ J ih =>
    obtain ⟨v, k⟩ := ih
    rw [List.replicate_succ', List.flatten_append, List.flatten_singleton, exec_append]
    set e := exec (List.replicate J (chainIter n S.D)).flatten env
    have q : ∀ i < n, e i = env i := fun i hi => k i (by omega)
    obtain ⟨v', k'⟩ := exec_chainIter hn S e fun b hb => by
      rw [k _ (by simp only [rV]; omega), hr b hb]; exact (str_congr q hb).symm
    refine ⟨fun i hi => ?_, fun a ha => by rw [k' a ha, k a ha]⟩
    rw [v' i hi, k (2 * n) (by omega), iterate, Function.iterate_succ_apply']
    exact Gs_congr S q (fun i hi => k (n + i) (by omega)) v hi

lemma iterate_congr (S : Springs) {n : ℕ} {h : ℝ} {q q' p p' : ℕ → ℝ} (hq : ∀ i < n, q i = q' i)
    (hp : ∀ i < n, p i = p' i) (J : ℕ) : ∀ i < n, iterate S n h q p J i = iterate S n h q' p' J i := by
  induction J with
  | zero => exact hp
  | succ J ih =>
    intro i hi
    rw [iterate, iterate, Function.iterate_succ_apply', Function.iterate_succ_apply']
    exact Gs_congr S hq hp ih hi

/-- **The program in exact arithmetic**, for every n >= 1 and every J. -/
theorem exec_chainProg {n : ℕ} (hn : 1 ≤ n) (S : Springs) (J : ℕ) (env : ℕ → ℝ) :
    (∀ i < n, exec (chainProg n S.D J) env i
        = env i + env (2 * n) * iterate S n (env (2 * n)) env (mom n env) J i) ∧
      (∀ i < n, exec (chainProg n S.D J) env (n + i)
        = 2 * iterate S n (env (2 * n)) env (mom n env) J i - env (n + i)) ∧
      exec (chainProg n S.D J) env (2 * n) = env (2 * n) := by
  unfold chainProg
  rw [exec_append, exec_append, exec_append, exec_append]
  obtain ⟨v₁, k₁⟩ := exec_loop (n + 1) (rV n) (stretchE n id) env (by simp only [rV]; omega)
    (fun b hb j hj hv => by
      obtain ⟨i, hi, hEq⟩ := stretchE_vars hn (by omega) hv
      simp only [rV, id] at hEq; omega)
  set e₁ := exec (loop (n + 1) (rV n) _) env
  obtain ⟨v₂, k₂⟩ := exec_loop n (mV n) (fun i => .var (n + i)) e₁ (by simp only [mV]; omega)
    (by simp only [mV, vars, List.mem_singleton]; omega)
  set e₂ := exec (loop n (mV n) _) e₁
  simp only [rV] at k₁
  simp only [mV] at k₂
  have low : ∀ a < 2 * n + 1, e₂ a = env a := fun a ha => by rw [k₂ a (by omega), k₁ a (by omega)]
  obtain ⟨v₃, k₃⟩ := exec_rounds hn S e₂
    (fun b hb => by
      rw [k₂ _ (by simp only [rV]; omega), v₁ b (by omega), eval_stretchE hn _ _ hb]
      exact str_congr (fun i hi => (low i (by omega)).symm) hb)
    (fun i hi => by rw [v₂ i hi, k₂ (n + i) (by omega)]; rfl) J
  set e₃ := exec (List.replicate J (chainIter n S.D)).flatten e₂
  have same : ∀ i < n, iterate S n (e₂ (2 * n)) e₂ (mom n e₂) J i = iterate S n (env (2 * n)) env (mom n env) J i := by
    rw [low (2 * n) (by omega)]
    exact iterate_congr S (fun i hi => low i (by omega)) (fun i hi => low (n + i) (by omega)) J
  obtain ⟨v₄, k₄⟩ := exec_loop n id (fun i => .add (.var i) (.mul (.var (2 * n)) (.var (mV n i)))) e₃
    (by simp only [id]; omega) (by simp only [id, mV, vars, List.mem_append, List.mem_singleton]; omega)
  set e₄ := exec (loop n id _) e₃
  obtain ⟨v₅, k₅⟩ := exec_loop n (fun i => n + i) (fun i => .sub (.mul (.lit (2 : ℚ)) (.var (mV n i))) (.var (n + i))) e₄
    (by beta_reduce; omega) (by simp only [mV, vars, List.mem_append, List.mem_singleton, List.not_mem_nil, false_or]; omega)
  simp only [id] at v₄ k₄
  refine ⟨fun i hi => ?_, fun i hi => ?_, ?_⟩
  · rw [k₅ i (by omega), v₄ i hi]
    simp only [Expr.eval]
    rw [k₃ i (by omega), k₃ (2 * n) (by omega), v₃ i hi, same i hi, low i (by omega), low (2 * n) (by omega)]
  · rw [v₅ i hi]
    simp only [Expr.eval]
    rw [k₄ (mV n i) (by simp only [mV]; omega), k₄ (n + i) (by omega), v₃ i hi, same i hi, k₃ (n + i) (by omega),
      low (n + i) (by omega)]
    push_cast; ring
  · rw [k₅ (2 * n) (by omega), k₄ (2 * n) (by omega), k₃ (2 * n) (by omega), low (2 * n) (by omega)]

/-- With a slope that takes no junk value, the program takes none. -/
lemma execOK_of_forall {P : Prog} (hP : ∀ s ∈ P, ∀ env, s.2.physOK env) (env : ℕ → ℝ) : ExecOK P env := by
  induction P generalizing env with
  | nil => trivial
  | cons s P ih =>
    obtain ⟨x, e⟩ := s
    exact ⟨hP _ List.mem_cons_self env, ih (fun s hs => hP s (List.mem_cons_of_mem _ hs)) _⟩

lemma physOK_rename (σ : ℕ → ℕ) (e : Expr) (env : ℕ → ℝ) : (rename σ e).physOK env ↔ e.physOK fun i => env (σ i) := by
  induction e with
  | app g a ih => cases g <;> simp_all [rename, physOK, eval_rename]
  | _ => simp_all [rename, physOK, eval_rename]

lemma stretchE_physOK (n : ℕ) (x : ℕ → ℕ) (b : ℕ) (env : ℕ → ℝ) : (stretchE n x b).physOK env := by
  unfold stretchE; split_ifs <;> simp [physOK]

theorem execOK_chainProg (n J : ℕ) {D : Expr} (hD : ∀ env, D.physOK env) (env : ℕ → ℝ) : ExecOK (chainProg n D J) env := by
  refine execOK_of_forall (fun s hs => ?_) env
  have iter : ∀ s ∈ chainIter n D, ∀ env, s.2.physOK env := fun s hs env => by
    simp only [chainIter, loop, List.mem_append, List.mem_map] at hs
    rcases hs with ((⟨i, -, rfl⟩ | ⟨i, -, rfl⟩) | ⟨i, -, rfl⟩) | ⟨i, -, rfl⟩
    · simp [physOK]
    · exact stretchE_physOK _ _ _ _
    · exact (physOK_rename _ _ _).2 (hD _)
    · simp [physOK]
  simp only [chainProg, List.mem_append, List.mem_flatten, List.mem_replicate] at hs
  rcases hs with (((hs | hs) | ⟨l, ⟨-, rfl⟩, hs⟩) | hs) | hs
  · simp only [loop, List.mem_map] at hs
    obtain ⟨i, -, rfl⟩ := hs
    exact stretchE_physOK _ _ _
  · simp only [loop, List.mem_map] at hs
    obtain ⟨i, -, rfl⟩ := hs
    simp [physOK]
  · exact iter s hs
  · simp only [loop, List.mem_map] at hs
    obtain ⟨i, -, rfl⟩ := hs
    simp [physOK]
  · simp only [loop, List.mem_map] at hs
    obtain ⟨i, -, rfl⟩ := hs
    simp [physOK]

end PhysVerify.LagrangianToCode.StepBound.Links
