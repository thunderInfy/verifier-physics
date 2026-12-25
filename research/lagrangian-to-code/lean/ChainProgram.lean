/-!
# The program of one step of a chain of n particles, and what a rounded run of it says

`chainProg n D J` is one step for `n` particles joined by `n + 1` springs (the two outer ones are fixed to walls), with
`J` rounds of the fixed-point iteration, for every `n` and `J`. `D` is the slope of the spring energy, as an expression in
variable 0 (the stretch at the start) and variable 6 (the stretch at the end).

`chain_split`: a rounded run of the program is a collection of small rounded evaluations, one per spring and one per particle.
Each of them is in a small environment whose variable numbers do not depend on the spring, the particle or `n`. The
conditions of the run (no overflow, no zero divisor) hold exactly if those of the small evaluations hold.
There is no error bound in this file.
-/

namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-! ### Renaming the variables of an expression -/

/-- `e` with every variable `i` replaced by the variable `σ i`. -/
def rename (σ : ℕ → ℕ) : Expr → Expr
  | .var i => .var (σ i)
  | .lit q => .lit q
  | .pi => .pi
  | .neg a => .neg (rename σ a)
  | .add a b => .add (rename σ a) (rename σ b)
  | .sub a b => .sub (rename σ a) (rename σ b)
  | .mul a b => .mul (rename σ a) (rename σ b)
  | .div a b => .div (rename σ a) (rename σ b)
  | .powi a n => .powi (rename σ a) n
  | .sqrt a => .sqrt (rename σ a)
  | .rpow a q => .rpow (rename σ a) q
  | .app f a => .app f (rename σ a)

lemma rename_vars (σ : ℕ → ℕ) (e : Expr) : (rename σ e).vars = e.vars.map σ := by
  induction e <;> simp_all [rename, vars]

lemma rename_roundable (σ : ℕ → ℕ) (e : Expr) : (rename σ e).Roundable ↔ e.Roundable := by
  induction e <;> simp_all [rename, Expr.Roundable]

/-- A rounded evaluation of the renamed expression is one of the expression itself, in any environment that has the right
values at the variables that the expression reads. -/
lemma reval_rename {σ : ℕ → ℕ} {env small : ℕ → ℝ} (e : Expr) (h : ∀ i ∈ e.vars, small i = env (σ i)) :
    ∀ {y : ℝ} {t : List Check}, REval env (rename σ e) y t ↔ REval small e y t := by
  induction e with
  | var i => intro y t; simp only [rename, REval, h i (by simp [vars])]
  | lit q => intro y t; exact Iff.rfl
  | pi => intro y t; exact Iff.rfl
  | neg a iha => intro y t; simp only [rename, REval, iha h]
  | add a b iha ihb | sub a b iha ihb | mul a b iha ihb | div a b iha ihb =>
    intro y t
    simp only [rename, REval, iha fun i hi => h i (List.mem_append_left _ hi),
      ihb fun i hi => h i (List.mem_append_right _ hi)]
  | powi a n iha => intro y t; simp only [rename, REval, iha h]
  | sqrt a iha => intro y t; exact Iff.rfl
  | rpow a q iha => intro y t; exact Iff.rfl
  | app f a iha => intro y t; exact Iff.rfl

/-- `REval` depends only on the variables that are read. -/
lemma reval_congr {env env' : ℕ → ℝ} {e : Expr} (h : ∀ i ∈ e.vars, env' i = env i) {y : ℝ} {t : List Check} :
    REval env e y t ↔ REval env' e y t := by
  have hid : rename id e = e := by
    clear h
    induction e <;> simp_all [rename]
  rw [← reval_rename (σ := id) e h, hid]

/-! ### The program -/

/-- The variables: `q_i = i`, `p_i = n + i`, `h = 2 n`, and then these. -/
def mV (n i : ℕ) : ℕ := 2 * n + 1 + i
def yV (n i : ℕ) : ℕ := 3 * n + 1 + i
def rV (n b : ℕ) : ℕ := 4 * n + 1 + b
def sV (n b : ℕ) : ℕ := 5 * n + 2 + b
def dV (n b : ℕ) : ℕ := 6 * n + 3 + b

