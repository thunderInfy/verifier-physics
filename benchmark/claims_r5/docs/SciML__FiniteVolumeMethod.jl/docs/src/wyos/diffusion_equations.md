```@meta
EditURL = "https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/diffusion_equations.jl"
```

````@example diffusion_equations
using DisplayAs #hide
tc = DisplayAs.withcontext(:displaysize => (15, 80), :limit => true); #hide
nothing #hide
````

# Diffusion Equations

```@contents
Pages = ["diffusion_equations.md"]
```

We start by writing a specialised solver for solving diffusion equations. What we produce
in this section can also be accessed in `FiniteVolumeMethod.DiffusionEquation`.

## Mathematical Details

Let us start by considering the mathematical details. The equation we consider is

```math
\begin{equation}
\begin{aligned}
\pdv{u}{t} &= \div\left[D(\vb x)\grad u\right] & \vb x \in \Omega.
\end{aligned}
\end{equation}
```

From the [mathematical details section](../math.md) (where we also define the notation that follows),
we know that discretising this problem leads to an equation of the form

```math
\dv{u_i}{t} + \frac{1}{V_i}\sum_{\sigma\in\mathcal E_i}\left[\vb q\left(\vb x_\sigma, t, \alpha_{k(\sigma)}x_\sigma+\beta_{k(\sigma)}y_\sigma+\gamma_{k(\sigma)}\right)\vdot\vu n\right]L_\sigma = S_i,
```

For the diffusion equation,
the flux function is $\vb q = -D\grad u$, meaning for an interior node we have

```math
\vb q(\vb x_\sigma, t, \alpha_{k(\sigma)}x_\sigma+\beta_{k(\sigma)}y_\sigma+\gamma_{k(\sigma)}) = -D(\vb x_\sigma)(\alpha_{k(\sigma)}, \beta_{k(\sigma)})^{\mkern-1.5mu\mathsf{T}}.
```

Thus, also using $S_i=0$,

```math
\dv{u_i}{t} = \frac{1}{V_i}\sum_{\sigma\in\mathcal E_i} D(\vb x_\sigma)\left[\alpha_{k(\sigma)}n_\sigma^x + \beta_{k(\sigma)}n_\sigma^y\right]L_\sigma,
```

where $\vu n = (n_\sigma^x, n_\sigma^y)^{\mkern-1.5mu\mathsf{T}}$. It is still
not immediately obvious how we can turn this into a linear problem. To see the linearity,
note that

```math
\begin{equation}
\begin{aligned}
\alpha_{k(\sigma)} = s_{k(\sigma), 11}u_{k(\sigma)1} + s_{k(\sigma), 12}u_{k(\sigma)2} + s_{k(\sigma), 13}u_{k(\sigma)3}, \\
\beta_{k(\sigma)} = s_{k(\sigma), 21}u_{k(\sigma)1} + s_{k(\sigma), 22}u_{k(\sigma)2} + s_{k(\sigma),23}u_{k(\sigma)3}, \\
\end{aligned}
\end{equation}
```

thus, now writing $k=k(\sigma)$ for simplicity,

```math
\begin{equation*}
\begin{aligned}
\dv{u_i}{t} &= \frac{1}{V_i}\sum_{\sigma\in \mathcal E_i} D(\vb x_\sigma)\left[\left(s_{k, 11}u_{k1} + s_{k, 12}u_{k2} + s_{k,13}u_{k3}\right)n_\sigma^x + \left(s_{k, 21}u_{k1} + s_{k, 22}u_{k2} + s_{k, 23}u_{k3}\right)n_\sigma^y\right]L_\sigma \\
&= \frac{1}{V_i}\sum_{\sigma\in\mathcal E_i} D(\vb x_\sigma)\left[\left(s_{k, 11}n_\sigma^x + s_{k, 21}n_\sigma^y\right)u_{k1} + \left(s_{k, 12}n_\sigma^x + s_{k, 22}n_\sigma^y\right)u_{k2} + \left(s_{k, 13}n_\sigma^x + s_{k, 23}n_\sigma^y\right)u_{k3}\right]L_\sigma \\
&= \vb a_i^{\mkern-1.5mu\mathsf{T}}\vb u,
\end{aligned}
\end{equation*}
```

Now, the result

```math
\begin{equation}\label{eq:disc1}
\dv{u_i}{t} = \vb a_i^{\mkern-1.5mu\mathsf{T}}\vb u + b_i,
\end{equation}
```

where $b_i=0$, is for the case that $i$ is an interior node. We need to think about how
boundary conditions get incorporated. For this problem, we will not allow
the boundary conditions to depend on $u$ or $t$.[^1]

