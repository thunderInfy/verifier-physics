# Docstrings from src/vfvm_system.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: System (src/vfvm_system.jl, line 16)]
signature: mutable struct System{Tv, Tc, Ti, Tm, TSpecMat <: AbstractMatrix} <: AbstractSystem{Tv, Tc, Ti, Tm}

$(TYPEDEF)

Structure holding data for finite volume system.

Subtype of [`AbstractSystem`](@ref).

Type parameters:

- TSpecMat: Type of matrix storing species information (Matrix or SparseMatrixCSC)

For the other type parameters, see [`AbstractSystem`](@ref).

$(TYPEDFIELDS)

[docstring: grid (src/vfvm_system.jl, line 20)]
signature: grid::ExtendableGrid{Tc, Ti}

Grid

[docstring: physics (src/vfvm_system.jl, line 25)]
signature: physics::Physics

Physics data

[docstring: boundary_values (src/vfvm_system.jl, line 30)]
signature: boundary_values::Array{Tv, 2}

Array of boundary condition values 

[docstring: boundary_factors (src/vfvm_system.jl, line 35)]
signature: boundary_factors::Array{Tv, 2}

Array of boundary condition factors 

[docstring: region_species (src/vfvm_system.jl, line 40)]
signature: region_species::TSpecMat

Matrix containing species numbers for inner regions

[docstring: bregion_species (src/vfvm_system.jl, line 45)]
signature: bregion_species::TSpecMat

Matrix containing species numbers for boundary regions

[docstring: node_dof (src/vfvm_system.jl, line 50)]
signature: node_dof::TSpecMat

Matrix containing degree of freedom numbers for each node

[docstring: matrixtype (src/vfvm_system.jl, line 58)]
signature: matrixtype::Symbol

- :multidiagonal  (currently disabled)
- :sparse
- :banded
- :tridiagonal

[docstring: species_homogeneous (src/vfvm_system.jl, line 63)]
signature: species_homogeneous::Bool

Flag which says if the number of unknowns per node is constant

[docstring: num_quantities (src/vfvm_system.jl, line 68)]
signature: num_quantities::Ti

Number of quantities defined on system

[docstring: num_parameters (src/vfvm_system.jl, line 73)]
signature: num_parameters::Ti

Number of parameter the system depends on.

[docstring: assembly_data (src/vfvm_system.jl, line 78)]
signature: assembly_data::Union{Nothing, AbstractAssemblyData{Tc, Ti}}

Precomputed form factors for bulk  assembly

[docstring: boundary_assembly_data (src/vfvm_system.jl, line 83)]
signature: boundary_assembly_data::AbstractAssemblyData{Tc, Ti}

Precomputed form factors for boundary assembly

[docstring: assembly_type (src/vfvm_system.jl, line 88)]
signature: assembly_type::Symbol

:edgewise or :cellwise

[docstring: is_linear (src/vfvm_system.jl, line 93)]
signature: is_linear::Bool

Is the system linear ?

[docstring: outflownoderegions (src/vfvm_system.jl, line 98)]
signature: outflownoderegions::Union{SparseMatrixCSC{Bool, Int}, Nothing}

Outflow nodes with their region numbers.

[docstring: generic_matrix_prep (src/vfvm_system.jl, line 103)]
signature: generic_matrix_prep

Sparse matrix colors etc. for generic operator handling

[docstring: generic_matrix_backend (src/vfvm_system.jl, line 108)]
signature: generic_matrix_backend

Sparsity detector backend

[docstring: is_complete (src/vfvm_system.jl, line 113)]
signature: is_complete::Bool

Has the system been completed (species information compiled)?

[docstring: gridaccesslock (src/vfvm_system.jl, line 118)]
signature: gridaccesslock::Base.ReentrantLock

Reentrant lock used for accesseing grid data in parallel regions

[docstring: DenseSystem (src/vfvm_system.jl, line 130)]
signature: const DenseSystem

    const DenseSystem

Type alias for system with dense matrix based species management

[docstring: SparseSystem (src/vfvm_system.jl, line 140)]
signature: const SparseSystem

    const SparseSystem

Type alias for system with sparse matrix based species management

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

[docstring: physics! (src/vfvm_system.jl, line 292)]
signature: function physics!(system, physics)

    physics!(system,physics)

Replace System's physics data

[docstring: physics! (src/vfvm_system.jl, line 302)]
signature: function physics!(system; kwargs...)

   physics!(system; kwargs...)

Replace System's physics data.

[docstring: addzrows (src/vfvm_system.jl, line 343)]
signature: function addzrows(matrix::Matrix, maxrow)

    addzrows(matrix,maxrow)

Return matrix with number of rows increased to maxrow, and set
the new elements to zero.

[docstring: increase_num_species! (src/vfvm_system.jl, line 371)]
signature: function increase_num_species!(system, maxspec)

     increase_num_species!(system,maxspec)

Increase number of species in system to maxspec by adding new rows to all  relevant
matrices.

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

