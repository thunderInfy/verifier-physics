```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/mean_exit_time.jl"
```

````@example mean_exit_time
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Mean Exit Time Problems

```@contents
Pages = ["mean_exit_time.md"]
```

We now write a specialised solver for solving mean exit time problems. What
we produce in this section can also be accessed in `FiniteVolumeMethod.MeanExitTimeProblem`.

## Mathematical Details

To start, we give the mathematical details. We will be solving mean exit time problems of the form

```math
\begin{equation}
\div \left[D(\vb x)\grad T\right] = -1,
\end{equation}
```

with homogeneous Neumann or Dirichlet conditions on parts
of the boundary; homogeneous Neumann conditions represent
reflecting parts of the boundary, while homogeneous Dirichlet
conditions represent absorbing parts of the boundary.

The mathematical details for this section are similar to those from the diffusion equation
discussion [here](diffusion_equations.md), except that the source term is $1$ instead of $0$,
and $\mathrm dT_i/\mathrm dt = 0$ everywhere. In particular, we can reuse some details
from the diffusion equation discussion to immediately write

```math
\frac{1}{V_i}\sum_{\sigma\in\mathcal E_i} D(\vb x_\sigma)\left[\left(s_{k, 11}n_\sigma^x+s_{k,21}n_\sigma^y\right)T_{k1} + \left(s_{k,12}n_\sigma^x+s_{k,22}n_\sigma^y\right)T_{k2}+\left(s_{k,13}n_\sigma^x+s_{k,23}n_\sigma^y\right)T_{k3}\right]L_\sigma = -1.
```

Equivalently, defining $\vb a_i$ appropriately and $b_i=-1$ (we don't normalise by $V_i$ in $b_i$ and instead keep
it in $\vb a_i$, since we want to reuse some existing functions later), we can write

```math
\vb a_i^{\mkern-1.5mu\mathsf T}\vb T = b_i.
```

Since we have homogeneous Neumann boundary conditions (wherever a Neumann boundary condition is given, at least),
we don't have to worry about looping over the boundary edges - they just get skipped. For the
Dirichlet nodes $i$, we let $\vb a_i = \vb e_i$ and $b_i = 0$ (since the Dirichlet conditions
should be homogeneous).

## Implementation

Let us now implement this. There is a lot that we can reuse from our diffusion equation template.
The function that gets the contributions from each triangle can be reused exactly,
which is available in `FiniteVolumeMethod.triangle_contributions!`. For applying
the Dirichlet boundary conditions, we need to know that
`FiniteVolumeMethod.triangle_contributions!` does not change $\vb A$
for nodes with conditions. For this problem, though, we need $a_{ii} = 1$ for
Dirichlet nodes $i$. So, let's write a function that creates $\vb b$ but also
enforces Dirichlet constraints.

[code block removed]

Let us now define the function which gives us our matrices $\vb A$ and $\vb b$. We will
return the problem as a `LinearProblem` from LinearSolve.jl.

[code block removed]

Now let us test this problem. To test, we will consider the last
problem [here](../tutorials/mean_exit_time.md) which
includes mixed boundary conditions and also an internal condition.

[code block removed]

This problem can now be solved using the `solve` interface from LinearSolve.jl. Note that the matrix
$\vb A$ is very dense, but there is no structure to it:

````@example mean_exit_time
prob.A
prob.A |> DisplayAs.withcontext(:compact => true) #hide
````

We will use `KLUFactorization`.

````@example mean_exit_time
sol = solve(prob, KLUFactorization())
sol |> tc #hide
````

We can easily visualise our solution:

````@example mean_exit_time
using CairoMakie
fig, ax,
sc = tricontourf(tri, sol.u, levels = 0:1000:15000, extendhigh = :auto,
    axis = (width = 600, height = 600, title = "Template"))
fig
````

This result is a great match to what we found in the [tutorial](../tutorials/mean_exit_time.md).
If we wanted to convert this mean exit time problem into the corresponding [`SteadyFVMProblem`](@ref),
we can do:

[code block removed]

Let's compare the two solutions.

````@example mean_exit_time
using SteadyStateDiffEq, OrdinaryDiffEq, OrdinaryDiffEqSDIRK
fvm_sol = solve(fvm_prob, DynamicSS(TRBDF2()))
fvm_sol |> tc #hide
````

````@example mean_exit_time
ax = Axis(fig[1, 2], width = 600, height = 600, title = "Template")
tricontourf!(ax, tri, fvm_sol.u, levels = 0:1000:15000, extendhigh = :auto)
resize_to_layout!(fig)
fig
ind = findall(i -> DelaunayTriangulation.has_vertex(tri, i), DelaunayTriangulation.each_point_index(tri))
````

## Using the Provided Template

Let's now use the built-in `MeanExitTimeProblem` which implements the above template
inside FiniteVolumeMethod.jl.

````@example mean_exit_time
prob = MeanExitTimeProblem(mesh, BCs, ICs;
    diffusion_function,
    diffusion_parameters)
sol = solve(prob, KLUFactorization())
sol |> tc #hide
````

````@example mean_exit_time
fig, ax,
sc = tricontourf(tri, sol.u, levels = 0:1000:15000, extendhigh = :auto,
    axis = (width = 600, height = 600))
fig
````

This matches what we have above. To finish, here is a benchmark comparing the approaches.

````julia
using BenchmarkTools
@btime solve($prob, $KLUFactorization());
````

````
  2.559 ms (56 allocations: 3.72 MiB)
````

````julia
@btime solve($fvm_prob, $DynamicSS($KenCarp47(linsolve = KLUFactorization())));
````

````
  221.851 ms (314440 allocations: 90.23 MiB)
````

Very fast!

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/mean_exit_time.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
