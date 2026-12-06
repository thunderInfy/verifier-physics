# Docstrings from src/config.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: add_option! (src/config.jl, line 9)]
signature: function add_option!(opts::JutulConfig, name::Symbol, default_value, short_description = "", value = missing; description = missing, types = Any, values = missing, replace = false)

    add_option!(opts::JutulConfig, :my_cool_option, 3, "My option has this brief description")

Add an option to existing [`JutulConfig`](@ref) structure. Additional currently
undocumented keyword arguments can be used to restrict valid types and values.