[docstring: sysmutatelock (src/vfvm_system.jl, line 522)]
signature: const sysmutatelock

    const sysmutatelock

Reentrant lock to safeguard mutating methods [`_complete!`](@ref) and [`update_grid!`](@ref).

[docstring: _complete! (src/vfvm_system.jl, line 530)]
signature: function _complete!(system::AbstractSystem{Tv, Tc, Ti, Tm}) where {Tv, Tc, Ti, Tm}

    _complete!(system)

Update grid and compile species information for system.
Uses a lock to ensure parallel access.

[docstring: update_grid! (src/vfvm_system.jl, line 607)]
signature: function update_grid!(system::AbstractSystem; grid = system.grid)

````
update_grid!(system; grid=system.grid)
````

Update grid (e.g. after rescaling of coordinates).
Uses a lock to ensure parallel access.

[docstring: update_grid_cellwise! (src/vfvm_system.jl, line 639)]
signature: function update_grid_cellwise!(system::AbstractSystem{Tv, Tc, Ti, Tm}, grid) where {Tv, Tc, Ti, Tm}

    update_grid_cellwise!(system)

Update cellwise assembly data for new grid

[docstring: update_grid_edgewise! (src/vfvm_system.jl, line 690)]
signature: function update_grid_edgewise!(system::AbstractSystem{Tv, Tc, Ti, Tm}, grid) where {Tv, Tc, Ti, Tm}

    update_grid_edgewise!(system)

Update edgewise assembly data for new grid

[docstring: isnodespecies (src/vfvm_system.jl, line 764)]
signature: isnodespecies(system::AbstractSystem, ispec, inode)

$(SIGNATURES)

Check if species is defined in node.

[docstring: isregionspecies (src/vfvm_system.jl, line 777)]
signature: isregionspecies(system::AbstractSystem, ispec, ireg)

    $(SIGNATURES)

Check if species is defined in region.

[docstring: getnodedof (src/vfvm_system.jl, line 784)]
signature: function getnodedof end

    getnodedof(system,ispec,inode)

Get active or dummy degree of freedom associated with node and species

[docstring: firstnodedof (src/vfvm_system.jl, line 791)]
signature: function firstnodedof end

    firstnodedof(system, inode)

Get first degree of freedom associated with node.

[docstring: lastnodedof (src/vfvm_system.jl, line 798)]
signature: function lastnodedof end

    lastnodedof(system, inode)

Get last  degree of freedom associated with node.

[docstring: getspecies (src/vfvm_system.jl, line 805)]
signature: function getspecies end

    getspecies(system,idof)

Get species associated to degree of freedom

[docstring: num_species (src/vfvm_system.jl, line 832)]
signature: num_species(system::AbstractSystem)

$(SIGNATURES)

Number of species in system

[docstring: data (src/vfvm_system.jl, line 840)]
signature: data(system::AbstractSystem)

$(SIGNATURES)

Retrieve user data record.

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

[docstring: num_species (src/vfvm_system.jl, line 941)]
signature: num_species(a::AbstractArray)

$(SIGNATURES)

Number of species (size of first dimension) of solution array.

[docstring: num_dof (src/vfvm_system.jl, line 1059)]
signature: function num_dof(system::AbstractSystem) end

$(SIGNATURES)

Number of degrees of freedom for system.

[docstring: isunknownsof (src/vfvm_system.jl, line 1074)]
signature: isunknownsof(u::Any, sys::AbstractSystem)

$(SIGNATURES)

Detect if array fits to the system.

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

[docstring: Equationwise (src/vfvm_system.jl, line 1122)]
signature: struct Equationwise end

    $(TYPEDEF)

Equationwise partitioning mode.

[docstring: partitioning (src/vfvm_system.jl, line 1131)]
signature: function partitioning(system::DenseSystem, ::Equationwise)

    partitioning(system, mode)

Calculate partitioning of system unknowns to be used in block preconditioners.
Possible modes:
- [`Equationwise`](@ref)()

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

[docstring: reshape (src/vfvm_system.jl, line 1251)]
signature: function Base.reshape(v::AbstractVector, system::AbstractSystem) end

$(SIGNATURES)

Reshape vector to fit as solution to system.

[docstring: System (src/vfvm_system.jl, line 1288)]
signature: function System(

````
System(grid,physics; kwargs...)
````
Create system with physics record.
!!! info  
    Starting with version 0.14, all physics data can be passed directly to the system constructor

[docstring: DenseSystem (src/vfvm_system.jl, line 1307)]
signature: function DenseSystem(grid, physics::Physics; matrixindextype = Int64)

$(SIGNATURES)

Constructor for DenseSystem.
!!! compat  
    Will be removed in future versions

[docstring: SparseSystem (src/vfvm_system.jl, line 1318)]
signature: function SparseSystem(grid, physics::Physics; matrixindextype = Int64)

$(SIGNATURES)

Constructor for SparseSystem.
!!! compat  
    Will be removed in future versions
