# System

The computational grid required is assumed to correspond to a domain
``\Omega=\cup_{r=1}^{n_\Omega} \Omega_r`` 

Grids for VoronoiFVM are managed by the packages [ExtendableGrids.jl](https://github.com/WIAS-PDELib/ExtendableGrids.jl)
and [SimplexGridFactory.jl](https://github.com/WIAS-PDELib/SimplexGridFactory.jl)


with boundary  ``\partial\Omega=\Gamma=\cup_{b=1}^{n_\Gamma} \Gamma_b``.

The subdomains ``\Omega_r`` are called "regions" and the boundary subdomains ``\Gamma_b`` are called "boundary regions".

On this complex of domains "lives"  a number of species which are either attached to a number of regions or to a number of boundary regions.

All these data, the matrix for the linear system and other things are hold together by a struct `VoronoiFVM.System`. 
This type is not exported to avoid name clashes.


## System constructors

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: System (src/vfvm_system.jl, line 215)]
signature: function System(

````
System(grid; kwargs...)
````

Create structure of type [`VoronoiFVM.System{Tv,Ti, Tm, TSpecMat<:AbstractMatrix, TSolArray<:AbstractMatrix}`](@ref)  holding data for finite volume system solution. 

Parameters: 

- `grid`: 1, 2 or 3D computational grid of type [`ExtendableGrids.ExtendableGrid`](@extref)

Keyword arguments:
- `species`: vector of integer species indices. Added to all grid regions, avoiding the need to call [`enable_species!`](@ref) for this default case.
              If it is kept empty, species have be added to the system after creation via  [`enable_species!`](@ref).
- `unknown_storage`: string or symbol.  
    Information  on  species  distribution  is kept  in  sparse  or  dense
    matrices matrices and, correspondingly, the  solution array is of type
    SparseSolutionArray  or matrix,  respectively. In  the case  of sparse
    unknown storage,  the system matrix  handles exactly those  degrees of
    freedom which correspond to unknowns.  However, handling of the sparse
    matrix  structures  for  the   bookkeeping  of  the  unknowns  creates
    overhead.
     - `:dense` :  solution vector is an  `nspecies` x `nnodes`  dense matrix
     - `:sparse` :  solution vector is an `nspecies` x `nnodes`  sparse matrix
- `matrixindextype`: Integer type. Index type for sparse matrices created in the system.
- `is_linear`: whether the system is linear or not. If it is linear, only one Newton step is used to solve it.
- `assembly`: either `:cellwise` (default) or `:edgewise`. Determine, how the assembly loop is organized.
   `:cellwise` means that the outer loop goes over grid cells (triangles, tetrahedra), and contributions to
   edge fluxes and node reactions are calculated for each cell. As a consequence, e.g. im 2D for all interior
   edges, flux functions are called twice, once for each adjacent cell. Especially in 3D, this becomes a significant
   overhead. With `:edgewise`, geometry factors of these edges are pre-assembled, and the outer assembly loops
   go over all grid edges resp. nodes, still with separate calls if neighboring cells belong to different regions.
!!! note
    It is planned to make `:edgewise` the default in a later version.

Physics keyword arguments:
- `flux`: Function.     Flux between neighboring control volumes: `flux(f,u,edge)` or `flux(f,u,edge,data)`
    should return in `f[i]` the flux of species i along the edge joining circumcenters
    of neighboring control volumes.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `storage`: Function.  Storage term (term under time derivative): `storage(f,u,node)` or `storage(f,u,node,data)` 
    It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `reaction`:  Function. Reaction term:  `reaction(f,u,node)` or `reaction(f,u,node,data)` 
    It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `edgereaction`:  Function. Edge reeaction term:  `edgereaction(f,u,edge)` or `edgereaction(f,u,edge,data)` 
    It should return in `f[i]` the reaction term for the i-th equation.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `source`:  Function. Source term: `source(f,node)` or `source(f,node,data)`.
    It should return the in `f[i]` the value of the source term for the i-th equation.
- `bflux`:  Function. Flux between neighboring control volumes on the boundary
- `breaction` Function.  Boundary reaction term:  `breaction(f,u,node)` or `breaction(f,u,node,data)` 
    Similar to reaction, but restricted to the inner or outer boundaries.
- `bcondition` Function. Alias for `breaction`.
- `bsource`: Function. Boundary source term: `bsource(f,node)` or `bsource(f,node,data)`.
    It should return in `f[i]` the value of the source term for the i-th equation.
- `bstorage`: Function.  Boundary storage term: `bstorage(f,u,node)` or `bstorage(f,u,node,data)` 
    Similar to storage, but restricted to the inner or outer boundaries.
- `generic_operator`: Function.  Generic operator  `generic_operator(f,u,sys)`. 
    This operator acts on the full solution `u` of a system. Sparsity
    is detected automatically  unless `generic_operator_sparsity` is given.
-  `generic_operator_sparsity`:  Function defining the sparsity structure of the generic operator.
    This should return the sparsity pattern of the `generic_operator`.
-  `nparams`: number of parameters the system is depending on, and with respect to which the derivatives
    need to be obtained
-  `data`:  User data (parameters).
    This allows to pass various parameters to the callback functions. If `data` is given, all callback functions
    should accept a last `data` argument. Otherwise, no data are passed explicitly, and constitutive callbacks can
    take parameters from the closure where the function is defined.
-  `matrixtype`: :sparse, :tridiagonal, :banded, :auto. Default: :sparse. :auto leads to automatic choice for dense
    solution storage depending on space dimension and number of species.

[docstring: System (src/vfvm_system.jl, line 269)]
signature: System(X::AbstractVector; kwargs...)

````
System(X; kwargs...)
````
Create an [1D grid from vector X](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 277)]
signature: System(X::AbstractVector, Y::AbstractVector; kwargs...)

````
System(X,Y; kwargs...)
````
Create a [2D grid from vectors X,Y ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 285)]
signature: System(X::AbstractVector, Y::AbstractVector, Z::AbstractVector; kwargs...)

