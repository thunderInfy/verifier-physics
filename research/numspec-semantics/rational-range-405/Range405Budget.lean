namespace Direct

theorem screen_factors (h P v e : Int) :
    let H := h*P+e*(5*v)
    let d := h*gcd h ((5*e-1)*(5*v))
    d ∣ h*h ∧ d ∣ h*(5*H-5*v) := by
  intro H d
  have left : gcd h ((5*e-1)*(5*v)) ∣ h := Int.gcd_dvd_left _ _
  have right : gcd h ((5*e-1)*(5*v)) ∣ (5*e-1)*(5*v) := Int.gcd_dvd_right _ _
  have splitH : 5*H-5*v = 5*(h*P)+(5*e-1)*(5*v) := by
    unfold H
    ring
  rw [splitH]
  exact ⟨Int.mul_dvd_mul_left h left, Int.mul_dvd_mul_left h
    (Int.dvd_add (Int.dvd_mul_of_dvd_right (Int.dvd_mul_of_dvd_left left)) right)⟩

theorem row_screens {z h w d Y m H l i t X : Int}
    (hz : 0 < z) (hh : 0 < h) (ds : d ∣ h*h) (dw : d ∣ h*w)
    (row : 2*z*h*h*X = Y-z*m*(2*h+m)*H-2*z*l*i-2*z*h*w*t) :
    let Y0 := Y-z*m*(2*h+m)*H
    let y := Y0-2*z*l*i
    let num := y-2*z*h*w*t
    let den := 2*z*h*h
    Y % z = 0 ∧ Y0 % (2*z*gcd d l) = 0 ∧ y % (2*z*d) = 0 ∧
      num % den = 0 ∧ num/den = X := by
  intro Y0 y num den
  have yd : 2*z*d ∣ y := by
    have yEq : y = 2*z*h*h*X + 2*z*h*w*t :=
      (sub_eq_iff_eq_add.mp row.symm)
    rw [yEq, Int.mul_assoc (2*z) h h, Int.mul_assoc (2*z) h w]
    exact Int.dvd_add (Int.dvd_mul_of_dvd_left (Int.mul_dvd_mul_left _ ds))
      (Int.dvd_mul_of_dvd_left (Int.mul_dvd_mul_left _ dw))
  have md : 2*z*gcd d l ∣ Y0 := by
    have ml : gcd d l ∣ d := Int.gcd_dvd_left _ _
    have mr : gcd d l ∣ l := Int.gcd_dvd_right _ _
    have y0Eq : Y0 = y+2*z*l*i := (Int.sub_add_cancel Y0 _).symm
    rw [y0Eq]
    exact Int.dvd_add (Int.dvd_trans (Int.mul_dvd_mul_left _ ml) yd)
      (Int.dvd_mul_of_dvd_left (Int.mul_dvd_mul_left _ mr))
  have zd : z ∣ Y := by
    have yEq : Y = Y0+z*m*(2*h+m)*H := (Int.sub_add_cancel Y _).symm
    rw [yEq]
    exact Int.dvd_add
      (Int.dvd_trans (Int.dvd_mul_of_dvd_left (Int.dvd_mul_left 2 z)) md)
      (Int.dvd_mul_of_dvd_left (Int.dvd_mul_of_dvd_left (Int.dvd_mul_right z m)))
  have denPos : 0 < den := Int.mul_pos (Int.mul_pos (Int.mul_pos (by decide) hz) hh) hh
  have eq : num = den*X := row.symm
  refine ⟨Int.emod_eq_zero_of_dvd zd, Int.emod_eq_zero_of_dvd md,
    Int.emod_eq_zero_of_dvd yd, Int.emod_eq_zero_of_dvd ⟨X, eq⟩, ?_⟩
  rw [eq]
  exact Int.mul_ediv_cancel_left X (ne_of_gt denPos)

-- Each budget pays a fixed charge and then two nonnegative variable charges.
theorem budget_limits {A f u w i t : Int}
    (hf : 0 ≤ f) (hu : 0 < u) (hw : 0 < w) (hi : 0 ≤ i) (ht : 0 ≤ t)
    (bound : f+u*i+w*t ≤ A) :
    0 ≤ A ∧ 0 ≤ A-f ∧ i ≤ (A-f)/u ∧ t ≤ (A-f-u*i)/w := by
  have ui := Int.mul_nonneg (Int.le_of_lt hu) hi
  have wt := Int.mul_nonneg (Int.le_of_lt hw) ht
  refine ⟨by omega, by omega, (Int.le_ediv_iff_mul_le hu).mpr ?_,
    (Int.le_ediv_iff_mul_le hw).mpr ?_⟩
  · rw [Int.mul_comm i u]
    omega
  · rw [Int.mul_comm t w]
    omega

