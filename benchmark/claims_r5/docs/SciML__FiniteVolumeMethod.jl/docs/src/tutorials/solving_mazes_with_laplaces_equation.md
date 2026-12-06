```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/solving_mazes_with_laplaces_equation.jl"
```

````@example solving_mazes_with_laplaces_equation
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Solving Mazes with Laplace's Equation

In this tutorial, we consider solving
mazes using Laplace's equation, applying the result of
[Conolly, Burns, and Weis (1990)](https://doi.org/10.1109/ROBOT.1990.126315).
In particular, given a maze $\mathcal M$, represented as a collection of edges together with some starting point
$\mathcal S_1$ and an endpoint $\mathcal S_2$,
Laplace's equation can be used to find the solution:

```math
\begin{equation}
\begin{aligned}
\grad^2 \phi &= 0, & \vb x \in \mathcal M, \\
\phi &= 0 & \vb x \in \mathcal S_1, \\
\phi &= 1 & \vb x \in \mathcal S_2, \\
\grad\phi\vdot\vu n &= 0 & \vb x \in \partial M \setminus (\mathcal S_1 \cup \mathcal S_2).
\end{aligned}
\end{equation}
```

The gradient $\grad\phi$ will reveal the solution to the maze.  We just look at $\|\grad\phi\|$
for revealing this solution, although other methods could e.g. use $\grad\phi$ to follow
the associated streamlines.

Here is what the maze
looks like, where the start is in blue and the end is in red.

````@example solving_mazes_with_laplaces_equation
using DelaunayTriangulation, CairoMakie, DelimitedFiles
A = readdlm(joinpath(@__DIR__, "../tutorials/maze.txt"))
A = unique(A, dims = 1)
x = A[1:10:end, 2] # downsample to make the problem faster
y = A[1:10:end, 1]
start = findall(y .== 648)
finish = findall(y .== 5)
start_idx_init, start_idx_end = extrema(start)
finish_idx_init, finish_idx_end = extrema(finish)
x_start = x[start]
y_start = y[start]
x_start_to_finish = [x[start_idx_end:end]; x[begin:finish_idx_init]]
y_start_to_finish = [y[start_idx_end:end]; y[begin:finish_idx_init]]
x_finish = x[finish]
y_finish = y[finish]
x_finish_to_start = x[finish_idx_end:start_idx_init]
y_finish_to_start = y[finish_idx_end:start_idx_init]
x_bnd = [x_start, x_start_to_finish, x_finish, x_finish_to_start]
y_bnd = [y_start, y_start_to_finish, y_finish, y_finish_to_start]
boundary_nodes, points = convert_boundary_points_to_indices(x_bnd, y_bnd)
tri = triangulate(points; boundary_nodes) # takes a while because maze.txt contains so many points
refine!(tri)

fig, ax, sc, = triplot(tri,
    show_convex_hull = false,
    show_constrained_edges = false)
lines!(ax, [get_point(tri, get_boundary_nodes(tri, 1)...)...], color = :blue, linewidth = 6)
lines!(ax, [get_point(tri, get_boundary_nodes(tri, 3)...)...], color = :red, linewidth = 6)
fig
````

Now we can solve the problem.

[code block removed]

````@example solving_mazes_with_laplaces_equation
using SteadyStateDiffEq, LinearSolve, OrdinaryDiffEq, OrdinaryDiffEqSDIRK
sol = solve(steady_prob, DynamicSS(TRBDF2(linsolve = KLUFactorization(), autodiff = AutoFiniteDiff())))
sol |> tc #hide
````

We now have our solution.

````@example solving_mazes_with_laplaces_equation
tricontourf(tri, sol.u, colormap = :matter)
````

This is not what we use to compute the solution to the maze,
instead we need $\grad\phi$. We compute the gradient at each point using
NaturalNeighbours.jl.

````@example solving_mazes_with_laplaces_equation
using NaturalNeighbours, LinearAlgebra
itp = interpolate(tri, sol.u; derivatives = true)
∇ = NaturalNeighbours.get_gradient(itp)
∇norms = norm.(∇)
tricontourf(tri, ∇norms, colormap = :matter)
````

The solution to the maze is now extremely clear from this plot!

An alternative way to look at this solution is to
consider the transient problem, where we do not solve the
steady state problem and instead view the solution over time.

[code block removed]

![Animation of the solution of the maze](../figures/maze_solution_1.mp4)

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/solving_mazes_with_laplaces_equation.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