````
System(X,Y, Z; kwargs...)
````
Create a [3D grid from vectors X,Y,Z ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: System (src/vfvm_system.jl, line 215)]
signature: function System(

````
System(grid; kwargs...)
````

Create structure of type [`VoronoiFVM.System{Tv,Ti, Tm, TSpecMat<:AbstractMatrix, TSolArray<:AbstractMatrix}`](@ref)  holding data for finite volume system solution. 

Parameters: 

- `grid`: 1, 2 or 3D computational grid of type [`ExtendableGrids.ExtendableGrid`](@extref)

Keyword arguments:
- `species`: vector of integer species indices. Added to all grid regions, avoiding the need to call [`enable_species!`](@ref) for this default case.
              If it is kept empty, species have be added to the system after creation via  [`enable_species!`](@ref).
- `unknown_storage`: string or symbol.  
    Information  on  species  distribution  is kept  in  sparse  or  dense
    matrices matrices and, correspondingly, the  solution array is of type
    SparseSolutionArray  or matrix,  respectively. In  the case  of sparse
    unknown storage,  the system matrix  handles exactly those  degrees of
    freedom which correspond to unknowns.  However, handling of the sparse
    matrix  structures  for  the   bookkeeping  of  the  unknowns  creates
    overhead.
     - `:dense` :  solution vector is an  `nspecies` x `nnodes`  dense matrix
     - `:sparse` :  solution vector is an `nspecies` x `nnodes`  sparse matrix
- `matrixindextype`: Integer type. Index type for sparse matrices created in the system.
- `is_linear`: whether the system is linear or not. If it is linear, only one Newton step is used to solve it.
- `assembly`: either `:cellwise` (default) or `:edgewise`. Determine, how the assembly loop is organized.
   `:cellwise` means that the outer loop goes over grid cells (triangles, tetrahedra), and contributions to
   edge fluxes and node reactions are calculated for each cell. As a consequence, e.g. im 2D for all interior
   edges, flux functions are called twice, once for each adjacent cell. Especially in 3D, this becomes a significant
   overhead. With `:edgewise`, geometry factors of these edges are pre-assembled, and the outer assembly loops
   go over all grid edges resp. nodes, still with separate calls if neighboring cells belong to different regions.
!!! note
    It is planned to make `:edgewise` the default in a later version.

Physics keyword arguments:
- `flux`: Function.     Flux between neighboring control volumes: `flux(f,u,edge)` or `flux(f,u,edge,data)`
    should return in `f[i]` the flux of species i along the edge joining circumcenters
    of neighboring control volumes.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `storage`: Function.  Storage term (term under time derivative): `storage(f,u,node)` or `storage(f,u,node,data)` 
    It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `reaction`:  Function. Reaction term:  `reaction(f,u,node)` or `reaction(f,u,node,data)` 
    It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `edgereaction`:  Function. Edge reeaction term:  `edgereaction(f,u,edge)` or `edgereaction(f,u,edge,data)` 
    It should return in `f[i]` the reaction term for the i-th equation.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `source`:  Function. Source term: `source(f,node)` or `source(f,node,data)`.
    It should return the in `f[i]` the value of the source term for the i-th equation.
- `bflux`:  Function. Flux between neighboring control volumes on the boundary
- `breaction` Function.  Boundary reaction term:  `breaction(f,u,node)` or `breaction(f,u,node,data)` 
    Similar to reaction, but restricted to the inner or outer boundaries.
- `bcondition` Function. Alias for `breaction`.
- `bsource`: Function. Boundary source term: `bsource(f,node)` or `bsource(f,node,data)`.
    It should return in `f[i]` the value of the source term for the i-th equation.
- `bstorage`: Function.  Boundary storage term: `bstorage(f,u,node)` or `bstorage(f,u,node,data)` 
    Similar to storage, but restricted to the inner or outer boundaries.
- `generic_operator`: Function.  Generic operator  `generic_operator(f,u,sys)`. 
    This operator acts on the full solution `u` of a system. Sparsity
    is detected automatically  unless `generic_operator_sparsity` is given.
-  `generic_operator_sparsity`:  Function defining the sparsity structure of the generic operator.
    This should return the sparsity pattern of the `generic_operator`.
-  `nparams`: number of parameters the system is depending on, and with respect to which the derivatives
    need to be obtained
-  `data`:  User data (parameters).
    This allows to pass various parameters to the callback functions. If `data` is given, all callback functions
    should accept a last `data` argument. Otherwise, no data are passed explicitly, and constitutive callbacks can
    take parameters from the closure where the function is defined.
-  `matrixtype`: :sparse, :tridiagonal, :banded, :auto. Default: :sparse. :auto leads to automatic choice for dense
    solution storage depending on space dimension and number of species.

[docstring: System (src/vfvm_system.jl, line 269)]
signature: System(X::AbstractVector; kwargs...)

````
System(X; kwargs...)
````
Create an [1D grid from vector X](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 277)]
signature: System(X::AbstractVector, Y::AbstractVector; kwargs...)

