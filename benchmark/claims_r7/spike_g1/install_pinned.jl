# G1 spike part 2: rebuild part 1's scratch env from its resolved manifest (perk_env.Manifest.toml), with no
# resolve and no registry lookup of versions: Project.toml = part 1's direct deps, Manifest = perk_env with only
# Trixi's path changed to this scratch source, then Pkg.instantiate() and Pkg.precompile().
# Usage: julia install_pinned.jl PERK_ENV_MANIFEST   (scratch dir from ENV G1_SCRATCH)
using Pkg, TOML, Dates
const S = get(ENV, "G1_SCRATCH", "/tmp/w0933_g1")
const P = joinpath(S, "proj")
log(x...) = (println(Dates.format(now(UTC), "HH:MM:SS"), " ", x...); flush(stdout))

mkpath(P)
man = read(ARGS[1], String)
man2 = replace(man, "/tmp/w0933_g1/src/Trixi" => joinpath(S, "src", "Trixi"))
write(joinpath(P, "Manifest.toml"), man2)
d = TOML.parsefile(ARGS[1])["deps"]
u(k) = d[k][1]["uuid"]
write(joinpath(P, "Project.toml"), """
[deps]
Convex = "$(u("Convex"))"
ECOS = "$(u("ECOS"))"
NLsolve = "$(u("NLsolve"))"
SHA = "$(u("SHA"))"
Trixi = "$(u("Trixi"))"

[sources]
Trixi = {path = "$(joinpath(S, "src", "Trixi"))"}
""")
Pkg.activate(P)
t0 = time(); Pkg.instantiate(); log("instantiate pinned: ", round(time() - t0, digits=1), " s")
after = TOML.parsefile(joinpath(P, "Manifest.toml"))["deps"]
nd = 0
for (k, v) in d
    a = get(after, k, nothing)
    if a === nothing || get(a[1], "version", "") != get(v[1], "version", "") ||
       get(a[1], "git-tree-sha1", "") != get(v[1], "git-tree-sha1", "")
        println("  DIFFERS from perk_env: ", k); global nd += 1
    end
end
log("entries differing from perk_env: ", nd, " (of ", length(d), "; extra after: ", length(setdiff(keys(after), keys(d))), ")")
t0 = time(); Pkg.precompile(); log("precompile: ", round(time() - t0, digits=1), " s")
t0 = time()
@eval using Convex, ECOS, NLsolve, Trixi
log("using Convex, ECOS, NLsolve, Trixi: ", round(time() - t0, digits=1), " s")
log("install done")
