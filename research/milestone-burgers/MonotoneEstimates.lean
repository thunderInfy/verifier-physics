import Mathlib.Analysis.Normed.Group.InfiniteSum
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Topology.Algebra.InfiniteSum.Order
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# The discrete estimates of the convergence proof, for any monotone three-point flux

A probe for PROOF_FEASIBILITY.md. The classical argument (Crandall and Majda 1980), with `G` any flux, on a box
`[m, M]`, at a ratio `lam` where the update is monotone. The data are any states in the box; no compact support and no
Lipschitz data. Nothing here is about functions of a real variable, entropy solutions or convergence.
`update` and `step` are the definitions of Godunov.lean, repeated so that this file stands alone.
-/

namespace MonotoneEstimates

open Set

def update (G : ℝ → ℝ → ℝ) (lam a b c : ℝ) : ℝ := b - lam * (G b c - G a b)

def step (G : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) (i : ℤ) : ℝ := update G lam (u (i - 1)) (u i) (u (i + 1))

/-- H5 of Godunov.lean: the update is non-decreasing in each argument on the box. -/
def MonoOn (G : ℝ → ℝ → ℝ) (m M lam : ℝ) : Prop :=
  ∀ a ∈ Icc m M, ∀ b ∈ Icc m M, ∀ c ∈ Icc m M, ∀ a' ∈ Icc m M, ∀ b' ∈ Icc m M, ∀ c' ∈ Icc m M,
    a ≤ a' → b ≤ b' → c ≤ c' → update G lam a b c ≤ update G lam a' b' c'

/-- H4 of Godunov.lean, with any constant `K`. -/
def LipOn (G : ℝ → ℝ → ℝ) (m M K : ℝ) : Prop :=
  ∀ a ∈ Icc m M, ∀ b ∈ Icc m M, ∀ a' ∈ Icc m M, ∀ b' ∈ Icc m M,
    |G a b - G a' b'| ≤ K * max |a - a'| |b - b'|

/-- The numerical entropy flux for the constant `k`. -/
def entFlux (G : ℝ → ℝ → ℝ) (k a b : ℝ) : ℝ := G (max a k) (max b k) - G (min a k) (min b k)

variable {G : ℝ → ℝ → ℝ} {m M lam K : ℝ}

theorem update_const (k : ℝ) : update G lam k k k = k := by simp [update]

theorem max_mem {a b : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M) : max a b ∈ Icc m M :=
  ⟨le_max_of_le_left ha.1, max_le ha.2 hb.2⟩

theorem min_mem {a b : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M) : min a b ∈ Icc m M :=
  ⟨le_min ha.1 hb.1, min_le_of_left_le ha.2⟩

theorem update_mem (h : MonoOn G m M lam) {a b c : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M) (hc : c ∈ Icc m M) :
    update G lam a b c ∈ Icc m M := by
  have hm : m ∈ Icc m M := ⟨le_rfl, ha.1.trans ha.2⟩
  have hM : M ∈ Icc m M := ⟨ha.1.trans ha.2, le_rfl⟩
  have lo := h m hm m hm m hm a ha b hb c hc ha.1 hb.1 hc.1
  have hi := h a ha b hb c hc M hM M hM M hM ha.2 hb.2 hc.2
  rw [update_const] at lo hi
  exact ⟨lo, hi⟩

