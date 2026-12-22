namespace Direct

def B : Int := 2^106

def bitLength (z : Nat) : Nat := if z == 0 then 0 else z.log2 + 1

-- The least dyadic M with 5*M ≥ k.
def mesh (k : Nat) : Int := 2 ^ bitLength ((k-1)/5)

def grid (k c : Int) : Int := 2 ^ bitLength ((c * 2^27 / (25*k*k)).toNat)

def spread (k e : Int) : Int := grid k 1 + grid k (2+e) + grid k (6-e)

def rn (u x : Int) : Int :=
  let a := x / u
  let r := x % u
  if 2*r > u || (2*r == u && a % 2 == 1) then u*(a+1) else u*a

def err (k e x : Int) : Int :=
  let z := x*x
  let f := rn (grid k (2+e)) (rn (grid k 1) z)
  let d := rn (grid k (6-e)) (e*f)
  k*e*z - rn (grid k (k*(6-e))) (k*d)

def gcd (a b : Int) : Int := Int.ofNat (a.natAbs.gcd b.natAbs)

structure Row where
  k : Int
  e : Int
  M : Int
  j : Int
  h : Int
  v : Int
  i : Int
  m : Int
  X : Int
  D : Int

def refine (r : Row) : Bool :=
  let beta := 5*r.k*r.j - 16*r.M*B
  let g := gcd (gcd r.v 512) r.X
  decide (319*(5*r.v)*r.M*r.M + 100*r.k*r.h*r.i + 50*r.k*r.m*(2*r.h+2*r.i+r.m)
          < r.h*(100*beta + 125*g*r.M*r.k - 300*r.k*r.h))

def scaled (r : Row) : Int :=
  5*r.v*r.v*r.D + r.h*r.h*(err r.k r.e (r.X+5*r.v) - err r.k r.e r.X)

-- A conjunction for proofs, a trace for diagnostics.
structure Walk (α : Type) where
  skip : α
  join : α → α → α
  mark : String → α → α
  visit : Row → α

variable {α : Type} (w : Walk α)

def through (lo hi : Int) (f : Int → α) : α :=
  Nat.rec (motive := fun _ => α) w.skip
    (fun j rest => w.join (f (lo + Int.ofNat j)) rest) (hi-lo+1).toNat

def atT (k e M j0 v h H D0 m s I i y t : Int) : α :=
  w.mark "t" <|
  let num := y-2*k*h*(5*H-5*v)*t
  let den := 2*k*h*h
  if num % den != 0 then w.skip else
  let D := D0 + 5*(s+I*i) + (10-2*e)*5*k*h*t
  w.mark "W" (w.visit ⟨k,e,M,j0-t,h,v,i,m,num/den,D⟩)

def atI (k e M j0 v h H D0 d m s cm rm I Y0 l i : Int) : α :=
  w.mark "i" <|
  let y := Y0-2*k*l*i
  if y % (2*k*d) != 0 then w.skip else
  let top := min ((cm-10*I*i)/(100*k*h)) ((rm-25*v*v*I*i)/(25*v*v*(10-2*e)*k*h))
  w.mark "mod_i" (through w 0 top (atT w k e M j0 v h H D0 m s I i y))

def atM (k e M j0 v h H D0 d Y m s cm rm : Int) : α :=
  w.mark "m" <|
  let Y0 := Y-s*H
  let l := (h+m)*H
  if Y0 % (2*k*gcd d l) != 0 then w.skip else
  let I := 2*k*(h+m)
  let top := min (cm/(10*I)) (rm/(25*v*v*I))
  w.mark "mod_m" (through w 0 top (atI w k e M j0 v h H D0 d m s cm rm I Y0 l))

