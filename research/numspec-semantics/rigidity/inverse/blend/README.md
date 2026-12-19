# Sharp CFL for real Rusanov blends

[Blend.lean](Blend.lean) works in `NumSpec.Rigidity.Blend`. The endpoints
`L` and `G` evaluate `Paper.localFlux` and the [inverse solver](../README.md)
candidate at observations `(3/4, 3/4, −1/2)`, respectively. `G_eq_joint`
uses `Inverse.eval_compile` to identify the latter with
`Joint.flux 1 (1/2) (1/2) 1`. For every real α set

```text
F α = (1 − α)L + αG
radius α = 1/(3 − α)   if 0 ≤ α ≤ 1
           0           otherwise
```

`consistent` gives the diagonal value p²/2. By `same_sign`, G = L for
pq ≥ 0. On opposite signs, `mixed` gives G − L = −sign(p)m(M − m)/2
where m and M are the smaller and larger absolute states. Thus
`agreement` covers both axes and both diagonals at every scale, including
all eight nonzero pairs in {−1, 0, 1}².

## Monotonicity

For c ≥ 0, `underCFL_iff` proves `UnderCFL (F α) c ↔ c ≤ radius α`.
Already for **each** λ > 0, `step_iff` gives the same equivalence for
`Step α λ c`. This compares `Rigidity.update` on all ordered triples
with λ|state| ≤ c in both triples. At c = 0 the box is a singleton.

For α in [0, 1], put k = 3 − α. Combine the certified endpoint updates
at step ratios λk/3 and λk/2 using weights 3(1 − α)/k and 2α/k. The boxes
fit the respective bounds 1/3 and 1/2. Conversely, raising the center
from x to b with both neighbors −x, for 0 ≤ x ≤ b, changes the update by

```text
(b − x)(1 − λ(b + (2 − α)x)).
```

By `center_change` this is negative above the bound for b = c/λ and
x halfway between 1/(λk) and b. Outside [0, 1] a single neighbor move
breaks monotonicity in every positive box, on the left for α < 0 and
on the right for α > 1.

## The paper pair

`paper_inputs` and `paper_box` identify the ordered inputs from
`Paper.witness` via `toReal` at λ = 1 and c = 1/2. The outputs follow
from `paper_values` and `optimizer_values`.

| Triple | Blend update | Optimizer (α = 1) |
| --- | ---: | ---: |
| (−2/5, 2/5, −2/5) | 2/25 | 2/25 |
| (−2/5, 1/2, −2/5) | 1/20 + α/25 | 9/100 |

`paper_transition` gives a strict drop exactly for α < 3/4 and equality
exactly at 3/4. At that transition the sharp radius is only 4/9.
Throughout [3/4, 1), this pair passes while the same box still fails
at λ = 1 (`paper_gap`). Only α = 1 attains 1/2. By `frozen_control`, the separate flux
with speed frozen at 2/5 gives 7/50 on the second triple and differs
from every blend at (1, 0).

These results concern real three-point updates. They make no claim about
numerical accuracy, parsing files or generating certificates for arbitrary
real coefficients.

## Offline replay

From the repository root with the pinned toolchain and prebuilt libraries, run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rigidity/inverse/blend/replay.py
```

[replay.py](replay.py) uses `lean/.lake/packages/*/.lake/build/lib/lean`
by default or absolute library directories in `LEAN_PATH`. It extends the
parent assembly in memory and runs `lean -j1 -DwarningAsError=true --stdin`
once. Each inherited and new theorem report is checked by name exactly once,
allowing only `propext`, `Classical.choice` and `Quot.sound`.
