namespace NumSpec.Optimal

open Adaptive (Policy Run RunFrom)
open QueryUpper (Replies position discover)

def oracle (f : Flux) (x : ℚ × ℚ) : ℚ := eval x.1 x.2 f

def Promised (f : Flux) : Prop :=
  Language.Quadratic f ∧ ∀ x : ℝ, eval x x f = x ^ 2 / 2

def Positive (f : Flux) : Prop :=
  ∃ c : ℝ, 0 < c ∧ MonotoneUnderCFL f c

/-- A true run needs fourteen queries even if the policy can diverge on other inputs. -/
theorem true_run_lower {π : Policy (ℚ × ℚ) ℚ Bool}
    (sound : ∀ g, Promised g → ∀ ys, Run π (oracle g) ys true → Positive g)
    {f : Flux} (hf : Promised f) {xs} (run : Run π (oracle f) xs true) :
    14 ≤ xs.length := by
  apply QueryLower.positive_transcript xs.get hf.1 hf.2
  intro g hg hc agree
  apply sound g ⟨hg, hc⟩ xs
  apply run.replay
  intro x hx
  obtain ⟨i, rfl⟩ := List.mem_iff_get.mp hx
  exact (agree i).symm

def queries := List.ofFn position

theorem queries_length : queries.length = 14 := List.length_ofFn

variable {Z : Type*}

/-- Histories are newest first. Reverse once to read answers in query order. -/
def policy (K : Replies → Z) : Policy (ℚ × ℚ) ℚ Z := fun h =>
  if ht : h.length < 14 then
    .inl (position ⟨h.length, ht⟩)
  else
    let answers := h.reverse.map Prod.snd
    .inr (K fun i => answers.getD i.val 0)

/-- Every oracle supplies exactly the replies passed to K, including for K = discover. -/
theorem policy_run (K : Replies → Z) (a : ℚ × ℚ → ℚ) :
    Run (policy K) a queries (K (a ∘ position)) := by
  let record := fun x => (x, a x)
  suffices ∀ xs pre, pre ++ xs = queries →
      RunFrom (policy K) a (pre.map record).reverse xs (K (a ∘ position)) from
    this queries [] rfl
  intro xs
  induction xs with
  | nil =>
    intro pre split
    rw [List.append_nil] at split
    subst pre
    apply RunFrom.done
    simp only [policy, List.length_reverse, List.length_map, queries_length, lt_self_iff_false,
      ↓reduceDIte, List.reverse_reverse]
    congr 2
    funext i
    simp only [queries, List.getD_eq_getElem?_getD, List.getElem?_map, List.getElem?_ofFn,
      i.isLt, ↓reduceDIte]
    rfl
  | cons x xs ih =>
    intro pre split
    have len := congrArg List.length split
    rw [List.length_append, List.length_cons, queries_length] at len
    have lt : pre.length < 14 := by omega
    apply RunFrom.ask
    · have atIndex := congrArg (fun l => l[pre.length]?) split
      simp only [List.getElem?_append_right (le_refl pre.length), Nat.sub_self,
        List.getElem?_cons_zero, queries, List.getElem?_ofFn, lt, ↓reduceDIte] at atIndex
      simp only [policy, List.length_reverse, List.length_map, lt, ↓reduceDIte,
        Option.some.inj atIndex]
    · simpa [record] using ih (pre ++ [x]) (by simpa using split)

/-- The promise covers exactly the consistent real functions with rational
    homogeneous quadratic pieces on the eight closed cones. -/
theorem promised_iff (G : ℝ → ℝ → ℝ) :
    (∃ f, Promised f ∧ ∀ p q : ℝ, eval p q f = G p q) ↔
      Fan.ConeQuadratic G ∧ ∀ x : ℝ, G x x = x ^ 2 / 2 := by
  constructor
  · rintro ⟨f, hf, he⟩
    have eq : (fun p q : ℝ => eval p q f) = G := funext fun p => funext (he p)
    rw [← eq]
    exact ⟨Fan.resolved_coneQuadratic hf.1.resolved, hf.2⟩
  · rintro ⟨hG, hc⟩
    obtain ⟨t, ht⟩ := Fan.represent G hG
    exact ⟨Fan.compile t, ⟨Fan.compile_mem t, fun x => (ht x x).trans (hc x)⟩, ht⟩

