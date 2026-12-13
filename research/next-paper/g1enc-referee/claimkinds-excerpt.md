# The four claim kinds: what each claim means

Quoted verbatim from the repository, with file:line. Section 1 is the registry of claim kinds, which fixes what each kind means; this is the meaning the Lean conclusions must state. Section 2 is the prose printed next to each verdict. It is secondary: check it against the Lean theorems too, but do not treat it as evidence.

## 1. Fields of a registry entry: `physverify/claimkinds.py:9-16`

```text

Fields of an entry:
  gloss       one plain-English line
  quantifier  the quantifier structure in one line
  layers      where the name is used: schemes, variational, conserved, derivation, theory, reconstruction,
              all_n (physverify/all_n.py: a claim for every time step n, from a one-step kind of the schemes
              layer by induction; not a name `named_claims` of a scheme spec accepts)
  meaning     the Lean theorem that gives the claim its proven semantics, or None (gloss only)
```

## 1. The four kinds: `physverify/claimkinds.py:371-395`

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

## 2. Printed meaning (variational integrators, explicit update maps): `physverify/variational.py:272-308`

```python
MEANING = {
    ("del_equations", VERIFIED): (
        "PhysVerify.del_verified_meaning: at every step of every discrete trajectory whose "
        "triple (q_k, q_k+1, q_k+2) is in the domain, the real discrete Euler–Lagrange "
        "equations of L_d hold iff the claimed update holds; the domain is non-empty and L_d "
        "and the update take no junk values on it"),
    ("del_equations", REFUTED): (
        "PhysVerify.del_refuted_meaning: a rational triple (q0, q1, q2) in the domain at which "
        "the real discrete Euler–Lagrange equations of L_d and the claimed update disagree"),
    ("discrete_momentum_conserved", VERIFIED): (
        "PhysVerify.dmomentum_meaning: along every discrete trajectory q_0..q_N+1 whose triples "
        "are in the domain and satisfy the real discrete Euler–Lagrange equations, "
        "J(q_N, q_N+1) = J(q_0, q_1) exactly; the domain is non-empty and L_d, J and the "
        "multipliers take no junk values on it"),
    ("discrete_momentum_conserved", REFUTED): (
        "PhysVerify.dmomentum_refuted_meaning: a rational three-level discrete trajectory "
        "(q0, q1, q2) in the domain, satisfying the real discrete Euler–Lagrange equations, "
        "with ∂DEL/∂q2 invertible (q2 is the step taken from (q0, q1); its local uniqueness, "
        "the implicit function theorem, is assumed), on which J(q1, q2) ≠ J(q0, q1)"),
    ("update_conserves", VERIFIED): (
        "PhysVerify.update_conserves_meaning: along every orbit z_k+1 = Φ(z_k) whose points "
        "z_0..z_N-1 are in the domain, J(z_N) = J(z_0) exactly; the domain is non-empty and Φ "
        "and J take no junk values on it (J also none at Φ(z))"),
    ("update_conserves", REFUTED): (
        "PhysVerify.update_refuted_meaning: a rational point z_0 in the domain whose orbit "
        "under the explicit map has J(z_1) ≠ J(z_0) (no regularity condition: Φ is explicit)"),
    ("update_conserves_order_p", VERIFIED): (
        "PhysVerify.update_order_meaning: per step, J(Φ(z)) − J(z) = h^(p+1)·R(z, h) on the "
        "domain for the polynomial R in the statement, so |J(Φ(z)) − J(z)| ≤ M·h^(p+1) on every "
        "set where |R| ≤ M, and some M works on every compact set (order_drift_compact); the "
        "domain is non-empty and Φ, J and R take no junk values on it. Nothing is claimed about "
        "orbits over a time T"),
    ("update_conserves_order_p", REFUTED): (
        "PhysVerify.update_order_refuted_meaning: a rational point z (state and parameters), in "
        "the domain for every small h > 0, at which J(Φ(z)) − J(z) is not O(h^(p+1)) as h → 0⁺ "
        "(it is h^k·S(h) with k ≤ p and S(0) ≠ 0)"),
}
```

## 2. Printed meaning (straight-line kernels): `physverify/kernel.py:100-119`

```python
    MEANING: ClassVar[dict] = {
        ("update_conserves", "VERIFIED"): (
            "PhysVerify.kernel_conserves_meaning: along every orbit z_k+1 = exec prog z_k of the "
            "straight-line program (assignments run in order) whose points z_0..z_N-1 are in the "
            "domain, J(z_N) = J(z_0) exactly; the domain is non-empty, every assignment is junk-free "
            "where it runs, and J is junk-free before and after the step"),
        ("update_conserves", "REFUTED"): (
            "PhysVerify.kernel_refuted_meaning: a rational point z_0 in the domain whose orbit under "
            "exec prog has J(z_1) ≠ J(z_0), with no junk value in any assignment of the first step"),
        ("update_conserves_order_p", "VERIFIED"): (
            "PhysVerify.kernel_order_meaning: per step, J(exec prog z) − J(z) = h^(p+1)·R(z, h) on "
            "the domain for the polynomial R in the statement, so |J(exec prog z) − J(z)| ≤ "
            "M·h^(p+1) on every set where |R| ≤ M, and some M works on every compact set "
            "(order_drift_compact); the domain is non-empty, every assignment is junk-free where it "
            "runs, and J and R are junk-free. Nothing is claimed about orbits over a time T"),
        ("update_conserves_order_p", "REFUTED"): (
            "PhysVerify.kernel_order_refuted_meaning: a rational point z (state and parameters), in "
            "the domain for every small h > 0, at which J(exec prog z) − J(z) is not O(h^(p+1)) as "
            "h → 0⁺ (it is h^k·S(h) with k ≤ p and S(0) ≠ 0)"),
    }
```