````
System(X,Y; kwargs...)
````
Create a [2D grid from vectors X,Y ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 285)]
signature: System(X::AbstractVector, Y::AbstractVector, Z::AbstractVector; kwargs...)

````
System(X,Y, Z; kwargs...)
````
Create a [3D grid from vectors X,Y,Z ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: System (src/vfvm_system.jl, line 215)]
signature: function System(

````
System(grid; kwargs...)
````

Create structure of type [`VoronoiFVM.System{Tv,Ti, Tm, TSpecMat<:AbstractMatrix, TSolArray<:AbstractMatrix}`](@ref)  holding data for finite volume system solution. 

Parameters: 

- `grid`: 1, 2 or 3D computational grid of type [`ExtendableGrids.ExtendableGrid`](@extref)

Keyword arguments:
- `species`: vector of integer species indices. Added to all grid regions, avoiding the need to call [`enable_species!`](@ref) for this default case.
              If it is kept empty, species have be added to the system after creation via  [`enable_species!`](@ref).
- `unknown_storage`: string or symbol.  
    Information  on  species  distribution  is kept  in  sparse  or  dense
    matrices matrices and, correspondingly, the  solution array is of type
    SparseSolutionArray  or matrix,  respectively. In  the case  of sparse
    unknown storage,  the system matrix  handles exactly those  degrees of
    freedom which correspond to unknowns.  However, handling of the sparse
    matrix  structures  for  the   bookkeeping  of  the  unknowns  creates
    overhead.
     - `:dense` :  solution vector is an  `nspecies` x `nnodes`  dense matrix
     - `:sparse` :  solution vector is an `nspecies` x `nnodes`  sparse matrix
- `matrixindextype`: Integer type. Index type for sparse matrices created in the system.
- `is_linear`: whether the system is linear or not. If it is linear, only one Newton step is used to solve it.
- `assembly`: either `:cellwise` (default) or `:edgewise`. Determine, how the assembly loop is organized.
   `:cellwise` means that the outer loop goes over grid cells (triangles, tetrahedra), and contributions to
   edge fluxes and node reactions are calculated for each cell. As a consequence, e.g. im 2D for all interior
   edges, flux functions are called twice, once for each adjacent cell. Especially in 3D, this becomes a significant
   overhead. With `:edgewise`, geometry factors of these edges are pre-assembled, and the outer assembly loops
   go over all grid edges resp. nodes, still with separate calls if neighboring cells belong to different regions.
!!! note
    It is planned to make `:edgewise` the default in a later version.

Physics keyword arguments:
- `flux`: Function.     Flux between neighboring control volumes: `flux(f,u,edge)` or `flux(f,u,edge,data)`
    should return in `f[i]` the flux of species i along the edge joining circumcenters
    of neighboring control volumes.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `storage`: Function.  Storage term (term under time derivative): `storage(f,u,node)` or `storage(f,u,node,data)` 
    It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `reaction`:  Function. Reaction term:  `reaction(f,u,node)` or `reaction(f,u,node,data)` 
    It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `edgereaction`:  Function. Edge reeaction term:  `edgereaction(f,u,edge)` or `edgereaction(f,u,edge,data)` 
    It should return in `f[i]` the reaction term for the i-th equation.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `source`:  Function. Source term: `source(f,node)` or `source(f,node,data)`.
    It should return the in `f[i]` the value of the source term for the i-th equation.
- `bflux`:  Function. Flux between neighboring control volumes on the boundary
- `breaction` Function.  Boundary reaction term:  `breaction(f,u,node)` or `breaction(f,u,node,data)` 
    Similar to reaction, but restricted to the inner or outer boundaries.
- `bcondition` Function. Alias for `breaction`.
- `bsource`: Function. Boundary source term: `bsource(f,node)` or `bsource(f,node,data)`.
    It should return in `f[i]` the value of the source term for the i-th equation.
- `bstorage`: Function.  Boundary storage term: `bstorage(f,u,node)` or `bstorage(f,u,node,data)` 
    Similar to storage, but restricted to the inner or outer boundaries.
- `generic_operator`: Function.  Generic operator  `generic_operator(f,u,sys)`. 
    This operator acts on the full solution `u` of a system. Sparsity
    is detected automatically  unless `generic_operator_sparsity` is given.
-  `generic_operator_sparsity`:  Function defining the sparsity structure of the generic operator.
    This should return the sparsity pattern of the `generic_operator`.
-  `nparams`: number of parameters the system is depending on, and with respect to which the derivatives
    need to be obtained
-  `data`:  User data (parameters).
    This allows to pass various parameters to the callback functions. If `data` is given, all callback functions
    should accept a last `data` argument. Otherwise, no data are passed explicitly, and constitutive callbacks can
    take parameters from the closure where the function is defined.
-  `matrixtype`: :sparse, :tridiagonal, :banded, :auto. Default: :sparse. :auto leads to automatic choice for dense
    solution storage depending on space dimension and number of species.

[docstring: System (src/vfvm_system.jl, line 269)]
signature: System(X::AbstractVector; kwargs...)

````
System(X; kwargs...)
````
Create an [1D grid from vector X](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 277)]
signature: System(X::AbstractVector, Y::AbstractVector; kwargs...)

````
System(X,Y; kwargs...)
````
Create a [2D grid from vectors X,Y ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 285)]
signature: System(X::AbstractVector, Y::AbstractVector, Z::AbstractVector; kwargs...)

