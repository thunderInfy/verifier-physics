# Docstrings from src/LBFGS/limited_memory_hessian_legacy.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: update (src/LBFGS/limited_memory_hessian_legacy.jl, line 8)]
signature: function update(H::LimitedMemoryHessianLegacy, s, y)

Limited-memory BFGS (L-BFGS) Hessian approximation (legacy implementation).
NOTE: This interfaces the *inverse* of the Hessian approximation, i.e., 
    H * v = (∇²f)⁻¹ * v.

[docstring: subspace_product (src/LBFGS/limited_memory_hessian_legacy.jl, line 129)]
signature: function subspace_product(S, Y, th, Q, v)

Perform product restricted to nullspace of Q-colunms, i.e.,
r = Z * (Z'*Hessian*Z)^-1 * Z'*v
with Z = null(Q')
Formula from:
Byrd, R. H., Lu, P., Nocedal, J., & Zhu, C. (1995).
A limited memory algorithm for bound constrained optimization.
SIAM Journal on scientific computing, 16(5), 1190-1208.

# Arguments

- `S`: control diffs
- `Y`: gradient diffs
- t`h`: inverse Hessian scaling
- `Q`: nullspace of active subspace
- `v`: vector
