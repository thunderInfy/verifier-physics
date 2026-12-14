# The four claim kinds: what each claim means

Quoted verbatim from the repository, with file:line: the registry of claim kinds, which fixes what each kind means. This is the meaning the Lean conclusions must state.

## Fields of a registry entry: `physverify/claimkinds.py:9-16`

```text

Fields of an entry:
  gloss       one plain-English line
  quantifier  the quantifier structure in one line
  layers      where the name is used: schemes, variational, conserved, derivation, theory, reconstruction,
              all_n (physverify/all_n.py: a claim for every time step n, from a one-step kind of the schemes
              layer by induction; not a name `named_claims` of a scheme spec accepts)
  meaning     the Lean theorem that gives the claim its proven semantics, or None (gloss only)
```

## The four kinds: `physverify/claimkinds.py:371-395`

```python
    # variational integrators and explicit update maps (physverify/variational.py)
    # TODO: `consistent_order_p`, `exact_order_p` and the scheme orders stay gloss only; a Lean
    # meaning needs Taylor expansion with remainder over smooth solutions.
    "del_equations": {
        "gloss": "the claimed update is the discrete Euler–Lagrange equations of L_d",
        "quantifier": "for every triple (q_k, q_k+1, q_k+2) in D: DEL(L_d) = 0 iff the claimed update holds",
        "layers": ["variational"], "meaning": "del_verified_meaning", "params": {}},
    "discrete_momentum_conserved": {
        "gloss": "J(q0, q1) is constant, exactly, along every solution of the DEL equations that stays in D "
                 "(a Noether momentum or any other such J)",
        "quantifier": "for every N and every discrete trajectory q_0..q_N+1 in D solving the DEL: "
                      "J(q_N, q_N+1) = J(q_0, q_1)",
        "layers": ["variational"], "meaning": "dmomentum_meaning", "params": {}},
    "update_conserves": {
        "gloss": "the explicit update map z' = Phi(z) conserves J exactly (for a straight-line kernel, Phi is "
                 "exec prog, run by Lean: kernel_conserves_meaning)",
        "quantifier": "for all z in D: J(Phi(z)) = J(z); so along every orbit in D, J(z_N) = J(z_0)",
        "layers": ["variational"], "meaning": "update_conserves_meaning", "params": {}},
    "update_conserves_order_p": {
        "gloss": "the explicit update map (or kernel) conserves J to order at least p, per step: the drift of one "
                 "step is O(h^{p+1}); nothing is claimed about orbits over a time T",
        "quantifier": "for all z in D: J(Phi(z)) - J(z) = h^{p+1} R(z, h) with R a polynomial, so |J(Phi(z)) - J(z)| "
                      "<= M h^{p+1} wherever |R| <= M (on every compact set some M works)",
        "layers": ["variational"], "meaning": "update_order_meaning",
        "params": {"p": {"variational": "claims[].p"}}},
```
