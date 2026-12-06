# Docstrings from src/ext/lbfgsb_ext.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: check_lbfgsb_availability (src/ext/lbfgsb_ext.jl, line 7)]
signature: function check_lbfgsb_availability(; throw = true)

    check_lbfgsb_availability(; throw = true)

Check if LBFGSB.jl extension is available. If `throw=true` this wil be an error,
otherwise a Boolean indicating if the extension is available will be returned.
