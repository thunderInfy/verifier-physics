/-
Links 1 to 3 of the coupled chain, proved once for every n >= 1 and all a1, a2, a3.

`chainL n`, `chainH n`, `chainLd n` and `chainEqs n` are the expressions that `physverify/pipeline_chain.py` prints for n
particles, with the same nesting. The theorems `link1_general`, `link2_general`, `chainL_eval`, `chainH_eval` and
`link3_general` are about them. They are proved with lemmas on sums, not by unfolding for one n.

A run has printed text in its statements. `same` compares two expressions; `eq_of_same` proves that it is right. So a run
only evaluates `same <printed text> (chainL n)` in the kernel, and the theorems `link1_of_same`, ... give its statements.
If the text is another Lagrangian, `same` is false and there is no proof.

This file has no `import` lines: check_links_chain.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound.Links.General

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Finset

/-! ### The expressions -/

/-- `x₁ + x₂ + ...`, nested to the left, as the parser reads it. -/
def sum1 : List Expr → Expr
  | [] => .lit 0
  | a :: l => l.foldl .add a

/-- The stretch of spring b: q_1, q_(b+1) - q_b (counted from 1), and -q_n for the last one. -/
def stretch (q : ℕ → Expr) (n b : ℕ) : Expr :=
  if b = 0 then q 0 else if b = n then .neg (q (n - 1)) else .sub (q b) (q (b - 1))

/-- The three terms of V for spring b. The coefficients are the variables 3n, 3n + 1, 3n + 2. -/
def pot (q : ℕ → Expr) (n b : ℕ) : List Expr :=
  [.mul (.var (3 * n)) (.powi (stretch q n b) 2), .mul (.var (3 * n + 1)) (.powi (stretch q n b) 4),
   .mul (.var (3 * n + 2)) (.powi (stretch q n b) 6)]

def kin (v : Expr) : Expr := .div (.powi v 2) (.lit 2)

def kins (v : ℕ → Expr) (n : ℕ) : List Expr := (List.range n).map fun i => kin (v i)
def pots (q : ℕ → Expr) (n : ℕ) : List Expr := (List.range (n + 1)).flatMap (pot q n)

/-- T - V, for any expressions in place of the positions and the velocities. -/
def lagE (q v : ℕ → Expr) (n : ℕ) : Expr := .sub (sum1 (kins v n)) (sum1 (pots q n))

def vel (n i : ℕ) : Expr := .var (n + i)

/-- The Lagrangian: q_i is variable i, its velocity is variable n + i. -/
def chainL (n : ℕ) : Expr := lagE .var (vel n) n

/-- The energy, in positions and velocities (link 2) or positions and momenta (`HF`): the same expression. -/
def chainH (n : ℕ) : Expr := sum1 (kins (vel n) n ++ pots .var n)

def midE (n i : ℕ) : Expr := .div (.add (.var i) (.var (n + i))) (.lit 2)
def quotE (n i : ℕ) : Expr := .div (.sub (.var (n + i)) (.var i)) (.var (3 * n + 3))

/-- The discrete Lagrangian: h L((q0 + q1)/2, (q1 - q0)/h), with h the variable 3n + 3. -/
def chainLd (n : ℕ) : Expr := .mul (.var (3 * n + 3)) (lagE (midE n) (quotE n) n)

/-- V'(s_b), as text. -/
def forceE (n b : ℕ) : Expr :=
  .add (.add (.mul (.mul (.lit 2) (.var (3 * n))) (stretch .var n b))
    (.mul (.mul (.lit 4) (.var (3 * n + 1))) (.powi (stretch .var n b) 3)))
    (.mul (.mul (.lit 6) (.var (3 * n + 2))) (.powi (stretch .var n b) 5))

def eqn (n i : ℕ) : Law := ⟨.var (2 * n + i), .sub (forceE n (i + 1)) (forceE n i)⟩

/-- The n equations of motion: the acceleration of i is V'(s_(i+1)) - V'(s_i). -/
def chainEqs (n : ℕ) : List Law := (List.range n).map (eqn n)

/-- Units: metre and second are the entries 0 and 2. -/
def lenD : Dim := ![1, 0, 0, 0, 0, 0, 0]
def velD : Dim := ![1, 0, -1, 0, 0, 0, 0]
def accD : Dim := ![1, 0, -2, 0, 0, 0, 0]
def coefD : List Dim := [![0, 0, -2, 0, 0, 0, 0], ![-2, 0, -2, 0, 0, 0, 0], ![-4, 0, -2, 0, 0, 0, 0]]

/-- The units of the variables of links 1 and 2. -/
def units (n : ℕ) : List Dim := List.replicate n lenD ++ (List.replicate n velD ++ (List.replicate n accD ++ coefD))
/-- The units of the variables of link 3. -/
def unitsLd (n : ℕ) : List Dim := List.replicate (3 * n) lenD ++ (coefD ++ [![0, 0, 1, 0, 0, 0, 0]])

/-- Positions, then velocities or momenta, then the coefficients. -/
def lagAt (n : ℕ) (a q v : ℕ → ℝ) : ℕ → ℝ := fun k => if k < n then q k else if k < 2 * n then v (k - n) else a (k - 3 * n)
/-- Positions before the step, positions after it, the coefficients, and h. -/
def stepAt (n : ℕ) (a : ℕ → ℝ) (h : ℝ) (q0 q1 : ℕ → ℝ) : ℕ → ℝ := fun k =>
  if k < n then q0 k else if k < 2 * n then q1 (k - n) else if k = 3 * n + 3 then h else a (k - 3 * n)

/-! ### Sums -/

lemma foldl_map {f : Expr → ℝ} (ha : ∀ a b, f (.add a b) = f a + f b) :
    ∀ (l : List Expr) (a : Expr), f (l.foldl .add a) = f a + (l.map f).sum
  | [], a => by simp
  | b :: l, a => by rw [List.foldl_cons, foldl_map ha l, ha, List.map_cons, List.sum_cons, add_assoc]

lemma sum1_map {f : Expr → ℝ} (h0 : f (.lit 0) = 0) (ha : ∀ a b, f (.add a b) = f a + f b) (l : List Expr) :
    f (sum1 l) = (l.map f).sum := by
  cases l with
  | nil => simpa [sum1] using h0
  | cons a l => rw [sum1, foldl_map ha, List.map_cons, List.sum_cons]

lemma foldl_ind {P : Expr → Prop} (ha : ∀ a b, P a → P b → P (.add a b)) :
    ∀ (l : List Expr) (a : Expr), P a → (∀ e ∈ l, P e) → P (l.foldl .add a)
  | [], _, h, _ => h
  | b :: l, a, h, hl => foldl_ind ha l _ (ha a b h (hl b (by simp))) fun e he => hl e (by simp [he])