````
System(X,Y, Z; kwargs...)
````
Create a [3D grid from vectors X,Y,Z ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: System (src/vfvm_system.jl, line 215)]
signature: function System(

````
System(grid; kwargs...)
````

Create structure of type [`VoronoiFVM.System{Tv,Ti, Tm, TSpecMat<:AbstractMatrix, TSolArray<:AbstractMatrix}`](@ref)  holding data for finite volume system solution. 

Parameters: 

- `grid`: 1, 2 or 3D computational grid of type [`ExtendableGrids.ExtendableGrid`](@extref)

Keyword arguments:
- `species`: vector of integer species indices. Added to all grid regions, avoiding the need to call [`enable_species!`](@ref) for this default case.
              If it is kept empty, species have be added to the system after creation via  [`enable_species!`](@ref).
- `unknown_storage`: string or symbol.  
    Information  on  species  distribution  is kept  in  sparse  or  dense
    matrices matrices and, correspondingly, the  solution array is of type
    SparseSolutionArray  or matrix,  respectively. In  the case  of sparse
    unknown storage,  the system matrix  handles exactly those  degrees of
    freedom which correspond to unknowns.  However, handling of the sparse
    matrix  structures  for  the   bookkeeping  of  the  unknowns  creates
    overhead.
     - `:dense` :  solution vector is an  `nspecies` x `nnodes`  dense matrix
     - `:sparse` :  solution vector is an `nspecies` x `nnodes`  sparse matrix
- `matrixindextype`: Integer type. Index type for sparse matrices created in the system.
- `is_linear`: whether the system is linear or not. If it is linear, only one Newton step is used to solve it.
- `assembly`: either `:cellwise` (default) or `:edgewise`. Determine, how the assembly loop is organized.
   `:cellwise` means that the outer loop goes over grid cells (triangles, tetrahedra), and contributions to
   edge fluxes and node reactions are calculated for each cell. As a consequence, e.g. im 2D for all interior
   edges, flux functions are called twice, once for each adjacent cell. Especially in 3D, this becomes a significant
   overhead. With `:edgewise`, geometry factors of these edges are pre-assembled, and the outer assembly loops
   go over all grid edges resp. nodes, still with separate calls if neighboring cells belong to different regions.
!!! note
    It is planned to make `:edgewise` the default in a later version.

Physics keyword arguments:
- `flux`: Function.     Flux between neighboring control volumes: `flux(f,u,edge)` or `flux(f,u,edge,data)`
    should return in `f[i]` the flux of species i along the edge joining circumcenters
    of neighboring control volumes.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `storage`: Function.  Storage term (term under time derivative): `storage(f,u,node)` or `storage(f,u,node,data)` 
    It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `reaction`:  Function. Reaction term:  `reaction(f,u,node)` or `reaction(f,u,node,data)` 
    It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `edgereaction`:  Function. Edge reeaction term:  `edgereaction(f,u,edge)` or `edgereaction(f,u,edge,data)` 
    It should return in `f[i]` the reaction term for the i-th equation.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `source`:  Function. Source term: `source(f,node)` or `source(f,node,data)`.
    It should return the in `f[i]` the value of the source term for the i-th equation.
- `bflux`:  Function. Flux between neighboring control volumes on the boundary
- `breaction` Function.  Boundary reaction term:  `breaction(f,u,node)` or `breaction(f,u,node,data)` 
    Similar to reaction, but restricted to the inner or outer boundaries.
- `bcondition` Function. Alias for `breaction`.
- `bsource`: Function. Boundary source term: `bsource(f,node)` or `bsource(f,node,data)`.
    It should return in `f[i]` the value of the source term for the i-th equation.
- `bstorage`: Function.  Boundary storage term: `bstorage(f,u,node)` or `bstorage(f,u,node,data)` 
    Similar to storage, but restricted to the inner or outer boundaries.
- `generic_operator`: Function.  Generic operator  `generic_operator(f,u,sys)`. 
    This operator acts on the full solution `u` of a system. Sparsity
    is detected automatically  unless `generic_operator_sparsity` is given.
-  `generic_operator_sparsity`:  Function defining the sparsity structure of the generic operator.
    This should return the sparsity pattern of the `generic_operator`.
-  `nparams`: number of parameters the system is depending on, and with respect to which the derivatives
    need to be obtained
-  `data`:  User data (parameters).
    This allows to pass various parameters to the callback functions. If `data` is given, all callback functions
    should accept a last `data` argument. Otherwise, no data are passed explicitly, and constitutive callbacks can
    take parameters from the closure where the function is defined.
-  `matrixtype`: :sparse, :tridiagonal, :banded, :auto. Default: :sparse. :auto leads to automatic choice for dense
    solution storage depending on space dimension and number of species.

[docstring: System (src/vfvm_system.jl, line 269)]
signature: System(X::AbstractVector; kwargs...)

````
System(X; kwargs...)
````
Create an [1D grid from vector X](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 277)]
signature: System(X::AbstractVector, Y::AbstractVector; kwargs...)

````
System(X,Y; kwargs...)
````
Create a [2D grid from vectors X,Y ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 285)]
signature: System(X::AbstractVector, Y::AbstractVector, Z::AbstractVector; kwargs...)

