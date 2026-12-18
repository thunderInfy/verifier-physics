namespace NumSpec.Discover

open Rays (Certificate)

inductive Result where
  | unsupported
  | unlimited
  | finite (d : Certificate)

private def fromSelection (s : Pick.Selection) : Certificate :=
  Join.positive s.i s.e
    s.forward.j s.forward.first s.forward.diag
    s.reverse.j s.reverse.first s.reverse.diag s.M

/-- Discover the radius and the complete ray certificate from syntax alone. -/
def solve (f : Flux) : Result :=
  match Classify.classify f with
  | .unsupported => .unsupported
  | .unlimited => .unlimited
  | .negative rev i j first diag => .finite (Join.zero rev i j first diag)
  | .positive => .finite (fromSelection (Pick.select f))

structure FiniteSpec (f : Flux) (d : Certificate) : Prop where
  nonneg : 0 ≤ d.radius
  ternary : Join.TernaryCert d
  certified : Center.certify f d = true
  sharp : Join.Sharp f d.radius

def Spec (f : Flux) : Result → Prop
  | .unsupported => ¬ Classify.Resolved f
  | .unlimited => ∀ c : ℝ, 0 ≤ c → MonotoneUnderCFL f c
  | .finite d => FiniteSpec f d

variable {f : Flux} {d : Certificate}

private theorem selected_certify (h : Pick.Good f) (hp : 0 < (Pick.select f).M) :
    Center.certify f (fromSelection (Pick.select f)) = true := by
  have hf := Pick.select_valid h false
  have hr := Pick.select_valid h true
  obtain ⟨_, _, cf, _, _, sf⟩ := hf.resolved
  obtain ⟨_, _, cr, _, _, sr⟩ := hr.resolved
  exact Join.positive_certify cf hf.endpoint cr hr.endpoint
    (congrArg₂ (· + ·) sf sr) hp (Pick.lower h hp)

theorem spec (f : Flux) : Spec f (solve f) := by
  unfold solve
  cases he : Classify.classify f with
  | unsupported => exact Classify.spec_of_eq he
  | unlimited => exact (Classify.spec_of_eq he).2.2
  | negative rev i j first diag =>
    obtain ⟨hr, _, _, hc, hk⟩ := Classify.spec_of_eq he
    have ok := Join.zero_certify hr hc hk
    exact ⟨le_refl 0, Join.zero_ternary, ok, Center.sharp ok⟩
  | positive =>
    obtain ⟨h, hp⟩ := Classify.spec_of_eq he
    have ok := selected_certify h hp
    exact ⟨(one_div_pos.mpr hp).le, Join.positive_ternary, ok, Center.sharp ok⟩

theorem spec_of_eq {r : Result} (h : solve f = r) : Spec f r :=
  h ▸ spec f

theorem unsupported_iff : solve f = .unsupported ↔ ¬ Classify.Resolved f := by
  refine ⟨fun h => spec_of_eq h, fun hn => ?_⟩
  rw [solve, Classify.unsupported_iff.mpr hn]

theorem unlimited (h : solve f = .unlimited) :
    ∀ c : ℝ, 0 ≤ c → MonotoneUnderCFL f c :=
  spec_of_eq h

theorem finite_of_eq (h : solve f = .finite d) : FiniteSpec f d :=
  spec_of_eq h

theorem resolved_of_finite (h : solve f = .finite d) : Classify.Resolved f := by
  by_contra hn
  rw [unsupported_iff.mpr hn] at h
  contradiction

theorem step_iff (h : solve f = .finite d) {c lam : ℝ} (hc : 0 ≤ c) (hl : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      H f lam u ≤ H f lam v) ↔ c ≤ (d.radius : ℝ) :=
  Center.step_iff (finite_of_eq h).certified hc hl

theorem counterexample (h : solve f = .finite d) (c : ℝ) (hc : (d.radius : ℝ) < c)
    (lam : ℝ) (hl : 0 < lam) :
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧ H f lam v < H f lam u :=
  (finite_of_eq h).sharp.2 c hc lam hl

/-- Any two accepted certificates agree on the radius, even if their rays differ. -/
theorem radius_unique {e : Certificate}
    (hd : Center.certify f d = true) (he : Center.certify f e = true) :
    d.radius = e.radius := by
  have bound {a b : Certificate} (ha : Center.certify f a = true)
      (hb : Center.certify f b = true) : (a.radius : ℝ) ≤ b.radius := by
    have hn := (Center.step_iff ha (le_refl 0) zero_lt_one).mp
      (Sectors.monotone_zero f 1 zero_lt_one)
    exact (Center.step_iff hb hn zero_lt_one).mp
      ((Center.step_iff ha hn zero_lt_one).mpr le_rfl)
  exact Rat.cast_injective (le_antisymm (bound hd he) (bound he hd))

#print axioms spec
#print axioms spec_of_eq
#print axioms unsupported_iff
#print axioms unlimited
#print axioms finite_of_eq
#print axioms resolved_of_finite
#print axioms step_iff
#print axioms counterexample
#print axioms radius_unique

end NumSpec.Discover