lemma sum1_ind {P : Expr → Prop} (ha : ∀ a b, P a → P b → P (.add a b)) {l : List Expr} (h : l ≠ []) (hl : ∀ e ∈ l, P e) :
    P (sum1 l) := by
  cases l with
  | nil => exact absurd rfl h
  | cons a l => exact foldl_ind ha l a (hl a (by simp)) fun e he => hl e (by simp [he])

lemma sum_range_list (g : ℕ → ℝ) : ∀ n : ℕ, ((List.range n).map g).sum = ∑ i ∈ range n, g i
  | 0 => by simp
  | n + 1 => by simp [List.range_succ, Finset.sum_range_succ, sum_range_list g n]

lemma sum_kins (f : Expr → ℝ) (v : ℕ → Expr) (n : ℕ) : ((kins v n).map f).sum = ∑ i ∈ range n, f (kin (v i)) := by
  rw [kins, List.map_map, ← sum_range_list]; rfl

lemma sum_flat (f : Expr → ℝ) (t : ℕ → List Expr) :
    ∀ m : ℕ, (((List.range m).flatMap t).map f).sum = ∑ b ∈ range m, ((t b).map f).sum
  | 0 => by simp
  | m + 1 => by
      rw [List.range_succ, List.flatMap_append, List.map_append, List.sum_append, sum_flat f t m, Finset.sum_range_succ]
      simp

/-- A map to the reals that respects 0, + and -, at the Lagrangian. -/
lemma lagE_map {f : Expr → ℝ} (h0 : f (.lit 0) = 0) (ha : ∀ a b, f (.add a b) = f a + f b)
    (hs : ∀ a b, f (.sub a b) = f a - f b) (q v : ℕ → Expr) (n : ℕ) :
    f (lagE q v n) = ∑ i ∈ range n, f (kin (v i)) - ∑ b ∈ range (n + 1), ((pot q n b).map f).sum := by
  rw [lagE, hs, sum1_map h0 ha, sum1_map h0 ha, sum_kins, pots, sum_flat]

lemma chainH_map {f : Expr → ℝ} (h0 : f (.lit 0) = 0) (ha : ∀ a b, f (.add a b) = f a + f b) (n : ℕ) :
    f (chainH n) = ∑ i ∈ range n, f (kin (vel n i)) + ∑ b ∈ range (n + 1), ((pot .var n b).map f).sum := by
  rw [chainH, sum1_map h0 ha, List.map_append, List.sum_append, sum_kins, pots, sum_flat]

lemma kins_ne {v : ℕ → Expr} {n : ℕ} (hn : 1 ≤ n) : kins v n ≠ [] := by
  simp [kins]; omega

lemma pots_ne {q : ℕ → Expr} {n : ℕ} : pots q n ≠ [] := by
  rw [pots, List.range_succ_eq_map]; simp [pot]

lemma mem_kins {v : ℕ → Expr} {n : ℕ} {e : Expr} (h : e ∈ kins v n) : ∃ i < n, e = kin (v i) := by
  simp only [kins, List.mem_map, List.mem_range] at h
  obtain ⟨i, hi, rfl⟩ := h
  exact ⟨i, hi, rfl⟩

lemma mem_pots {q : ℕ → Expr} {n : ℕ} {e : Expr} (h : e ∈ pots q n) : ∃ b ≤ n, e ∈ pot q n b := by
  simp only [pots, List.mem_flatMap, List.mem_range] at h
  obtain ⟨b, hb, he⟩ := h
  exact ⟨b, by omega, he⟩

/-- A property of all terms that + and - keep is one of the Lagrangian. -/
lemma lagE_ind {P : Expr → Prop} (ha : ∀ a b, P a → P b → P (.add a b)) (hs : ∀ a b, P a → P b → P (.sub a b))
    {q v : ℕ → Expr} {n : ℕ} (hn : 1 ≤ n) (hk : ∀ i < n, P (kin (v i))) (hp : ∀ b ≤ n, ∀ e ∈ pot q n b, P e) :
    P (lagE q v n) :=
  hs _ _ (sum1_ind ha (kins_ne hn) fun e he => by obtain ⟨i, hi, rfl⟩ := mem_kins he; exact hk i hi)
    (sum1_ind ha pots_ne fun e he => by obtain ⟨b, hb, h⟩ := mem_pots he; exact hp b hb e h)

lemma chainH_ind {P : Expr → Prop} (ha : ∀ a b, P a → P b → P (.add a b)) {n : ℕ}
    (hk : ∀ i < n, P (kin (vel n i))) (hp : ∀ b ≤ n, ∀ e ∈ pot .var n b, P e) : P (chainH n) := by
  refine sum1_ind ha (by simp [pots_ne]) fun e he => ?_
  rcases List.mem_append.1 he with h | h
  · obtain ⟨i, hi, rfl⟩ := mem_kins h; exact hk i hi
  · obtain ⟨b, hb, h⟩ := mem_pots h; exact hp b hb e h

/-! ### Values -/

