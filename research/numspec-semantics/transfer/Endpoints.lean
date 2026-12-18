/- Append after sectors/Check.lean and Substitution.lean. -/
namespace NumSpec.Transfer

open Rays (Line Quad quadratic)
open Sectors (sign generators slope polynomial coefficients)

/-- Resolve F(p,q) or −F(q,p) on arbitrary ray generators. -/
def sideQuad (f : Flux) (rev : Bool) (p q : Line) : Option Quad :=
  if rev then (quadratic q p f).map fun c => (-c.1, -c.2.1, -c.2.2)
  else quadratic p q f

theorem sideQuad_subst {U V : Line} (hU : Nonneg U) (hV : Nonneg V)
    {f : Flux} {rev : Bool} {p q : Line} {c : Quad} (h : sideQuad f rev p q = some c) :
    sideQuad f rev (subLine U V p) (subLine U V q) = some (subQuad U V c) := by
  cases rev
  · exact quadratic_subst hU hV h
  · simp only [sideQuad, if_true, Option.map_eq_some_iff] at h ⊢
    obtain ⟨d, hd, rfl⟩ := h
    refine ⟨_, quadratic_subst hU hV hd, ?_⟩
    simp only [subQuad, Prod.mk.injEq]
    exact ⟨by ring, by ring, by ring⟩

/-- The anchor is the diagonal vertex if diag, otherwise the axis vertex. -/
def anchorP (i first diag : Bool) : ℚ :=
  sign i * (if first || diag then 1 else 0)

def pL (i : Bool) : ℚ := min 0 (sign i)
def pR (i : Bool) : ℚ := max 0 (sign i)

theorem endpoint_gap (i : Bool) : pR i - pL i = 1 := by
  cases i <;> decide +kernel

/-- Common q at the anchor and at the two comparison endpoints, respectively. -/
def qLine (j first diag : Bool) : Line :=
  (sign j * (if !first || diag then 1 else 0), sign j * (if first then 0 else 1))

-- The first column selects the anchor. The second selects the endpoint
-- with p = 0 or (when far) p = sign i. In the first triangle the endpoints
-- are the origin and the axis. In the other they are the axis and diagonal.
private def axisRow (first diag far : Bool) : Line :=
  (if diag then 0 else 1, if first == far then 1 else 0)

private def diagRow (first diag far : Bool) : Line :=
  (if diag then 1 else 0, if !first && far then 1 else 0)

private def endpointQuad (first diag far : Bool) (c : Quad) : Quad :=
  subQuad (axisRow first diag far) (diagRow first diag far) c

private theorem resolve_endpoint {f : Flux} {rev i j first : Bool} {c : Quad}
    (h : polynomial f rev i j first = some c) (diag far : Bool) :
    sideQuad f rev (anchorP i first diag, if far then sign i else 0) (qLine j first diag) =
      some (endpointQuad first diag far c) := by
  let U := axisRow first diag far
  let V := diagRow first diag far
  have rows : Nonneg U ∧ Nonneg V ∧
      subLine U V (generators i j first).1 = (anchorP i first diag, if far then sign i else 0) ∧
      subLine U V (generators i j first).2 = qLine j first diag := by
    cases first <;> cases diag <;> cases far <;>
      simp [U, V, axisRow, diagRow, Nonneg, subLine, generators, anchorP, qLine]
  obtain ⟨hU, hV, hp, hq⟩ := rows
  rw [← hp, ← hq]
  exact sideQuad_subst hU hV h

private theorem endpoint_terms (i first diag : Bool) (c : Quad) :
    let l := endpointQuad first diag (!i) c
    let r := endpointQuad first diag i c
    l.1 = r.1 ∧ r.2.1 - l.2.1 = (if diag then (slope i first c).2 else (slope i first c).1) := by
  cases first <;> cases diag <;> cases i <;>
    simp [endpointQuad, axisRow, diagRow, subQuad, slope, sign]

/-- For either selected vertex the two generated rays resolve, with the same
    X² coefficient and the selected slope as the right minus left XY coefficient. -/
theorem endpoint_transfer {f : Flux} {rev i j first : Bool} {u v : ℚ}
    (h : coefficients f rev i j first = some (u, v)) (diag : Bool) :
    ∃ l r : Quad,
      sideQuad f rev (anchorP i first diag, pL i) (qLine j first diag) = some l ∧
      sideQuad f rev (anchorP i first diag, pR i) (qLine j first diag) = some r ∧
      l.1 = r.1 ∧ r.2.1 - l.2.1 = (if diag then v else u) := by
  obtain ⟨c, hc, hs⟩ := Option.map_eq_some_iff.mp h
  have hl : (if !i then sign i else 0) = pL i := by cases i <;> decide +kernel
  have hr : (if i then sign i else 0) = pR i := by cases i <;> decide +kernel
  rw [← hl, ← hr]
  refine ⟨_, _, resolve_endpoint hc diag (!i), resolve_endpoint hc diag i, ?_⟩
  simpa only [hs] using endpoint_terms i first diag c

/-- Compute the signed side's right polynomial minus its left polynomial. -/
def endpointDelta (f : Flux) (rev i j first diag : Bool) : Option Quad :=
  let p := anchorP i first diag
  let q := qLine j first diag
  Rays.both Rays.minus (sideQuad f rev (p, pR i) q) (sideQuad f rev (p, pL i) q)

theorem endpointDelta_eq {f : Flux} {rev i j first : Bool} {u v : ℚ}
    (h : coefficients f rev i j first = some (u, v)) (diag : Bool) :
    ∃ d : ℚ, endpointDelta f rev i j first diag = some (0, if diag then v else u, d) := by
  obtain ⟨l, r, hl, hr, he, hk⟩ := endpoint_transfer h diag
  refine ⟨r.2.2 - l.2.2, ?_⟩
  simp [endpointDelta, hl, hr, Rays.both, Rays.minus, he, hk]

#print axioms endpointDelta_eq
#print axioms sideQuad_subst
#print axioms endpoint_gap
#print axioms endpoint_transfer

end NumSpec.Transfer
