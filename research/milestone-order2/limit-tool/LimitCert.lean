import LimitFormula
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow

/-!
# Certificates for exact step limits

Polynomials are lists of integers, constant term first, evaluated by `pe`. A certificate that a polynomial is
nonnegative on an interval is computed outside Lean and checked here by a Boolean function (`Cert.check`), which the
generated files evaluate in the kernel (`decide +kernel`). Everything about the checker is proved in this file, so the
program that finds the certificates is not trusted.

The second half turns such checks into `LimiterClass` and into `StepCondition φ lam ↔ lam ≤ C`.
-/

set_option linter.unusedSectionVars false

namespace LimitTool

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-! ### Polynomials as lists of integers -/

def padd : List ℤ → List ℤ → List ℤ
  | [], q => q
  | a :: p, [] => a :: p
  | a :: p, b :: q => (a + b) :: padd p q

def psmul (c : ℤ) : List ℤ → List ℤ
  | [] => []
  | a :: p => (c * a) :: psmul c p

def pmul : List ℤ → List ℤ → List ℤ
  | [], _ => []
  | a :: p, q => padd (psmul a q) (0 :: pmul p q)

def ppow (p : List ℤ) : ℕ → List ℤ
  | 0 => [1]
  | k + 1 => pmul p (ppow p k)

/-- The derivative. -/
def pder : List ℤ → List ℤ
  | [] => []
  | _ :: p => padd p (0 :: pder p)

def isZero : List ℤ → Bool
  | [] => true
  | a :: p => decide (a = 0) && isZero p

def allNN : List ℤ → Bool
  | [] => true
  | a :: p => decide (0 ≤ a) && allNN p

/-- Constant term positive, the other coefficients nonnegative. -/
def isPos : List ℤ → Bool
  | [] => false
  | a :: p => decide (0 < a) && allNN p

/-- `W ^ l.length * l (X / W)`, and `W ^ l.length`. -/
def hom (X W : List ℤ) : List ℤ → List ℤ × List ℤ
  | [] => ([], [1])
  | c :: l =>
    let h := hom X W l
    let w := pmul W h.2
    (padd (psmul c w) (pmul X h.1), w)

section Ordered

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-- The value of a polynomial. -/
def pe : List ℤ → α → α
  | [], _ => 0
  | c :: l, x => (c : α) + x * pe l x

lemma pe_padd (p q : List ℤ) (x : α) : pe (padd p q) x = pe p x + pe q x := by
  induction p generalizing q with
  | nil => simp [padd, pe]
  | cons a p ih =>
    cases q with
    | nil => simp [padd, pe]
    | cons b q => simp only [padd, pe, ih, Int.cast_add]; ring

lemma pe_psmul (c : ℤ) (p : List ℤ) (x : α) : pe (psmul c p) x = c * pe p x := by
  induction p with
  | nil => simp [psmul, pe]
  | cons a p ih => simp only [psmul, pe, ih, Int.cast_mul]; ring

lemma pe_pmul (p q : List ℤ) (x : α) : pe (pmul p q) x = pe p x * pe q x := by
  induction p with
  | nil => simp [pmul, pe]
  | cons a p ih => simp only [pmul, pe_padd, pe_psmul, pe, ih, Int.cast_zero]; ring

lemma pe_ppow (p : List ℤ) (k : ℕ) (x : α) : pe (ppow p k) x = pe p x ^ k := by
  induction k with
  | zero => simp [ppow, pe]
  | succ k ih => simp only [ppow, pe_pmul, ih]; ring

lemma pe_of_isZero {p : List ℤ} (h : isZero p = true) (x : α) : pe p x = 0 := by
  induction p with
  | nil => rfl
  | cons a p ih =>
    simp only [isZero, Bool.and_eq_true, decide_eq_true_eq] at h
    simp [pe, h.1, ih h.2]

lemma pe_of_allNN {p : List ℤ} (h : allNN p = true) {x : α} (hx : 0 ≤ x) : 0 ≤ pe p x := by
  induction p with
  | nil => exact le_rfl
  | cons a p ih =>
    simp only [allNN, Bool.and_eq_true, decide_eq_true_eq] at h
    exact add_nonneg (Int.cast_nonneg h.1) (mul_nonneg hx (ih h.2))

lemma pe_of_isPos {p : List ℤ} (h : isPos p = true) {x : α} (hx : 0 ≤ x) : 0 < pe p x := by
  cases p with
  | nil => simp [isPos] at h
  | cons a p =>
    simp only [isPos, Bool.and_eq_true, decide_eq_true_eq] at h
    exact add_pos_of_pos_of_nonneg (Int.cast_pos.mpr h.1) (mul_nonneg hx (pe_of_allNN h.2 hx))

lemma pe_hom {X W : List ℤ} {z r : α} (hX : pe X z = pe W z * r) (l : List ℤ) :
    pe (hom X W l).1 z = pe W z ^ l.length * pe l r ∧ pe (hom X W l).2 z = pe W z ^ l.length := by
  induction l with
  | nil => simp [hom, pe]
  | cons c l ih =>
    simp only [hom, pe_padd, pe_psmul, pe_pmul, ih.1, ih.2, hX, pe, List.length_cons]
    constructor <;> ring

lemma pos_of_hom {X W l : List ℤ} {z r : α} (hz : 0 ≤ z) (hW : 0 < pe W z) (hX : pe X z = pe W z * r)
    (h : isPos (hom X W l).1 = true) : 0 < pe l r := by
  have h1 := pe_of_isPos h hz
  rw [(pe_hom hX l).1] at h1
  exact pos_of_mul_pos_right h1 (pow_pos hW _).le

/-! ### The value at a rational point -/

def posAt (s w : ℤ) (l : List ℤ) : Bool := decide (0 < w) && isPos (hom [s] [w] l).1
def zeroAt (s w : ℤ) (l : List ℤ) : Bool := decide (0 < w) && isZero (hom [s] [w] l).1

lemma point_eq {s w : ℤ} {r : α} (hr : (w : α) * r = s) : pe [s] (0 : α) = pe [w] (0 : α) * r := by
  simp [pe, hr]

lemma pos_of_posAt {s w : ℤ} {l : List ℤ} (h : posAt s w l = true) {r : α} (hr : (w : α) * r = s) :
    0 < pe l r := by
  simp only [posAt, Bool.and_eq_true, decide_eq_true_eq] at h
  exact pos_of_hom le_rfl (by simpa [pe] using h.1) (point_eq hr) h.2

lemma zero_of_zeroAt {s w : ℤ} {l : List ℤ} (h : zeroAt s w l = true) {r : α} (hr : (w : α) * r = s) :
    pe l r = 0 := by
  simp only [zeroAt, Bool.and_eq_true, decide_eq_true_eq] at h
  have hw : (0 : α) < pe [w] (0 : α) := by simpa [pe] using h.1
  have h1 := (pe_hom (point_eq hr) l).1
  rw [pe_of_isZero h.2] at h1
  exact (mul_eq_zero.mp h1.symm).resolve_left (pow_pos hw _).ne'

/-! ### Positive on an interval -/

/-- `l > 0` on `[s/w, hi/w]` (on `[s/w, ∞)` for a ray): between neighbouring points `s/w` and `t/w` the substitution
`r = (s + t z) / (w (1 + z))` gives a polynomial in `z ≥ 0` without negative coefficients. -/
def onSeg (ray : Bool) (w hi : ℤ) (l : List ℤ) : ℤ → List ℤ → Bool
  | s, [] => if ray then isPos (hom [s, w] [w] l).1 else decide (s = hi) && isPos (hom [s] [w] l).1
  | s, t :: pts => isPos (hom [s, t] [w, w] l).1 && onSeg ray w hi l t pts