lemma eval_stretch {q : ℕ → Expr} {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (env : ℕ → ℝ) :
    (stretch q n b).eval env = str n (fun i => (q i).eval env) b := by
  unfold stretch str
  by_cases h0 : b = 0
  · subst h0; simp [show 0 < n by omega]
  · by_cases h1 : b = n
    · subst h1; simp [h0, eval, show 0 < b by omega]
    · simp [h0, h1, eval, show 0 < b by omega, show b < n by omega]

lemma dir_stretch (q w : ℕ → Expr) (n b : ℕ) : (stretch q n b).dir w = stretch (fun i => (q i).dir w) n b := by
  unfold stretch; split_ifs <;> rfl

lemma zpow_lit (x : ℝ) : x ^ (2 : ℤ) = x ^ 2 ∧ x ^ (4 : ℤ) = x ^ 4 ∧ x ^ (6 : ℤ) = x ^ 6 ∧ x ^ (3 : ℤ) = x ^ 3 ∧
    x ^ (5 : ℤ) = x ^ 5 := ⟨by norm_cast, by norm_cast, by norm_cast, by norm_cast, by norm_cast⟩

/-- The Lagrangian has the value T - V, whatever stands for the positions and velocities. -/
lemma eval_lagE {q v : ℕ → Expr} {n : ℕ} (hn : 1 ≤ n) (env : ℕ → ℝ) :
    (lagE q v n).eval env
      = lag n (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (fun i => (q i).eval env) (fun i => (v i).eval env) := by
  rw [lagE_map (f := Expr.eval env) (by simp [eval]) (fun _ _ => rfl) (fun _ _ => rfl), lag]
  refine congrArg₂ (· - ·) (sum_congr rfl fun i _ => ?_) (sum_congr rfl fun b hb => ?_)
  · simp only [kin, eval, (zpow_lit _).1, Rat.cast_ofNat]
  · have hb : b ≤ n := by have := mem_range.1 hb; omega
    obtain ⟨h2, h4, h6, -, -⟩ := zpow_lit (str n (fun i => (q i).eval env) b)
    simp only [pot, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, eval, eval_stretch hn hb, h2, h4, h6]
    ring

lemma lag_congr {n : ℕ} {a1 a2 a3 : ℝ} {q q' v v' : ℕ → ℝ} (hq : ∀ i < n, q i = q' i) (hv : ∀ i < n, v i = v' i) :
    lag n a1 a2 a3 q v = lag n a1 a2 a3 q' v' := by
  unfold lag
  congr 1
  · exact sum_congr rfl fun i hi => by rw [hv i (mem_range.1 hi)]
  · refine sum_congr rfl fun b hb => ?_
    have := mem_range.1 hb
    rw [str_congr hq (by omega)]

/-- **The text of L is the chain**, for every n ≥ 1. -/
theorem chainL_eval {n : ℕ} (hn : 1 ≤ n) (a q v : ℕ → ℝ) :
    (chainL n).eval (lagAt n a q v) = lag n (a 0) (a 1) (a 2) q v := by
  rw [chainL, eval_lagE hn]
  have h (j : ℕ) : lagAt n a q v (3 * n + j) = a j := by
    unfold lagAt; rw [if_neg (by omega), if_neg (by omega)]; congr 1; omega
  rw [show lagAt n a q v (3 * n) = a 0 from h 0, h 1, h 2]
  refine lag_congr (fun i hi => ?_) fun i hi => ?_
  · simp [eval, lagAt, hi]
  · simp only [vel, eval, lagAt]; rw [if_neg (by omega), if_pos (by omega)]; congr 1; omega

/-- **The text of the energy is the energy of the chain**, for every n ≥ 1. -/
theorem chainH_eval {n : ℕ} (hn : 1 ≤ n) (a q p : ℕ → ℝ) :
    (chainH n).eval (lagAt n a q p) = energy n (a 0) (a 1) (a 2) q p := by
  have h (j : ℕ) : lagAt n a q p (3 * n + j) = a j := by
    unfold lagAt; rw [if_neg (by omega), if_neg (by omega)]; congr 1; omega
  rw [chainH_map (f := Expr.eval (lagAt n a q p)) (by simp [eval]) (fun _ _ => rfl), energy_eq]
  congr 1
  · refine sum_congr rfl fun i hi => ?_
    have hi := mem_range.1 hi
    have e : lagAt n a q p (n + i) = p i := by
      unfold lagAt; rw [if_neg (by omega), if_pos (by omega)]; congr 1; omega
    simp [kin, vel, eval, (zpow_lit _).1, e]
  · refine sum_congr rfl fun b hb => ?_
    have hb : b ≤ n := by have := mem_range.1 hb; omega
    have e : str n (fun i => lagAt n a q p i) b = str n q b :=
      str_congr (fun i hi => by simp [lagAt, hi]) hb
    obtain ⟨h2, h4, h6, -, -⟩ := zpow_lit (str n q b)
    simp only [pot, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, eval, eval_stretch hn hb, e, h2, h4, h6,
      show lagAt n a q p (3 * n) = a 0 from h 0, h 1, h 2]
    ring

/-- **The text of Ld is the midpoint rule of the text of L**, for every n ≥ 1. -/
theorem chainLd_eval {n : ℕ} (hn : 1 ≤ n) (a : ℕ → ℝ) (h : ℝ) (q0 q1 : ℕ → ℝ) :
    (chainLd n).eval (stepAt n a h q0 q1) = dlag n (a 0) (a 1) (a 2) h q0 q1 := by
  have e (j : ℕ) (hj : j < 3) : stepAt n a h q0 q1 (3 * n + j) = a j := by
    unfold stepAt; rw [if_neg (by omega), if_neg (by omega), if_neg (by omega)]; congr 1; omega
  have eh : stepAt n a h q0 q1 (3 * n + 3) = h := by
    unfold stepAt; rw [if_neg (by omega), if_neg (by omega), if_pos rfl]
  have e0 (i : ℕ) (hi : i < n) : stepAt n a h q0 q1 i = q0 i := by simp [stepAt, hi]
  have e1 (i : ℕ) (hi : i < n) : stepAt n a h q0 q1 (n + i) = q1 i := by
    unfold stepAt; rw [if_neg (by omega), if_pos (by omega)]; congr 1; omega
  rw [chainLd, eval, eval_lagE hn, dlag, eval, eh, show stepAt n a h q0 q1 (3 * n) = a 0 from e 0 (by omega),
    e 1 (by omega), e 2 (by omega)]
  congr 1
  refine lag_congr (fun i hi => ?_) fun i hi => ?_
  · simp [midE, eval, e0 i hi, e1 i hi]
  · simp [quotE, eval, e0 i hi, e1 i hi, eh]

/-! ### The Euler-Lagrange expressions -/

lemma eval_force {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (env : ℕ → ℝ) :
    (forceE n b).eval env = slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b) := by
  obtain ⟨-, -, -, h3, h5⟩ := zpow_lit (str n env b)
  have e : (stretch .var n b).eval env = str n env b := eval_stretch hn hb env
  simp only [forceE, eval, e, h3, h5, slope]
  norm_num

/-- The derivative of the potential of one spring along w, if w does not move the coefficients. -/
lemma pot_dir {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (env : ℕ → ℝ) {w : ℕ → Expr} (hw : ∀ j, 3 * n ≤ j → w j = .lit 0) :
    ((pot .var n b).map fun e => (e.dir w).eval env).sum
      = slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b) * str n (fun i => (w i).eval env) b := by
  obtain ⟨-, -, -, h3, h5⟩ := zpow_lit (str n env b)
  simp only [pot, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, dir, eval, dir_stretch, eval_stretch hn hb,
    hw (3 * n) le_rfl, hw (3 * n + 1) (by omega), hw (3 * n + 2) (by omega), slope]
  norm_num [h3, h5]
  ring

/-- V does not depend on the velocities, and neither does its time derivative along the motion of dV/dv = 0. -/
lemma pot_dir_vel {n b k : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (hk : k < n) (env : ℕ → ℝ) :
    ((pot .var n b).map fun e => ((e.dir (basis (n + k))).dir (timeDir n)).eval env).sum = 0 := by
  have z (j : ℕ) (hj : j < n ∨ 3 * n ≤ j) : basis (n + k) j = .lit 0 := by unfold basis; rw [if_neg (by omega)]
  have s0 : (stretch (basis (n + k)) n b).eval env = 0 := by
    rw [eval_stretch hn hb, str_congr (y := fun _ => 0) (fun i hi => by simp [z i (.inl hi), eval]) hb]
    simp [str]
  have s1 : (stretch (fun i => (basis (n + k) i).dir (timeDir n)) n b).eval env = 0 := by
    rw [eval_stretch hn hb, str_congr (y := fun _ => 0) (fun i hi => by simp [z i (.inl hi), eval, dir]) hb]
    simp [str]
  simp only [pot, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, dir, eval, dir_stretch, s0, s1,
    z (3 * n) (.inr le_rfl), z (3 * n + 1) (.inr (by omega)), z (3 * n + 2) (.inr (by omega))]
  norm_num

/-- **The k-th Euler-Lagrange expression of the text of L**, for every n ≥ 1. -/
theorem EL_chainL {n k : ℕ} (hn : 1 ≤ n) (hk : k < n) (env : ℕ → ℝ) :
    (EL n k (chainL n)).eval env = env (2 * n + k)
      - (slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env (k + 1))
        - slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env k)) := by
  have hT : ∀ i ∈ range n, (((kin (vel n i)).dir (basis (n + k))).dir (timeDir n)).eval env
      = env (2 * n + i) * unit k i := fun i hi => by
    have hi := mem_range.1 hi
    have ht : timeDir n (n + i) = .var (2 * n + i) := by
      unfold timeDir; rw [if_pos (by omega)]; congr 1; omega
    by_cases h : i = k
    · subst h
      simp [kin, vel, dir, eval, basis, unit, ht]
      ring
    · simp [kin, vel, dir, eval, basis, unit, ht, h]
  have hT0 : ∀ i ∈ range n, ((kin (vel n i)).dir (basis k)).eval env = 0 := fun i hi => by
    have hi := mem_range.1 hi
    simp [kin, vel, dir, eval, basis, show n + i ≠ k by omega]
  have hV : ∀ b ∈ range (n + 1), ((pot .var n b).map fun e => (e.dir (basis k)).eval env).sum
      = slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b) * str n (unit k) b := fun b hb => by
    have hb : b ≤ n := by have := mem_range.1 hb; omega
    rw [pot_dir hn hb env (w := basis k) fun j hj => by unfold basis; rw [if_neg (by omega)]]
    congr 1
    exact str_congr (fun i _ => by unfold basis unit; split_ifs <;> simp [eval]) hb
  have h1 : (dt n ((chainL n).deriv (n + k))).eval env = env (2 * n + k) := by
    rw [chainL, Expr.deriv, dt, lagE_map (f := fun e => ((e.dir (basis (n + k))).dir (timeDir n)).eval env)
      (by simp [dir, eval]) (fun _ _ => rfl) (fun _ _ => rfl), sum_congr rfl hT, sum_unit hk,
      sum_eq_zero fun b hb => pot_dir_vel hn (by have := mem_range.1 hb; omega) hk env, sub_zero]
  have h2 : ((chainL n).deriv k).eval env = -(slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env k)
        - slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env (k + 1))) := by
    rw [chainL, Expr.deriv, lagE_map (f := fun e => (e.dir (basis k)).eval env)
      (by simp [dir, eval]) (fun _ _ => rfl) (fun _ _ => rfl), sum_eq_zero hT0, sum_congr rfl hV,
      sum_str_unit hk fun b => slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b)]
    ring
  rw [EL, eval, h1, h2]; ring

