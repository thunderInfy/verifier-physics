/-! Independent shock and expansion weights. See replay.py for the module header. -/

namespace NumSpec.Rigidity.Split

open Blend (F G L)
open Language (Atom Quadratic)

noncomputable section

def K (a b p q : ℝ) := if 0 ≤ p then F a p q else F b p q

def cost (a b : ℝ) := 3 - (a + b) / 2

def Step (a b lam c : ℝ) : Prop :=
  ∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
    update (K a b) lam u ≤ update (K a b) lam v

variable {a b p q x y lam c : ℝ}

theorem agreement (a b : ℝ) (h : 0 ≤ p * q ∨ |p| = |q|) : K a b p q = L p q := by
  unfold K
  split <;> exact Blend.agreement _ h

theorem consistent (a b : ℝ) : Consistent (K a b) := by
  intro p
  rw [agreement a b (.inr rfl), ← Blend.agreement a (p := p) (.inr rfl)]
  exact Blend.consistent a p

theorem diagonal (a : ℝ) : K a a = F a := by
  funext p q
  simp [K]

theorem optimizer : K 1 1 = G := by
  rw [diagonal]
  funext p q
  simp [F]

private def correction (r s : Flux) : Flux :=
  let u := Flux.max r (.sub .L .L)
  let v := Flux.max s (.sub .L .L)
  let M := Flux.max u v
  let m := Flux.sub (.add u v) M
  .scale (1/2) (.mul m (.sub M m))

/-- Retain the optimizer on shocks only. -/
def shock : Flux :=
  .sub (Inverse.candidate (3/4) (3/4) (-1/2)) (correction (.scale (-1) .L) .R)

/-- Retain the optimizer on expansions only. -/
def expansion : Flux :=
  .add (Inverse.candidate (3/4) (3/4) (-1/2)) (correction .L (.scale (-1) .R))

private theorem correction_quadratic {r s : Flux} (hr : Atom r) (hs : Atom s) :
    Quadratic (correction r s) := by
  have hu := Atom.max hr .zero
  have hv := Atom.max hs .zero
  have hM := Language.Linear.atom (.max hu hv)
  have hm := Language.Linear.sub (.add (.atom hu) (.atom hv)) hM
  exact .scale _ (.mul hm (.sub hM hm))

theorem grammar : Quadratic shock ∧ Quadratic expansion :=
  ⟨.sub (Inverse.compile_quadratic _ _ _ _) (correction_quadratic (.neg .L) .R),
   .add (Inverse.compile_quadratic _ _ _ _) (correction_quadratic .L (.neg .R))⟩

private def reported : Discover.BurgersResult → Option ℚ
  | .accepted d => some d.radius
  | _ => none

def Certified (f : Flux) : Prop :=
  ∃ d, Discover.burgers f = .accepted d ∧ d.radius = 2/5 ∧ Center.certify f d = true

private theorem checked {f : Flux} (h : reported (Discover.burgers f) = some (2/5)) :
    Certified f := by
  cases he : Discover.burgers f with
  | accepted d =>
    rw [he] at h
    exact ⟨d, he, Option.some.inj h, (Discover.burgers_spec he).2.2.certified⟩
  | _ => simp [he, reported] at h

theorem shock_certified : Certified shock := checked (by decide +kernel)

theorem expansion_certified : Certified expansion := checked (by decide +kernel)

private def delta (r s : ℝ) :=
  let u := max r 0
  let v := max s 0
  min u v * (max u v - min u v) / 2

private theorem delta_zero (hp : p ≤ 0) (q : ℝ) : delta p q = 0 := by
  simp [delta, max_eq_right hp]

private theorem delta_comm (p q : ℝ) : delta p q = delta q p := by
  simp only [delta, min_comm (max p 0), max_comm (max p 0)]

private theorem difference (p q : ℝ) : G p q - L p q = delta (-p) q - delta p (-q) := by
  rcases le_total 0 p with hp | hp <;> rcases le_total 0 q with hq | hq
  · rw [Blend.same_sign (mul_nonneg hp hq), delta_zero (neg_nonpos.mpr hp),
      delta_comm p, delta_zero (neg_nonpos.mpr hq), sub_self, sub_self]
  · rw [delta_zero (neg_nonpos.mpr hp)]
    simpa [delta, neg_div, max_eq_left hp, max_eq_left (neg_nonneg.mpr hq)] using
      (Blend.mixed hp (neg_nonneg.mpr hq)).1
  · rw [delta_zero hp]
    simpa [delta, max_eq_left (neg_nonneg.mpr hp), max_eq_left hq] using
      (Blend.mixed (neg_nonneg.mpr hp) hq).2
  · rw [Blend.same_sign (mul_nonneg_of_nonpos_of_nonpos hp hq), delta_zero hp,
      delta_comm (-p), delta_zero hq, sub_self, sub_self]

