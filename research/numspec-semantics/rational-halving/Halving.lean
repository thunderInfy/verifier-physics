namespace NumSpec.Edge.Halving

/-- A query defers both continuations until an answer is supplied. -/
inductive Plan where
  | done (n : ℕ)
  | ask (b : ℕ) (next : Bool → Plan)

/-- Return the answer and the probes in chronological order. -/
def run (hit : ℕ → Bool) : Plan → ℕ × List ℕ
  | .done n => (n, [])
  | .ask b next =>
    let result := run hit (next (hit b))
    (result.1, b :: result.2)

/-- Every path uses at most the given number of queries. -/
inductive Bounds : ℕ → Plan → Prop where
  | done {k n} : Bounds k (.done n)
  | ask {k b next} (branches : ∀ t, Bounds k (next t)) : Bounds (k + 1) (.ask b next)

theorem Bounds.length_le {k : ℕ} {p : Plan} (depth : Bounds k p) (hit : ℕ → Bool) :
    (run hit p).2.length ≤ k := by
  induction depth with
  | done => exact Nat.zero_le _
  | @ask k b next _ ih => exact Nat.succ_le_succ (ih (hit b))

/-- Each probe strictly decreases the width, so hi - lo units of fuel suffice. -/
def plan (fuel lo hi : ℕ) : Plan :=
  match fuel with
  | 0 => .done hi
  | fuel + 1 =>
    if hi ≤ lo + 1 then .done hi else
      let mid := (lo + hi) / 2
      .ask mid fun t => plan fuel (if t then lo else mid) (if t then mid else hi)

def bisect (hit : ℕ → Bool) (lo hi : ℕ) : ℕ × List ℕ :=
  run hit (plan (hi - lo) lo hi)

theorem plan_bounds {lo hi k fuel : ℕ} (size : hi - lo ≤ 2 ^ k) :
    Bounds k (plan fuel lo hi) := by
  induction k generalizing lo hi fuel with
  | zero =>
    rw [pow_zero] at size
    cases fuel <;> simp [plan, show hi ≤ lo + 1 by omega, Bounds.done]
  | succ k ih =>
    rw [pow_succ] at size
    cases fuel with
    | zero => exact .done
    | succ fuel =>
      rw [plan]
      split
      · exact .done
      · apply Bounds.ask
        intro t
        apply ih
        split <;> omega

theorem plan_trace {hit : ℕ → Bool} {lo hi N fuel : ℕ}
    (lower : lo < N) (upper : N ≤ hi) (enough : hi - lo ≤ fuel)
    (threshold : ∀ B, hit B = true ↔ N ≤ B) :
    ∃ bs, run hit (plan fuel lo hi) = (N, bs) ∧ bs.Nodup ∧
      ∀ B ∈ bs, lo < B ∧ B < hi := by
  induction fuel generalizing lo hi with
  | zero => omega
  | succ fuel ih =>
    rw [plan]
    split
    · exact ⟨[], by simp [run, show hi = N by omega]⟩
    · let mid := (lo + hi) / 2
      let a := if hit mid then lo else mid
      let b := if hit mid then mid else hi
      obtain ⟨bs, result, nodup, inside⟩ := ih (lo := a) (hi := b)
        (by simp only [a, threshold]; split <;> omega)
        (by simp only [b, threshold]; split <;> omega)
        (by unfold a b; split <;> omega)
      have smaller : ∀ B ∈ bs, B ≠ mid ∧ lo < B ∧ B < hi := by
        intro B mem
        have h := inside B mem
        unfold a b at h
        split at h <;> omega
      refine ⟨mid :: bs, ?_, List.nodup_cons.mpr ⟨fun h => (smaller mid h).1 rfl, nodup⟩, ?_⟩
      · exact congrArg (fun r : ℕ × List ℕ => (r.1, mid :: r.2)) result
      · intro B mem
        rcases List.mem_cons.mp mem with rfl | h
        · omega
        · exact (smaller B h).2

theorem bisect_spec {hit : ℕ → Bool} {lo hi N k : ℕ}
    (lower : lo < N) (upper : N ≤ hi) (size : hi - lo ≤ 2 ^ k)
    (threshold : ∀ B, hit B = true ↔ N ≤ B) :
    ∃ bs, bisect hit lo hi = (N, bs) ∧ bs.length ≤ k ∧ ∀ B ∈ bs, lo < B ∧ B < hi := by
  obtain ⟨bs, result, _, inside⟩ := plan_trace lower upper le_rfl threshold
  refine ⟨bs, result, ?_, inside⟩
  simpa only [result] using (plan_bounds (fuel := hi - lo) size).length_le hit

/-- A correct plan of depth k can distinguish at most 2 ^ k thresholds. -/
theorem Bounds.width_le {lo hi k : ℕ} {p : Plan} (depth : Bounds k p)
    (correct : ∀ N, lo < N → N ≤ hi → (run (fun B => decide (N ≤ B)) p).1 = N) :
    hi - lo ≤ 2 ^ k := by
  induction depth generalizing lo hi with
  | @done k n =>
    have pos : 0 < 2 ^ k := Nat.pow_pos (by decide)
    by_cases wide : lo + 1 < hi
    · have first : n = lo + 1 := correct (lo + 1) (by omega) (by omega)
      have last : n = hi := correct hi (by omega) le_rfl
      omega
    · omega
  | @ask k b next _ ih =>
    let cut := min hi (max lo b)
    have left : cut - lo ≤ 2 ^ k := by
      apply ih true
      intro N lower upper
      simpa [run, show N ≤ b by omega] using correct N lower (by omega)
    have right : hi - cut ≤ 2 ^ k := by
      apply ih false
      intro N lower upper
      simpa [run, show ¬ N ≤ b by omega] using correct N (by omega) upper
    rw [pow_succ]
    omega

theorem exists_plan_iff {lo hi k : ℕ} :
    (∃ p, Bounds k p ∧ ∀ N, lo < N → N ≤ hi → (run (fun B => decide (N ≤ B)) p).1 = N) ↔
      hi - lo ≤ 2 ^ k := by
  constructor
  · rintro ⟨p, depth, correct⟩
    exact depth.width_le correct
  · intro size
    refine ⟨plan (hi - lo) lo hi, plan_bounds size, ?_⟩
    intro N lower upper
    obtain ⟨bs, result, _⟩ := bisect_spec (hit := fun B => decide (N ≤ B))
      lower upper size (by simp)
    exact congrArg Prod.fst result

end NumSpec.Edge.Halving
