# First Rusanov witness from direct bisection

[`localDirectCertificate`](Producer.lean) returns `none` for rational
`c ≤ 1/3`. Otherwise it computes the square bracket once and runs
[cached bisection](../rational-cache/Cache.lean). Each probe uses
[`searchRuns`](../rational-runs/Runs.lean) on the selected prefix.
The result `some (N, bs, w)` gives the first failing length, the probes
in order and the witness saved at `N`. There is no final lookup.

At `c = 1/2` the bracket is `(4, 36]`. The probe at 20 saves a witness
with `lam = 1/2`. The hit at 12 replaces it with
`lam = 1`, `u = (1/3, -1/2, 1/3)` and `v = (1/3, -1/3, 1/3)`.
The misses at 8, 10 and 11 leave that witness in place. The result
therefore pairs 12 with the full trace `[20, 12, 8, 10, 11]` and the
witness from 12.

`localDirectCertificate_projection` proves that dropping the witness
recovers [`localDirect`](../rational-direct/Direct.lean) for every `c`.
The [strict bracket bounds](../rational-interior/Interior.lean) ensure
that both `N` and `N - 1` are probed. `localDirectCertificate_spec`
also proves that `searchQuadratic` at `N` returns this exact witness
and that [`checkFirstPrefix`](../rational-certificate/Certificate.lean)
accepts it. The replay runs that check separately on each returned hit.
It verifies the witness, its exact depth and the absence of a hit at
the preceding length.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-producer/replay.py
```

[The replay](replay.py) checks the exact ordered output of 212 axiom
reports and 76 evaluations, including `1/3`, `2`, `1/2` and `3/8`.
