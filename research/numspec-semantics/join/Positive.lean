namespace NumSpec.Join

open Rays (Certificate Quad quadratic)
open Sectors (sign coefficients)
open Transfer (anchorP pL pR qLine endpoint_transfer)

/-- The two conclusions of Center.sharp at a specified rational radius. -/
def Sharp (f : Flux) (R : ℚ) : Prop :=
  (∀ c : ℝ, 0 ≤ c → (MonotoneUnderCFL f c ↔ c ≤ (R : ℝ))) ∧
  (∀ c : ℝ, (R : ℝ) < c → ∀ lam : ℝ, 0 < lam →
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
      H f lam v < H f lam u)

def Digit (x : ℚ) : Prop := x = -1 ∨ x = 0 ∨ x = 1

def Ternary (t : Triple ℚ) : Prop := Digit t.1 ∧ Digit t.2.1 ∧ Digit t.2.2

def TernaryCert (d : Certificate) : Prop := Ternary d.z ∧ Ternary d.l ∧ Ternary d.r

private theorem digit_sign (i e : Bool) : Digit (sign i * (if e then 1 else 0)) := by
  cases i <;> cases e <;> simp [Digit, sign]

private theorem digits (i j first diag : Bool) :
    Digit (anchorP i first diag) ∧ Digit (pL i) ∧ Digit (pR i) ∧
    Digit (qLine j first diag).1 ∧ Digit (qLine j first diag).2 := by
  refine ⟨digit_sign i _, ?_, ?_, digit_sign j _, ?_⟩
  · cases i <;> unfold Digit <;> decide +kernel
  · cases i <;> unfold Digit <;> decide +kernel
  · cases j <;> cases first <;> simp [qLine, Digit, sign]

private theorem box {t : Triple ℚ} (h : Ternary t) : inBox 1 1 t := by
  have bound {x : ℚ} (hx : Digit x) : 1 * |x| ≤ 1 := by
    rcases hx with rfl | rfl | rfl <;> norm_num
  exact ⟨bound h.1, bound h.2.1, bound h.2.2⟩

private theorem checked {f : Flux} {d : Certificate} {k : ℚ}
    (ht : TernaryCert d) (ho : ordered d.l d.r) (hr : 0 ≤ d.radius)
    (hd : ∃ a, Rays.delta f d = some (0, k, a)) (hk : k < 0)
    (he : d.r.2.1 - d.l.2.1 + d.radius * k = 0) : Rays.check f d = true := by
  obtain ⟨a, ha⟩ := hd
  unfold Rays.check
  rw [ha]
  exact decide_eq_true ⟨hr, box ht.1, box ht.2.1, box ht.2.2, ho, rfl, hk, he⟩

/-- Remove the sign on the reversed side to recover the actual flux. -/
private theorem raw_reverse {f : Flux} {p q : Rays.Line} {a : Quad}
    (h : Transfer.sideQuad f true p q = some a) :
    quadratic q p f = some (-a.1, -a.2.1, -a.2.2) := by
  obtain ⟨b, hb, rfl⟩ := Option.map_eq_some_iff.mp h
  simp only [neg_neg, hb]

def positive (i e jF firstF diagF jR firstR diagR : Bool) (M : ℚ) : Certificate :=
  let a := qLine jR firstR diagR
  let d := qLine jF firstF diagF
  ⟨1/M, (a.1, sign i * (if e then 1 else 0), d.1),
    (a.2, pL i, d.2), (a.2, pR i, d.2)⟩

variable {f : Flux} {i e jF firstF diagF jR firstR diagR : Bool} {uF vF uR vR M : ℚ}

theorem positive_ternary : TernaryCert (positive i e jF firstF diagF jR firstR diagR M) := by
  obtain ⟨_, hl, hr, hf, hf'⟩ := digits i jF firstF diagF
  obtain ⟨_, _, _, ha, ha'⟩ := digits i jR firstR diagR
  exact ⟨⟨ha, digit_sign i e, hf⟩, ⟨ha', hl, hf'⟩, ⟨ha', hr, hf'⟩⟩

variable (hF : coefficients f false i jF firstF = some (uF, vF))
  (eF : (firstF || diagF) = e)
  (hR : coefficients f true i jR firstR = some (uR, vR))
  (eR : (firstR || diagR) = e)
  (hs : M = (if diagF then vF else uF) + (if diagR then vR else uR))
include hF eF hR eR hs

/-- Incoming is the negative of the reversed side, outgoing is subtracted. -/
theorem positive_delta :
    ∃ a, Rays.delta f (positive i e jF firstF diagF jR firstR diagR M) = some (0, -M, a) := by
  obtain ⟨l, r, hl, hr, h0, hk⟩ := endpoint_transfer hF diagF
  obtain ⟨s, t, hsl, htr, h1, hj⟩ := endpoint_transfer hR diagR
  have hs' := raw_reverse hsl
  have ht' := raw_reverse htr
  simp only [Transfer.sideQuad, Bool.false_eq_true, if_false, anchorP, eF, eR] at hl hr hs' ht'
  refine ⟨(-t.2.2 - r.2.2) - (-s.2.2 - l.2.2), ?_⟩
  simp only [Rays.delta, Rays.balance, positive, hl, hr, hs', ht', Rays.both,
    Option.bind_some, Option.map_some, Rays.minus, h0, h1, sub_self, Option.some.injEq,
    Prod.mk.injEq, true_and, and_true]
  rw [hs, ← hk, ← hj]
  ring

variable (hp : 0 < M)
include hp

theorem positive_check :
    Rays.check f (positive i e jF firstF diagF jR firstR diagR M) = true := by
  have gap := Transfer.endpoint_gap i
  have le : pL i ≤ pR i := le_trans (min_le_left _ _) (le_max_left _ _)
  refine checked positive_ternary ⟨le_rfl, le, le_rfl⟩ (div_nonneg zero_le_one hp.le)
    (positive_delta hF eF hR eR hs) (neg_neg_of_pos hp) ?_
  simp only [positive, gap, mul_neg, div_mul_cancel₀ _ hp.ne', add_neg_cancel]

variable (lo : Center.lower f (1/M) = true)
include lo

theorem positive_certify :
    Center.certify f (positive i e jF firstF diagF jR firstR diagR M) = true :=
  Bool.and_eq_true_iff.mpr ⟨positive_check hF eF hR eR hs hp, lo⟩

theorem positive_sharp : Sharp f (1/M) :=
  Center.sharp (positive_certify hF eF hR eR hs hp lo)

#print axioms positive_ternary
#print axioms positive_delta
#print axioms positive_check
#print axioms positive_certify
#print axioms positive_sharp

end NumSpec.Join
