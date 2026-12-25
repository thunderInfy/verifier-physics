/-!
# The tree of the chain unrolls to `chainProg`, for every number of particles and of rounds

Nothing here is trusted; the kernel checks it. `CLoopReader.parse` returns a small tree with the loops kept. `chainTree n D J`
is the tree of one step of the chain. `unroll_chainTree` says that its meaning is `chainProg n D J`, for all `n ≥ 1`, `D` and
`J`. So for one file the kernel only compares two trees, whose size does not depend on `n` or `J`, and never unrolls a loop.
-/

namespace PhysVerify.LagrangianToCode.CLoopReader

open CReader (prelude toList_of)
open StepBound

deriving instance DecidableEq for Assign
deriving instance DecidableEq for Item

/-! ### The tree of one step of the chain -/

/-- The stretches of the springs, from `r` on, when particle 0 is at variable `x`. -/
def stretchT (n x r : ℕ) : List Assign :=
  [⟨1, r, .var (2 * x)⟩,
   ⟨n - 1, r + 1, .sub (.var (2 * (x + 1) + 1)) (.var (2 * x + 1))⟩,
   ⟨1, r + n, .neg (.var (2 * (x + (n - 1))))⟩]

/-- `q_i + h * m_i`. -/
def placeT (n : ℕ) : Expr := .add (.var 1) (.mul (.var (2 * (2 * n))) (.var (2 * mV n 0 + 1)))

/-- `D` reads `t_r[i]` for variable 0 and `t_s[i]` for variable 6. -/
def slopeVar (n k : ℕ) : ℕ := if k = 0 then 2 * rV n 0 + 1 else if k = 6 then 2 * sV n 0 + 1 else 2 * k

def roundT (n : ℕ) (D : Expr) : List Assign :=
  ⟨n, yV n 0, placeT n⟩ :: stretchT n (yV n 0) (sV n 0) ++
  [⟨n + 1, dV n 0, rename (slopeVar n) D⟩,
   ⟨n, mV n 0, .sub (.var (2 * n + 1)) (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var (2 * (2 * n))))
      (.sub (.var (2 * dV n 0 + 1)) (.var (2 * dV n 1 + 1))))⟩]

def chainTree (n : ℕ) (D : Expr) (J : ℕ) : List Item :=
  (stretchT n 0 (rV n 0)).map .assign ++
  [.assign ⟨n, mV n 0, .var (2 * n + 1)⟩,
   .rounds J (roundT n D),
   .assign ⟨n, 0, placeT n⟩,
   .assign ⟨n, n, .sub (.mul (.lit (2 : ℚ)) (.var (2 * mV n 0 + 1))) (.var (2 * n + 1))⟩]

/-! ### What it means -/

lemma place_even (k v : ℕ) : place k (.var (2 * v)) = .var v := by simp [place]

lemma place_odd (k v : ℕ) : place k (.var (2 * v + 1)) = .var (v + k) := by
  have h : (2 * v + 1) / 2 = v := by omega
  simp [place, h, Nat.add_mod]

lemma place_one (k : ℕ) : place k (.var 1) = .var k := by simpa using place_odd k 0

lemma place_slope (n k : ℕ) (D : Expr) : place k (rename (slopeVar n) D) = rename (springVar n k) D := by
  induction D with
  | var i =>
    simp only [rename, slopeVar, springVar]
    split_ifs
    · rw [place_odd]; rfl
    · rw [place_odd]; rfl
    · rw [place_even]
  | _ => simp_all [rename, place]

lemma unroll_eq_loop {c t : ℕ} {b : Expr} {x : ℕ → ℕ} {e : ℕ → Expr} (hx : ∀ k, t + k = x k)
    (he : ∀ k, place k b = e k) : (Assign.mk c t b).unroll = loop c x e := by
  simp only [Assign.unroll, loop, hx, he]

lemma unroll_stretch {n : ℕ} (hn : 1 ≤ n) (x r : ℕ) {xs rs : ℕ → ℕ} (hx : ∀ i, xs i = x + i) (hr : ∀ i, rs i = r + i) :
    (stretchT n x r).flatMap Assign.unroll = loop (n + 1) rs (stretchE n xs) := by
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by omega⟩
  have mid : (List.range m).map (fun k => (r + 1 + k, place k (.sub (.var (2 * (x + 1) + 1)) (.var (2 * x + 1))))) =
      (List.range m).map (fun k => (rs (k + 1), stretchE (m + 1) xs (k + 1))) := by
    refine List.map_congr_left fun k hk => ?_
    have hk : k ≠ m := (List.mem_range.1 hk).ne
    simp only [place, stretchE, hx, hr]
    simp [hk, Nat.add_mod, show (2 * (x + 1) + 1) / 2 = x + 1 by omega, show (2 * x + 1) / 2 = x by omega]
    omega
  rw [loop, List.range_succ_eq_map, List.range_succ]
  simp only [stretchT, List.flatMap_cons, List.flatMap_nil, Assign.unroll, Nat.add_sub_cancel, mid]
  simp [place, stretchE, hx, hr, Function.comp_def]

