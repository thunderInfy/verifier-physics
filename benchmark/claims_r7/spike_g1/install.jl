# w0933 G1 spike, step 1: locked Trixi env (committed Manifest, Trixi path repointed to the scratch source), then
# add Convex, ECOS, NLsolve preserving every locked version if possible. Records timings and the manifest diff.
using Pkg, TOML, Dates
const S = "/tmp/w0933_g1"
const P = joinpath(S, "proj")
const LOCK = ARGS[1]   # committed trixi-framework__Trixi.jl.Manifest.toml
log(x...) = (println(Dates.format(now(UTC), "HH:MM:SS"), " ", x...); flush(stdout))

function versions(man)
    d = TOML.parsefile(man)["deps"]
    Dict(k => (get(v[1], "version", "stdlib"), get(v[1], "git-tree-sha1", get(v[1], "path", ""))) for (k, v) in d)
end

mkpath(P)
man = read(LOCK, String)
man2 = replace(man, "/tmp/w0708/h3/src/trixi-framework__Trixi.jl" => joinpath(S, "src", "Trixi"))
@assert man2 != man
write(joinpath(P, "Manifest.toml"), man2)
d = TOML.parsefile(LOCK)["deps"]
write(joinpath(P, "Project.toml"), """
[deps]
SHA = "$(d["SHA"][1]["uuid"])"
Trixi = "$(d["Trixi"][1]["uuid"])"

[sources]
Trixi = {path = "$(joinpath(S, "src", "Trixi"))"}
""")
Pkg.activate(P)
t0 = time(); Pkg.instantiate(); log("instantiate locked: ", round(time() - t0, digits=1), " s")
before = versions(joinpath(P, "Manifest.toml"))
cp(joinpath(P, "Manifest.toml"), joinpath(S, "Manifest.locked.toml"); force=true)

t0 = time()
mode = "PRESERVE_ALL"
try
    Pkg.add(["Convex", "ECOS", "NLsolve"]; preserve=Pkg.PRESERVE_ALL)
catch e
    log("PRESERVE_ALL failed: ", sprint(showerror, e))
    global mode = "PRESERVE_TIERED (after PRESERVE_ALL failed)"
    Pkg.add(["Convex", "ECOS", "NLsolve"])
end
log("add (", mode, "): ", round(time() - t0, digits=1), " s")
after = versions(joinpath(P, "Manifest.toml"))
cp(joinpath(P, "Manifest.toml"), joinpath(S, "Manifest.added.toml"); force=true)

println("== moved (present before, different version or tree after)")
for k in sort(collect(keys(before)))
    haskey(after, k) || (println("  REMOVED ", k, " ", before[k]); continue)
    before[k] != after[k] && println("  MOVED ", k, " ", before[k][1], " -> ", after[k][1], "  ", before[k][2], " -> ", after[k][2])
end
println("== added")
for k in sort(collect(keys(after)))
    haskey(before, k) || println("  ADDED ", k, " ", after[k][1], "  ", after[k][2])
end

t0 = time(); Pkg.precompile(); log("precompile: ", round(time() - t0, digits=1), " s")
t0 = time()
@eval using Convex, ECOS, NLsolve, Trixi
log("using Convex, ECOS, NLsolve, Trixi: ", round(time() - t0, digits=1), " s")
for ext in (:TrixiConvexECOSExt, :TrixiNLsolveExt)
    m = Base.get_extension(Trixi, ext)
    log("extension ", ext, " loaded: ", m !== nothing)
end
import ECOS
eu = TOML.parsefile(joinpath(P, "Manifest.toml"))["deps"]["ECOS_jll"][1]["uuid"]
ecosjll = Base.loaded_modules[Base.PkgId(Base.UUID(eu), "ECOS_jll")]
log("ECOS_jll libecos: ", ecosjll.libecos)
log("ECOS_jll artifact dir: ", ecosjll.artifact_dir)
Pkg.status(["Convex", "ECOS", "NLsolve", "Trixi", "ECOS_jll"]; mode=Pkg.PKGMODE_MANIFEST)
log("install done")
