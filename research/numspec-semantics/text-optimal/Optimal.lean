/-! Optimal Burgers radii for meanings of digit-division grammar trees. -/

namespace NumSpec.Text.Values.Allowed

variable {x y : ℝ}

private theorem sub (hx : Allowed x) (hy : Allowed y) : Allowed (x - y) := by
  rw [sub_eq_add_neg]
  exact hx.add hy.neg

private theorem max (hx : Allowed x) (hy : Allowed y) : Allowed (Max.max x y) := by
  rcases le_total x y with h | h
  · rwa [max_eq_right h]
  · rwa [max_eq_left h]

private theorem min (hx : Allowed x) (hy : Allowed y) : Allowed (Min.min x y) := by
  rcases le_total x y with h | h
  · rwa [min_eq_left h]
  · rwa [min_eq_right h]

private theorem abs (hx : Allowed x) : Allowed |x| := by
  rw [abs_eq_max_neg]
  exact hx.max hx.neg

end NumSpec.Text.Values.Allowed

namespace NumSpec.Text.Optimal

open Rigidity Values

noncomputable section

def meaning (t : Tree .expr) (p q : ℝ) := Tree.meaning p q t

private theorem one : Allowed 1 := ⟨1, 0, by norm_num⟩
private theorem two : Allowed 2 := ⟨2, 0, by norm_num⟩

private def Rep (f : ℝ → ℝ → ℝ) := ∃ t : Tree .expr, meaning t = f

namespace Rep

variable {f g : ℝ → ℝ → ℝ}

private theorem add (hf : Rep f) (hg : Rep g) : Rep (fun p q => f p q + g p q) := by
  obtain ⟨s, rfl⟩ := hf
  obtain ⟨t, rfl⟩ := hg
  exact ⟨plus s t, rfl⟩

private theorem sub (hf : Rep f) (hg : Rep g) : Rep (fun p q => f p q - g p q) := by
  obtain ⟨s, rfl⟩ := hf
  obtain ⟨t, rfl⟩ := hg
  exact ⟨minus s t, rfl⟩

private theorem mul (hf : Rep f) (hg : Rep g) : Rep (fun p q => f p q * g p q) := by
  obtain ⟨s, rfl⟩ := hf
  obtain ⟨t, rfl⟩ := hg
  exact ⟨times s t, rfl⟩

private theorem sq (hf : Rep f) : Rep (fun p q => f p q ^ 2) := by
  obtain ⟨s, rfl⟩ := hf
  exact ⟨.ofTerm (.ofPower (.square (.paren s))), rfl⟩

private theorem half (hf : Rep f) : Rep (fun p q => f p q / 2) := by
  obtain ⟨s, rfl⟩ := hf
  refine ⟨.ofTerm (.div (asTerm s) ⟨2, by decide⟩), ?_⟩
  funext p q
  simp [meaning, Tree.meaning, asTerm]

private theorem scale (hf : Rep f) {x : ℝ} (hx : Allowed x) :
    Rep (fun p q => x * f p q) := by
  obtain ⟨s, rfl⟩ := hf
  obtain ⟨t, ht⟩ := scale_exists hx s
  exact ⟨t, funext fun p => funext (ht p)⟩

private theorem neg (hf : Rep f) : Rep (fun p q => -f p q) := by
  simpa only [neg_one_mul] using hf.scale one.neg

private theorem pos (hf : Rep f) : Rep (fun p q => Sharp.P (f p q)) := by
  obtain ⟨s, rfl⟩ := hf
  refine ⟨Values.pos s, ?_⟩
  funext p q
  simp [meaning, Sharp.P, Values.pos, atom, zero, minus, asTerm, Tree.meaning]

private theorem max (hf : Rep f) (hg : Rep g) : Rep (fun p q => Max.max (f p q) (g p q)) := by
  obtain ⟨s, rfl⟩ := hf
  obtain ⟨t, rfl⟩ := hg
  exact ⟨atom (.max s t), rfl⟩

private theorem min (hf : Rep f) (hg : Rep g) : Rep (fun p q => Min.min (f p q) (g p q)) := by
  have eq (x y : ℝ) : -Max.max (-x) (-y) = Min.min x y := by
    rcases le_total x y with h | h
    · rw [min_eq_left h, max_eq_left (neg_le_neg h), neg_neg]
    · rw [min_eq_right h, max_eq_right (neg_le_neg h), neg_neg]
  simpa only [eq] using (hf.neg.max hg.neg).neg

end Rep

-- Closure under substitution lets the reflected branch reuse the same construction.
private def Closed (F : ℝ → ℝ → ℝ) :=
  ∀ {p q : ℝ → ℝ → ℝ}, Rep p → Rep q → Rep (fun u v => F (p u v) (q u v))

variable {a b z d j k x y w c : ℝ}

private theorem closedG : Closed Joint.G :=
  fun hp hq => (hp.sub hq.pos).pos.sq.half

private theorem closedH (ha : Allowed a) (hb : Allowed b) : Closed (Joint.H a b) :=
  fun hp hq => ((closedG hp hq).scale ha).sub ((closedG hq hp).scale hb)

