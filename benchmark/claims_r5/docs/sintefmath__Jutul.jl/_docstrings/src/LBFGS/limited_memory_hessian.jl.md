# Docstrings from src/LBFGS/limited_memory_hessian.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: update! (src/LBFGS/limited_memory_hessian.jl, line 12)]
signature: function update!(H::LimitedMemoryHessian, s, y)

Limited Memory Hessian Approximation

This file implements L-BFGS (Limited-memory Broyden-Fletcher-Goldfarb-Shanno) 
operations for quasi-Newton optimization. It provides efficient multiplication 
with Hessian and inverse Hessian approximations and the corresponding operations
restricted to given subspaces.

H::LimitedMemoryHessian represents the L-BFGS Hessian approximation, i.e., H ≈ ∇²f(x)

[docstring: import (src/LBFGS/limited_memory_hessian.jl, line 125)]
signature: import Base.*

Handle multiplication with Hessian: 
1. Un-reduced: w = H * v
2. Reduced: w(!b) = H(!b, !b) * v(!b) / w = Z * (Z'*H*Z) * Z'*v 

[docstring: subspace_product_inverse (src/LBFGS/limited_memory_hessian.jl, line 208)]
signature: function subspace_product_inverse(S, Y, th, null_space, v, is_bool_type)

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

[docstring: full_matrix (src/LBFGS/limited_memory_hessian.jl, line 280)]
signature: function full_matrix(H::LimitedMemoryHessian)

For debugging and testing purposes