theorem pos_of_onSeg {ray : Bool} {w hi : ℤ} {l : List ℤ} (hw : 0 < w) (pts : List ℤ) :
    ∀ s, onSeg ray w hi l s pts = true → ∀ r : α, (s : α) ≤ w * r → (ray = false → (w : α) * r ≤ hi) →
      0 < pe l r := by
  have hw' : (0 : α) < w := Int.cast_pos.mpr hw
  induction pts with
  | nil =>
    intro s h r h1 h2
    cases ray with
    | true =>
      simp only [onSeg, if_true] at h
      refine pos_of_hom (z := r - s / w) ?_ (by simpa [pe] using hw) ?_ h
      · rw [sub_nonneg, div_le_iff₀ hw']; linarith
      · simp only [pe]; field_simp; ring
    | false =>
      simp only [onSeg, Bool.false_eq_true, if_false, Bool.and_eq_true, decide_eq_true_eq] at h
      have h3 : (w : α) * r = s := le_antisymm (by rw [h.1]; exact h2 rfl) h1
      exact pos_of_hom le_rfl (by simpa [pe] using hw) (point_eq h3) h.2
  | cons t pts ih =>
    intro s h r h1 h2
    simp only [onSeg, Bool.and_eq_true] at h
    rcases le_or_gt (t : α) (w * r) with ht | ht
    · exact ih t h.2 r ht h2
    · have h3 : (0 : α) < t - w * r := sub_pos.mpr ht
      have hz : (0 : α) ≤ (w * r - s) / (t - w * r) := div_nonneg (sub_nonneg.mpr h1) h3.le
      refine pos_of_hom hz ?_ ?_ h.1
      · simp only [pe, mul_zero, add_zero]
        exact add_pos_of_pos_of_nonneg hw' (mul_nonneg hz hw'.le)
      · simp only [pe, mul_zero, add_zero]
        field_simp
        ring

/-! ### Nonnegative on an interval -/

/-- The certificate `κ F = S² (w r - lo)^i (hi - w r)^j H`, with `H > 0` on the interval from `lo/w` to `hi/w`
(to infinity for a ray). -/
structure Cert where
  S : List ℤ
  i : ℕ
  j : ℕ
  κ : ℤ
  w : ℤ
  lo : ℤ
  hi : ℤ
  ray : Bool
  pts : List ℤ
  H : List ℤ

def Cert.check (F : List ℤ) (c : Cert) : Bool :=
  decide (0 < c.κ) && decide (0 < c.w) && (!c.ray || decide (c.j = 0)) &&
  isZero (padd (psmul c.κ F)
    (psmul (-1) (pmul (pmul c.S c.S) (pmul (ppow [-c.lo, c.w] c.i) (pmul (ppow [c.hi, -c.w] c.j) c.H))))) &&
  onSeg c.ray c.w c.hi c.H c.lo c.pts

/-- `r` is in the interval of the certificate. -/
def Cert.In (c : Cert) (r : α) : Prop := (c.lo : α) ≤ c.w * r ∧ (c.ray = false → (c.w : α) * r ≤ c.hi)

