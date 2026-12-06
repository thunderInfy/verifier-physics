# Docstrings from src/discretization/finite-volume.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: compute_half_face_trans (src/discretization/finite-volume.jl, line 15)]
signature: function compute_half_face_trans(g::DataDomain, perm; kwarg...)

    compute_half_face_trans(g::DataDomain, perm)

Compute half-face trans for the interior faces. The input `perm` can either be
the symbol of some data defined on `Cells()`, a vector of numbers for each cell
or a matrix with number of columns equal to the number of cells.

[docstring: compute_face_trans (src/discretization/finite-volume.jl, line 285)]
signature: function compute_face_trans(d::DataDomain, arg...; kwarg...)

compute_face_trans(g::DataDomain, perm)

Compute face trans for the interior faces. The input `perm` can either be
the symbol of some data defined on `Cells()`, a vector of numbers for each cell
or a matrix with number of columns equal to the number of cells.

[docstring: compute_boundary_trans (src/discretization/finite-volume.jl, line 303)]
signature: function compute_boundary_trans(d::DataDomain, perm; kwarg...)

    compute_boundary_trans(d::DataDomain, perm)

Compute the boundary half face transmissibilities for perm. The input `perm` can
either be the symbol of some data defined on `Cells()`, a vector of numbers
for each cell or a matrix with number of columns equal to the number of
cells.