def atSign (k e M j0 b v h C p a : Int) : α :=
  w.mark "signed_h" <|
  let n := 5*v
  let H := p+e*n
  let Y := -a*H-2*v*h*b
  if Y % k != 0 then w.skip else
  w.mark "modk" <|
  if p % k == 0 then w.skip else
  w.mark "translation_screen" <|
  let D0 := 5*a+e*h*(2*b-5*k*h)
  let R := h*h*k*spread k e-5*v*v*D0
  if R < 0 then w.skip else
  w.mark "spread_h" <|
  let d := h*gcd h ((5*e-1)*n)
  -- One extra probe after the cost bound suffices since s ≥ 2khm.
  let last := if e < 0 then 0 else (C/(20*k*h)).toNat + 1
  Nat.rec (motive := fun _ => α) w.skip (fun j rest =>
    w.mark "m_probes" <|
    let m := Int.ofNat (last-j)
    let s := k*m*(2*h+m)
    let cm := C-10*s
    let rm := R-25*v*v*s
    if cm < 0 || rm < 0 then w.skip else
    w.join (atM w k e M j0 v h H D0 d Y m s cm rm) rest) (last+1)

def signs (neg pos : Bool) (f : Int → α) : α :=
  w.join (if neg then f (-1) else w.skip) (if pos then f 1 else w.skip)

def atH (k M j0 b v T base : Int) (neg pos : Bool) (h : Int) : α :=
  w.mark "h" <|
  let C := h*(T-60*k*h)-base-1
  if C < 0 then w.skip else
  let p := h*(B/M)
  let a := 6*k*h*h-2*h*b+32*M*M*v
  w.mark "cost" (signs w neg pos fun e => atSign w k e M j0 b v h C p a)

def side (k v e : Int) : Bool :=
  let r := k*v
  decide (5*r*((30-5*e)*r-(if e < 0 then 112 else 50)) ≤ k*k*spread k e)

def atV (k M j0 b v : Int) : α :=
  w.mark "kv" <|
  let neg := side k v (-1)
  let pos := side k v 1
  if !(neg || pos) then w.skip else
  w.join (signs w neg pos fun _ => w.mark "signed_r" w.skip) <|
  w.mark "r" <|
  let T := 20*b+25*gcd v 512*M*k
  let base := 319*v*M*M
  if T ≤ 0 || T*T ≤ 240*k*base then w.skip else
  w.join (signs w neg pos fun _ => w.mark "signed_disc" w.skip) <|
  w.mark "disc" (through w 1 ((T-1)/(60*k)) (atH w k M j0 b v T base neg pos))

def search (k : Nat) : α :=
  let M := mesh k
  let z := Int.ofNat k
  let j0 := (16*M*B+89*M/4)/(5*z)
  let b := 5*z*j0-16*M*B
  w.mark "k" (through w 1 (1024/z) (atV w z M j0 b))

def test (useRefine strict : Bool) (r : Row) : Bool :=
  if useRefine && !refine r then true
  else if strict then decide (scaled r > 0) else decide (scaled r ≥ 0)

def check (k : Nat) (useRefine := true) (strict := false) : Bool :=
  search ⟨true, Bool.and, fun _ x => x, test useRefine strict⟩ k

set_option maxHeartbeats 30000000
set_option maxRecDepth 8192
def sliceV (k : Nat) (lo hi : Int) : Bool :=
  let M := mesh k
  let z := Int.ofNat k
  let j0 := (16*M*B+89*M/4)/(5*z)
  let b := 5*z*j0-16*M*B
  let w : Walk Bool := ⟨true, Bool.and, fun _ x => x, test true false⟩
  through w (max 1 lo) (min (1024/z) hi) (atV w z M j0 b)


-- Work with the same walk throughout, including the strictness and refinement flags.
def boolWalk : Walk Bool := ⟨true, Bool.and, fun _ x => x, test true false⟩

