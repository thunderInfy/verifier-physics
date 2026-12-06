# Docstrings from src/solvers/dgsem/basis_lobatto_legendre.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: LobattoLegendreBasis (src/solvers/dgsem/basis_lobatto_legendre.jl, line 17)]
signature: struct LobattoLegendreBasis{RealT <: Real, NNODES,

    LobattoLegendreBasis([RealT = Float64,] polydeg::Integer)

Create a nodal Lobatto-Legendre basis for polynomials of degree `polydeg`.

For the special case `polydeg=0` the DG method reduces to a finite volume method.
Therefore, this function sets the center point of the cell as single node.
This exceptional case is currently only supported for TreeMesh!

[docstring: eachnode (src/solvers/dgsem/basis_lobatto_legendre.jl, line 130)]
signature: @inline eachnode(basis::LobattoLegendreBasis)

    eachnode(basis::LobattoLegendreBasis)

Return an iterator over the indices that specify the location in relevant data structures
for the nodes in `basis`.
In particular, not the nodes themselves are returned.

[docstring: integrate (src/solvers/dgsem/basis_lobatto_legendre.jl, line 142)]
signature: function integrate(f, u, basis::LobattoLegendreBasis)

    integrate(f, u, basis::LobattoLegendreBasis)

Map the function `f` to the coefficients `u` and integrate with respect to the
quadrature rule given by `basis`.

[docstring: eachnode (src/solvers/dgsem/basis_lobatto_legendre.jl, line 320)]
signature: @inline eachnode(analyzer::LobattoLegendreAnalyzer)

    eachnode(analyzer::LobattoLegendreAnalyzer)

Return an iterator over the indices that specify the location in relevant data structures
for the nodes in `analyzer`.
In particular, not the nodes themselves are returned.

[docstring: barycentric_weights (src/solvers/dgsem/basis_lobatto_legendre.jl, line 500)]
signature: function barycentric_weights(nodes)

    barycentric_weights(nodes)

Calculate the barycentric weights for a given node distribution, i.e.,
```math
w_j = \\frac{1}{ \\prod_{k \\neq j} \\left( x_j - x_k \\right ) }
```

For details, see (especially Section 3)
- Jean-Paul Berrut and Lloyd N. Trefethen (2004).
  Barycentric Lagrange Interpolation.
  [DOI: 10.1137/S0036144502417715](https://doi.org/10.1137/S0036144502417715)

[docstring: lagrange_interpolating_polynomials (src/solvers/dgsem/basis_lobatto_legendre.jl, line 533)]
signature: function lagrange_interpolating_polynomials(x, nodes, wbary)

    lagrange_interpolating_polynomials(x, nodes, wbary)

Calculate Lagrange polynomials for a given node distribution with
associated barycentric weights `wbary` at a given point `x` on the
reference interval ``[-1, 1]``.

This returns all ``l_j(x)``, i.e., the Lagrange polynomials for each node ``x_j``.
Thus, to obtain the interpolating polynomial ``p(x)`` at ``x``, one has to
multiply the Lagrange polynomials with the nodal values ``u_j`` and sum them up:
``p(x) = \\sum_{j=1}^{n} u_j l_j(x)``.

For details, see e.g. Section 2 of
- Jean-Paul Berrut and Lloyd N. Trefethen (2004).
  Barycentric Lagrange Interpolation.
  [DOI: 10.1137/S0036144502417715](https://doi.org/10.1137/S0036144502417715)

[docstring: gauss_lobatto_nodes_weights (src/solvers/dgsem/basis_lobatto_legendre.jl, line 570)]
signature: function gauss_lobatto_nodes_weights(n_nodes::Integer, RealT = Float64)

    gauss_lobatto_nodes_weights(n_nodes::Integer, RealT = Float64)

Computes nodes ``x_j`` and weights ``w_j`` for the (Legendre-)Gauss-Lobatto quadrature.
This implements algorithm 25 "GaussLobattoNodesAndWeights" from the book

- David A. Kopriva, (2009).
  Implementing spectral methods for partial differential equations:
  Algorithms for scientists and engineers.
  [DOI: 10.1007/978-90-481-2261-5](https://doi.org/10.1007/978-90-481-2261-5)

[docstring: legendre_polynomial_and_derivative (src/solvers/dgsem/basis_lobatto_legendre.jl, line 677)]
signature: function legendre_polynomial_and_derivative(N::Int, x::Real)

    legendre_polynomial_and_derivative(N::Int, x::Real)

Computes the Legendre polynomial of degree `N` and its derivative at `x`.
This implements algorithm 22 "LegendrePolynomialAndDerivative" from the book

- David A. Kopriva, (2009).
  Implementing spectral methods for partial differential equations:
  Algorithms for scientists and engineers.
  [DOI: 10.1007/978-90-481-2261-5](https://doi.org/10.1007/978-90-481-2261-5)
