```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/laplaces_equation_with_internal_dirichlet_conditions.jl"
```

````@example laplaces_equation_with_internal_dirichlet_conditions
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Laplace's Equation with Internal Dirichlet Conditions

In this tutorial, we consider Laplace's equation with some additional complexity
put into the problem via internal Dirichlet conditions:

```math
\begin{equation}
\begin{aligned}
\grad^2 u &= 0 & \vb x \in [0, 1]^2, \\
u(0, y) &= 100y & 0 \leq y \leq 1, \\
u(1, y) &= 100y & 0 \leq y \leq 1, \\
u(x, 0) &= 0 & 0 \leq x \leq 1, \\
u(x, 1) &= 100 & 0 \leq x \leq 1, \\
u(1/2, y) &= 0 & 0 \leq y \leq 2/5.
\end{aligned}
\end{equation}
```

To start with solving this problem, let us define an initial mesh.

````@example laplaces_equation_with_internal_dirichlet_conditions
using DelaunayTriangulation, FiniteVolumeMethod
tri = triangulate_rectangle(0, 1, 0, 1, 50, 50, single_boundary = false)
````

In this mesh, we don't have any points that lie exactly on the
line $\{x = 1/2, 0 \leq y \leq 2/5\}$, so we cannot enforce this
constraint exactly.[^1] Instead, we need to add these points into `tri`.
We do not need to add any constrained edges in this case, since these internal
conditions are enforced only at points.

[^1]: Of course, by defining the grid spacing appropriately we could have such points, but we just want to show here how we can add these points in if needed.
Let us now add in the points.

````@example laplaces_equation_with_internal_dirichlet_conditions
using CairoMakie
new_points = LinRange(0, 2 / 5, 250)
for y in new_points
    add_point!(tri, 1 / 2, y)
end
fig, ax, sc = triplot(tri)
fig
````

It may also help to refine the mesh slightly.

````@example laplaces_equation_with_internal_dirichlet_conditions
refine!(tri, max_area = 1e-4)
fig, ax, sc = triplot(tri)
fig
````

````@example laplaces_equation_with_internal_dirichlet_conditions
mesh = FVMGeometry(tri)
````

Now that we have the mesh, we can define the boundary conditions.
Remember that the order of the boundary indices is the bottom wall,
right wall, top wall, and then the left wall.

[code block removed]

We now need to define the internal conditions.
This is done using `InternalConditions`. First,
we need to find all the vertices that lie on
the line $\{x = 1/2, 0 \leq y \leq 2/5\}$. We could
compute these manually, but let's find them programmatically
instead for the sake of demonstration.

[code block removed]

Now that we have the vertices, we can define the internal conditions.
We need to provide `InternalConditions` with a `Dict` that maps
each vertex in `vertices` to a function index that corresponds to the
condition for that vertex. In this case, that function index
is `1` as we only have a single function.

````@example laplaces_equation_with_internal_dirichlet_conditions
ICs = InternalConditions((x, y, t, u, p) -> zero(u),
    dirichlet_nodes = Dict(vertices .=> 1))
````

Now we can define the problem. As discussed in
the [Helmholtz tutorial](helmholtz_equation_with_inhomogeneous_boundary_conditions.md),
we are looking to define a steady state problem, and so
the initial condition needs to be a suitable initial guess of
what the solution could be. Looking to the boundary and internal conditions,
one suitable guess is $u(x, y) = 100y$ with $u(1/2, y) = 0$ for $0 \leq y \leq 2/5$;
in fact, $u(x, y) = 100y$ is the solution of the problem without the internal condition.
Let us now use this to define our initial condition.

````@example laplaces_equation_with_internal_dirichlet_conditions
initial_condition = zeros(DelaunayTriangulation.num_points(tri))
for i in each_solid_vertex(tri)
    x, y = get_point(tri, i)
    initial_condition[i] = ifelse(x == 1 / 2 && 0 ≤ y ≤ 2 / 5, 0, 100y)
end
````

Now let's define the problem. The internal conditions are
provided as the third argument of `FVMProblem`.

[code block removed]

````@example laplaces_equation_with_internal_dirichlet_conditions
steady_prob = SteadyFVMProblem(prob)
````

Now let's solve the problem.

````@example laplaces_equation_with_internal_dirichlet_conditions
using SteadyStateDiffEq, LinearSolve, OrdinaryDiffEq, OrdinaryDiffEqSDIRK
sol = solve(steady_prob, DynamicSS(TRBDF2(linsolve = KLUFactorization())))
sol |> tc #hide
````

````@example laplaces_equation_with_internal_dirichlet_conditions
fig, ax, sc = tricontourf(tri, sol.u, levels = LinRange(0, 100, 28))
tightlimits!(ax)
fig
````

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/laplaces_equation_with_internal_dirichlet_conditions.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