theorem through_member {lo hi x : Int} {f : Int → Bool}
    (ok : through boolWalk lo hi f = true) (low : lo ≤ x) (high : x ≤ hi) :
    f x = true := by
  have aux (q : Nat) (inside : x < lo + (q : Int))
      (pass : Nat.rec (motive := fun _ => Bool) true
        (fun j rest => f (lo + (j : Int)) && rest) q = true) : f x = true := by
    induction q with
    | zero => omega
    | succ q ih =>
      have both := Bool.and_eq_true_iff.mp
        (show (f (lo + (q : Int)) && Nat.rec (motive := fun _ => Bool) true
          (fun j rest => f (lo + (j : Int)) && rest) q) = true from pass)
      by_cases h : x = lo + (q : Int)
      · rw [h]
        exact both.1
      · exact ih (by omega) both.2
  exact aux (hi-lo+1).toNat (by omega) ok

-- The costs at any earlier nonnegative probe are bounded by those at m.
theorem earlier_budgets {k h v C R m u : Int}
    (hk : 0 ≤ k) (hh : 1 ≤ h) (hv : 1 ≤ v) (hu : 0 ≤ u) (hum : u ≤ m)
    (cm : 0 ≤ C-10*(k*m*(2*h+m))) (rm : 0 ≤ R-25*v*v*(k*m*(2*h+m))) :
    0 ≤ C-10*(k*u*(2*h+u)) ∧ 0 ≤ R-25*v*v*(k*u*(2*h+u)) := by
  have mono : k*u*(2*h+u) ≤ k*m*(2*h+m) :=
    Int.mul_le_mul (Int.mul_le_mul_of_nonneg_left hum hk) (by omega)
      (by omega) (Int.mul_nonneg hk (by omega))
  have v0 : 0 ≤ v := by omega
  have w0 : 0 ≤ 25*v*v := Int.mul_nonneg (Int.mul_nonneg (by decide) v0) v0
  exact ⟨Int.le_trans cm (Int.sub_le_sub_left
           (Int.mul_le_mul_of_nonneg_left mono (by decide)) C),
         Int.le_trans rm (Int.sub_le_sub_left
           (Int.mul_le_mul_of_nonneg_left mono w0) R)⟩

-- Partial applications of the recursor in atSign, with the original last fixed.
def probes (k h v C R : Int) (last : Nat) (f : Int → Int → Int → Int → Bool)
    (q : Nat) : Bool :=
  Nat.rec (motive := fun _ => Bool) true (fun j rest =>
    let m := Int.ofNat (last-j)
    let s := k*m*(2*h+m)
    let cm := C-10*s
    let rm := R-25*v*v*s
    if cm < 0 || rm < 0 then true else f m s cm rm && rest) q

theorem probes_member {k h v C R m : Int} {last : Nat}
    {f : Int → Int → Int → Int → Bool}
    (hk : 0 ≤ k) (hh : 1 ≤ h) (hv : 1 ≤ v)
    (hm : 0 ≤ m) (bound : m.toNat ≤ last)
    (cm : 0 ≤ C-10*(k*m*(2*h+m))) (rm : 0 ≤ R-25*v*v*(k*m*(2*h+m)))
    (q : Nat) (cap : q ≤ last+1) (inside : last-m.toNat < q)
    (ok : probes k h v C R last f q = true) :
    let s := k*m*(2*h+m)
    f m s (C-10*s) (R-25*v*v*s) = true := by
  induction q with
  | zero => omega
  | succ q ih =>
    let u : Int := ↑(last-q)
    let s := k*u*(2*h+u)
    have budgets := earlier_budgets (u := u) hk hh hv (by omega) (by omega) cm rm
    have live : (decide (C-10*s < 0) || decide (R-25*v*v*s < 0)) = false :=
      Bool.or_eq_false_iff.mpr
        ⟨decide_eq_false (Int.not_lt_of_ge budgets.1),
         decide_eq_false (Int.not_lt_of_ge budgets.2)⟩
    change (if C-10*s < 0 || R-25*v*v*s < 0 then true else
      f u s (C-10*s) (R-25*v*v*s) && probes k h v C R last f q) = true at ok
    rw [if_neg (Bool.eq_false_iff.mp live)] at ok
    have both := Bool.and_eq_true_iff.mp ok
    by_cases here : q = last-m.toNat
    · have eq : m = u := by omega
      rw [eq]
      exact both.1
    · exact ih (by omega) (by omega) both.2

