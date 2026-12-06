# Docstrings from src/latexify.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: latexify (src/latexify.jl, line 49)]
signature: function latexify(t::RootedTree)

    latexify(t::Union{RootedTree, BicoloredRootedTree})

Return a LaTeX representation of the rooted tree `t`. This makes use of the
LaTeX package [forest](https://ctan.org/pkg/forest) and assumes that you use
the following LaTeX code in the preamble.

```
% Classical and colored Butcher trees based on
% https://tex.stackexchange.com/a/673436
\\usepackage{forest}
\\forestset{
    whitenode/.style={draw,             circle, minimum size=0.5ex, inner sep=0pt},
    blacknode/.style={draw, fill=black, circle, minimum size=0.5ex, inner sep=0pt},
    colornode/.style={draw, fill=#1,    circle, minimum size=0.5ex, inner sep=0pt},
    colornode/.default={red}
}
\\newcommand{\\blankforrootedtree}{\\rule{0pt}{0pt}}
\\NewDocumentCommand\\rootedtree{o}{\\begin{forest}
    for tree={grow'=90, thick, edge=thick, l sep=0.5ex, l=0pt, s sep=0.5ex},
    delay={
      where content={}{
        for children={no edge, before drawing tree={for tree={y-=5pt}}}
      }
      {
        where content={o}{content={\\blankforrootedtree}, whitenode}{
          where content={.}{content={\\blankforrootedtree}, blacknode}{}
        }
      }
    }
    [#1]
\\end{forest}}

```

To change the style of `latexify` to a human-readable Butcher-representation,
you can use [`RootedTrees.set_latexify_style`](@ref).

# Examples

```jldoctest
julia> rootedtree([1, 2, 2]) |> RootedTrees.latexify |> println
\\rootedtree[.[.][.]]

julia> rootedtree([1, 2, 3, 3, 2]) |> RootedTrees.latexify |> println
\\rootedtree[.[.[.][.]][.]]
```

[docstring: set_latexify_style (src/latexify.jl, line 104)]
signature: function set_latexify_style(style::String)

    RootedTrees.set_latexify_style(style::String)

Set the style of rooted trees when using [`latexify`](@ref). Possible options are

- "butcher": print the [`butcher_representation`](@ref) of rooted trees
- "forest": use the LaTeX macro `\\rootedtree` described in the docstring of
  [`latexify`](@ref)

This system is based on [Preferences.jl](https://github.com/JuliaPackaging/Preferences.jl).
