namespace NumSpec.Membership

open Adaptive (Admissible CloseOnUnitBox Policy Run oracle)
open QueryUpper (position Replies Agrees discover flux)

/-- Rational quadratic formulas on all eight closed cones, regardless of syntax. -/
def InClass (f : Flux) : Prop := Fan.ConeQuadratic (fun p q => eval p q f)

/-- The exact input to fourteen-value discovery, available even outside the class. -/
def replies (f : Flux) (k : Fin 14) : ℚ := eval (position k).1 (position k).2 f

theorem replies_agree (f : Flux) : Agrees (fun p q => eval p q f) (replies f) :=
  fun k => (eval_cast (position k).1 (position k).2 f).symm

variable {f g : Flux} {ε : ℝ}

theorem eq_of_replies (hf : Admissible f) (cf : InClass f)
    (hg : Admissible g) (cg : InClass g) (same : replies f = replies g) :
    ∀ p q : ℝ, eval p q f = eval p q g := by
  have hr : Agrees (fun p q => eval p q g) (replies f) := same.symm ▸ replies_agree g
  intro p q
  exact (QueryUpper.reconstruct cf hf.1 (replies_agree f) p q).symm.trans
    (QueryUpper.reconstruct cg hg.1 hr p q)

/-- Keep the first perturbation's peak fixed while forcing sharp radius zero. -/
theorem distinct_sample (hf : Admissible f) (S : List (ℝ × ℝ)) (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g f ε ∧
      (∀ x ∈ S, oracle f x = oracle g x) ∧
      ∃ q : ℝ, eval 1 q f < eval 1 q g := by
  obtain ⟨t, ht, htε⟩ := exists_rat_btwn (half_pos hε)
  obtain ⟨e, he, hb, cut⟩ := Invisible.small_cut S
  let h := Density.perturb f t e
  have outside (x : ℝ × ℝ) (hx : x ∈ S) : oracle h x = oracle f x := by
    apply Density.outside
    rcases le_or_gt x.2 0 with hq | hq
    · exact Or.inl hq
    right
    rcases le_or_gt x.1 0 with hp | hp
    · exact (mul_nonpos_of_nonneg_of_nonpos he.le hp).trans hq.le
    · exact cut x hx hp hq
  let peak : ℝ × ℝ := (1, (e : ℝ)/2)
  obtain ⟨g, hg, sharp, close, eq⟩ :=
    Density.close_sample (Density.admissible hf t hb) (peak :: S) (half_pos hε)
  refine ⟨g, hg, sharp, ?_, ?_, (e : ℝ)/2, ?_⟩
  · intro p q hp hq
    calc
      _ ≤ |eval p q g - eval p q h| + |eval p q h - eval p q f| := abs_sub_le _ _ _
      _ < ε/2 + ε/2 := add_lt_add (close p q hp hq)
        ((Density.strip_bound f ht he hp q).trans_lt htε)
      _ = ε := add_halves ε
  · intro x hx
    exact ((eq x (List.mem_cons_of_mem _ hx)).trans (outside x hx)).symm
  · have atPeak : eval (1 : ℝ) (e/2) g = eval (1 : ℝ) (e/2) h :=
      eq peak List.mem_cons_self
    rw [atPeak, show eval (1 : ℝ) (e/2) h = _ from Density.peak f t he]
    exact lt_add_of_pos_right _ ht

/-- Match both the supplied observations and the actual discovery vector. -/
theorem close_sample (hf : Admissible f) (cf : InClass f) (S : List (ℝ × ℝ)) (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ ¬ InClass g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g f ε ∧
      (∀ x ∈ S, oracle f x = oracle g x) ∧ replies f = replies g := by
  let point : Fin 14 → ℝ × ℝ := fun k => ((position k).1, (position k).2)
  obtain ⟨g, hg, sharp, close, agree, q, diff⟩ :=
    distinct_sample hf (S ++ (List.finRange 14).map point) hε
  have same : replies f = replies g := by
    funext k
    apply Rat.cast_injective (α := ℝ)
    rw [replies_agree f k, replies_agree g k]
    exact agree (point k) (List.mem_append_right _ (List.mem_map.mpr ⟨k, by simp, rfl⟩))
  exact ⟨g, hg, fun cg => diff.ne (eq_of_replies hf cf hg cg same 1 q), sharp, close,
    fun x hx => agree x (List.mem_append_left _ hx), same⟩

/-- The entire accepted certificate is shared. The checker runs on the compiled table. -/
theorem same_discovery (same : replies f = replies g) :
    ∃ d, discover (replies f) = .accepted d ∧ discover (replies g) = .accepted d ∧
      Center.certify (flux (replies g)) d = true := by
  obtain ⟨d, hd⟩ := QueryUpper.accepts (replies g)
  exact ⟨d, by rw [same, hd], hd, (QueryUpper.certificate hd).2.2.2⟩

/-- Direct symbolic discovery on a nonmember cannot reproduce this acceptance. -/
theorem unsupported (cg : ¬ InClass g) : Discover.burgers g = .unsupported :=
  Discover.burgers_unsupported_iff.mpr fun hr => cg (Fan.resolved_coneQuadratic hr)

/-- For a member, reconstruction transfers the certified threshold to the original flux. -/
theorem radius_zero_iff (hf : Admissible f) (cf : InClass f) {d : Rays.Certificate}
    (hd : discover (replies f) = .accepted d) : d.radius = 0 ↔ Join.Sharp f 0 := by
  obtain ⟨hn, _, _, check⟩ := QueryUpper.certificate hd
  have eq := QueryUpper.reconstruct cf hf.1 (replies_agree f)
  have sharp : Join.Sharp f d.radius := by
    simpa only [Join.Sharp, MonotoneUnderCFL, H, eq] using Center.sharp check
  constructor
  · intro hz
    rwa [← hz]
  · intro hz
    have h : 0 ≤ (d.radius : ℝ) := by exact_mod_cast hn
    have le := (hz.1 _ h).mp ((sharp.1 _ h).mpr le_rfl)
    exact le_antisymm (by exact_mod_cast le) hn

/-- Agreement along the observed run suffices even when every decision uses the history. -/
theorem matching_run {Z : Type*} {π : Policy (ℝ × ℝ) ℝ Z} {xs : List (ℝ × ℝ)} {z : Z}
    (hf : Admissible f) (cf : InClass f) (run : Run π (oracle f) xs z) (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ ¬ InClass g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g f ε ∧
      (∀ x ∈ xs, oracle f x = oracle g x) ∧ replies f = replies g ∧ Run π (oracle g) xs z := by
  obtain ⟨g, hg, cg, sharp, close, agree, same⟩ := close_sample hf cf xs hε
  exact ⟨g, hg, cg, sharp, close, agree, same, run.replay agree⟩

/-- A positive answer asserts semantic membership on every admissible input. -/
def SoundYes (π : Policy (ℝ × ℝ) ℝ Bool) : Prop :=
  ∀ f : Flux, Admissible f → ∀ xs, Run π (oracle f) xs true → InClass f

theorem no_sound_yes {π : Policy (ℝ × ℝ) ℝ Bool} (sound : SoundYes π)
    (hf : Admissible f) (xs : List (ℝ × ℝ)) : ¬ Run π (oracle f) xs true := by
  intro run
  obtain ⟨g, hg, cg, _, _, _, _, other⟩ := matching_run hf (sound f hf xs run) run zero_lt_one
  exact cg (sound g hg xs other)

/-- The central flux and a nonmember both have the reported radius zero. -/
theorem central_example (S : List (ℝ × ℝ)) (hε : 0 < ε) :
    let a := Identify.central
    Admissible a ∧ InClass a ∧ Join.Sharp a 0 ∧
    ∃ g : Flux, Admissible g ∧ ¬ InClass g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g a ε ∧
      (∀ x ∈ S, oracle a x = oracle g x) ∧ replies a = replies g ∧
      ∃ d, discover (replies a) = .accepted d ∧ discover (replies g) = .accepted d ∧
        Center.certify (flux (replies g)) d = true ∧ d.radius = 0 := by
  obtain ⟨hp, value⟩ := Identify.central_witness
  have hf : Admissible Identify.central :=
    ⟨hp.2, fun _ p q hs => QueryLower.homogeneous hp.1.resolved hs p q⟩
  have cf : InClass Identify.central := Fan.resolved_coneQuadratic hp.1.resolved
  have zero := Identify.one_answer_forces_zero hp value
  obtain ⟨g, hg, cg, sharp, close, agree, same⟩ := close_sample hf cf S hε
  obtain ⟨d, ha, hd, check⟩ := same_discovery same
  exact ⟨hf, cf, zero, g, hg, cg, sharp, close, agree, same, d, ha, hd, check,
    (radius_zero_iff hf cf ha).mpr zero⟩

#print axioms replies_agree
#print axioms eq_of_replies
#print axioms distinct_sample
#print axioms close_sample
#print axioms same_discovery
#print axioms unsupported
#print axioms radius_zero_iff
#print axioms matching_run
#print axioms no_sound_yes
#print axioms central_example

end NumSpec.Membership