theorem height_limits {z h T base : Int}
    (hz : 0 < z) (hh : 0 < h) (hb : 0 ≤ base)
    (cost : 0 ≤ h*(T-60*z*h)-base-1) :
    0 < T ∧ 240*z*base < T*T ∧ h ≤ (T-1)/(60*z) := by
  have strict : base < h*(T-60*z*h) := by omega
  have gap : 0 < T-60*z*h :=
    Int.pos_of_mul_pos_right (Int.lt_of_le_of_lt hb strict) hh
  have hz60 : 0 < 60*z := Int.mul_pos (by decide) hz
  have pos := Int.mul_pos hz60 hh
  refine ⟨by omega, ?_, (Int.le_ediv_iff_mul_le hz60).mpr ?_⟩
  · calc
      240*z*base < 240*z*(h*(T-60*z*h)) :=
        Int.mul_lt_mul_of_pos_left strict (Int.mul_pos (by decide) hz)
      _ ≤ 240*z*(h*(T-60*z*h)) + (T-120*z*h)^2 :=
        le_add_of_nonneg_right (sq_nonneg _)
      _ = T*T := by ring
  · rw [Int.mul_comm h (60*z)]
    omega

theorem probe_limit {z h C m : Int}
    (hz : 0 < z) (hh : 0 < h) (cm : 0 ≤ C-10*(z*m*(2*h+m))) :
    m ≤ C/(20*z*h) := by
  apply (Int.le_ediv_iff_mul_le (Int.mul_pos (Int.mul_pos (by decide) hz) hh)).mpr
  calc
    m*(20*z*h) ≤ m*(20*z*h)+10*z*m^2 :=
      le_add_of_nonneg_right (Int.mul_nonneg
        (Int.mul_nonneg (by decide) (Int.le_of_lt hz)) (sq_nonneg _))
    _ = 10*(z*m*(2*h+m)) := by ring
    _ ≤ C := by omega

theorem charge_limits {z h v e m i t T base R : Int}
    (hz : 0 < z) (hh : 0 < h) (hv : 0 < v) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (hi : 0 ≤ i) (ht : 0 ≤ t) :
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    let C := h*(T-60*z*h)-base-1
    let cm := C-10*s
    let rm := R-25*v*v*s
    base+10*s+10*I*i+100*z*h*t < h*(T-60*z*h) →
    25*v*v*(s+I*i+(10-2*e)*z*h*t) ≤ R →
    0 ≤ C ∧ 0 ≤ R ∧ m ≤ C/(20*z*h) ∧ 0 ≤ cm ∧ 0 ≤ rm ∧
    i ≤ min (cm/(10*I)) (rm/(25*v*v*I)) ∧
    t ≤ min ((cm-10*I*i)/(100*z*h)) ((rm-25*v*v*I*i)/(25*v*v*(10-2*e)*z*h)) := by
  intro s I C cm rm cost radius
  have hs : 0 ≤ s := Int.mul_nonneg (Int.mul_nonneg (Int.le_of_lt hz) hm) (by omega)
  have hI : 0 < I := Int.mul_pos (Int.mul_pos (by decide) hz) (by omega)
  have hw : 0 < 25*v*v := Int.mul_pos (Int.mul_pos (by decide) hv) hv
  have he : 0 < 10-2*e := by omega
  have cc : 10*s+10*I*i+100*z*h*t ≤ C := by omega
  have rr : 25*v*v*s+25*v*v*I*i+25*v*v*(10-2*e)*z*h*t ≤ R := by
    calc
      _ = 25*v*v*(s+I*i+(10-2*e)*z*h*t) := by ring
      _ ≤ R := radius
  obtain ⟨c0, c1, ci, ct⟩ := budget_limits (f := 10*s) (u := 10*I) (w := 100*z*h)
    (Int.mul_nonneg (by decide) hs)
    (Int.mul_pos (by decide) hI) (Int.mul_pos (Int.mul_pos (by decide) hz) hh) hi ht cc
  obtain ⟨r0, r1, ri, rt⟩ := budget_limits (Int.mul_nonneg (Int.le_of_lt hw) hs)
    (Int.mul_pos hw hI) (Int.mul_pos (Int.mul_pos (Int.mul_pos hw he) hz) hh) hi ht rr
  exact ⟨c0, r0, probe_limit hz hh c1, c1, r1, Int.le_min.mpr ⟨ci, ri⟩,
    Int.le_min.mpr ⟨ct, rt⟩⟩