````
System(X,Y, Z; kwargs...)
````
Create a [3D grid from vectors X,Y,Z ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor

[docstring: update_grid! (src/vfvm_system.jl, line 607)]
signature: function update_grid!(system::AbstractSystem; grid = system.grid)

````
update_grid!(system; grid=system.grid)
````

Update grid (e.g. after rescaling of coordinates).
Uses a lock to ensure parallel access.

[docstring: physics! (src/vfvm_system.jl, line 292)]
signature: function physics!(system, physics)

    physics!(system,physics)

Replace System's physics data

[docstring: physics! (src/vfvm_system.jl, line 302)]
signature: function physics!(system; kwargs...)

   physics!(system; kwargs...)

Replace System's physics data.


## Adding species by species numbers
[docstring: enable_species! (src/vfvm_system.jl, line 433)]
signature: function enable_species!(system::AbstractSystem, ispec::Integer, regions::AbstractVector)

````
enable_species!(system,ispec,regions)
````

Add species `ispec` to a list of bulk regions. Species numbers for
bulk and boundary species have to be distinct. 
Once a species has been added, it cannot be removed.

[docstring: enable_species! (src/vfvm_system.jl, line 467)]
signature: function enable_species!(sys::AbstractSystem; species = nothing, regions = nothing)

````
enable_species!(system; kwargs...)
````

Keyword arguments:
- `species`: Integer or vector of integers. Species to be added to the system.
- `regions`: Vector of integers. Regions, where these species shall be added.If `nothing`, they are added to all species.
Once a species has been added, it cannot be removed.

[docstring: enable_species! (src/vfvm_system.jl, line 433)]
signature: function enable_species!(system::AbstractSystem, ispec::Integer, regions::AbstractVector)

````
enable_species!(system,ispec,regions)
````

Add species `ispec` to a list of bulk regions. Species numbers for
bulk and boundary species have to be distinct. 
Once a species has been added, it cannot be removed.

[docstring: enable_species! (src/vfvm_system.jl, line 467)]
signature: function enable_species!(sys::AbstractSystem; species = nothing, regions = nothing)

````
enable_species!(system; kwargs...)
````

Keyword arguments:
- `species`: Integer or vector of integers. Species to be added to the system.
- `regions`: Vector of integers. Regions, where these species shall be added.If `nothing`, they are added to all species.
Once a species has been added, it cannot be removed.

[docstring: enable_boundary_species! (src/vfvm_system.jl, line 492)]
signature: function enable_boundary_species!(system::AbstractSystem, ispec::Integer, bregions::AbstractVector)

````
enable_boundary_species!(system,ispec,regions)
````

Add species `ispec` to a list of boundary regions. Species numbers for
bulk and boundary species have to be distinct.
Once a species has been added, it cannot be removed.

[docstring: is_boundary_species (src/vfvm_system.jl, line 395)]
signature: function is_boundary_species(system::AbstractSystem, ispec)

````
is_boundary_species(AbstractSystem, ispec) -> Bool
````

Check if species number corresponds to a boundary species.

[docstring: is_bulk_species (src/vfvm_system.jl, line 413)]
signature: function is_bulk_species(system::AbstractSystem, ispec)

````
is_bulk_species(AbstractSystem, ispec) -> Bool
````

Check if species number corresponds to a bulk species.



## Allocation warnings

The code checks for allocations in the assembly loop. 
Care has been taken to ensure that allocations in the assembly loop don't emerge
from VoronoiFVM.jl code.

If allocations occur in the assembly  loop, they happen in the physics
callbacks.  The corresponding warnings can bee switched off by passing
a  verbosity strings  without  'a'  to the  solver.   If  no data  are
allocated in the physics callbacks, these allocations are probably due to 
type instabilities in physics callbacks.  Type instabilities
can be debugged via the `@time`  macro applied to expressions in a
physics callback.

The following  cases provide some ideas  where to look for  reasons of
the problem and possible remedies:

Case 1: a parameter changes its value, and Julia is not sure about the type.
```julia
eps=1.0

flux(f,u,edge)
    f[1]=eps*(u[1,1]-[1,2])
end
... solve etc ...
eps=2.0
```
Remedy: use a type annotation `eps::Float64=...` to signalize your intent to Julia.
This behaviour is explained in the [Julia documentation](https://docs.julialang.org/en/v1/manual/performance-tips/#man-performance-captured).



Case 2: variables in the closure have the same name as a variable
introduced in a callback.
```julia
flux(f,u,edge)
    x=(u[1,1]-[1,2])
    f[1]=x
end

... create etc ...

x=solve(...)
```
Remedy: rename e.g. `x=solve()` to `sol=solve()`



## Various tools

[docstring: num_dof (src/vfvm_system.jl, line 1059)]
signature: function num_dof(system::AbstractSystem) end

$(SIGNATURES)

Number of degrees of freedom for system.

[docstring: num_species (src/vfvm_geometryitems.jl, line 647)]
signature: @inline num_species(edge::AbstractEdge)

$(TYPEDSIGNATURES)

  Return number of species for edge

[docstring: num_species (src/vfvm_system.jl, line 832)]
signature: num_species(system::AbstractSystem)

$(SIGNATURES)

Number of species in system

[docstring: num_species (src/vfvm_system.jl, line 941)]
signature: num_species(a::AbstractArray)

$(SIGNATURES)

Number of species (size of first dimension) of solution array.

[docstring: data (src/vfvm_physics.jl, line 180)]
signature: data::Data

User data (parameters).
This allows to pass various parameters to the callback functions.

[docstring: data (src/vfvm_state.jl, line 29)]
signature: data::TData

User data 

[docstring: data (src/vfvm_system.jl, line 840)]
signature: data(system::AbstractSystem)

$(SIGNATURES)

Retrieve user data record.

[docstring: unknowns (src/vfvm_impedance.jl, line 201)]
signature: unknowns(impedance_system::ImpedanceSystem{Tv}) where {Tv}

$(SIGNATURES)

Create a vector of unknowns of the impedance system

[docstring: unknowns (src/vfvm_system.jl, line 1085)]
signature: unknowns(system::AbstractSystem{Tv}; inival = zero(Tv), inifunc = nothing) where {Tv}

    unknowns(system; inival=0, inifunc = nothing)

Create a solution vector for system.
`inival` can be  specified as `undef`. `inifunc` should have the same signature
as a source term.

[docstring: unknowns (src/vfvm_system.jl, line 1094)]
signature: function unknowns(Tu::Type, system::AbstractSystem; inival = zero(Tu), inifunc = nothing) end

    unknowns(Tu, system; inival=0, inifunc = nothing)

Create a solution vector for system with elements of type `Tu`.
`inival` can be  specified as `undef`. `inifunc` should have the same signature
as a source term.

[docstring: unknowns (src/vfvm_impedance.jl, line 201)]
signature: unknowns(impedance_system::ImpedanceSystem{Tv}) where {Tv}

$(SIGNATURES)

Create a vector of unknowns of the impedance system

[docstring: unknowns (src/vfvm_system.jl, line 1085)]
signature: unknowns(system::AbstractSystem{Tv}; inival = zero(Tv), inifunc = nothing) where {Tv}

    unknowns(system; inival=0, inifunc = nothing)

Create a solution vector for system.
`inival` can be  specified as `undef`. `inifunc` should have the same signature
as a source term.

[docstring: unknowns (src/vfvm_system.jl, line 1094)]
signature: function unknowns(Tu::Type, system::AbstractSystem; inival = zero(Tu), inifunc = nothing) end

    unknowns(Tu, system; inival=0, inifunc = nothing)

Create a solution vector for system with elements of type `Tu`.
`inival` can be  specified as `undef`. `inifunc` should have the same signature
as a source term.

[docstring: map (src/vfvm_system.jl, line 1198)]
signature: function Base.map(inifunc::TF, sys::System) where {TF <: Function}

$(SIGNATURES)

Create a solution vector for system using the callback `inifunc` which has the same
signature as a source term.

[docstring: map (src/vfvm_system.jl, line 1207)]
signature: function Base.map(inival::TI, sys::System) where {TI <: Number}

$(SIGNATURES)

Create a solution vector for system using a constant initial value

[docstring: map! (src/vfvm_system.jl, line 1216)]
signature: function Base.map!(

$(SIGNATURES)

Map `inifunc` onto solution array `U`

[docstring: isunknownsof (src/vfvm_system.jl, line 1074)]
signature: isunknownsof(u::Any, sys::AbstractSystem)

$(SIGNATURES)

Detect if array fits to the system.

[docstring: reshape (src/vfvm_diffeq_interface.jl, line 212)]
signature: function Base.reshape(sol::AbstractDiffEqArray, sys::AbstractSystem; times = nothing, state = nothing)

    reshape(ode_solution, system; times=nothing, state=nothing)
Create a [`TransientSolution`](@ref) from the output of the ode solver which
reflects the species structure of the system ignored by the ODE solver.
Howvever the interpolation behind `reshaped_sol(t)` will be linear and ignores the possibility
of higher order interpolations with `ode_sol`.

If `times` is specified, the (possibly higher order) interpolated solution at the given moments of time will be returned.

Defined in VoronoiFVM.jl.

[docstring: reshape (src/vfvm_system.jl, line 1251)]
signature: function Base.reshape(v::AbstractVector, system::AbstractSystem) end

$(SIGNATURES)

Reshape vector to fit as solution to system.


## Types

[docstring: AbstractSystem (src/VoronoiFVM.jl, line 139)]
signature: abstract type AbstractSystem{Tv <: Number, Tc <: Number, Ti <: Integer, Tm <: Integer} end

$(TYPEDEF)

Abstract type for finite volume system structure.

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: System (src/vfvm_system.jl, line 215)]
signature: function System(

````
System(grid; kwargs...)
````

Create structure of type [`VoronoiFVM.System{Tv,Ti, Tm, TSpecMat<:AbstractMatrix, TSolArray<:AbstractMatrix}`](@ref)  holding data for finite volume system solution. 

Parameters: 

- `grid`: 1, 2 or 3D computational grid of type [`ExtendableGrids.ExtendableGrid`](@extref)

Keyword arguments:
- `species`: vector of integer species indices. Added to all grid regions, avoiding the need to call [`enable_species!`](@ref) for this default case.
              If it is kept empty, species have be added to the system after creation via  [`enable_species!`](@ref).
- `unknown_storage`: string or symbol.  
    Information  on  species  distribution  is kept  in  sparse  or  dense
    matrices matrices and, correspondingly, the  solution array is of type
    SparseSolutionArray  or matrix,  respectively. In  the case  of sparse
    unknown storage,  the system matrix  handles exactly those  degrees of
    freedom which correspond to unknowns.  However, handling of the sparse
    matrix  structures  for  the   bookkeeping  of  the  unknowns  creates
    overhead.
     - `:dense` :  solution vector is an  `nspecies` x `nnodes`  dense matrix
     - `:sparse` :  solution vector is an `nspecies` x `nnodes`  sparse matrix
- `matrixindextype`: Integer type. Index type for sparse matrices created in the system.
- `is_linear`: whether the system is linear or not. If it is linear, only one Newton step is used to solve it.
- `assembly`: either `:cellwise` (default) or `:edgewise`. Determine, how the assembly loop is organized.
   `:cellwise` means that the outer loop goes over grid cells (triangles, tetrahedra), and contributions to
   edge fluxes and node reactions are calculated for each cell. As a consequence, e.g. im 2D for all interior
   edges, flux functions are called twice, once for each adjacent cell. Especially in 3D, this becomes a significant
   overhead. With `:edgewise`, geometry factors of these edges are pre-assembled, and the outer assembly loops
   go over all grid edges resp. nodes, still with separate calls if neighboring cells belong to different regions.
!!! note
    It is planned to make `:edgewise` the default in a later version.

Physics keyword arguments:
- `flux`: Function.     Flux between neighboring control volumes: `flux(f,u,edge)` or `flux(f,u,edge,data)`
    should return in `f[i]` the flux of species i along the edge joining circumcenters
    of neighboring control volumes.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `storage`: Function.  Storage term (term under time derivative): `storage(f,u,node)` or `storage(f,u,node,data)` 
    It should return in `f[i]` the storage term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `reaction`:  Function. Reaction term:  `reaction(f,u,node)` or `reaction(f,u,node,data)` 
    It should return in `f[i]` the reaction term for the i-th equation. `u[i]` contains the value of
    the i-th unknown.
- `edgereaction`:  Function. Edge reeaction term:  `edgereaction(f,u,edge)` or `edgereaction(f,u,edge,data)` 
    It should return in `f[i]` the reaction term for the i-th equation.  For species i,`u[i,1]` and `u[i,2]` contain the unknown values at the corresponding ends of the edge.
- `source`:  Function. Source term: `source(f,node)` or `source(f,node,data)`.
    It should return the in `f[i]` the value of the source term for the i-th equation.
- `bflux`:  Function. Flux between neighboring control volumes on the boundary
- `breaction` Function.  Boundary reaction term:  `breaction(f,u,node)` or `breaction(f,u,node,data)` 
    Similar to reaction, but restricted to the inner or outer boundaries.
- `bcondition` Function. Alias for `breaction`.
- `bsource`: Function. Boundary source term: `bsource(f,node)` or `bsource(f,node,data)`.
    It should return in `f[i]` the value of the source term for the i-th equation.
- `bstorage`: Function.  Boundary storage term: `bstorage(f,u,node)` or `bstorage(f,u,node,data)` 
    Similar to storage, but restricted to the inner or outer boundaries.
- `generic_operator`: Function.  Generic operator  `generic_operator(f,u,sys)`. 
    This operator acts on the full solution `u` of a system. Sparsity
    is detected automatically  unless `generic_operator_sparsity` is given.
-  `generic_operator_sparsity`:  Function defining the sparsity structure of the generic operator.
    This should return the sparsity pattern of the `generic_operator`.
-  `nparams`: number of parameters the system is depending on, and with respect to which the derivatives
    need to be obtained
-  `data`:  User data (parameters).
    This allows to pass various parameters to the callback functions. If `data` is given, all callback functions
    should accept a last `data` argument. Otherwise, no data are passed explicitly, and constitutive callbacks can
    take parameters from the closure where the function is defined.
-  `matrixtype`: :sparse, :tridiagonal, :banded, :auto. Default: :sparse. :auto leads to automatic choice for dense
    solution storage depending on space dimension and number of species.

[docstring: System (src/vfvm_system.jl, line 269)]
signature: System(X::AbstractVector; kwargs...)

````
System(X; kwargs...)
````
Create an [1D grid from vector X](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 277)]
signature: System(X::AbstractVector, Y::AbstractVector; kwargs...)

````
System(X,Y; kwargs...)
````
Create a [2D grid from vectors X,Y ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 285)]
signature: System(X::AbstractVector, Y::AbstractVector, Z::AbstractVector; kwargs...)

````
System(X,Y, Z; kwargs...)
````
Create a [3D grid from vectors X,Y,Z ](https://WIAS-PDELib.github.io/ExtendableGrids.jl/stable/gridconstructors/) and call  [`VoronoiFVM.System(grid::ExtendableGrid; kwargs...)`](@ref).

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor



## Legacy API
[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 487)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val; penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode,ispec,ireg,val)

Set Dirichlet boundary condition for species ispec at boundary ibc.

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 504)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0, penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode; kwargs...)

Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value 

