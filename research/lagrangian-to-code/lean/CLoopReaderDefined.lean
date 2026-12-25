/-!
# The reader for loops returns no program that reads a variable without a value

Nothing here is trusted; the kernel checks it. In C, a local cell without a value is indeterminate. `CLoopReader.parse` keeps,
for each array, how many cells from the first on have a value, and goes through the loop over rounds once.
`readLoops_defined` says, on the program itself, that this is enough. It holds for every text, not only for those of the chain.

NOT stated here: that each index is inside the array it names. The tree has variable numbers and no arrays any more, so for
that one has to read the comparisons with `size` and `full` in `CLoopReader.lean`.
-/

namespace PhysVerify.LagrangianToCode.CLoopReader

open CReader (temporary literal operator)

/-! ### What the statement says -/

/-- No assignment of `P` reads a variable that has no value yet; `known` are the variables with a value at the start. -/
def Defined (known : ℕ → Prop) : Prog → Prop
  | [] => True
  | (t, e) :: P => (∀ v ∈ e.vars, known v) ∧ Defined (fun v => known v ∨ v = t) P

/-- The statement can fail: here variable 4 is read, and only the variables 0, 1, 2 have a value. -/
example : ¬ Defined (· < 3) [(3, .var 0), (5, .var 4)] := by simp [Defined, Expr.vars]

/-- The variables with a value after `P`. -/
def after (known : ℕ → Prop) (P : Prog) (v : ℕ) : Prop := known v ∨ v ∈ P.map Prod.fst

lemma Defined.mono {P : Prog} : ∀ {k k' : ℕ → Prop}, (∀ v, k v → k' v) → Defined k P → Defined k' P := by
  induction P with
  | nil => intros; trivial
  | cons a P ih => exact fun h H => ⟨fun v hv => h v (H.1 v hv), ih (fun v => Or.imp_left (h v)) H.2⟩