theorem retained_of_bounds {k : Nat} {v h e m i t X : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i) (ht : 0 ≤ t) :
    let z := Int.ofNat k
    let M := mesh k
    let b := offset k
    let T := 20*b+25*gcd v 512*M*z
    let base := 319*v*M*M
    let p := h*(B/M)
    let a := 6*z*h*h-2*h*b+32*M*M*v
    let H := p+e*(5*v)
    let Y := -a*H-2*v*h*b
    let D0 := 5*a+e*h*(2*b-5*z*h)
    let R := h*h*z*spread z e-5*v*v*D0
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    let l := (h+m)*H
    let r : Row := ⟨z,e,M,jStart k-t,h,v,i,m,X,D0+5*(s+I*i)+(10-2*e)*5*z*h*t⟩
    side z v e = true → p % z ≠ 0 →
    2*z*h*h*X = Y-s*H-2*z*l*i-2*z*h*(5*H-5*v)*t →
    base+10*s+10*I*i+100*z*h*t < h*(T-60*z*h) →
    25*v*v*(s+I*i+(10-2*e)*z*h*t) ≤ R →
    refine r = true →
    Retained k v h e m i t ∧ candidate k v h e m i t = r := by
  intro z M b T base p a H Y D0 R s I l r allowed translation row cost radius keep
  have hz : 0 < z := by
    change (0 : Int) < (k : Int)
    omega
  have hv' : 0 < v := by omega
  have hh' : 0 < h := by omega
  have hb : 0 ≤ base := by
    change 0 ≤ 319*v*M*M
    rw [Int.mul_assoc (319*v) M M]
    exact Int.mul_nonneg (Int.mul_nonneg (by decide) (Int.le_of_lt hv')) (mul_self_nonneg M)
  obtain ⟨c0, r0, mb, cm, rm, ib, tb⟩ :=
    charge_limits (T := T) (base := base) (R := R) hz hh' hv' sign hm hi ht cost radius
  obtain ⟨pos, disc, hbnd⟩ := height_limits (T := T) hz hh' hb c0
  obtain ⟨ds, dw⟩ := screen_factors h (B/M) v e
  obtain ⟨mz, mm, mi, mn, quotient⟩ :=
    row_screens (Y := Y) (H := H) (m := m) (l := l) (i := i) (t := t) (X := X)
      hz hh' ds dw row
  have literal : candidate k v h e m i t = r :=
    congrArg (fun x : Int => (⟨z,e,M,jStart k-t,h,v,i,m,x,
      D0+5*(s+I*i)+(10-2*e)*5*z*h*t⟩ : Row)) quotient
  have negative : e < 0 → m = 0 := by
    intro he
    exact neg (by omega)
  exact ⟨⟨sign, allowed, pos, disc, hh, hbnd, c0, mz, translation, r0, hm, negative,
    fun _ => mb, cm, rm, mm, hi, ib, mi, ht, tb, mn, (congrArg refine literal).trans keep⟩,
    literal⟩

theorem scaled_of_bounds {k : Nat} {v h e m i t X : Int}
    (hk : 3 ≤ k) (hv : 1 ≤ v) (hh : 1 ≤ h) (sign : e = -1 ∨ e = 1)
    (hm : 0 ≤ m) (neg : e = -1 → m = 0) (hi : 0 ≤ i) (ht : 0 ≤ t)
    (high : v ≤ 1024 / Int.ofNat k) (ok : check k true false = true) :
    let z := Int.ofNat k
    let M := mesh k
    let b := offset k
    let T := 20*b+25*gcd v 512*M*z
    let base := 319*v*M*M
    let p := h*(B/M)
    let a := 6*z*h*h-2*h*b+32*M*M*v
    let H := p+e*(5*v)
    let Y := -a*H-2*v*h*b
    let D0 := 5*a+e*h*(2*b-5*z*h)
    let R := h*h*z*spread z e-5*v*v*D0
    let s := z*m*(2*h+m)
    let I := 2*z*(h+m)
    let l := (h+m)*H
    let r : Row := ⟨z,e,M,jStart k-t,h,v,i,m,X,D0+5*(s+I*i)+(10-2*e)*5*z*h*t⟩
    side z v e = true → p % z ≠ 0 →
    2*z*h*h*X = Y-s*H-2*z*l*i-2*z*h*(5*H-5*v)*t →
    base+10*s+10*I*i+100*z*h*t < h*(T-60*z*h) →
    25*v*v*(s+I*i+(10-2*e)*z*h*t) ≤ R →
    refine r = true →
    0 ≤ scaled r := by
  intro z M b T base p a H Y D0 R s I l r allowed translation row cost radius keep
  obtain ⟨guards, literal⟩ := retained_of_bounds (X := X) hk hv hh sign hm neg hi ht
    allowed translation row cost radius keep
  have result := check_member ok hv high guards
  rw [literal] at result
  exact result

end Direct
