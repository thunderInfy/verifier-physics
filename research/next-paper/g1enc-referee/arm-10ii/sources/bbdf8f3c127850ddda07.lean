import PhysVerify.Scheme
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Tactic.LinearCombination
open PhysVerify PhysVerify.Scheme

set_option linter.all false
set_option maxHeartbeats 4000000

namespace SignCover

/-- A split tree over points of type V: a node splits on x into the closed halves {0 ≤ x} and {0 ≤ -x};
a leaf is the index of a cell. -/
inductive SplitTree (V : Type) where
  | leaf : Nat → SplitTree V
  | node : (V → ℝ) → SplitTree V → SplitTree V → SplitTree V

/-- The leaves, each with the atoms of its path (root first). -/
def SplitTree.paths {V : Type} : SplitTree V → List (Nat × List (V → ℝ))
  | .leaf i => [(i, [])]
  | .node x p n => (p.paths.map fun c => (c.1, x :: c.2)) ++ (n.paths.map fun c => (c.1, (fun v => -x v) :: c.2))

/-- The cells of the leaves cover every point. -/
theorem cover {V : Type} (t : SplitTree V) (v : V) : ∃ c ∈ t.paths, ∀ a ∈ c.2, 0 ≤ a v := by
  induction t with
  | leaf i => exact ⟨(i, []), by simp [SplitTree.paths], by simp⟩
  | node x p n ihp ihn =>
    rcases le_total 0 (x v) with h | h
    · obtain ⟨c, hc, ha⟩ := ihp
      refine ⟨(c.1, x :: c.2), ?_, ?_⟩
      · simp only [SplitTree.paths, List.mem_append, List.mem_map]
        exact Or.inl ⟨c, hc, rfl⟩
      · intro a ha'
        rcases List.mem_cons.mp ha' with rfl | ha'
        · exact h
        · exact ha a ha'
    · obtain ⟨c, hc, ha⟩ := ihn
      refine ⟨(c.1, (fun v => -x v) :: c.2), ?_, ?_⟩
      · simp only [SplitTree.paths, List.mem_append, List.mem_map]
        exact Or.inr ⟨c, hc, rfl⟩
      · intro a ha'
        rcases List.mem_cons.mp ha' with rfl | ha'
        · show 0 ≤ -x v
          linarith
        · exact ha a ha'

/-- Q on the cell of every leaf, the cell being ctx and the atoms of the path. -/
def SplitTree.Under {V : Type} (Q : V → Prop) : SplitTree V → (V → Prop) → Prop
  | .leaf _, ctx => ∀ v, ctx v → Q v
  | .node x p n, ctx => p.Under Q (fun v => ctx v ∧ 0 ≤ x v) ∧ n.Under Q (fun v => ctx v ∧ 0 ≤ -x v)

theorem under_paths {V : Type} (t : SplitTree V) (Q : V → Prop) (ctx : V → Prop) (h : t.Under Q ctx) :
    ∀ c ∈ t.paths, ∀ v, ctx v → (∀ a ∈ c.2, 0 ≤ a v) → Q v := by
  induction t generalizing ctx with
  | leaf i =>
    intro c _ v hv _
    exact h v hv
  | node x p n ihp ihn =>
    intro c hc v hv ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · exact ihp _ h.1 d hd v ⟨hv, ha x (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))
    · exact ihn _ h.2 d hd v ⟨hv, ha (fun v => -x v) (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))

/-- Q shown on the cell of every leaf holds on all of ctx (through `cover`). -/
theorem whole {V : Type} (t : SplitTree V) (Q : V → Prop) (ctx : V → Prop) (h : t.Under Q ctx) :
    ∀ v, ctx v → Q v := by
  intro v hv
  obtain ⟨c, hc, ha⟩ := cover t v
  exact under_paths t Q ctx h c hc v hv ha

end SignCover


namespace SignCover

open Set Filter Topology

/-- Step 1, local monotonicity glued: f continuous on [a, b] and monotone on some [t, c], c > t, at every
t ∈ [a, b) is monotone on [a, b]. -/
theorem monotoneOn_of_local_mono {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b))
    (h : ∀ t ∈ Ico a b, ∃ c, t < c ∧ MonotoneOn f (Icc t c)) : MonotoneOn f (Icc a b) := by
  intro x hx y hy hxy
  have hsub : Icc x b ⊆ {z | f x ≤ f z} := by
    apply IsClosed.Icc_subset_of_forall_mem_nhdsWithin
    · have hc := (hf.mono (Icc_subset_Icc hx.1 le_rfl)).preimage_isClosed_of_isClosed isClosed_Icc
        (isClosed_Ici (a := f x))
      rw [inter_comm]
      exact hc
    · exact le_refl (f x)
    · rintro z ⟨hz, hzI⟩
      obtain ⟨c, hzc, hmono⟩ := h z ⟨le_trans hx.1 hzI.1, hzI.2⟩
      rw [mem_nhdsGT_iff_exists_Ioo_subset]
      refine ⟨c, hzc, fun w hw => ?_⟩
      have : f z ≤ f w := hmono ⟨le_rfl, hzc.le⟩ ⟨hw.1.le, hw.2.le⟩ hw.1.le
      exact le_trans hz this
  exact hsub ⟨hxy, hy.2⟩

/-- Step 1 (the generic 1D gluing lemma): f continuous on [a, b]; at every t ∈ [a, b) some p agrees with f on
(t, t + ε) ∩ (-∞, b] and is differentiable there with derivative ≥ 0. Then f is monotone on [a, b]. -/
theorem monotoneOn_of_local_deriv {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b))
    (h : ∀ t ∈ Ico a b, ∃ ε > 0, ∃ p : ℝ → ℝ, ∀ s ∈ Ioo t (t + ε), s ≤ b →
      f s = p s ∧ DifferentiableAt ℝ p s ∧ 0 ≤ deriv p s) : MonotoneOn f (Icc a b) := by
  apply monotoneOn_of_local_mono hf
  intro t ht
  obtain ⟨ε, hε, p, hp⟩ := h t ht
  refine ⟨min (t + ε / 2) b, lt_min (by linarith) ht.2, ?_⟩
  have hin : ∀ s ∈ Ioo t (min (t + ε / 2) b), s ∈ Ioo t (t + ε) ∧ s ≤ b := fun s hs =>
    ⟨⟨hs.1, by linarith [hs.2.trans_le (min_le_left _ _)]⟩, (hs.2.trans_le (min_le_right _ _)).le⟩
  have heq : ∀ s ∈ Ioo t (min (t + ε / 2) b), f =ᶠ[𝓝 s] p := fun s hs =>
    Filter.eventuallyEq_of_mem (isOpen_Ioo.mem_nhds hs) (fun w hw => (hp w (hin w hw).1 (hin w hw).2).1)
  apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
  · exact hf.mono (Icc_subset_Icc ht.1 (min_le_right _ _))
  · rw [interior_Icc]
    intro s hs
    exact ((hp s (hin s hs).1 (hin s hs).2).2.1.congr_of_eventuallyEq (heq s hs)).differentiableWithinAt
  · rw [interior_Icc]
    intro s hs
    rw [(heq s hs).deriv_eq]
    exact (hp s (hin s hs).1 (hin s hs).2).2.2

