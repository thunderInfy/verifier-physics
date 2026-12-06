# Docstrings from src/auxiliary/auxiliary.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: PerformanceCounter (src/auxiliary/auxiliary.jl, line 22)]
signature: mutable struct PerformanceCounter

    PerformanceCounter()

A `PerformanceCounter` can be used to track the runtime performance of some calls.
Add a new runtime measurement via `put!(counter, runtime)` and get the averaged
runtime of all measurements added so far via `take!(counter)`, resetting the
`counter`.

[docstring: PerformanceCounterList (src/auxiliary/auxiliary.jl, line 52)]
signature: struct PerformanceCounterList{N}

    PerformanceCounterList{N}()

A `PerformanceCounterList{N}` can be used to track the runtime performance of
calls to multiple functions, adding them up.
Add a new runtime measurement via `put!(counter.counters[i], runtime)` and get
the averaged runtime of all measurements added so far via `take!(counter)`,
resetting the `counter`.

[docstring: @trixi_timeit_ext (src/auxiliary/auxiliary.jl, line 94)]
signature: macro trixi_timeit_ext(backend, timer_output, label, expr)

    @trixi_timeit_ext backend timer() "some label" expression

This macro is an extension of [`@trixi_timeit`](@ref) that also synchronizes the given `backend` after executing the given `expression`.
This is useful to get accurate timing measurements for GPU backends, where the execution of kernels is asynchronous.
The synchronization ensures that all GPU operations are completed before the timer is stopped.

See also [`@trixi_timeit`](@ref).

[docstring: examples_dir (src/auxiliary/auxiliary.jl, line 137)]
signature: examples_dir()

    examples_dir()

Return the directory where the example files provided with Trixi.jl are located. If Trixi.jl is
installed as a regular package (with `]add Trixi`), these files are read-only and should *not* be
modified. To find out which files are available, use, e.g., `readdir`:

# Examples
```@example
readdir(examples_dir())
```

[docstring: get_examples (src/auxiliary/auxiliary.jl, line 145)]
signature: function get_examples()

    get_examples()

Return a list of all example elixirs that are provided by Trixi.jl. See also
[`examples_dir`](@ref) and [`default_example`](@ref).

[docstring: default_example (src/auxiliary/auxiliary.jl, line 164)]
signature: function default_example()

    default_example()

Return the path to an example elixir that can be used to quickly see Trixi.jl in action on a
[`TreeMesh`](@ref). See also [`examples_dir`](@ref) and [`get_examples`](@ref).

[docstring: default_example_unstructured (src/auxiliary/auxiliary.jl, line 175)]
signature: function default_example_unstructured()

    default_example_unstructured()

Return the path to an example elixir that can be used to quickly see Trixi.jl in action on an
[`UnstructuredMesh2D`](@ref). This simulation is run on the example curved, unstructured mesh
given in the Trixi.jl documentation regarding unstructured meshes.

[docstring: ode_default_options (src/auxiliary/auxiliary.jl, line 187)]
signature: function ode_default_options()

    ode_default_options()

Return the default options for OrdinaryDiffEq's `solve`. Pass `ode_default_options()...` to `solve`
to only return the solution at the final time and enable **MPI aware** error-based step size control,
whenever MPI is used.
For example, use `solve(ode, alg; ode_default_options()...)`.

[docstring: get_name (src/auxiliary/auxiliary.jl, line 227)]
signature: get_name(x)

    get_name(x)

Returns a name of `x` ready for pretty printing.
By default, return `string(y)` if `x isa Val{y}` and return `string(x)` otherwise.

# Examples

```jldoctest
julia> Trixi.get_name("test")
"test"

julia> Trixi.get_name(Val(:test))
"test"
```

[docstring: @threaded (src/auxiliary/auxiliary.jl, line 247)]
signature: macro threaded(expr)

    @threaded for ... end

Semantically the same as `Threads.@threads` when iterating over a `AbstractUnitRange`
but without guarantee that the underlying implementation uses `Threads.@threads`
or works for more general `for` loops.
In particular, there may be an additional check whether only one thread is used
to reduce the overhead of serial execution or the underlying threading capabilities
might be provided by other packages such as [Polyester.jl](https://github.com/JuliaSIMD/Polyester.jl).

!!! warn
    This macro does not necessarily work for general `for` loops. For example,
    it does not necessarily support general iterables such as `eachline(filename)`.

Some discussion can be found at [https://discourse.julialang.org/t/overhead-of-threads-threads/53964](https://discourse.julialang.org/t/overhead-of-threads-threads/53964)
and [https://discourse.julialang.org/t/threads-threads-with-one-thread-how-to-remove-the-overhead/58435](https://discourse.julialang.org/t/threads-threads-with-one-thread-how-to-remove-the-overhead/58435).

[docstring: @autoinfiltrate (src/auxiliary/auxiliary.jl, line 304)]
signature: macro autoinfiltrate(condition = true)

    @autoinfiltrate
    @autoinfiltrate condition::Bool

Invoke the `@infiltrate` macro of the package Infiltrator.jl to create a breakpoint for ad-hoc
interactive debugging in the REPL. If the optional argument `condition` is given, the breakpoint is
only enabled if `condition` evaluates to `true`.

As opposed to using `Infiltrator.@infiltrate` directly, this macro does not require Infiltrator.jl
to be added as a dependency to Trixi.jl. As a bonus, the macro will also attempt to load the
Infiltrator module if it has not yet been loaded manually.

Note: For this macro to work, the Infiltrator.jl package needs to be installed in your current Julia
environment stack.

See also: [Infiltrator.jl](https://github.com/JuliaDebug/Infiltrator.jl)

!!! warning "Internal use only"
    Please note that this macro is intended for internal use only. It is *not* part of the public
    API of Trixi.jl, and it thus can altered (or be removed) at any time without it being considered
    a breaking change.

[docstring: download (src/auxiliary/auxiliary.jl, line 381)]
signature: function download(src_url, file_path)

    Trixi.download(src_url, file_path)

Download a file from given `src_url` to given `file_path` if
`file_path` is not already a file. This function just returns
`file_path`.
This is a small wrapper of `Downloads.download(src_url, file_path)`
that avoids race conditions when multiple MPI ranks are used.
Furthermore, when run as part of a GitHub Action, it uses
token-authenticated downloads for files hosted on GitHub to avoid
GitHub's rate limiting for unauthenticated HTTP request. To use this
feature, provide the environment variable `GITHUB_TOKEN`.