theorem signs_member {k v e : Int} {f : Int → Bool}
    (ok : signs boolWalk (side k v (-1)) (side k v 1) f = true)
    (sign : e = -1 ∨ e = 1) (allowed : side k v e = true) : f e = true := by
  change ((if side k v (-1) then f (-1) else true) &&
    (if side k v 1 then f 1 else true)) = true at ok
  have both := Bool.and_eq_true_iff.mp ok
  rcases sign with rfl | rfl
  · have yes := both.1
    rw [if_pos allowed] at yes
    exact yes
  · have yes := both.2
    rw [if_pos allowed] at yes
    exact yes

-- Only the leaf varies. Both through and signs use just skip and join.
def visitWalk (accept : Row → Bool) : Walk Bool := ⟨true, Bool.and, fun _ x => x, accept⟩

theorem atV_to_h {accept : Row → Bool} {k M j0 b v h e : Int}
    (ok : atV (visitWalk accept) k M j0 b v = true)
    (sign : e = -1 ∨ e = 1) (allowed : side k v e = true) :
    let T := 20*b+25*gcd v 512*M*k
    let base := 319*v*M*M
    0 < T → 240*k*base < T*T → 1 ≤ h → h ≤ (T-1)/(60*k) →
    atH (visitWalk accept) k M j0 b v T base (side k v (-1)) (side k v 1) h = true := by
  intro T base pos disc low high
  have active : (side k v (-1) || side k v 1) = true := by
    apply Bool.or_eq_true_iff.mpr
    rcases sign with rfl | rfl
    · exact Or.inl allowed
    · exact Or.inr allowed
  have live : (decide (T ≤ 0) || decide (T*T ≤ 240*k*base)) = false :=
    Bool.or_eq_false_iff.mpr ⟨decide_eq_false (Int.not_le_of_gt pos),
                              decide_eq_false (Int.not_le_of_gt disc)⟩
  let neg := side k v (-1)
  let plus := side k v 1
  let empty := signs boolWalk neg plus (fun _ => true)
  change (if !(neg || plus) then true else empty &&
    (if T ≤ 0 || T*T ≤ 240*k*base then true else empty &&
      through boolWalk 1 ((T-1)/(60*k))
        (atH (visitWalk accept) k M j0 b v T base neg plus))) = true at ok
  have enabled : (!(neg || plus)) = false := by
    exact congrArg Bool.not active
  rw [if_neg (Bool.eq_false_iff.mp enabled)] at ok
  have inner := (Bool.and_eq_true_iff.mp ok).2
  rw [if_neg (Bool.eq_false_iff.mp live)] at inner
  exact through_member (Bool.and_eq_true_iff.mp inner).2 low high

theorem atH_to_sign {accept : Row → Bool} {k M j0 b v T base h e : Int}
    (ok : atH (visitWalk accept) k M j0 b v T base (side k v (-1)) (side k v 1) h = true)
    (sign : e = -1 ∨ e = 1) (allowed : side k v e = true) :
    let C := h*(T-60*k*h)-base-1
    let p := h*(B/M)
    let a := 6*k*h*h-2*h*b+32*M*M*v
    0 ≤ C → atSign (visitWalk accept) k e M j0 b v h C p a = true := by
  intro C p a cost
  change (if C < 0 then true else signs boolWalk (side k v (-1)) (side k v 1)
    (fun e => atSign (visitWalk accept) k e M j0 b v h C p a)) = true at ok
  rw [if_neg (Int.not_lt_of_ge cost)] at ok
  exact signs_member (e := e) (f := fun e => atSign (visitWalk accept) k e M j0 b v h C p a)
    ok sign allowed