/-- Horner evaluation c₀ + t (c₁ + t (c₂ + …)): a univariate polynomial with real coefficients. -/
def horner : List ℝ → ℝ → ℝ
  | [], _ => 0
  | c :: cs, t => c + t * horner cs t

/-- Its derivative. -/
def hornerD : List ℝ → ℝ → ℝ
  | [], _ => 0
  | _ :: cs, t => horner cs t + t * hornerD cs t

theorem hasDerivAt_horner (cs : List ℝ) (t : ℝ) : HasDerivAt (horner cs) (hornerD cs t) t := by
  induction cs with
  | nil => simpa [horner, hornerD] using hasDerivAt_const t (0 : ℝ)
  | cons c cs ih =>
    have h : HasDerivAt (fun x => c + x * horner cs x) (horner cs t + t * hornerD cs t) t := by
      have h0 := ((hasDerivAt_id' t).mul ih).const_add c
      simpa using h0
    have e : horner (c :: cs) = fun x => c + x * horner cs x := by
      funext x
      simp [horner]
    rw [e]
    exact h

theorem continuous_horner (cs : List ℝ) : Continuous (horner cs) :=
  continuous_iff_continuousAt.mpr fun t => (hasDerivAt_horner cs t).continuousAt

noncomputable def toPoly : List ℝ → Polynomial ℝ
  | [] => 0
  | c :: cs => Polynomial.C c + Polynomial.X * toPoly cs

theorem eval_toPoly (cs : List ℝ) (t : ℝ) : (toPoly cs).eval t = horner cs t := by
  induction cs with
  | nil => simp [toPoly, horner]
  | cons c cs ih => simp [toPoly, horner, ih]

/-- A polynomial that is not identically zero has no zero on some (t, t + ε). -/
theorem horner_right_isolated (cs : List ℝ) (t : ℝ) :
    ∃ ε > 0, (∀ s ∈ Ioo t (t + ε), horner cs s ≠ 0) ∨ (∀ s, horner cs s = 0) := by
  by_cases h : ∀ s, horner cs s = 0
  · exact ⟨1, one_pos, Or.inr h⟩
  · obtain ⟨s0, hs0⟩ := not_forall.mp h
    have hp : toPoly cs ≠ 0 := by
      intro hp
      apply hs0
      rw [← eval_toPoly, hp, Polynomial.eval_zero]
    have hfin : {x | horner cs x = 0}.Finite := by
      refine (Polynomial.finite_setOf_isRoot hp).subset ?_
      intro x hx
      simp only [Set.mem_setOf_eq] at hx ⊢
      rw [Polynomial.IsRoot, eval_toPoly]
      exact hx
    have hcl : IsClosed ({x | horner cs x = 0} \ {t}) := (hfin.subset diff_subset).isClosed
    have hnot : t ∉ ({x | horner cs x = 0} \ {t}) := fun h => h.2 rfl
    obtain ⟨ε, hε, hball⟩ := Metric.isOpen_iff.mp hcl.isOpen_compl t hnot
    refine ⟨ε, hε, Or.inl ?_⟩
    intro s hs hzero
    have hsb : s ∈ Metric.ball t ε := by
      rw [Metric.mem_ball, Real.dist_eq, abs_lt]
      constructor <;> linarith [hs.1, hs.2]
    exact hball hsb ⟨hzero, fun h' => by rw [mem_singleton_iff] at h'; linarith [hs.1]⟩

/-- A continuous function with no zero on (t, t + ε) (or none at all) that is ≥ 0 at t + ε/2 is ≥ 0 on [t, t + ε). -/
theorem nonneg_on_Ico {g : ℝ → ℝ} {t ε : ℝ} (hε : 0 < ε) (hc : Continuous g)
    (h : (∀ s ∈ Ioo t (t + ε), g s ≠ 0) ∨ (∀ s, g s = 0)) (hm : 0 ≤ g (t + ε / 2)) :
    ∀ s ∈ Ico t (t + ε), 0 ≤ g s := by
  rcases h with h | h
  · have hmI : t + ε / 2 ∈ Ioo t (t + ε) := ⟨by linarith, by linarith⟩
    have hpos : 0 < g (t + ε / 2) := lt_of_le_of_ne hm (fun e => h _ hmI e.symm)
    intro s hs
    by_contra hneg'
    have hneg : g s < 0 := not_le.mp hneg'
    have h0 : (0 : ℝ) ∈ uIcc (g s) (g (t + ε / 2)) := mem_uIcc.mpr (Or.inl ⟨hneg.le, hpos.le⟩)
    obtain ⟨r, hr, hr0⟩ := intermediate_value_uIcc hc.continuousOn h0
    have hrs : r ≠ s := fun e => by rw [e] at hr0; linarith
    have hrm : r ≠ t + ε / 2 := fun e => by rw [e] at hr0; linarith
    apply h r _ hr0
    rcases mem_uIcc.mp hr with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact ⟨lt_of_le_of_lt hs.1 (lt_of_le_of_ne h1 (Ne.symm hrs)), by linarith⟩
    · exact ⟨by linarith, lt_of_lt_of_le (lt_of_le_of_ne h2 hrs) hs.2.le⟩
  · intro s _
    rw [h s]

/-- Every node of a split tree over ℝ is a polynomial. -/
def SplitTree.AllPoly : SplitTree ℝ → Prop
  | .leaf _ => True
  | .node x p n => (∃ cs : List ℝ, ∀ s, x s = horner cs s) ∧ p.AllPoly ∧ n.AllPoly

/-- No node changes sign on (t, t + ε) (or it is identically zero). -/
def SplitTree.Tame (t ε : ℝ) : SplitTree ℝ → Prop
  | .leaf _ => True
  | .node x p n => ((∀ s ∈ Ioo t (t + ε), x s ≠ 0) ∨ (∀ s, x s = 0)) ∧ p.Tame t ε ∧ n.Tame t ε

theorem SplitTree.tame_mono (T : SplitTree ℝ) {t ε δ : ℝ} (hδ : δ ≤ ε) (h : T.Tame t ε) : T.Tame t δ := by
  induction T with
  | leaf i => trivial
  | node x p n ihp ihn =>
    refine ⟨?_, ihp h.2.1, ihn h.2.2⟩
    rcases h.1 with h1 | h1
    · exact Or.inl fun s hs => h1 s ⟨hs.1, by linarith [hs.2]⟩
    · exact Or.inr h1

theorem SplitTree.tame_exists (T : SplitTree ℝ) (hT : T.AllPoly) (t : ℝ) : ∃ ε > 0, T.Tame t ε := by
  induction T with
  | leaf i => exact ⟨1, one_pos, trivial⟩
  | node x p n ihp ihn =>
    obtain ⟨⟨cs, hx⟩, hp, hn⟩ := hT
    obtain ⟨ε0, h0, hx0⟩ := horner_right_isolated cs t
    obtain ⟨ε1, h1, hp1⟩ := ihp hp
    obtain ⟨ε2, h2, hn2⟩ := ihn hn
    refine ⟨min ε0 (min ε1 ε2), lt_min h0 (lt_min h1 h2), ?_, ?_, ?_⟩
    · rcases hx0 with h | h
      · exact Or.inl fun s hs => by
          rw [hx s]
          exact h s ⟨hs.1, by linarith [hs.2, min_le_left ε0 (min ε1 ε2)]⟩
      · exact Or.inr fun s => by rw [hx s]; exact h s
    · exact p.tame_mono (le_trans (min_le_right _ _) (min_le_left _ _)) hp1
    · exact n.tame_mono (le_trans (min_le_right _ _) (min_le_right _ _)) hn2

theorem SplitTree.atoms_tame (T : SplitTree ℝ) (hT : T.AllPoly) {t ε : ℝ} (h : T.Tame t ε) :
    ∀ c ∈ T.paths, ∀ a ∈ c.2, Continuous a ∧ ((∀ s ∈ Ioo t (t + ε), a s ≠ 0) ∨ (∀ s, a s = 0)) := by
  induction T with
  | leaf i =>
    intro c hc a ha
    simp [SplitTree.paths] at hc
    subst hc
    simp at ha
  | node x p n ihp ihn =>
    obtain ⟨⟨cs, hx⟩, hp, hn⟩ := hT
    have hxc : Continuous x := by
      have : x = horner cs := funext hx
      rw [this]
      exact continuous_horner cs
    intro c hc a ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · rcases List.mem_cons.mp ha with rfl | ha'
      · exact ⟨hxc, h.1⟩
      · exact ihp hp h.2.1 d hd a ha'
    · rcases List.mem_cons.mp ha with rfl | ha'
      · refine ⟨hxc.neg, ?_⟩
        rcases h.1 with h1 | h1
        · exact Or.inl fun s hs e => h1 s hs (neg_eq_zero.mp e)
        · exact Or.inr fun s => by simp [h1 s]
      · exact ihn hn h.2.2 d hd a ha'

/-- Step 2 (the cell lemma): for a split tree whose nodes are polynomials along the line, at every t some cell
holds on all of [t, t + ε). -/
theorem SplitTree.right_cell (T : SplitTree ℝ) (hT : T.AllPoly) (t : ℝ) :
    ∃ ε > 0, ∃ c ∈ T.paths, ∀ a ∈ c.2, ∀ s ∈ Ico t (t + ε), 0 ≤ a s := by
  obtain ⟨ε, hε, hTame⟩ := T.tame_exists hT t
  obtain ⟨c, hc, ha⟩ := cover T (t + ε / 2)
  refine ⟨ε, hε, c, hc, fun a hac => ?_⟩
  obtain ⟨hcont, htame⟩ := T.atoms_tame hT hTame c hc a hac
  exact nonneg_on_Ico hε hcont htame (ha a hac)

/-- Q i on the cell of every leaf i. -/
def SplitTree.UnderI {V : Type} (Q : Nat → V → Prop) : SplitTree V → (V → Prop) → Prop
  | .leaf i, ctx => ∀ v, ctx v → Q i v
  | .node x p n, ctx => p.UnderI Q (fun v => ctx v ∧ 0 ≤ x v) ∧ n.UnderI Q (fun v => ctx v ∧ 0 ≤ -x v)

theorem underI_paths {V : Type} (t : SplitTree V) (Q : Nat → V → Prop) (ctx : V → Prop) (h : t.UnderI Q ctx) :
    ∀ c ∈ t.paths, ∀ v, ctx v → (∀ a ∈ c.2, 0 ≤ a v) → Q c.1 v := by
  induction t generalizing ctx with
  | leaf i =>
    intro c hc v hv _
    simp [SplitTree.paths] at hc
    subst hc
    exact h v hv
  | node x p n ihp ihn =>
    intro c hc v hv ha
    simp only [SplitTree.paths, List.mem_append, List.mem_map] at hc
    rcases hc with ⟨d, hd, rfl⟩ | ⟨d, hd, rfl⟩
    · exact ihp _ h.1 d hd v ⟨hv, ha x (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))
    · exact ihn _ h.2 d hd v ⟨hv, ha (fun v => -x v) (by simp)⟩ (fun a ha' => ha a (List.mem_cons_of_mem _ ha'))

