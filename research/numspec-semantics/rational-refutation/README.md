# Compact physical refutations for local Rusanov

For each raw argument `arg` and fixed rational `c`, [Refutation.lean](Refutation.lean)
proves that a compact file can pass the physical witness check exactly when
[the proposal decoder](../rational-proposal/Proposal.lean) returns `some c`
and `1/3 < c`. The argument must spell a reduced positive ASCII fraction
with at most 32 digits per component. A malformed argument has no such file.

* `diagnosePair_refutation_iff` asks for some file, declared depth, tag and
  call count with a [diagnosis](../rational-diagnosis/Diagnosis.lean) at
  `c` whose tag differs from `invalidWitness`.
* `diagnosePair_refutation_iff_not_holds` replaces the inequality with
  failure of the real local Rusanov claim by
  [the sharp bound](../rational-gap/Gap.lean).
* `refutation_without_acceptance_iff` also rules out every accepted file
  at the same `arg` and `c`. By [the acceptance theorem](../rational-roundtrip/Roundtrip.lean)
  this occurs exactly for decoded proposals with `1/3 < c ≤ 8/23`.

## One witness for every allowed declaration

Set `M = 10^32 − 1`, `z = (M − 1)/M` and the step ratio to `c`. The ordered
triples `u = (z, −1, z)` and `v = (z, −z, z)` satisfy the CFL bounds since
`0 < z < 1`. Evaluating the [local flux](../Checker.lean) gives

```text
H(u) − H(v) = (1 − z) ((1 + 2z)c − 1).
```

For `c = p/q > 1/3`, the integer `3p − q` is at least one. Since `q ≤ M`,
we get `3c ≥ 1 + 1/M`. The lower bound is strict enough because

```text
(1 + 2z)(1 + 1/M) = (3 − 2/M)(1 + 1/M) = 3 + (M − 2)/M² > 3.
```

Both factors in the drop are positive. This argument uses the proposal
denominator cap and is independent of the depth table.

`refutationBytes c N` uses the [canonical encoding](../rational-canonical/Canonical.lean).
All seven fractions fit 32 digits per component, including the step ratio
which has a 33-digit allowance. Counting a possible sign and punctuation
gives at most 68 bytes per fraction and 208 per triple. Two depth digits,
the ratio, two triples and six outer punctuation and LF bytes total at most
492 bytes, within the [4096-byte limit](../rational-compact/Compact.lean).

The kernel checks that the [witness depth](../rational-certificate/Certificate.lean)
exceeds 64. For every decoded `c > 1/3` and every `1 ≤ N ≤ 64`,
`diagnosePair_refutationBytes` proves the exact result
`some (c, N, .wrongDepth, 1)`. The [checker](../rational-center-validation/CenterValidation.lean)
rejects the depth after one physical check and skips the predecessor search.
These bytes never certify a first failing prefix. Above `8/23` a different
file can do so. The construction needs no discovery or enumeration at the
witness depth.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-refutation/replay.py
```

[The driver](replay.py) extends the [combined replay](../rational-ambiguity/distinguish.py)
once, checking 425 ordered axiom reports and 212 evaluations. It requires a
successful exit, empty standard error and an exact output match. The five
new raw runs compare the full diagnosis with the expected result.

| Raw argument | Declared depth | Tag | Calls |
| --- | --- | --- | --- |
| `1/3` | 64 | `invalidWitness` | 1 |
| `33333333333333333333333333333333/99999999999999999999999999999998` | 64 | `wrongDepth` | 1 |
| `8/23` | 64 | `wrongDepth` | 1 |
| `1/2` | 1 | `wrongDepth` | 1 |
| `01/2` | 1 | no diagnosis | — |

The malformed argument uses the same bytes as the half proposal. In the
32-digit case `3p − q = 1`. A sixth evaluation compares the actual Lean
drop with the exact Python fraction `1/(3M(M − 1))`.

The proofs concern Lean lists of natural numbers. External I/O, translation
of raw inputs to lists and the replay harness are trusted. The executable
controls supplement the proofs and make no claim about runtime or bit cost.