/-- **The tree of the chain means `chainProg n D J`.** For all `n ≥ 1`, all `D` and all `J`. -/
theorem unroll_chainTree {n : ℕ} (hn : 1 ≤ n) (D : Expr) (J : ℕ) : unroll (chainTree n D J) = chainProg n D J := by
  have hq : ∀ k, place k (placeT n) = .add (.var k) (.mul (.var (2 * n)) (.var (mV n k))) := by
    intro k
    simp only [placeT, place.eq_3, place.eq_5, place_one, place_even, place_odd]
    rfl
  have one : (roundT n D).flatMap Assign.unroll = chainIter n D := by
    rw [roundT, List.flatMap_append, List.flatMap_cons,
      unroll_stretch hn (yV n 0) (sV n 0) (xs := yV n) (rs := sV n) (fun _ => rfl) (fun _ => rfl),
      unroll_eq_loop (t := yV n 0) (x := yV n) (fun _ => rfl) hq]
    simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil]
    rw [unroll_eq_loop (t := dV n 0) (x := dV n) (fun _ => rfl) (fun k => place_slope n k D),
      unroll_eq_loop (t := mV n 0) (x := mV n) (e := fun i => .sub (.var (n + i))
        (.mul (.mul (.lit ((1 : ℚ) / 2)) (.var (2 * n))) (.sub (.var (dV n i)) (.var (dV n (i + 1))))))
        (fun _ => rfl) ?_]
    · simp only [chainIter, List.append_assoc]
    · intro k
      simp only [place.eq_4, place.eq_5, place.eq_11, place_even, place_odd]
      simp only [dV, Nat.add_assoc, Nat.zero_add, Nat.add_zero, Nat.add_comm 1 k]
  have maps : ∀ l : List Assign, (l.map Item.assign).flatMap Item.unroll = l.flatMap Assign.unroll := by
    intro l; simp only [List.flatMap_map, Item.unroll]
  rw [unroll, chainTree, List.flatMap_append, maps,
    unroll_stretch hn 0 (rV n 0) (xs := id) (rs := rV n) (fun _ => (Nat.zero_add _).symm) (fun _ => rfl)]
  simp only [List.flatMap_cons, List.flatMap_nil, List.append_nil, Item.unroll, one]
  rw [unroll_eq_loop (t := mV n 0) (x := mV n) (e := fun i => .var (n + i)) (fun _ => rfl) (fun k => place_odd k n),
    unroll_eq_loop (t := 0) (x := id) (fun k => Nat.zero_add k) hq,
    unroll_eq_loop (t := n) (x := fun i => n + i) (e := fun i => .sub (.mul (.lit 2) (.var (mV n i))) (.var (n + i)))
      (fun _ => rfl) (fun k => by simp only [place.eq_4, place.eq_5, place.eq_11, place_odd]; rfl)]
  simp only [chainProg, List.append_assoc]

/-! ### From a run on the characters to the text -/

variable {nz m : ℕ} {s : String} {l p : List Char}

/-- The kernel runs `parse` on the characters; the unrolling is the theorem above. -/
theorem of_tree {T : List Item} {P : Prog} (hT : unroll T = P) (hs : s = String.ofList l) (hp : prelude = String.ofList p)
    (h : parse nz m p l = some T) : readLoops nz m s = some P := by
  rw [readLoops, toList_of hs, toList_of hp, h, Option.map_some, hT]

theorem refused (hs : s = String.ofList l) (hp : prelude = String.ofList p) (h : parse nz m p l = none) :
    readLoops nz m s = none := by
  rw [readLoops, toList_of hs, toList_of hp, h, Option.map_none]

/-- The text is read, but as a program other than `P₀`. Here the kernel unrolls the tree, up to the first difference. -/
theorem another {P₀ : Prog} (hs : s = String.ofList l) (hp : prelude = String.ofList p)
    (h : (parse nz m p l).any (fun T => decide (unroll T ≠ P₀)) = true) :
    ∃ P, readLoops nz m s = some P ∧ P ≠ P₀ := by
  cases hr : parse nz m p l with
  | none => simp [hr] at h
  | some T =>
    rw [hr] at h
    exact ⟨unroll T, of_tree rfl hs hp hr, of_decide_eq_true h⟩

/-- Closes `readLoops nz m x = some (chainProg n D J)` for a string constant `x`, by a comparison of two trees. -/
macro "read_chain " x:ident : tactic => `(tactic| set_option maxRecDepth 1000000 in
  exact of_tree (unroll_chainTree (by decide) _ _) (text% $x) (text% prelude) (by decide +kernel))

/-- Closes `readLoops nz m x = none`. -/
macro "loops_refused " x:ident : tactic => `(tactic| set_option maxRecDepth 1000000 in
  exact refused (text% $x) (text% prelude) (by decide +kernel))

/-- Closes `∃ P, readLoops nz m x = some P ∧ P ≠ P₀`. -/
macro "loops_another " x:ident : tactic => `(tactic| set_option maxRecDepth 1000000 in
  exact another (text% $x) (text% prelude) (by decide +kernel))

end PhysVerify.LagrangianToCode.CLoopReader
