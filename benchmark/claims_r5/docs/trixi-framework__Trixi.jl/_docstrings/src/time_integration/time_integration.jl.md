# Docstrings from src/time_integration/time_integration.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: solve (src/time_integration/time_integration.jl, line 103)]
signature: function solve(ode::ODEProblem, alg::AbstractTimeIntegrationAlgorithm;

    Trixi.solve(ode::ODEProblem, alg::AbstractTimeIntegrationAlgorithm;
                dt, callbacks, kwargs...)

Fakes `solve` from https://docs.sciml.ai/DiffEqDocs/stable/basics/overview/#Solving-the-Problems