private theorem closedJoint (hd : Allowed d) (ha : Allowed a) (hb : Allowed b)
    (hz : Allowed z) : Closed (Joint.flux d a b z) := by
  intro p q hp hq
  have hu := hz.min (hd.sub ha)
  have he := (hp.pos.sq.add hq.neg.pos.sq).half
  exact (he.add (closedH ha hu hp hq)).add (closedH hb (hz.sub hu) hq.neg hp.neg)

private theorem closedRaised (hd : Allowed d) (ha : Allowed a) (hb : Allowed b)
    (hz : Allowed z) (hj : Allowed j) : Closed (Explicit.raised d a b z j) := by
  intro p q hp hq
  have hK := (hq.neg.pos.sq.sub (hq.neg.pos.sub hp.pos).pos.sq).half
  exact (closedJoint hd ha hb hz hp hq).add (hK.scale hj)

private theorem closedCore (ha : Allowed a) (hb : Allowed b) (hz : Allowed z)
    (hd : Allowed (Four.D a b z)) (hj : Allowed j) : Closed (Explicit.core a b z j) := by
  have total := (one.add ha).half.add (one.add hb).half
  have delta := two.mul (hj.sub total)
  dsimp only [Explicit.core]
  split
  · intro p q hp hq
    exact (closedJoint hd ha hb hz hp hq).sub
      ((hp.pos.min hq.neg.pos).sq.scale (total.sub hj))
  split
  · intro p q hp hq
    exact closedRaised hd ha hb hz delta hp hq
  · intro p q hp hq
    exact closedRaised hd hb ha hz delta hq.neg hp.neg

/-- The explicit real flux has a tree meaning even before imposing the CFL inequalities. -/
theorem flux_representable (ha : Allowed a) (hb : Allowed b) (hz : Allowed z)
    (hk : Allowed k) : ∃ t : Tree .expr, meaning t = Explicit.flux a b z k := by
  have hd : Allowed (Four.D a b z) := (ha.max hb).max ((ha.add hb).add hz).half
  have hm : Allowed (Four.m a b z) := hz.max ((ha.sub hb).abs.sub one)
  have hj : Allowed (min k (Explicit.cap a b z)) := hk.min ((one.add hd).sub hm.half)
  have hp : Rep (fun p _ => p) := ⟨atom .left, rfl⟩
  have hq : Rep (fun _ q => q) := ⟨atom .right, rfl⟩
  exact (closedCore ha hb hz hd hj hp hq).add ((hp.pos.mul hq.neg.pos).scale (hk.sub hj))

/-- At scale t the prescribed unit observations are multiplied by t². -/
def Observes (F : ℝ → ℝ → ℝ) (t x y w k : ℝ) : Prop :=
  F t 0 = x * t ^ 2 ∧ F 0 (-t) = y * t ^ 2 ∧
  F (-t) t = w * t ^ 2 ∧ F t (-t) = k * t ^ 2

def Feasible (x y w k : ℝ) : Prop :=
  Allowed x ∧ Allowed y ∧ Allowed w ∧ Allowed k ∧
  1/2 ≤ x ∧ 1/2 ≤ y ∧ w ≤ 0 ∧ max x y ≤ k

def cost (x y w k : ℝ) := Four.M (2*x - 1) (2*y - 1) (-2*w) k

private theorem observes_iff {F : ℝ → ℝ → ℝ} {t : ℝ} :
    Observes F t x y w k ↔
      Joint.Values F t (2*x - 1) (2*y - 1) (-2*w) ∧ F t (-t) = k * t ^ 2 := by
  constructor
  · rintro ⟨hx, hy, hw, hk⟩
    exact ⟨⟨by linarith only [hx], by linarith only [hy], by linarith only [hw]⟩, hk⟩
  · rintro ⟨⟨hx, hy, hw⟩, hk⟩
    exact ⟨by linarith only [hx], by linarith only [hy], by linarith only [hw], hk⟩

private theorem lower : Four.L (2*x - 1) (2*y - 1) = max x y := by
  unfold Four.L
  congr 1 <;> ring

/-- One tree is optimal at every positive scale, even against all real competitors
that meet the data at just that scale. -/
theorem radius_isGreatest (h : Feasible x y w k) :
    0 < 1 / cost x y w k ∧
    ∃ T : Tree .expr, Consistent (meaning T) ∧ UnderCFL (meaning T) (1 / cost x y w k) ∧
      ∀ t : ℝ, 0 < t → Observes (meaning T) t x y w k ∧
        IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Observes F t x y w k}
          (1 / cost x y w k) := by
  obtain ⟨hx, hy, hw, hk, h₁, h₂, h₃, h₄⟩ := h
  have ha : 0 ≤ 2*x - 1 := by linarith only [h₁]
  have hb : 0 ≤ 2*y - 1 := by linarith only [h₂]
  have hz : 0 ≤ -2*w := by linarith only [h₃]
  have hl : Four.L (2*x - 1) (2*y - 1) ≤ k := lower.trans_le h₄
  obtain ⟨T, hT⟩ := flux_representable ((two.mul hx).sub one) ((two.mul hy).sub one)
    (two.neg.mul hw) hk
  obtain ⟨hf, hc, hv⟩ := Explicit.flux_spec ha hb hz hl
  refine ⟨Four.radius_pos ha, T, ?_⟩
  rw [hT]
  refine ⟨hf, hc, fun t ht => ⟨observes_iff.mpr (hv t ht), ?_⟩⟩
  simp only [observes_iff]
  exact Four.radius_isGreatest ht ha hb hz hl