/-- Steps 1 and 2 together: f continuous on [a, b]; a split tree over ℝ with polynomial nodes; on the cell of each
leaf i (within [a, b]) f equals the polynomial CS i and its derivative is ≥ 0. Then f is monotone on [a, b]. -/
theorem monotoneOn_of_cells {f : ℝ → ℝ} {a b : ℝ} (hf : ContinuousOn f (Icc a b)) (T : SplitTree ℝ)
    (hT : T.AllPoly) (CS : Nat → List ℝ)
    (hU : T.UnderI (fun i s => f s = horner (CS i) s ∧ 0 ≤ hornerD (CS i) s) (fun s => s ∈ Icc a b)) :
    MonotoneOn f (Icc a b) := by
  apply monotoneOn_of_local_deriv hf
  intro t ht
  obtain ⟨ε, hε, c, hc, hcell⟩ := T.right_cell hT t
  refine ⟨ε, hε, horner (CS c.1), fun s hs hsb => ?_⟩
  have hQ := underI_paths T _ _ hU c hc s ⟨le_trans ht.1 hs.1.le, hsb⟩
    (fun a ha => hcell a ha s ⟨hs.1.le, hs.2⟩)
  exact ⟨hQ.1, (hasDerivAt_horner _ s).differentiableAt, by rw [(hasDerivAt_horner _ s).deriv]; exact hQ.2⟩

