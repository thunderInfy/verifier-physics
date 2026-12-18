namespace NumSpec.File

open Text (Tree parse translate)

/-- The only hole is the unescaped arithmetic string. The final LF is required. -/
def layout (word : List ℕ) : List ℕ :=
  let before := r#"{
  "name": "Local Rusanov flux for Burgers",
  "pde": {
    "flux": "u^2/2"
  },
  "scheme": {
    "numerical_flux": ""#
  let after := r#""
  },
  "named_claims": [
    "monotone_under_cfl"
  ],
  "claims": {
    "monotone_cfl": "1/2"
  }
}
"#
  before.toList.map Char.toNat ++ word ++ after.toList.map Char.toNat

def safe (n : ℕ) : Bool :=
  decide (32 ≤ n ∧ n ≤ 126 ∧ n ≠ '"'.toNat ∧ n ≠ '\\'.toNat)

/-- Compare naturals before decoding. Also bind the original numbers to
    the derivation, even if decoding were to identify distinct inputs. -/
def check (bytes word : List ℕ) (d : Rays.Certificate) : Bool :=
  decide (bytes = layout word) && word.all safe &&
    match parse (word.map Char.ofNat) with
    | none => false
    | some t => decide (word = t.spell.map Char.toNat) && Sectors.certify t.compile d

noncomputable def update (t : Tree .expr) (lam : ℝ) (u : Triple ℝ) : ℝ :=
  let (a, b, e) := u
  b - lam * (Tree.meaning b e t - Tree.meaning a b t)

theorem update_eq (t : Tree .expr) (lam : ℝ) (u : Triple ℝ) :
    update t lam u = H t.compile lam u := by
  rcases u with ⟨a, b, e⟩
  simp only [update, H, Tree.correct]

def step (t : Tree .expr) (c lam : ℝ) : Prop :=
  ∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
    update t lam u ≤ update t lam v

/-- Interpretation of the sole named claim in this layout. -/
def proposed (t : Tree .expr) : Prop := ∀ lam : ℝ, 0 < lam → step t (1/2) lam

structure Certified (bytes word : List ℕ) (d : Rays.Certificate) (t : Tree .expr) : Prop where
  parsed : parse (word.map Char.ofNat) = some t
  spelled : word = t.spell.map Char.toNat
  unescaped : (t.spell.map Char.toNat).all safe = true
  exactFile : bytes = layout (t.spell.map Char.toNat)
  translated : translate (word.map Char.ofNat) = some t.compile
  sharp : ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (step t c lam ↔ c ≤ (d.radius : ℝ))
  claim : proposed t ↔ (1/2 : ℝ) ≤ d.radius

theorem sound {bytes word : List ℕ} {d : Rays.Certificate} (h : check bytes word d = true) :
    ∃ t : Tree .expr, Certified bytes word d t := by
  unfold check at h
  obtain ⟨hfile, htree⟩ := Bool.and_eq_true_iff.mp h
  obtain ⟨heq, hs⟩ := Bool.and_eq_true_iff.mp hfile
  cases hp : parse (word.map Char.ofNat) with
  | none => simp [hp] at htree
  | some t =>
    simp only [hp, Bool.and_eq_true, decide_eq_true_eq] at htree
    obtain ⟨hw, hc⟩ := htree
    have sharp (c lam : ℝ) (hc' : 0 ≤ c) (hl : 0 < lam) :
        step t c lam ↔ c ≤ (d.radius : ℝ) := by
      simp only [step, update_eq]
      exact Sectors.step_iff hc hc' hl
    refine ⟨t, hp, hw, hw ▸ hs, (of_decide_eq_true heq).trans (congrArg layout hw),
      by simp only [Text.translate, hp, Option.map_some], sharp, ?_⟩
    exact ⟨fun hm => (sharp (1/2) _ (by norm_num) zero_lt_one).mp (hm 1 zero_lt_one),
      fun le lam hl => (sharp (1/2) _ (by norm_num) hl).mpr le⟩

#print axioms sound

end NumSpec.File
