# Round 7, G1: the serialisation and hash of a PERK member, in one place. Included by member.jl (the docs rebuild),
# by member_hook.jl and by run_probe_g1.jl (the adapter's MEMBER and the objects the step code runs with), so every
# hash of a member is computed by the same function.
#
# Serialisation (the hashed bytes): every Float64 coefficient field, in the order below, each value as IEEE 754 binary64
# little-endian (8 bytes), arrays column-major; sha256 over the concatenation.
#   PairedExplicitRK2: a_matrix (2 x (S-2), column-major), c (S), b1, bS, cS, dt_opt            -> 18 doubles for S = 6
#   PairedExplicitRK3: a_matrix (2 x (S-2), column-major), c (S), dt_opt                         -> 21 doubles for S = 8
# (methods_PERK2.jl:139-149 / methods_PERK3.jl:142-149: the structs' Float64 fields in declaration order. PERK3 stores
# no b: its weights are literals in the update. num_stages is an Int, recorded as S, not hashed.)
# The type is matched by name (nameof), so the functions need no Trixi in scope.
using SHA

const MEMBER_FIELDS = (PairedExplicitRK2 = (:a_matrix, :c, :b1, :bS, :cS, :dt_opt),
                       PairedExplicitRK3 = (:a_matrix, :c, :dt_opt))

"""(fields, names, values) of a member: every Float64 field of its struct must be in the fixed list for its type
name, and nothing else (a layout change stops here). Throws for any other type."""
function member_values(alg)
    T = typeof(alg)
    fields = get(MEMBER_FIELDS, nameof(T), nothing)
    fields === nothing && error("REFUSED: $T is not PairedExplicitRK2 or PairedExplicitRK3")
    fl = Tuple(f for f in fieldnames(T) if fieldtype(T, f) <: Union{Float64, Nothing, Array{Float64}})
    fl == fields || error("REFUSED: $T coefficient fields are $fl, expected $fields")
    names, vals = String[], Float64[]
    for f in fields
        v = getfield(alg, f)
        v isa Float64 || v isa Array{Float64} || error("REFUSED: $T.$f is $(typeof(v)) (dt_opt nothing?)")
        if v isa Array
            for I in CartesianIndices(v)          # column-major
                push!(names, string(f, "[", join(Tuple(I), ","), "]")); push!(vals, v[I])
            end
        else
            push!(names, string(f)); push!(vals, v)
        end
    end
    return fields, names, vals
end

member_le(x::Float64) = reinterpret(UInt8, [htol(reinterpret(UInt64, x))])

"""The hashed bytes of a member (member_values' values, binary64 little-endian, concatenated)."""
member_bytes(alg) = reduce(vcat, member_le.(member_values(alg)[3]))

"""sha256 (hex) of member_bytes(alg)."""
member_sha256(alg) = bytes2hex(sha256(member_bytes(alg)))
