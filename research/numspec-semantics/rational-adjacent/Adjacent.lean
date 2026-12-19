namespace NumSpec.Edge

/-- Try consecutive levels in sorted order, skipping ties. -/
def searchAdjacent (s : Claim) (xs : List ℚ) : Option Witness :=
  let ys := xs.mergeSort
  (ys.zip ys.tail).findSome? fun p =>
    if p.1 < p.2 then
      xs.findSome? fun a =>
        xs.findSome? fun b =>
          (placements p.1 p.2 a b).findSome? fun e =>
            Option.guard (check s) (candidate s e)
    else none

theorem searchAdjacent_sound {s : Claim} {xs : List ℚ} {w : Witness}
    (h : searchAdjacent s xs = some w) : check s w = true := by
  unfold searchAdjacent at h
  obtain ⟨p, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨_, h⟩ := Option.ite_none_right_eq_some.mp h
  obtain ⟨a, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨b, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨e, _, h⟩ := List.exists_of_findSome?_eq_some h
  obtain ⟨rfl, accepted⟩ := Option.guard_eq_some_iff.mp h
  exact accepted

private theorem adjacent_drop (g : ℚ → ℚ) {ys : List ℚ} {lo hi : ℚ}
    (hs : ys.Pairwise (· ≤ ·)) (hl : lo ∈ ys) (hh : hi ∈ ys)
    (hlt : lo < hi) (hd : g hi < g lo) :
    ∃ x y, (x, y) ∈ ys.zip ys.tail ∧ lo ≤ x ∧ x < y ∧ y ≤ hi ∧ g y < g x := by
  induction ys generalizing lo with
  | nil => cases hl
  | cons a ys ih =>
    have ha : a ≤ lo := hs.rel_head hl
    have ht := (List.mem_cons.mp hh).resolve_left (ha.trans_lt hlt).ne'
    cases ys with
    | nil => cases ht
    | cons b ys =>
      have hb : b ≤ hi := hs.tail.rel_head ht
      have later {z : ℚ} (hz : z ∈ b :: ys) (hzl : lo ≤ z) (hzh : z ≤ hi)
          (hzd : g hi < g z) :
          ∃ x y, (x, y) ∈ (a :: b :: ys).zip (b :: ys) ∧
            lo ≤ x ∧ x < y ∧ y ≤ hi ∧ g y < g x := by
        obtain ⟨x, y, hm, hx, rest⟩ :=
          ih hs.tail hz ht (hzh.lt_of_ne (ne_of_apply_ne g hzd.ne')) hzd
        exact ⟨x, y, List.mem_cons_of_mem _ hm, hzl.trans hx, rest⟩
      rcases List.mem_cons.mp hl with rfl | hl
      · have hab := List.rel_of_pairwise_cons hs List.mem_cons_self
        rcases lt_or_ge (g b) (g lo) with h | h
        · exact ⟨lo, b, List.mem_cons_self, le_rfl,
            hab.lt_of_ne (ne_of_apply_ne g h.ne'), hb, h⟩
        · exact later List.mem_cons_self hab hb (hd.trans_le h)
      · exact later hl le_rfl hlt.le hd

private theorem box_between {r c : ℚ} {u v w : Triple ℚ} (hr : 0 < r)
    (hu : inBox r c u) (hv : inBox r c v) (huw : ordered u w) (hwv : ordered w v) :
    inBox r c w := by
  have step {x z y : ℚ} (hx : r * |x| ≤ c) (hy : r * |y| ≤ c) (h : x ≤ z) (k : z ≤ y) :
      r * |z| ≤ c := by
    apply (mul_le_mul_of_nonneg_left (abs_le_max_abs_abs h k) hr.le).trans
    rw [mul_max_of_nonneg _ _ hr.le]
    exact max_le hx hy
  exact ⟨step hu.1 hv.1 huw.1 hwv.1, step hu.2.1 hv.2.1 huw.2.1 hwv.2.1,
    step hu.2.2 hv.2.2 huw.2.2 hwv.2.2⟩

/-- Find the drop at the original ratio before raising it for the shorter edge. -/
private theorem shorten {s : Claim} {ys : List ℚ} {lo hi a b : ℚ} {e : Triple ℚ × Triple ℚ}
    (hs : ys.Pairwise (· ≤ ·)) (hl : lo ∈ ys) (hh : hi ∈ ys) (hlt : lo < hi)
    (he : e ∈ placements lo hi a b) (hc : check s (candidate s e) = true) :
    ∃ x y, (x, y) ∈ ys.zip ys.tail ∧ x < y ∧
      ∃ d ∈ placements x y a b, check s (candidate s d) = true := by
  obtain ⟨T, place, mono, rfl⟩ : ∃ T : ℚ → Triple ℚ,
      (∀ x y, (T x, T y) ∈ placements x y a b) ∧
      (∀ {x y}, x ≤ y → ordered (T x) (T y)) ∧ e = (T lo, T hi) := by
    simp [placements] at he
    rcases he with rfl | rfl | rfl
    · exact ⟨fun t => (t, a, b), by simp [placements], by simp [ordered], rfl⟩
    · exact ⟨fun t => (a, t, b), by simp [placements], by simp [ordered], rfl⟩
    · exact ⟨fun t => (a, b, t), by simp [placements], by simp [ordered], rfl⟩
  let r := s.bound / m (T lo) (T hi)
  rw [check, decide_eq_true_eq] at hc
  obtain ⟨hr, hu, hv, _, hd⟩ := hc
  obtain ⟨x, y, hp, hx, hxy, hy, drop⟩ :=
    adjacent_drop (fun t => H s.flux r (T t)) hs hl hh hlt hd
  refine ⟨x, y, hp, hxy, (T x, T y), place x y, ?_⟩
  have hm := m_pos drop
  have hle := (boxes_iff hr hm).mp
    ⟨box_between hr hu hv (mono hx) (mono (hxy.le.trans hy)),
     box_between hr hu hv (mono (hx.trans hxy.le)) (mono hy)⟩
  have ht := hr.trans_le hle
  obtain ⟨hx', hy'⟩ := (boxes_iff ht hm).mpr le_rfl
  rw [check, decide_eq_true_eq]
  exact ⟨ht, hx', hy', mono hxy.le, drop_mono hr hle (mono hxy.le) drop⟩

theorem searchAdjacent_iff (s : Claim) (xs : List ℚ) :
    (∃ w, searchAdjacent s xs = some w) ↔ ∃ w, searchList s xs = some w := by
  have step (p : Prop) [Decidable p] (r : Option Witness) :
      (if p then r else none).isSome ↔ p ∧ r.isSome := by
    split <;> simp [*]
  rw [searchList_iff, ← Option.isSome_iff_exists]
  simp only [searchAdjacent, List.findSome?_isSome_iff, step, Option.isSome_guard]
  constructor
  · rintro ⟨⟨x, y⟩, hp, hxy, rest⟩
    obtain ⟨hx, hy⟩ := List.of_mem_zip hp
    exact ⟨x, List.mem_mergeSort.mp hx, y, List.mem_mergeSort.mp (List.mem_of_mem_tail hy),
      hxy, rest⟩
  · rintro ⟨lo, hl, hi, hh, hlt, a, ha, b, hb, e, he, hc⟩
    obtain ⟨x, y, hp, hxy, hit⟩ := shorten (List.pairwise_mergeSort' (· ≤ ·) xs)
      (List.mem_mergeSort.mpr hl) (List.mem_mergeSort.mpr hh) hlt he hc
    exact ⟨(x, y), hp, hxy, a, ha, b, hb, hit⟩

theorem searchAdjacent_eventually (s : Claim) (hs : ¬ s.holds) :
    ∃ N, ∀ B ≥ N, ∃ w, searchAdjacent s (levels B) = some w := by
  obtain ⟨N, hN⟩ := search_eventually s hs
  exact ⟨N, fun B hB => (searchAdjacent_iff s _).mpr (hN B hB)⟩

example (s : Claim) (q : ℚ) : searchAdjacent s [] = none ∧ searchAdjacent s [q] = none := by
  simp [searchAdjacent]

-- Rewrite the well-founded sort to its structurally recursive equivalent for kernel reduction.
example : (searchAdjacent Paper.spec [-2/5, 1/2, 2/5, 2/5]).any (check Paper.spec) = true := by
  simp only [searchAdjacent, List.mergeSort_eq_insertionSort (· ≤ ·)]
  decide +kernel

example : (searchAdjacent ⟨.lit 0, 1⟩ [1, 0]).isNone = true := by
  simp only [searchAdjacent, List.mergeSort_eq_insertionSort (· ≤ ·)]
  decide +kernel

example :
    let s : Claim := ⟨.scale (-1) .L, 1⟩
    let xs : List ℚ := [0, 2, 1]
    let data := fun w : Witness => (w.u, w.v, w.lam)
    (searchList s xs).map data = some ((0, 0, 0), (2, 0, 0), 1/2) ∧
      (searchAdjacent s xs).map data = some ((0, 0, 0), (1, 0, 0), 1) := by
  simp only [searchAdjacent, List.mergeSort_eq_insertionSort (· ≤ ·)]
  decide +kernel

end NumSpec.Edge
