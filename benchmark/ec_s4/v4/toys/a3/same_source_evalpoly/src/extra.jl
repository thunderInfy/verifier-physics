struct Foo
    a::Float64
end

evalpoly(x, p::Foo) = p.a
