# Docstrings from src/RootedTrees.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: module (src/RootedTrees.jl, line 7)]
signature: module RootedTrees

    RootedTrees

Construct rooted and colored rooted trees, enumerate their combinatorial
structures, and evaluate order conditions for time-integration methods.

[docstring: RootedTree (src/RootedTrees.jl, line 86)]
signature: struct RootedTree{T <: Integer, V <: AbstractVector{T}} <: AbstractRootedTree

    RootedTree(level_sequence, is_canonical::Bool=false)

Represent a rooted tree using its level sequence.

# Fields

- `level_sequence`: Integer level of every node in depth-first order. The first
  entry is the root level; every later entry must be larger than the root level
  and at most one greater than its predecessor.
- `iscanonical`: Whether `level_sequence` is already in the package's canonical
  ordering. Call [`rootedtree`](@ref) when this invariant is not known.

# Arguments

- `level_sequence`: An integer vector that stores the tree representation.
- `is_canonical=false`: Whether the caller guarantees canonical ordering.

!!! warning
    This is a low-overhead and unsafe constructor. Please consider calling
    [`rootedtree`](@ref) instead.

# Examples

```jldoctest
julia> t = rootedtree([1, 2, 2]);

julia> t.level_sequence
3-element Vector{Int64}:
 1
 2
 2
```

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)

[docstring: rootedtree (src/RootedTrees.jl, line 135)]
signature: function rootedtree(level_sequence::AbstractVector)

    rootedtree(level_sequence)

Construct a canonical [`RootedTree`](@ref) object from a `level_sequence`, i.e.,
a vector of integers representing the levels of each node of the tree.

# Arguments

- `level_sequence`: An integer vector satisfying the rooted-tree level-sequence
  rules. The input is not mutated.

# Returns

- `RootedTree`: Canonical rooted tree backed by a copy of `level_sequence`.

# Throws

- `ArgumentError`: If `level_sequence` is not a valid rooted-tree level
  sequence.

# Examples

```jldoctest
julia> rootedtree([1, 2, 3, 2]) |> butcher_representation
"[[τ]τ]"
```

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)

[docstring: rootedtree! (src/RootedTrees.jl, line 191)]
signature: function rootedtree!(level_sequence::AbstractVector)

    rootedtree!(level_sequence)

Construct a canonical [`RootedTree`](@ref) object from a `level_sequence` which
may be modified in this process. See also [`rootedtree`](@ref).

# Arguments

- `level_sequence`: A mutable integer vector satisfying the rooted-tree
  level-sequence rules. Its contents may be reordered in place.

# Returns

- `RootedTree`: Canonical rooted tree backed by `level_sequence`.

!!! warning
    This may modify the `level_sequence` and further modifications of the
    `level_sequence` may invalidate the rooted tree returned by this function.
    Please consider calling [`rootedtree`](@ref) instead.

# References