private theorem formula (a b p q : ℝ) :
    K a b p q = G p q + (1 - a) * delta p (-q) - (1 - b) * delta (-p) q := by
  have h := difference p q
  unfold K F
  split
  next hp =>
    rw [delta_zero (neg_nonpos.mpr hp)] at h ⊢
    rw [show L p q = G p q + delta p (-q) by linarith only [h]]
    ring
  next hp =>
    rw [delta_zero (le_of_not_ge hp)] at h ⊢
    rw [show L p q = G p q - delta (-p) q by linarith only [h]]
    ring

private theorem eval_correction (r s : Flux) (p q : ℝ) :
    eval p q (correction r s) = delta (eval p q r) (eval p q s) := by
  have eq (u v : ℝ) : u + v - max u v = min u v := by
    rcases le_total u v with h | h
    · rw [min_eq_left h, max_eq_right h, add_sub_cancel_right]
    · rw [min_eq_right h, max_eq_left h, add_sub_cancel_left]
  simp [correction, eval, delta, eq]
  ring

theorem eval_shock (p q : ℝ) : eval p q shock = K 1 0 p q := by
  rw [shock, eval, eval_correction, formula]
  simp [eval, G]

theorem eval_expansion (p q : ℝ) : eval p q expansion = K 0 1 p q := by
  rw [expansion, eval, eval_correction, formula]
  simp [eval, G]

/-- Equal neighbors see only the mean of the two weights. -/
theorem symmetric_update (a b lam r s : ℝ) :
    update (K a b) lam (r, s, r) = update (F ((a + b) / 2)) lam (r, s, r) := by
  rw [← diagonal]
  simp only [update, formula, delta_comm (-s) r, delta_comm (-r) s]
  ring

theorem center_change (a b lam : ℝ) (hx : 0 ≤ x) (hxy : x ≤ y) :
    update (K a b) lam (-x, y, -x) - update (K a b) lam (-x, x, -x) =
      (y - x) * (1 - lam * (y + (cost a b - 1) * x)) := by
  rw [symmetric_update, symmetric_update, Blend.center_change _ _ hx hxy, cost]
  ring

theorem paper_values (a b : ℝ) :
    update (K a b) 1 Blend.u = 2/25 ∧ update (K a b) 1 Blend.v = 1/20 + (a+b)/50 := by
  have h := Blend.paper_values ((a + b) / 2)
  rw [Blend.paper_inputs.2.2.1, Blend.paper_inputs.2.2.2] at h ⊢
  rw [symmetric_update, symmetric_update, h.2]
  exact ⟨h.1, by ring⟩

theorem paper_control :
    ordered Blend.u Blend.v ∧ inBox 1 (1/2) Blend.u ∧ inBox 1 (1/2) Blend.v ∧
    (update (K 1 0) 1 Blend.u = 2/25 ∧ update (K 1 0) 1 Blend.v = 7/100) ∧
    (update (K 0 1) 1 Blend.u = 2/25 ∧ update (K 0 1) 1 Blend.v = 7/100) ∧
    (update G 1 Blend.u = 2/25 ∧ update G 1 Blend.v = 9/100) := by
  obtain ⟨ho, hu, hv⟩ := Blend.paper_box
  exact ⟨ho, hu, hv, ⟨(paper_values 1 0).1, (paper_values 1 0).2.trans (by norm_num)⟩,
    ⟨(paper_values 0 1).1, (paper_values 0 1).2.trans (by norm_num)⟩, Blend.optimizer_values⟩

private theorem vertex {f : Flux} (cert : Certified f)
    (he : ∀ p q : ℝ, eval p q f = K a b p q) : UnderCFL (K a b) (2/5) := by
  obtain ⟨d, _, hr, hd⟩ := cert
  rw [← show (fun p q : ℝ => eval p q f) = K a b from funext fun p => funext (he p)]
  apply (underCFL_eval_iff f _).mpr
  apply ((Center.sharp hd).1 _ (by norm_num)).mpr
  rw [hr]
  norm_num

