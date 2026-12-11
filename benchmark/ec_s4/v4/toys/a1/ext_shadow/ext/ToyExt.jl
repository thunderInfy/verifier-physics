module ToyExt

struct Foo
    x::Float64
end

Base.muladd(x::Foo, y::Foo, z::Foo) = Foo(x.x * y.x + z.x)

end # module
