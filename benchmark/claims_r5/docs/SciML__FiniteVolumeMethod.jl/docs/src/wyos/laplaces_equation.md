```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/laplaces_equation.jl"
```

````@example laplaces_equation
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Laplace's Equation

```@contents
Pages = ["laplaces_equation.md"]
```

Now we consider Laplace's equation. What we produce in this
section can also be accessed in `FiniteVolumeMethod.LaplacesEquation`.

## Mathematical Details

The mathematical details for this solver are the same as for
our [Poisson equation example](poissons_equation.md), except with
$f = 0$. The problems being solved are of the form

```math
\div\left[D(\vb x)\grad u\right] = 0,
```

known as the generalised Laplace equation.[^1]

[^1]: See, for example, [this paper](https://doi.org/10.1016/0307-904X(87)90036-9) by Rangogni and Occhi (1987).
## Implementation

For the implementation, we can reuse a lot of what
we had for Poisson's equation, except that
we don't need `create_rhs_b`.

[code block removed]

Now let's test this problem. We consider Laplace's equation on a sector of an annulus,
so that[^2]

```math
\begin{equation*}
\begin{aligned}
\grad^2 u &= 1 < r  > 2,\,0 < \theta < \pi/2, \\
u(x, 0) &= 0 & 1 < x < 2, \\
u(0, y) &= 0 & 1 < y < 2, \\
u(x, y) &= 2xy & r = 1, \\
u(x, y) &= \left(\frac{\pi}{2} - \arctan\frac{y}{x}\right)\arctan\frac{y}{x} & r = 2.
\end{aligned}
\end{equation*}
```

[^2]: This problem comes from [here](https://sites.millersville.edu/rbuchanan/math467/LaplaceDisk.pdf#Navigation23).
To start, we define our mesh. We need to define each part of the annulus separately, which
takes some care.

````@example laplaces_equation
using CairoMakie
lower_x = [1.0, 2.0]
lower_y = [0.0, 0.0]
θ = LinRange(0, π / 2, 100)
outer_arc_x = 2cos.(θ)
outer_arc_x[end] = 0.0 # must match with left_x
outer_arc_y = 2sin.(θ)
left_x = [0.0, 0.0]
left_y = [2.0, 1.0]
inner_arc_x = cos.(θ) |> reverse!
inner_arc_x[begin] = 0.0 # must match with left_x
inner_arc_y = sin.(θ) |> reverse!
boundary_x = [lower_x, outer_arc_x, left_x, inner_arc_x]
boundary_y = [lower_y, outer_arc_y, left_y, inner_arc_y]
boundary_nodes, points = convert_boundary_points_to_indices(boundary_x, boundary_y)
tri = triangulate(points; boundary_nodes)
refine!(tri; max_area = 1e-3get_area(tri))
triplot(tri)
````

````@example laplaces_equation
mesh = FVMGeometry(tri)
````

The boundary conditions are defined as follows.

[code block removed]

Now we can define and solve the problem.

````@example laplaces_equation
prob = laplaces_equation(mesh, BCs, diffusion_function = (x, y, p) -> 1.0)
prob |> tc #hide
````

````@example laplaces_equation
sol = solve(prob, KLUFactorization())
sol |> tc #hide
````

````@example laplaces_equation
fig = Figure(fontsize = 33)
ax = Axis(fig[1, 1], xlabel = "x", ylabel = "y", width = 600, height = 600)
tricontourf!(ax, tri, sol.u, levels = 0:0.1:1, colormap = :jet)
resize_to_layout!(fig)
fig
````

We can turn this type of problem into its corresponding `SteadyFVMProblem` as follows:

[code block removed]

````@example laplaces_equation
using SteadyStateDiffEq, OrdinaryDiffEq, OrdinaryDiffEqSDIRK
fvm_sol = solve(fvm_prob, DynamicSS(TRBDF2()))
fvm_sol |> tc #hide
````

````@example laplaces_equation
ax = Axis(fig[1, 2], xlabel = "x", ylabel = "y", width = 600, height = 600)
tricontourf!(ax, tri, fvm_sol.u, levels = 0:0.1:1, colormap = :jet)
resize_to_layout!(fig)
fig
````

## Using the Provided Template

Let's now use the built-in `LaplacesEquation` which implements the above
inside FiniteVolumeMethod.jl. We consider the problem[^3]

[^3]: This is the first example from [this paper](https://doi.org/10.1016/0307-904X(87)90036-9) by Rangogni and Occhi (1987).
```math
\begin{equation*}
\begin{aligned}
\div\left[D(\vb x)\grad u\right] &= 0,\,0 < x < 5,\, 0 < y < 5, \\
u(0, y) &= 0 & 0 < y < 5, \\
u(5, y) &= 5 & 0 < y < 5, \\
\grad u \vdot \vu n &= 0 & 0 < x < 5,\, y \in \{0, 5\},
\end{aligned}
\end{equation*}
```

where $D(\vb x) = (x+1)(y+2)$. The exact solution
is $u(x, y) = 5\log_6(1+x)$. We define this problem as follows.

[code block removed]

````@example laplaces_equation
sol = solve(prob, KLUFactorization())
sol |> tc #hide
````

````@example laplaces_equation
fig = Figure(fontsize = 33)
ax = Axis(fig[1, 1], xlabel = "x", ylabel = "y",
    width = 600, height = 600,
    title = "Numerical", titlealign = :left)
tricontourf!(ax, tri, sol.u, levels = 0:0.25:5, colormap = :jet)
ax = Axis(fig[1, 2], xlabel = "x", ylabel = "y",
    width = 600, height = 600,
    title = "Exact", titlealign = :left)
u_exact = [5log(1 + x) / log(6) for (x, y) in DelaunayTriangulation.each_point(tri)]
tricontourf!(ax, tri, u_exact, levels = 0:0.25:5, colormap = :jet)
resize_to_layout!(fig)
fig
````

To finish, here is a benchmark comparing this problem to the corresponding
`SteadyFVMProblem`.

[code block removed]

````julia
using BenchmarkTools
@btime solve($prob, $KLUFactorization());
````

````
  15.368 ms (56 allocations: 17.12 MiB)
````

````julia
@btime solve($fvm_prob, $DynamicSS(TRBDF2(linsolve = KLUFactorization())));
````

````
  495.417 ms (223001 allocations: 114.30 MiB)
````

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/laplaces_equation.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
