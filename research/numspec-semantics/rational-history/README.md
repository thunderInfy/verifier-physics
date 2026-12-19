# When a finite CFL history cannot certify safety

[History.lean](History.lean) observes the [finite optimizer](../rational-optimum/Optimum.lean)
on the actual nested lists [`levels B`](../rational-search/Search.lean).
`value f B` keeps the sharp rational bound and drops the witness.
`none` means every rational bound works on that list, as at `B = 0`.
`some 0` means zero is sharp.

For the [plateau fluxes](../rational-plateau/Plateau.lean), write
`P(x) = max(x, 0)`, `F(p,q) = P(p) P(−q)` and `G_K(p,q) = F(p,q) − P(p−K)`.

* `finite_history` fixes an index `A` from which `F` always returns `some 1`.
  For every additional length `L`, one rational `K ≥ 1` makes `G_K` match
  every observation from zero through `A + L`, including early `none` entries.
  Even the flux tables agree on all pairs in `levels (A + L)`.
  Eventually `G_K` always returns `some 0`. Once the list contains
  `K, K+1, 0`, raising the left state from `K` to `K+1` with center and
  right zero drops the update by `λ = c/(K+1)` for each rational `c > 0`.
* `history_radii` shows both [sets of finite radii](../rational-limit/Limit.lean)
  are nonempty with real infima 1 for `F` and 0 for every `G_K` with `K ≥ 1`.
* `no_sound_signal` rules out a deterministic signal that fires even once
  on `F` and always certifies global safety at bound 1 across all `Flux`.
  Equal values through index `n` must give the same decision at `n`.
  The matching `G_K` would receive the same signal.

The result concerns observations alone. It gives no rate and does not address
access to syntax or witnesses, randomized decisions or Burgers consistency.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-history/replay.py
```

[The replay](replay.py) checks 61 limit and nine plateau axiom reports,
13 inherited evaluations and four history reports in order. For example,
on the explicit list `[−1, 0, 1, 2]` both `F` and `G₂` return `some 1`.
Appending 3 leaves `F` at `some 1` and changes `G₂` to `some 0`.
These example lists illustrate the move independently of the enumeration order.