/-! ### Side conditions: no junk values, no accelerations, units -/

/-- A variable, a constant, a sum, difference, product or negative of such, a power with a constant exponent ≥ 0, or a
quotient by a constant that is not 0. There is no junk value in it or in its derivatives. -/
lemma physOK_of_contOK (env : ℕ → ℝ) : ∀ e : Expr, e.contOK = true → e.physOK env
  | .var _, _ | .lit _, _ | .pi, _ => trivial
  | .neg a, h => physOK_of_contOK env a h
  | .add a b, h | .sub a b, h | .mul a b, h => by
      simp only [contOK, Bool.and_eq_true] at h
      exact ⟨physOK_of_contOK env a h.1, physOK_of_contOK env b h.2⟩
  | .div a b, h => by
      simp only [contOK, Bool.and_eq_true] at h
      refine ⟨physOK_of_contOK env a h.1, physOK_of_contOK env b ?_, ?_⟩ <;>
        cases b <;> simp_all [isNonzeroLit, contOK, eval]
  | .powi a n, h => by
      simp only [contOK, Bool.and_eq_true, decide_eq_true_eq] at h
      exact ⟨physOK_of_contOK env a h.1, .inl h.2⟩
  | .sqrt _, h | .rpow _ _, h => by simp [contOK] at h
  | .app f a, h => by
      cases f
      · exact physOK_of_contOK env a h
      · exact physOK_of_contOK env a h
      · exact physOK_of_contOK env a h
      · simp [contOK] at h

lemma stretch_ind {P : Expr → Prop} {q : ℕ → Expr} {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) (hq : ∀ i < n, P (q i))
    (h1 : ∀ a, P a → P (.neg a)) (h2 : ∀ a b, P a → P b → P (.sub a b)) : P (stretch q n b) := by
  unfold stretch
  split_ifs with h h'
  · exact hq 0 (by omega)
  · exact h1 _ (hq _ (by omega))
  · exact h2 _ _ (hq _ (by omega)) (hq _ (by omega))

lemma cont_sub {a b : Expr} (ha : a.contOK = true) (hb : b.contOK = true) : (Expr.sub a b).contOK = true := by
  simp [contOK, ha, hb]
lemma cont_add {a b : Expr} (ha : a.contOK = true) (hb : b.contOK = true) : (Expr.add a b).contOK = true := by
  simp [contOK, ha, hb]

lemma cont_stretch {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) : (stretch .var n b).contOK = true :=
  stretch_ind (P := fun e => e.contOK = true) hn hb (fun _ _ => rfl) (fun _ h => h) fun _ _ => cont_sub

lemma cont_pot {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) : ∀ e ∈ pot .var n b, e.contOK = true := by
  simp [pot, contOK, cont_stretch hn hb]

lemma cont_kin (n i : ℕ) : (kin (vel n i)).contOK = true := by simp [kin, vel, contOK, isNonzeroLit]

lemma cont_chainL {n : ℕ} (hn : 1 ≤ n) : (chainL n).contOK = true :=
  lagE_ind (P := fun e => e.contOK = true) (fun _ _ => cont_add) (fun _ _ => cont_sub) hn (fun i _ => cont_kin n i)
    fun _ hb => cont_pot hn hb

lemma cont_chainH {n : ℕ} (hn : 1 ≤ n) : (chainH n).contOK = true :=
  chainH_ind (P := fun e => e.contOK = true) (fun _ _ => cont_add) (fun i _ => cont_kin n i) fun _ hb => cont_pot hn hb

lemma cont_force {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) : (forceE n b).contOK = true := by
  simp [forceE, contOK, cont_stretch hn hb]

