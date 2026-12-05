# AMENDMENT D (iii) pre-run adapter check, the only one allowed before the run: the adapter constructs, and one step
# on a trivial problem (y' = -y, y0 = [1.0, 2.0], t0 = 0.0, h = 0.1, Float64, no probe) returns a finite array of
# the right shape. No value is printed or compared, no order, no verifier call. Usage (cwd = a scratch directory):
#   julia --startup-file=no --project=<env> smoke_adapter.jl OUT.jsonl ADAPTER.jl ...
function main(args)
    open(args[1], "w") do io
        for file in args[2:end]
            m = Module(:Smoke)
            res = Dict{String,Any}("file" => abspath(file))
            try
                Base.include(m, abspath(file))
                step = Base.invokelatest(getfield, m, :step)
                shape = Base.invokelatest(getfield, m, :SHAPE)
                y = Base.invokelatest(step, 0.0, [1.0, 2.0], 0.1, (t, u) -> -u)
                res["constructs"] = true
                res["is_array"] = y isa AbstractArray
                res["shape_ok"] = y isa AbstractArray && size(y) == shape
                res["finite"] = y isa AbstractArray && all(isfinite, y)
                res["ok"] = res["shape_ok"] && res["finite"]
            catch e
                res["constructs"] = false
                res["ok"] = false
                res["error"] = first(split(sprint(showerror, e), '\n'))
            end
            println(io, "{", join(["\"$k\": " * (v isa AbstractString ? repr(String(v)) : string(v)) for (k, v) in sort(collect(res); by = first)], ", "), "}")
            flush(io)
        end
    end
end

main(ARGS)
