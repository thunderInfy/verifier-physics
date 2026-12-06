# Docstrings from src/ext/amgclwrap_ext.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: check_amgcl_availability (src/ext/amgclwrap_ext.jl, line 26)]
signature: function check_amgcl_availability(; throw = true)

    check_amgcl_availability(; throw = true)

Check if AMGCLWrap extension is available. If `throw=true` this wil be an error,
otherwise a Boolean indicating if the extension is available will be returned.