/-- Step 3, from the axes to the componentwise order: C order-convex (its truth set an interval) and H monotone on
every segment of each axis inside C × C × C, the other two arguments fixed, give `MonotoneOn3 C H`:
H a b c ≤ H a' b c ≤ H a' b' c ≤ H a' b' c', each step on one axis segment inside the box. -/
theorem monotoneOn3_of_axes {C : ℝ → Prop} {H : ℝ → ℝ → ℝ → ℝ}
    (hC : ∀ x y z : ℝ, C x → C z → x ≤ y → y ≤ z → C y)
    (h1 : ∀ v w a b : ℝ, (∀ s ∈ Icc a b, C s ∧ C v ∧ C w) → MonotoneOn (fun s => H s v w) (Icc a b))
    (h2 : ∀ u w a b : ℝ, (∀ s ∈ Icc a b, C u ∧ C s ∧ C w) → MonotoneOn (fun s => H u s w) (Icc a b))
    (h3 : ∀ u v a b : ℝ, (∀ s ∈ Icc a b, C u ∧ C v ∧ C s) → MonotoneOn (fun s => H u v s) (Icc a b)) :
    MonotoneOn3 C H := by
  intro a b c a' b' c' ha hb hc ha' hb' hc' haa hbb hcc
  have seg : ∀ x x' : ℝ, C x → C x' → ∀ s ∈ Icc x x', C s :=
    fun x x' hx hx' s hs => hC x s x' hx hx' hs.1 hs.2
  have e1 : H a b c ≤ H a' b c :=
    h1 b c a a' (fun s hs => ⟨seg a a' ha ha' s hs, hb, hc⟩) ⟨le_rfl, haa⟩ ⟨haa, le_rfl⟩ haa
  have e2 : H a' b c ≤ H a' b' c :=
    h2 a' c b b' (fun s hs => ⟨ha', seg b b' hb hb' s hs, hc⟩) ⟨le_rfl, hbb⟩ ⟨hbb, le_rfl⟩ hbb
  have e3 : H a' b' c ≤ H a' b' c' :=
    h3 a' b' c c' (fun s hs => ⟨ha', hb', seg c c' hc hc' s hs⟩) ⟨le_rfl, hcc⟩ ⟨hcc, le_rfl⟩ hcc
  exact e1.trans (e2.trans e3)

end SignCover

theorem u7_monotonicity_leaf0 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![((1 : ℝ) / 2), (1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_p1), ((-1 : ℝ) * v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h5]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf0

theorem u7_monotonicity_leaf1 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![(v_w_p1), (v_w_m1), ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h3, h7]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf1

theorem u7_monotonicity_leaf2 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![((1 : ℝ) / 2), (1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf2

theorem u7_monotonicity_leaf3 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 6) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), ((5 : ℝ) / 2)] ![(v_w_p1), (v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h7]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf3

theorem u7_monotonicity_leaf4 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h5, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf4

theorem u7_monotonicity_leaf5 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ (um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![(1 : ℝ), ((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_p1), (v_w_m1), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf5

theorem u7_monotonicity_leaf6 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_m1 + ((1 : ℝ) / 3)), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h6, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf6

theorem u7_monotonicity_leaf7 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((3 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![((-1 : ℝ) * v_w_0 + v_w_p1), (v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show ((((u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf7

theorem u7_monotonicity_leaf8 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((3 : ℝ) / 2), (2 : ℝ)] ![(v_w_0 + v_w_p1), ((-1 : ℝ) * v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h5]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf8

theorem u7_monotonicity_leaf9 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + up1) → 0 ≤ (um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 6) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), ((5 : ℝ) / 2)] ![(v_w_0 + v_w_p1), (v_w_m1), ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h7]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf9

theorem u7_monotonicity_leaf10 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((3 : ℝ) / 2), (2 : ℝ)] ![(v_w_0 + v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf10

theorem u7_monotonicity_leaf11 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-2 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), (3 : ℝ)] ![(v_w_0 + v_w_p1), (v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h7]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf11

theorem u7_monotonicity_leaf12 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h5, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf12

theorem u7_monotonicity_leaf13 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![(1 : ℝ), ((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), (v_w_m1), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf13

theorem u7_monotonicity_leaf14 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_m1 + ((1 : ℝ) / 3)), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h6, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf14

theorem u7_monotonicity_leaf15 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + um1) → (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((3 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), (v_w_0 + v_w_m1), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ (v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = (u0) := by
    rw [show (u0 ^ (2 : ℕ)) = (u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show ((((u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - ((u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf15

theorem u7_monotonicity_leaf16 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ (u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((3 : ℝ) / 2), (2 : ℝ)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), (v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h5]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf16

theorem u7_monotonicity_leaf17 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), (3 : ℝ)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h8]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf17

theorem u7_monotonicity_leaf18 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((3 : ℝ) / 2), (2 : ℝ)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), (v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf18

theorem u7_monotonicity_leaf19 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 6) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), ((5 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_m1), (v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h8]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf19

theorem u7_monotonicity_leaf20 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ (u0 + up1) → 0 ≤ (um1) → 0 ≤ (u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h5, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf20

theorem u7_monotonicity_leaf21 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ (u0 + up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((3 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![(v_w_0 + v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf21

theorem u7_monotonicity_leaf22 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ (u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_m1 + ((1 : ℝ) / 3)), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h6, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf22

theorem u7_monotonicity_leaf23 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ (up1) → 0 ≤ (u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![(1 : ℝ), ((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0 + v_w_p1), ((-1 : ℝ) * v_w_m1), ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h9]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ (v_w_p1) → 0 ≤ (v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = (up1) := by
    rw [show (up1 ^ (2 : ℕ)) = (up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - ((up1))) ^ (2 : ℕ)) = (u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf23

theorem u7_monotonicity_leaf24 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ (um1) → 0 ≤ (u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![((1 : ℝ) / 2), (1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_p1), (v_w_0 + v_w_m1), ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h5]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf24

theorem u7_monotonicity_leaf25 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 6) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), ((5 : ℝ) / 2)] ![((-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h8]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf25

theorem u7_monotonicity_leaf26 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![((1 : ℝ) / 2), (1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_p1), (v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_m1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h4, h6]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf26

theorem u7_monotonicity_leaf27 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * u0 + up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ ((2 : ℝ) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((-1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![((-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_m1), (v_w_0 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h1, h3, h8]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), ((-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h1]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf27

theorem u7_monotonicity_leaf28 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ (u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((3 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h5, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ (v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf28

theorem u7_monotonicity_leaf29 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ (um1) → 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h3]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 3) ![((3 : ℝ) / 2), ((1 : ℝ) / 2), (2 : ℝ)] ![(v_w_0 + (-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h4, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = (um1) := by
    rw [show (um1 ^ (2 : ℕ)) = (um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) := by
    rw [show ((((um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf29

theorem u7_monotonicity_leaf30 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ (u0 + (-1 : ℝ) * um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((2 : ℝ) / 3) ![((1 : ℝ) / 2), ((1 : ℝ) / 2)] ![(v_w_m1 + ((1 : ℝ) / 3)), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h6, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf30

theorem u7_monotonicity_leaf31 : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * u0) → 0 ≤ ((-1 : ℝ) * up1) → 0 ≤ (u0 + (-1 : ℝ) * up1) → 0 ≤ ((-1 : ℝ) * um1) → 0 ≤ ((-1 : ℝ) * u0 + um1) → (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 b0 b1 b2 b3 b4
  have hl0 : lam ≠ 0 := ne_of_gt hlam
  have f0 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((-1 : ℝ) / 2) * v_w_0 + ((1 : ℝ) / 2) * v_w_m1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![((1 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0 + v_w_m1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num)]) (fun j => by fin_cases j; exacts [h4]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g0 := f0 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f1 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (v_w_0 + ((-1 : ℝ) / 2) * v_w_m1 + ((1 : ℝ) / 2) * v_w_p1 + (1 : ℝ)) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas ((1 : ℝ) / 2) ![(1 : ℝ), ((1 : ℝ) / 2), ((3 : ℝ) / 2)] ![(v_w_0 + (-1 : ℝ) * v_w_p1), ((-1 : ℝ) * v_w_m1), (v_w_p1 + ((1 : ℝ) / 3))] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h2, h3, h10]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g1 := f1 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have f2 : ∀ v_lam v_w_0 v_w_m1 v_w_p1 : ℝ, 0 ≤ ((-1 : ℝ) * v_w_0) → 0 ≤ ((-1 : ℝ) * v_w_p1) → 0 ≤ (v_w_0 + (-1 : ℝ) * v_w_p1) → 0 ≤ ((-1 : ℝ) * v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_0 + v_w_m1) → 0 ≤ ((-1 : ℝ) * v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_m1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_w_p1 + ((1 : ℝ) / 3)) → 0 ≤ (v_lam) → 0 ≤ (((1 : ℝ) / 2) * v_w_0 + ((-3 : ℝ) / 2) * v_w_p1) := by
    intro v_lam v_w_0 v_w_m1 v_w_p1 h0 h1 h2 h3 h4 h5 h6 h7 h8 h9 h10 h11
    exact farkas (0 : ℝ) ![(1 : ℝ), ((3 : ℝ) / 2)] ![((-1 : ℝ) * v_w_0), (v_w_0 + (-1 : ℝ) * v_w_p1)] (by norm_num) (fun j => by fin_cases j; exacts [(by norm_num), (by norm_num)]) (fun j => by fin_cases j; exacts [h0, h2]) (by simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] <;> ring1)
  have g2 := f2 lam (lam * u0) (lam * um1) (lam * up1) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b0] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b0, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b1] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b1, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b2] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b2, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b3] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b3, hlam]) (by first | linarith [mul_nonneg (pow_nonneg hlam.le 1) b4] | nlinarith [mul_nonneg (pow_nonneg hlam.le 1) b4, hlam]) (by linarith [hc0]) (by linarith [hc1]) (by linarith [hc2]) (by linarith [hc3]) (by linarith [hc4]) (by linarith [hc5]) hlam.le
  have r0 : Real.sqrt (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) := by
    rw [show (u0 ^ (2 : ℕ)) = ((-1 : ℝ) * u0) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r1 : Real.sqrt (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) := by
    rw [show (up1 ^ (2 : ℕ)) = ((-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r4 : Real.sqrt (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) := by
    rw [show (((((-1 : ℝ) * u0)) - (((-1 : ℝ) * up1))) ^ (2 : ℕ)) = (u0 + (-1 : ℝ) * up1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r5 : Real.sqrt (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) := by
    rw [show (um1 ^ (2 : ℕ)) = ((-1 : ℝ) * um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have r9 : Real.sqrt (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) := by
    rw [show (((((-1 : ℝ) * um1)) - (((-1 : ℝ) * u0))) ^ (2 : ℕ)) = ((-1 : ℝ) * u0 + um1) ^ (2 : ℕ) by ring]
    exact Real.sqrt_sq (by first | linarith [b0, b1, b2, b3, b4, hc0, hc1, hc2, hc3, hc4, hc5] | norm_num)
  have heq : (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) := by
    rw [r0, r1, r4, r5, r9]
    first | ring1 | (field_simp; ring1)
  have d0 : 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) := by linarith [g0]
  have d1 : 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) := by linarith [g1]
  have d2 : 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1) := by linarith [g2]
  exact ⟨b0, b1, b2, b3, b4, heq, d0, d1, d2⟩

#print axioms u7_monotonicity_leaf31

theorem u7_monotonicity_whole : ∀ lam um1 u0 up1 : ℝ, 0 < lam → 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) → 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) → 0 ≤ (lam * up1 + ((1 : ℝ) / 3)) → (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-2 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ (u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ (up1) ∧ 0 ≤ (u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * u0 + up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ ((2 : ℝ) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ (u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((3 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ (um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ (u0 + (-1 : ℝ) * um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) ∨ (0 ≤ ((-1 : ℝ) * u0) ∧ 0 ≤ ((-1 : ℝ) * up1) ∧ 0 ≤ (u0 + (-1 : ℝ) * up1) ∧ 0 ≤ ((-1 : ℝ) * um1) ∧ 0 ≤ ((-1 : ℝ) * u0 + um1) ∧ (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))) = (((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0) ∧ 0 ≤ (((-1 : ℝ) / 2) * lam * u0 + ((1 : ℝ) / 2) * lam * um1) ∧ 0 ≤ (lam * u0 + ((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * lam * u0 + ((-3 : ℝ) / 2) * lam * up1)) := by
  intro lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5
  refine SignCover.whole (V := ℝ × ℝ × ℝ × ℝ) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + (-1 : ℝ) * p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 0) (SignCover.SplitTree.leaf 1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 2) (SignCover.SplitTree.leaf 3))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 4) (SignCover.SplitTree.leaf 5)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 6) (SignCover.SplitTree.leaf 7)))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 8) (SignCover.SplitTree.leaf 9)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 10) (SignCover.SplitTree.leaf 11))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 12) (SignCover.SplitTree.leaf 13)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 14) (SignCover.SplitTree.leaf 15))))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 16) (SignCover.SplitTree.leaf 17)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 18) (SignCover.SplitTree.leaf 19))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 20) (SignCover.SplitTree.leaf 21)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 22) (SignCover.SplitTree.leaf 23)))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => ((-1 : ℝ) * p.2.2.1 + p.2.2.2)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 24) (SignCover.SplitTree.leaf 25)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 26) (SignCover.SplitTree.leaf 27))) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.1)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + p.2.1)) (SignCover.SplitTree.leaf 28) (SignCover.SplitTree.leaf 29)) (SignCover.SplitTree.node (fun p : ℝ × ℝ × ℝ × ℝ => (p.2.2.1 + (-1 : ℝ) * p.2.1)) (SignCover.SplitTree.leaf 30) (SignCover.SplitTree.leaf 31))))))
    (fun p : ℝ × ℝ × ℝ × ℝ => (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + (-1 : ℝ) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-2 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + (-1 : ℝ) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-2 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + (-1 : ℝ) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-2 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + (-1 : ℝ) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-2 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ (p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((2 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((2 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ (p.2.2.2) ∧ 0 ≤ (p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((2 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ ((2 : ℝ) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ (p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((3 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((3 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((-1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)) ∨ (0 ≤ ((-1 : ℝ) * p.2.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.2) ∧ 0 ≤ (p.2.2.1 + (-1 : ℝ) * p.2.2.2) ∧ 0 ≤ ((-1 : ℝ) * p.2.1) ∧ 0 ≤ ((-1 : ℝ) * p.2.2.1 + p.2.1) ∧ (p.2.2.1 - (p.1 * (((((p.2.2.1 ^ (2 : ℕ)) + (p.2.2.2 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.2 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.2 - p.2.2.1))) - ((((p.2.1 ^ (2 : ℕ)) + (p.2.2.1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (p.2.1 ^ (2 : ℕ))) + (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (p.2.1 ^ (2 : ℕ))) - (Real.sqrt (p.2.2.1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (p.2.2.1 - p.2.1)))))) = (((-1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 * p.2.2.2 + ((1 : ℝ) / 2) * p.1 * p.2.2.1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * p.1 * p.2.1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * p.1 * p.2.2.2 ^ (2 : ℕ) + p.2.2.1) ∧ 0 ≤ (((-1 : ℝ) / 2) * p.1 * p.2.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.1) ∧ 0 ≤ (p.1 * p.2.2.1 + ((-1 : ℝ) / 2) * p.1 * p.2.1 + ((1 : ℝ) / 2) * p.1 * p.2.2.2 + (1 : ℝ)) ∧ 0 ≤ (((1 : ℝ) / 2) * p.1 * p.2.2.1 + ((-3 : ℝ) / 2) * p.1 * p.2.2.2)))
    (fun p : ℝ × ℝ × ℝ × ℝ => 0 < p.1 ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (p.1 * p.2.1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (p.1 * p.2.2.1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * p.1 * p.2.2.2 + ((1 : ℝ) / 3)) ∧ 0 ≤ (p.1 * p.2.2.2 + ((1 : ℝ) / 3))) ?_ (lam, um1, u0, up1) ⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩
  refine ⟨?_, ?_⟩
  · refine ⟨?_, ?_⟩
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inl (u7_monotonicity_leaf0 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inl (u7_monotonicity_leaf1 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf2 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf3 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf4 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf5 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf6 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf7 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf8 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf9 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf10 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf11 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf12 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf13 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf14 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf15 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))
  · refine ⟨?_, ?_⟩
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf16 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf17 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf18 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf19 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf20 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf21 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf22 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf23 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))))
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf24 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf25 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf26 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf27 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))))))))
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf28 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf29 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))))))))))
        · refine ⟨?_, ?_⟩
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inl (u7_monotonicity_leaf30 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4]))))))))))))))))))))))))))))))))
          · rintro ⟨lam, um1, u0, up1⟩ ⟨⟨⟨⟨⟨⟨hlam, hc0, hc1, hc2, hc3, hc4, hc5⟩, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
            try dsimp only at *
            exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr ((u7_monotonicity_leaf31 lam um1 u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])))))))))))))))))))))))))))))))))

