# Docstrings from src/callbacks_stage/positivity_liu_zhang.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: PositivityPreservingLimiterLiuZhang (src/callbacks_stage/positivity_liu_zhang.jl, line 50)]
signature: mutable struct PositivityPreservingLimiterLiuZhang{LocalLimiter,

    PositivityPreservingLimiterLiuZhang(local_limiter!, semi;
                                        global_limiter_tol = 100 * eps(real(semi)),
                                        max_davis_yin_iterations = 500,
                                        record_davis_yin_iterations = false)

Positivity-preserving limiter which combines a global cell-average limiter
with a local limiter such as [`PositivityPreservingLimiterZhangShu`](@ref).
The Davis-Yin splitting implementation of the global cell-average limiter is from:
- Liu, Milesis, Shu, Zhang (2026)
  Efficient optimization-based invariant-domain-preserving limiters in solving gas dynamics equations
  [arXiv: 2510.21080](https://arxiv.org/abs/2510.21080)
  [DOI: 10.1016/j.jcp.2026.114839](https://doi.org/10.1016/j.jcp.2026.114839)

The "Liu-Zhang" naming convention reflects that, while other co-authors have been involved,
C. Liu and X. Zhang are the main developers of the optimization-based limiter, and are the
two authors who are on all of the other optimization-based limiter papers.
- Liu, Shu, Zhang (2026)
  Efficient admissible set projection in optimization-based invariant-domain-preserving limiters for ideal MHD
  [arXiv: 2605.10929](https://arxiv.org/abs/2605.10929)
- Liu, Hu, Taitano, Zhang (2025)
  An optimization-based positivity-preserving limiter in semi-implicit discontinuous Galerkin schemes solving Fokker-Planck equations
  [DOI: 10.1016/j.camwa.2025.05.008](https://doi.org/10.1016/j.camwa.2025.05.008)
- Liu, Riviere, Shen, Zhang (2024)
  A simple and efficient convex optimization based bound-preserving high order accurate limiter for Cahn-Hilliard-Navier-Stokes system
  [arXiv: 2307.09726](https://arxiv.org/abs/2307.09726)
  [DOI: 10.1137/23M1587853](https://doi.org/10.1137/23M1587853)
- Liu, Buzzard, Zhang (2024)
  An optimization based limiter for enforcing positivity in a semi-implicit discontinuous Galerkin scheme for compressible Navier-Stokes equations
  [DOI: 10.1016/j.jcp.2024.113440](https://doi.org/10.1016/j.jcp.2024.113440)

The keyword argument `global_limiter_tol` is the convergence tolerance for the Davis-Yin
splitting iteration in the global cell-average limiter, and `max_davis_yin_iterations` sets
the maximum number of Davis-Yin iterations per global limiting step.

If `record_davis_yin_iterations` is `true`, the number of Davis-Yin iterations used at each
global limiting step is saved to the field `history_davis_yin_iterations` of the limiter.

The limiter is available for [`DGSEM`](@ref) on `TreeMesh` and `P4estMesh` and for
[`DGMulti`](@ref) solvers with `SBP()` approximation types, for which the solution nodes
coincide with the volume quadrature nodes.
