import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-!
# A checker for subdivision proofs of polynomial inequalities with one square root

A cone is given by its generators, and a point of it by nonnegative weights `e`. The inequality `0 ≤ target` is wanted
where a list of constraints is positive; target and constraints may contain one square root `q` linearly. A `Tree` cuts
the cone into smaller ones and gives a reason for each. `check` tests the reasons with integer arithmetic and
`check_sound` proves, once, that a tree that passes proves the inequality. The tree is data: nothing in it is trusted.
This file knows nothing about any scheme.
-/

namespace Cone

/-! ## Working out a value once

The kernel replaces a variable by the term it stands for, not by its value, so a term that is used twice is worked out
twice or kept in a cache. `force p k` is `k p`, but by recursion on `p`, so `k` gets a polynomial written out in full. -/

/-- `k n`, after `n` has been worked out. -/
noncomputable def forceNat {α : Type} (n : ℕ) (k : ℕ → α) : α := Nat.rec (k 0) (fun m _ => k (Nat.succ m)) n

theorem forceNat_eq {α : Type} (n : ℕ) (k : ℕ → α) : forceNat n k = k n := by cases n <;> rfl

noncomputable def forceInt {α : Type} (z : Int) (k : Int → α) : α :=
  Int.rec (fun n => forceNat n fun n => k (.ofNat n)) (fun n => forceNat n fun n => k (.negSucc n)) z

theorem forceInt_eq {α : Type} (z : Int) (k : Int → α) : forceInt z k = k z := by
  cases z with
  | ofNat n => exact forceNat_eq n fun n => k (.ofNat n)
  | negSucc n => exact forceNat_eq n fun n => k (.negSucc n)

/-- `m - (n + 1)`. -/
noncomputable def subSucc (m n : ℕ) : Int :=
  Bool.rec (.ofNat (Nat.sub m (Nat.succ n))) (.negSucc (Nat.sub n m)) (Nat.ble m n)

theorem subSucc_eq (m n : ℕ) : subSucc m n = Int.ofNat m + Int.negSucc n := by
  unfold subSucc
  cases h : Nat.ble m n with
  | false =>
    have : ¬ m ≤ n := fun h' => by rw [Nat.ble_eq_true_of_le h'] at h; cases h
    simp only [Int.ofNat_eq_natCast, Nat.sub_eq, Nat.succ_eq_add_one, Int.negSucc_eq]
    omega
  | true =>
    have : m ≤ n := Nat.le_of_ble_eq_true h
    simp only [Int.ofNat_eq_natCast, Nat.sub_eq, Int.negSucc_eq]
    omega

/-- `a + b`, in steps the kernel does on whole numbers. -/
noncomputable def addInt (a b : Int) : Int :=
  Int.rec (fun m => Int.rec (fun n => .ofNat (Nat.add m n)) (fun n => subSucc m n) b)
    (fun m => Int.rec (fun n => subSucc n m) (fun n => .negSucc (Nat.succ (Nat.add m n))) b) a

theorem addInt_eq (a b : Int) : addInt a b = a + b := by
  cases a <;> cases b
  · rfl
  · exact subSucc_eq _ _
  · exact (subSucc_eq _ _).trans (Int.add_comm _ _)
  · rfl

/-- `a * b`, likewise. -/
noncomputable def mulInt (a b : Int) : Int :=
  Int.rec (fun m => Int.rec (fun n => .ofNat (Nat.mul m n)) (fun n => negNat (Nat.mul m (Nat.succ n))) b)
    (fun m => Int.rec (fun n => negNat (Nat.mul (Nat.succ m) n))
      (fun n => .ofNat (Nat.mul (Nat.succ m) (Nat.succ n))) b) a
where
  negNat (n : ℕ) : Int := Nat.rec (.ofNat 0) (fun k _ => .negSucc k) n

theorem negNat_eq (n : ℕ) : mulInt.negNat n = -(n : Int) := by cases n <;> rfl

theorem mulInt_eq (a b : Int) : mulInt a b = a * b := by
  cases a <;> cases b
  · rfl
  · refine (negNat_eq _).trans ?_
    simp only [Nat.mul_eq, Nat.succ_eq_add_one, Int.ofNat_eq_natCast, Int.negSucc_eq]
    push_cast
    ring
  · refine (negNat_eq _).trans ?_
    simp only [Nat.mul_eq, Nat.succ_eq_add_one, Int.ofNat_eq_natCast, Int.negSucc_eq]
    push_cast
    ring
  · rfl

