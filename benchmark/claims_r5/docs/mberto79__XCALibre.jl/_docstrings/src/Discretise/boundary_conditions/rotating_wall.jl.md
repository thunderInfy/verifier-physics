# Docstrings from src/Discretise/boundary_conditions/rotating_wall.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: RotatingWall (src/Discretise/boundary_conditions/rotating_wall.jl, line 16)]
signature: struct RotatingWall{I,V,R<:UnitRange} <: AbstractPhysicalConstraint

    RotatingWall <: AbstractPhysicalConstraint

RotatingWall boundary condition model for no-slip  for rotating RotatingWalls (rotating around an axis). It has been strictly implemented to work with vectors only. 

# Inputs
- `rpm` provides the rotating speed (internally converted to radian/second)
- `centre` vector indicating the location of the rotation centre e.g. [0,0,0]
- `axis` unit vector indicating the rotation axis e.g. [1,0,0]

# Example
    RotatingWall(:inner_wall, rpm=100, centre=[0,0,0], axis=[0,0,1])