- Terry Beyer and Sandra Mitchell Hedetniemi.
  "Constant time generation of rooted trees".
  SIAM Journal on Computing 9.4 (1980): 706-712.
  [DOI: 10.1137/0209055](https://doi.org/10.1137/0209055)

[docstring: unsafe_deleteat! (src/RootedTrees.jl, line 218)]
signature: @inline function unsafe_deleteat!(t::RootedTree, i)

    unsafe_deleteat!(t::AbstractRootedTree, i)

Delete the node `i` from the rooted tree `t`. This is an unsafe operation
since the rooted tree will not necessarily be in canonical representation
afterwards, even if the corresponding flag of `t` is set. Use with caution!

!!! warning "Internal interface"
    This function is considered to be an internal implementation detail and
    will not necessarily be stable.

[docstring: unsafe_resize! (src/RootedTrees.jl, line 234)]
signature: @inline function unsafe_resize!(t::RootedTree, n::Integer)

    unsafe_resize!(t::AbstractRootedTree, n::Integer)

Resize the rooted tree `t` to `n` nodes. This is an unsafe operation
since the rooted tree will not necessarily be in canonical representation
afterwards, even if the corresponding flag of `t` is set. Use with caution!

!!! warning "Internal interface"
    This function is considered to be an internal implementation detail and
    will not necessarily be stable.

[docstring: unsafe_copyto! (src/RootedTrees.jl, line 256)]
signature: @inline function unsafe_copyto!(

    unsafe_copyto!(t_dst::AbstractRootedTree, dst_offset,
                   t_src::AbstractRootedTree, src_offset, N)

Copy `N` nodes from `t_src` starting at offset `src_offset` to `t_dst`
starting at offset `dst_offset`. The types of the rooted trees must match.
For example, you cannot copy a [`ColoredRootedTree`](@ref) to a
[`RootedTree`](@ref).

This is an unsafe operation since the rooted tree `t_dst` will not necessarily
be in canonical representation afterwards, even if the corresponding flag
of `t_dst` is set. Use with caution!

!!! warning "Internal interface"
    This function is considered to be an internal implementation detail and
    will not necessarily be stable.

[docstring: set_printing_style (src/RootedTrees.jl, line 309)]
signature: function set_printing_style(style::String)

    RootedTrees.set_printing_style(style::String)

Set the printing style of rooted trees. Possible options are

- "butcher": print the [`butcher_representation`](@ref) of rooted trees
- "sequence": print the level sequence representation

This system is based on [Preferences.jl](https://github.com/JuliaPackaging/Preferences.jl).

[docstring: isless (src/RootedTrees.jl, line 325)]
signature: function Base.isless(t1::RootedTree, t2::RootedTree)

    isless(t1::RootedTree, t2::RootedTree)

Compares two rooted trees using a lexicographical comparison of their level
sequences while considering equivalence classes given by different root indices.

[docstring: function Base.:(==)(t1::RootedTree, t2::RootedTree) (src/RootedTrees.jl, line 370)]
signature: function Base.:(==)(t1::RootedTree, t2::RootedTree)

    ==(t1::RootedTree, t2::RootedTree)

Compares two rooted trees based on their level sequences while considering
equivalence classes given by different root indices.

# Examples

```jldoctest
julia> t1 = rootedtree([1, 2, 3]);

julia> t2 = rootedtree([2, 3, 4]);

julia> t3 = rootedtree([1, 2, 2]);

julia> t1 == t2
true

julia> t1 == t3
false
```

[docstring: canonical_representation (src/RootedTrees.jl, line 436)]
signature: function canonical_representation(t::AbstractRootedTree)

    canonical_representation(t::AbstractRootedTree)

Returns a new tree using the canonical representation of the rooted tree `t`,
i.e., the one with lexicographically biggest level sequence.

See also [`canonical_representation!`](@ref).

[docstring: canonical_representation! (src/RootedTrees.jl, line 470)]
signature: function canonical_representation!(t::RootedTree, buffer = similar(t.level_sequence))

    canonical_representation!(t::AbstractRootedTree)

Change the representation of the rooted tree `t` to the canonical one, i.e., the
one with lexicographically biggest level sequence.

See also [`canonical_representation`](@ref).

[docstring: check_canonical (src/RootedTrees.jl, line 612)]
signature: function check_canonical(t::AbstractRootedTree)

    check_canonical(t::AbstractRootedTree)

Check whether `t` is in canonical representation.

!!! warning "Internal interface"
    This function is considered to be an internal implementation detail and
    will not necessarily be stable.

[docstring: normalize_root! (src/RootedTrees.jl, line 628)]
signature: function normalize_root!(t::AbstractRootedTree, root = one(eltype(t.level_sequence)))

    normalize_root!(t::AbstractRootedTree, root=one(eltype(t.level_sequence)))

Normalize the level sequence of the rooted tree `t` such that the root is
set to `root`.

[docstring: RootedTreeIterator (src/RootedTrees.jl, line 662)]
signature: struct RootedTreeIterator{T <: Integer}

    RootedTreeIterator(order::Integer)

Iterator over all rooted trees of given `order`. The returned trees are views to
an internal tree modified during the iteration. If the returned trees shall be
stored or modified during the iteration, a `copy` has to be made.

# Arguments

- `order`: Number of nodes in every yielded tree.

# Iterator interface

This iterator implements `iterate`, `eltype`, and `length`. Iteration reuses
one mutable tree buffer; copy a yielded tree before retaining it. Computing
`length` enumerates the trees.

# Examples

```jldoctest
julia> trees = collect(RootedTreeIterator(2));

julia> length(trees)
1

julia> butcher_representation(first(trees))
"[τ]"
```

[docstring: count_trees (src/RootedTrees.jl, line 741)]
signature: function count_trees(order)

    count_trees(order)

Count all rooted trees with `order` nodes.

# Arguments

- `order::Integer`: Number of nodes in each tree. Must be nonnegative.

# Returns

- `Int`: Number of canonical rooted trees of the requested order.

# Throws

- `ArgumentError`: If `order` is negative.

# Examples

```jldoctest
julia> count_trees(4)
4
```

[docstring: SubtreeIterator (src/RootedTrees.jl, line 782)]
signature: struct SubtreeIterator{Tree <: AbstractRootedTree}

    SubtreeIterator(t::AbstractRootedTree)

Lazy iterator representation of the [`subtrees`](@ref) of the rooted
tree `t`.
Similar to [`RootedTreeIterator`](@ref), you should `copy` the iterates
if you want to store or modify them during the iteration since they may be
views to internal caches.

# Arguments

- `t`: Rooted tree whose child subtrees should be traversed.

# Iterator interface

This lazy iterator guarantees the two-argument `iterate` protocol. It yields
each subtree rooted at a child of `t` in level-sequence order. The yielded trees
may share storage with `t`; copy a value before retaining or mutating it.

Use a `for` loop or a manual `iterate` consumer. This type does not guarantee
`length` or `eltype` and is therefore not intended to be materialized with
`collect`.

# Examples

```jldoctest
julia> sum(1 for _ in SubtreeIterator(rootedtree([1, 2, 2])))
2
```

[docstring: subtrees (src/RootedTrees.jl, line 837)]
signature: function subtrees(t::RootedTree)

    subtrees(t::RootedTree)

Return an allocated vector containing all child subtrees of `t`.

# Arguments

- `t::RootedTree`: Rooted tree to decompose.

# Returns

- `Vector{<:RootedTree}`: One tree for each child subtree of `t`. The result is
  independent of `t` and can be retained safely.

See also [`SubtreeIterator`](@ref).

# Examples

```jldoctest
julia> length(subtrees(rootedtree([1, 2, 2])))
2
```

[docstring: partition_forest (src/RootedTrees.jl, line 899)]
signature: function partition_forest(t::RootedTree, edge_set)

    partition_forest(t::RootedTree, edge_set)

Form the partition forest of the rooted tree `t` where edges marked with `false`
in the `edge_set` are removed. The ith value in the Boolean iterable `edge_set`
corresponds to the edge connecting node `i+1` in the level sequence to its parent.

# Arguments

- `t::RootedTree`: Rooted tree to partition.
- `edge_set`: Boolean iterable of length `order(t) - 1`; `false` removes the
  corresponding edge and `true` keeps it.

# Returns

- `Vector{<:RootedTree}`: Connected trees in the partition forest, ordered from
  the deepest removed subtree to the remaining tree.

# Throws

- `AssertionError`: If `edge_set` does not have one entry per non-root node.

See also [`partition_skeleton`](@ref), [`PartitionIterator`](@ref), and
[`PartitionForestIterator`](@ref).

# Examples

```jldoctest
julia> forest = partition_forest(rootedtree([1, 2, 2]), Bool[false, true]);

julia> length(forest)
2
```

# References

Section 2.3 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: PartitionForestIterator (src/RootedTrees.jl, line 974)]
signature: struct PartitionForestIterator{Tree <: AbstractRootedTree}

    PartitionForestIterator(t::AbstractRootedTree, edge_set)

Lazy iterator representation of the [`partition_forest`](@ref) of the rooted
tree `t`.
Similar to [`RootedTreeIterator`](@ref), you should `copy` the iterates
if you want to store or modify them during the iteration since they may be
views to internal caches.

# Arguments

- `t::AbstractRootedTree`: Tree whose partition forests are enumerated.
- `edge_set`: Boolean vector of length `order(t) - 1`. Each `false` edge is
  removed in the next forest.

# Iterator interface

This iterator implements `iterate`, `eltype`, and `length`. It yields one tree
for each possible forest obtained by removing a suffix-compatible set of
edges. The yielded tree uses internal working storage; copy it before storing
it.

# Examples

```jldoctest
julia> length(PartitionForestIterator(rootedtree([1, 2, 2]), Bool[false, true]))
2
```

See also [`partition_forest`](@ref), [`partition_skeleton`](@ref), and
[`PartitionIterator`](@ref).

# References

Section 2.3 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: partition_skeleton (src/RootedTrees.jl, line 1086)]
signature: function partition_skeleton(t::AbstractRootedTree, edge_set)

    partition_skeleton(t::AbstractRootedTree, edge_set)

Form the partition skeleton of the rooted tree `t`, i.e., the rooted tree
obtained by contracting each tree of the partition forest to a single vertex
and re-establishing the edges removed to obtain the partition forest.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to partition.
- `edge_set`: Boolean iterable of length `order(t) - 1`; the same convention as
  [`partition_forest`](@ref) is used.

# Returns

- `AbstractRootedTree`: Canonical partition skeleton with the same concrete tree
  type as `t`.

# Throws

- `AssertionError`: If `edge_set` does not have one entry per non-root node.

See also [`partition_forest`](@ref) and [`PartitionIterator`](@ref).

# Examples

```jldoctest
julia> skeleton = partition_skeleton(rootedtree([1, 2, 2]), Bool[false, true]);

julia> order(skeleton)
2
```

# References

Section 2.3 (and Section 6.1 for colored trees) of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: all_partitions (src/RootedTrees.jl, line 1165)]
signature: function all_partitions(t::RootedTree)

    all_partitions(t::RootedTree)