/-- `k` if `z` is zero, `l` if not. -/
noncomputable def ifZero {α : Type} (z : Int) (k l : α) : α :=
  Int.rec (fun n => Nat.rec k (fun _ _ => l) n) (fun _ => l) z

theorem ifZero_eq {α : Type} (z : Int) (k l : α) : ifZero z k l = if z = 0 then k else l := by
  cases z with
  | ofNat n => cases n <;> rfl
  | negSucc n => rfl

/-! ## Polynomials: `c z` is a constant, `x p q` is `p + (first variable) * q`, with `p` in the later variables -/

inductive Poly where
  | c (z : Int)
  | x (p q : Poly)

namespace Poly

def eval : Poly → (ℕ → ℝ) → ℝ
  | c z, _ => z
  | x p q, e => p.eval (fun i => e (i + 1)) + e 0 * q.eval e

/-! The next functions are written with the recursor, which is what the kernel runs, and not by pattern matching, which
it would have to unfold first. The equations are the lemmas marked `simp`. -/

noncomputable def addC (z : Int) (p : Poly) : Poly :=
  ifZero z p (Poly.rec (fun w => c (addInt z w)) (fun _ q hp _ => x hp q) p)

noncomputable def add (p : Poly) : Poly → Poly :=
  Poly.rec (fun z r => addC z r)
    (fun p q hp hq r => Poly.rec (fun w => x (addC w p) q) (fun p' q' _ _ => x (hp p') (hq q')) r) p

@[simp] theorem add_c (z : Int) (r : Poly) : add (c z) r = addC z r := rfl
@[simp] theorem add_x_c (p q : Poly) (w : Int) : add (x p q) (c w) = x (addC w p) q := rfl
@[simp] theorem add_x_x (p q p' q' : Poly) : add (x p q) (x p' q') = x (add p p') (add q q') := rfl

noncomputable def smul (z : Int) (p : Poly) : Poly :=
  ifZero z (c 0) (Poly.rec (fun w => c (mulInt z w)) (fun _ _ hp hq => x hp hq) p)

/-- Apply `f` to the part of every coefficient that does not contain the first variable. -/
noncomputable def low (f : Poly → Poly) (p : Poly) : Poly :=
  Poly.rec (fun z => x (f (c z)) (c 0)) (fun p _ _ hq => x (f p) hq) p

@[simp] theorem low_c (f : Poly → Poly) (z : Int) : low f (c z) = x (f (c z)) (c 0) := rfl
@[simp] theorem low_x (f : Poly → Poly) (p q : Poly) : low f (x p q) = x (f p) (low f q) := rfl

/-- `k p`, after `p` has been worked out. -/
noncomputable def force {α : Type} (p : Poly) : (Poly → α) → α :=
  Poly.rec (fun z k => forceInt z fun z => k (c z)) (fun _ _ hp hq k => hp fun p => hq fun q => k (x p q)) p

@[simp] theorem force_eq {α : Type} (p : Poly) (k : Poly → α) : force p k = k p := by
  induction p generalizing k with
  | c z => exact forceInt_eq z fun z => k (c z)
  | x p q hp hq => exact (hp _).trans (hq _)

noncomputable def mulOut (p : Poly) : Poly → Poly :=
  Poly.rec (fun z r => smul z r) (fun _ _ hp hq r => add (low hp r) (x (c 0) (hq r))) p

@[simp] theorem mulOut_c (z : Int) (r : Poly) : mulOut (c z) r = smul z r := rfl
@[simp] theorem mulOut_x (p q r : Poly) : mulOut (x p q) r = add (low (mulOut p) r) (x (c 0) (mulOut q r)) := rfl

noncomputable def mul (p r : Poly) : Poly := force p fun p => force r fun r => mulOut p r

/-- All coefficients are nonnegative. -/
noncomputable def nonneg (p : Poly) : Bool :=
  Poly.rec (fun z => Int.rec (fun _ => true) (fun _ => false) z) (fun _ _ hp hq => Bool.rec false hq hp) p

theorem nonneg_x (p q : Poly) : nonneg (x p q) = (nonneg p && nonneg q) := by
  rw [show nonneg (x p q) = Bool.rec (motive := fun _ => Bool) false (nonneg q) (nonneg p) from rfl]
  cases nonneg p <;> rfl

