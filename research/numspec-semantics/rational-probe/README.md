# Three physical states decide decoded local Rusanov proposals

[Probe.lean](Probe.lean) proves that **three distinct signed states are
necessary and sufficient** for a fixed list to capture every decoded
proposal. In `NumSpec.Edge`, `capturesLocal_isLeast` gives the minimum
of `xs.toFinset.card` over lists satisfying `CapturesLocal xs`.

[One 297-byte file](../rational-fixed-witness/README.md) fixes the step
ratio as well as the two triples. Its physical check refutes exactly the
false decoded proposals, even though the depth certificate always fails.
Its three states attain the [minimum height of 8164965809277262](../rational-probe-height/README.md).

The [decoder](../rational-proposal/Proposal.lean) accepts a reduced positive
ASCII fraction with at most 32 digits per component and no final newline.
For each decoded bound `c`, capture means that [`HoldsOn`](../rational-levels/Levels.lean)
on the list is equivalent to the [real claim](../Checker.lean) at `c`.
Both quantify over all positive real step ratios and ordered triples in
the CFL box. Only `HoldsOn` restricts the triple coordinates to the list.
The minimum counts physical state values. It gives no lower bound on
decision algorithms, check counts or running time.

## Check one proposal

From `research/numspec-semantics`, set `LEAN_PACKAGES` to the absolute
directory of prebuilt packages for the [pinned Lean](../../../lean/lean-toolchain).
The [command](probe.py) uses the offline environment and input parser from
[rational-check](../rational-check/check.py).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
python3 -B rational-probe/probe.py 1/3
python3 -B rational-probe/probe.py 1/2
```

| Argument | Standard output | Exit |
| --- | --- | --- |
| `1/3` | `monotonicity=holds c=1/3` | 0 |
| `1/2` | `monotonicity=refuted c=1/2` | 1 |
| `8/23` | `monotonicity=refuted c=8/23` | 1 |

Supply exactly one reduced positive ASCII fraction `p/q` with 1 to 32
digits per component, no leading zeros and no whitespace. Each verdict
prints one line with the exact fraction and leaves standard error empty.
Exit 2 gives a diagnostic on standard error and no verdict for invalid
input, setup or process failure, a 180-second timeout or unexpected output.

The verdict concerns real monotonicity of `Paper.localFlux` at the supplied
bound. The probe constructs its own witness and takes no file or depth.
The separate `explain.py` command [diagnoses](../rational-diagnosis/Diagnosis.lean)
a supplied file and its witness. A file diagnosis alone need not decide
monotonicity.

### What the kernel checks

Each invocation that returns a verdict builds a fresh theorem named
`proposalVerdict`. For `1/3` its statement is

```lean
theorem proposalVerdict :
    unpackProposal [49, 47, 51] = some (1/3) ∧
      (⟨Paper.localFlux, (1/3)⟩ : Claim).holds
```

Python proposes a refutation flag using `3*p > q`. Lean must prove
`probeProposal [49, 47, 51] = some ((1/3), false)` by `decide +kernel`
and apply `probeProposal_false_iff`. For a proposed refutation the equality
requires `true` and `probeProposal_true_iff` gives the negation of the real
claim alongside the decoding equality. A wrong value or flag fails the
proof.

The context uses the [gap sources](../rational-gap/replay.py) and selected
declarations from the [scanner](../rational-unpack/Unpack.lean),
[decoder](../rational-proposal/Proposal.lean),
[refutation proof](../rational-refutation/Refutation.lean) and
[probe](Probe.lean). The command runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, empty standard
error and exactly seven ordered `#print axioms` reports. The three reports
from [Checker.lean](../Checker.lean) precede those for `probeProposal`,
`probeProposal_true_iff`, `probeProposal_false_iff` and `proposalVerdict`.
Each lists only `propext`, `Classical.choice` and `Quot.sound`.

The proof starts at a Lean list of natural numbers. We trust the OS and
Python to recover the original argument with `os.fsencode`, enforce the
65-byte limit, translate the bytes and parsed integers into decimal
literals, assemble the intended statement from the versioned sources and
report the checked result. We also trust the pinned Lean environment and
process transport. The candidate comparison supplies no proof.

### Focused tests