theorem atSign_to_m {accept : Row → Bool} {k e M j0 b v h C p a m : Int}
    (ok : atSign (visitWalk accept) k e M j0 b v h C p a = true)
    (hk : 0 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1) :
    let H := p+e*(5*v)
    let Y := -a*H-2*v*h*b
    let D0 := 5*a+e*h*(2*b-5*k*h)
    let R := h*h*k*spread k e-5*v*v*D0
    let d := h*gcd h ((5*e-1)*(5*v))
    let s := k*m*(2*h+m)
    let cm := C-10*s
    let rm := R-25*v*v*s
    Y % k = 0 → p % k ≠ 0 → 0 ≤ R → 0 ≤ m →
    (e < 0 → m = 0) → (0 < e → m ≤ C/(20*k*h)) → 0 ≤ cm → 0 ≤ rm →
    atM (visitWalk accept) k e M j0 v h H D0 d Y m s cm rm = true := by
  intro H Y D0 R d s cm rm divisible translation spreadOK hm neg pos cost room
  let last := if e < 0 then 0 else (C/(20*k*h)).toNat + 1
  have bound : m.toNat ≤ last := by
    unfold last
    split
    · rename_i he
      rw [neg he]
      exact Nat.le_refl 0
    · have limit := pos (by omega)
      omega
  let f := atM (visitWalk accept) k e M j0 v h H D0 d Y
  change (if Y % k != 0 then true else if p % k == 0 then true else
    if R < 0 then true else probes k h v C R last f (last+1)) = true at ok
  rw [if_neg (Bool.eq_false_iff.mp (bne_eq_false_iff_eq.mpr divisible)),
      if_neg (Bool.eq_false_iff.mp (beq_eq_false_iff_ne.mpr translation)),
      if_neg (Int.not_lt_of_ge spreadOK)] at ok
  exact probes_member hk hh hv hm bound cost room (last+1) (Nat.le_refl _) (by omega) ok

theorem atM_to_i {accept : Row → Bool} {k e M j0 v h H D0 d Y m s cm rm i : Int}
    (ok : atM (visitWalk accept) k e M j0 v h H D0 d Y m s cm rm = true) :
    let Y0 := Y-s*H
    let l := (h+m)*H
    let I := 2*k*(h+m)
    Y0 % (2*k*gcd d l) = 0 → 0 ≤ i → i ≤ min (cm/(10*I)) (rm/(25*v*v*I)) →
    atI (visitWalk accept) k e M j0 v h H D0 d m s cm rm I Y0 l i = true := by
  intro Y0 l I modM low high
  change (if Y0 % (2*k*gcd d l) != 0 then true else
    through boolWalk 0 (min (cm/(10*I)) (rm/(25*v*v*I)))
      (atI (visitWalk accept) k e M j0 v h H D0 d m s cm rm I Y0 l)) = true at ok
  rw [if_neg (Bool.eq_false_iff.mp (bne_eq_false_iff_eq.mpr modM))] at ok
  exact through_member ok low high

theorem atI_to_t {accept : Row → Bool} {k e M j0 v h H D0 d m s cm rm I Y0 l i t : Int}
    (ok : atI (visitWalk accept) k e M j0 v h H D0 d m s cm rm I Y0 l i = true) :
    let y := Y0-2*k*l*i
    let top := min ((cm-10*I*i)/(100*k*h)) ((rm-25*v*v*I*i)/(25*v*v*(10-2*e)*k*h))
    y % (2*k*d) = 0 → 0 ≤ t → t ≤ top →
    atT (visitWalk accept) k e M j0 v h H D0 m s I i y t = true := by
  intro y top modI low high
  change (if y % (2*k*d) != 0 then true else through boolWalk 0 top
    (atT (visitWalk accept) k e M j0 v h H D0 m s I i y)) = true at ok
  rw [if_neg (Bool.eq_false_iff.mp (bne_eq_false_iff_eq.mpr modI))] at ok
  exact through_member ok low high