def isZero : Poly → Bool
  | c (.ofNat n) => Nat.beq n 0
  | c (.negSucc _) => false
  | x p q => isZero p && isZero q

/-- The linear form with these coefficients. -/
def lin : List Int → Poly
  | [] => c 0
  | z :: zs => x (lin zs) (c z)

@[simp] theorem eval_c (z : Int) (e : ℕ → ℝ) : (c z).eval e = z := rfl

theorem eval_addC (z : Int) (p : Poly) (e : ℕ → ℝ) : (addC z p).eval e = z + p.eval e := by
  rw [addC, ifZero_eq]
  split_ifs with hz
  · simp [hz]
  · induction p generalizing e with
    | c w => exact (congrArg _ (addInt_eq z w)).trans (Int.cast_add z w)
    | x p q hp _ => exact (congrArg (· + e 0 * q.eval e) (hp _)).trans (add_assoc _ _ _)

@[simp] theorem eval_add (p r : Poly) (e : ℕ → ℝ) : (add p r).eval e = p.eval e + r.eval e := by
  induction p generalizing r e with
  | c z => exact eval_addC z r e
  | x p q hp hq =>
    cases r with
    | c w => simp only [add_x_c, eval, eval_addC]; ring
    | x p' q' => simp only [add_x_x, eval, hp, hq]; ring

@[simp] theorem eval_smul (z : Int) (p : Poly) (e : ℕ → ℝ) : (smul z p).eval e = z * p.eval e := by
  rw [smul, ifZero_eq]
  split_ifs with hz
  · simp [hz]
  · induction p generalizing e with
    | c w => exact (congrArg _ (mulInt_eq z w)).trans (Int.cast_mul z w)
    | x p q hp hq =>
      refine (congrArg₂ (fun a b => a + e 0 * b) (hp _) (hq _)).trans ?_
      simp only [eval]
      ring

theorem eval_low (f : Poly → Poly) (v : ℝ) (e : ℕ → ℝ)
    (h : ∀ r, (f r).eval (fun i => e (i + 1)) = v * r.eval (fun i => e (i + 1))) (r : Poly) :
    (low f r).eval e = v * r.eval e := by
  induction r with
  | c z => simp only [low_c, eval, h]; push_cast; ring
  | x p q _ hq => simp only [low_x, eval, h, hq]; ring

theorem eval_mulOut (p r : Poly) (e : ℕ → ℝ) : (mulOut p r).eval e = p.eval e * r.eval e := by
  induction p generalizing r e with
  | c z => exact eval_smul z r e
  | x p q hp hq =>
    simp only [mulOut_x, eval_add, eval, hq]
    rw [eval_low (mulOut p) _ e fun r => hp r _]
    push_cast
    ring

@[simp] theorem eval_mul (p r : Poly) (e : ℕ → ℝ) : (mul p r).eval e = p.eval e * r.eval e := by
  rw [mul, force_eq, force_eq, eval_mulOut]

theorem nonneg_sound {p : Poly} (h : nonneg p = true) {e : ℕ → ℝ} (he : ∀ i, 0 ≤ e i) : 0 ≤ p.eval e := by
  induction p generalizing e with
  | c z => cases z with
    | ofNat n =>
      rw [eval_c]
      exact Int.cast_nonneg (Int.natCast_nonneg n)
    | negSucc n => cases h
  | x p q hp hq =>
    simp only [nonneg_x, Bool.and_eq_true] at h
    exact add_nonneg (hp h.1 fun i => he _) (mul_nonneg (he 0) (hq h.2 he))

theorem isZero_sound {p : Poly} (h : isZero p = true) (e : ℕ → ℝ) : p.eval e = 0 := by
  induction p generalizing e with
  | c z => cases z with
    | ofNat n => simp [Nat.eq_of_beq_eq_true h]
    | negSucc n => cases h
  | x p q hp hq =>
    simp only [isZero, Bool.and_eq_true] at h
    simp [eval, hp h.1, hq h.2]

