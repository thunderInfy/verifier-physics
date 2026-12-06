# Docstrings from src/meshstructure.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: createMesh1D (src/meshstructure.jl, line 28)]
signature: function createMesh1D(Nx::Int, Width::Real)

m = createMesh1D(Nx::Int, Width::Real)
It creates a uniform mesh on a 1D Cartesian domain.

Inputs:

   + Nx: number of cells in the domain (integer)
	 + Width: width or length of the domain (Real)

Outputs:

   + m: a mesh structure

Usage:
```
Nx=10
Lx=1.0
m=createMesh1D(Nx, Lx)
```

[docstring: createMesh1D (src/meshstructure.jl, line 69)]
signature: function createMesh1D(facelocationX::Array{T,1}) where T<:Real

m = createMesh1D(facelocationX::Array{Real,1})
It creates a non/uniform mesh on a 1D Cartesian domain.

Inputs:

   + facelocationX: location of the the cell boundaries on
	 the x-axis.

Outputs:

   + m: a mesh structure

Usage:
```
	x= [0.0, 1.0, 1.4, 2.5, 4.1, 6.0, 10.0]
	m=createMesh1D(x)
```

[docstring: createMeshCylindrical1D (src/meshstructure.jl, line 111)]
signature: function createMeshCylindrical1D(Nr::Int, Radius::Real)

m = createMeshCylindrical1D(Nr::Int, Radius::Real)
It creates a uniform mesh on a 1D Radial domain.

Inputs:

   + Nr: number of cells in the domain (integer)
	 + Radius: Radius of the domain (Real)

Outputs:

   + m: a mesh structure

Usage:

Nr=10
R=1.0
m=createMesh1D(Nr, R)

[docstring: createMeshCylindrical1D (src/meshstructure.jl, line 148)]
signature: function createMeshCylindrical1D(facelocationR::Array{T,1}) where T<:Real

m = createMeshCylindrical1D(facelocationR::Array{Real,1})
It creates a non/uniform mesh on a 1D radial domain.

Inputs:

   + facelocationX: location of the the cell boundaries on
	 the r-axis.

Outputs:

   + m: a mesh structure

Usage:

	r= [0.1, 1.0, 1.4, 2.5, 4.1, 6.0, 10.0]
	m=createMeshCylindrical1D(r)

[docstring: createMesh2D (src/meshstructure.jl, line 195)]
signature: function createMesh2D(Nx::Int, Ny::Int, Width::Real, Height::Real)

m = createMesh2D(Nx::Int, Ny::Int, Width::Real, Height::Real)
It creates a uniform mesh on a 2D Cartesian domain.

Inputs:

   + Nx: number of cells in the x-direction (integer)
   + Ny: number of cells in the y-direction (integer)
	 + Width: length of the domain in the x-direction (Real)
   + Height: length of the domain in the y-direction (Real)

Outputs:

   + m: a mesh structure

Usage:

Nx=10
Ny=15
Lx=1.0
Ly=2.5
m=createMesh2D(Nx, Ny, Lx, Ly)
