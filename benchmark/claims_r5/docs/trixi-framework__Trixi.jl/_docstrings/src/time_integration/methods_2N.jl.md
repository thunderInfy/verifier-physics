# Docstrings from src/time_integration/methods_2N.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CarpenterKennedy2N54 (src/time_integration/methods_2N.jl, line 24)]
signature: struct CarpenterKennedy2N54 <: SimpleAlgorithm2N

    CarpenterKennedy2N54()

The following structures and methods provide a minimal implementation of
the low-storage explicit Runge-Kutta method of

- Carpenter, Kennedy (1994)
  Fourth-order 2N-storage Runge-Kutta schemes (Solution 3)
  URL: https://ntrs.nasa.gov/citations/19940028444
  File: https://ntrs.nasa.gov/api/citations/19940028444/downloads/19940028444.pdf

using the same interface as OrdinaryDiffEq.jl.

[docstring: CarpenterKennedy2N43 (src/time_integration/methods_2N.jl, line 63)]
signature: struct CarpenterKennedy2N43 <: SimpleAlgorithm2N

    CarpenterKennedy2N43()

The following structures and methods provide a minimal implementation of
the low-storage explicit Runge-Kutta method of

- Carpenter, Kennedy (1994)
  Third-order 2N-storage Runge-Kutta schemes with error control
  URL: https://ntrs.nasa.gov/citations/19940028444
  File: https://ntrs.nasa.gov/api/citations/19940028444/downloads/19940028444.pdf

using the same interface as OrdinaryDiffEq.jl.