lemma Cert.spec {F : List ℤ} {c : Cert} (h : c.check F = true) {r : α} (hr : c.In r) :
    (0 : α) < c.κ ∧ 0 < pe c.H r ∧ (c.ray = true → c.j = 0) ∧
      c.κ * pe F r = pe c.S r ^ 2 * ((c.w * r - c.lo) ^ c.i * ((c.hi - c.w * r) ^ c.j * pe c.H r)) := by
  simp only [Cert.check, Bool.and_eq_true, decide_eq_true_eq, Bool.or_eq_true, Bool.not_eq_true'] at h
  obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := h
  refine ⟨Int.cast_pos.mpr h1, pos_of_onSeg h2 _ _ h5 r hr.1 hr.2, fun h => h3.resolve_left (by simp [h]), ?_⟩
  have h6 := pe_of_isZero h4 r
  simp only [pe_padd, pe_psmul, pe_pmul, pe_ppow, pe, Int.cast_neg, Int.cast_one] at h6
  have e1 : (-(c.lo : α) + r * (c.w + r * 0)) = c.w * r - c.lo := by ring
  have e2 : ((c.hi : α) + r * (-c.w + r * 0)) = c.hi - c.w * r := by ring
  rw [e1, e2] at h6
  linear_combination h6

theorem Cert.nonneg {F : List ℤ} {c : Cert} (h : c.check F = true) {r : α} (hr : c.In r) : 0 ≤ pe F r := by
  obtain ⟨h1, h2, h3, h4⟩ := Cert.spec h hr
  have h5 : (0 : α) ≤ (c.hi - c.w * r) ^ c.j := by
    cases hc : c.ray with
    | true => simp [h3 hc]
    | false => exact pow_nonneg (sub_nonneg.mpr (hr.2 hc)) _
  refine nonneg_of_mul_nonneg_right (a := (c.κ : α)) ?_ h1
  rw [h4]
  exact mul_nonneg (sq_nonneg _) (mul_nonneg (pow_nonneg (sub_nonneg.mpr hr.1) _) (mul_nonneg h5 h2.le))

/-- Strictly positive: no square, and no factor vanishing at an end that belongs to the interval. -/
def Cert.checkPos (F : List ℤ) (c : Cert) : Bool := c.check F && decide (c.S = [1])

theorem Cert.pos {F : List ℤ} {c : Cert} (h : c.checkPos F = true) {r : α} (hr : c.In r)
    (hi : c.i = 0 ∨ (c.lo : α) < c.w * r) (hj : c.j = 0 ∨ (c.w : α) * r < c.hi) : 0 < pe F r := by
  simp only [Cert.checkPos, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨h1, h2, -, h4⟩ := Cert.spec h.1 hr
  have h5 : (0 : α) < (c.w * r - c.lo) ^ c.i := by
    rcases hi with hi | hi
    · simp [hi]
    · exact pow_pos (sub_pos.mpr hi) _
  have h6 : (0 : α) < (c.hi - c.w * r) ^ c.j := by
    rcases hj with hj | hj
    · simp [hj]
    · exact pow_pos (sub_pos.mpr hj) _
  refine pos_of_mul_pos_right (a := (c.κ : α)) ?_ h1.le
  rw [h4, h.2]
  simp only [pe]
  exact mul_pos (by norm_num) (mul_pos h5 (mul_pos h6 h2))

/-! ### The limiter on a piece -/

/-- `A = n (1 + 2 r) - 2 r² d`: positive exactly where `φ r / r > 2 r / (1 + 2 r)`, for `φ r = n / d`. -/
def polyA (n d : List ℤ) : List ℤ := padd (pmul n [1, 2]) (pmul [0, 0, -2] d)
/-- `D = 8 r d n (1 + r) (1 + 2 r)`. The loss is `A² / D`. -/
def polyD (n d : List ℤ) : List ℤ := pmul [0, 8] (pmul d (pmul n [1, 3, 2]))
/-- `ln D - ld A²`: nonnegative where the loss is at most `ln / ld`. -/
def polyN (n d : List ℤ) (ln ld : ℤ) : List ℤ :=
  padd (psmul ln (polyD n d)) (psmul (-ld) (pmul (polyA n d) (polyA n d)))

lemma pe_polyA (n d : List ℤ) (r : α) : pe (polyA n d) r = pe n r * (1 + 2 * r) - 2 * r ^ 2 * pe d r := by
  simp only [polyA, pe_padd, pe_pmul, pe]; push_cast; ring

lemma pe_polyD (n d : List ℤ) (r : α) :
    pe (polyD n d) r = 8 * r * pe d r * pe n r * (1 + r) * (1 + 2 * r) := by
  simp only [polyD, pe_pmul, pe]; push_cast; ring

lemma pe_polyN (n d : List ℤ) (ln ld : ℤ) (r : α) :
    pe (polyN n d ln ld) r = ln * pe (polyD n d) r - ld * pe (polyA n d) r ^ 2 := by
  simp only [polyN, pe_padd, pe_psmul, pe_pmul]; push_cast; ring

/-- The loss at `r` is at most `L`. -/
def Loss (n d : List ℤ) (r L : α) : Prop :=
  0 < pe (polyA n d) r → pe (polyA n d) r ^ 2 ≤ L * pe (polyD n d) r

/-- The bounds of the class at `r`. -/
def ClassAt (n d : List ℤ) (P : ℤ) (r : α) : Prop :=
  0 < pe d r ∧ 0 ≤ pe n r ∧ pe n r ≤ 2 * pe d r ∧ pe n r ≤ P * r * pe d r

lemma ClassAt.D_nonneg {n d : List ℤ} {P : ℤ} {r : α} (h : ClassAt n d P r) (hr : 0 < r) :
    0 ≤ pe (polyD n d) r := by
  rw [pe_polyD]
  have h1 := h.1
  have h2 := h.2.1
  positivity

lemma Loss.mono {n d : List ℤ} {r L L' : α} (h : Loss n d r L) (hL : L ≤ L') (hD : 0 ≤ pe (polyD n d) r) :
    Loss n d r L' := fun hA => (h hA).trans (mul_le_mul_of_nonneg_right hL hD)

/-- The four certificates of the class on one piece. -/
def classCheck (n d : List ℤ) (P w lo hi : ℤ) (ray : Bool) (cd c0 c2 cP : Cert) : Bool :=
  let ok (c : Cert) := decide (c.w = w) && decide (c.lo = lo) && decide (c.hi = hi) && decide (c.ray = ray)
  ok cd && ok c0 && ok c2 && ok cP && decide (cd.i = 0) && decide (cd.j = 0) && cd.checkPos d && c0.check n &&
  c2.check (padd (psmul 2 d) (psmul (-1) n)) && cP.check (padd (pmul [0, P] d) (psmul (-1) n))

theorem classAt_of_check {n d : List ℤ} {P w lo hi : ℤ} {ray : Bool} {cd c0 c2 cP : Cert}
    (h : classCheck n d P w lo hi ray cd c0 c2 cP = true) {r : α} (h1 : (lo : α) ≤ w * r)
    (h2 : ray = false → (w : α) * r ≤ hi) : ClassAt n d P r := by
  simp only [classCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨⟨a1, a2⟩, a3⟩, a4⟩, a5⟩, a6⟩, k1⟩, k2⟩, k3⟩, k4⟩ := h
  have inn : ∀ c : Cert, ((c.w = w ∧ c.lo = lo) ∧ c.hi = hi) ∧ c.ray = ray → c.In r := by
    rintro c ⟨⟨⟨e1, e2⟩, e3⟩, e4⟩
    simp only [Cert.In, e1, e2, e3, e4]
    exact ⟨h1, h2⟩
  have b3 := Cert.nonneg k3 (inn _ a3)
  have b4 := Cert.nonneg k4 (inn _ a4)
  simp only [pe_padd, pe_psmul, pe_pmul, pe] at b3 b4
  push_cast at b3 b4
  exact ⟨Cert.pos k1 (inn _ a1) (.inl a5) (.inl a6), Cert.nonneg k2 (inn _ a2), by linarith, by linarith⟩

/-- Parts that cover the interval; on each either `A ≤ 0` (`false`) or `N ≥ 0` (`true`). -/
def cover (A N : List ℤ) (w hi : ℤ) (ray : Bool) : ℤ → List (Bool × Cert) → Bool
  | _, [] => false
  | lo, [(k, c)] => decide (c.w = w) && decide (c.lo = lo) && decide (c.hi = hi) && decide (c.ray = ray) &&
      c.check (if k then N else psmul (-1) A)
  | lo, (k, c) :: p :: rest => decide (c.w = w) && decide (c.lo = lo) && decide (c.ray = false) &&
      c.check (if k then N else psmul (-1) A) && cover A N w hi ray c.hi (p :: rest)

lemma part_sound {A N : List ℤ} {k : Bool} {c : Cert} (h : c.check (if k then N else psmul (-1) A) = true) {r : α}
    (hr : c.In r) : pe A r ≤ 0 ∨ 0 ≤ pe N r := by
  have h1 := Cert.nonneg h hr
  cases k with
  | true => exact .inr h1
  | false =>
    left
    simp only [Bool.false_eq_true, if_false, pe_psmul] at h1
    push_cast at h1
    linarith

theorem cover_sound {A N : List ℤ} {w hi : ℤ} {ray : Bool} (parts : List (Bool × Cert)) :
    ∀ lo, cover A N w hi ray lo parts = true → ∀ r : α, (lo : α) ≤ w * r → (ray = false → (w : α) * r ≤ hi) →
      pe A r ≤ 0 ∨ 0 ≤ pe N r := by
  induction parts with
  | nil => intro lo h; simp [cover] at h
  | cons x rest ih =>
    obtain ⟨k, c⟩ := x
    intro lo h r h1 h2
    cases rest with
    | nil =>
      simp only [cover, Bool.and_eq_true, decide_eq_true_eq] at h
      obtain ⟨⟨⟨⟨e1, e2⟩, e3⟩, e4⟩, h⟩ := h
      exact part_sound h ⟨by rw [e1, e2]; exact h1, by rw [e1, e3, e4]; exact h2⟩
    | cons p rest =>
      simp only [cover, Bool.and_eq_true, decide_eq_true_eq] at h
      obtain ⟨⟨⟨⟨e1, e2⟩, e3⟩, h⟩, h'⟩ := h
      rcases le_total ((w : α) * r) c.hi with hc | hc
      · exact part_sound h ⟨by rw [e1, e2]; exact h1, fun _ => by rw [e1]; exact hc⟩
      · exact ih c.hi h' r hc h2

/-- The loss is at most `ln / ld` on the interval. -/
def lossCheck (n d : List ℤ) (ln ld w lo hi : ℤ) (ray : Bool) (parts : List (Bool × Cert)) : Bool :=
  decide (0 < ld) && cover (polyA n d) (polyN n d ln ld) w hi ray lo parts

theorem loss_of_check {n d : List ℤ} {ln ld w lo hi : ℤ} {ray : Bool} {parts : List (Bool × Cert)}
    (h : lossCheck n d ln ld w lo hi ray parts = true) {r : α} (h1 : (lo : α) ≤ w * r)
    (h2 : ray = false → (w : α) * r ≤ hi) : Loss n d r ((ln : α) / ld) := by
  simp only [lossCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  have hl : (0 : α) < ld := Int.cast_pos.mpr h.1
  intro hA
  rcases cover_sound parts lo h.2 r h1 h2 with h3 | h3
  · exact absurd hA (not_lt.mpr h3)
  · rw [pe_polyN] at h3
    rw [div_mul_eq_mul_div, le_div_iff₀ hl]
    linarith

/-- What has to be known at each `r > 0`. -/
def Good (φ : α → α) (P : ℤ) (L r : α) : Prop :=
  ∃ n d : List ℤ, φ r = pe n r / pe d r ∧ ClassAt n d P r ∧ Loss n d r L

/-- The loss comes as close to `L` as we like. -/
def Near (φ : α → α) (L : α) : Prop :=
  ∀ ε, 0 < ε → ∃ (r : α) (n d : List ℤ), 0 < r ∧ φ r = pe n r / pe d r ∧ 0 < pe d r ∧ 0 < pe (polyA n d) r ∧
    (L - ε) * pe (polyD n d) r ≤ pe (polyA n d) r ^ 2

theorem inClass_of_good {φ : α → α} {P : ℤ} {L : α} (hP : 0 < P) (hP2 : P ≤ 2) (h0 : ∀ r, r ≤ 0 → φ r = 0)
    (hg : ∀ r, 0 < r → Good φ P L r) : LimiterClass φ (P : α) where
  P_pos := Int.cast_pos.mpr hP
  P_le_two := by exact_mod_cast hP2
  zero := h0
  nonneg r hr := by
    obtain ⟨n, d, e, ⟨h1, h2, -, -⟩, -⟩ := hg r hr
    rw [e]; exact div_nonneg h2 h1.le
  le_two r hr := by
    obtain ⟨n, d, e, ⟨h1, -, h3, -⟩, -⟩ := hg r hr
    rw [e, div_le_iff₀ h1]; exact h3
  le_mul r hr := by
    obtain ⟨n, d, e, ⟨h1, -, -, h4⟩, -⟩ := hg r hr
    rw [e, div_le_iff₀ h1]; exact h4

/-- The loss in the formula is `A² / D`, and the formula looks at it where `A > 0`. -/
lemma loss_eq {n d r : α} (hr : 0 < r) (hd : 0 < d) :
    n / d / r - 2 * (r / (1 + 2 * r)) = (n * (1 + 2 * r) - 2 * r ^ 2 * d) / (d * r * (1 + 2 * r)) ∧
    (0 < n → (n / d / r - 2 * (r / (1 + 2 * r))) ^ 2 / (8 * (n / d / r) * (1 - r / (1 + 2 * r))) =
      (n * (1 + 2 * r) - 2 * r ^ 2 * d) ^ 2 / (8 * r * d * n * (1 + r) * (1 + 2 * r))) := by
  have h1 : (0 : α) < 1 + 2 * r := by linarith
  have h2 : (0 : α) < 1 + r := by linarith
  have e : n / d / r - 2 * (r / (1 + 2 * r)) = (n * (1 + 2 * r) - 2 * r ^ 2 * d) / (d * r * (1 + 2 * r)) := by
    field_simp
  refine ⟨e, fun hn => ?_⟩
  have e2 : 1 - r / (1 + 2 * r) = (1 + r) / (1 + 2 * r) := by field_simp; ring
  rw [e, e2, div_pow, div_div, div_eq_div_iff (by positivity) (by positivity)]
  field_simp

theorem condition_of_good {φ : α → α} {P : ℤ} {L : α} (h : LimiterClass φ (P : α)) (hL : 0 ≤ L)
    (hg : ∀ r, 0 < r → Good φ P L r) : StepCondition φ (1 - L) := by
  rw [stepCondition_iff_formula h]
  refine ⟨by linarith, fun r hr hp => ?_⟩
  obtain ⟨n, d, e, hc, hl⟩ := hg r hr
  have hd := hc.1
  rw [e] at hp ⊢
  have hA : 0 < pe (polyA n d) r := by
    have h1 := sub_pos.mpr hp
    rw [(loss_eq hr hd).1] at h1
    rw [pe_polyA]
    have h2 : (0 : α) < pe d r * r * (1 + 2 * r) := by positivity
    exact (div_pos_iff_of_pos_right h2).mp h1
  have hn : 0 < pe n r := by
    rcases hc.2.1.lt_or_eq with h1 | h1
    · exact h1
    · rw [pe_polyA, ← h1] at hA
      have : 0 ≤ r ^ 2 * pe d r := by positivity
      linarith
  rw [(loss_eq hr hd).2 hn]
  have h1 := hl hA
  rw [pe_polyA, pe_polyD] at h1
  have h2 : (0 : α) < 8 * r * pe d r * pe n r * (1 + r) * (1 + 2 * r) := by positivity
  have h3 := (div_le_iff₀ h2).mpr h1
  linarith

theorem le_of_near {φ : α → α} {P : ℤ} {L lam : α} (h : LimiterClass φ (P : α)) (hn : Near φ L)
    (hs : StepCondition φ lam) : lam ≤ 1 - L := by
  rw [stepCondition_iff_formula h] at hs
  refine le_of_forall_pos_le_add fun ε hε => ?_
  obtain ⟨r, n, d, hr, e, hd, hA, hl⟩ := hn ε hε
  have h1 : (0 : α) < 1 + 2 * r := by linarith
  have hn : 0 < pe n r := by
    rw [pe_polyA] at hA
    have h2 : 0 ≤ 2 * r ^ 2 * pe d r := by positivity
    exact pos_of_mul_pos_left (by linarith) h1.le
  have hp : 2 * (r / (1 + 2 * r)) < φ r / r := by
    rw [← sub_pos, e, (loss_eq hr hd).1]
    rw [pe_polyA] at hA
    positivity
  have h3 := hs.2 r hr hp
  rw [e, (loss_eq hr hd).2 hn] at h3
  rw [pe_polyA, pe_polyD] at hl
  have h2 : (0 : α) < 8 * r * pe d r * pe n r * (1 + r) * (1 + 2 * r) := by positivity
  have h4 := (le_div_iff₀ h2).mpr hl
  linarith

/-- The exact limit. For `L = 0` the bound is `lam ≤ 1`, which every limiter of the class has. -/
theorem condition_iff {φ : α → α} {P : ℤ} {L : α} (h : LimiterClass φ (P : α)) (hL : 0 ≤ L)
    (hg : ∀ r, 0 < r → Good φ P L r) (hn : L = 0 ∨ Near φ L) (lam : α) :
    StepCondition φ lam ↔ lam ≤ 1 - L := by
  refine ⟨fun hs => ?_, fun hl => (condition_of_good h hL hg).mono hl⟩
  rcases hn with hn | hn
  · rw [hn, sub_zero]; exact hs.le_one h
  · exact le_of_near h hn hs

/-! ### The supremum -/

/-- The loss at the rational point `s / w` is `ln / ld`. -/
def attainedCheck (n d : List ℤ) (ln ld w s : ℤ) : Bool :=
  decide (0 < s) && decide (0 < ld) && posAt s w d && posAt s w (polyA n d) && zeroAt s w (polyN n d ln ld)

theorem near_of_attained {φ : α → α} {n d : List ℤ} {ln ld w s : ℤ} (h : attainedCheck n d ln ld w s = true) {r : α}
    (hr : (w : α) * r = s) (e : φ r = pe n r / pe d r) : Near φ ((ln : α) / ld) := by
  simp only [attainedCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := h
  have hw : (0 : α) < w := by
    simp only [posAt, Bool.and_eq_true, decide_eq_true_eq] at h3
    exact Int.cast_pos.mpr h3.1
  have hs : (0 : α) < s := Int.cast_pos.mpr h1
  have hl : (0 : α) < ld := Int.cast_pos.mpr h2
  have hr0 : 0 < r := pos_of_mul_pos_right (by rw [hr]; exact hs) hw.le
  have h6 := zero_of_zeroAt h5 hr
  have h7 := pos_of_posAt h4 hr
  have h8 := pos_of_posAt h3 hr
  rw [pe_polyN] at h6
  have hD : 0 ≤ pe (polyD n d) r := by
    have : (0 : α) < ln * pe (polyD n d) r := by
      have : 0 < (ld : α) * pe (polyA n d) r ^ 2 := by positivity
      linarith
    rw [pe_polyD] at this ⊢
    have hA := h7
    rw [pe_polyA] at hA
    have h9 : 0 ≤ 2 * r ^ 2 * pe d r := by positivity
    have hn : 0 < pe n r := pos_of_mul_pos_left (a := pe n r) (b := 1 + 2 * r) (by linarith) (by linarith)
    positivity
  intro ε hε
  refine ⟨r, n, d, hr0, e, h8, h7, ?_⟩
  have h9 : (ln : α) / ld * pe (polyD n d) r = pe (polyA n d) r ^ 2 := by
    rw [div_mul_eq_mul_div, div_eq_iff hl.ne']; linarith
  have h10 := mul_nonneg hε.le hD
  linarith

/-- The loss tends to `ln / ld` at the end `b / w` of the interval `(lo / w, hi / w)`, where `b = lo` (`right`) or
`b = hi`: it is at least `ln / ld - (B / ld) |w r - b|`. -/
def limitCheck (n d : List ℤ) (ln ld w lo hi B : ℤ) (right : Bool) (cd cA cD cN : Cert) : Bool :=
  let ok (c : Cert) := decide (c.w = w) && decide (c.lo = lo) && decide (c.hi = hi) && decide (c.ray = false)
  ok cd && ok cA && ok cD && ok cN && decide (0 ≤ lo) && decide (lo < hi) && decide (0 < ld) && decide (0 < B) &&
  cd.checkPos d && cA.checkPos (polyA n d) && cD.check (polyD n d) &&
  cN.check (padd (pmul (psmul B (if right then [-lo, w] else [hi, -w])) (polyD n d))
    (psmul (-1) (polyN n d ln ld)))

theorem near_of_limit {φ : α → α} {n d : List ℤ} {ln ld w lo hi B : ℤ} {right : Bool} {cd cA cD cN : Cert}
    (h : limitCheck n d ln ld w lo hi B right cd cA cD cN = true)
    (e : ∀ r : α, (lo : α) < w * r → (w : α) * r < hi → φ r = pe n r / pe d r) : Near φ ((ln : α) / ld) := by
  simp only [limitCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨⟨a1, a2⟩, a3⟩, a4⟩, h1⟩, h2⟩, h3⟩, h4⟩, k1⟩, k2⟩, k3⟩, k4⟩ := h
  have hw : (0 : α) < w := by
    have := k3
    simp only [Cert.check, Bool.and_eq_true, decide_eq_true_eq] at this
    rw [← a3.1.1.1]
    exact Int.cast_pos.mpr this.1.1.1.2
  have hB : (0 : α) < B := Int.cast_pos.mpr h4
  have hl : (0 : α) < ld := Int.cast_pos.mpr h3
  have hlo : (0 : α) ≤ lo := Int.cast_nonneg h1
  have hlh : (lo : α) < hi := Int.cast_lt.mpr h2
  intro ε hε
  have hδ : 0 < ld * ε / B := by positivity
  -- a point of the interval close enough to the end
  obtain ⟨x, x1, x2, x3⟩ : ∃ x : α, (lo : α) < x ∧ x < hi ∧ (if right then x - lo else hi - x) ≤ ld * ε / B := by
    cases right with
    | true =>
      obtain ⟨x, y1, y2⟩ := exists_between (lt_min hlh (lt_add_of_pos_right (lo : α) hδ))
      refine ⟨x, y1, y2.trans_le (min_le_left _ _), ?_⟩
      have := y2.trans_le (min_le_right _ _)
      simp only [if_true]; linarith
    | false =>
      obtain ⟨x, y1, y2⟩ := exists_between (max_lt hlh (sub_lt_self (hi : α) hδ))
      refine ⟨x, (le_max_left _ _).trans_lt y1, y2, ?_⟩
      have := (le_max_right _ _).trans_lt y1
      simp only [Bool.false_eq_true, if_false]; linarith
  have hx : (w : α) * (x / w) = x := by field_simp
  have inn : ∀ c : Cert, ((c.w = w ∧ c.lo = lo) ∧ c.hi = hi) ∧ c.ray = false →
      c.In (x / w) ∧ (c.lo : α) < c.w * (x / w) ∧ (c.w : α) * (x / w) < c.hi := by
    rintro c ⟨⟨⟨e1, e2⟩, e3⟩, -⟩
    simp only [Cert.In, e1, e2, e3, hx]
    exact ⟨⟨x1.le, fun _ => x2.le⟩, x1, x2⟩
  have b1 := Cert.pos k1 (inn _ a1).1 (.inr (inn _ a1).2.1) (.inr (inn _ a1).2.2)
  have b2 := Cert.pos k2 (inn _ a2).1 (.inr (inn _ a2).2.1) (.inr (inn _ a2).2.2)
  have b3 := Cert.nonneg k3 (inn _ a3).1
  have b4 := Cert.nonneg k4 (inn _ a4).1
  refine ⟨x / w, n, d, div_pos (hlo.trans_lt x1) hw, e _ (by rw [hx]; exact x1) (by rw [hx]; exact x2), b1, b2, ?_⟩
  set r := x / (w : α) with hrdef
  simp only [pe_padd, pe_psmul, pe_pmul, pe_polyN] at b4
  have b5 : pe (if right then [-lo, w] else [hi, -w]) r = (if right then x - lo else hi - x) := by
    cases right with
    | true => simp only [if_true, pe]; push_cast; linear_combination hx
    | false => simp only [Bool.false_eq_true, if_false, pe]; push_cast; linear_combination -hx
  rw [b5] at b4
  have b6 : B * (if right then x - lo else hi - x) ≤ ld * ε := by
    have := mul_le_mul_of_nonneg_left x3 hB.le
    rwa [mul_div_cancel₀ _ hB.ne'] at this
  have b7 := mul_le_mul_of_nonneg_right b6 b3
  push_cast at b4
  have b8 : (ld : α) * (((ln : α) / ld - ε) * pe (polyD n d) r) ≤ ld * pe (polyA n d) r ^ 2 := by
    have : (ld : α) * (((ln : α) / ld - ε) * pe (polyD n d) r) =
        ln * pe (polyD n d) r - ld * ε * pe (polyD n d) r := by field_simp
    rw [this]; linarith
  exact le_of_mul_le_mul_left b8 hl

/-! ### From the condition to the step -/

theorem range_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hc : ∀ lam, StepCondition φ lam ↔ lam ≤ C)
    (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔ lam ≤ C :=
  (full_range_iff h efix lam).trans (hc lam)

/-- Total variation, for a limit up to `7/8`. -/
theorem tv_iff {φ : α → α} {P C : α} (h : LimiterClass φ P) (hc : ∀ lam, StepCondition φ lam ↔ lam ≤ C)
    (hC : C ≤ 7 / 8) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ lam ≤ C := by
  rcases le_or_gt lam (7 / 8) with hl | hl
  · exact (full_tv_iff h efix hl).trans (hc lam)
  · have h1 : ¬ lam ≤ C := not_le.mpr (hC.trans_lt hl)
    refine iff_of_false (fun h2 => ?_) h1
    obtain ⟨nu, u, h3, h4, h5⟩ := full_fails h (mt (hc lam).mp h1)
    exact (h5 efix).2 (h2 6 nu u h3 h4)

/-- Total variation, for a limit above `7/8`: kept up to `7/8`. -/
theorem tv_kept {φ : α → α} {P C : α} (h : LimiterClass φ P) (hc : ∀ lam, StepCondition φ lam ↔ lam ≤ C)
    (hC : 7 / 8 ≤ C) (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u :=
  (full_tv_iff h efix hl).mpr ((hc lam).mpr (hl.trans hC))

/-- Total variation grows for some data above the limit. -/
theorem tv_fails {φ : α → α} {P C : α} (h : LimiterClass φ P) (hc : ∀ lam, StepCondition φ lam ↔ lam ≤ C)
    (efix : Bool) {lam : α} (hl : C < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u := by
  obtain ⟨nu, u, h3, h4, h5⟩ := full_fails h (mt (hc lam).mp (not_le.mpr hl))
  exact ⟨nu, u, h3, h4, (h5 efix).2⟩

/-! ### Reading a piece of the definition -/

/-- `num / den` as given, times `k / k`, is `top / bottom`, and that is `n / d` after cancelling `g`. -/
theorem quot_eq {num den k r : α} {top bottom g n d : List ℤ} (hk : k ≠ 0) (h1 : k * num = pe top r)
    (h2 : k * den = pe bottom r)
    (h : (isZero (padd top (psmul (-1) (pmul g n))) && isZero (padd bottom (psmul (-1) (pmul g d)))) = true)
    (hg : 0 < pe g r) : num / den = pe n r / pe d r := by
  simp only [Bool.and_eq_true] at h
  have h3 := pe_of_isZero h.1 r
  have h4 := pe_of_isZero h.2 r
  simp only [pe_padd, pe_psmul, pe_pmul] at h3 h4
  push_cast at h3 h4
  rw [← mul_div_mul_left num den hk, h1, h2, ← mul_div_mul_left (pe n r) (pe d r) hg.ne']
  congr 1 <;> linarith

end Ordered

/-! ### Irrational maximisers, over the real numbers -/

section Real

lemma hasDerivAt_pe (p : List ℤ) (x : ℝ) : HasDerivAt (fun y : ℝ => pe p y) (pe (pder p) x) x := by
  induction p with
  | nil => simpa [pe, pder] using hasDerivAt_const x (0 : ℝ)
  | cons c p ih =>
    have h := ((hasDerivAt_id x).mul ih).const_add (c : ℝ)
    refine (h.congr_deriv ?_).congr_of_eventuallyEq (Filter.Eventually.of_forall fun y => ?_)
    · simp only [pder, pe_padd, pe, id]; push_cast; ring
    · simp [pe]

lemma continuous_pe (p : List ℤ) : Continuous (fun y : ℝ => pe p y) :=
  continuous_iff_continuousAt.mpr fun x => (hasDerivAt_pe p x).continuousAt

/-- `K` changes sign between `s / w` and `t / w`. -/
def rootCheck (K : List ℤ) (w s t : ℤ) : Bool :=
  decide (s < t) && posAt s w (psmul (-1) K) && posAt t w K

theorem exists_root {K : List ℤ} {w s t : ℤ} (h : rootCheck K w s t = true) :
    ∃ θ : ℝ, (s : ℝ) ≤ w * θ ∧ (w : ℝ) * θ ≤ t ∧ pe K θ = 0 := by
  simp only [rootCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  have hw : (0 : ℝ) < w := by
    have := h.2
    simp only [posAt, Bool.and_eq_true, decide_eq_true_eq] at this
    exact Int.cast_pos.mpr this.1
  have h1 := pos_of_posAt h.1.2 (r := (s : ℝ) / w) (by field_simp)
  have h2 := pos_of_posAt h.2 (r := (t : ℝ) / w) (by field_simp)
  rw [pe_psmul] at h1
  push_cast at h1
  have hst : (s : ℝ) / w ≤ t / w := by
    have : (s : ℝ) < t := Int.cast_lt.mpr h.1.1
    gcongr
  obtain ⟨θ, h3, h4⟩ := intermediate_value_Icc hst (continuous_pe K).continuousOn
    (show (0 : ℝ) ∈ _ from ⟨by linarith, h2.le⟩)
  refine ⟨θ, ?_, ?_, h4⟩
  · have := (div_le_iff₀ hw).mp h3.1; linarith
  · have := (le_div_iff₀ hw).mp h3.2; linarith

/-- `2 A' D - A D'`: the sign of the slope of `A² / D` where `A > 0`. -/
def polySlope (n d : List ℤ) : List ℤ :=
  padd (psmul 2 (pmul (pder (polyA n d)) (polyD n d))) (psmul (-1) (pmul (polyA n d) (pder (polyD n d))))

/-- On `[s / w, t / w]`: `A, D > 0`, `K` increases, and the slope is `- K M` with `M ≥ 0`. -/
def peakCheck (n d K M : List ℤ) (w s t : ℤ) (cA cD cK cM : Cert) : Bool :=
  let ok (c : Cert) := decide (c.w = w) && decide (c.lo = s) && decide (c.hi = t) && decide (c.ray = false)
  let ok0 (c : Cert) := ok c && decide (c.i = 0) && decide (c.j = 0)
  ok0 cA && ok0 cD && ok0 cK && ok cM && cA.checkPos (polyA n d) && cD.checkPos (polyD n d) &&
  cK.checkPos (pder K) && cM.check M && isZero (padd (polySlope n d) (pmul K M))

/-- The loss on `[s / w, t / w]` is largest at the root of `K`. -/
theorem peak {n d K M : List ℤ} {w s t : ℤ} {cA cD cK cM : Cert}
    (h : peakCheck n d K M w s t cA cD cK cM = true) {θ : ℝ} (h1 : (s : ℝ) ≤ w * θ) (h2 : (w : ℝ) * θ ≤ t)
    (hK : pe K θ = 0) :
    0 < pe (polyA n d) θ ∧ 0 < pe (polyD n d) θ ∧ ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t →
      Loss n d r (pe (polyA n d) θ ^ 2 / pe (polyD n d) θ) := by
  simp only [peakCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨a1, a2⟩, a3⟩, a4⟩, k1⟩, k2⟩, k3⟩, k4⟩, k5⟩ := h
  have hw : (0 : ℝ) < w := by
    have := k4
    simp only [Cert.check, Bool.and_eq_true, decide_eq_true_eq] at this
    rw [← a4.1.1.1]
    exact Int.cast_pos.mpr this.1.1.1.2
  have inn : ∀ c : Cert, ((c.w = w ∧ c.lo = s) ∧ c.hi = t) ∧ c.ray = false → ∀ r : ℝ, (s : ℝ) ≤ w * r →
      (w : ℝ) * r ≤ t → c.In r := by
    rintro c ⟨⟨⟨e1, e2⟩, e3⟩, -⟩ r h3 h4
    simp only [Cert.In, e1, e2, e3]
    exact ⟨h3, fun _ => h4⟩
  have pA : ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → 0 < pe (polyA n d) r := fun r h3 h4 =>
    Cert.pos k1 (inn _ a1.1.1 r h3 h4) (.inl a1.1.2) (.inl a1.2)
  have pD : ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → 0 < pe (polyD n d) r := fun r h3 h4 =>
    Cert.pos k2 (inn _ a2.1.1 r h3 h4) (.inl a2.1.2) (.inl a2.2)
  have pK : ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → 0 < pe (pder K) r := fun r h3 h4 =>
    Cert.pos k3 (inn _ a3.1.1 r h3 h4) (.inl a3.1.2) (.inl a3.2)
  have pM : ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → 0 ≤ pe M r := fun r h3 h4 =>
    Cert.nonneg k4 (inn _ a4 r h3 h4)
  refine ⟨pA θ h1 h2, pD θ h1 h2, fun r h3 h4 _ => ?_⟩
  -- everything between two points of the interval is in the interval
  have mem : ∀ a b x : ℝ, (s : ℝ) ≤ w * a → (w : ℝ) * b ≤ t → x ∈ Set.Icc a b →
      (s : ℝ) ≤ w * x ∧ (w : ℝ) * x ≤ t := fun a b x ha hb hx =>
    ⟨ha.trans (mul_le_mul_of_nonneg_left hx.1 hw.le), (mul_le_mul_of_nonneg_left hx.2 hw.le).trans hb⟩
  have monoK : ∀ a b : ℝ, (s : ℝ) ≤ w * a → (w : ℝ) * b ≤ t → a ≤ b → pe K a ≤ pe K b := by
    intro a b ha hb hab
    refine monotoneOn_of_deriv_nonneg (convex_Icc a b) (continuous_pe K).continuousOn
      (fun x _ => (hasDerivAt_pe K x).differentiableAt.differentiableWithinAt) (fun x hx => ?_)
      (Set.left_mem_Icc.mpr hab) (Set.right_mem_Icc.mpr hab) hab
    obtain ⟨m1, m2⟩ := mem a b x ha hb (interior_subset hx)
    rw [(hasDerivAt_pe K x).deriv]
    exact (pK x m1 m2).le
  let f : ℝ → ℝ := fun y => pe (polyA n d) y ^ 2 / pe (polyD n d) y
  have hf : ∀ x : ℝ, (s : ℝ) ≤ w * x → (w : ℝ) * x ≤ t →
      HasDerivAt f (pe (polyA n d) x * (-(pe K x * pe M x)) / pe (polyD n d) x ^ 2) x := by
    intro x m1 m2
    have h5 := ((hasDerivAt_pe (polyA n d) x).pow 2).div (hasDerivAt_pe (polyD n d) x) (pD x m1 m2).ne'
    refine h5.congr_deriv ?_
    have h6 := pe_of_isZero k5 x
    simp only [polySlope, pe_padd, pe_psmul, pe_pmul] at h6
    push_cast at h6
    congr 1
    simp only [Nat.cast_ofNat, Nat.add_one_sub_one, pow_one, Pi.pow_apply]
    linear_combination pe (polyA n d) x * h6
  have cont : ∀ a b : ℝ, (s : ℝ) ≤ w * a → (w : ℝ) * b ≤ t → ContinuousOn f (Set.Icc a b) := fun a b ha hb x hx =>
    (hf x (mem a b x ha hb hx).1 (mem a b x ha hb hx).2).continuousAt.continuousWithinAt
  have diff : ∀ a b : ℝ, (s : ℝ) ≤ w * a → (w : ℝ) * b ≤ t → DifferentiableOn ℝ f (interior (Set.Icc a b)) :=
    fun a b ha hb x hx => (hf x (mem a b x ha hb (interior_subset hx)).1
      (mem a b x ha hb (interior_subset hx)).2).differentiableAt.differentiableWithinAt
  have key : f r ≤ f θ := by
    rcases le_total r θ with hr | hr
    · refine monotoneOn_of_deriv_nonneg (convex_Icc r θ) (cont r θ h3 h2) (diff r θ h3 h2) (fun x hx => ?_)
        (Set.left_mem_Icc.mpr hr) (Set.right_mem_Icc.mpr hr) hr
      have hx' := interior_subset hx
      obtain ⟨m1, m2⟩ := mem r θ x h3 h2 hx'
      rw [(hf x m1 m2).deriv]
      have h5 := monoK x θ m1 h2 hx'.2
      rw [hK] at h5
      have h6 := mul_nonneg (neg_nonneg.mpr h5) (pM x m1 m2)
      have h7 := pA x m1 m2
      exact div_nonneg (mul_nonneg h7.le (by linarith)) (sq_nonneg _)
    · refine antitoneOn_of_deriv_nonpos (convex_Icc θ r) (cont θ r h1 h4) (diff θ r h1 h4) (fun x hx => ?_)
        (Set.left_mem_Icc.mpr hr) (Set.right_mem_Icc.mpr hr) hr
      have hx' := interior_subset hx
      obtain ⟨m1, m2⟩ := mem θ r x h1 h4 hx'
      rw [(hf x m1 m2).deriv]
      have h5 := monoK θ x h1 m2 hx'.1
      rw [hK] at h5
      have h6 := mul_nonneg h5 (pM x m1 m2)
      have h7 := pA x m1 m2
      exact div_nonpos_of_nonpos_of_nonneg (mul_nonpos_of_nonneg_of_nonpos h7.le (by linarith)) (sq_nonneg _)
  exact (div_le_iff₀ (pD r h3 h4)).mp key

/-- The loss at a point where `A, D > 0` is attained. -/
theorem near_of_eq {φ : ℝ → ℝ} {n d : List ℤ} {θ L : ℝ} (h0 : 0 < θ) (e : φ θ = pe n θ / pe d θ) (hd : 0 < pe d θ)
    (hA : 0 < pe (polyA n d) θ) (hD : 0 < pe (polyD n d) θ)
    (hL : L * pe (polyD n d) θ = pe (polyA n d) θ ^ 2) : Near φ L := fun ε hε =>
  ⟨θ, n, d, h0, e, hd, hA, by have := mul_pos hε hD; linarith⟩

/-- A rational supremum `ln / ld` at a root of `K` in `[s / w, t / w]`. -/
def rootAttainedCheck (n d K cof : List ℤ) (ln ld w s t : ℤ) (cA cD : Cert) : Bool :=
  let ok (c : Cert) := decide (c.w = w) && decide (c.lo = s) && decide (c.hi = t) && decide (c.ray = false) &&
    decide (c.i = 0) && decide (c.j = 0)
  ok cA && ok cD && decide (0 < s) && decide (0 < ld) && rootCheck K w s t && cA.checkPos (polyA n d) &&
  cD.checkPos (polyD n d) && isZero (padd (polyN n d ln ld) (psmul (-1) (pmul K cof)))

theorem near_of_root {φ : ℝ → ℝ} {n d K cof : List ℤ} {ln ld w s t : ℤ} {cA cD : Cert}
    (h : rootAttainedCheck n d K cof ln ld w s t cA cD = true)
    (e : ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → φ r = pe n r / pe d r ∧ 0 < pe d r) :
    Near φ ((ln : ℝ) / ld) := by
  simp only [rootAttainedCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨a1, a2⟩, h1⟩, h2⟩, h3⟩, k1⟩, k2⟩, k3⟩ := h
  obtain ⟨θ, t1, t2, t3⟩ := exists_root h3
  have hl : (0 : ℝ) < ld := Int.cast_pos.mpr h2
  have hs : (0 : ℝ) < s := Int.cast_pos.mpr h1
  have hw : (0 : ℝ) ≤ w := by
    simp only [rootCheck, posAt, Bool.and_eq_true, decide_eq_true_eq] at h3
    exact Int.cast_nonneg h3.2.1.le
  have h0 : 0 < θ := pos_of_mul_pos_right (hs.trans_le t1) hw
  obtain ⟨⟨⟨⟨⟨b1, b2⟩, b3⟩, -⟩, b5⟩, b6⟩ := a1
  obtain ⟨⟨⟨⟨⟨c1, c2⟩, c3⟩, -⟩, c5⟩, c6⟩ := a2
  have pA := Cert.pos k1 (r := θ) ⟨by rw [b1, b2]; exact t1, fun _ => by rw [b1, b3]; exact t2⟩ (.inl b5) (.inl b6)
  have pD := Cert.pos k2 (r := θ) ⟨by rw [c1, c2]; exact t1, fun _ => by rw [c1, c3]; exact t2⟩ (.inl c5) (.inl c6)
  refine near_of_eq h0 (e θ t1 t2).1 (e θ t1 t2).2 pA pD ?_
  have h4 := pe_of_isZero k3 θ
  simp only [pe_padd, pe_psmul, pe_pmul, pe_polyN, t3] at h4
  rw [div_mul_eq_mul_div, div_eq_iff hl.ne']
  linarith

/-- With `K θ = 0`: the limit `1 - A² / D` at `θ` is a root of `m` between `a / v` and `b / v`, and the loss there is
above `ln / ld`. The certificates are for `[s / w, t / w]`, where `θ` is. -/
def limitRootCheck (n d K m cof : List ℤ) (w s t v a b ln ld : ℤ) (ca cb cl : Cert) : Bool :=
  let ok (c : Cert) := decide (c.w = w) && decide (c.lo = s) && decide (c.hi = t) && decide (c.ray = false) &&
    decide (c.i = 0) && decide (c.j = 0)
  let A2 := pmul (polyA n d) (polyA n d)
  let D := polyD n d
  ok ca && ok cb && ok cl && decide (0 < v) && decide (0 < ld) &&
  isZero (padd (hom (padd D (psmul (-1) A2)) D m).1 (psmul (-1) (pmul K cof))) &&
  ca.checkPos (padd (psmul (v - a) D) (psmul (-v) A2)) && cb.checkPos (padd (psmul (b - v) D) (psmul v A2)) &&
  cl.checkPos (padd (psmul ld A2) (psmul (-ln) D))

theorem limit_root {n d K m cof : List ℤ} {w s t v a b ln ld : ℤ} {ca cb cl : Cert}
    (h : limitRootCheck n d K m cof w s t v a b ln ld ca cb cl = true) {θ : ℝ} (t1 : (s : ℝ) ≤ w * θ)
    (t2 : (w : ℝ) * θ ≤ t) (hK : pe K θ = 0) (hD : 0 < pe (polyD n d) θ) {C : ℝ}
    (hC : C = 1 - pe (polyA n d) θ ^ 2 / pe (polyD n d) θ) :
    pe m C = 0 ∧ (a : ℝ) / v < C ∧ C < (b : ℝ) / v ∧ (ln : ℝ) / ld ≤ 1 - C := by
  simp only [limitRootCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨⟨a1, a2⟩, a3⟩, h1⟩, h2⟩, h3⟩, k1⟩, k2⟩, k3⟩ := h
  have hv : (0 : ℝ) < v := Int.cast_pos.mpr h1
  have hl : (0 : ℝ) < ld := Int.cast_pos.mpr h2
  have inn : ∀ {F : List ℤ} (c : Cert), ((((c.w = w ∧ c.lo = s) ∧ c.hi = t) ∧ c.ray = false) ∧ c.i = 0) ∧ c.j = 0 →
      c.checkPos F = true → 0 < pe F θ := by
    rintro F c ⟨⟨⟨⟨⟨e1, e2⟩, e3⟩, -⟩, e5⟩, e6⟩ k
    exact Cert.pos k ⟨by rw [e1, e2]; exact t1, fun _ => by rw [e1, e3]; exact t2⟩ (.inl e5) (.inl e6)
  have b1 := inn _ a1 k1
  have b2 := inn _ a2 k2
  have b3 := inn _ a3 k3
  simp only [pe_padd, pe_psmul, pe_pmul] at b1 b2 b3
  push_cast at b1 b2 b3
  have e : pe (polyA n d) θ ^ 2 = (1 - C) * pe (polyD n d) θ := by rw [hC]; field_simp; ring
  refine ⟨?_, ?_, ?_, ?_⟩
  · have h4 := pe_of_isZero h3 θ
    simp only [pe_padd, pe_psmul, pe_pmul, hK] at h4
    have h5 := (pe_hom (X := padd (polyD n d) (psmul (-1) (pmul (polyA n d) (polyA n d)))) (W := polyD n d) (z := θ)
      (r := C) (by simp only [pe_padd, pe_psmul, pe_pmul]; push_cast; linear_combination -e) m).1
    rw [h5] at h4
    have h6 : pe (polyD n d) θ ^ m.length * pe m C = 0 := by linarith
    exact (mul_eq_zero.mp h6).resolve_left (pow_pos hD _).ne'
  · rw [div_lt_iff₀ hv]
    have : 0 < pe (polyD n d) θ * (C * v - a) := by linear_combination b1 - v * e
    linarith [pos_of_mul_pos_right this hD.le]
  · rw [lt_div_iff₀ hv]
    have : 0 < pe (polyD n d) θ * (b - C * v) := by linear_combination b2 + v * e
    linarith [pos_of_mul_pos_right this hD.le]
  · rw [div_le_iff₀ hl]
    have : 0 < pe (polyD n d) θ * ((1 - C) * ld - ln) := by linear_combination b3 + ld * e
    linarith [pos_of_mul_pos_right this hD.le]

/-- `σ m` increases on `[a / v, b / v]`, so `m` has at most one root there. -/
def uniqueCheck (m : List ℤ) (σ v a b : ℤ) (c : Cert) : Bool :=
  decide (c.w = v) && decide (c.lo = a) && decide (c.hi = b) && decide (c.i = 0) && decide (c.j = 0) &&
  c.checkPos (pder (psmul σ m))

theorem root_unique {m : List ℤ} {σ v a b : ℤ} {c : Cert} (h : uniqueCheck m σ v a b c = true) {x y : ℝ}
    (hx : pe m x = 0 ∧ (a : ℝ) / v < x ∧ x < (b : ℝ) / v) (hy : pe m y = 0 ∧ (a : ℝ) / v < y ∧ y < (b : ℝ) / v) :
    x = y := by
  simp only [uniqueCheck, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨e1, e2⟩, e3⟩, e4⟩, e5⟩, k⟩ := h
  have hv : (0 : ℝ) < v := by
    have := k
    simp only [Cert.checkPos, Cert.check, Bool.and_eq_true, decide_eq_true_eq] at this
    rw [← e1]
    exact Int.cast_pos.mpr this.1.1.1.1.2
  have mono : StrictMonoOn (fun z : ℝ => pe (psmul σ m) z) (Set.Icc ((a : ℝ) / v) (b / v)) := by
    refine strictMonoOn_of_deriv_pos (convex_Icc _ _) (continuous_pe _).continuousOn fun z hz => ?_
    have hz' := interior_subset hz
    rw [(hasDerivAt_pe _ z).deriv]
    refine Cert.pos k ⟨?_, fun _ => ?_⟩ (.inl e4) (.inl e5)
    · rw [e1, e2]; have := (div_le_iff₀ hv).mp hz'.1; linarith
    · rw [e1, e3]; have := (le_div_iff₀ hv).mp hz'.2; linarith
  exact mono.injOn ⟨hx.2.1.le, hx.2.2.le⟩ ⟨hy.2.1.le, hy.2.2.le⟩ (by simp only [pe_psmul, hx.1, hy.1])

/-- One maximum of the loss with the number `C`: `θ` is where the loss is largest on `[s / w, t / w]`, and `1 - C` is
the loss there, for the only root `C` of `m` between `a / v` and `b / v`. -/
theorem peak_limit {n d K M m cof : List ℤ} {w s t s' t' v a b ln ld σ : ℤ} {cA cD cK cM ca cb cl c : Cert}
    (h1 : peakCheck n d K M w s t cA cD cK cM = true)
    (h2 : (rootCheck K w s' t' && decide (s ≤ s') && decide (t' ≤ t)) = true)
    (h3 : limitRootCheck n d K m cof w s' t' v a b ln ld ca cb cl = true) (h4 : uniqueCheck m σ v a b c = true) :
    ∃ θ : ℝ, (s : ℝ) ≤ w * θ ∧ (w : ℝ) * θ ≤ t ∧ 0 < pe (polyA n d) θ ∧ 0 < pe (polyD n d) θ ∧
      (∃ C : ℝ, pe m C = 0 ∧ (a : ℝ) / v < C ∧ C < (b : ℝ) / v) ∧
      ∀ C : ℝ, (pe m C = 0 ∧ (a : ℝ) / v < C ∧ C < (b : ℝ) / v) →
        (1 - C) * pe (polyD n d) θ = pe (polyA n d) θ ^ 2 ∧ (ln : ℝ) / ld ≤ 1 - C ∧
        ∀ r : ℝ, (s : ℝ) ≤ w * r → (w : ℝ) * r ≤ t → Loss n d r (1 - C) := by
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h2
  obtain ⟨⟨h2, h5⟩, h6⟩ := h2
  obtain ⟨θ, t1, t2, hK⟩ := exists_root h2
  have t3 : (s : ℝ) ≤ w * θ := (Int.cast_le.mpr h5).trans t1
  have t4 : (w : ℝ) * θ ≤ t := t2.trans (Int.cast_le.mpr h6)
  obtain ⟨pA, pD, hl⟩ := peak h1 t3 t4 hK
  obtain ⟨g1, g2, g3, g4⟩ := limit_root h3 t1 t2 hK pD rfl
  refine ⟨θ, t3, t4, pA, pD, ⟨_, g1, g2, g3⟩, fun C hC => ?_⟩
  have e := root_unique h4 hC ⟨g1, g2, g3⟩
  have e' : 1 - C = pe (polyA n d) θ ^ 2 / pe (polyD n d) θ := by rw [e]; ring
  refine ⟨by rw [e', div_mul_cancel₀ _ pD.ne'], by rw [e]; exact g4, ?_⟩
  rw [e']
  exact hl

end Real

end LimitTool