[^1]: It would be fine to allow the boundary conditions to depend on $t$ - we would still have linearity. The issue would just be that we need to reconstruct the matrix at every time step. So, for simplicity, let's not allow it so that the template we build is efficient for the most common case (where there is no $t$ dependence).
Let's think about what we each type of boundary condition would to our problem.

 1. For a Dirichlet boundary condition, we have $u_i = a(\vb x_i)$ for some $\vb x_i$.
    To implement this, we let the $i$th row of $\vb A$ be zero and $b_i=0$. Then,
    as long as we start the Dirichlet nodes at $u_i=a(\vb x_i)$, they will stay at
    that value as $u_i' = 0$ there.[^2]
 2. Suppose we have a Neumann boundary condition, say $\grad u \vdot \vu n = a(\vb x)$,
    we need to write the sum over $\sigma \in \mathcal E_i$ so that the differences
    between the boundary edges and the interior edges are made explicit. Over these
    boundary edges, we get sums that go into $\vb b$ rather than into $\vb A$.
 3. For conditions of the form $\mathrm du_i/\mathrm dt = a(\vb x_i)$, we should just
    set $\vb a_i = \vb 0$ and $b_i = a(\vb x_i)$. Note that here $\vb A$ is singular.

[^2]: If the boundary condition was non-autonomous, we could use a mass matrix instead, or build the condition into $\vb A$ and $\vb b$ directly by using the exact values of $u$ where applicable.
## Implementation

We now know enough to implement our solver. Let us walk through this slowly,
defining our function and then iterating it slowly to incorporate different
features. The function signature will be similar to how we define an `FVMProblem`, namely

[code block removed]

For the boundary and internal conditions, we'll assume that the functions take the same form, i.e.
`(x, y, t, u, p) -> Number`, but the `t` and `u` arguments will both be
passed as `nothing`. The diffusion function should be of the form `(x, y, p) -> Number`,
or simply a `Number`.

We need to first write a function that will construct $(\vb A, \vb b)$.
The idea for this is to loop over each triangle and then pick up the contributions,
and then over all the boundary edges, just as we describe in the [mathematical details section](../math.md). The main difference
being that, rather than adding terms to $\mathrm du_i/\mathrm dt$, we are picking out
terms for $b_i$ and also to put into $\vb A$.

Let us start by writing out the contribution from all the triangles.

[code block removed]

Now we need the function that gets the contributions from the boundary edges.

[code block removed]

Now that we have the parts for handling the main flux contributions, we need to consider
the boundary conditions. Note that in the code above we have already taken not to update
$\vb A$ or $\vb b$ if there a boundary condition at the associated node, so we do not
need to worry about e.g. zeroing out rows of $\vb A$ for a node with a boundary condition.

[code block removed]

Now let's define `diffusion_equation`. For this, we note we want to write the problem in
the form

```math
\dv{\vb u}{t} = \vb A\vb u
```

to get the most out of our linearity in OrdinaryDiffEq.jl, whereas we currently have

```math
\dv{\vb u}{t} = \vb A\vb u + \vb b.
```

To get around this, we define

```math
\tilde{\vb u} = \begin{bmatrix} \vb u \\ 1 \end{bmatrix}, \quad \tilde{\vb A} = \begin{bmatrix}\vb A & \vb b \\ \vb 0^{\mkern-1.5mu\mathsf{T}} & 0 \end{bmatrix},
```

so that

```math
\dv{\tilde{\vb u}}{t} = \begin{bmatrix} \vb u' \\ 0 \end{bmatrix} = \begin{bmatrix} \vb A\vb u + \vb b \\ 0 \end{bmatrix} = \tilde{\vb A}\tilde{\vb u}.
```

Note that this also requires that we append a `1` to the initial condition.

[code block removed]

Let's now test the function. We use the same problem as in [this tutorial](../tutorials/diffusion_equation_on_a_square_plate.md).

[code block removed]