Run the [tests](test_probe.py) from the same directory. The first command
checks argument handling, generated statements, output and failures. The
second also runs two Lean batches covering the three examples above, the
32-digit case below and deliberate errors in the flag and matched value.

```sh
python3 -B -O rational-probe/test_probe.py
RUN_LEAN=1 python3 -B -O rational-probe/test_probe.py
```

## Why three suffice

Write `M = 10^32 − 1` and `z = (M − 1)/M`. The list `probeLevels` is
`[z, −1, −z]`. Global monotonicity restricts to any list. Conversely, if
global monotonicity fails, [the sharp bound](../rational-gap/Gap.lean)
gives `c > 1/3`. For a decoded `c = p/q`, we have `q ≤ M` and
`3p − q ≥ 1`. The [refutation proof](../rational-refutation/Refutation.lean)
uses this margin at step ratio `c` to obtain a strict drop

```text
H(z, −1, z) − H(z, −z, z) = (1 − z) ((1 + 2z)c − 1) > 0.
```

Both triples satisfy `OnLevels probeLevels`, so the same drop refutes
`HoldsOn`. The list stays fixed even though the step ratio depends on
the proposal.

## Why two fail

Suppose `xs` has at most two distinct entries. If listed states `a` and
`b` both have strictly smaller magnitude than a listed `y`, neither equals
`y`. They must coincide or the list contains three distinct values. Thus
`SignedSpan xs 0` holds and [`local_span_safe`](../rational-cap/Cap.lean)
gives `HoldsOn` for every `c ≤ 1`. This covers empty lists, singletons,
repetitions and arbitrary signs and heights. The bytes `[49, 47, 50]`
decode to `1/2`, where the real claim fails. Every such list misses it.

## What changes without the denominator cap

For every finite list, `local_holdsOn_above_third` supplies a rational
bound above `1/3` that passes on the list. By `local_holds_iff` the real
claim fails there. Thus `no_finite_capture_local` rules out capture for
all unrestricted positive rationals.

For these three states, `probeLevels_miss` gives the concrete example
`c = M/(3M − 2) = 1/(1 + 2z)`. The span bound with parameter `z` still
ensures monotonicity on the list at equality. The reduced denominator
has 33 digits, so the decoder excludes it. There is no contradiction
with capture on the supported language.

## One check per decoded proposal

`probeProposal (arg : List ℕ) : Option (ℚ × Bool)` maps the decoder result
through one direct `check` of `refutationWitness c`. It performs no threshold
comparison, enumeration, certificate I/O or depth search.

* `probeProposal_true_iff` gives `some (c, true)` exactly when decoding
  yields `c` and the real claim fails.
* `probeProposal_false_iff` gives `some (c, false)` exactly when decoding
  yields `c` and the real claim holds.
* `probeProposal_none_iff` gives `none` exactly when decoding fails.

A failed check on an arbitrary witness only rules out that witness.
Here the denominator bound guarantees that this particular witness
would refute any decoded bound where the real claim fails. This makes
a negative result conclusive. A positive result establishes a physical
refutation.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned Lean](../../../lean/lean-toolchain).

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-probe/replay.py
```

[The driver](replay.py) extends the [refutation replay](../rational-refutation/replay.py)
once. It runs `lean -j1 -DwarningAsError=true --stdin` and requires a zero
exit code, empty standard error and an exact ordered transcript. The
inventory includes 441 distinct axiom reports and 218 distinct evaluations.
The 16 new reports allow only `propext`, `Classical.choice` and `Quot.sound`.
Six evaluations compare the full option results with these expectations.

| Raw ASCII argument | Expected result |
| --- | --- |
| `1/3` | `some (1/3, false)` |
| `1/2` | `some (1/2, true)` |
| `8/23` | `some (8/23, true)` |
| `33333333333333333333333333333333/99999999999999999999999999999998` | `some (c, true)` with the same fraction |
| `01/2` | `none` |
| `1/100000000000000000000000000000000` | `none` |

The 32-digit case has `3p − q = 1`. The last argument fits the total
byte limit but its denominator exceeds the component limit. The kernel
proofs start at Lean lists of natural numbers. External input handling,
ASCII conversion and the replay harness are trusted. The executable
controls supplement the proofs.