lemma diffOK_deriv {n : ℕ} (hn : 1 ≤ n) (k : ℕ) (env : ℕ → ℝ) : ((chainL n).deriv k).diffOK env := by
  have hB (i : ℕ) : (basis k i).contOK = true := by unfold basis; split_ifs <;> rfl
  have hS {b : ℕ} (hb : b ≤ n) : (stretch .var n b).diffOK env := diffOK_of_contOK env _ (cont_stretch hn hb)
  have hD {b : ℕ} (hb : b ≤ n) : (stretch (basis k) n b).diffOK env := diffOK_of_contOK env _
    (stretch_ind (P := fun e => e.contOK = true) hn hb (fun i _ => hB i) (fun _ h => h) fun _ _ => cont_sub)
  have hb (i : ℕ) : (basis k i).diffOK env := diffOK_of_contOK env _ (hB i)
  refine lagE_ind (P := fun e => (e.deriv k).diffOK env) (fun _ _ h h' => ⟨h, h'⟩) (fun _ _ h h' => ⟨h, h'⟩) hn
    (fun i _ => ?_) fun b hb' e he => ?_
  · simp [kin, vel, Expr.deriv, dir, diffOK, eval, hb]; norm_num
  · simp only [pot, List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl | rfl <;>
      simp [Expr.deriv, dir, diffOK, dir_stretch, hS hb', hb] <;> exact hD hb'

lemma domainOK_chainL {n : ℕ} (hn : 1 ≤ n) (env : ℕ → ℝ) : DomainOK n (chainL n) env :=
  ⟨diffOK_of_contOK env _ (cont_chainL hn), fun k _ => diffOK_deriv hn (n + k) env⟩

lemma vars_pot {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) : ∀ e ∈ pot .var n b, NoAccel n e := by
  have h : NoAccel n (stretch .var n b) := stretch_ind (P := NoAccel n) hn hb
    (fun i hi j hj => by simp only [vars, List.mem_singleton] at hj; omega) (fun _ h => h)
    fun _ _ h h' j hj => (List.mem_append.1 hj).elim (h j) (h' j)
  intro e he j hj
  simp only [pot, List.mem_cons, List.not_mem_nil, or_false] at he
  rcases he with rfl | rfl | rfl <;> simp only [vars, List.mem_append, List.mem_singleton] at hj <;>
    rcases hj with hj | hj <;> first | exact h j hj | omega

lemma vars_vel {n i : ℕ} (hi : i < n) : NoAccel n (vel n i) := fun j hj => by
  simp only [vel, vars, List.mem_singleton] at hj; omega

lemma vars_kin {n i : ℕ} (hi : i < n) : NoAccel n (kin (vel n i)) := fun j hj => by
  simp only [kin, vel, vars, List.mem_append, List.mem_singleton, List.not_mem_nil, or_false] at hj; omega

lemma noAccel_chainL {n : ℕ} (hn : 1 ≤ n) : NoAccel n (chainL n) :=
  lagE_ind (P := NoAccel n) (fun _ _ h h' j hj => (List.mem_append.1 hj).elim (h j) (h' j))
    (fun _ _ h h' j hj => (List.mem_append.1 hj).elim (h j) (h' j)) hn (fun _ hi => vars_kin hi) fun _ hb => vars_pot hn hb

lemma noAccel_chainH {n : ℕ} (hn : 1 ≤ n) : NoAccel n (chainH n) :=
  chainH_ind (P := NoAccel n) (fun _ _ h h' j hj => (List.mem_append.1 hj).elim (h j) (h' j)) (fun _ hi => vars_kin hi)
    fun _ hb => vars_pot hn hb

/-- The unit of an energy per mass. -/
def enD : Dim := ![2, 0, -2, 0, 0, 0, 0]

lemma dim_add {c : List Dim} {d : Dim} {a b : Expr} (ha : a.dimOf c = some d) (hb : b.dimOf c = some d) :
    (Expr.add a b).dimOf c = some d := by simp [dimOf, ha, hb]
lemma dim_sub {c : List Dim} {d : Dim} {a b : Expr} (ha : a.dimOf c = some d) (hb : b.dimOf c = some d) :
    (Expr.sub a b).dimOf c = some d := by simp [dimOf, ha, hb]

lemma dim_stretch {c : List Dim} {q : ℕ → Expr} {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n)
    (hq : ∀ i < n, (q i).dimOf c = some lenD) : (stretch q n b).dimOf c = some lenD :=
  stretch_ind (P := fun e => e.dimOf c = some lenD) hn hb hq (fun _ h => h) fun _ _ => dim_sub