Create all partition forests and skeletons of a rooted tree `t`. This returns
vectors of the return values of [`partition_forest`](@ref) and
[`partition_skeleton`](@ref) when looping over all possible edge sets.

# Arguments

- `t::RootedTree`: Rooted tree whose edge partitions should be enumerated.

# Returns

- `NamedTuple`: A pair of vectors `(forests, skeletons)`. Corresponding entries
  describe the same edge set, and there are `2^(order(t) - 1)` entries.

See also [`PartitionIterator`](@ref).

# Examples

```jldoctest
julia> length(all_partitions(rootedtree([1, 2, 2])).forests)
4
```

# References

Section 2.3 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: PartitionIterator (src/RootedTrees.jl, line 1229)]
signature: struct PartitionIterator{TreeInput <: AbstractRootedTree, TreeOutput <: AbstractRootedTree}

    PartitionIterator(t::AbstractRootedTree)

Iterator over all partition forests and skeletons of the rooted tree `t`.
This is basically a pure iterator version of [`all_partitions`](@ref).
In particular, the partition forest may only be realized as an iterator.
Similar to [`RootedTreeIterator`](@ref), you should `copy` the iterates
if you want to store or modify them during the iteration since they may be
views to internal caches.

# Arguments

- `t::AbstractRootedTree`: Rooted tree whose partitions should be enumerated.

