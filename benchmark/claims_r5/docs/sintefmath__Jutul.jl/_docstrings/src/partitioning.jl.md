# Docstrings from src/partitioning.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: MetisPartitioner (src/partitioning.jl, line 35)]
signature: struct MetisPartitioner <: JutulPartitioner

    MetisPartitioner(algorithm = :KWAY; objective = :cut)

Partition with METIS. `objective = :cut` minimizes the (weighted) edge cut,
`:vol` the total communication volume, i.e. the number of ghost cells.

[docstring: process_partition (src/partitioning.jl, line 133)]
signature: function process_partition

    p = process_partition(g::JutulMesh, partition; weights = missing)
    p = process_partition(N::Vector{Tuple{Int, Int}}, partition; weights = missing)
    p = process_partition(N::Matrix{Int}, partition; weights = missing)

Perform processing of `partition` on mesh or neighborship to make sure that all
coarse blocks in the partition are connected. Optionally, weights can be passed
that will be used to remove connections with weights that are zero (or within
floating point precision of zero).

The resulting partition vector will be a copy and will have additional coarse
blocks inserted when blocks were split into two or more components.

```julia
g = CartesianMesh((5,))
p = [1, 1, 2, 1, 1] # Block 1 is disconnected!
process_partition(g, p)
```

[docstring: cartesian_partition (src/partitioning.jl, line 197)]
signature: function cartesian_partition(D::DataDomain, coarse_dims, ptype = :centroids)

    cartesian_partition(D::DataDomain, coarse_dims, ptype = :centroids)

Perform Cartesian partition in centroid or IJK space.

# Examples

Generate 5x5x5 partition based on points (suitable for unstructured meshes)

```julia
mesh = CartesianMesh((50, 50, 1))
p_pts = Jutul.cartesian_partition(domain, (5, 5, 5), :centroids)
```

Generate 5x5x5 partition based on IJK indices (suitable for logically Cartesian meshes)

```julia
mesh = CartesianMesh((50, 50, 1))
p_ijk = Jutul.cartesian_partition(domain, (5, 5, 5), :ijk)
```

[docstring: partition (src/partitioning.jl, line 257)]
signature: function partition(

    partition(N::AbstractMatrix, num_coarse, weights = ones(size(N, 2)); partitioner = MetisPartitioner(), groups = nothing, n = maximum(N), group_by_weights = false, buffer_group = true)

Partition based on neighborship (with optional groups kept contigious after
partitioning)

[docstring: load_balanced_endpoint (src/partitioning.jl, line 331)]
signature: function load_balanced_endpoint(block_index, nvals, nblocks)

    load_balanced_endpoint(block_index, nvals, nblocks)

Endpoint for interval `block_index` that subdivides `nvals` into `nblocks` in a
load balanced manner. This is done by adding one element to the first set of
blocks whenever possible.

[docstring: load_balanced_interval (src/partitioning.jl, line 359)]
signature: function load_balanced_interval(b, n, m)

    load_balanced_interval(b, n, m)

Create UnitRange for block b ∈ [1, m] for interval of total length n, dividing
each block into a load balanced interval.

# Example
We have the interval 1:10 and want to divide it into 3 blocks. The first block
will have 4 elements, the second will have 3, and the third will have 3.

```julia
julia> Jutul.load_balanced_interval(1, 10, 3)
1:4
julia> Jutul.load_balanced_interval(2, 10, 3)
5:7
julia> Jutul.load_balanced_interval(3, 10, 3)
8:10

[docstring: setup_partitioner_hypergraph (src/partitioning.jl, line 379)]
signature: function setup_partitioner_hypergraph(

    setup_partitioner_hypergraph(N::Matrix{Int};
        num_nodes::Int = maximum(N),
        num_edges::Int = size(N, 2),
        node_weights::Vector{Int} = ones(Int, num_nodes),
        edge_weights::Vector{Int} = ones(Int, num_edges),
        groups = [Int[]]
    )

Set up a hypergraph structure for a given neighborship matrix. `N` should be a
matrix with two rows, with one pair of cells in each column. Optionally node and
edge weights can be provided. If a list of groups are provided, these nodes will
be accumulated together in the hypergraph.

[docstring: partition_hypergraph (src/partitioning.jl, line 467)]
signature: function partition_hypergraph(g::NamedTuple, n::Int, partitioner = MetisPartitioner(); expand = true)

    partition_hypergraph(g, n::Int, partitioner = MetisPartitioner(); expand = true)

Partition a hypergraph from [`setup_partitioner_hypergraph`](@ref) using a given
partitioner. If the optional `expand` parameter is set to true the result will
be expanded to the full graph (i.e. where groups are not condensed).