[docstring: boundary_dirichlet! (src/vfvm_quantities.jl, line 259)]
signature: function boundary_dirichlet!(sys::AbstractSystem, q::DiscontinuousQuantity, ibc, v)

    boundary_dirichlet(system, quantity, ibc, value)

Set Dirichlet boundary `value` for `quantity` at boundary `ibc`.

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 853)]
signature: function boundary_dirichlet!(system::AbstractSystem{Tv}, ispec, ibc, v) where {Tv}

$(SIGNATURES)

Set Dirichlet boundary condition for species ispec at boundary ibc:

``u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 870)]
signature: function boundary_dirichlet!(system::AbstractSystem; species = 1, region = 1, value = 0)

      boundary_dirichlet!(system; kwargs...)

Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 487)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val; penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode,ispec,ireg,val)

Set Dirichlet boundary condition for species ispec at boundary ibc.

[docstring: boundary_dirichlet! (src/vfvm_physics.jl, line 504)]
signature: function boundary_dirichlet!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0, penalty = bnode.Dirichlet)

     boundary_dirichlet!(y,u,bnode; kwargs...)

Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value 

[docstring: boundary_dirichlet! (src/vfvm_quantities.jl, line 259)]
signature: function boundary_dirichlet!(sys::AbstractSystem, q::DiscontinuousQuantity, ibc, v)

    boundary_dirichlet(system, quantity, ibc, value)

