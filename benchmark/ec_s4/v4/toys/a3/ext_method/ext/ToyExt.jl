module ToyExt

struct Foo
    a::Float64
end

Base.evalpoly(x, p::Foo) = p.a

end # module