/-- Two updates differ by at most the update of the maxima minus the update of the minima. -/
theorem abs_update_sub_le (h : MonoOn G m M lam) {a b c a' b' c' : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M)
    (hc : c ∈ Icc m M) (ha' : a' ∈ Icc m M) (hb' : b' ∈ Icc m M) (hc' : c' ∈ Icc m M) :
    |update G lam a b c - update G lam a' b' c'| ≤ |b - b'| -
      lam * ((G (max b b') (max c c') - G (min b b') (min c c')) -
        (G (max a a') (max b b') - G (min a a') (min b b'))) := by
  have p := h a ha b hb c hc _ (max_mem ha ha') _ (max_mem hb hb') _ (max_mem hc hc')
    (le_max_left _ _) (le_max_left _ _) (le_max_left _ _)
  have p' := h a' ha' b' hb' c' hc' _ (max_mem ha ha') _ (max_mem hb hb') _ (max_mem hc hc')
    (le_max_right _ _) (le_max_right _ _) (le_max_right _ _)
  have q := h _ (min_mem ha ha') _ (min_mem hb hb') _ (min_mem hc hc') a ha b hb c hc
    (min_le_left _ _) (min_le_left _ _) (min_le_left _ _)
  have q' := h _ (min_mem ha ha') _ (min_mem hb hb') _ (min_mem hc hc') a' ha' b' hb' c' hc'
    (min_le_right _ _) (min_le_right _ _) (min_le_right _ _)
  have e : |b - b'| = max b b' - min b b' := by rw [max_sub_min_eq_abs, abs_sub_comm]
  rw [e]
  unfold update at *
  rw [abs_le]
  constructor <;> linarith

/-- **The discrete entropy inequality**, for every real `k`, inside the box or not. -/
theorem entropy_le (h : MonoOn G m M lam) {a b c : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M) (hc : c ∈ Icc m M)
    (k : ℝ) :
    |update G lam a b c - k| ≤ |b - k| - lam * (entFlux G k b c - entFlux G k a b) := by
  have hu := update_mem h ha hb hc
  rcases lt_or_ge k m with h1 | h1
  · have l : ∀ x ∈ Icc m M, k ≤ x := fun x hx => h1.le.trans hx.1
    simp only [entFlux, max_eq_left (l _ ha), max_eq_left (l _ hb), max_eq_left (l _ hc), min_eq_right (l _ ha),
      min_eq_right (l _ hb), min_eq_right (l _ hc)]
    rw [abs_of_nonneg (sub_nonneg.mpr (l _ hu)), abs_of_nonneg (sub_nonneg.mpr (l _ hb))]
    unfold update
    linarith
  rcases lt_or_ge M k with h2 | h2
  · have l : ∀ x ∈ Icc m M, x ≤ k := fun x hx => hx.2.trans h2.le
    simp only [entFlux, max_eq_right (l _ ha), max_eq_right (l _ hb), max_eq_right (l _ hc), min_eq_left (l _ ha),
      min_eq_left (l _ hb), min_eq_left (l _ hc)]
    rw [abs_of_nonpos (sub_nonpos.mpr (l _ hu)), abs_of_nonpos (sub_nonpos.mpr (l _ hb))]
    unfold update
    linarith
  · have hk : k ∈ Icc m M := ⟨h1, h2⟩
    have := abs_update_sub_le h ha hb hc hk hk hk
    rwa [update_const] at this

/-- **Consistency of the entropy flux**: it is within `2 K |a - b|` of its value at equal states, for every real `k`. -/
theorem entFlux_consistent (hG : LipOn G m M K) (hK : 0 ≤ K) {a b : ℝ} (ha : a ∈ Icc m M) (hb : b ∈ Icc m M) (k : ℝ) :
    |entFlux G k a b - entFlux G k a a| ≤ 2 * K * |a - b| := by
  have base : |G a b - G a a| ≤ K * |a - b| := by
    have := hG a ha b hb a ha a ha
    rwa [sub_self, abs_zero, max_eq_right (abs_nonneg _), abs_sub_comm b a] at this
  have n : 0 ≤ K * |a - b| := by positivity
  rcases lt_or_ge k m with h1 | h1
  · have l : ∀ x ∈ Icc m M, k ≤ x := fun x hx => h1.le.trans hx.1
    simp only [entFlux, max_eq_left (l _ ha), max_eq_left (l _ hb), min_eq_right (l _ ha), min_eq_right (l _ hb)]
    rw [show G a b - G k k - (G a a - G k k) = G a b - G a a by ring]
    linarith
  rcases lt_or_ge M k with h2 | h2
  · have l : ∀ x ∈ Icc m M, x ≤ k := fun x hx => hx.2.trans h2.le
    simp only [entFlux, max_eq_right (l _ ha), max_eq_right (l _ hb), min_eq_left (l _ ha), min_eq_left (l _ hb)]
    rw [show G k k - G a b - (G k k - G a a) = -(G a b - G a a) by ring, abs_neg]
    linarith
  · have hk : k ∈ Icc m M := ⟨h1, h2⟩
    have p := hG _ (max_mem ha hk) _ (max_mem hb hk) _ (max_mem ha hk) _ (max_mem ha hk)
    have q := hG _ (min_mem ha hk) _ (min_mem hb hk) _ (min_mem ha hk) _ (min_mem ha hk)
    rw [sub_self, abs_zero, max_eq_right (abs_nonneg (max b k - max a k))] at p
    rw [sub_self, abs_zero, max_eq_right (abs_nonneg (min b k - min a k))] at q
    have p1 : |max b k - max a k| ≤ |a - b| := by
      rw [abs_sub_comm a b]; exact abs_max_sub_max_le_abs b a k
    have q1 : |min b k - min a k| ≤ |a - b| := by
      rw [abs_sub_comm a b]; simpa using abs_min_sub_min_le_max b k a k
    have p2 := p.trans (mul_le_mul_of_nonneg_left p1 hK)
    have q2 := q.trans (mul_le_mul_of_nonneg_left q1 hK)
    rw [abs_le] at *
    unfold entFlux
    constructor <;> linarith [p2.1, p2.2, q2.1, q2.2]

/-- **One step contracts in l1**: for states in the box whose difference is summable. -/
theorem step_contraction (h : MonoOn G m M lam) (hG : LipOn G m M K) (hK : 0 ≤ K) {u v : ℤ → ℝ}
    (hu : ∀ i, u i ∈ Icc m M) (hv : ∀ i, v i ∈ Icc m M) (hs : Summable fun i => |u i - v i|) :
    (Summable fun i => |step G lam u i - step G lam v i|) ∧
      ∑' i, |step G lam u i - step G lam v i| ≤ ∑' i, |u i - v i| := by
  set q : ℤ → ℝ := fun i => G (max (u i) (v i)) (max (u (i + 1)) (v (i + 1))) -
    G (min (u i) (v i)) (min (u (i + 1)) (v (i + 1))) with hq
  have hs1 : Summable fun i : ℤ => |u (i + 1) - v (i + 1)| :=
    (Equiv.addRight (1 : ℤ)).summable_iff (f := fun i => |u i - v i|) |>.mpr hs
  have e : ∀ x y : ℝ, |max x y - min x y| = |x - y| := fun x y => by
    rw [max_sub_min_eq_abs, abs_abs, abs_sub_comm]
  have hqs : Summable q := by
    refine Summable.of_norm_bounded ((hs.add hs1).mul_left K) fun i => ?_
    have := hG _ (max_mem (hu i) (hv i)) _ (max_mem (hu (i + 1)) (hv (i + 1))) _ (min_mem (hu i) (hv i)) _
      (min_mem (hu (i + 1)) (hv (i + 1)))
    rw [e, e] at this
    exact this.trans (mul_le_mul_of_nonneg_left (max_le_add_of_nonneg (abs_nonneg _) (abs_nonneg _)) hK)
  have hqs1 : Summable fun i : ℤ => q (i - 1) := (Equiv.subRight (1 : ℤ)).summable_iff.mpr hqs
  have hsum : Summable fun i => |u i - v i| - lam * (q i - q (i - 1)) := hs.sub ((hqs.sub hqs1).mul_left lam)
  have hpt : ∀ i, |step G lam u i - step G lam v i| ≤ |u i - v i| - lam * (q i - q (i - 1)) := fun i => by
    have := abs_update_sub_le h (hu (i - 1)) (hu i) (hu (i + 1)) (hv (i - 1)) (hv i) (hv (i + 1))
    simpa only [hq, sub_add_cancel] using this
  have hl : Summable fun i => |step G lam u i - step G lam v i| := hsum.of_nonneg_of_le (fun _ => abs_nonneg _) hpt
  refine ⟨hl, (hl.tsum_le_tsum hpt hsum).trans_eq ?_⟩
  have shift : ∑' i : ℤ, q (i - 1) = ∑' i, q i := (Equiv.subRight (1 : ℤ)).tsum_eq q
  rw [hs.tsum_sub ((hqs.sub hqs1).mul_left lam), tsum_mul_left, hqs.tsum_sub hqs1, shift]
  ring

theorem run_mem (h : MonoOn G m M lam) {u : ℤ → ℝ} (hu : ∀ i, u i ∈ Icc m M) (n : ℕ) :
    ∀ i, (step G lam)^[n] u i ∈ Icc m M := by
  induction n with
  | zero => exact hu
  | succ n ih =>
    intro i
    rw [Function.iterate_succ_apply']
    exact update_mem h (ih _) (ih _) (ih _)

/-- **n steps contract in l1.** -/
theorem run_contraction (h : MonoOn G m M lam) (hG : LipOn G m M K) (hK : 0 ≤ K) {u v : ℤ → ℝ}
    (hu : ∀ i, u i ∈ Icc m M) (hv : ∀ i, v i ∈ Icc m M) (hs : Summable fun i => |u i - v i|) (n : ℕ) :
    (Summable fun i => |(step G lam)^[n] u i - (step G lam)^[n] v i|) ∧
      ∑' i, |(step G lam)^[n] u i - (step G lam)^[n] v i| ≤ ∑' i, |u i - v i| := by
  induction n with
  | zero => exact ⟨hs, le_rfl⟩
  | succ n ih =>
    simp only [Function.iterate_succ_apply']
    have := step_contraction h hG hK (run_mem h hu n) (run_mem h hv n) ih.1
    exact ⟨this.1, this.2.trans ih.2⟩

theorem run_shift (u : ℤ → ℝ) (n : ℕ) :
    (step G lam)^[n] (fun i => u (i + 1)) = fun i => (step G lam)^[n] u (i + 1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply', ih]
    funext i
    simp only [step, show i - 1 + 1 = i + 1 - 1 by ring]

/-- **The variation does not grow**, for data of bounded variation (a jump is allowed). -/
theorem run_variation (h : MonoOn G m M lam) (hG : LipOn G m M K) (hK : 0 ≤ K) {u : ℤ → ℝ}
    (hu : ∀ i, u i ∈ Icc m M) (hs : Summable fun i => |u (i + 1) - u i|) (n : ℕ) :
    (Summable fun i => |(step G lam)^[n] u (i + 1) - (step G lam)^[n] u i|) ∧
      ∑' i, |(step G lam)^[n] u (i + 1) - (step G lam)^[n] u i| ≤ ∑' i, |u (i + 1) - u i| := by
  have := run_contraction h hG hK (u := fun i => u (i + 1)) (v := u) (fun i => hu (i + 1)) hu hs n
  simpa only [run_shift] using this

/-- **One step moves the state by at most `2 lam K` times its variation.** -/
theorem step_sub_self (hG : LipOn G m M K) (hK : 0 ≤ K) (hlam : 0 ≤ lam) {u : ℤ → ℝ}
    (hu : ∀ i, u i ∈ Icc m M) (hs : Summable fun i => |u (i + 1) - u i|) :
    (Summable fun i => |step G lam u i - u i|) ∧
      ∑' i, |step G lam u i - u i| ≤ 2 * lam * K * ∑' i, |u (i + 1) - u i| := by
  set d : ℤ → ℝ := fun i => |u (i + 1) - u i| with hd
  have hs1 : Summable fun i : ℤ => d (i - 1) := (Equiv.subRight (1 : ℤ)).summable_iff.mpr hs
  have hr : Summable fun i => lam * K * (d i + d (i - 1)) := (hs.add hs1).mul_left _
  have hpt : ∀ i, |step G lam u i - u i| ≤ lam * K * (d i + d (i - 1)) := fun i => by
    have p := hG _ (hu i) _ (hu (i + 1)) _ (hu (i - 1)) _ (hu i)
    have e1 : |u i - u (i - 1)| = d (i - 1) := by simp only [hd, sub_add_cancel]
    rw [e1] at p
    have q := p.trans (mul_le_mul_of_nonneg_left (max_le_add_of_nonneg (abs_nonneg _) (abs_nonneg _)) hK)
    have e2 : step G lam u i - u i = -(lam * (G (u i) (u (i + 1)) - G (u (i - 1)) (u i))) := by
      simp only [step, update]; ring
    rw [e2, abs_neg, abs_mul, abs_of_nonneg hlam]
    have := mul_le_mul_of_nonneg_left q hlam
    linarith
  have hl : Summable fun i => |step G lam u i - u i| := hr.of_nonneg_of_le (fun _ => abs_nonneg _) hpt
  refine ⟨hl, (hl.tsum_le_tsum hpt hr).trans_eq ?_⟩
  have shift : ∑' i : ℤ, d (i - 1) = ∑' i, d i := (Equiv.subRight (1 : ℤ)).tsum_eq d
  rw [tsum_mul_left, hs.tsum_add hs1, shift]
  ring

#print axioms entropy_le
#print axioms entFlux_consistent
#print axioms run_contraction
#print axioms run_variation
#print axioms step_sub_self

end MonotoneEstimates