Set Dirichlet boundary `value` for `quantity` at boundary `ibc`.

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 853)]
signature: function boundary_dirichlet!(system::AbstractSystem{Tv}, ispec, ibc, v) where {Tv}

$(SIGNATURES)

Set Dirichlet boundary condition for species ispec at boundary ibc:

``u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_dirichlet! (src/vfvm_system.jl, line 870)]
signature: function boundary_dirichlet!(system::AbstractSystem; species = 1, region = 1, value = 0)

      boundary_dirichlet!(system; kwargs...)

Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 533)]
signature: boundary_neumann!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val)

     boundary_neumann!(y,u,bnode,ispec,ireg,val)

Set Neumann boundary condition for species ispec at boundary ibc.

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 542)]
signature: function boundary_neumann!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0)

     boundary_neumann!(y,u,bnode; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value

[docstring: boundary_neumann! (src/vfvm_system.jl, line 885)]
signature: function boundary_neumann!(system::AbstractSystem, ispec, ibc, v)

$(SIGNATURES)

Set Neumann boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n=v`` on ``\\Gamma_{ibc}``
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_system.jl, line 900)]
signature: boundary_neumann!(system::AbstractSystem; species = 0, region = 0, value = 0)

      boundary_neumann!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 533)]
signature: boundary_neumann!(y, u, bnode::AbstractGeometryItem, ispec, ireg, val)

     boundary_neumann!(y,u,bnode,ispec,ireg,val)