# Iterator interface

This iterator implements `iterate`, `eltype`, and `length`. Each value is a
`(forest_iterator, skeleton)` pair. The forest iterator and skeleton use
working storage and must be copied before being retained across iterations.

# Examples

```jldoctest
julia> length(PartitionIterator(rootedtree([1, 2, 2])))
4
```

See also [`partition_forest`](@ref), [`partition_skeleton`](@ref),
and [`PartitionForestIterator`](@ref).

# References

Section 2.3 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: all_splittings (src/RootedTrees.jl, line 1392)]
signature: function all_splittings(t::RootedTree)

    all_splittings(t::RootedTree)

Create all splitting forests and subtrees associated to ordered subtrees of a
rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose ordered subtrees define the splittings.

# Returns

- `NamedTuple`: Vectors `forests` and `subtrees`, with matching entries for
  every valid ordered splitting.

See also [`SplittingIterator`](@ref).

# Examples

```jldoctest
julia> length(all_splittings(rootedtree([1, 2, 2])).forests)
5
```

# References

Section 2.2 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: SplittingIterator (src/RootedTrees.jl, line 1469)]
signature: struct SplittingIterator{T <: RootedTree}

    SplittingIterator(t::RootedTree)

Iterator over all splitting forests and subtrees of the rooted tree `t`.
This is basically an iterator version of [`all_splittings`](@ref).

