# Docstrings from src/solvers/dgsem/basis_gauss_legendre.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: GaussLegendreBasis (src/solvers/dgsem/basis_gauss_legendre.jl, line 13)]
signature: struct GaussLegendreBasis{RealT <: Real, NNODES,

    GaussLegendreBasis([RealT=Float64,] polydeg::Integer)

Create a nodal Gauss-Legendre basis for polynomials of degree `polydeg`.

[docstring: eachnode (src/solvers/dgsem/basis_gauss_legendre.jl, line 111)]
signature: @inline eachnode(basis::GaussLegendreBasis)

    eachnode(basis::GaussLegendreBasis)

Return an iterator over the indices that specify the location in relevant data structures
for the nodes in `basis`.
In particular, not the nodes themselves are returned.

[docstring: integrate (src/solvers/dgsem/basis_gauss_legendre.jl, line 123)]
signature: function integrate(f, u, basis::GaussLegendreBasis)

    integrate(f, u, basis::GaussLegendreBasis)

Map the function `f` to the coefficients `u` and integrate with respect to the
quadrature rule given by `basis`.

[docstring: gauss_nodes_weights (src/solvers/dgsem/basis_gauss_legendre.jl, line 149)]
signature: function gauss_nodes_weights(n_nodes::Integer, RealT = Float64)

    gauss_nodes_weights(n_nodes::Integer, RealT = Float64)

Computes nodes ``x_j`` and weights ``w_j`` for the Gauss-Legendre quadrature.
This implements algorithm 23 "LegendreGaussNodesAndWeights" from the book

- David A. Kopriva, (2009).
  Implementing spectral methods for partial differential equations:
  Algorithms for scientists and engineers.
  [DOI: 10.1007/978-90-481-2261-5](https://doi.org/10.1007/978-90-481-2261-5)

[docstring: eachnode (src/solvers/dgsem/basis_gauss_legendre.jl, line 289)]
signature: @inline eachnode(analyzer::GaussLegendreAnalyzer)

    eachnode(analyzer::GaussLegendreAnalyzer)

Return an iterator over the indices that specify the location in relevant data structures
for the nodes in `analyzer`.
In particular, not the nodes themselves are returned.