theorem atT_visit {accept : Row → Bool} {k e M j0 v h H D0 m s I i y t : Int}
    (ok : atT (visitWalk accept) k e M j0 v h H D0 m s I i y t = true) :
    let num := y-2*k*h*(5*H-5*v)*t
    let den := 2*k*h*h
    let D := D0 + 5*(s+I*i) + (10-2*e)*5*k*h*t
    let r : Row := ⟨k,e,M,j0-t,h,v,i,m,num/den,D⟩
    num % den = 0 → accept r = true := by
  intro num den D r divides
  change (if num % den != 0 then true else accept r) = true at ok
  rw [if_neg (Bool.eq_false_iff.mp (bne_eq_false_iff_eq.mpr divides))] at ok
  exact ok

theorem test_scaled {r : Row} (ok : test true false r = true) (keep : refine r = true) :
    0 ≤ scaled r := by
  unfold test at ok
  rw [keep] at ok
  exact of_decide_eq_true (p := 0 ≤ scaled r) ok

theorem atT_scaled {k e M j0 v h H D0 m s I i y t : Int}
    (ok : atT boolWalk k e M j0 v h H D0 m s I i y t = true) :
    let num := y-2*k*h*(5*H-5*v)*t
    let den := 2*k*h*h
    let D := D0 + 5*(s+I*i) + (10-2*e)*5*k*h*t
    let r : Row := ⟨k,e,M,j0-t,h,v,i,m,num/den,D⟩
    num % den = 0 → refine r = true → 0 ≤ scaled r := by
  intro num den D r divides keep
  exact test_scaled (atT_visit (accept := test true false) ok divides) keep

def jStart (k : Nat) : Int :=
  let M := mesh k
  (16*M*B+89*M/4)/(5*Int.ofNat k)

def offset (k : Nat) : Int := 5*Int.ofNat k*jStart k-16*mesh k*B

def candidate (k : Nat) (v h e m i t : Int) : Row :=
  let z := Int.ofNat k
  let M := mesh k
  let b := offset k
  let p := h*(B/M)
  let a := 6*z*h*h-2*h*b+32*M*M*v
  let H := p+e*(5*v)
  let Y := -a*H-2*v*h*b
  let D0 := 5*a+e*h*(2*b-5*z*h)
  let s := z*m*(2*h+m)
  let Y0 := Y-s*H
  let l := (h+m)*H
  let I := 2*z*(h+m)
  let y := Y0-2*z*l*i
  let num := y-2*z*h*(5*H-5*v)*t
  let den := 2*z*h*h
  let D := D0 + 5*(s+I*i) + (10-2*e)*5*z*h*t
  ⟨z,e,M,jStart k-t,h,v,i,m,num/den,D⟩

def Retained (k : Nat) (v h e m i t : Int) : Prop :=
  let z := Int.ofNat k
  let M := mesh k
  let b := offset k
  let T := 20*b+25*gcd v 512*M*z
  let base := 319*v*M*M
  let C := h*(T-60*z*h)-base-1
  let p := h*(B/M)
  let a := 6*z*h*h-2*h*b+32*M*M*v
  let H := p+e*(5*v)
  let Y := -a*H-2*v*h*b
  let D0 := 5*a+e*h*(2*b-5*z*h)
  let R := h*h*z*spread z e-5*v*v*D0
  let d := h*gcd h ((5*e-1)*(5*v))
  let s := z*m*(2*h+m)
  let cm := C-10*s
  let rm := R-25*v*v*s
  let Y0 := Y-s*H
  let l := (h+m)*H
  let I := 2*z*(h+m)
  let y := Y0-2*z*l*i
  let num := y-2*z*h*(5*H-5*v)*t
  let den := 2*z*h*h
  (e = -1 ∨ e = 1) ∧ side z v e = true ∧
  0 < T ∧ 240*z*base < T*T ∧ 1 ≤ h ∧ h ≤ (T-1)/(60*z) ∧ 0 ≤ C ∧
  Y % z = 0 ∧ p % z ≠ 0 ∧ 0 ≤ R ∧
  0 ≤ m ∧ (e < 0 → m = 0) ∧ (0 < e → m ≤ C/(20*z*h)) ∧ 0 ≤ cm ∧ 0 ≤ rm ∧
  Y0 % (2*z*gcd d l) = 0 ∧
  0 ≤ i ∧ i ≤ min (cm/(10*I)) (rm/(25*v*v*I)) ∧
  y % (2*z*d) = 0 ∧
  0 ≤ t ∧ t ≤ min ((cm-10*I*i)/(100*z*h)) ((rm-25*v*v*I*i)/(25*v*v*(10-2*e)*z*h)) ∧
  num % den = 0 ∧ refine (candidate k v h e m i t) = true

