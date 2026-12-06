```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system.jl"
```

````@example gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Gray-Scott Model: Turing Patterns from a Coupled Reaction-Diffusion System

In this tutorial, we explore some pattern formation from the
Gray-Scott model:

```math
\begin{equation}
\begin{aligned}
\pdv{u}{t} &= \varepsilon_1\grad^2u+b(1-u)-uv^2, \\
\pdv{v}{t} &= \varepsilon_2\grad^2 v - dv+uv^2,
\end{aligned}
\end{equation}
```

where $u$ and $v$ are the concentrations of two chemical species. The
initial conditions we use are:

```math
\begin{align*}
u(x, y, 0) &= 1 -\exp\left[-80\left(x^2 + y^2\right)\right], \\
v(x, y, 0) &= \exp\left[-80\left(x^2+y^2\right)\right].
\end{align*}
```

The domain we use is $[-1, 1]^2$, and we use
zero flux boundary conditions.

````@example gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system
using FiniteVolumeMethod, DelaunayTriangulation
tri = triangulate_rectangle(-1, 1, -1, 1, 200, 200, single_boundary = true)
mesh = FVMGeometry(tri)
````

````@example gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system
bc = (x, y, t, (u, v), p) -> zero(u) * zero(v)
u_BCs = BoundaryConditions(mesh, bc, Neumann)
v_BCs = BoundaryConditions(mesh, bc, Neumann)
````

[code block removed]

Now that we have our system, we can solve.

````@example gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system
using OrdinaryDiffEq, OrdinaryDiffEqSDIRK, LinearSolve
sol = solve(prob, TRBDF2(linsolve = KLUFactorization()), saveat = 10.0, parallel = Val(false))
sol |> tc #hide
````

Here is an animation of the solution, looking only at the $v$ variable.

````@example gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system
using CairoMakie
fig = Figure(fontsize = 33)
ax = Axis(fig[1, 1], xlabel = L"x", ylabel = L"y")
tightlimits!(ax)
i = Observable(1)
u = map(i -> reshape(sol.u[i][2, :], 200, 200), i)
x = LinRange(-1, 1, 200)
y = LinRange(-1, 1, 200)
heatmap!(ax, x, y, u, colorrange = (0.0, 0.4))
hidedecorations!(ax)
record(fig, joinpath(@__DIR__, "../figures", "gray_scott_patterns.mp4"), eachindex(sol.u);
    framerate = 60) do _i
    i[] = _i
end
````

![Animation of the Gray-Scott model](../figures/gray_scott_patterns.mp4)

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_tutorials/gray_scott_model_turing_patterns_from_a_coupled_reaction_diffusion_system.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
