import Base: getindex

getindex(v::SVector{3, Float64}, i::Int) = v.data[4 - i]