theorem atV_visit {accept : Row → Bool} {k : Nat} {v h e m i t : Int}
    (ok : atV (visitWalk accept) (Int.ofNat k) (mesh k) (jStart k) (offset k) v = true)
    (hv : 1 ≤ v) (guards : Retained k v h e m i t) :
    accept (candidate k v h e m i t) = true ∧ refine (candidate k v h e m i t) = true := by
  obtain ⟨sign, allowed, pos, disc, hh, htop, cost, modK, translation, spreadOK,
    hm, neg, bound, cm, rm, modM, ilow, ihigh, modI, tlow, thigh, divides, keep⟩ := guards
  have ho := atV_to_h (h := h) ok sign allowed pos disc hh htop
  have so := atH_to_sign ho sign allowed cost
  have mo := atSign_to_m (m := m) so (Int.natCast_nonneg k) hv hh sign
    modK translation spreadOK hm neg bound cm rm
  have io := atM_to_i (i := i) mo modM ilow ihigh
  have toK := atI_to_t (t := t) io modI tlow thigh
  exact ⟨atT_visit toK divides, keep⟩

theorem atV_member {k : Nat} {v h e m i t : Int}
    (ok : atV boolWalk (Int.ofNat k) (mesh k) (jStart k) (offset k) v = true)
    (hv : 1 ≤ v) (guards : Retained k v h e m i t) :
    0 ≤ scaled (candidate k v h e m i t) := by
  obtain ⟨pass, keep⟩ := atV_visit (accept := test true false) ok hv guards
  exact test_scaled pass keep

theorem visit_member {accept : Row → Bool} {k : Nat} {v h e m i t : Int}
    (ok : search (visitWalk accept) k = true)
    (low : 1 ≤ v) (high : v ≤ 1024 / Int.ofNat k)
    (guards : Retained k v h e m i t) :
    accept (candidate k v h e m i t) = true := by
  change through boolWalk 1 (1024 / Int.ofNat k)
    (atV (visitWalk accept) (Int.ofNat k) (mesh k) (jStart k) (offset k)) = true at ok
  exact (atV_visit (accept := accept) (through_member ok low high) low guards).1

theorem check_member {k : Nat} {v h e m i t : Int}
    (ok : check k true false = true)
    (low : 1 ≤ v) (high : v ≤ 1024 / Int.ofNat k)
    (guards : Retained k v h e m i t) :
    0 ≤ scaled (candidate k v h e m i t) := by
  change through boolWalk 1 (1024 / Int.ofNat k)
    (atV boolWalk (Int.ofNat k) (mesh k) (jStart k) (offset k)) = true at ok
  exact atV_member (through_member ok low high) low guards

theorem sliceV_member {k : Nat} {lo hi v h e m i t : Int}
    (ok : sliceV k lo hi = true)
    (low : 1 ≤ v) (high : v ≤ 1024 / Int.ofNat k) (left : lo ≤ v) (right : v ≤ hi)
    (guards : Retained k v h e m i t) :
    0 ≤ scaled (candidate k v h e m i t) := by
  change through boolWalk (max 1 lo) (min (1024 / Int.ofNat k) hi)
    (atV boolWalk (Int.ofNat k) (mesh k) (jStart k) (offset k)) = true at ok
  exact atV_member (through_member ok (Int.max_le.mpr ⟨low, left⟩)
    (Int.le_min.mpr ⟨high, right⟩)) low guards

end Direct