# Arguments

- `t`: Rooted tree whose ordered subtrees define the splittings.

# Iterator interface

This iterator implements `iterate`, `eltype`, and `length`. Each iterate is a
`(forest, subtree)` pair. The `forest` vector and its trees are mutable working
storage; copy values that must outlive the next iteration.

# Examples

```jldoctest
julia> first(collect(SplittingIterator(rootedtree([1, 2, 2]))))[2] isa RootedTree
true
```

See also [`partition_forest`](@ref) and [`partition_skeleton`](@ref).

# References

Section 2.2 of
- Philippe Chartier, Ernst Hairer, Gilles Vilmart (2010)
  Algebraic Structures of B-series.
  Foundations of Computational Mathematics
  [DOI: 10.1007/s10208-010-9065-1](https://doi.org/10.1007/s10208-010-9065-1)

[docstring: order (src/RootedTrees.jl, line 1565)]
signature: order(t::AbstractRootedTree)

    order(t::AbstractRootedTree)

Return the `order` of a rooted tree `t`, i.e., the number of nodes in its level
sequence.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to inspect.

# Returns

- `Int`: Number of nodes in `t`.

# Examples

```jldoctest
julia> order(rootedtree([1, 2, 2]))
3
```

[docstring: symmetry (src/RootedTrees.jl, line 1595)]
signature: function symmetry(t::AbstractRootedTree)

    σ(t::AbstractRootedTree)
    symmetry(t::AbstractRootedTree)

The symmetry `σ` of a rooted tree `t`, i.e., the order of the group of automorphisms
on a particular labelling (of the vertices) of `t`.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to inspect. It is canonicalized if
  necessary without modifying the input.

# Returns

- `Integer`: Symmetry factor of `t`.

# Examples

```jldoctest
julia> symmetry(rootedtree([1, 2, 2]))
2
```

Reference: Section 301 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: σ (src/RootedTrees.jl, line 1649)]
signature: const σ

    σ(t::AbstractRootedTree)

Alias for [`symmetry`](@ref). Return the order of the automorphism group of the
rooted tree `t`.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to inspect.

# Returns

- `Integer`: Symmetry factor of `t`.

[docstring: density (src/RootedTrees.jl, line 1678)]
signature: function density(t::AbstractRootedTree)

    γ(t::AbstractRootedTree)
    density(t::AbstractRootedTree)

The density `γ(t)` of a rooted tree, i.e., the product over all vertices of `t`
of the order of the subtree rooted at that vertex.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to inspect.

# Returns

- `Integer`: Density of `t`; the empty tree has density one.

# Examples

```jldoctest
julia> density(rootedtree([1, 2, 2]))
3
```

Reference: Section 301 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: γ (src/RootedTrees.jl, line 1702)]
signature: const γ

    γ(t::AbstractRootedTree)

Alias for [`density`](@ref). Return the product of the orders of the subtrees
rooted at every vertex of `t`.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to inspect.

# Returns

- `Integer`: Density of `t`.

[docstring: α (src/RootedTrees.jl, line 1729)]
signature: function α(t::AbstractRootedTree)

    α(t::AbstractRootedTree)

The number of monotonic labelings of `t` not equivalent under the symmetry group.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to label.

# Returns

- `Integer`: Number of inequivalent monotonic labelings.

# Examples

```jldoctest
julia> α(rootedtree([1, 2, 2]))
1
```

Reference: Section 302 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: β (src/RootedTrees.jl, line 1758)]
signature: function β(t::AbstractRootedTree)

    β(t::AbstractRootedTree)

The total number of labelings of `t` not equivalent under the symmetry group.

# Arguments

- `t::AbstractRootedTree`: Rooted tree to label.

# Returns

- `Integer`: Number of inequivalent labelings.

# Examples

```jldoctest
julia> β(rootedtree([1, 2, 2]))
3
```

Reference: Section 302 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: function Base.:∘(t1::RootedTree, t2::RootedTree) (src/RootedTrees.jl, line 1776)]
signature: function Base.:∘(t1::RootedTree, t2::RootedTree)

    t1 ∘ t2

