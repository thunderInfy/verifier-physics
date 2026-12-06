# Docstrings from src/vfvm_postprocess.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: edgeintegrate (src/vfvm_postprocess.jl, line 113)]
signature: function edgeintegrate(

    edgeintegrate(system,F,U; boundary=false)

Integrate edge function (same signature as flux function)
 `F` of  solution vector region-wise over domain or boundary.
The result is an `nspec x nregion` matrix.

[docstring: nodeflux (src/vfvm_postprocess.jl, line 173)]
signature: function nodeflux(

    nodeflux(system, F,U; data)

Reconstruction of an edge function as  vector function  on the nodes  of the
triangulation.  The result  can be seen as a  piecewiesw linear vector
function in the FEM space spanned by the discretization nodes exhibiting
the flux density.

The reconstruction is based on the  "magic formula"
R. Eymard, T. Gallouët, R. Herbin, IMA Journal of Numerical Analysis (2006)
26, 326−353, Lemma 2.4  (also: [hal.science/hal-00004840](https://hal.science/hal-00004840) ).

The return value is a `dim x nspec x nnodes` vector.

CAVEAT: there is a possible unsolved problem with the values at domain
corners in the code. Please see any potential boundary artifacts as a manifestation
of this issue and report them.

[docstring: nodeflux (src/vfvm_postprocess.jl, line 247)]
signature: function nodeflux(

    nodeflux(system, U; data)

Reconstruction of the edge flux as vector function  on the nodes  of the
triangulation. See [`nodeflux(system,F,U;data)`](@ref).

 The flux of species i
can  e.g. plotted via GridVisualize.vectorplot.

Example:
```julia
    ispec=3
    vis=GridVisualizer(Plotter=Plotter)
    scalarplot!(vis,grid,solution[ispec,:],clear=true,colormap=:summer)
    vectorplot!(vis,grid,nf[:,ispec,:],clear=false)
    reveal(vis)
```

[docstring: norm (src/vfvm_postprocess.jl, line 260)]
signature: function LinearAlgebra.norm(system::DenseSystem, u::DenseSolutionArray, p::Number = 2)

    $(SIGNATURES)

Calculate Euklidean norm of the degree of freedom vector.

[docstring: norm (src/vfvm_postprocess.jl, line 277)]
signature: LinearAlgebra.norm(system::SparseSystem, u::SparseSolutionArray, p::Number = 2)

    $(SIGNATURES)

Calculate Euklidean norm of the degree of freedom vector.

[docstring: lpnorm (src/vfvm_postprocess.jl, line 284)]
signature: function lpnorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p`` norm of a solution vector.

[docstring: l2norm (src/vfvm_postprocess.jl, line 296)]
signature: function l2norm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2(\\Omega)`` norm of a solution vector.

[docstring: w1pseminorm (src/vfvm_postprocess.jl, line 306)]
signature: function w1pseminorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``W^{1,p}(\\Omega)`` seminorm of a solution vector.

[docstring: h1seminorm (src/vfvm_postprocess.jl, line 326)]
signature: function h1seminorm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``H^1(\\Omega)`` seminorm of a solution vector.

[docstring: w1pnorm (src/vfvm_postprocess.jl, line 336)]
signature: function w1pnorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``W^{1,p}(\\Omega)`` norm of a solution vector.

[docstring: h1norm (src/vfvm_postprocess.jl, line 346)]
signature: function h1norm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``H^1(\\Omega)`` norm of a solution vector.

[docstring: lpw1pnorm (src/vfvm_postprocess.jl, line 367)]
signature: function lpw1pnorm(sys, u::TransientSolution, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p([0,T];W^{1,p}(\\Omega))`` norm of a transient solution.

[docstring: lpw1pseminorm (src/vfvm_postprocess.jl, line 376)]
signature: function lpw1pseminorm(sys, u::TransientSolution, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p([0,T];W^{1,p}(\\Omega))`` seminorm of a transient solution.

[docstring: l2h1seminorm (src/vfvm_postprocess.jl, line 385)]
signature: function l2h1seminorm(sys, u::TransientSolution, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2([0,T];H^1(\\Omega))`` seminorm of a transient solution.

[docstring: l2h1norm (src/vfvm_postprocess.jl, line 394)]
signature: function l2h1norm(sys, u::TransientSolution, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2([0,T];H^1(\\Omega))`` norm of a transient solution.

[docstring: nodevolumes (src/vfvm_postprocess.jl, line 403)]
signature: function nodevolumes(system)

    $(SIGNATURES)

Calculate volumes of Voronoi cells.

[docstring: nondelaunay (src/vfvm_postprocess.jl, line 429)]
signature: function nondelaunay(grid; tol = 1.0e-16, verbose = false)

    nondelaunay(grid;tol=1.0e-14, verbose=true)

Return non-Delaunay edges. Returns a vector of tuples:
Each tuple consists of `(node1, node2, edge factor, region)`

If the vector has length 0, the grid is boundary conforming Delaunay
with respect to each cell region. This means that up to `tol`, all
edge form factors are nonnegative.