/-- `for i in 0 .. k-1: x_i = e_i`. -/
def loop (k : ℕ) (x : ℕ → ℕ) (e : ℕ → Expr) : Prog := (List.range k).map fun i => (x i, e i)

/-- The stretch of spring `b` when particle `i` is at variable `x i`: the walls do not move. -/
def stretchE (n : ℕ) (x : ℕ → ℕ) (b : ℕ) : Expr :=
  if b = 0 then .var (x 0) else if b = n then .neg (.var (x (n - 1))) else .sub (.var (x b)) (.var (x (b - 1)))

/-- `D` reads the start stretch of spring `b` for variable 0 and the end stretch for variable 6. -/
def springVar (n b k : ℕ) : ℕ := if k = 0 then rV n b else if k = 6 then sV n b else k

/-- One round of the iteration. -/
def chainIter (n : ℕ) (D : Expr) : Prog :=
  loop n (yV n) (fun i => .add (.var i) (.mul (.var (2 * n)) (.var (mV n i)))) ++
  loop (n + 1) (sV n) (stretchE n (yV n)) ++
  loop (n + 1) (dV n) (fun b => rename (springVar n b) D) ++
  loop n (mV n) (fun i => .sub (.var (n + i))
    (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var (2 * n))) (.sub (.var (dV n i)) (.var (dV n (i + 1))))))

/-- One step of the chain, with `J` rounds of the iteration. -/
def chainProg (n : ℕ) (D : Expr) (J : ℕ) : Prog :=
  loop (n + 1) (rV n) (stretchE n id) ++
  loop n (mV n) (fun i => .var (n + i)) ++
  (List.replicate J (chainIter n D)).flatten ++
  loop n id (fun i => .add (.var i) (.mul (.var (2 * n)) (.var (mV n i)))) ++
  loop n (fun i => n + i) (fun i => .sub (.mul (.lit (2 : ℚ)) (.var (mV n i))) (.var (n + i)))

/-- `D` reads only the variables 0 and 6. Decidable: `by decide` for a given `D`. -/
def ReadsSpring (D : Expr) : Prop := ∀ i ∈ D.vars, i = 0 ∨ i = 6

instance (D : Expr) : Decidable (ReadsSpring D) := by unfold ReadsSpring; infer_instance

/-! ### The small evaluations -/

/-- For the slope `D` of one spring: its stretch at the start and at the end. -/
def springEnv (r s : ℝ) : ℕ → ℝ
  | 0 => r
  | 6 => s
  | _ => 0

/-- For `yE`, `q + h * m`. -/
def placeEnv (q h m : ℝ) : ℕ → ℝ
  | 0 => q
  | 2 => h
  | 5 => m
  | _ => 0

