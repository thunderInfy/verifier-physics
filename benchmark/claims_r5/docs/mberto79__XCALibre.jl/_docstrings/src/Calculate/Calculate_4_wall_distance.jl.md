# Docstrings from src/Calculate/Calculate_4_wall_distance.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: MeshWave (src/Calculate/Calculate_4_wall_distance.jl, line 19)]
signature: struct MeshWave <: AbstractWallDistance end

    MeshWave <: AbstractWallDistance

Geometric wall distance (default). Each cell carries the location of its nearest wall point
and the Euclidean distance to it. Cells touching a wall node start from the exact closest
point on the wall faces through their nodes; sweeps over the internal faces then let a cell
take a neighbour's wall point whenever that point is closer, until no cell changes. Each sweep only reads face
neighbours, so it runs unchanged on distributed meshes (one halo exchange per sweep) and the
result does not depend on the partitioning.

### Example
- `RANS{KOmegaSST}(walls=(:wall,), wall_distance=MeshWave())`

[docstring: @kwdef (src/Calculate/Calculate_4_wall_distance.jl, line 31)]
signature: Base.@kwdef struct Poisson <: AbstractWallDistance

    Poisson(; iterations=1000) <: AbstractWallDistance

Wall distance from the solution φ of ∇²φ = -1 (φ = 0 on walls), y = -|∇φ| + √(|∇φ|² + 2φ).
It needs `solvers.y` and `schemes.y` in the configuration. Exact for a single plane wall, it
loses accuracy away from walls, e.g. upstream of a leading edge.

### Example
- `RANS{KOmegaSST}(walls=(:wall,), wall_distance=Poisson(iterations=2000))`

[docstring: wall_distance! (src/Calculate/Calculate_4_wall_distance.jl, line 42)]
signature: wall_distance!(model, walls, config; method::AbstractWallDistance=MeshWave()) =

    wall_distance!(model, walls, config; method=MeshWave())

Compute the wall distance `model.turbulence.y` to the patches named in `walls` with `method`
(`MeshWave()` or `Poisson()`). Returns a new `Configuration` whose boundaries include the
conditions of `y`.