lemma dim_lagE {c : List Dim} {q v : ℕ → Expr} {n : ℕ} (hn : 1 ≤ n) (hq : ∀ i < n, (q i).dimOf c = some lenD)
    (hv : ∀ i < n, (v i).dimOf c = some velD) (hc : ∀ j < 3, c[3 * n + j]? = coefD[j]?) :
    (lagE q v n).dimOf c = some enD := by
  refine lagE_ind (P := fun e => e.dimOf c = some enD) (fun _ _ => dim_add) (fun _ _ => dim_sub) hn (fun i hi => ?_)
    fun b hb e he => ?_
  · simp only [kin, dimOf, hv i hi, Option.map_some]; decide
  · have h0 := hc 0 (by omega)
    have h1 := hc 1 (by omega)
    have h2 := hc 2 (by omega)
    rw [add_zero] at h0
    simp only [pot, List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl | rfl <;> simp only [dimOf, h0, h1, h2, dim_stretch hn hb hq, Option.map_some] <;> decide

lemma units_len {n i : ℕ} (hi : i < n) : (units n)[i]? = some lenD := by
  unfold units; rw [List.getElem?_append_left (by simpa using hi)]; simp [hi]
lemma units_vel {n i : ℕ} (hi : i < n) : (units n)[n + i]? = some velD := by
  unfold units
  rw [List.getElem?_append_right (by simp), List.getElem?_append_left (by simpa using hi)]; simp [hi]
lemma units_acc {n i : ℕ} (hi : i < n) : (units n)[2 * n + i]? = some accD := by
  unfold units
  rw [List.getElem?_append_right (by simp; omega), List.getElem?_append_right (by simp; omega),
    List.getElem?_append_left (by simp; omega)]
  simp only [List.length_replicate]
  rw [show 2 * n + i - n - n = i by omega]; simp [hi]
lemma units_coef (n j : ℕ) : (units n)[3 * n + j]? = coefD[j]? := by
  unfold units
  rw [List.getElem?_append_right (by simp; omega), List.getElem?_append_right (by simp; omega),
    List.getElem?_append_right (by simp; omega)]
  congr 1; simp; omega

lemma dim_chainL {n : ℕ} (hn : 1 ≤ n) : (chainL n).dimOf (units n) = some enD :=
  dim_lagE hn (fun _ hi => units_len hi) (fun _ hi => units_vel hi) fun j _ => units_coef n j

lemma dim_chainH {n : ℕ} (hn : 1 ≤ n) : (chainH n).dimOf (units n) = some enD := by
  refine chainH_ind (P := fun e => e.dimOf (units n) = some enD) (fun _ _ => dim_add) (fun i hi => ?_) fun b hb e he => ?_
  · simp only [kin, vel, dimOf, units_vel hi, Option.map_some]; decide
  · have h0 := units_coef n 0
    rw [add_zero] at h0
    simp only [pot, List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl | rfl <;> simp only [dimOf, h0, units_coef, Option.map_some,
      dim_stretch (q := .var) hn hb (fun _ hi => units_len hi)] <;> decide

lemma dim_force {n b : ℕ} (hn : 1 ≤ n) (hb : b ≤ n) : (forceE n b).dimOf (units n) = some accD := by
  have h0 := units_coef n 0
  rw [add_zero] at h0
  simp only [forceE, dimOf, h0, units_coef, Option.map_some, dim_stretch (q := .var) hn hb (fun _ hi => units_len hi)]
  decide

lemma dim_eqn {n i : ℕ} (hn : 1 ≤ n) (hi : i < n) : (eqn n i).dimOK (units n) = true := by
  have h : (Expr.sub (forceE n (i + 1)) (forceE n i)).dimOf (units n) = some accD :=
    dim_sub (dim_force hn (by omega)) (dim_force hn (by omega))
  have h' : (Expr.var (2 * n + i)).dimOf (units n) = some accD := units_acc hi
  simp [Law.dimOK, eqn, h, h']

lemma dim_chainLd {n : ℕ} (hn : 1 ≤ n) : ((chainLd n).dimOf (unitsLd n)).isSome = true := by
  have hq (i : ℕ) (hi : i < 3 * n) : (unitsLd n)[i]? = some lenD := by
    unfold unitsLd; rw [List.getElem?_append_left (by simpa using hi)]; simp [hi]
  have hr (j : ℕ) : (unitsLd n)[3 * n + j]? = (coefD ++ [![0, 0, 1, 0, 0, 0, 0]])[j]? := by
    unfold unitsLd; rw [List.getElem?_append_right (by simp)]; simp
  have h : (lagE (midE n) (quotE n) n).dimOf (unitsLd n) = some enD := by
    refine dim_lagE hn (fun i hi => ?_) (fun i hi => ?_) fun j hj => ?_
    · simp only [midE, dimOf, hq i (by omega), hq (n + i) (by omega)]; decide
    · simp only [quotE, dimOf, hq i (by omega), hq (n + i) (by omega), hr 3]; decide
    · rw [hr]; exact List.getElem?_append_left (by simpa [coefD] using hj)
  simp only [chainLd, dimOf, h, hr 3]; decide

lemma domainForm_true (n : ℕ) : DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) := by
  refine ⟨fun env => ?_, rfl⟩
  simp [Domain]

/-! ### Links 1, 2 and 3, for every n ≥ 1 -/

/-- **Link 1**: the text of L gives the n equations of motion, for every n ≥ 1. -/
theorem link1_general {n : ℕ} (hn : 1 ≤ n) :
    dimsOK (units n) (chainL n) (chainEqs n) = true ∧ NoAccel n (chainL n) ∧
      DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧
      Verified n (chainL n) (fun _ : ℕ → ℝ => True) (chainEqs n) := by
  refine ⟨?_, noAccel_chainL hn, domainForm_true n, ⟨fun _ => 0, trivial⟩, fun env _ => ⟨domainOK_chainL hn env, ⟨?_, ?_⟩, ?_⟩⟩
  · simp only [dimsOK, dim_chainL hn, Option.isSome_some, Bool.true_and, List.all_eq_true, chainEqs, List.mem_map,
      List.mem_range]
    rintro _ ⟨i, hi, rfl⟩
    exact dim_eqn hn hi
  · exact physOK_of_contOK env _ (cont_chainL hn)
  · intro c hc
    simp only [chainEqs, List.mem_map, List.mem_range] at hc
    obtain ⟨i, hi, rfl⟩ := hc
    exact ⟨trivial, physOK_of_contOK env _ (cont_sub (cont_force hn (by omega)) (cont_force hn (by omega)))⟩
  · have key (i : ℕ) (hi : i < n) : (EL n i (chainL n)).eval env = 0 ↔ (eqn n i).Holds env := by
      rw [EL_chainL hn hi, sub_eq_zero]
      simp only [Law.Holds, eqn, eval, eval_force hn (show i + 1 ≤ n by omega), eval_force hn (show i ≤ n by omega)]
    constructor
    · intro h c hc
      simp only [chainEqs, List.mem_map, List.mem_range] at hc
      obtain ⟨i, hi, rfl⟩ := hc
      exact (key i hi).1 (h i hi)
    · intro h i hi
      exact (key i hi).2 (h _ (List.mem_map.2 ⟨i, List.mem_range.2 hi, rfl⟩))

lemma lamSum_range (n : ℕ) (L : Expr) (env : ℕ → ℝ) (g : ℕ → Expr) :
    ∀ m k : ℕ, lamSum n L env k ((List.range m).map fun i => g (k + i))
      = ∑ i ∈ range m, (g (k + i)).eval env * (EL n (k + i) L).eval env
  | 0, _ => by simp [lamSum]
  | m + 1, k => by
      have := lamSum_range n L env g m (k + 1)
      rw [List.range_succ_eq_map, List.map_cons, lamSum, List.map_map, Finset.sum_range_succ', add_comm]
      congr 1
      convert this using 2
      · exact List.map_congr_left fun i _ => by simp only [Function.comp]; congr 1; omega
      · rename_i i _; rw [show k + (i + 1) = k + 1 + i by omega]

/-- A sum of forces times stretches, by particles: Σ_b g_b s_b(v) = Σ_i v_i (g_i - g_(i+1)). -/
lemma sum_mul_str (g v : ℕ → ℝ) (n : ℕ) :
    ∑ b ∈ range (n + 1), g b * str n v b = ∑ i ∈ range n, v i * (g i - g (i + 1)) := by
  have h1 : ∑ b ∈ range (n + 1), g b * (if b < n then v b else 0) = ∑ i ∈ range n, g i * v i := by
    rw [Finset.sum_range_succ, if_neg (lt_irrefl n), mul_zero, add_zero]
    exact sum_congr rfl fun i hi => by rw [if_pos (mem_range.1 hi)]
  have h2 : ∑ b ∈ range (n + 1), g b * (if 0 < b then v (b - 1) else 0) = ∑ i ∈ range n, g (i + 1) * v i := by
    rw [Finset.sum_range_succ']; simp
  simp only [str, mul_sub, sum_sub_distrib, h1, h2]
  congr 1 <;> exact sum_congr rfl fun _ _ => mul_comm _ _

/-- dH/dt = Σ v_i EL_i. -/
theorem dt_chainH {n : ℕ} (hn : 1 ≤ n) (env : ℕ → ℝ) :
    (dt n (chainH n)).eval env = lamSum n (chainL n) env 0 ((List.range n).map (vel n)) := by
  have hl := lamSum_range n (chainL n) env (vel n) n 0
  simp only [zero_add] at hl
  rw [hl, dt, chainH_map (f := fun e => (e.dir (timeDir n)).eval env) (by simp [dir, eval]) (fun _ _ => rfl)]
  have hT : ∀ i ∈ range n, ((kin (vel n i)).dir (timeDir n)).eval env = env (n + i) * env (2 * n + i) := fun i hi => by
    have hi := mem_range.1 hi
    have ht : timeDir n (n + i) = .var (2 * n + i) := by
      unfold timeDir; rw [if_pos (by omega)]; congr 1; omega
    simp [kin, vel, dir, eval, ht]; ring
  have hV : ∀ b ∈ range (n + 1), ((pot .var n b).map fun e => (e.dir (timeDir n)).eval env).sum
      = slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b) * str n (fun i => env (n + i)) b := fun b hb => by
    have hb : b ≤ n := by have := mem_range.1 hb; omega
    rw [pot_dir hn hb env (w := timeDir n) fun j hj => by unfold timeDir; rw [if_neg (by omega)]]
    congr 1
    exact str_congr (fun i hi => by unfold timeDir; rw [if_pos (by omega), eval, add_comm]) hb
  rw [sum_congr rfl hT, sum_congr rfl hV,
    sum_mul_str (fun b => slope (env (3 * n)) (env (3 * n + 1)) (env (3 * n + 2)) (str n env b)), ← sum_add_distrib]
  refine sum_congr rfl fun i hi => ?_
  rw [EL_chainL hn (mem_range.1 hi)]
  simp only [vel, eval]; ring

/-- **Link 2**: the text of the energy is conserved, with the velocities as multipliers, for every n ≥ 1. -/
theorem link2_general {n : ℕ} (hn : 1 ≤ n) :
    ((chainL n).dimOf (units n)).isSome = true ∧ ((chainH n).dimOf (units n)).isSome = true ∧
      NoAccel n (chainL n) ∧ NoAccel n (chainH n) ∧ DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧
      ∃ lams : List Expr, lams.length = n ∧ (∀ l ∈ lams, NoAccel n l) ∧
        ConservedVerified n (chainL n) (fun _ : ℕ → ℝ => True) (chainH n) lams := by
  refine ⟨by rw [dim_chainL hn]; rfl, by rw [dim_chainH hn]; rfl, noAccel_chainL hn, noAccel_chainH hn, domainForm_true n,
    (List.range n).map (vel n), by simp, ?_, ⟨fun _ => 0, trivial⟩, fun env _ => ⟨domainOK_chainL hn env,
      physOK_of_contOK env _ (cont_chainL hn), diffOK_of_contOK env _ (cont_chainH hn),
      physOK_of_contOK env _ (cont_chainH hn), ?_, dt_chainH hn env⟩⟩
  · intro l hl
    obtain ⟨i, hi, rfl⟩ := List.mem_map.1 hl
    exact vars_vel (List.mem_range.1 hi)
  · intro l hl
    obtain ⟨i, _, rfl⟩ := List.mem_map.1 hl
    exact ⟨trivial, trivial⟩

/-- **Link 3**: the text of Ld has units, and it is the midpoint rule of the text of L, for every n ≥ 1. -/
theorem link3_general {n : ℕ} (hn : 1 ≤ n) :
    ((chainLd n).dimOf (unitsLd n)).isSome = true ∧ ∀ (a : ℕ → ℝ) (h : ℝ),
      Link3 (fun q v => (chainL n).eval (lagAt n a q v)) (fun q0 q1 => (chainLd n).eval (stepAt n a h q0 q1)) h :=
  ⟨dim_chainLd hn, fun a h q0 q1 => by simp only [chainLd_eval hn, chainL_eval hn, dlag]⟩

/-! ### From printed text to these expressions -/

/-- Are two expressions the same? For the operations that the chain has; false for any other. -/
def same : Expr → Expr → Bool
  | .var i, .var j => Nat.beq i j
  | .lit p, .lit q => decide (p = q)
  | .neg a, .neg b => same a b
  | .add a b, .add c d => same a c && same b d
  | .sub a b, .sub c d => same a c && same b d
  | .mul a b, .mul c d => same a c && same b d
  | .div a b, .div c d => same a c && same b d
  | .powi a n, .powi b m => same a b && decide (n = m)
  | _, _ => false

theorem eq_of_same : ∀ {a b : Expr}, same a b = true → a = b
  | .var i, b, h => by cases b <;> simp_all [same]
  | .lit p, b, h => by cases b <;> simp_all [same]
  | .neg a, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true] at h
      rw [eq_of_same h]
  | .add a c, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true, Bool.and_eq_true] at h
      rw [eq_of_same h.1, eq_of_same h.2]
  | .sub a c, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true, Bool.and_eq_true] at h
      rw [eq_of_same h.1, eq_of_same h.2]
  | .mul a c, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true, Bool.and_eq_true] at h
      rw [eq_of_same h.1, eq_of_same h.2]
  | .div a c, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true, Bool.and_eq_true] at h
      rw [eq_of_same h.1, eq_of_same h.2]
  | .powi a n, b, h => by
      cases b <;> simp only [same, Bool.false_eq_true, Bool.and_eq_true, decide_eq_true_eq] at h
      rw [eq_of_same h.1, h.2]
  | .pi, _, h | .sqrt _, _, h | .rpow _ _, _, h | .app _ _, _, h => by simp [same] at h

