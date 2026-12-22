import SignCase

/-!
# The cells cover every (velocity, speed bound)

The certificate cuts the cone of all `(z, u, T) ≥ 0` into triangles, by the same cuts as in Checker.lean. A piece is one of
the shared cells, or it is dropped because `T ≤ z + u` there. The tree of cuts is data. `Cut.check` checks it, and
`Cut.sound` says what an accepted tree proves. The trees themselves are in Outer.lean.
-/

namespace OneStep
open Cone Cone.Poly

/-- A tree of cuts. `keep k` claims that the piece is cell `k` of the list, counted from 0. `drop d` claims `T ≤ z + d u` on
the piece. -/
inductive Cut where
  | split (i j r s : ℕ) (w : List Int) (a b : Cut)
  | keep (k : ℕ)
  | drop (d : ℤ)

/-- The generators `(z, u, T)` of a cell. -/
def Cell.rays (C : Cell) : Gens :=
  [[C.v1.1, C.v1.2.1, C.v1.2.2.1], [C.v2.1, C.v2.2.1, C.v2.2.2.1], [C.v3.1, C.v3.2.1, C.v3.2.2.1]]

def Cut.check (L : List Cell) : Cut → Gens → Bool
  | .split i j r s w a b, V => cutOk i j r s w V && Cut.check L a (V.set j w) && Cut.check L b (V.set i w)
  | .keep k, V => match L[k]? with
    | some C => gensEq V C.rays
    | none => false
  | .drop d, V => decide (d ≤ 1) && V.all fun v => decide (v.getD 2 0 ≤ v.getD 0 0 + d * v.getD 1 0)

theorem point_cons (v : List Int) (V : Gens) (e : ℕ → ℝ) (k : ℕ) :
    point (v :: V) e k = point V (fun i => e (i + 1)) k + e 0 * (v.getD k 0 : ℤ) := rfl

theorem drop_sound {d : ℤ} {V : Gens} (h : ∀ v ∈ V, v.getD 2 0 ≤ v.getD 0 0 + d * v.getD 1 0) {e : ℕ → ℝ}
    (he : ∀ k, 0 ≤ e k) : point V e 2 ≤ point V e 0 + d * point V e 1 := by
  induction V generalizing e with
  | nil => simp [point, form, lin]
  | cons v V ih =>
    have h1 := ih (fun w hw => h w (List.mem_cons_of_mem _ hw)) (e := fun i => e (i + 1)) fun k => he _
    have h2 : ((v.getD 2 0 : ℤ) : ℝ) ≤ (v.getD 0 0 : ℤ) + d * (v.getD 1 0 : ℤ) := by
      exact_mod_cast h v List.mem_cons_self
    have h3 := mul_le_mul_of_nonneg_left h2 (he 0)
    simp only [point_cons]
    linarith

/-- **An accepted tree of cuts covers the cone `V`**: each of its points with `z = 1`, `u ≥ 0` and `T > 1 + u` lies in a cell of the
list. -/
theorem Cut.sound {L : List Cell} (t : Cut) {V : Gens} (h : t.check L V = true) {e : ℕ → ℝ} (he : ∀ k, 0 ≤ e k)
    (hz : point V e 0 = 1) (hu : 0 ≤ point V e 1) (hT : 1 + point V e 1 < point V e 2) :
    ∃ C ∈ L, ∃ φ, C.Holds (point V e 1) (point V e 2) φ := by
  induction t generalizing V e with
  | split i j r s w a b iha ihb =>
    simp only [Cut.check, cutOk, Bool.and_eq_true, Nat.blt_eq, Bool.not_eq_true'] at h
    obtain ⟨⟨⟨⟨⟨⟨⟨⟨hi, hj⟩, hij⟩, hr⟩, hs⟩, hw⟩, hw'⟩, ha⟩, hb⟩ := h
    rw [rowEq_sound hw] at ha
    rw [rowEq_sound hw'] at hb
    have hij : i ≠ j := fun h => by simp [h] at hij
    have hr' : (0 : ℝ) < r := by exact_mod_cast hr
    have hs' : (0 : ℝ) < s := by exact_mod_cast hs
    rcases le_total ((r : ℝ) * (e j / s)) (e i) with h | h
    · have hp := point_set hi hj hij (r := r) hs e
      have := iha ha (newWeights_nonneg hs' he h)
      rw [hp] at this
      exact this hz hu hT
    · have hp := point_set hj hi (Ne.symm hij) (r := s) hr e
      have h' : (s : ℝ) * (e i / r) ≤ e j := by
        rw [mul_div_assoc', div_le_iff₀ hr']
        rw [mul_div_assoc', le_div_iff₀ hs'] at h
        linarith
      have := ihb hb (newWeights_nonneg hr' he h')
      rw [hp] at this
      exact this hz hu hT
  | keep k =>
    simp only [Cut.check] at h
    split at h
    · next C hC =>
      have hV := gensEq_sound h
      subst hV
      refine ⟨C, List.mem_of_getElem? hC, (e 0 * C.v1.2.2.2 + e 1 * C.v2.2.2.2 + e 2 * C.v3.2.2.2) / 1048576,
        e 0, e 1, e 2, he 0, he 1, he 2, ?_, ?_, ?_, by ring⟩
      · rw [← hz]; simp [point, form, Cell.rays, lin, eval]; ring
      · simp [point, form, Cell.rays, lin, eval]; ring
      · simp [point, form, Cell.rays, lin, eval]; ring
    · cases h
  | drop d =>
    simp only [Cut.check, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at h
    have h1 := drop_sound h.2 he
    have h2 : (d : ℝ) ≤ 1 := by exact_mod_cast h.1
    have h3 := mul_le_mul_of_nonneg_right h2 hu
    rw [hz] at h1
    linarith

/-- The whole cone. -/
def start : Gens := [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

theorem Cut.covers {L : List Cell} {t : Cut} (h : t.check L start = true) {u T : ℝ} (hu : 0 ≤ u) (hT : 1 + u < T) :
    ∃ C ∈ L, ∃ φ, C.Holds u T φ := by
  let e : ℕ → ℝ := fun k => match k with
    | 0 => 1 | 1 => u | 2 => T | _ => 0
  have hT0 : 0 ≤ T := by linarith
  have he : ∀ k, 0 ≤ e k := fun k => by
    rcases k with _ | _ | _ | k <;> simp [e, *]
  have p0 : point start e 0 = 1 := by simp [point, form, start, lin, eval, e]
  have p1 : point start e 1 = u := by simp [point, form, start, lin, eval, e]
  have p2 : point start e 2 = T := by simp [point, form, start, lin, eval, e]
  have := t.sound h he p0 (by rwa [p1]) (by rwa [p1, p2])
  rwa [p1, p2] at this

end OneStep