(It would be nice to use `LinearExponential()` in the call above, but it just seems to be extremely numerically unstable, so it's unusable.)
Note also that `sol` contains an extra component:

````@example diffusion_equations
length(sol.u[1])
````

````@example diffusion_equations
DelaunayTriangulation.num_solid_vertices(tri)
````

This is because we needed to add in an extra component to represent the problem as a linear problem.
So, the solution is in `sol[begin:end-1, :]`, and you should ignore `sol[end, :]`. (The same applies to
`DiffusionEquation` that we introduce later.)

Let's now plot.

````@example diffusion_equations
using CairoMakie
fig = Figure(fontsize = 38)
for (i, j) in zip(1:3, (1, 6, 11))
    ax = Axis(fig[1, i], width = 600, height = 600,
        xlabel = "x", ylabel = "y",
        title = "t = $(sol.t[j])",
        titlealign = :left)
    u = j == 1 ? initial_condition : sol.u[j] # sol.u[1] is modified slightly to force the Dirichlet conditions at t = 0
    tricontourf!(ax, tri, u, levels = 0:5:50, colormap = :matter,
        extendlow = :auto, extendhigh = :auto) # don't need to do u[begin:end-1], since tri doesn't have that extra vertex.
    tightlimits!(ax)
end
resize_to_layout!(fig)
fig
````

This is exactly the solution we expect!

## Using the Provided Template

Let's now use the built-in `DiffusionEquation()` which implements the above template inside FiniteVolumeMethod.jl.

````@example diffusion_equations
diff_eq = DiffusionEquation(mesh, BCs;
    diffusion_function,
    initial_condition,
    final_time)
````

Let's compare `DiffusionEquation` to the `FVMProblem` approach.

````@example diffusion_equations
fvm_prob = FVMProblem(mesh, BCs;
    diffusion_function = let D = diffusion_function
        (x, y, t, u, p) -> D(x, y, p)
    end,
    initial_condition,
    final_time)
````

````@example diffusion_equations
using LinearSolve
````

````julia
using BenchmarkTools
@btime solve($diff_eq, $Tsit5(), saveat = $0.05);
````

````
  5.736 ms (82 allocations: 552.42 KiB)
````

````julia
using LinearSolve
@btime solve($fvm_prob, $TRBDF2(linsolve = KLUFactorization()), saveat = $0.05);
````

````
  49.237 ms (91755 allocations: 32.02 MiB)
````

Much better! The `DiffusionEquation` approach is about 10 times faster.

To finish this example, let's solve a diffusion equation with constant Neumann boundary conditions:

```math
\begin{equation*}
\begin{aligned}
\pdv{u}{t} &= 2\grad^2 u & \vb x \in \Omega, \\
\grad u \vdot \vu n &= 2 & \vb x \in \partial\Omega.
\end{aligned}
\end{equation*}
```

Here, $\Omega = [0, 320]^2$.

[code block removed]

Let's solve and plot.

````@example diffusion_equations
sol = solve(prob, Tsit5(); saveat = 100.0)
sol |> tc #hide
````

````@example diffusion_equations
fig = Figure(fontsize = 38)
for j in eachindex(sol.u)
    ax = Axis(fig[1, j], width = 600, height = 600,
        xlabel = "x", ylabel = "y",
        title = "t = $(sol.t[j])",
        titlealign = :left)
    u = j == 1 ? initial_condition : sol.u[j]
    tricontourf!(ax, tri, u, levels = 0:0.1:1, colormap = :turbo,
        extendlow = :auto, extendhigh = :auto)
    tightlimits!(ax)
end
resize_to_layout!(fig)
fig
````

For the corresponding `FVMProblem`, note that the Neumann boundary conditions need to be
defined in terms of $\vb q = -D(\vb x)\grad u$ rather than $\grad u \vdot \vu n$. So,
since $\grad u \vdot \vu n = 2$, we have $-D\grad u \vdot \vu n = -2D = -4$, so
$\vb q \vdot \vu n = -4$. Here is a comparison of the two solutions.

````@example diffusion_equations
BCs_prob = BoundaryConditions(mesh, (x, y, t, u, p) -> -4, Neumann)
fvm_prob = FVMProblem(mesh, BCs_prob;
    diffusion_function = let D = diffusion_function
        (x, y, t, u, p) -> D(x, y, p)
    end,
    initial_condition,
    final_time)
fvm_sol = solve(fvm_prob, TRBDF2(linsolve = KLUFactorization()); saveat = 100.0)
fvm_sol |> tc #hide

for j in eachindex(fvm_sol.u)
    ax = Axis(fig[2, j], width = 600, height = 600,
        xlabel = "x", ylabel = "y",
        title = "t = $(fvm_sol.t[j])",
        titlealign = :left)
    u = j == 1 ? initial_condition : fvm_sol.u[j]
    tricontourf!(ax, tri, u, levels = 0:0.1:1, colormap = :turbo,
        extendlow = :auto, extendhigh = :auto)
    tightlimits!(ax)
end
resize_to_layout!(fig)
fig
````

Here is a benchmark comparison.

````julia
@btime solve($prob, $Tsit5(), saveat = $100.0);
````

````
  78.761 ms (71 allocations: 1.76 MiB)
````

````julia
using Sundials
@btime solve($fvm_prob, $CVODE_BDF(linear_solver = :GMRES), saveat = $100.0);
````

````
  94.839 ms (111666 allocations: 56.07 MiB)
````

These problems also work with the `pl_interpolate` function:

````@example diffusion_equations
q = (30.0, 45.0)
T = jump_and_march(tri, q)
val = pl_interpolate(prob, T, sol.u[3], q[1], q[2])
````

## Just the code

An uncommented version of this example is given below.
You can view the source code for this file [here](https://github.com/SciML/FiniteVolumeMethod.jl/tree/main/docs/src/literate_wyos/diffusion_equations.jl).

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
