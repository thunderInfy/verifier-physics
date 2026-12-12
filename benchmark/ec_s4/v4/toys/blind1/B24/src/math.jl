@inline function preprocess_state(x)
    y = x^2
    @boundscheck y = x
    return y
end
