# Sharp Burgers CFL radius from fourteen rational values

[Query.lean](Query.lean) defines the following executable in `NumSpec.QueryUpper`.

```lean
discover : (Fin 14 → ℚ) → Discover.BurgersResult
```

Supply fourteen exact rational replies in the order below. The positions are
fixed before any replies arrive. `position_injective` proves they are distinct.

| Indices | Positions in order |
| --- | --- |
| 0–3 | (1, 0), (−1, 0), (0, 1), (0, −1) |
| 4–5 | (1, −1), (−1, 1) |
| 6–9 | (2, 1), (2, −1), (−2, 1), (−2, −1) |
| 10–13 | (1, 2), (1, −2), (−1, 2), (−1, −2) |

The caller supplies no bound, formula, coefficient table, oracle or proof.
Fourteen counts distinct supplied values. A caller collecting them can store
each reply once. Lean can read the same entry repeatedly, so passing a
function that computes replies on demand may repeat computations. Compilation,
rational arithmetic, sector checks and certificate construction all take
additional work. This is an upper bound on information supplied, with no
claim of optimality, novelty or bit complexity.

## Promise and reconstruction

For a real function `G : ℝ → ℝ → ℝ`, the correctness hypotheses are

* [`Fan.ConeQuadratic G`](../reconstruct/Samples.lean). On each of the eight
  **closed** signed cones, a homogeneous quadratic with rational coefficients
  gives G throughout the cone, including its boundary.
* `∀ x : ℝ, G x x = x ^ 2 / 2`, the Burgers consistency identity.
* `Agrees G r`, meaning that each of the fourteen replies, cast to ℝ, is G at
  the corresponding position. `exists_replies` proves such replies exist
  under the cone hypothesis alone.

Each cone has an axis generator a and a diagonal generator d. At x·a + y·d
with x, y ≥ 0 the polynomial is A x² + B xy + D y². The axis values give A.
The two opposite-sign replies and the known values
G(1, 1) = G(−1, −1) = 1/2 give D. The last eight replies give B = G(a + d) − A − D.
This defines `table r`, then `flux r = Fan.compile (table r)`.

[`Fan.represent`](../fan/Represent.lean) gives a table representing G.
`recover` identifies it with `table r` by comparing the entries of
`Fan.sampleFlux` and using `Fan.sampleFlux_compile`. Thus `reconstruct` proves
`eval p q (flux r) = G p q` at **all real inputs**. G needs no syntax or
resolution proof. The representation witness is used only in the proof.

## Certificate and real threshold

`discover r` runs [`Discover.burgers`](../discover/Burgers.lean) on `flux r`.
For **every** reply vector, `accepts` proves the result is `.accepted d` for some
certificate d. Given that result, `certificate` proves that its rational radius
R is in [0, 1], all nine coordinates of the three triples are in {−1, 0, 1},
and `Center.certify (flux r) d = true`. The theorem `spec hG hc hr` combines
reconstruction and these certificate guarantees for the three hypotheses
listed above.

**Acceptance cannot check the promise about G.** For example, changing G at a
single unsampled interior point leaves every reply unchanged and can destroy
the polynomial identity on that cone. Under the hypotheses above, `update_eq`
transfers the compiled update to the direct semantic update

```text
update G λ (a, b, d) = b − λ (G(b, d) − G(a, b)).
```

For each fixed real λ > 0 and real c ≥ 0, the box requires λ|x| ≤ c on
each coordinate. `step_iff` proves that the update preserves componentwise
order on all pairs of triples in that box exactly when c ≤ R.
For every c > R and every λ > 0, `counterexample` gives ordered real triples
u ≤ v in the box with a strictly smaller update at v than at u.

## Examples and focused replay

[Examples.lean](Examples.lean) collects the fourteen values of
`Paper.localFlux` and obtains 1/3. A literal vector for G(p, q) = p²/2
gives zero. `local_reconstructed` and `left_reconstructed` identify the two
compiled fluxes on all real inputs. `local_third` and `left_zero` prove the
reported radii by kernel reduction. Separate `#eval` checks run discovery
and the certificate checker on each example.

From the repository root with the pinned dependencies prebuilt, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/queryupper/replay.py
```

[replay.py](replay.py) uses the [discovery driver](../discover/replay.py)
with its `CORE` followed by the fan, reconstruction and query proofs in a
single module. The default library paths are under
`lean/.lake/packages/*/.lake/build/lib/lean`. An absolute, path-separated
`LEAN_PATH` overrides them. The driver runs the pinned Lean with `-j1` and
warnings as errors, checks both executable outputs, and permits only
`propext`, `Classical.choice` and `Quot.sound` in axiom reports.
