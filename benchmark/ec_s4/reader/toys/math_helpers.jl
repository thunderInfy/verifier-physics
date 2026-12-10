# Toy helpers (our own code): the logarithmic mean and its reciprocal, with a series branch near x = y.
# The reader resolves ln_mean / inv_ln_mean by name to the N4 rule; this body is only parsed and described.

"""
    ln_mean(x, y)

Logarithmic mean (x - y) / (log(x) - log(y)), with a series for x close to y.
"""
@inline function ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return (x + y) / (2 * (1 + u / 3 + u * u / 5 + u * u * u / 7))
    else
        return (x - y) / log(x / y)
    end
end

@inline function inv_ln_mean(x, y)
    threshold = 1.0e-4
    z = (x - y) / (x + y)
    u = z * z
    if u < threshold
        return 2 * (1 + u / 3 + u * u / 5 + u * u * u / 7) / (x + y)
    else
        return log(x / y) / (x - y)
    end
end

# a helper with a branch for a removable singularity that is NOT registered (N4): refused by name
@inline function my_log_mean(x, y)
    if abs(x - y) < 1.0e-8
        return x
    end
    return (x - y) / log(x / y)
end
