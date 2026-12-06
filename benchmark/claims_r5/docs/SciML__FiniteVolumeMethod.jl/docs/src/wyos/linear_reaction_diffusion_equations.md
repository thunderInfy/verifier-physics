```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/linear_reaction_diffusion_equations.jl"
```

````@example linear_reaction_diffusion_equations
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Linear Reaction-Diffusion Equations

```@contents
Pages = ["linear_reaction_diffusion_equations.md"]
```

Next, we write a specialised solver for solving linear reaction-diffusion equations. What
we produce in this section can also be accessed in `FiniteVolumeMethod.LinearReactionDiffusionEquation`.

## Mathematical Details

To start, let's give the mathematical details. The problems we will be solving take the form

```math
\pdv{u}{t} = \div\left[D(\vb x)\grad u\right] + f(\vb x)u.
```

We want to turn this into an equation of the form $\mathrm d\vb u/\mathrm dt = \vb A\vb u + \vb b$
as usual. This takes the same form as our [diffusion equation example](diffusion_equations.md),
except with the extra $f(\vb x)u$ term, which just adds an extra $f(\vb x)$ term
to the diagonal of $\vb A$. See the previois sections for further mathematical details.

## Implementation

Let us now implement the solver. For constructing $\vb A$, we can use `FiniteVolumeMethod.triangle_contributions!`
as in the previous sections, but we will need an extra function to add $f(\vb x)$ to the appropriate diagonals.
We can also reuse `apply_dirichlet_conditions!`, `apply_dudt_conditions`, and
`boundary_edge_contributions!` from the diffusion equation example. Here is our implementation.

[code block removed]

If you go and look back at the `diffusion_equation` function from the
[diffusion equation example](diffusion_equations.md), you will see that
this is essentially the same function except we now have `linear_source_contributions!`
and `source_function` and `source_parameters` arguments.

Let's now test this function. We consider the problem

```math
\pdv{T}{t} = \div\left[10^{-3}x^2y\grad T\right] + (x-1)(y-1)T, \quad \vb x \in [0,1]^2,
```

with $\grad T \vdot\vu n = 1$ on the boundary.

[code block removed]

````@example linear_reaction_diffusion_equations
sol = solve(prob, Tsit5(); saveat = 2)
sol |> tc #hide
````

````@example linear_reaction_diffusion_equations
using CairoMakie
fig = Figure(fontsize = 38)
for j in eachindex(sol.u)
    ax = Axis(fig[1, j], width = 600, height = 600,
        xlabel = "x", ylabel = "y",
        title = "t = $(sol.t[j])")
    tricontourf!(ax, tri, sol.u[j], levels = 0:0.1:1, extendlow = :auto,
        extendhigh = :auto, colormap = :turbo)
    tightlimits!(ax)
end
resize_to_layout!(fig)
fig
````

Here is how we could convert this into an `FVMProblem`. Note that the Neumann
boundary conditions are expressed as $\grad T\vdot\vu n = 1$ above, but for `FVMProblem`
we need them in the form $\vb q\vdot\vu n = \ldots$. For this problem, $\vb q=-D\grad T$,
which gives $\vb q\vdot\vu n = -D$.

````@example linear_reaction_diffusion_equations
_BCs = BoundaryConditions(mesh, (x, y, t, u, p) -> -p.D(x, y, p.Dp), Neumann;
    parameters = (D = diffusion_function, Dp = diffusion_parameters))
fvm_prob = FVMProblem(
    mesh,
    _BCs;
    diffusion_function = let D=diffusion_function
        (x, y, t, u, p) -> D(x, y, p)
    end,
    diffusion_parameters = diffusion_parameters,
    source_function = let S=source_function
        (x, y, t, u, p) -> S(x, y, p) * u
    end,
    final_time = final_time,
    initial_condition = initial_condition
)
fvm_sol = solve(fvm_prob, Tsit5(), saveat = 2.0)
fvm_sol |> tc #hide
````

## Using the Provided Template

The above code is implemented in `LinearReactionDiffusionEquation` in FiniteVolumeMethod.jl.

````@example linear_reaction_diffusion_equations
prob = LinearReactionDiffusionEquation(mesh, BCs;
    diffusion_function, diffusion_parameters,
    source_function, initial_condition, final_time)
sol = solve(prob, Tsit5(); saveat = 2)
sol |> tc #hide
````

Here is a benchmark comparison of `LinearReactionDiffusionEquation` versus `FVMProblem`.

````julia
using BenchmarkTools
using Sundials
@btime solve($prob, $CVODE_BDF(linear_solver = :GMRES); saveat = $2);
````

````
  48.360 ms (1087 allocations: 1.58 MiB)
````

````julia
@btime solve($fvm_prob, $CVODE_BDF(linear_solver = :GMRES); saveat = $2);
````

````
  163.686 ms (83267 allocations: 90.84 MiB)
````

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/linear_reaction_diffusion_equations.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
