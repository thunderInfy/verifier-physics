# Keller-Segel Model of Chemotaxis

In this tutorial, we consider the following Keller-Segel model of chemotaxis:

```math
\begin{equation*}
\begin{aligned}
\pdv{u}{t} &= \grad^2u - \div \left(\frac{cu}{1+u^2}\grad v\right) + u(1-u), \\
\pdv{v}{t} &= D\grad^2 v + u - av,
\end{aligned}
\end{equation*}
```

inside the square $[0, 100]^2$ with homogeneous Neumann boundary conditions. We
start by defining the problem, remembering that we need one problem for each variable $u$
and $v$.

[code block removed]

# Now let's solve and animate the problem.

[code block removed]

![Animation of Keller-Segel chemotaxis](../figures/keller_segel_chemotaxis.mp4)

Some pretty amazing patterns!

## Just the code

An uncommented version of this example is given below.

[code block removed]

* * *

*This page was generated using [Literate.jl](https://github.com/fredrikekre/Literate.jl).*