#print axioms u7_monotonicity_whole

theorem u7_monotone_um1 : ∀ lam u0 up1 a b : ℝ, 0 < lam → (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * up1 + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((s ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - s))))))) (Set.Icc a b) := by
  intro lam u0 up1 a b hlam hseg
  refine SignCover.monotoneOn_of_cells (f := fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((s ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - s)))))))
    (Continuous.continuousOn (by fun_prop))
    (SignCover.SplitTree.node (fun s : ℝ => (u0)) (SignCover.SplitTree.node (fun s : ℝ => (up1)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * up1)) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + s)) (SignCover.SplitTree.leaf 0) (SignCover.SplitTree.leaf 1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 2) (SignCover.SplitTree.leaf 3))) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + s)) (SignCover.SplitTree.leaf 4) (SignCover.SplitTree.leaf 5)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 6) (SignCover.SplitTree.leaf 7)))) (SignCover.SplitTree.node (fun s : ℝ => (u0 + up1)) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + s)) (SignCover.SplitTree.leaf 8) (SignCover.SplitTree.leaf 9)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 10) (SignCover.SplitTree.leaf 11))) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + s)) (SignCover.SplitTree.leaf 12) (SignCover.SplitTree.leaf 13)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 14) (SignCover.SplitTree.leaf 15))))) (SignCover.SplitTree.node (fun s : ℝ => (up1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * up1)) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + s)) (SignCover.SplitTree.leaf 16) (SignCover.SplitTree.leaf 17)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 18) (SignCover.SplitTree.leaf 19))) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + s)) (SignCover.SplitTree.leaf 20) (SignCover.SplitTree.leaf 21)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 22) (SignCover.SplitTree.leaf 23)))) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + up1)) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + s)) (SignCover.SplitTree.leaf 24) (SignCover.SplitTree.leaf 25)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 26) (SignCover.SplitTree.leaf 27))) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + s)) (SignCover.SplitTree.leaf 28) (SignCover.SplitTree.leaf 29)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.leaf 30) (SignCover.SplitTree.leaf 31))))))
    ?_ (fun i => List.getD [[(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * up1 + lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * up1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)]] i []) ?_
  · refine ⟨⟨[(u0)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
    · refine ⟨⟨[(up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[(u0 + (-1 : ℝ) * up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[(u0 + up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
    · refine ⟨⟨[(up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[((-1 : ℝ) * u0 + (-1 : ℝ) * up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[((-1 : ℝ) * u0 + up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
  · refine ⟨?_, ?_⟩
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf0 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf1 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf2 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf3 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf4 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf5 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf6 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf7 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf8 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf9 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf10 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf11 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf12 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf13 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf14 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf15 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf16 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf17 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf18 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf19 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf20 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf21 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf22 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf23 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf24 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf25 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf26 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf27 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf28 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf29 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf30 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf31 lam s u0 up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d0 | simp

#print axioms u7_monotone_um1

theorem u7_monotone_u0 : ∀ lam um1 up1 a b : ℝ, 0 < lam → (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * up1 + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (s - (lam * (((((s ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - s))) - ((((um1 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - um1))))))) (Set.Icc a b) := by
  intro lam um1 up1 a b hlam hseg
  refine SignCover.monotoneOn_of_cells (f := fun s : ℝ => (s - (lam * (((((s ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - s))) - ((((um1 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - um1)))))))
    (Continuous.continuousOn (by fun_prop))
    (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (up1)) (SignCover.SplitTree.node (fun s : ℝ => (s + (-1 : ℝ) * up1)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + um1)) (SignCover.SplitTree.leaf 0) (SignCover.SplitTree.leaf 1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 2) (SignCover.SplitTree.leaf 3))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + um1)) (SignCover.SplitTree.leaf 4) (SignCover.SplitTree.leaf 5)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 6) (SignCover.SplitTree.leaf 7)))) (SignCover.SplitTree.node (fun s : ℝ => (s + up1)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + um1)) (SignCover.SplitTree.leaf 8) (SignCover.SplitTree.leaf 9)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 10) (SignCover.SplitTree.leaf 11))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + um1)) (SignCover.SplitTree.leaf 12) (SignCover.SplitTree.leaf 13)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 14) (SignCover.SplitTree.leaf 15))))) (SignCover.SplitTree.node (fun s : ℝ => (up1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + (-1 : ℝ) * up1)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (s + um1)) (SignCover.SplitTree.leaf 16) (SignCover.SplitTree.leaf 17)) (SignCover.SplitTree.node (fun s : ℝ => (s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 18) (SignCover.SplitTree.leaf 19))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (s + um1)) (SignCover.SplitTree.leaf 20) (SignCover.SplitTree.leaf 21)) (SignCover.SplitTree.node (fun s : ℝ => (s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 22) (SignCover.SplitTree.leaf 23)))) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * s + up1)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (s + um1)) (SignCover.SplitTree.leaf 24) (SignCover.SplitTree.leaf 25)) (SignCover.SplitTree.node (fun s : ℝ => (s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 26) (SignCover.SplitTree.leaf 27))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (s + um1)) (SignCover.SplitTree.leaf 28) (SignCover.SplitTree.leaf 29)) (SignCover.SplitTree.node (fun s : ℝ => (s + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 30) (SignCover.SplitTree.leaf 31))))))
    ?_ (fun i => List.getD [[(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), ((-1 : ℝ) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), ((-1 : ℝ) * lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), ((-1 : ℝ) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), ((-1 : ℝ) * lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((-1 : ℝ) / 2) * lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((-1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (lam)], [(((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)], [(((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ))], [(((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + ((-3 : ℝ) / 4) * lam * up1 ^ (2 : ℕ)), (((-1 : ℝ) / 2) * lam * um1 + ((1 : ℝ) / 2) * lam * up1 + (1 : ℝ)), (((1 : ℝ) / 2) * lam)]] i []) ?_
  · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
    · refine ⟨⟨[(up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[((-1 : ℝ) * up1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[(up1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
    · refine ⟨⟨[(up1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[((-1 : ℝ) * up1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[(up1), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * um1), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
  · refine ⟨?_, ?_⟩
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf0 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf1 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf2 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf3 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf4 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf5 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf6 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf7 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf8 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf9 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf10 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf11 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf12 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf13 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf14 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf15 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf16 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf17 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf18 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf19 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf20 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf21 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf22 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf23 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf24 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf25 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf26 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf27 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf28 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf29 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf30 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf31 lam um1 s up1 hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d1 | simp

#print axioms u7_monotone_u0

theorem u7_monotone_up1 : ∀ lam um1 u0 a b : ℝ, 0 < lam → (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1))))))) (Set.Icc a b) := by
  intro lam um1 u0 a b hlam hseg
  refine SignCover.monotoneOn_of_cells (f := fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1)))))))
    (Continuous.continuousOn (by fun_prop))
    (SignCover.SplitTree.node (fun s : ℝ => (u0)) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + um1)) (SignCover.SplitTree.leaf 0) (SignCover.SplitTree.leaf 1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 2) (SignCover.SplitTree.leaf 3))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + um1)) (SignCover.SplitTree.leaf 4) (SignCover.SplitTree.leaf 5)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 6) (SignCover.SplitTree.leaf 7)))) (SignCover.SplitTree.node (fun s : ℝ => (u0 + s)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + um1)) (SignCover.SplitTree.leaf 8) (SignCover.SplitTree.leaf 9)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 10) (SignCover.SplitTree.leaf 11))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + um1)) (SignCover.SplitTree.leaf 12) (SignCover.SplitTree.leaf 13)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 14) (SignCover.SplitTree.leaf 15))))) (SignCover.SplitTree.node (fun s : ℝ => (s)) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + (-1 : ℝ) * s)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + um1)) (SignCover.SplitTree.leaf 16) (SignCover.SplitTree.leaf 17)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 18) (SignCover.SplitTree.leaf 19))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + um1)) (SignCover.SplitTree.leaf 20) (SignCover.SplitTree.leaf 21)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 22) (SignCover.SplitTree.leaf 23)))) (SignCover.SplitTree.node (fun s : ℝ => ((-1 : ℝ) * u0 + s)) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + um1)) (SignCover.SplitTree.leaf 24) (SignCover.SplitTree.leaf 25)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 26) (SignCover.SplitTree.leaf 27))) (SignCover.SplitTree.node (fun s : ℝ => (um1)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + um1)) (SignCover.SplitTree.leaf 28) (SignCover.SplitTree.leaf 29)) (SignCover.SplitTree.node (fun s : ℝ => (u0 + (-1 : ℝ) * um1)) (SignCover.SplitTree.leaf 30) (SignCover.SplitTree.leaf 31))))))
    ?_ (fun i => List.getD [[(((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + (-1 : ℝ) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((-1 : ℝ) / 2) * lam * u0), (((-1 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((3 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((1 : ℝ) / 2) * lam * u0 * um1 + ((-1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)], [(((-1 : ℝ) / 2) * lam * u0 * um1 + ((1 : ℝ) / 2) * lam * u0 ^ (2 : ℕ) + ((1 : ℝ) / 4) * lam * um1 ^ (2 : ℕ) + u0), (((1 : ℝ) / 2) * lam * u0), (((-3 : ℝ) / 4) * lam)]] i []) ?_
  · refine ⟨⟨[(u0)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
    · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[(u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[(u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[((-1 : ℝ) * u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[((-1 : ℝ) * u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
    · refine ⟨⟨[(0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
      · refine ⟨⟨[((-1 : ℝ) * u0), ((-1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
      · refine ⟨⟨[((-1 : ℝ) * u0), ((1 : ℝ))], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
        · refine ⟨⟨[(um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
          · refine ⟨⟨[(u0 + um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
          · refine ⟨⟨[(u0 + (-1 : ℝ) * um1)], fun s => by simp only [SignCover.horner]; ring⟩, ?_, ?_⟩
            · trivial
            · trivial
  · refine ⟨?_, ?_⟩
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf0 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf1 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf2 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf3 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf4 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf5 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf6 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf7 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf8 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf9 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf10 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf11 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf12 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf13 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf14 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf15 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
    · refine ⟨?_, ?_⟩
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf16 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf17 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf18 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf19 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf20 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf21 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf22 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf23 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
      · refine ⟨?_, ?_⟩
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf24 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf25 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf26 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf27 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
        · refine ⟨?_, ?_⟩
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf28 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf29 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
          · refine ⟨?_, ?_⟩
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf30 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp
            · rintro s ⟨⟨⟨⟨⟨hs, ha0⟩, ha1⟩, ha2⟩, ha3⟩, ha4⟩
              try dsimp only at *
              obtain ⟨hc0, hc1, hc2, hc3, hc4, hc5⟩ := hseg s hs
              obtain ⟨-, -, -, -, -, heq, d0, d1, d2⟩ := u7_monotonicity_leaf31 lam um1 u0 s hlam hc0 hc1 hc2 hc3 hc4 hc5 (by linarith [ha0]) (by linarith [ha1]) (by linarith [ha2]) (by linarith [ha3]) (by linarith [ha4])
              refine ⟨?_, ?_⟩
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.horner]
                linear_combination heq
              · simp only [List.getD_cons_succ, List.getD_cons_zero, SignCover.hornerD, SignCover.horner]
                first | linear_combination d2 | simp

#print axioms u7_monotone_up1

theorem u7_monotone : ∀ lam : ℝ, 0 < lam → (∀ u0 up1 a b : ℝ, (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * up1 + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((s ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - s))))))) (Set.Icc a b)) ∧ (∀ um1 up1 a b : ℝ, (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * up1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * up1 + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (s - (lam * (((((s ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (s ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (s ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - s))) - ((((um1 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - um1))))))) (Set.Icc a b)) ∧ (∀ um1 u0 a b : ℝ, (∀ s ∈ Set.Icc a b, 0 ≤ ((-1 : ℝ) * lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * um1 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u0 + ((1 : ℝ) / 3)) ∧ 0 ≤ ((-1 : ℝ) * lam * s + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * s + ((1 : ℝ) / 3))) → MonotoneOn (fun s : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (s ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (s ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (s ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (s - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1))))))) (Set.Icc a b)) := by
  intro lam hlam
  exact ⟨fun u0 up1 a b h => u7_monotone_um1 lam u0 up1 a b hlam h, fun um1 up1 a b h => u7_monotone_u0 lam um1 up1 a b hlam h, fun um1 u0 a b h => u7_monotone_up1 lam um1 u0 a b hlam h⟩

#print axioms u7_monotone

theorem u7_monotone3 : ∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => 0 ≤ ((-1 : ℝ) * lam * u + ((1 : ℝ) / 3)) ∧ 0 ≤ (lam * u + ((1 : ℝ) / 3))) (fun um1 u0 up1 : ℝ => (u0 - (lam * (((((u0 ^ (2 : ℕ)) + (up1 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (u0 ^ (2 : ℕ))) + (Real.sqrt (up1 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (u0 ^ (2 : ℕ))) - (Real.sqrt (up1 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (up1 - u0))) - ((((um1 ^ (2 : ℕ)) + (u0 ^ (2 : ℕ))) / (4 : ℝ)) - (((((Real.sqrt (um1 ^ (2 : ℕ))) + (Real.sqrt (u0 ^ (2 : ℕ)))) + (Real.sqrt (((Real.sqrt (um1 ^ (2 : ℕ))) - (Real.sqrt (u0 ^ (2 : ℕ)))) ^ (2 : ℕ)))) / (4 : ℝ)) * (u0 - um1))))))) := by
  intro lam hlam
  obtain ⟨m1, m2, m3⟩ := u7_monotone lam hlam
  refine SignCover.monotoneOn3_of_axes ?_ ?_ ?_ ?_
  · intro x y z hx hz hxy hyz
    try dsimp only at hx hz ⊢
    have k1 := mul_le_mul_of_nonneg_left hxy hlam.le
    have k2 := mul_le_mul_of_nonneg_left hyz hlam.le
    obtain ⟨hx0, hx1⟩ := hx
    obtain ⟨hz0, hz1⟩ := hz
    exact ⟨by first | linarith | nlinarith [k1, k2, hlam], by first | linarith | nlinarith [k1, k2, hlam]⟩
  · intro v w a b h
    exact m1 v w a b (fun s hs => by
      obtain ⟨⟨c0, c1⟩, ⟨c2, c3⟩, ⟨c4, c5⟩⟩ := h s hs
      exact ⟨c0, c1, c2, c3, c4, c5⟩)
  · intro v w a b h
    exact m2 v w a b (fun s hs => by
      obtain ⟨⟨c0, c1⟩, ⟨c2, c3⟩, ⟨c4, c5⟩⟩ := h s hs
      exact ⟨c0, c1, c2, c3, c4, c5⟩)
  · intro v w a b h
    exact m3 v w a b (fun s hs => by
      obtain ⟨⟨c0, c1⟩, ⟨c2, c3⟩, ⟨c4, c5⟩⟩ := h s hs
      exact ⟨c0, c1, c2, c3, c4, c5⟩)

#print axioms u7_monotone3

