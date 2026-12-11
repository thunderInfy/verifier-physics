using MuladdMacro
function g(a, b, c)
    op = @muladd :*
    y = a * b + c
    return y
end