Set Neumann boundary condition for species ispec at boundary ibc.

[docstring: boundary_neumann! (src/vfvm_physics.jl, line 542)]
signature: function boundary_neumann!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, value = 0)

     boundary_neumann!(y,u,bnode; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `value`: value

[docstring: boundary_neumann! (src/vfvm_system.jl, line 885)]
signature: function boundary_neumann!(system::AbstractSystem, ispec, ibc, v)

$(SIGNATURES)

Set Neumann boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n=v`` on ``\\Gamma_{ibc}``
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_neumann! (src/vfvm_system.jl, line 900)]
signature: boundary_neumann!(system::AbstractSystem; species = 0, region = 0, value = 0)

      boundary_neumann!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_physics.jl, line 552)]
signature: boundary_robin!(y, u, bnode::AbstractGeometryItem, ispec, ireg, fac, val)

     boundary_robin!(y,u,bnode,ispec,ireg,fac,val)

Set Robin boundary condition for species ispec at boundary ibc.

[docstring: boundary_robin! (src/vfvm_physics.jl, line 562)]
signature: function boundary_robin!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, factor = 0, value = 0)

     boundary_robin!(y,u,bnode, args...; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `factor`: factor
- `value`: value

[docstring: boundary_robin! (src/vfvm_system.jl, line 914)]
signature: function boundary_robin!(system::AbstractSystem, ispec, ibc, α, v)

$(SIGNATURES)

Set Robin boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n + \\alpha u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_system.jl, line 930)]
signature: function boundary_robin!(system::AbstractSystem; species = 0, region = 0, factor = 0, value = 0)

      boundary_robin!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `factor`: factor
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_physics.jl, line 552)]
signature: boundary_robin!(y, u, bnode::AbstractGeometryItem, ispec, ireg, fac, val)

     boundary_robin!(y,u,bnode,ispec,ireg,fac,val)

Set Robin boundary condition for species ispec at boundary ibc.

[docstring: boundary_robin! (src/vfvm_physics.jl, line 562)]
signature: function boundary_robin!(y, u, bnode::AbstractGeometryItem; species = 1, region = bnode.region, factor = 0, value = 0)

     boundary_robin!(y,u,bnode, args...; kwargs...)
Keyword argument version:
- `species`: species number. Default: 1
- `region`: boundary region number. By default, all boundary regions.
- `factor`: factor
- `value`: value

[docstring: boundary_robin! (src/vfvm_system.jl, line 914)]
signature: function boundary_robin!(system::AbstractSystem, ispec, ibc, α, v)

$(SIGNATURES)

Set Robin boundary condition for species ispec at boundary ibc:

``\\mathrm{flux}_{ispec}\\cdot \\vec n + \\alpha u_{ispec}=v`` on ``\\Gamma_{ibc}``

!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: boundary_robin! (src/vfvm_system.jl, line 930)]
signature: function boundary_robin!(system::AbstractSystem; species = 0, region = 0, factor = 0, value = 0)

      boundary_robin!(system; kwargs...)
Keyword argument version:
- `species`: species number
- `region`: region number
- `factor`: factor
- `value`: value
!!! info  
    Starting with version 0.14, it is preferable to define boundary conditions within the `bcondition` physics callback

[docstring: DenseSystem (src/vfvm_system.jl, line 130)]
signature: const DenseSystem

    const DenseSystem

Type alias for system with dense matrix based species management

[docstring: DenseSystem (src/vfvm_system.jl, line 1307)]
signature: function DenseSystem(grid, physics::Physics; matrixindextype = Int64)

$(SIGNATURES)

Constructor for DenseSystem.
!!! compat  
    Will be removed in future versions

[docstring: SparseSystem (src/vfvm_system.jl, line 140)]
signature: const SparseSystem

    const SparseSystem

Type alias for system with sparse matrix based species management

[docstring: SparseSystem (src/vfvm_system.jl, line 1318)]
signature: function SparseSystem(grid, physics::Physics; matrixindextype = Int64)

$(SIGNATURES)

Constructor for SparseSystem.
!!! compat  
    Will be removed in future versions
