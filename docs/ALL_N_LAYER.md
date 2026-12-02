# The all-n layer

Many papers say a scheme keeps a property "for all n" or "at every time step" (positivity, a maximum
principle, TVD) and prove it for one step. If one step T maps a set S into S, and T is the same map at every
step, then every number of steps does, by induction. The layer states that claim on top of a one-step kind.
The checking stays the one-step check; the layer adds one lemma and a refusal rule. Code:
`physverify/all_n.py`. Lemma: `lean/PhysVerify/AllN.lean`.

## The claim

For a qualifying one-step kind K with step map T (the spec's update at one fixed dt/dx in K's claimed range)
and set S:

    (for all u, u in S => T u in S)  =>  for all n, for all u, u in S => T^n u in S

For a functional V (total variation) the one-step claim is V(T u) <= V(u), and the all-n claim is
V(T^n u) <= V(u) for every n: the set version with S = {v : V(v) <= V(u)}, by transitivity.

Lean (`PhysVerify.AllN`, core Lean only, no axioms, ~1 s with the bare `lean` binary):
`iterate_mem` (sets) and `iterate_le` (a reflexive, transitive order). Core Lean has no `Nat.iterate`, so the
file defines `iter` by the same two equations as Mathlib's `Nat.iterate` (`T^[n]`); that the two agree is not
checked there.

## Kinds that qualify

| All-n claim | One-step kind | S or V | Why it qualifies |
|---|---|---|---|
| `positive_under_cfl_all_n` | `positive_under_cfl` | S = {u >= 0} | the update is a non-negative combination of stencil values for every state, so T maps S into S |
| `local_max_principle_under_cfl_all_n` | `local_max_principle_under_cfl` | S = [m, M]^N, m, M the min and max of u^0 | each new value lies between values of its stencil, all in [m, M]. The all-n claim is the global bound min u^0 <= u^n_i <= max u^0, not the local principle at step n (that one needs no induction) |
| `tvd_under_cfl_all_n` | `tvd_under_cfl` | V = TV | a functional inequality TV(T u) <= TV(u) for every state; it iterates by transitivity, so it is included |
| `ssp_preserves_all_n` | `ssp_preserves` | by `claims.ssp.property`: {u >= 0}, the box of u^0, or V = TV | the whole Runge-Kutta step is T; the one-step claim is for every state and every nu in [0, cfl] |

## Kinds that do not

- `positive_depth_under_cfl` (shallow water): the CFL condition is on the state, lam*(|u| + sqrt(g h)) <= c.
  The one-step check shows h stays positive at a step where the condition holds; it does not show the next
  state satisfies the condition, so the hypothesis H is not the same at every step.
- `monotone_under_cfl`: monotonicity of H is not an invariance of a set; it also bounds the states by a CFL
  condition on f'(u).
- `von_neumann_stable_under_cfl`, `stable_for_small_cfl`: l2 stability of a linear scheme already speaks of
  every power of the amplification factor; a wrapper adds nothing.
- `entropy_stable_tadmor`: semi-discrete, no step map.
- The class kinds (`tvd_monotone_class`, `tvd_limiter_class`, `local_max_principle_monotone_class`,
  `ssp_class_preserves`, the `_exists` forms): they would qualify for one fixed member used at every step; left
  out to keep the first version small.
- Systems: no system kind qualifies.

## The refusal rule

The layer answers only if the spec makes the step map the same at every step. It reads the spec, not prose
(`refusals` in `physverify/all_n.py`). Each of these must hold, or the answer is REFUSED with the reasons (not
a verdict; the one-step check is not run):

1. `all_n.step` is `"fixed"`: one dt/dx for every step, inside the claimed range. Absent, `"adaptive"`, a
   formula or anything else is refused.
2. No top-level field, and no field under `pde` or `scheme`, that the layer does not know: a source term, a
   boundary condition or a coefficient written some other way could depend on n.
3. Every param is a number.
4. Every expression of `pde` and `scheme` uses only the stencil names, `lam`, `nu`, `pi` and the params. A name
   such as `t`, `n` or `x` is refused: a coefficient, flux or source that may depend on the time or the step.
5. The claim's own parameters (`claims.positive_cfl`, `claims.tvd_cfl`, `claims.ssp`) are numbers, so the
   claimed range, and S with it, is the same at every step; the ssp property is one of the three.
6. The spec is scalar.

In plain words, for the gloss: "the layer answers only when the spec fixes one step map for every step: the
same dt/dx, the same set, no coefficient, flux or source that depends on n or t, no adaptive step; anything
else, or anything the spec leaves unsaid, is refused with the reason."

## The verdicts

- One step VERIFIED, rule passes: VERIFIED. The verdict cites the one-step verdict and the lemma.
- One step REFUTED, rule passes: REFUTED. The one-step witness is initial data in S whose first step leaves
  S (or raises TV): a witness at n = 1. For the local maximum principle a value outside its stencil's range
  need not leave the range of the whole data, so the layer checks that from the printed witness (data 1 at one
  cell and 0 elsewhere for `max_principle_linear`; a comparison with the whole periodic state for
  `max_principle_violation`) and answers UNKNOWN if it is not shown.
- Any other one-step answer (UNKNOWN, MALFORMED, INCONSISTENT) is passed through.

## A spec

    {"pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"},
     "claims": {"positive_cfl": ["0", "1"]},
     "all_n": {"claims": ["positive_under_cfl_all_n"], "step": "fixed"}}

`python -m physverify.all_n spec.json` prints the verdicts. Since the dated line of 2026-12-02 in
`benchmark/READING_POLICY_PREREG.md` the registry (`physverify/claimkinds.py`) has the four names of `ALL_N`, in
their own layer `all_n` (they are not names `named_claims` accepts). No layer-B row maps a reading to them: layer A
has no field that says a property is claimed for every n. REFUSED is no verdict and counts as not decided.
`named_claims` and `schemes.check` are unchanged.

## What it gives up

True claims it refuses or cannot answer:

- Adaptive steps that keep nu inside the range at every step. With a sequence of maps T_k that each keep S the
  induction still works; the rule refuses all adaptive steps because the spec cannot say which nu the
  adaptation picks.
- Time-dependent coefficients that keep each step inside the proven class (for example a(t) > 0 with
  a(t) dt/dx <= 1 at every t for upwind): refused, because the one-step check is for a fixed expression.
- Boundary conditions, sources, and anything outside the format: refused.
- Local maximum principle violations that stay inside the global range: UNKNOWN, though the global claim may be
  false by a later step.
- Shallow-water positivity at every step: refused by the table (the state-dependent CFL condition).