private theorem shared (a : ℝ) (ha : 0 ≤ a) (ha' : a ≤ 1) :
    UnderCFL (K a a) (1 / cost a a) := by
  rw [diagonal, show cost a a = 3 - a by unfold cost; ring,
    Blend.underCFL_iff a (one_div_pos.mpr (by linarith : 0 < 3 - a)).le,
    Blend.radius, if_pos ⟨ha, ha'⟩]

-- At common s = λk, scaling each update by its own cost makes it affine.
private def scaled (a b s : ℝ) (u : Triple ℝ) :=
  cost a b * u.2.1 - s * (K a b u.2.1 u.2.2 - K a b u.1 u.2.1)

private theorem scaled_eq (a b lam : ℝ) (u : Triple ℝ) :
    scaled a b (lam * cost a b) u = cost a b * update (K a b) lam u := by
  rcases u with ⟨l, m, r⟩
  simp only [scaled, update]
  ring

private theorem four (a b s : ℝ) (u : Triple ℝ) :
    scaled a b s u =
      (1-a)*(1-b) * scaled 0 0 s u + a*(1-b) * scaled 1 0 s u +
      (1-a)*b * scaled 0 1 s u + a*b * scaled 1 1 s u := by
  simp only [scaled, cost, formula]
  ring

private theorem interpolate (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1)
    (hl : 0 < lam) (hc : c ≤ 1 / cost a b) : Step a b lam c := by
  have hk : 0 < cost a b := by unfold cost; linarith
  intro u v hu hv huv
  have cmp (i j : ℝ) (ht : 0 < cost i j) (h : UnderCFL (K i j) (1 / cost i j)) :
      scaled i j (lam * cost a b) u ≤ scaled i j (lam * cost a b) v := by
    let t := cost i j
    have fit {w : Triple ℝ} (hw : inBox lam c w) :
        inBox (lam * cost a b / t) (1 / t) w := by
      have point {z : ℝ} (hz : lam * |z| ≤ c) : lam * cost a b / t * |z| ≤ 1 / t := by
        rw [div_mul_eq_mul_div, mul_right_comm lam]
        exact div_le_div_of_nonneg_right ((le_div_iff₀ hk).mp (hz.trans hc)) ht.le
      exact ⟨point hw.1, point hw.2.1, point hw.2.2⟩
    have step := h _ (div_pos (mul_pos hl hk) ht) u v (fit hu) (fit hv) huv
    have eq := mul_le_mul_of_nonneg_left step ht.le
    rwa [← scaled_eq, ← scaled_eq, div_mul_cancel₀ _ ht.ne'] at eq
  have h10 : UnderCFL (K 1 0) (1 / cost 1 0) := by
    rw [show 1 / cost 1 0 = 2/5 by norm_num [cost]]
    exact vertex shock_certified eval_shock
  have h01 : UnderCFL (K 0 1) (1 / cost 0 1) := by
    rw [show 1 / cost 0 1 = 2/5 by norm_num [cost]]
    exact vertex expansion_certified eval_expansion
  have ha₀ := sub_nonneg.mpr ha'
  have hb₀ := sub_nonneg.mpr hb'
  apply le_of_mul_le_mul_left _ hk
  rw [← scaled_eq, ← scaled_eq, four a b _ u, four a b _ v]
  exact add_le_add (add_le_add (add_le_add
    (mul_le_mul_of_nonneg_left (cmp 0 0 (by norm_num [cost]) (shared 0 le_rfl zero_le_one))
      (mul_nonneg ha₀ hb₀))
    (mul_le_mul_of_nonneg_left (cmp 1 0 (by norm_num [cost]) h10) (mul_nonneg ha hb₀)))
    (mul_le_mul_of_nonneg_left (cmp 0 1 (by norm_num [cost]) h01) (mul_nonneg ha₀ hb)))
    (mul_le_mul_of_nonneg_left (cmp 1 1 (by norm_num [cost]) (shared 1 zero_le_one le_rfl))
      (mul_nonneg ha hb))

private theorem center_bound (hk : 0 < cost a b) (hl : 0 < lam) (mono : Step a b lam c) :
    c ≤ 1 / cost a b := by
  by_contra! hc
  let y := c / lam
  let t := 1 / cost a b / lam
  let x := (t + y) / 2
  have ht : 0 < t := div_pos (one_div_pos.mpr hk) hl
  have hty : t < y := div_lt_div_of_pos_right hc hl
  have htx : t < x := by unfold x; linarith
  have hxy : x < y := by unfold x; linarith
  have hx := (ht.trans htx).le
  have top : lam * y = c := mul_div_cancel₀ c hl.ne'
  have bx : lam * |x| ≤ c := by
    rw [abs_of_nonneg hx]
    exact (mul_le_mul_of_nonneg_left hxy.le hl.le).trans_eq top
  have bn : lam * |-x| ≤ c := by rwa [abs_neg]
  have hy : lam * |y| ≤ c := by rw [abs_of_nonneg (hx.trans hxy.le), top]
  have cmp := mono (-x, x, -x) (-x, y, -x) ⟨bn, bx, bn⟩ ⟨bn, hy, bn⟩
    ⟨le_rfl, hxy.le, le_rfl⟩
  have high := (div_lt_iff₀ hk).mp ((div_lt_iff₀' hl).mp htx)
  have neg : 1 - lam * (y + (cost a b - 1) * x) < 0 := by
    linarith only [high, mul_lt_mul_of_pos_left hxy hl]
  have drop := mul_neg_of_pos_of_neg (sub_pos.mpr hxy) neg
  rw [← center_change a b lam hx hxy.le] at drop
  exact cmp.not_gt (sub_neg.mp drop)

theorem step_iff (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1)
    (hl : 0 < lam) : Step a b lam c ↔ c ≤ 1 / cost a b :=
  ⟨center_bound (by unfold cost; linarith) hl, interpolate ha ha' hb hb' hl⟩

theorem underCFL_iff (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1) :
    UnderCFL (K a b) c ↔ c ≤ 1 / cost a b :=
  ⟨fun h => (step_iff ha ha' hb hb' zero_lt_one).mp (h 1 zero_lt_one),
   fun h _ hl => (step_iff ha ha' hb hb' hl).mpr h⟩

theorem probes (a b : ℝ) :
    K a b 1 (-1/2) = 17/16 - a/8 ∧ K a b (-1) (1/2) = -7/16 + b/8 := by
  have h (p q : ℝ) : G p q = L p q + (delta (-p) q - delta p (-q)) := by
    linarith only [difference p q]
  norm_num [formula, h, delta, L, Paper.localFlux, Paper.rusanov, eval, max_def, min_def]
  constructor <;> ring

theorem identify {a' b' : ℝ} (hs : K a b 1 (-1/2) = K a' b' 1 (-1/2))
    (he : K a b (-1) (1/2) = K a' b' (-1) (1/2)) :
    a = a' ∧ b = b' := by
  rw [(probes a b).1, (probes a' b').1] at hs
  rw [(probes a b).2, (probes a' b').2] at he
  constructor <;> linarith

theorem two_probes (ha : 0 ≤ a) (ha' : a ≤ 1) (hb : 0 ≤ b) (hb' : b ≤ 1) :
    UnderCFL (K a b) c ↔ c ≤ 1 / (4 * (K a b 1 (-1/2) - K a b (-1) (1/2)) - 3) := by
  rw [underCFL_iff ha ha' hb hb', (probes a b).1, (probes a b).2,
    show 4 * (17/16 - a/8 - (-7/16 + b/8)) - 3 = cost a b by unfold cost; ring]

/-- With a common weight, the first query alone determines the weight. -/
theorem shared_probe (h : F a 1 (-1/2) = F b 1 (-1/2)) : a = b := by
  rw [← diagonal a, ← diagonal b, (probes a a).1, (probes b b).1] at h
  linarith

/-- One arbitrary answer, even together with all the free observations, leaves a
    certified vertex with a different decision at half for every positive step. -/
theorem one_query (p q : ℝ) :
    UnderCFL G (1/2) ∧ ∃ a b : ℝ,
      ((a = 1 ∧ b = 0) ∨ (a = 0 ∧ b = 1)) ∧
      K a b p q = G p q ∧
      (∀ r s, 0 ≤ r * s ∨ |r| = |s| → K a b r s = G r s) ∧
      (∃ f, Quadratic f ∧ Certified f ∧ ∀ r s : ℝ, eval r s f = K a b r s) ∧
      ∀ lam : ℝ, 0 < lam → ¬ Step a b lam (1/2) := by
  constructor
  · rw [← optimizer, underCFL_iff zero_le_one le_rfl zero_le_one le_rfl]
    norm_num [cost]
  have free (a b r s : ℝ) (h : 0 ≤ r * s ∨ |r| = |s|) : K a b r s = G r s := by
    rw [← optimizer, agreement a b h, agreement 1 1 h]
  by_cases hp : 0 ≤ p
  · refine ⟨1, 0, .inl ⟨rfl, rfl⟩, ?_, free 1 0,
      ⟨shock, grammar.1, shock_certified, eval_shock⟩, ?_⟩
    · simp [K, hp, F]
    · intro lam hl
      rw [step_iff zero_le_one le_rfl le_rfl zero_le_one hl]
      norm_num [cost]
  · refine ⟨0, 1, .inr ⟨rfl, rfl⟩, ?_, free 0 1,
      ⟨expansion, grammar.2, expansion_certified, eval_expansion⟩, ?_⟩
    · simp [K, hp, F]
    · intro lam hl
      rw [step_iff le_rfl zero_le_one zero_le_one le_rfl hl]
      norm_num [cost]

end

end NumSpec.Rigidity.Split
