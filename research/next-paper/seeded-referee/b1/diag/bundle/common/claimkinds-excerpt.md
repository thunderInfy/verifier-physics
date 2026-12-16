# The claim kinds: what each claim means

Quoted verbatim from the repository, with file:line: the registry of claim kinds, which fixes what each kind means. This is the meaning the Lean statements must state.

## Fields of a registry entry: `physverify/claimkinds.py:10-19`

```text
Fields of an entry:
  gloss       one plain-English line
  quantifier  the quantifier structure in one line
  layers      where the name is used: schemes, variational, conserved, derivation, theory, reconstruction,
              all_n (physverify/all_n.py: a claim for every time step n, from a one-step kind of the schemes
              layer by induction; not a name `named_claims` of a scheme spec accepts)
  meaning     the Lean theorem that gives the claim its proven semantics, or None (gloss only)
  params      {label: {layer: key}}: for each parameter of the claim, where each layer reads it.
              schemes: a dotted path from the spec root (`claims.consistent_order`), with a final `?`
                when the key is optional (the check then uses a default);
```

## consistent, conservative, positive_under_cfl: `physverify/claimkinds.py:47-60`

```python
    "consistent": {
        "gloss": "the numerical flux is consistent with the PDE flux",
        "quantifier": "for all states u: F(u, ..., u) = f(u), as an identity",
        "layers": ["schemes"], "meaning": None, "params": {}},
    "conservative": {
        "gloss": "the update is in flux form, so the total of u (of each component) is conserved on periodic grids",
        "quantifier": "for every periodic grid of any size and every state in the domain: sum_i (u_i^{n+1} - u_i^n) = 0",
        "layers": ["schemes"], "meaning": "conserves_of_telescoping", "params": {}},
    "positive_under_cfl": {
        "gloss": "the linear update is a non-negative combination of its stencil values, so non-negative data stay "
                 "non-negative",
        "quantifier": "for all nu = a*dt/dx in the claimed range: every stencil weight is >= 0",
        "layers": ["schemes"], "meaning": "NonnegComb.step_nonneg",
        "params": {"nu_range": {"schemes": "claims.positive_cfl"}}},
```

## entropy_stable_tadmor: `physverify/claimkinds.py:61-67`

```python
    "entropy_stable_tadmor": {
        "gloss": "entropy stable in Tadmor's semi-discrete sense for the declared entropy pair (by default "
                 "u^2/2, u^3/3 when the flux is Burgers' u^2/2)",
        "quantifier": "for all states uL, uR: Q = -[v](F - F*) >= 0, with v = eta'(u)",
        "layers": ["schemes"], "meaning": None,
        "params": {"eta": {"schemes": "claims.entropy_stability.eta?"},
                   "q": {"schemes": "claims.entropy_stability.q?"}}},
```

## monotone_under_cfl: `physverify/claimkinds.py:73-77`

```python
    "monotone_under_cfl": {
        "gloss": "the update H is non-decreasing in each stencil value under the claimed CFL bound",
        "quantifier": "for all states with lam*|f'(u)| <= c: H is non-decreasing in each argument",
        "layers": ["schemes"], "meaning": None,
        "params": {"c": {"schemes": "claims.monotone_cfl"}}},
```

## tvd_under_cfl, local_max_principle_under_cfl: `physverify/claimkinds.py:122-132`

```python
    "tvd_under_cfl": {
        "gloss": "one step never increases the total variation, on the claimed CFL range",
        "quantifier": "for every periodic state and every nu = a*dt/dx in the claimed range: TV(u^{n+1}) <= TV(u^n)",
        "layers": ["schemes"], "meaning": None,
        "params": {"nu_range": {"schemes": "claims.tvd_cfl"}}},
    "local_max_principle_under_cfl": {
        "gloss": "each new value lies between the smallest and largest values of its stencil, on the claimed CFL range",
        "quantifier": "for every state, every nu = a*dt/dx in the claimed range and every i: "
                      "min(stencil) <= u_i^{n+1} <= max(stencil)",
        "layers": ["schemes"], "meaning": None,
        "params": {"nu_range": {"schemes": "claims.tvd_cfl"}}},
```
