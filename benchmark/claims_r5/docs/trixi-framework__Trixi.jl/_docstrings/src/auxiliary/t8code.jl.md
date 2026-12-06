# Docstrings from src/auxiliary/t8code.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: init_t8code (src/auxiliary/t8code.jl, line 9)]
signature: function init_t8code()

    init_t8code()

Initialize `t8code` by calling `sc_init`, `p4est_init`, and `t8_init` while
setting the log level to `SC_LP_ERROR`. This function will check if `t8code`
is already initialized and if yes, do nothing, thus it is safe to call it
multiple times.
