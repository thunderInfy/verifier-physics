import ThreePoint

/-!
Written by research/bytes-to-order/check.py from the bytes of schemes/advection-lax-wendroff.json. Do not edit.

`bytes` is the file, 64 bytes to a row, each row one hexadecimal numeral with two digits per byte. `spec` is what the
script takes the bytes to say. It is not trusted: `reads` has the kernel run `readSpec` on the bytes and compare.
-/

namespace BytesToOrder
open BurgersGodunov.Spec

def bytes : Bytes := unpackAll [
  (64, 0x7b0a20226e616d65223a20224c61782d57656e64726f66662c206c696e65617220616476656374696f6e2061203d2031222c0a2022706465223a207b0a202022),
  (64, 0x666c7578223a2022612a75220a207d2c0a2022706172616d73223a207b0a20202261223a202231220a207d2c0a2022736368656d65223a207b0a2020226e756d),
  (64, 0x65726963616c5f666c7578223a2022612a28754c202b207552292f32202d20615e322a6c616d2a287552202d20754c292f32220a207d2c0a20226e616d65645f),
  (64, 0x636c61696d73223a205b0a202022636f6e73697374656e74222c0a202022636f6e736572766174697665222c0a202022636f6e7665726765735f6f726465725f),
  (64, 0x70222c0a202022636f6e73697374656e745f6f726465725f70222c0a202022766f6e5f6e65756d616e6e5f737461626c655f756e6465725f63666c222c0a2020),
  (64, 0x22737461626c655f666f725f736d616c6c5f63666c220a205d2c0a2022636c61696d73223a207b0a2020226f72646572223a207b0a20202022636f6d62696e65),
  (64, 0x64223a20320a20207d2c0a202022636f6e73697374656e745f6f72646572223a20322c0a202022766f6e5f6e65756d616e6e5f63666c223a205b0a202020222d),
  (64, 0x31222c0a2020202231220a20205d0a207d2c0a202274657374223a207b0a20202270726f626c656d223a207b0a202020226b696e64223a202261647665637469),
  (60, 0x6f6e2d73696e65222c0a202020227370656564223a20310a20207d2c0a20202254223a20302e32352c0a2020226c616d223a20302e350a207d0a7d0a)]

def spec : Spec where
  pdeTree := (.mul (.var 1) (.var 0))
  fluxTree := (.sub (.divNum (.mul (.var 2) (.add (.var 0) (.var 1))) 2) (.divNum (.mul (.mul (.pow (.var 2) 2) (.var 3)) (.sub (.var 1) (.var 0))) 2))
  a := 1
  order := 2

theorem byte_count : bytes.length = 572 := by decide +kernel

theorem reads : readSpec bytes = some spec := by decide +kernel

theorem speed : spec.a ≠ 0 := by decide +kernel

theorem pde_flux : ∀ u, spec.f u = spec.a * u := by
  intro u
  norm_num [spec, Spec.f, Expr.meaning]

theorem linear : spec.Linear := by
  intro lam l u r
  simp only [spec, Spec.step, Spec.F, Expr.meaning, reduceIte, OfNat.ofNat_ne_zero, OfNat.ofNat_ne_one, one_ne_zero]
  push_cast
  ring

/-- The moments agree at every `lam`, 0 included. -/
theorem moments (lam : ℝ) : ∀ j ≤ spec.order, spec.moment lam j = (-(spec.a*lam))^j := by
  intro j hj
  simp only [spec] at hj
  interval_cases j <;>
  · simp only [spec, Spec.moment, Spec.step, Spec.F, Expr.meaning, reduceIte, OfNat.ofNat_ne_zero, OfNat.ofNat_ne_one,
      one_ne_zero]
    push_cast
    ring

theorem has_order : Order spec spec.order := order_of_moments linear fun lam _ => moments lam

/-- **From the bytes to the order.** The bytes are read, the PDE is `u_t + a u_x = 0` with `a` not 0, and the scheme
is consistent of the order that the bytes claim. -/
theorem bytes_to_order :
    ∃ s, readSpec bytes = some s ∧ s.a ≠ 0 ∧ (∀ u, s.f u = s.a * u) ∧ Order s s.order :=
  ⟨spec, reads, speed, pde_flux, has_order⟩

/-- The statement can fail: the same spec does not have order 3. -/
theorem bytes_not_order_three : ∃ s, readSpec bytes = some s ∧ ¬ Order s 3 := by
  refine ⟨spec, reads, not_order_of_moment (lam := 1/2) (by norm_num) linear (by norm_num) ?_⟩
  simp only [spec, Spec.moment, Spec.step, Spec.F, Expr.meaning, reduceIte, OfNat.ofNat_ne_zero, OfNat.ofNat_ne_one,
    one_ne_zero]
  norm_num

#print axioms bytes_to_order
#print axioms bytes_not_order_three

end BytesToOrder
