# Docstrings from src/core_types/contexts/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: context_secondary_scheme (src/core_types/contexts/interface.jl, line 8)]
signature: context_secondary_scheme(::JutulContext)

    context_secondary_scheme(context::JutulContext)

Return the context's secondary-variable scheduling scheme. Defaults to `:flat`.

[docstring: threaded_loop (src/core_types/contexts/interface.jl, line 46)]
signature: function threaded_loop(F, N, context::JutulContext; do_wait = true)

    threaded_loop(F, N, context)

Evaluate `F(i)` for `i in 1:N` using the threading of `context`. Loops with
fewer than two chunks of `minbatch(context)` entities run serially on the
calling thread, since launching tasks or Polyester workers costs more than the
loop itself for small entity counts (e.g. the cells of a small 1D model). Pass a
thread type `Symbol` instead of the context to loop over worker batches.