def sameLaws : List Law → List Law → Bool
  | [], [] => true
  | c :: cs, d :: ds => same c.lhs d.lhs && same c.rhs d.rhs && sameLaws cs ds
  | _, _ => false

theorem eq_of_sameLaws : ∀ {cs ds : List Law}, sameLaws cs ds = true → cs = ds
  | [], [], _ => rfl
  | ⟨a, b⟩ :: cs, ⟨a', b'⟩ :: ds, h => by
      simp only [sameLaws, Bool.and_eq_true] at h
      rw [eq_of_same h.1.1, eq_of_same h.1.2, eq_of_sameLaws h.2]
  | [], _ :: _, h | _ :: _, [], h => by simp [sameLaws] at h

/-- Link 1 for the printed text of a run. -/
theorem link1_of_same {n : ℕ} {c : List Dim} {L : Expr} {cs : List Law} (hn : 1 ≤ n) (hc : c = units n)
    (hL : same L (chainL n) = true) (hs : sameLaws cs (chainEqs n) = true) :
    dimsOK c L cs = true ∧ NoAccel n L ∧ DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧
      Verified n L (fun _ : ℕ → ℝ => True) cs := by
  rw [hc, eq_of_same hL, eq_of_sameLaws hs]; exact link1_general hn

/-- Link 2 for the printed text of a run. -/
theorem link2_of_same {n : ℕ} {c : List Dim} {L Q : Expr} (hn : 1 ≤ n) (hc : c = units n)
    (hL : same L (chainL n) = true) (hQ : same Q (chainH n) = true) :
    (L.dimOf c).isSome = true ∧ (Q.dimOf c).isSome = true ∧
      NoAccel n L ∧ NoAccel n Q ∧ DomainForm n (fun _ : ℕ → ℝ => True) ([] : List Atom) ∧
      ∃ lams : List Expr, lams.length = n ∧ (∀ l ∈ lams, NoAccel n l) ∧
        ConservedVerified n L (fun _ : ℕ → ℝ => True) Q lams := by
  rw [hc, eq_of_same hL, eq_of_same hQ]; exact link2_general hn

