/-! Checked Burgers files with sharp radii approaching one half from below. -/

namespace NumSpec.Pipeline

open Rigidity Rigidity.Sharp
open Text.Optimal
open Text.Values (Allowed)

/-- Both layouts certify the same positive-part flux and sharp radius.
The layout proposing one half receives a negative verdict. -/
theorem order_file {W : ℝ} (ha : Allowed W) (hw : 2 < W) :
    ∃ (t : Text.Tree .expr) (d : Rays.Certificate),
      meaning t = (fun p q => (P p ^ 2 + P (-q) ^ 2) / 2 + (W - 1) * (P p * P (-q))) ∧
      (∀ flag : Bool, ∃ bytes : List ℕ,
        bytes = Decode.layout flag (t.spell.map Char.toNat) ∧
        Decode.decode bytes = some (flag, t) ∧
        run bytes = .certified d (if flag then some false else none)) ∧
      Center.certify t.compile d = true ∧ (d.radius : ℝ) = 1 / W ∧
      0 < (d.radius : ℝ) ∧ Consistent (meaning t) ∧
      (∀ c : ℝ, 0 < c → (UnderCFL (meaning t) c ↔ c ≤ 1 / W)) := by
  have half : Allowed (1/2) := ⟨105, 1, by norm_num⟩
  have h : Feasible (1/2) (1/2) 0 W :=
    ⟨half, half, ⟨0, 0, by norm_num⟩, ha, le_rfl, le_rfl, le_rfl,
      by rw [max_self]; linarith only [hw]⟩
  obtain ⟨t, d, hd, hc, hr, ht⟩ := checked_tree h
  have hW : 1 ≤ W := by linarith only [hw]
  have hp : 0 < W := zero_lt_one.trans_le hW
  have hcost : cost (1/2) (1/2) 0 W = W := by
    norm_num [cost, Four.M, Four.D, Four.m, max_def, hW,
      not_le.mpr (show 1 < W by linarith only [hw])]
  rw [hcost] at hr
  refine ⟨t, d, ?_, ?_, hc, hr, hr.symm ▸ one_div_pos.mpr hp, ?_, ?_⟩
  · rw [ht]
    funext p q
    -- The cap and the core target are both one, so the lowering term vanishes.
    have hcap : Explicit.cap 0 0 0 = 1 := by
      norm_num [Explicit.cap, Four.D, Four.m, max_def]
    norm_num [Explicit.flux, hcap, min_eq_right hW, Explicit.core, Explicit.lowered,
      Four.D, Joint.flux, Joint.H, E]
  · intro flag
    have he := Decode.decode_spell flag t
    refine ⟨_, rfl, he, certified_iff.mpr ⟨flag, t, he, hd, ?_⟩⟩
    have hlt : d.radius < (1/2 : ℚ) := by
      rw [← Rat.cast_lt (K := ℝ), hr, show ((1/2 : ℚ) : ℝ) = 1/2 by norm_num,
        div_lt_div_iff₀ hp (by norm_num), one_mul, one_mul]
      exact hw
    rw [compareProposal, decide_eq_false (not_le.mpr hlt)]
  · have hf := (Discover.accepted_iff.mp hd).2
    exact fun u => (t.correct u u).symm.trans (hf u)
  · intro c hpos
    have eq : meaning t = fun p q => eval p q t.compile :=
      funext fun p => funext fun q => (t.correct p q).symm
    rw [eq, underCFL_eval_iff, ← hr]
    exact (Discover.burgers_spec hd).2.2.sharp.1 c hpos.le

/-- Each weight is representable and strictly exceeds two. -/
theorem order_weight (n : ℕ) :
    Allowed (2 + 1 / (210 : ℝ)^n) ∧ 2 < 2 + 1 / (210 : ℝ)^n := by
  have hp : 0 < (210 : ℝ)^n := pow_pos (by norm_num) n
  refine ⟨⟨2 * 210^n + 1, n, ?_⟩, lt_add_of_pos_right _ (one_div_pos.mpr hp)⟩
  push_cast
  rw [add_mul, div_mul_cancel₀ _ hp.ne']

/-- The allowed weights come arbitrarily close to two from above. -/
theorem order_weight_close {ε : ℝ} (hε : 0 < ε) :
    ∃ n : ℕ, 2 + 1 / (210 : ℝ)^n < 2 + ε := by
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt (1/ε) (by norm_num : (1 : ℝ) < 210)
  refine ⟨n, ?_⟩
  rw [add_lt_add_iff_left, div_lt_iff₀' (pow_pos (by norm_num) n)]
  exact (div_lt_iff₀ hε).mp hn

end NumSpec.Pipeline
