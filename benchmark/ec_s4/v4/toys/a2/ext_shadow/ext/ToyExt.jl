module ToyExt

using StaticArrays

struct Foo
    a::Float64
end

StaticArrays.SVector(x::Foo) = SVector(x.a, x.a, x.a)

end # module
