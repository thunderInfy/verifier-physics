struct Foo
    a::Float64
end

SVector(x::Foo) = SVector(x.a, x.a, x.a)
