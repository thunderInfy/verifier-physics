# Docstrings from src/auxiliary/p4est.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: init_p4est (src/auxiliary/p4est.jl, line 15)]
signature: function init_p4est()

    init_p4est()

Initialize `p4est` by calling `p4est_init` and setting the log level to `SC_LP_ERROR`.
This function will check if `p4est` is already initialized
and if yes, do nothing, thus it is safe to call it multiple times.