/-- Acceptance alone includes radius zero. -/
def positiveRadius : Discover.BurgersResult → Bool
  | .accepted d => decide (0 < d.radius)
  | _ => false

def answer (r : Replies) : Bool := positiveRadius (discover r)

private theorem answer_of_accepted {r : Replies} {d : Rays.Certificate}
    (hd : discover r = .accepted d) : answer r = true ↔ 0 < d.radius :=
  (iff_of_eq (congrArg (fun result => positiveRadius result = true) hd)).trans
    (decide_eq_true_iff (p := 0 < d.radius))

theorem answer_iff {f : Flux} (hf : Promised f) :
    answer (oracle f ∘ position) = true ↔ Positive f := by
  let G := fun p q : ℝ => eval p q f
  have hG : Fan.ConeQuadratic G := Fan.resolved_coneQuadratic hf.1.resolved
  have hr : QueryUpper.Agrees G (oracle f ∘ position) :=
    fun k => (eval_cast (position k).1 (position k).2 f).symm
  obtain ⟨d, hd⟩ := QueryUpper.accepts (oracle f ∘ position)
  have step {c lam : ℝ} (hc : 0 ≤ c) (hl : 0 < lam) :
      (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
        H f lam u ≤ H f lam v) ↔ c ≤ (d.radius : ℝ) :=
    QueryUpper.step_iff hG hf.2 hr hd hc hl
  refine (answer_of_accepted hd).trans ?_
  constructor
  · intro h
    have pos : 0 < (d.radius : ℝ) := by exact_mod_cast h
    exact ⟨_, pos, fun _ hl => (step pos.le hl).mpr le_rfl⟩
  · rintro ⟨c, hc, hm⟩
    have pos := hc.trans_le ((step hc.le zero_lt_one).mp (hm 1 zero_lt_one))
    exact_mod_cast pos

theorem local_positive : Positive Paper.localFlux := by
  have pos : 0 < ((1/3 : ℚ) : ℝ) := by norm_num
  exact ⟨_, pos, (Join.Examples.local_third.1 _ pos.le).mpr le_rfl⟩

/-- A single deterministic policy decides positivity within budget N on the
    entire promise class exactly when N is at least fourteen. -/
theorem optimal (N : ℕ) :
    (∃ π : Policy (ℚ × ℚ) ℚ Bool, ∀ f, Promised f → ∃ xs b,
      Run π (oracle f) xs b ∧ xs.length ≤ N ∧ (b = true ↔ Positive f)) ↔ 14 ≤ N := by
  constructor
  · rintro ⟨π, correct⟩
    have sound : ∀ g, Promised g → ∀ ys, Run π (oracle g) ys true → Positive g := by
      intro g hg ys run
      obtain ⟨_, _, other, _, spec⟩ := correct g hg
      exact spec.mp (other.unique run).2
    have hf : Promised Paper.localFlux :=
      ⟨Language.localFlux_mem, Language.localFlux_consistent⟩
    obtain ⟨xs, b, run, budget, spec⟩ := correct _ hf
    rw [spec.mpr local_positive] at run
    exact (true_run_lower sound hf run).trans budget
  · intro budget
    exact ⟨policy answer, fun f hf =>
      ⟨queries, _, policy_run answer (oracle f), queries_length.le.trans budget, answer_iff hf⟩⟩

#print axioms true_run_lower
#print axioms queries_length
#print axioms policy_run
#print axioms promised_iff
#print axioms answer_iff
#print axioms local_positive
#print axioms optimal

end NumSpec.Optimal
