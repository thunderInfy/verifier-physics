# Docstrings from src/colored_trees.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ColoredRootedTree (src/colored_trees.jl, line 40)]
signature: struct ColoredRootedTree{T <: Integer, V <: AbstractVector{T}, C <: AbstractVector} <:

    ColoredRootedTree(level_sequence, color_sequence, is_canonical::Bool=false)

Represent a colored rooted tree using its level sequence. The single-colored
version is [`RootedTree`](@ref).

# Fields

- `level_sequence`: Integer level of every node in depth-first order.
- `color_sequence`: One color for each node, with the same axes as
  `level_sequence`.
- `iscanonical`: Whether the level and color sequences are in the package's
  canonical ordering.

# Arguments

- `level_sequence`: An integer vector satisfying the rooted-tree level-sequence
  rules.
- `color_sequence`: A vector of node colors with the same axes as
  `level_sequence`.
- `is_canonical=false`: Whether the caller guarantees canonical ordering.

See also [`BicoloredRootedTree`](@ref), [`rootedtree`](@ref).

!!! warning
    This is a low-overhead and unsafe constructor. Please consider calling
    [`rootedtree`](@ref) instead.

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)
- A. L. Araujo, A. Murua, and J. M. Sanz-Serna.
  "Symplectic Methods Based on Decompositions".
  SIAM Journal on Numerical Analysis 34.5 (1997): 1926–1947.
  [DOI: 10.1137/S0036142995292128](https://doi.org/10.1137/S0036142995292128)

[docstring: BicoloredRootedTree (src/colored_trees.jl, line 88)]
signature: const BicoloredRootedTree{

    BicoloredRootedTree{T<:Integer}

Alias for [`ColoredRootedTree`](@ref) whose `color_sequence` contains `Bool`
values. `false` and `true` are conventionally used for the two colors.

# Fields

- `level_sequence`: Integer level of every node in depth-first order.
- `color_sequence`: Boolean color for each node, with the same axes as
  `level_sequence`.
- `iscanonical`: Whether both sequences use the package's canonical ordering.

# Arguments

- `level_sequence`: Integer vector satisfying the rooted-tree level-sequence
  rules.
- `color_sequence`: Boolean vector with the same axes as `level_sequence`.

# Examples

```jldoctest
julia> t = rootedtree([1, 2], Bool[false, true]);

julia> t isa BicoloredRootedTree
true
```

See also [`ColoredRootedTree`](@ref), [`RootedTree`](@ref), [`rootedtree`](@ref).

[docstring: rootedtree (src/colored_trees.jl, line 139)]
signature: function rootedtree(level_sequence::AbstractVector, color_sequence::AbstractVector)

    rootedtree(level_sequence, color_sequence)

Construct a canonical [`ColoredRootedTree`](@ref) object from a `level_sequence`
and a `color_sequence`, i.e., a vector of integers representing the levels of
each node of the tree and a vector of associated colors (e.g., `Bool`s or
`Integers`).

# Arguments

- `level_sequence`: An integer vector satisfying the rooted-tree level-sequence
  rules.
- `color_sequence`: A vector of node colors with axes equal to
  `axes(level_sequence)`. The input vectors are not mutated.

# Returns

- `ColoredRootedTree`: Canonical colored tree backed by copies of both input
  vectors.

# Throws

- `DimensionMismatch`: If the input vectors have different axes.
- `ArgumentError`: If `level_sequence` is not a valid rooted-tree level
  sequence.

# Examples

```jldoctest
julia> rootedtree([1, 2], Bool[false, true]).color_sequence
2-element Vector{Bool}:
 0
 1
```

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)

[docstring: rootedtree! (src/colored_trees.jl, line 175)]
signature: function rootedtree!(level_sequence::AbstractVector, color_sequence::AbstractVector)

    rootedtree!(level_sequence, color_sequence)

Construct a canonical [`ColoredRootedTree`](@ref) object from a `level_sequence`
and a `color_sequence` which may be modified in this process. See also
[`rootedtree`](@ref).

# Arguments

- `level_sequence`: A mutable integer vector satisfying the rooted-tree
  level-sequence rules. Its contents may be reordered in place.
- `color_sequence`: A mutable color vector with the same axes as
  `level_sequence`. Its contents may be reordered in place in tandem.

# Returns

- `ColoredRootedTree`: Canonical colored tree backed by the input vectors.

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)

[docstring: root_color (src/colored_trees.jl, line 219)]
signature: root_color(t::ColoredRootedTree)

    root_color(t::ColoredRootedTree)

Return the color of the root of `t`.

# Arguments

- `t::ColoredRootedTree`: Colored rooted tree to inspect.

# Returns

- `eltype(t.color_sequence)`: Color stored at the root node.

# Examples

```jldoctest
julia> root_color(rootedtree([1, 2], Bool[false, true]))
false
```

[docstring: isless (src/colored_trees.jl, line 267)]
signature: function Base.isless(t1::ColoredRootedTree, t2::ColoredRootedTree)

    isless(t1::ColoredRootedTree, t2::ColoredRootedTree)

Compares two colored rooted trees using a lexicographical comparison of their
level (first) and color (second) sequences while considering equivalence classes
given by different root indices.

[docstring: function Base.:(==)(t1::ColoredRootedTree, t2::ColoredRootedTree) (src/colored_trees.jl, line 299)]
signature: function Base.:(==)(t1::ColoredRootedTree, t2::ColoredRootedTree)

    ==(t1::ColoredRootedTree, t2::ColoredRootedTree)

Compares two rooted trees based on their level (first) and color (second)
sequences while considering equivalence classes given by different root indices.

[docstring: BicoloredRootedTreeIterator (src/colored_trees.jl, line 551)]
signature: struct BicoloredRootedTreeIterator{T <: Integer}

    BicoloredRootedTreeIterator(order::Integer)

Iterator over all bicolored rooted trees of given `order`. The returned trees
are views to an internal tree modified during the iteration. If the returned
trees shall be stored or modified during the iteration, a `copy` has to be made.

# Arguments

- `order`: Number of nodes in every yielded tree.

# Iterator interface

This iterator implements `iterate`, `eltype`, and `length`. `length` counts
only canonical bicolored trees. Iteration reuses one mutable tree buffer; copy a
yielded tree before retaining it.

# Examples

```jldoctest
julia> trees = collect(BicoloredRootedTreeIterator(1));

julia> length(trees)
2

julia> first(trees).color_sequence isa AbstractVector{Bool}
true
```

[docstring: subtrees (src/colored_trees.jl, line 645)]
signature: function subtrees(t::ColoredRootedTree)

    subtrees(t::ColoredRootedTree)

Returns a vector of all subtrees of `t`.
