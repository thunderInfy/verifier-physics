namespace Direct

private theorem visit_if {p : Prop} [Decidable p] {a b c d : Bool}
    (yes : a = true → b = true) (no : c = true → d = true) :
    (if p then a else c) = true → (if p then b else d) = true := by
  by_cases hp : p
  · simpa only [if_pos hp] using yes
  · simpa only [if_neg hp] using no

private theorem visit_join {a b c d : Bool}
    (left : a = true → b = true) (right : c = true → d = true) :
    (a && c) = true → (b && d) = true := by
  intro ok
  obtain ⟨hl, hr⟩ := Bool.and_eq_true_iff.mp ok
  exact Bool.and_eq_true_iff.mpr ⟨left hl, right hr⟩

private theorem visit_rec {u v : Nat → Bool → Bool} {n : Nat}
    (step : ∀ j x y, (x = true → y = true) → u j x = true → v j y = true) :
    Nat.rec (motive := fun _ => Bool) true u n = true →
    Nat.rec (motive := fun _ => Bool) true v n = true := by
  induction n with
  | zero => exact id
  | succ j ih => exact step j _ _ ih

private theorem visit_through (f g : Row → Bool) {lo hi : Int} {u v : Int → Bool}
    (point : ∀ i, u i = true → v i = true) :
    through (visitWalk f) lo hi u = true → through (visitWalk g) lo hi v = true := by
  dsimp only [through, visitWalk]
  refine visit_rec ?_
  intro j x y rest
  exact visit_join (point _) rest

private theorem visit_signs (f g : Row → Bool) {neg pos : Bool} {u v : Int → Bool}
    (point : ∀ e, u e = true → v e = true) :
    signs (visitWalk f) neg pos u = true → signs (visitWalk g) neg pos v = true := by
  dsimp only [signs, visitWalk]
  exact visit_join (visit_if (point (-1)) id) (visit_if (point 1) id)

-- At each level the marks reduce to identities and skip reduces to true.
variable {f g : Row → Bool}

private theorem visit_atT (leaf : ∀ r, f r = true → g r = true)
    {k e M j0 v h H D0 m s I i y t : Int} :
    atT (visitWalk f) k e M j0 v h H D0 m s I i y t = true →
    atT (visitWalk g) k e M j0 v h H D0 m s I i y t = true := by
  dsimp only [atT, visitWalk]
  exact visit_if id (leaf _)

private theorem visit_atI (leaf : ∀ r, f r = true → g r = true)
    {k e M j0 v h H D0 d m s cm rm I Y0 l i : Int} :
    atI (visitWalk f) k e M j0 v h H D0 d m s cm rm I Y0 l i = true →
    atI (visitWalk g) k e M j0 v h H D0 d m s cm rm I Y0 l i = true := by
  dsimp only [atI, visitWalk]
  refine visit_if id (visit_through f g ?_)
  intro t
  exact visit_atT leaf

private theorem visit_atM (leaf : ∀ r, f r = true → g r = true)
    {k e M j0 v h H D0 d Y m s cm rm : Int} :
    atM (visitWalk f) k e M j0 v h H D0 d Y m s cm rm = true →
    atM (visitWalk g) k e M j0 v h H D0 d Y m s cm rm = true := by
  dsimp only [atM, visitWalk]
  refine visit_if id (visit_through f g ?_)
  intro i
  exact visit_atI leaf

private theorem visit_atSign (leaf : ∀ r, f r = true → g r = true)
    {k e M j0 b v h C p a : Int} :
    atSign (visitWalk f) k e M j0 b v h C p a = true →
    atSign (visitWalk g) k e M j0 b v h C p a = true := by
  let H := p+e*(5*v)
  let Y := -a*H-2*v*h*b
  let D0 := 5*a+e*h*(2*b-5*k*h)
  let R := h*h*k*spread k e-5*v*v*D0
  let d := h*gcd h ((5*e-1)*(5*v))
  let last := if e < 0 then 0 else (C/(20*k*h)).toNat + 1
  let run := fun (accept : Row → Bool) =>
    probes k h v C R last (atM (visitWalk accept) k e M j0 v h H D0 d Y)
  have loop (q : Nat) : run f q = true → run g q = true := by
    unfold run probes
    refine visit_rec ?_
    intro j x y rest
    -- A failed budget discards both accumulators.
    refine visit_if id (visit_join ?_ rest)
    exact visit_atM leaf
  change (if Y % k != 0 then true else if p % k == 0 then true else
    if R < 0 then true else run f (last+1)) = true →
    (if Y % k != 0 then true else if p % k == 0 then true else
    if R < 0 then true else run g (last+1)) = true
  exact visit_if id (visit_if id (visit_if id (loop (last+1))))

private theorem visit_atH (leaf : ∀ r, f r = true → g r = true)
    {k M j0 b v T base : Int} {neg pos : Bool} {h : Int} :
    atH (visitWalk f) k M j0 b v T base neg pos h = true →
    atH (visitWalk g) k M j0 b v T base neg pos h = true := by
  dsimp only [atH, visitWalk]
  refine visit_if id (visit_signs f g ?_)
  intro e
  exact visit_atSign leaf

private theorem visit_atV (leaf : ∀ r, f r = true → g r = true)
    {k M j0 b v : Int} :
    atV (visitWalk f) k M j0 b v = true → atV (visitWalk g) k M j0 b v = true := by
  dsimp only [atV, visitWalk]
  refine visit_if id (visit_join (visit_signs f g ?_) ?_)
  · intro e
    exact id
  refine visit_if id (visit_join (visit_signs f g ?_) (visit_through f g ?_))
  · intro e
    exact id
  intro h
  exact visit_atH leaf

theorem search_visit_mono (k : Nat) (leaf : ∀ r, f r = true → g r = true) :
    search (visitWalk f) k = true → search (visitWalk g) k = true := by
  dsimp only [search, visitWalk]
  refine visit_through f g ?_
  intro v
  exact visit_atV leaf

theorem tailAccept_test (r : Row) (ok : tailAccept r = true) : test true false r = true := by
  unfold test
  cases keep : refine r with
  | false => rfl
  | true =>
    have nonneg : 0 ≤ scaled r := by
      unfold scaled
      rw [err_eq, err_eq]
      exact tailAccept_member (p := 405) ok keep (by decide) (by decide)
        (fun eq => False.elim ((by decide : (405 : Nat) ≠ 406) eq))
    exact decide_eq_true nonneg

theorem check_closed {k : Nat} (kl : 3 ≤ k) (ku : k ≤ 1024)
    (step : k % 2 = 1 ∨ k = 4) : check k true false = true := by
  exact search_visit_mono (f := tailAccept) (g := test true false) k tailAccept_test
    (tailCheck_closed kl ku step)

end Direct
