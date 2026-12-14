# The spec language: how a scheme spec is read

Quoted verbatim from the repository's spec-format document, with file:line: what the fields of a scalar spec mean, the variables with a fixed meaning, and what the CFL range keys claim. The spec copies in this bundle have their top-level `name` (a title the checker does not read) and three per-claim fields that record the spec author's own assessment removed. Nothing else differs from the repository.

## Scalar schemes: `docs/spec-format.md:42-50`

```text
### 1.1 Scalar schemes

- `pde.flux` (string, required): f as an expression in `u`.
- `scheme.numerical_flux` (string): F_{i+1/2} as an expression in `uL`, `uR` (and `uLL`, `uRR` for a four-point
  flux), `lam` and the params. The update is then u0 - lam*(F_{i+1/2} - F_{i-1/2}).
- `scheme.update` (string): u_i^{n+1} as an expression in `um1`, `u0`, `up1` (and `um2`, `up2`), `lam` and the
  params. Read only when `numerical_flux` is absent; one of the two is required. A non-conservative scheme can
  only be written this way.
- `pde.state`, `pde.parameters`, `pde.domain` are not read for a scalar spec.
```

## Variables with a fixed meaning: `docs/spec-format.md:271-294`

```text
### 2.3 Variables with a fixed meaning

<!-- variables:begin -->
| Name | Meaning | Where |
|---|---|---|
| `u` | the state | `pde.flux`; `eta`, `q` of an entropy pair |
| `uL`, `uR` | u_i, u_{i+1}: the two states at the interface i+1/2 | `scheme.numerical_flux`; `entropy_flux`, `Q`, `let` of a stated identity |
| `uLL`, `uRR` | u_{i-1}, u_{i+2} | a four-point `scheme.numerical_flux` |
| `um1`, `u0`, `up1` | u_{i-1}, u_i, u_{i+1} at step n | `scheme.update`; `dissipation` of a stated identity |
| `um2`, `up2` | u_{i-2}, u_{i+2} | a five-point `scheme.update` |
| `lam` | dt/dx | flux, update, `Q`; the first unknown of `tvd_monotone_class.conditions` |
| `nu` | a*dt/dx for the flux f = a*u | `Q` and `g` of a stated identity only |
| `z` | e^{i theta} | `g` of the amplification form only |
| `x` | the space variable | `claims.smooth_truncation.data` |
| `r` | the ratio of consecutive differences | bounds of `claims.tvd_limiter_class.pieces` |
| `a_lo`, `a_hi`, `b_lo`, `b_hi` | bounds of the difference quotients of F in its first and second argument | `claims.tvd_monotone_class.conditions` |
| `alpha_10`, `beta_10`, `alpha_21`, ... | Shu-Osher coefficients alpha_ik, beta_ik, i = 1..stages, k = 0..i-1 | `claims.ssp_class.conditions` |
<!-- variables:end -->

For a system with components c the names are `<c>` in `pde.flux`, `<c>L`, `<c>R` in a numerical flux and
`<c>m1`, `<c>0`, `<c>p1` in an update.

Names are not checked against the place they stand in. `u0` in a numerical flux is not u_i there: it is one
more symbol. `nu` in a flux or an update is an undeclared symbol (write `a*lam`).
```

## CFL keys and the sign of lam: `docs/spec-format.md:313-327`

```text
### 3.1 CFL keys and the sign of `lam`

The keys that end in `cfl` bound four different quantities:

| Key | Type | The quantity bounded |
|---|---|---|
| `positive_cfl`, `von_neumann_cfl`, `tvd_cfl` | range `[lo, hi]` | nu = a*dt/dx with the sign of a: the claim is for every real nu with lo <= nu <= hi; lam > 0 is not assumed |
| `monotone_cfl` | number c > 0 | lam*abs(f'(u)) <= c at each state of the stencil, with lam > 0 (a five-point update of f = a*u: abs(nu) <= c) |
| `entropy_stability.cfl` | number c > 0 | lam*abs(uL) <= c and lam*abs(uR) <= c, with lam > 0: the states of the inequality, for a flux that contains `lam` |
| `ssp.cfl` | number c >= 0 | the upper end of the range 0 <= nu <= c, whatever the sign of a |
| `riemann.cfl` | number c | lam*(abs(u) + sqrt(g h)) <= c at every stencil state (shallow water); a float run above c is left out |

For the three range keys the checks put lam = nu/a into the update and decide the statement at every nu of the
range. So, for a > 0:

```

## CFL keys and the sign of lam (continued): `docs/spec-format.md:330-333`

```text
- "CFL number at most 1" is `["0", "1"]` for each of the three keys; for a < 0 it is `["-1", "0"]`. The blocks
  of this document use a > 0 and a range that starts at `"0"`, except those of this subsection.
- nu = 0 belongs to a range that contains it and is tested (dt = 0). A refutation whose witness is at nu = 0 is
  not counted for a spec that divides by `lam`: the row is `UNKNOWN`.
```

## CFL keys and the sign of lam (continued): `docs/spec-format.md:339-343`

```text
The other keys assume lam > 0 where the table says so (the verdict lists "lam = dt/dx > 0") and say nothing
about the sign of nu. `ssp.cfl` does not: for a < 0 its range is dt/dx <= 0, so an SSP spec needs a > 0 (third
block). `claims.tvd_limiter_class.nu_max` is the range 0 <= nu <= nu_max. In
`claims.tvd_monotone_class.conditions`, `lam` is a symbol without a sign: `"lam >= 0"` has to be one of the
conditions. `stable_for_small_cfl` has no key: it is about dt > 0 and 0 < abs(nu) <= nu0, for either sign of a.
```