lemma defined_append {P Q : Prog} : ∀ {k : ℕ → Prop}, Defined k P → Defined (after k P) Q → Defined k (P ++ Q) := by
  induction P with
  | nil => intro k _ h; exact h.mono fun v hv => by simpa [after] using hv
  | cons a P ih =>
    intro k h h'
    exact ⟨h.1, ih h.2 (h'.mono fun v hv => by simp only [after, List.map_cons, List.mem_cons] at hv ⊢; tauto)⟩

/-- Enough: every variable read has a value before the first of the assignments. -/
lemma defined_of_reads {P : Prog} : ∀ {k : ℕ → Prop}, (∀ a ∈ P, ∀ v ∈ a.2.vars, k v) → Defined k P := by
  induction P with
  | nil => intros; trivial
  | cons a P ih =>
    exact fun h => ⟨h a List.mem_cons_self, ih fun b hb v hv => .inl (h b (List.mem_cons_of_mem _ hb) v hv)⟩

lemma after_append {k : ℕ → Prop} {P Q : Prog} (v : ℕ) : after k (P ++ Q) v ↔ after (after k P) Q v := by
  simp [after, or_assoc]

/-- One round is enough, for every number of rounds. -/
lemma defined_rounds {P : Prog} (J : ℕ) : ∀ {k : ℕ → Prop}, Defined k P → Defined k (List.replicate J P).flatten := by
  induction J with
  | zero => intros; trivial
  | succ J ih =>
    intro k h
    rw [List.replicate_succ, List.flatten_cons]
    exact defined_append h (ih (h.mono fun v => .inl))

/-! ### The parser keeps it -/

/-- The cells below `full` have a value. -/
def Inv (arrays : List Arr) (known : ℕ → Prop) : Prop := ∀ A ∈ arrays, ∀ c < A.full, known (A.start + c)

/-- A name belongs to one array. -/
def Single (arrays : List Arr) : Prop := ∀ A ∈ arrays, ∀ B ∈ arrays, A.name = B.name → A = B

lemma or_some {α : Type} {a b : Option α} {x : α} (h : (a <|> b) = some x) : a = some x ∨ b = some x := by
  cases a <;> simp_all

/-- `k` is one of the turns of the loop. -/
def Turn : Option (ℕ × ℕ) → ℕ → Prop
  | some (A, B), k => A + k < B
  | none, k => k = 0

lemma index_lt {range : Option (ℕ × ℕ)} {s s' : List Char} {mv : Bool} {lo hi k : ℕ}
    (h : index range s = some (mv, lo, hi, s')) (hk : Turn range k) : lo + (if mv then k else 0) < hi := by
  unfold index at h
  split at h <;> try simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
  · obtain ⟨j, r, -, h⟩ := h
    split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp only [Turn, if_true] at hk ⊢; omega
  · obtain ⟨j, r, -, h⟩ := h
    split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp only [Turn, if_true] at hk ⊢; omega
  · simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simpa only [Turn, if_true] using hk
  · obtain ⟨j, r, -, h⟩ := h
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp

lemma index_turn {range : Option (ℕ × ℕ)} {s s' : List Char} {mv : Bool} {lo hi k : ℕ}
    (h : index range s = some (mv, lo, hi, s')) (hm : mv = range.isSome) (hk : k < hi - lo) : Turn range k := by
  unfold index at h
  split at h <;> try simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
  · obtain ⟨j, r, -, h⟩ := h
    split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp only [Turn]; omega
  · obtain ⟨j, r, -, h⟩ := h
    split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp only [Turn]; omega
  · simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    simp only [Turn]; omega
  · obtain ⟨j, r, -, h⟩ := h
    simp only [Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl, rfl, -⟩ := h
    cases range with
    | none => simp only [Turn]; omega
    | some _ => simp at hm

lemma cell_mem {arrays : List Arr} {range : Option (ℕ × ℕ)} {s s' : List Char} {A : Arr} {mv : Bool} {lo hi : ℕ}
    (h : cell arrays range s = some (A, mv, lo, hi, s')) :
    A ∈ arrays ∧ ∃ r r', index range r = some (mv, lo, hi, r') := by
  simp only [cell, Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
  obtain ⟨x, r, -, A', hA, r1, -, mv', lo', hi', r2, hi, r3, -, h⟩ := h
  simp only [Option.some.injEq, Prod.mk.injEq] at h
  obtain ⟨rfl, rfl, rfl, rfl, -⟩ := h
  exact ⟨List.mem_of_find?_eq_some hA, _, _, hi⟩

lemma literal_vars {s s' : List Char} {e : Expr} (h : literal s = some (e, s')) (k : ℕ) : (place k e).vars = [] := by
  suffices H : ∃ q, e = .lit q by obtain ⟨q, rfl⟩ := H; rfl
  unfold literal at h
  split at h
  simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
  obtain ⟨p, r, -, r1, -, d, r2, -, r3, -, h⟩ := h
  repeat' split at h
  all_goals first
    | exact ⟨_, (Prod.mk.inj (Option.some.inj h)).1.symm⟩
    | exact absurd h (by simp)

lemma operator_vars {s s' : List Char} {op : Expr → Expr → Expr} (h : operator s = some (op, s')) (k : ℕ) (a b : Expr) :
    (place k (op a b)).vars = (place k a).vars ++ (place k b).vars := by
  unfold operator at h
  split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h <;> obtain ⟨rfl, -⟩ := h <;> rfl

/-- Every variable that an accepted expression reads, in every turn of the loop, had a value before the loop. -/
lemma expr_known {arrays : List Arr} {known : ℕ → Prop} (hI : Inv arrays known) {range : Option (ℕ × ℕ)} {k : ℕ}
    (hk : Turn range k) (depth : ℕ) : ∀ {s s' : List Char} {e : Expr}, expr arrays range depth s = some (e, s') →
      ∀ v ∈ (place k e).vars, known v := by
  induction depth with
  | zero => intro s s' e h; simp [expr] at h
  | succ depth ih =>
    intro s s' e h v hv
    rw [expr] at h
    rcases or_some h with h | h
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨A, mv, lo, hi, r, hc, h⟩ := h
      split at h <;> simp only [Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at h
      obtain ⟨rfl, -⟩ := h
      obtain ⟨hA, _, _, hx⟩ := cell_mem hc
      have := index_lt hx hk
      have e : v = A.start + (lo + if mv then k else 0) := by
        cases mv
        · rw [Bool.toNat_false, Nat.add_zero, place_even] at hv; simpa [Expr.vars] using hv
        · rw [Bool.toNat_true, place_odd] at hv; simpa [Expr.vars, Nat.add_assoc] using hv
      exact e ▸ hI A hA _ (by omega)
    rcases or_some h with h | h
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff] at h
      obtain ⟨r, -, h⟩ := h
      simp [literal_vars h] at hv
    rcases or_some h with h | h
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨r, -, a, r1, ha, r2, -, h⟩ := h
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, -⟩ := h
      exact ih ha v hv
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨r, -, a, r1, ha, op, r2, ho, b, r3, hb, r4, -, h⟩ := h
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, -⟩ := h
      rw [operator_vars ho, List.mem_append] at hv
      exact hv.elim (ih ha v) (ih hb v)

lemma assign_known {arrays arrays' : List Arr} {known : ℕ → Prop} (hI : Inv arrays known) (hS : Single arrays)
    {s s' : List Char} {a : Assign} (h : assign arrays s = some (a, arrays', s')) :
    Defined known a.unroll ∧ Inv arrays' (after known a.unroll) ∧ Single arrays' := by
  unfold assign at h
  rcases hh : header 'i' s with _ | ⟨A0, B0, r⟩
  all_goals
    simp only [hh, Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
    obtain ⟨A, mv, lo, hi, r1, hc, h⟩ := h
    split at h
    · simp at h
    rename_i hn
    simp only [Option.bind_eq_some_iff, Prod.exists, Option.pure_def, Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨-, -, r2, -, e, r3, he, r4, -, rfl, rfl, -⟩ := h
    simp only [not_or, not_not, not_lt] at hn
    obtain ⟨-, hm, hlo, -⟩ := hn
    obtain ⟨hA, _, _, hx⟩ := cell_mem hc
    refine ⟨defined_of_reads ?_, ?_, ?_⟩
    · intro b hb v hv
      obtain ⟨k, hk, rfl⟩ := List.mem_map.1 hb
      exact expr_known hI (index_turn hx hm (List.mem_range.1 hk)) _ he v hv
    · intro B' hB' c hc'
      obtain ⟨B, hB, rfl⟩ := List.mem_map.1 hB'
      by_cases hN : B.name = A.name
      · obtain rfl := hS B hB A hA hN
        simp only [if_true] at hc' ⊢
        by_cases hf : c < B.full
        · exact .inl (hI B hB c hf)
        · refine .inr ?_
          simp only [Assign.unroll, List.map_map, List.mem_map, List.mem_range, Function.comp]
          exact ⟨c - lo, by omega, by omega⟩
      · simp only [hN, if_false] at hc' ⊢
        exact .inl (hI B hB c hc')
    · intro B' hB' C' hC' hN
      obtain ⟨B, hB, rfl⟩ := List.mem_map.1 hB'
      obtain ⟨C, hC, rfl⟩ := List.mem_map.1 hC'
      have : B = C := hS B hB C hC (by revert hN; split_ifs <;> exact id)
      rw [this]

lemma block_known (count : ℕ) : ∀ {arrays arrays' : List Arr} {known : ℕ → Prop} {s s' : List Char} {L : List Assign},
    Inv arrays known → Single arrays → block count arrays s = some (L, arrays', s') →
    Defined known (L.flatMap Assign.unroll) ∧ Inv arrays' (after known (L.flatMap Assign.unroll)) ∧ Single arrays' := by
  induction count with
  | zero => intro _ _ _ _ _ _ _ _ h; simp [block] at h
  | succ count ih =>
    intro arrays arrays' known s s' L hI hS h
    rw [block] at h
    split at h
    · simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl, -⟩ := h
      exact ⟨trivial, fun A hA c hc => .inl (hI A hA c hc), hS⟩
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨a, B, r, ha, rest, C, r', hr, h⟩ := h
      simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl, -⟩ := h
      obtain ⟨h1, h2, h3⟩ := assign_known hI hS ha
      obtain ⟨g1, g2, g3⟩ := ih h2 h3 hr
      rw [List.flatMap_cons]
      exact ⟨defined_append h1 g1, fun A hA c hc => (after_append _).2 (g2 A hA c hc), g3⟩

lemma items_known (count : ℕ) : ∀ {arrays : List Arr} {known : ℕ → Prop} {s : List Char} {T : List Item},
    Inv arrays known → Single arrays → items count arrays s = some T → Defined known (unroll T) := by
  induction count with
  | zero => intro _ _ _ _ _ _ h; simp [items] at h
  | succ count ih =>
    intro arrays known s T hI hS h
    rw [items] at h
    split at h
    · split at h
      · simp only [Option.some.injEq] at h
        subst h; trivial
      · simp at h
    simp only [Option.bind_eq_bind, Option.bind_eq_some_iff] at h
    obtain ⟨r, -, h⟩ := h
    split at h
    · simp only [Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨r1, -, L, B, r2, hb, r3, -, h⟩ := h
      split at h
      · simp at h
      rename_i A J _ _ hJ
      simp only [Option.bind_eq_some_iff, Option.pure_def, Option.some.injEq] at h
      obtain ⟨-, -, rest, hr, rfl⟩ := h
      obtain ⟨h1, h2, h3⟩ := block_known _ hI hS hb
      rw [unroll, List.flatMap_cons]
      refine defined_append (defined_rounds J h1) ((ih h2 h3 hr).mono fun v hv => ?_)
      rcases hv with hv | hv
      · exact .inl hv
      · obtain ⟨J, rfl⟩ : ∃ n, J = n + 1 := ⟨J - 1, by have := (not_or.1 (not_or.1 hJ).2).1; omega⟩
        refine .inr ?_
        rw [Item.unroll, List.replicate_succ, List.flatten_cons, List.map_append]
        exact List.mem_append_left _ hv
    · simp only [Option.bind_eq_some_iff, Prod.exists] at h
      obtain ⟨a, B, r1, ha, rest, hr, h⟩ := h
      simp only [Option.some.injEq] at h
      subst h
      obtain ⟨h1, h2, h3⟩ := assign_known hI hS ha
      rw [unroll, List.flatMap_cons]
      exact defined_append h1 (ih h2 h3 hr)

/-- The local arrays start empty, and their names begin with `t`. -/
lemma declared_empty (count : ℕ) : ∀ {start : ℕ} {s s' : List Char} {L : List Arr}, declared count start s = some (L, s') →
    ∀ A ∈ L, A.full = 0 ∧ A.name.head? = some 't' := by
  induction count with
  | zero => intro _ _ _ _ h; simp [declared] at h
  | succ count ih =>
    intro start s s' L h
    simp only [declared, Option.bind_eq_bind, Option.bind_eq_some_iff, Prod.exists] at h
    obtain ⟨x, r, -, r1, -, N, r2, -, r3, -, h⟩ := h
    split at h
    · simp at h
    simp only [Option.bind_eq_some_iff, Option.pure_def] at h
    obtain ⟨-, -, h⟩ := h
    rcases or_some h with h | h
    · simp only [Option.bind_eq_some_iff, Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨_, -, rfl, -⟩ := h
      simp
    · simp only [Option.bind_eq_some_iff, Prod.exists, Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨_, -, rest, _, hr, rfl, -⟩ := h
      intro A hA
      rcases List.mem_cons.1 hA with rfl | hA
      · simp
      · exact ih hr A hA

/-- **No program that the reader returns reads a variable without a value.** At the start the `nz` state variables and the `m`
parameters have one. This is for every text, and for every number of rounds, though the reader goes through a round once. -/
theorem readLoops_defined {nz m : ℕ} {source : String} {P : Prog} (h : readLoops nz m source = some P) :
    Defined (· < nz + m) P := by
  rw [readLoops, Option.map_eq_some_iff] at h
  obtain ⟨T, h, rfl⟩ := h
  unfold parse at h
  split at h
  · simp at h
  simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Option.pure_def, Prod.exists] at h
  obtain ⟨-, -, r1, -, r2, -, r3, -, r4, -, L, r5, hL, h⟩ := h
  split at h
  · simp at h
  rename_i hN
  simp only [Option.bind_eq_some_iff] at h
  obtain ⟨-, -, h⟩ := h
  have hN := not_not.1 hN
  have hE := declared_empty _ hL
  have one : ∀ A ∈ L, ∀ B ∈ L, A.name = B.name → A = B := fun A hA B hB => List.inj_on_of_nodup_map hN hA hB
  refine items_known _ ?_ ?_ h
  · intro A hA c hc
    simp only [List.mem_cons] at hA
    rcases hA with rfl | rfl | hA
    · simp only at hc ⊢; omega
    · simp only at hc ⊢; omega
    · rw [(hE A hA).1] at hc; omega
  · intro A hA B hB e
    simp only [List.mem_cons] at hA hB
    rcases hA with rfl | rfl | hA <;> rcases hB with rfl | rfl | hB
    · rfl
    · simp at e
    · have := (hE B hB).2; rw [← e] at this; simp at this
    · simp at e
    · rfl
    · have := (hE B hB).2; rw [← e] at this; simp at this
    · have := (hE A hA).2; rw [e] at this; simp at this
    · have := (hE A hA).2; rw [e] at this; simp at this
    · exact one A hA B hB e

end PhysVerify.LagrangianToCode.CLoopReader
