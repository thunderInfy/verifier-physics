# Adaptive order comparisons cannot certify the half proposal

A deterministic [policy](../adaptive/Protocol.lean) can use its whole history
to choose a positive real λ and coordinatewise ordered triples u ≤ v in the
half box (λ|x| ≤ 1/2 for each coordinate). It learns just the bit
`update F λ u ≤ update F λ v`. Equality and strict increase look alike.
The policy sees no file, verdict, radius, flux or update values, or margin.
A **false comparison** still witnesses failure of the proposal (`false_refutes`).

In [Boolean.lean](Boolean.lean), `matching_run` starts with any terminating
run on any real flux satisfying `UnderCFL F (1/2)`. All its comparisons pass.
Apply [finite_suite](../finite-order/Finite.lean) to the set of queries in
that run. It gives one `OrderFile` with sharp radius below 1/2 that passes
them all. Replay preserves the full query sequence, repeats, answers and
output. The file can depend on this transcript. No uniform query bound or
termination on other inputs is required.

`SoundYes` requires a positive output to agree with the verdict only on
files decoding with flag `true` and running to `.certified d (some b)`.
The [fixed layouts](../decode/Decode.lean) carry either the half proposal
or empty claims. The latter gives `none` and is outside this soundness domain.
By replay, `no_sound_yes` rules out a positive output even on a flux meeting
the bound. `half_file` uses [four_attained](../four-file/File.lean) at
(1/2, 1/2, 0, 2) to exhibit a certified true proposal with sharp radius 1/2.
Run uniqueness then rules out a total correct decider (`no_decider`).

The [exact-value result](../adaptive/README.md) concerns a different class
of fluxes and loss of every positive bound. The
[randomized extension](../random-order/README.md) rules out a uniform
acceptance gap and leaves symbolic inspection and other finite methods open.

## Offline replay

From the repository root with prebuilt libraries in `lean/.lake/packages`
or absolute directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/adaptive-order/replay.py
```

The [driver](replay.py) checks 261 inherited reports, nine exact evaluations,
two axiom-free protocol reports and nine new reports in order.
