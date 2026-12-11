struct Foo
    a::Float64
end

Base.sum(x::Foo) = x.a