/-- Exact feasibility at a prescribed positive CFL number for the four unit values. -/
theorem exists_iff (hc : 0 < c) :
    (∃ T : Tree .expr, Consistent (meaning T) ∧ UnderCFL (meaning T) c ∧
      Observes (meaning T) 1 x y w k) ↔ Feasible x y w k ∧ cost x y w k ≤ 1 / c := by
  constructor
  · rintro ⟨T, hf, h, hv⟩
    obtain ⟨ha, hb, hz, hl, hm⟩ := (Four.exists_iff hc zero_lt_one).mp
      ⟨meaning T, hf, h, observes_iff.mp hv⟩
    obtain ⟨hx, hy, hw, hk⟩ := (Values.four_iff x y w k).mp
      ⟨T, hf, by simpa only [Observes, one_pow, mul_one, meaning] using hv⟩
    rw [lower] at hl
    exact ⟨⟨hx, hy, hw, hk, by linarith only [ha], by linarith only [hb],
      by linarith only [hz], hl⟩, hm⟩
  · rintro ⟨h, hm⟩
    obtain ⟨hr, T, hf, hopt, hv⟩ := radius_isGreatest h
    have hle := (le_div_iff₀' (one_div_pos.mp hr)).mpr ((le_div_iff₀ hc).mp hm)
    exact ⟨T, hf, Four.restrict hopt hle, (hv 1 zero_lt_one).1⟩

theorem positive_iff :
    (∃ c : ℝ, 0 < c ∧ ∃ T : Tree .expr, Consistent (meaning T) ∧ UnderCFL (meaning T) c ∧
      Observes (meaning T) 1 x y w k) ↔ Feasible x y w k := by
  constructor
  · rintro ⟨c, hc, h⟩
    exact ((exists_iff hc).mp h).1
  · intro h
    obtain ⟨hr, T, hf, hopt, hv⟩ := radius_isGreatest h
    exact ⟨_, hr, T, hf, hopt, (hv 1 zero_lt_one).1⟩

/-- A successful translation transfers the necessary conditions to the evaluated flux. -/
theorem translated_necessary {raw : List Char} {f : Flux} (h : translate raw = some f)
    (hc : 0 < c) (hf : Consistent (fun p q => eval p q f))
    (hm : MonotoneUnderCFL f c) (hv : Observes (fun p q => eval p q f) 1 x y w k) :
    Feasible x y w k ∧ cost x y w k ≤ 1 / c := by
  obtain ⟨T, _, _, _, ht⟩ := Text.sound h
  have he : (fun p q : ℝ => eval p q f) = meaning T := funext fun p => funext (ht p)
  have hu := (underCFL_eval_iff f c).mpr hm
  rw [he] at hf hu hv
  exact (exists_iff hc).mp ⟨T, hf, hu, hv⟩

/-- The p − q interpolant fails left monotonicity, but the same observations
have an optimal tree at CFL number 1/2. -/
theorem separation :
    (∃ T : Tree .expr, Consistent (meaning T) ∧ Observes (meaning T) 1 (3/4) (3/4) (-1/2) (3/4) ∧
      meaning T (1/2) (-1) = 25/32 ∧ ¬ ∃ c : ℝ, 0 < c ∧ UnderCFL (meaning T) c) ∧
    (∃ T : Tree .expr, Consistent (meaning T) ∧ UnderCFL (meaning T) (1/2) ∧
      Observes (meaning T) 1 (3/4) (3/4) (-1/2) (3/4)) := by
  have hx : Allowed (3/4) := ⟨33075, 2, by norm_num⟩
  have hw : Allowed (-1/2) := one.neg.half
  constructor
  · obtain ⟨T, ht⟩ := Values.interpolate hx hx hw hx
    have mid : meaning T (1/2) (-1) = 25/32 := by norm_num [meaning, ht, max_def]
    have last : meaning T 1 (-1) = 3/4 := by norm_num [meaning, ht, max_def]
    refine ⟨T, fun u => ?_, ?_, mid, ?_⟩
    · simp [meaning, ht, pow_two]
    · norm_num [Observes, meaning, ht, max_def]
    · rintro ⟨c, hc, h⟩
      have cmp : meaning T (1/2) (-1) ≤ meaning T 1 (-1) :=
        h.left_mono hc (-1) (by norm_num : (1 : ℝ)/2 ≤ 1)
      norm_num [mid, last] at cmp
  · apply (exists_iff (by norm_num : (0 : ℝ) < 1/2)).mpr
    refine ⟨⟨hx, hx, hw, hx, by norm_num, by norm_num, by norm_num, by norm_num⟩, ?_⟩
    norm_num [cost, Four.M, Four.D, Four.m, max_def]

end

end NumSpec.Text.Optimal
