# Sharp CFL radius for the submitted bytes

For all real λ > 0 and c ≥ 0 the three-point update is monotone on the
signed CFL box exactly when c ≤ R. The [submitted file](../../../papers/sclit-2027/local.json)
has **R = 1/3**, so its proposed 1/2 fails. Appending
`+(uL+abs(uL))*(uL-uR)/8` to the expression gives **R = 4/15**.
This second input is a synthetic asymmetric flux. Both use the same
display name, which has no mathematical role.

## Replay

From the repository root in Bash, use the pinned [Lean 4.30.0-rc1](../../../lean/lean-toolchain)
and an existing matching build. Set `packages` to its absolute packages
directory. No build or download is needed.

```bash
packages="${packages:-$PWD/lean/.lake/packages}"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
uv run --offline --no-project --no-cache python -B research/numspec-semantics/file/check_file.py
uv run --offline --no-project --no-cache python -B -O research/numspec-semantics/file/test_file.py -v
```

[The driver](check_file.py) reads one binary snapshot. It derives the
synthetic bytes in memory. For each input it deletes `claims.monotone_cfl`
from the decoded object before [search](../../numspec-sharp/infer.py)
and [verification](../../numspec-sharp/verify.py), then takes the same
symmetric step around the interior point as [ray discovery](../rays/check_rays.py).
Only decimal integers enter [fixed slots](Data.lean.in) for the two byte
lists and ten rational numbers per input (radius and three triples).
One `lean -j1 -DwarningAsError=true --stdin` run from `lean/` checks both
instances. The driver requires the exact axiom reports. Only `propext`,
`Classical.choice` and `Quot.sound` occur.

## What acceptance proves

[File.lean](File.lean) defines the byte language by fixed ASCII text on
either side of a single [grammar](../text/README.md) expression, including
the exact indentation and final LF. `NumSpec.File.check` compares the
whole file as naturals before decoding the expression. It requires printable
ASCII without quotes or backslashes, a complete parse and equality of the
original expression numbers with the derivation's spelling.

`NumSpec.File.sound` takes just `check bytes word d = true` and returns a
typed derivation with all those equalities and the fixed-step equivalence.
The update evaluates `Tree.meaning` at both interfaces. `Tree.correct`
connects it to the compiled tree passed to [sector and ray certification](../sectors/Sharp.lean).
`Sectors.step_iff` gives sharpness with computed slopes. The named claim
holds iff 1/2 ≤ d.radius.

[Instances.lean](Instances.lean) also pins the submitted spelling, including
redundant punctuation. Lean identifies the computed translation with
`Paper.localFlux` by reduction. The [bridge](../Bridge.lean) transports the
fixed-step equivalence to the [independent update](../../next-paper/independent-target/full/target.lean).
Identifying the discovered radius yields both targets, including a strict
decrease for every larger c at each positive λ. The prior calibration
examples in the dependencies supply no premises.

[Controls](Controls.lean) exercise changed fields, escaping, added or
duplicate keys, trailing bytes, mismatched, regrouped and malformed
expressions and invalid certificates. [Tests](test_file.py) also check
snapshot use, numeric transport and report validation, and require a real
failed Lean acceptance proof for a changed claim and a wrong radius.

Trust file selection, raw I/O, faithful transport and execution, the fixed
semantics, Lean kernel and pinned dependencies. The search only proposes
data. There is no proof of optimizer correctness, general JSON or Python
parser equivalence, grammar completeness or correspondence with human intent.
