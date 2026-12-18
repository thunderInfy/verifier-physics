# Rational refutations of real monotonicity

[Checker.lean](Checker.lean) models `monotone_under_cfl` for scalar Burgers
(`f(u) = u²/2`). A claim supplies a two-state flux tree and a rational bound
`c`. The only nodes are rational literals, left and right slots, addition,
subtraction, multiplication, square, rational scaling, absolute value and
maximum. The divisions by 4 and 2 in [local.json](../../papers/sclit-2027/local.json)
become scales. There is no general division or variable beyond the two slots.

For every real λ > 0 and componentwise ordered real triples u ≤ v, each
coordinate x of **both** triples must satisfy λ |x| ≤ c. The claim requires
H(u) ≤ H(v), where H(a,b,d) = b − λ (F(b,d) − F(a,b)). Each call recomputes
both fluxes, including their speeds.

`check` takes just the claim and rational data (λ,u,v). The types enforce
triple arity and exclude missing fields. `eval_cast` proves
preservation by induction on the tree. `H_cast` lifts it to the update.
`check_iff` identifies acceptance with a strict real violation at those
points, including all domain and order checks. Thus `NumSpec.sound` proves
`check s w = true → ¬ s.holds`. Acceptance itself exhibits a nonempty domain.
Rejection says nothing about other witnesses or the truth of the claim.

## Replay

Run in Bash from `lean/` with the pinned Lean and a populated Mathlib cache.
The second invocation includes the unchanged independent definitions in a
noncomputable section for their real arithmetic. `Bridge.lean` is a suffix
for this combined input.

```bash
set -o pipefail
printf -v paths '%s:' .lake/packages/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
dir=../research/numspec-semantics
lean -j1 "$dir/Checker.lean"
cat "$dir/Checker.lean" <(echo 'noncomputable section') \
    ../research/next-paper/independent-target/full/target.lean \
    "$dir/Bridge.lean" | lean -j1 --stdin
```

## Checked results and limits

* At c = 1/2 and λ = 1, raising the center from 2/5 to 1/2 with both
  neighbors at −2/5 lowers H from 2/25 to 1/20. Kernel reduction accepts
  this pair and rejects it at 1/3, with reversed slots, or with speed fixed
  at 2/5. Further checks cover λ = 2 with and without rescaling, nonpositive
  λ, either triple outside the box, wrong order and equality of outputs.
* [Bridge.lean](Bridge.lean) proves equality of fluxes and updates and
  equivalence to the independent monotonicity formula at every real bound.
  It relates the quantified statement to `target_i` and refutes the independent
  formula at 1/2. This proves neither monotonicity at 1/3 nor failure for
  every λ > 0 at every c > 1/3.
* Lean 4.30.0-rc1 checked both runs. All six `#print axioms` reports list
  only `propext`, `Classical.choice` and `Quot.sound`.

Trust the Lean kernel, the pinned library artifacts and the stated axioms.
The choice of template, Burgers CFL interpretation and transcription from
text to the typed tree are manual. There is no verified JSON parser, link
to the production checker, full-language correctness or completeness result.
A next step is to check the translation from a restricted input format.