theorem eval_lin (l : List Int) (e : ℕ → ℝ) :
    (lin l).eval e = ∑ k ∈ Finset.range l.length, (l.getD k 0 : ℝ) * e k := by
  induction l generalizing e with
  | nil => simp [lin]
  | cons z zs ih =>
    rw [List.length_cons, Finset.sum_range_succ', lin, eval, ih]
    simp [mul_comm]

end Poly
open Poly

/-! ## Numbers `a + q b` with a square root `q` -/

abbrev Surd := Poly × Poly

noncomputable def Surd.force {α : Type} (s : Surd) (k : Surd → α) : α := s.1.force fun a => s.2.force fun b => k (a, b)

@[simp] theorem Surd.force_eq {α : Type} (s : Surd) (k : Surd → α) : s.force k = k s := by
  rw [Surd.force, Poly.force_eq, Poly.force_eq]

noncomputable def Surd.eval (s : Surd) (e : ℕ → ℝ) (q : ℝ) : ℝ := s.1.eval e + q * s.2.eval e

/-- `K * q` lies between the linear forms `lo` and `hi`. -/
structure Bounds where
  lo : List Int
  hi : List Int
  K : ℕ

/-- The bounds are right for `q = √R`, by the coefficients of `K²R - lo²` and `hi² - K²R`. -/
noncomputable def boundsOk (R : Poly) : Option Bounds → Bool
  | none => true
  | some b => Nat.blt 0 b.K && nonneg (lin b.hi) &&
      nonneg (add (smul (Int.ofNat (b.K * b.K)) R) (smul (-1) (mul (lin b.lo) (lin b.lo)))) &&
      nonneg (add (mul (lin b.hi) (lin b.hi)) (smul (-Int.ofNat (b.K * b.K)) R))

/-- `a + q b` has nonnegative coefficients at both ends of the bounds for `q`. -/
noncomputable def surdNonneg : Option Bounds → Surd → Bool
  | none, s => isZero s.2 && nonneg s.1
  | some b, s => s.2.force fun t => (smul (Int.ofNat b.K) s.1).force fun r =>
      nonneg (add r (mul (lin b.lo) t)) && nonneg (add r (mul (lin b.hi) t))

theorem surdNonneg_sound {R : Poly} {b : Option Bounds} {s : Surd} (hb : boundsOk R b = true)
    (hs : surdNonneg b s = true) {e : ℕ → ℝ} (he : ∀ i, 0 ≤ e i) {q : ℝ} (hq : 0 ≤ q) (hR : q ^ 2 = R.eval e) :
    0 ≤ s.eval e q := by
  cases b with
  | none =>
    simp only [surdNonneg, Bool.and_eq_true] at hs
    simpa [Surd.eval, isZero_sound hs.1] using nonneg_sound hs.2 he
  | some b =>
    simp only [surdNonneg, Poly.force_eq, boundsOk, Bool.and_eq_true] at hs hb
    obtain ⟨⟨⟨hK, h1⟩, h2⟩, h3⟩ := hb
    have hK : (0 : ℝ) < b.K := by exact_mod_cast (Nat.blt_eq ▸ hK : 0 < b.K)
    have h1 := nonneg_sound h1 he
    have h2 := nonneg_sound h2 he
    have h3 := nonneg_sound h3 he
    have s1 := nonneg_sound hs.1 he
    have s2 := nonneg_sound hs.2 he
    simp only [eval_add, eval_smul, eval_mul, ← hR, Int.ofNat_eq_natCast] at h2 h3 s1 s2
    push_cast at h2 h3 s1 s2
    have lo : (lin b.lo).eval e ≤ b.K * q := le_of_sq_le (by positivity) (by nlinarith)
    have hi : b.K * q ≤ (lin b.hi).eval e := le_of_sq_le h1 (by nlinarith)
    have : 0 ≤ b.K * s.1.eval e + b.K * q * s.2.eval e := by
      rcases le_total 0 (s.2.eval e) with h | h
      · linarith [mul_le_mul_of_nonneg_right lo h]
      · linarith [mul_le_mul_of_nonpos_right hi h]
    refine nonneg_of_mul_nonneg_right (a := (b.K : ℝ)) ?_ hK
    rw [Surd.eval]
    linarith
where
  le_of_sq_le {a b : ℝ} (hb : 0 ≤ b) (h : a ^ 2 ≤ b ^ 2) : a ≤ b := le_of_abs_le (abs_le_of_sq_le_sq h hb)

noncomputable def Surd.mul (R : Poly) (s t : Surd) : Surd :=
  (add (Poly.mul s.1 t.1) (Poly.mul R (Poly.mul s.2 t.2)), add (Poly.mul s.1 t.2) (Poly.mul s.2 t.1))

noncomputable def Surd.sub (s t : Surd) : Surd := (add s.1 (smul (-1) t.1), add s.2 (smul (-1) t.2))

theorem Surd.eval_mul {R : Poly} {e : ℕ → ℝ} {q : ℝ} (hR : q ^ 2 = R.eval e) (s t : Surd) :
    (Surd.mul R s t).eval e q = s.eval e q * t.eval e q := by
  simp only [Surd.eval, Surd.mul, eval_add, Poly.eval_mul, ← hR]
  ring

theorem Surd.eval_sub (s t : Surd) (e : ℕ → ℝ) (q : ℝ) : (Surd.sub s t).eval e q = s.eval e q - t.eval e q := by
  simp only [Surd.eval, Surd.sub, eval_add, eval_smul]
  push_cast
  ring

/-! ## Cones and their subdivision -/

/-- The generators, one list of coordinates each. -/
abbrev Gens := List (List Int)

/-- Coordinate `k` of the point with weights `e`, as a linear form in `e`. -/
def form (V : Gens) (k : ℕ) : Poly := lin (V.map fun v => v.getD k 0)

/-- The coordinates of the point with weights `e`. -/
noncomputable def point (V : Gens) (e : ℕ → ℝ) (k : ℕ) : ℝ := (form V k).eval e

/-- `r * v + s * w`, by recursion on `v` alone so that the kernel can unfold it. -/
def comb (r s : Int) : List Int → List Int → List Int
  | [], w => w.map (Int.mul s)
  | v :: vs, w => Int.add (Int.mul r v) (Int.mul s (w.headD 0)) :: comb r s vs w.tail

theorem comb_getD (r s : Int) (v w : List Int) (k : ℕ) :
    (comb r s v w).getD k 0 = r * v.getD k 0 + s * w.getD k 0 := by
  induction v generalizing w k with
  | nil =>
    simp only [comb, List.getD_eq_getElem?_getD, List.getElem?_map]
    cases w[k]? with
    | none => simp
    | some z => simp only [Option.map_some, Option.getD_some, List.getElem?_nil, Option.getD_none, mul_zero, zero_add]; rfl
  | cons v vs ih =>
    cases k with
    | zero => cases w <;> simp only [comb, List.getD_cons_zero, List.headD_nil, List.headD_cons, List.getD_nil] <;> rfl
    | succ k => rw [comb, List.getD_cons_succ, List.getD_cons_succ, ih]; cases w <;> simp

def intEq : Int → Int → Bool
  | .ofNat a, .ofNat b => Nat.beq a b
  | .negSucc a, .negSucc b => Nat.beq a b
  | _, _ => false

def rowEq : List Int → List Int → Bool
  | [], [] => true
  | v :: vs, w :: ws => intEq v w && rowEq vs ws
  | _, _ => false

theorem intEq_sound {a b : Int} (h : intEq a b = true) : a = b := by
  cases a <;> cases b <;> simp only [intEq, Bool.false_eq_true] at h <;> rw [Nat.eq_of_beq_eq_true h]

theorem rowEq_sound {v w : List Int} (h : rowEq v w = true) : v = w := by
  induction v generalizing w with
  | nil => cases w with
    | nil => rfl
    | cons => cases h
  | cons a v ih => cases w with
    | nil => cases h
    | cons b w =>
      simp only [rowEq, Bool.and_eq_true] at h
      rw [intEq_sound h.1, ih h.2]

/-- The weights after generator `j` is replaced by `r * V i + s * V j`. -/
noncomputable def newWeights (i j : ℕ) (r s : ℝ) (e : ℕ → ℝ) (k : ℕ) : ℝ :=
  if k = j then e j / s else if k = i then e i - r * (e j / s) else e k

theorem sum_set {l : List Int} {i j : ℕ} (hi : i < l.length) (hj : j < l.length) (hij : i ≠ j) {r s : ℝ} (hs : 0 < s)
    {v : Int} (hv : (v : ℝ) = r * l.getD i 0 + s * l.getD j 0) (e : ℕ → ℝ) :
    (lin (l.set j v)).eval (newWeights i j r s e) = (lin l).eval e := by
  have split : ∀ f : ℕ → ℝ, ∑ k ∈ Finset.range l.length, f k =
      f i + (f j + ∑ k ∈ ((Finset.range l.length).erase i).erase j, f k) := fun f => by
    rw [Finset.add_sum_erase _ f (Finset.mem_erase.2 ⟨hij.symm, Finset.mem_range.2 hj⟩),
      Finset.add_sum_erase _ f (Finset.mem_range.2 hi)]
  rw [eval_lin, eval_lin, List.length_set, split, split]
  have rest : ∑ k ∈ ((Finset.range l.length).erase i).erase j, (((l.set j v).getD k 0 : Int) : ℝ) *
      newWeights i j r s e k = ∑ k ∈ ((Finset.range l.length).erase i).erase j, (l.getD k 0 : ℝ) * e k := by
    refine Finset.sum_congr rfl fun k hk => ?_
    simp only [Finset.mem_erase] at hk
    simp [newWeights, hk.1, hk.2.1, List.getD_eq_getElem?_getD, List.getElem?_set_ne (Ne.symm hk.1)]
  have at_i : (l.set j v).getD i 0 = l.getD i 0 := by
    simp [List.getD_eq_getElem?_getD, List.getElem?_set_ne hij.symm]
  have at_j : (l.set j v).getD j 0 = v := by
    simp [List.getD_eq_getElem?_getD, List.getElem?_set_self hj]
  rw [rest, at_i, at_j, hv]
  simp only [newWeights, if_neg hij, if_true]
  field_simp
  ring

/-- Splitting the edge from `i` to `j` moves no point. -/
theorem point_set {V : Gens} {i j : ℕ} (hi : i < V.length) (hj : j < V.length) (hij : i ≠ j) {r s : ℕ} (hs : 0 < s)
    (e : ℕ → ℝ) : point (V.set j (comb (Int.ofNat r) (Int.ofNat s) (V.getD i []) (V.getD j []))) (newWeights i j r s e) =
      point V e := by
  funext k
  rw [point, point, form, form, List.map_set]
  refine sum_set (by simpa using hi) (by simpa using hj) hij (by exact_mod_cast hs) ?_ e
  rw [comb_getD]
  simp [List.getD_eq_getElem?_getD, hi, hj]

theorem newWeights_nonneg {i j : ℕ} {r s : ℝ} (hs : 0 < s) {e : ℕ → ℝ} (he : ∀ k, 0 ≤ e k)
    (h : r * (e j / s) ≤ e i) (k : ℕ) : 0 ≤ newWeights i j r s e k := by
  unfold newWeights
  split_ifs
  · exact div_nonneg (he j) hs.le
  · linarith
  · exact he k

/-! ## The checker -/

/-- What is to be proved, as polynomials in the coordinates of the cone: `0 ≤ target` where every constraint is
positive and `q = √R`. -/
structure System where
  /-- coordinates `0`, ..., `dim - 1` are worked out once per leaf; this is about speed only -/
  dim : ℕ
  R : (ℕ → Poly) → Poly
  target : (ℕ → Poly) → Surd
  cons : (ℕ → Poly) → List Surd

/-- A subdivision with a reason for every cell that is left.
* `split i j r s w a b`: `w` is `r * V i + s * V j`; put it in place of generator `j` for `a`, in place of generator
  `i` for `b`. (It is stored so that the kernel works it out once and not again in every leaf below.)
* `pos b`: the target has nonnegative coefficients
* `out t b`: constraint `t` has nonpositive coefficients, so it is not positive anywhere on the closed cell
* `mult den b ms`: `den * target - Σ m * (constraint t)` over the pairs `(t, m)` in `ms` has nonnegative coefficients,
  and so has every `m` -/
inductive Tree where
  | split (i j r s : ℕ) (w : List Int) (a b : Tree)
  | pos (b : Option Bounds)
  | out (t : ℕ) (b : Option Bounds)
  | mult (den : ℕ) (b : Option Bounds) (ms : List (ℕ × Surd))

/-- Subtract the products and test what is left. -/
noncomputable def multOk (R : Poly) (cs : List Surd) (b : Option Bounds) : List (ℕ × Surd) → Surd → Bool
  | [], acc => surdNonneg b acc
  | (t, m) :: ms, acc => surdNonneg b m && Surd.force (cs.getD t (c 0, c 0)) fun s =>
      (acc.sub (m.mul R s)).force fun acc => multOk R cs b ms acc

/-- `k f`, after `f 0`, ..., `f (n - 1)` have been worked out. -/
noncomputable def forceTo {α : Type} : ℕ → (ℕ → Poly) → ((ℕ → Poly) → α) → α
  | 0, f, k => k f
  | n + 1, f, k => (f 0).force fun p => forceTo n (fun i => f (i + 1)) fun g => k fun i => Nat.rec p (fun i _ => g i) i

theorem forceTo_eq {α : Type} (n : ℕ) (f : ℕ → Poly) (k : (ℕ → Poly) → α) : forceTo n f k = k f := by
  induction n generalizing f k with
  | zero => rfl
  | succ n ih =>
    rw [forceTo, Poly.force_eq, ih]
    congr 1
    funext i
    cases i <;> rfl

/-- The edge from `i` to `j` can be cut at `w`. -/
def cutOk (i j r s : ℕ) (w : List Int) (V : Gens) : Bool :=
  Nat.blt i V.length && Nat.blt j V.length && !Nat.beq i j && Nat.blt 0 r && Nat.blt 0 s &&
    rowEq w (comb (Int.ofNat r) (Int.ofNat s) (V.getD i []) (V.getD j [])) &&
    rowEq w (comb (Int.ofNat s) (Int.ofNat r) (V.getD j []) (V.getD i []))

noncomputable def check (S : System) : Tree → Gens → Bool
  | .split i j r s w a b, V =>
    cutOk i j r s w V && check S a (V.set j w) && check S b (V.set i w)
  | .pos b, V => forceTo S.dim (form V) fun f => boundsOk (S.R f) b && surdNonneg b (S.target f)
  | .out t b, V => forceTo S.dim (form V) fun f => boundsOk (S.R f) b && match (S.cons f)[t]? with
    | some s => surdNonneg b (smul (-1) s.1, smul (-1) s.2)
    | none => false
  | .mult den b ms, V => forceTo S.dim (form V) fun f => (S.R f).force fun R => boundsOk R b && Nat.blt 0 den &&
      multOk R (S.cons f) b ms (smul (Int.ofNat den) (S.target f).1, smul (Int.ofNat den) (S.target f).2)

theorem multOk_sound {R : Poly} {cs : List Surd} {b : Option Bounds} (hb : boundsOk R b = true) {e : ℕ → ℝ}
    (he : ∀ i, 0 ≤ e i) {q : ℝ} (hq : 0 ≤ q) (hR : q ^ 2 = R.eval e) (hc : ∀ s ∈ cs, 0 < s.eval e q)
    (ms : List (ℕ × Surd)) (acc : Surd) (h : multOk R cs b ms acc = true) : 0 ≤ acc.eval e q := by
  induction ms generalizing acc with
  | nil => exact surdNonneg_sound hb h he hq hR
  | cons m ms ih =>
    simp only [multOk, Surd.force_eq, Bool.and_eq_true] at h
    have h1 := surdNonneg_sound hb h.1 he hq hR
    have h2 := ih _ h.2
    have h3 : 0 ≤ (cs.getD m.1 (c 0, c 0)).eval e q := by
      rw [List.getD_eq_getElem?_getD]
      cases hm : cs[m.1]? with
      | none => simp [Surd.eval]
      | some s => exact (hc s (List.mem_of_getElem? hm)).le
    rw [Surd.eval_sub, Surd.eval_mul hR] at h2
    linarith [mul_nonneg h1 h3]

/-- **Soundness.** If the tree passes on the cone `V`, the target is nonnegative at every point of the closed cone at
which all constraints are positive. `T`, `C` and `Q` say in real numbers what the system says in polynomials. -/
theorem check_sound (S : System) {T : (ℕ → ℝ) → ℝ → ℝ} {C : (ℕ → ℝ) → ℝ → Prop} {Q : (ℕ → ℝ) → ℝ}
    (hQ : ∀ f e, (S.R f).eval e = Q fun k => (f k).eval e)
    (hT : ∀ f e q, (S.target f).eval e q = T (fun k => (f k).eval e) q)
    (hC : ∀ f e q, C (fun k => (f k).eval e) q → ∀ s ∈ S.cons f, 0 < s.eval e q)
    (tree : Tree) (V : Gens) (h : check S tree V = true) (e : ℕ → ℝ) (he : ∀ i, 0 ≤ e i) (q : ℝ) (hq : 0 ≤ q)
    (hR : q ^ 2 = Q (point V e)) (hc : C (point V e) q) : 0 ≤ T (point V e) q := by
  induction tree generalizing V e with
  | split i j r s w a b iha ihb =>
    simp only [check, cutOk, Bool.and_eq_true, Nat.blt_eq, Bool.not_eq_true'] at h
    obtain ⟨⟨⟨⟨⟨⟨⟨⟨hi, hj⟩, hij⟩, hr⟩, hs⟩, hw⟩, hw'⟩, ha⟩, hb⟩ := h
    rw [rowEq_sound hw] at ha
    rw [rowEq_sound hw'] at hb
    have hij : i ≠ j := fun h => by simp [h] at hij
    have hr' : (0 : ℝ) < r := by exact_mod_cast hr
    have hs' : (0 : ℝ) < s := by exact_mod_cast hs
    rcases le_total ((r : ℝ) * (e j / s)) (e i) with h | h
    · have hp := point_set hi hj hij (r := r) hs e
      have := iha _ ha _ (newWeights_nonneg hs' he h) (by rw [hp]; exact hR) (by rw [hp]; exact hc)
      rwa [hp] at this
    · have hp := point_set hj hi (Ne.symm hij) (r := s) hr e
      have h' : (s : ℝ) * (e i / r) ≤ e j := by
        rw [mul_div_assoc', div_le_iff₀ hr']
        rw [mul_div_assoc', le_div_iff₀ hs'] at h
        linarith
      have := ihb _ hb _ (newWeights_nonneg hr' he h') (by rw [hp]; exact hR) (by rw [hp]; exact hc)
      rwa [hp] at this
  | pos b =>
    simp only [check, forceTo_eq, Bool.and_eq_true] at h
    have := surdNonneg_sound h.1 h.2 he hq (hR.trans (hQ _ _).symm)
    rwa [hT] at this
  | out t b =>
    simp only [check, forceTo_eq, Bool.and_eq_true] at h
    obtain ⟨hb, h⟩ := h
    split at h
    · rename_i s hs
      have h1 := surdNonneg_sound hb h he hq (hR.trans (hQ _ _).symm)
      have h2 := hC _ _ _ hc s (List.mem_of_getElem? hs)
      simp only [Surd.eval, eval_smul] at h1 h2
      push_cast at h1
      linarith
    · cases h
  | mult den b ms =>
    simp only [check, forceTo_eq, Poly.force_eq, Bool.and_eq_true, Nat.blt_eq] at h
    have hd : (0 : ℝ) < den := by exact_mod_cast h.1.2
    have := multOk_sound h.1.1 he hq (hR.trans (hQ _ _).symm) (hC _ _ _ hc) ms _ h.2
    have e1 := hT (form V) e q
    simp only [Surd.eval, eval_smul, Int.ofNat_eq_natCast, Int.cast_natCast] at this e1
    refine nonneg_of_mul_nonneg_right (a := (den : ℝ)) ?_ hd
    change 0 ≤ (den : ℝ) * T (fun k => (form V k).eval e) q
    rw [← e1]
    linarith

/-! ## One theorem per leaf

A single run of `check` on a large tree keeps everything the kernel has seen in its memory. So each leaf gets its own
theorem, and `Passes.split` joins two of them. -/

/-- Some tree passes on the cone `V`. -/
def Passes (S : System) (V : Gens) : Prop := ∃ tree, check S tree V = true

theorem Passes.leaf {S : System} {V : Gens} (t : Tree) (h : check S t V = true) : Passes S V := ⟨t, h⟩

def gensEq : Gens → Gens → Bool
  | [], [] => true
  | v :: V, w :: W => rowEq v w && gensEq V W
  | _, _ => false

theorem gensEq_sound {V W : Gens} (h : gensEq V W = true) : V = W := by
  induction V generalizing W with
  | nil => cases W with
    | nil => rfl
    | cons => cases h
  | cons v V ih => cases W with
    | nil => cases h
    | cons w W =>
      simp only [gensEq, Bool.and_eq_true] at h
      rw [rowEq_sound h.1, ih h.2]

theorem Passes.split {S : System} {V Va Vb : Gens} (i j r s : ℕ) (w : List Int)
    (h : (cutOk i j r s w V && gensEq Va (V.set j w) && gensEq Vb (V.set i w)) = true)
    (ha : Passes S Va) (hb : Passes S Vb) : Passes S V := by
  simp only [Bool.and_eq_true] at h
  obtain ⟨a, ha⟩ := ha
  obtain ⟨b, hb⟩ := hb
  rw [gensEq_sound h.1.2] at ha
  rw [gensEq_sound h.2] at hb
  exact ⟨.split i j r s w a b, by simp only [check, h.1.1, ha, hb, Bool.and_self]⟩

end Cone
