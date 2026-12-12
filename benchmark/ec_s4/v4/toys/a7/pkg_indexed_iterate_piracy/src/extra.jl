Base.indexed_iterate(t::SVector{3, Float64}, i::Int, state = 1) = (t[4 - i], i + 1)
