# Physical space

A struct `set <: AbstractPhysicalSpace` defines the geometric setup of a simulation.
For the structured topology, structs for 1 and 2 dimensional physical space are built.
[docstring: PSpace1D (example/gas/sod_from_scratch.jl, line 36)]
signature: struct PSpace1D{TR,TI,TA}

Structure of physical space

[docstring: PSpace1D (example/gas/sod_from_scratch.jl, line 47)]
signature: function PSpace1D(X0, X1, NX)

Generate uniform mesh

[code block removed]
It contains:
- x0 (y0): location of starting point
- x1 (y1): location of ending point
- nx (ny): number of cells in one direction
- x (y): locations of middle points of all cells
- dx (dy): intervals of all cell points

Besides, a unstrctured mesh struct is built, which supports 1-3 dimensional geometries.
[code block removed]
It can be created by the built-in mesh reader.
[code block removed]
