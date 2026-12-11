struct Foo
    a::Float64
end

(::Type{SVector})(x::Foo) = SVector(x.a, x.a, x.a)