The non-associative Butcher product of rooted trees. It is formed
by adding an edge from the root of `t1` to the root of `t2`.

See also [`butcher_product!`](@ref).

Reference: Section 301 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2016.

[docstring: butcher_product! (src/RootedTrees.jl, line 1817)]
signature: function butcher_product!(

    butcher_product!(t, t1, t2)

Compute the non-associative Butcher product `t = t1 ∘ t2` of rooted trees
in-place. It is formed by adding an edge from the root of `t1` to the root
of `t2`.

# Arguments

- `t::RootedTree`: Mutable destination with enough storage for the result.
- `t1::RootedTree`: Left factor of the Butcher product.
- `t2::RootedTree`: Right factor of the Butcher product.

# Returns

- `RootedTree`: The mutated destination `t`, in canonical representation.

# Examples

```jldoctest
julia> t = rootedtree([1]);

julia> butcher_product!(t, rootedtree([1]), rootedtree([1]));

julia> butcher_representation(t)
"[τ]"
```

See also [`∘`](@ref) (available as `\\circ` plus TAB).

Reference: Section 301 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2016.

[docstring: butcher_representation (src/RootedTrees.jl, line 1879)]
signature: function butcher_representation(t::RootedTree, normalize::Bool = true)

    butcher_representation(t::RootedTree)

Return the representation of `t::RootedTree` introduced by Butcher as a string.
Thus, the rooted tree consisting whose only vertex is the root itself is
represented as `τ`. The representation of other trees is defined recursively;
if `t₁, t₂, ... tₙ` are the [`subtrees`](@ref) of the rooted tree `t`, it is
represented as `t = [t₁ t₂ ... tₙ]`. If multiple subtrees are the same, their
number of occurrences is written as a power.

# Arguments

- `t::RootedTree`: Rooted tree to represent.
- `normalize::Bool=true`: Whether repeated leaf subtrees should be written as
  superscript powers.

# Returns

- `String`: Butcher bracket representation of `t`.

# Examples

```jldoctest
julia> rootedtree([1, 2, 3, 2]) |> butcher_representation
"[[τ]τ]"

julia> rootedtree([1, 2, 3, 3, 2]) |> butcher_representation
"[[τ²]τ]"
```

# References

Section 300 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: elementary_differential (src/RootedTrees.jl, line 1939)]
signature: function elementary_differential(t::RootedTree)

    elementary_differential(t::RootedTree)

Deprecated alias for [`elementary_differential_latexstring`](@ref).

Use [`elementary_differential_latexstring`](@ref) for new code.

# Arguments

- `t::RootedTree`: Rooted tree whose elementary differential is represented.

# Returns

- `LaTeXString`: Deprecated elementary-differential representation.

# Examples

```jldoctest
julia> elementary_differential(rootedtree([1])) isa AbstractString
true
```

[docstring: elementary_differential_latexstring (src/RootedTrees.jl, line 1970)]
signature: function elementary_differential_latexstring(t::RootedTree)

    elementary_differential_latexstring(t::RootedTree)

Returns the elementary differential as a `LaTeXString`
from the package [LaTeXStrings.jl](https://github.com/JuliaStrings/LaTeXStrings.jl).

# Arguments

- `t::RootedTree`: Rooted tree to represent.

# Returns

- `LaTeXString`: LaTeX representation of the elementary differential.

# Examples

```jldoctest
julia> elementary_differential_latexstring(rootedtree([1])) isa AbstractString
true
```

[docstring: elementary_weight_latexstring (src/RootedTrees.jl, line 2020)]
signature: function elementary_weight_latexstring(t::RootedTree)

    elementary_weight_latexstring(t::RootedTree)

Returns the elementary_weight as a `LaTeXString`
from the package [LaTeXStrings.jl](https://github.com/JuliaStrings/LaTeXStrings.jl).

# Arguments

- `t::RootedTree`: Rooted tree to represent.

# Returns

- `LaTeXString`: LaTeX representation of the elementary weight.

# Examples

```jldoctest
julia> elementary_weight_latexstring(rootedtree([1])) isa AbstractString
true
```
