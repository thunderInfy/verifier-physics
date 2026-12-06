# Docstrings from src/meshes/RadialMeshes/spiral.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: spiral_mesh (src/meshes/RadialMeshes/spiral.jl, line 7)]
signature: function spiral_mesh(n_angular_sections = 10, nrotations = 5; spacing = 0, start = 2π, A = 1.0, C = 0.0, kwarg...)

    mesh = spiral_mesh(10, 3, spacing = [0.0, 0.5, 1.0])

Spiral mesh generator. Generates a spiral mesh in 2D with an optional "spacing"
subdiscretization between each segment.
