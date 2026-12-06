# Docstrings from src/convectionTerms.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: convectionUpwindTerm1D (src/convectionTerms.jl, line 245)]
signature: function convectionUpwindTerm1D(u::FaceValue, u_upwind::FaceValue)

convectionUpwindTerm1D(u::FaceValue, u_upwind::FaceValue)
To be used for the discretization of the nonlinear equations.

[docstring: convectionUpwindTermCylindrical1D (src/convectionTerms.jl, line 349)]
signature: function convectionUpwindTermCylindrical1D(u::FaceValue, u_upwind::FaceValue)

function convectionUpwindTermCylindrical1D(u::FaceValue, u_upwind::FaceValue)
for the linearization of the nonlinear terms
