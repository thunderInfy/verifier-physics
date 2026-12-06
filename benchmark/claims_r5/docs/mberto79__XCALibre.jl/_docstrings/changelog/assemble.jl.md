# Docstrings from changelog/assemble.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: release_section (changelog/assemble.jl, line 47)]
signature: function release_section(heading; fill_links=true)

    release_section(heading; fill_links=true)

Return the markdown section built from the unreleased fragments, newest merge first. With
`fill_links`, entries without a `[#N](@ref)` link get the number of the PR that added them.
