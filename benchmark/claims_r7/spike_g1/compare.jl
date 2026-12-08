# Compare spectrum.jl outputs against the first run: identical bytes, or the max abs difference.
# Usage: julia compare.jl SCRATCH RUN1 RUN2 ...
const S = ARGS[1]
runs = ARGS[2:end]
rd(run, f, T) = reinterpret(T, read(joinpath(S, "sp_" * run, f)))
ref = runs[1]
for run in runs
    println("## ", run, " vs ", ref)
    print("  env: ", replace(read(joinpath(S, "sp_" * run, "env.txt"), String), "\n" => " | "), "\n")
    for f in ("spectrum.txt", "members.txt", "trace.txt")
        println("  ", f, ": ", read(joinpath(S, "sp_" * ref, f)) == read(joinpath(S, "sp_" * run, f)) ? "IDENTICAL" : "DIFFERS")
    end
    for (f, T) in (("jacobian.bin", Float64), ("eigvals.bin", ComplexF64), ("coef2.bin", Float64), ("coef3.bin", Float64))
        a, b = rd(ref, f, T), rd(run, f, T)
        if a == b && read(joinpath(S, "sp_" * ref, f)) == read(joinpath(S, "sp_" * run, f))
            println("  ", f, ": IDENTICAL bytes (", length(a), " values)")
        elseif length(a) != length(b)
            println("  ", f, ": DIFFERENT LENGTH ", length(a), " vs ", length(b))
        else
            d = maximum(abs.(a .- b))
            # eigenvalues may come back in another order: also compare as sorted multisets
            extra = ""
            if T === ComplexF64
                key(x) = (real(x), imag(x))
                ds = maximum(abs.(sort(a; by = key) .- sort(b; by = key)))
                extra = ", sorted max abs diff " * string(ds)
            end
            println("  ", f, ": DIFFERS in ", count(a .!= b), " of ", length(a), " values; max abs diff ", d, extra)
        end
    end
end
