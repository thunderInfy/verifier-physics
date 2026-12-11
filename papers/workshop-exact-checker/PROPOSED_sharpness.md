# Proposed replacement: "The bound 1/3 is ours, not a verdict" (sec:rusanov)

For review N6. This text replaces the paragraph that starts `\paragraph{The bound $1/3$ is ours, not a verdict.}`
in `main.tex` (section "One claim: Rusanov's scheme"). We did not edit `main.tex` here, because another worker is
editing it now. The source is `parametric/README.md`; the record is
`parametric/burgers-rusanov-monotone-sharp.record.json`.

## Replacement paragraph (LaTeX)

```latex
\paragraph{Every bound above $1/3$ fails, by a checked statement.} The checks above decide one bound each. The
claim that \emph{no} bound $c > 1/3$ keeps $H$ monotone is a statement about all of them, and we check it as one
claim, \code{monotonicity\_sharp}. A family of pairs written in closed form serves for every $c$ at once: with
$\lambda = 1$ and $a = (3c + 1)/6$, the states $(-a, a, -a) \le (-a, c, -a)$ lie in the CFL box of $c$, and
$H$ drops by $(c - 1/3)^2$ between them. The check decides the family exactly as polynomials in $t = c - 1/3$:
$\lambda > 0$, the order, the six box conditions, and $H(\text{after}) - H(\text{before}) = -t^2 < 0$, each for every
$t > 0$. Lean accepts the theorem
\[
  \forall c \in \mathbb{R},\ 1/3 < c \;\to\; \neg\,\bigl(\forall \lambda > 0,\ \code{MonotoneOn3}\
  (\lambda|u| \le c)\ H\bigr),
\]
with $H$ the spec's own update. That is the negated claim at every bound above $1/3$, with no upper end. So the
label is ``proven (Lean)''. With the \V{} at $c = 1/3$, this makes $1/3$ the sharp bound of our reading. The
family is ours (it comes from the partial $1 - 3c$ at $w_i = c$, $w_{i\pm1} = -c$), but neither the check nor Lean
trusts it. Tests evaluate it at 11 rational values of $c$, from $1/3 + 10^{-12}$ to $1000$, in the spec's $H$ and
in an independent one. Those are tests only.
```

## Numbers it cites (all from the record or the tests)

| What | Value | Where it comes from |
|---|---|---|
| range of c | every real c > 1/3, no upper end | statement of `s0_monotonicity_sharp` |
| witness | lam = 1, before (−a, a, −a), after (−a, c, −a), a = (3c+1)/6 | `parametric/burgers-rusanov-monotone-sharp.json` |
| decrease | H(after) − H(before) = −(c − 1/3)² = −t² | the row's `H(after) - H(before) in t`: `-t^2` |
| facts decided exactly | 11 (lam > 0, 3 order, 6 box, 1 decrease) | the row's facts list |
| Lean theorems accepted | 2 (`s0_monotonicity_sharp`, `s0_monotonicity_sharp_sqrt`) | the record, `lean.accepted` |
| axioms | propext, Classical.choice, Quot.sound | the record, `lean.axioms` |
| Lean time | about 90 s (lean-build, e2-standard-8) | the record run of 2026-12-11 |
| rational c tested | 11, from 1/3 + 10⁻¹² to 1000 | `tests/test_monotone_sharp.py` (`CS`) |
| guarantee | proven (Lean) | the record's row |

## Notes for whoever edits `main.tex`

- The workshop paper's `\rn{...}` keys are copied from the long paper's `numbers.tex` (`sync_numbers.py`, and
  `tests/test_workshop_exact_checker_numbers.py` forbids numbers typed into a macro by hand). So if these values
  are to be `\rn` keys, they need `paper_numbers.py` entries in `papers/scheme-claims` first. We added none. As
  written above, the paragraph types its numbers into prose and not into macros.
- `MonotoneOn3` may need a word of gloss in the text: "for all ordered pairs of states in the box, H is ordered".
- The sentence "a test checks this on the spec's own $H$ at the values it tries" goes. The partial 1 − 3c stays
  only as where the family came from.
- `tests/test_paper_numbers.py::test_sharpness_of_one_third_is_printed_as_our_derivation_not_as_a_verdict`
  asserts the long paper's (`papers/scheme-claims/main.tex`) current wording: "It did not certify that
  \emph{every} bound above $1/3$ fails" and "a derivation of ours, which no checker ran". Those sentences are
  now out of date too. If the long paper is reworded the same way, that test changes with it.
