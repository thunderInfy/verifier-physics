# Attainable Burgers bounds for two file layouts

For a real flux `F`, prescribe four unit observations in this order.

| Input | Output |
| --- | --- |
| `(1, 0)` | x |
| `(0, −1)` | y |
| `(−1, 1)` | w |
| `(1, −1)` | k |

Fix either layout flag and any real `c > 0`. In [File.lean](File.lean),
`NumSpec.Pipeline.four_iff` proves that some byte list decodes with that flag
to a tree with these observations and runs to a certificate of radius at
least `c` **if and only if** all three conditions hold.

* Each observation is in ℤ[1/210], so it has the form z/210ⁿ for an integer
  z and a natural number n.
* x ≥ 1/2, y ≥ 1/2, w ≤ 0 and k ≥ max(x, y).
* `cost x y w k ≤ 1/c`.

The first two conditions are [`Text.Optimal.Feasible`](../text-optimal/Optimal.lean).
The cost uses the [four-value bound](../four-data/Four.lean).

```text
a = 2x − 1       b = 2y − 1       z = −2w
D = max(a, b, (a + b + z)/2)
m = max(z, |a − b| − 1)
cost = max(1 + D, k + m/2)
```

For every feasible tuple, `four_attained` gives one tree `t` and one
certificate `d` for both flags. The exact bytes are
`Decode.layout flag (t.spell.map Char.toNat)`. They decode to `(flag, t)`
and yield `.certified d (compareProposal flag d)`. The center checker
accepts and the rational radius, cast to the reals, equals `1/cost > 0`.

The same tree meaning is consistent with Burgers on the diagonal and its
update is monotone under this CFL bound. At every real scale `s > 0`,
scaling the four input pairs by s multiplies all four outputs by s².
The radius is greatest even among all consistent real fluxes matching
only at that scale. A competitor may vary with s.

## Layouts and example

The [decoder](../decode/Decode.lean) recognizes two literal fixtures.
The `true` layout proposes 1/2 and gets a true verdict exactly when
`cost ≤ 2`. The `false` layout has an empty claims object and gets no
verdict. Both retain the exact whitespace, final LF and fixed header
`Local Rusanov flux for Burgers`. The arithmetic hole can describe a
different flux. The proof covers that expression. The header does not
verify identity with the named method.

For `(3/4, 3/4, −1/2, 2)` the cost is 5/2. The theorem
`four_false_proposal` specializes attainment to obtain radius 2/5 and
`.certified d (some false)`. The negative verdict concerns the proposed
1/2 alone.

These are existence results for lists of natural numbers. They supply no
file serializer or efficiency guarantee. They make no claims about arbitrary
JSON, general solvers, numerical accuracy or convergence.

## Proof map

1. For necessity, start from any successful [pipeline](../pipeline/Pipeline.lean)
   run. `certified_iff` and determinism of decoding identify the observed tree.
   [Burgers discovery](../discover/Burgers.lean) gives diagonal consistency
   and the sharp monotonicity criterion. `Tree.correct` and
   [`underCFL_eval_iff`](../rigidity/Rigidity.lean) transfer both to the tree
   meaning for `Text.Optimal.exists_iff`.
2. For attainment, cast each allowed value from a rational and apply
   [rational synthesis](../four-synthesis/Synthesis.lean).
   [Checked spelling](../checked-spelling/Spelling.lean) preserves the
   real flux, acceptance and radius. The recompiled certificate may differ
   from the synthesis certificate. [`Decode.decode_spell`](../byte-roundtrip/Roundtrip.lean)
   then works for both flags with the same recompiled certificate.
3. [`Explicit.flux_spec`](../four-explicit/Explicit.lean) gives the
   scaled observations and monotonicity. `Four.radius_isGreatest` supplies
   the comparison with arbitrary real fluxes. Restricting the requested
   bound to any positive c with `cost ≤ 1/c` proves sufficiency.

## Offline replay

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
with prebuilt packages under `lean/.lake/packages` or set `LEAN_PATH` to
absolute library directories for those packages.

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/four-file/replay.py
```

The [driver](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` once.
It combines the [checked spelling](../checked-spelling/replay.py) and
[byte roundtrip](../byte-roundtrip/replay.py) inventories, sharing 90 names.
It checks 101 source reports, nine exact synthesis evaluations, 135 requested
spelling reports, three additional decoder reports and the three new theorems
in order. It rejects unexpected output and permits only `propext`,
`Classical.choice` and `Quot.sound`. No paper input or display code is needed.