/-- `LF`, `HF` and `LdF` of a run are values of printed text. -/
theorem lag_of_same {n : ℕ} {L : Expr} {a : ℕ → ℝ} {at' : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ} (hn : 1 ≤ n)
    (hL : same L (chainL n) = true) (ha : at' = lagAt n a) :
    (fun q v => L.eval (at' q v)) = lag n (a 0) (a 1) (a 2) := by
  rw [eq_of_same hL, ha]; funext q v; exact chainL_eval hn a q v

theorem energy_of_same {n : ℕ} {H : Expr} {a : ℕ → ℝ} {at' : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ} (hn : 1 ≤ n)
    (hH : same H (chainH n) = true) (ha : at' = lagAt n a) :
    (fun q p => H.eval (at' q p)) = energy n (a 0) (a 1) (a 2) := by
  rw [eq_of_same hH, ha]; funext q p; exact chainH_eval hn a q p

theorem dlag_of_same {n : ℕ} {Ld : Expr} {a : ℕ → ℝ} {h : ℝ} {at' : (ℕ → ℝ) → (ℕ → ℝ) → ℕ → ℝ} (hn : 1 ≤ n)
    (hd : same Ld (chainLd n) = true) (ha : at' = stepAt n a h) :
    (fun q0 q1 => Ld.eval (at' q0 q1)) = dlag n (a 0) (a 1) (a 2) h := by
  rw [eq_of_same hd, ha]; funext q0 q1; exact chainLd_eval hn a h q0 q1

theorem units_of_same {n : ℕ} {Ld : Expr} {c : List Dim} (hn : 1 ≤ n) (hc : c = unitsLd n)
    (hd : same Ld (chainLd n) = true) : (Ld.dimOf c).isSome = true := by
  rw [hc, eq_of_same hd]; exact dim_chainLd hn

/-! ### Another Lagrangian: the kernel finds a point where it differs, in fractions -/

def powQ (x : ℚ) : ℕ → ℚ
  | 0 => 1
  | k + 1 => powQ x k * x

/-- The operations that `evalQ` handles. -/
def okQ : Expr → Bool
  | .var _ => true
  | .lit _ => true
  | .neg a => okQ a
  | .add a b => okQ a && okQ b
  | .sub a b => okQ a && okQ b
  | .mul a b => okQ a && okQ b
  | .div a b => okQ a && okQ b
  | .powi a k => okQ a && decide (0 ≤ k)
  | _ => false

def evalQ (env : ℕ → ℚ) : Expr → ℚ
  | .var i => env i
  | .lit q => q
  | .neg a => -evalQ env a
  | .add a b => evalQ env a + evalQ env b
  | .sub a b => evalQ env a - evalQ env b
  | .mul a b => evalQ env a * evalQ env b
  | .div a b => evalQ env a / evalQ env b
  | .powi a k => powQ (evalQ env a) k.toNat
  | _ => 0

lemma powQ_eq (x : ℚ) : ∀ k : ℕ, powQ x k = x ^ k
  | 0 => by rw [powQ, pow_zero]
  | k + 1 => by rw [powQ, powQ_eq x k, pow_succ]

lemma evalQ_eq (env : ℕ → ℚ) : ∀ e : Expr, okQ e = true → ((evalQ env e : ℚ) : ℝ) = e.eval fun i => (env i : ℝ)
  | .var _, _ => rfl
  | .lit _, _ => rfl
  | .neg a, h => by rw [evalQ, Rat.cast_neg, evalQ_eq env a h]; rfl
  | .add a b, h => by
      simp only [okQ, Bool.and_eq_true] at h
      rw [evalQ, Rat.cast_add, evalQ_eq env a h.1, evalQ_eq env b h.2]; rfl
  | .sub a b, h => by
      simp only [okQ, Bool.and_eq_true] at h
      rw [evalQ, Rat.cast_sub, evalQ_eq env a h.1, evalQ_eq env b h.2]; rfl
  | .mul a b, h => by
      simp only [okQ, Bool.and_eq_true] at h
      rw [evalQ, Rat.cast_mul, evalQ_eq env a h.1, evalQ_eq env b h.2]; rfl
  | .div a b, h => by
      simp only [okQ, Bool.and_eq_true] at h
      rw [evalQ, Rat.cast_div, evalQ_eq env a h.1, evalQ_eq env b h.2]; rfl
  | .powi a k, h => by
      simp only [okQ, Bool.and_eq_true, decide_eq_true_eq] at h
      obtain ⟨m, rfl⟩ := Int.eq_ofNat_of_zero_le h.2
      rw [evalQ, powQ_eq, Rat.cast_pow, evalQ_eq env a h.1, Int.toNat_natCast, Expr.eval, zpow_natCast]
  | .pi, h => by simp [okQ] at h
  | .sqrt _, h => by simp [okQ] at h
  | .rpow _ _, h => by simp [okQ] at h
  | .app _ _, h => by simp [okQ] at h

/-- `lagAt` in fractions. -/
def lagAtQ (n : ℕ) (a q v : ℕ → ℚ) : ℕ → ℚ := fun k => if k < n then q k else if k < 2 * n then v (k - n) else a (k - 3 * n)

lemma lagAtQ_eq (n : ℕ) (a q v : ℕ → ℚ) :
    (fun i => ((lagAtQ n a q v i : ℚ) : ℝ)) = lagAt n (fun i => (a i : ℝ)) (fun i => (q i : ℝ)) (fun i => (v i : ℝ)) := by
  funext i
  unfold lagAtQ lagAt
  split_ifs <;> rfl

/-- L is not the chain, because it has another value at one point. -/
theorem not_lagrangian {n : ℕ} (hn : 1 ≤ n) (a q v : ℕ → ℚ) {L : Expr}
    (h : (okQ L && okQ (chainL n) && decide (evalQ (lagAtQ n a q v) L ≠ evalQ (lagAtQ n a q v) (chainL n))) = true) :
    ¬ ∀ a : ℕ → ℝ, IsLagrangian n (fun q v => L.eval (lagAt n a q v)) (a 0) (a 1) (a 2) := by
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  intro k
  apply h.2
  have e : L.eval (lagAt n (fun i => (a i : ℝ)) (fun i => (q i : ℝ)) (fun i => (v i : ℝ))) =
      (chainL n).eval (lagAt n (fun i => (a i : ℝ)) (fun i => (q i : ℝ)) (fun i => (v i : ℝ))) :=
    (k (fun i => (a i : ℝ)) (fun i => (q i : ℝ)) (fun i => (v i : ℝ))).trans
      (chainL_eval hn (fun i => (a i : ℝ)) (fun i => (q i : ℝ)) (fun i => (v i : ℝ))).symm
  rw [← lagAtQ_eq, ← evalQ_eq _ _ h.1.1, ← evalQ_eq _ _ h.1.2] at e
  exact_mod_cast e

end PhysVerify.LagrangianToCode.StepBound.Links.General