/-- For `midE`: `d` and `d'` are the slopes of the springs on the left and on the right. -/
def midEnv (p h d d' : ℝ) : ℕ → ℝ
  | 1 => p
  | 2 => h
  | 7 => d
  | 8 => d'
  | _ => 0

/-- For `endE`. -/
def endEnv (p m : ℝ) : ℕ → ℝ
  | 1 => p
  | 5 => m
  | _ => 0

/-- `p - (0.5 * h) * (d - d')`. -/
def midE : Expr := mE (.sub (.var 7) (.var 8))

/-- `2 * m - p`. -/
def endE : Expr := .sub (.mul (.lit (2 : ℚ)) (.var 5)) (.var 1)

/-- `r` are rounded stretches of the `n + 1` springs for the places `x`, and `t b` is the condition of spring `b`. The two
outer ones are exact. -/
structure Stretch (n : ℕ) (x r : ℕ → ℝ) (t : ℕ → List Check) : Prop where
  left : r 0 = x 0 ∧ t 0 = []
  right : r n = -x (n - 1) ∧ t n = []
  inner : ∀ b, 0 < b → b < n → IsNearest (x b - x (b - 1)) (r b) ∧ t b = [.fits (x b - x (b - 1))]

/-- What one round calculates before the next `m`, and the conditions of all its small evaluations. -/
structure RoundData where
  y : ℕ → ℝ
  s : ℕ → ℝ
  d : ℕ → ℝ
  ty : ℕ → List Check
  ts : ℕ → List Check
  td : ℕ → List Check
  tm : ℕ → List Check

/-- All conditions of one round hold. -/
def RoundData.Ok (n : ℕ) (v : RoundData) : Prop :=
  (∀ i < n, AllOk (v.ty i)) ∧ (∀ b ≤ n, AllOk (v.ts b)) ∧ (∀ b ≤ n, AllOk (v.td b)) ∧ ∀ i < n, AllOk (v.tm i)

/-- One rounded round of the iteration takes `m` to `m'`, for the places `q`, momenta `p` and stretches `r` at the start. -/
structure Round (n : ℕ) (D : Expr) (h : ℝ) (q p r m m' : ℕ → ℝ) (v : RoundData) : Prop where
  y : ∀ i < n, REval (placeEnv (q i) h (m i)) yE (v.y i) (v.ty i)
  s : Stretch n v.y v.s v.ts
  d : ∀ b ≤ n, REval (springEnv (r b) (v.s b)) D (v.d b) (v.td b)
  m : ∀ i < n, REval (midEnv (p i) h (v.d i) (v.d (i + 1))) midE (m' i) (v.tm i)

/-- One rounded step of the chain takes the places `q` and momenta `p` to `q'` and `p'`. `m j` is the middle momentum after
`j` rounds. Both last lines read the old `q` and `p`. -/
structure Step (n : ℕ) (D : Expr) (J : ℕ) (h : ℝ) (q p q' p' r : ℕ → ℝ) (m : ℕ → ℕ → ℝ) (v : ℕ → RoundData)
    (tr tq tp : ℕ → List Check) : Prop where
  stretch : Stretch n q r tr
  start : ∀ i < n, m 0 i = p i
  round : ∀ j < J, Round n D h q p r (m j) (m (j + 1)) (v j)
  q' : ∀ i < n, REval (placeEnv (q i) h (m J i)) yE (q' i) (tq i)
  p' : ∀ i < n, REval (endEnv (p i) (m J i)) endE (p' i) (tp i)

/-! ### Loops -/

lemma allOk_append_iff {a b : List Check} : AllOk (a ++ b) ↔ AllOk a ∧ AllOk b := by
  simp only [AllOk, List.mem_append, or_imp, forall_and]

lemma run_append : ∀ {a b : Prog} {env env' : ℕ → ℝ} {t : List Check}, RExec (a ++ b) env env' t →
    ∃ mid ta tb, RExec a env mid ta ∧ RExec b mid env' tb ∧ t = ta ++ tb
  | [], _, env, _, t, h => ⟨env, [], t, ⟨rfl, rfl⟩, h, rfl⟩
  | (x, e) :: a, b, env, env', t, h => by
    obtain ⟨y, t₁, t₂, h₁, h₂, rfl⟩ := h
    obtain ⟨mid, ta, tb, ha, hb, rfl⟩ := run_append (a := a) h₂
    exact ⟨mid, t₁ ++ ta, tb, ⟨y, t₁, ta, h₁, ha, rfl⟩, hb, by simp⟩

/-- **A loop.** The targets are different, and no `e i` reads a target that the loop has written before it (it may read its
own). Then every result is a rounded evaluation in the environment BEFORE the loop, and nothing else changes. -/
theorem loop_split {x : ℕ → ℕ} {e : ℕ → Expr} {env : ℕ → ℝ} : ∀ {k : ℕ} {env' : ℕ → ℝ} {t : List Check},
    (∀ i < k, ∀ j < i, x j ≠ x i) → (∀ i < k, ∀ j < i, x j ∉ (e i).vars) → RExec (loop k x e) env env' t →
    ∃ T : ℕ → List Check, (∀ i < k, REval env (e i) (env' (x i)) (T i)) ∧
      (∀ a, (∀ i < k, a ≠ x i) → env' a = env a) ∧ (AllOk t ↔ ∀ i < k, AllOk (T i))
  | 0, env', t, _, _, h => by
    obtain ⟨rfl, rfl⟩ : env' = env ∧ t = [] := h
    exact ⟨fun _ => [], by simp, by simp, by simp [allOk_nil]⟩
  | k + 1, env', t, hx, he, h => by
    have h' : RExec (loop k x e ++ [(x k, e k)]) env env' t := by
      simpa only [loop, List.range_succ, List.map_append, List.map_cons, List.map_nil] using h
    obtain ⟨mid, ta, tb, ha, hb, rfl⟩ := run_append h'
    obtain ⟨y, t₁, t₂, hy, ⟨rfl, rfl⟩, rfl⟩ := hb
    obtain ⟨T, hT, hkept, hok⟩ := loop_split (fun i hi => hx i (by omega)) (fun i hi => he i (by omega)) ha
    refine ⟨Function.update T k t₁, fun i hi => ?_, fun a ha => ?_, ?_⟩
    · rcases Nat.lt_succ_iff_lt_or_eq.1 hi with hi | rfl
      · rw [Function.update_of_ne (hx k (by omega) i hi), Function.update_of_ne hi.ne]
        exact hT i hi
      · rw [Function.update_self, Function.update_self]
        refine (reval_congr fun a ha => (hkept a fun j hj hEq => ?_).symm).1 hy
        exact he i (by omega) j hj (hEq ▸ ha)
    · rw [Function.update_of_ne (ha k (by omega)), hkept a fun i hi => ha i (by omega)]
    · rw [List.append_nil, allOk_append_iff, hok]
      refine ⟨fun ⟨h₁, h₂⟩ i hi => ?_, fun h => ⟨fun i hi => ?_, ?_⟩⟩
      · rcases Nat.lt_succ_iff_lt_or_eq.1 hi with hi | rfl
        · rw [Function.update_of_ne hi.ne]; exact h₁ i hi
        · rw [Function.update_self]; exact h₂
      · have := h i (by omega)
        rwa [Function.update_of_ne hi.ne] at this
      · have := h k (by omega)
        rwa [Function.update_self] at this

lemma stretchE_vars {n b k : ℕ} {x : ℕ → ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (h : k ∈ (stretchE n x b).vars) :
    ∃ i < n, k = x i := by
  unfold stretchE at h
  split_ifs at h with h₀ h₁
  · exact ⟨0, by omega, by simpa [vars] using h⟩
  · exact ⟨n - 1, by omega, by simpa [vars] using h⟩
  · rcases (by simpa [vars] using h : k = x b ∨ k = x (b - 1)) with h | h
    · exact ⟨b, by omega, h⟩
    · exact ⟨b - 1, by omega, h⟩

lemma stretch_of_reval {n : ℕ} {x : ℕ → ℕ} {env : ℕ → ℝ} {X r : ℕ → ℝ} {T : ℕ → List Check} (hn : 1 ≤ n)
    (hX : ∀ i < n, env (x i) = X i) (h : ∀ b < n + 1, REval env (stretchE n x b) (r b) (T b)) : Stretch n X r T := by
  refine ⟨?_, ?_, fun b h₀ h₁ => ?_⟩
  · have := h 0 (by omega)
    rw [stretchE, if_pos rfl] at this
    exact ⟨this.1.trans (hX 0 (by omega)), this.2⟩
  · have := h n (by omega)
    rw [stretchE, if_neg (by omega), if_pos rfl] at this
    obtain ⟨z, ⟨rfl, hT⟩, hr⟩ := this
    exact ⟨by rw [hr, hX (n - 1) (by omega)], hT⟩
  · have := h b (by omega)
    rw [stretchE, if_neg (by omega), if_neg (by omega)] at this
    obtain ⟨x₁, t₁, x₂, t₂, ⟨rfl, rfl⟩, ⟨rfl, rfl⟩, hr, hT⟩ := this
    rw [hX b h₁, hX (b - 1) (by omega)] at hr hT
    exact ⟨hr, hT⟩

/-! ### One round, and all rounds -/

/-- The environment holds the step size, the places, momenta and stretches of the start of the step. -/
structure Holds (n : ℕ) (h : ℝ) (q p r env : ℕ → ℝ) : Prop where
  h : env (2 * n) = h
  q : ∀ i < n, env i = q i
  p : ∀ i < n, env (n + i) = p i
  r : ∀ b ≤ n, env (rV n b) = r b

theorem round_split {n : ℕ} {D : Expr} (hn : 1 ≤ n) (hD : ReadsSpring D) {h : ℝ} {q p r env env' : ℕ → ℝ}
    {t : List Check} (H : Holds n h q p r env) (run : RExec (chainIter n D) env env' t) :
    ∃ v, Round n D h q p r (fun i => env (mV n i)) (fun i => env' (mV n i)) v ∧ Holds n h q p r env' ∧
      (AllOk t ↔ v.Ok n) := by
  obtain ⟨e₃, u₃, t₄, run', run₄, rfl⟩ := run_append run
  obtain ⟨e₂, u₂, t₃, run'', run₃, rfl⟩ := run_append run'
  obtain ⟨e₁, t₁, t₂, run₁, run₂, rfl⟩ := run_append run''
  obtain ⟨T₁, h₁, k₁, o₁⟩ := loop_split (by simp only [yV]; omega)
    (by simp only [yV, mV, vars, List.mem_append, List.mem_singleton]; omega) run₁
  obtain ⟨T₂, h₂, k₂, o₂⟩ := loop_split (by simp only [sV]; omega) (fun b hb j hj hv => by
    obtain ⟨i, hi, hEq⟩ := stretchE_vars hn (by omega) hv
    simp only [sV, yV] at hEq
    omega) run₂
  have hvar : ∀ b, ∀ a ∈ (rename (springVar n b) D).vars, a = rV n b ∨ a = sV n b := by
    intro b a ha
    rw [rename_vars, List.mem_map] at ha
    obtain ⟨k, hk, rfl⟩ := ha
    rcases hD k hk with rfl | rfl <;> simp [springVar]
  obtain ⟨T₃, h₃, k₃, o₃⟩ := loop_split (by simp only [dV]; omega) (fun b hb j hj hv => by
    have := hvar b _ hv
    simp only [rV, sV, dV] at this
    omega) run₃
  obtain ⟨T₄, h₄, k₄, o₄⟩ := loop_split (by simp only [mV]; omega)
    (by simp only [dV, mV, vars, List.mem_append, List.mem_singleton, List.not_mem_nil, false_or]; omega) run₄
  simp only [yV] at k₁
  simp only [sV] at k₂
  simp only [dV] at k₃
  simp only [mV] at k₄
  have keep : ∀ a, a < 2 * n + 1 ∨ (4 * n + 1 ≤ a ∧ a < 5 * n + 2) → e₃ a = env a ∧ env' a = env a := by
    intro a ha
    have a₃ : e₃ a = env a := by
      rw [k₃ a (by omega), k₂ a (by omega), k₁ a (by omega)]
    exact ⟨a₃, by rw [k₄ a (by omega), a₃]⟩
  refine ⟨⟨fun i => e₁ (yV n i), fun b => e₂ (sV n b), fun b => e₃ (dV n b), T₁, T₂, T₃, T₄⟩,
    ⟨fun i hi => ?_, stretch_of_reval (x := yV n) hn (fun _ _ => rfl) h₂, fun b hb => ?_, fun i hi => ?_⟩, ⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · rw [← H.q i hi, ← H.h]
    exact h₁ i hi
  · refine (reval_rename D fun k hk => ?_).1 (h₃ b (by omega))
    rcases hD k hk with rfl | rfl
    · simp only [springVar, springEnv, if_true]
      rw [← H.r b hb, k₂ _ (by simp only [rV]; omega), k₁ _ (by simp only [rV]; omega)]
    · rfl
  · rw [← H.p i hi, ← H.h, ← (keep (n + i) (by omega)).1, ← (keep (2 * n) (by omega)).1]
    exact h₄ i hi
  · rw [(keep _ (by omega)).2, H.h]
  · intro i hi; rw [(keep _ (by omega)).2, H.q i hi]
  · intro i hi; rw [(keep _ (by omega)).2, H.p i hi]
  · intro b hb; rw [(keep _ (by simp only [rV]; omega)).2, H.r b hb]
  · simp only [allOk_append_iff, o₁, o₂, o₃, o₄, RoundData.Ok, Nat.lt_succ_iff, and_assoc]

theorem rounds_split {n : ℕ} {D : Expr} (hn : 1 ≤ n) (hD : ReadsSpring D) {h : ℝ} {q p r env' : ℕ → ℝ} :
    ∀ {J : ℕ} {env : ℕ → ℝ} {t : List Check}, Holds n h q p r env →
    RExec (List.replicate J (chainIter n D)).flatten env env' t →
    ∃ (m : ℕ → ℕ → ℝ) (v : ℕ → RoundData), m 0 = (fun i => env (mV n i)) ∧ m J = (fun i => env' (mV n i)) ∧
      (∀ j < J, Round n D h q p r (m j) (m (j + 1)) (v j)) ∧ Holds n h q p r env' ∧
      (AllOk t ↔ ∀ j < J, (v j).Ok n)
  | 0, env, t, H, run => by
    obtain ⟨rfl, rfl⟩ : env' = env ∧ t = [] := by simpa [RExec] using run
    exact ⟨fun _ i => env' (mV n i), fun _ => ⟨0, 0, 0, fun _ => [], fun _ => [], fun _ => [], fun _ => []⟩, rfl, rfl,
      by simp, H, by simp [allOk_nil]⟩
  | J + 1, env, t, H, run => by
    rw [List.replicate_succ, List.flatten_cons] at run
    obtain ⟨mid, ta, tb, run₁, run₂, rfl⟩ := run_append run
    obtain ⟨v₀, hv₀, Hmid, o₀⟩ := round_split hn hD H run₁
    obtain ⟨m, v, hm₀, hmJ, hr, H', o⟩ := rounds_split hn hD Hmid run₂
    refine ⟨fun j => Nat.casesOn j (fun i => env (mV n i)) m, fun j => Nat.casesOn j v₀ v, rfl, hmJ, ?_, H', ?_⟩
    · rintro (_ | j) hj
      · simpa only [hm₀] using hv₀
      · exact hr j (by omega)
    · rw [allOk_append_iff, o₀, o]
      refine ⟨fun ⟨a, b⟩ j hj => ?_, fun a => ⟨a 0 (by omega), fun j hj => a (j + 1) (by omega)⟩⟩
      rcases j with _ | j
      · exact a
      · exact b j (by omega)

/-! ### The step -/

/-- **(a) and (b).** A rounded run of the step splits into small rounded evaluations, and its conditions hold exactly if
all of theirs do. The step size is unchanged. -/
theorem chain_split {n : ℕ} {D : Expr} {J : ℕ} (hn : 1 ≤ n) (hD : ReadsSpring D) {env env' : ℕ → ℝ} {t : List Check}
    (run : RExec (chainProg n D J) env env' t) :
    ∃ (r : ℕ → ℝ) (m : ℕ → ℕ → ℝ) (v : ℕ → RoundData) (tr tq tp : ℕ → List Check),
      Step n D J (env (2 * n)) (fun i => env i) (fun i => env (n + i)) (fun i => env' i) (fun i => env' (n + i))
        r m v tr tq tp ∧
      env' (2 * n) = env (2 * n) ∧
      (AllOk t ↔ (∀ b ≤ n, AllOk (tr b)) ∧ (∀ j < J, (v j).Ok n) ∧ (∀ i < n, AllOk (tq i)) ∧ ∀ i < n, AllOk (tp i)) := by
  obtain ⟨e₄, u₄, t₅, run', run₅, rfl⟩ := run_append run
  obtain ⟨e₃, u₃, t₄, run'', run₄, rfl⟩ := run_append run'
  obtain ⟨e₂, u₂, t₃, run''', run₃, rfl⟩ := run_append run''
  obtain ⟨e₁, t₁, t₂, run₁, run₂, rfl⟩ := run_append run'''
  obtain ⟨T₁, h₁, k₁, o₁⟩ := loop_split (by simp only [rV]; omega) (fun b hb j hj hv => by
    obtain ⟨i, hi, hEq⟩ := stretchE_vars hn (by omega) hv
    simp only [rV, id] at hEq
    omega) run₁
  obtain ⟨T₂, h₂, k₂, o₂⟩ := loop_split (by simp only [mV]; omega)
    (by simp only [mV, vars, List.mem_singleton]; omega) run₂
  simp only [rV] at k₁
  simp only [mV] at k₂
  have H : Holds n (env (2 * n)) (fun i => env i) (fun i => env (n + i)) (fun b => e₁ (rV n b)) e₂ := by
    refine ⟨?_, fun i hi => ?_, fun i hi => ?_, fun b hb => ?_⟩
    · rw [k₂ _ (by omega), k₁ _ (by omega)]
    · rw [k₂ _ (by omega), k₁ _ (by omega)]
    · rw [k₂ _ (by omega), k₁ _ (by omega)]
    · rw [k₂ _ (by simp only [rV]; omega)]
  obtain ⟨m, v, hm₀, hmJ, hr, H₃, o₃⟩ := rounds_split hn hD H run₃
  obtain ⟨T₄, h₄, k₄, o₄⟩ := loop_split (by simp only [id]; omega)
    (by simp only [id, mV, vars, List.mem_append, List.mem_singleton]; omega) run₄
  obtain ⟨T₅, h₅, k₅, o₅⟩ := loop_split (by omega)
    (by simp only [mV, vars, List.mem_append, List.mem_singleton, List.not_mem_nil, false_or]; omega) run₅
  simp only [id] at k₄
  refine ⟨fun b => e₁ (rV n b), m, v, T₁, T₄, T₅, ⟨stretch_of_reval (x := id) hn (fun _ _ => rfl) h₁, fun i hi => ?_, hr,
    fun i hi => ?_, fun i hi => ?_⟩, ?_, ?_⟩
  · rw [hm₀]
    exact (h₂ i hi).1.trans (k₁ _ (by omega))
  · have := h₄ i hi
    rw [← k₅ (id i) (by simp only [id]; omega)] at this
    rw [hmJ, ← H₃.h, ← H₃.q i hi]
    exact this
  · have := h₅ i hi
    rw [hmJ, ← H₃.p i hi, ← k₄ (n + i) (by omega)]
    show REval (endEnv _ (e₃ (mV n i))) _ _ _
    rw [← k₄ (mV n i) (by simp only [mV]; omega)]
    exact this
  · rw [k₅ _ (by omega), k₄ _ (by omega), H₃.h]
  · simp only [allOk_append_iff, o₁, o₃, o₄, o₅, Nat.lt_succ_iff, and_assoc]
    have : AllOk t₂ := o₂.2 fun i hi => by rw [(h₂ i hi).2]; exact allOk_nil
    simp only [this, true_and]

/-! ### Runs exist -/

lemma lit_roundable {q : ℚ} (h : |q.num| < 2 ^ 53 ∧ |(q.den : ℤ)| < 2 ^ 53) : (Expr.lit q).Roundable :=
  ⟨intCast_mem_F64 h.1, by simpa using intCast_mem_F64 h.2⟩

lemma chain_roundable {n : ℕ} {D : Expr} {J : ℕ} (hD : D.Roundable) : ∀ a ∈ chainProg n D J, a.2.Roundable := by
  have lit2 : (Expr.lit (2 : ℚ)).Roundable := lit_roundable (by decide)
  have half : (Expr.lit ((1 : ℚ) / 2)).Roundable := lit_roundable (by decide +kernel)
  have str : ∀ x b, (stretchE n x b).Roundable := by
    intro x b
    unfold stretchE
    split_ifs <;> simp [Expr.Roundable]
  have hl : ∀ {k x e a}, a ∈ loop k x e → (∀ i, (e i).Roundable) → a.2.Roundable := by
    intro k x e a ha he
    obtain ⟨i, -, rfl⟩ := List.mem_map.1 ha
    exact he i
  intro a ha
  simp only [chainProg, List.mem_append, List.mem_flatten, List.mem_replicate] at ha
  rcases ha with (((ha | ha) | ⟨l, ⟨-, rfl⟩, ha⟩) | ha) | ha
  · exact hl ha (str _)
  · exact hl ha fun _ => trivial
  · simp only [chainIter, List.mem_append] at ha
    rcases ha with ((ha | ha) | ha) | ha
    · exact hl ha fun _ => ⟨trivial, trivial, trivial⟩
    · exact hl ha (str _)
    · exact hl ha fun _ => (rename_roundable _ D).2 hD
    · exact hl ha fun _ => ⟨trivial, ⟨half, trivial⟩, trivial, trivial⟩
  · exact hl ha fun _ => ⟨trivial, trivial, trivial⟩
  · exact hl ha fun _ => ⟨⟨lit2, trivial⟩, trivial⟩

/-- **(c)** Runs exist, from every start and for any number of steps. -/
theorem chain_run_exists {D : Expr} (hD : D.Roundable) (n J : ℕ) (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧ ∀ k, RExec (chainProg n D J) (z k) (z (k + 1)) (tr k) :=
  RExec.exists_run (chainProg n D J) (chain_roundable hD) env

/-! ### Two slopes -/

/-- `x * x`. -/
def sqE (x : Expr) : Expr := .mul x x

/-- The slope for `V(r) = r^2/2 + r^4/4`: `(r+s)*(0.5 + 0.25*(r*r + s*s))`. -/
def quarticD : Expr :=
  .mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 2)) (.mul (.lit ((1 : ℚ) / 4)) (.add (sqE (.var 0)) (sqE (.var 6)))))

/-- The slope for `V(r) = r^2/2 + r^4/4 + r^6/8`, with `rr = r*r` and `ss = s*s`:
`(r+s)*(0.5 + (0.25*(rr + ss) + 0.125*((rr*rr + rr*ss) + ss*ss)))`. -/
def sexticD : Expr :=
  .mul (.add (.var 0) (.var 6)) (.add (.lit ((1 : ℚ) / 2)) (.add
    (.mul (.lit ((1 : ℚ) / 4)) (.add (sqE (.var 0)) (sqE (.var 6))))
    (.mul (.lit ((1 : ℚ) / 8)) (.add (.add (sqE (sqE (.var 0))) (.mul (sqE (.var 0)) (sqE (.var 6)))) (sqE (sqE (.var 6)))))))

theorem quarticD_reads : ReadsSpring quarticD := by decide

theorem sexticD_reads : ReadsSpring sexticD := by decide

theorem quarticD_roundable : quarticD.Roundable :=
  ⟨⟨trivial, trivial⟩, lit_roundable (by decide +kernel), lit_roundable (by decide +kernel), ⟨trivial, trivial⟩, trivial, trivial⟩

theorem sexticD_roundable : sexticD.Roundable :=
  ⟨⟨trivial, trivial⟩, lit_roundable (by decide +kernel), ⟨lit_roundable (by decide +kernel), ⟨trivial, trivial⟩, trivial, trivial⟩,
    lit_roundable (by decide +kernel), ⟨⟨⟨trivial, trivial⟩, trivial, trivial⟩, ⟨trivial, trivial⟩, trivial, trivial⟩,
    ⟨trivial, trivial⟩, trivial, trivial⟩

end PhysVerify.LagrangianToCode.StepBound
