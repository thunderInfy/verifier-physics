# Docstrings from src/context.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: transfer (src/context.jl, line 11)]
signature: function transfer(context, v)

Transfer v to the representation expected by a given context.

For the defalt context, the transfer function does nothing. For other
context such as the CUDA version, it may convert integers and floats
to other types (e.g. Float32) and Arrays to CuArrays.

You will likely have to implement some transfer operators for your own
types if you want to simulate with a non-default context.

[docstring: initialize_context! (src/context.jl, line 65)]
signature: initialize_context!(context, domain, system, formulation)

Initialize context when setting up a model

[docstring: synchronize (src/context.jl, line 72)]
signature: function synchronize(::JutulContext)

Synchronize backend after allocations.

Some backends may require notification that
storage has been allocated.
