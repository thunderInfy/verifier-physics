# Round 7, G1: install the merged Trixi.jl project (env_rebuild_r7.py merge) with no resolve.
# Usage: julia --startup-file=no install_r7.jl STEP PROJECT_DIR   (STEP = hash | instantiate | precompile | using)
#   hash         recompute project_hash for the new Project.toml (three more deps, a new [sources] path) and write it
#                into Manifest.toml's project_hash line; nothing else in the file changes
#   instantiate  Pkg.instantiate() (no resolve, update or add); then the manifest must be byte-identical to before
#                and its project_hash must equal the recomputed one
#   precompile   Pkg.precompile()
#   using        in this process: using Trixi, Convex, ECOS, NLsolve; writes PROJECT_DIR/../versions.json
using Pkg, TOML, Dates, SHA
const STEP, P = ARGS[1], ARGS[2]
log(x...) = (println(Dates.format(now(UTC), "yyyy-mm-ddTHH:MM:SS"), " ", x...); flush(stdout))
mf() = joinpath(P, "Manifest.toml")
filesha(p) = bytes2hex(open(sha256, p))
Pkg.activate(P)
resolve_hash() = string(Pkg.Types.project_resolve_hash(Pkg.Types.EnvCache(), VERSION))

if STEP == "hash"
    h = resolve_hash()
    txt = read(mf(), String)
    m = collect(eachmatch(r"(?m)^project_hash = \"[0-9a-f]{40}\"$", txt))
    length(m) == 1 || error("expected one project_hash line, found $(length(m))")
    write(mf(), replace(txt, m[1].match => "project_hash = \"$h\""))
    log("project_hash set to ", h)
elseif STEP == "instantiate"
    before = filesha(mf())
    t0 = time(); Pkg.instantiate(); log("instantiate: ", round(time() - t0, digits = 1), " s")
    after = filesha(mf())
    before == after || error("Pkg rewrote Manifest.toml during instantiate ($before -> $after)")
    env = Pkg.Types.EnvCache()
    h = resolve_hash()
    log("project hash ", h, " manifest project_hash ", env.manifest.project_hash, "; manifest sha256 ", after)
    string(env.manifest.project_hash) == h || error("project hash differs from the manifest's")
elseif STEP == "precompile"
    t0 = time(); Pkg.precompile(); log("precompile: ", round(time() - t0, digits = 1), " s")
elseif STEP == "using"
    t0 = time()
    @eval using Trixi, Convex, ECOS, NLsolve
    tu = time() - t0
    log("using Trixi, Convex, ECOS, NLsolve: ", round(tu, digits = 1), " s; Trixi at ", pathof(Trixi))
    using LinearAlgebra
    deps = Pkg.dependencies()
    ver(n) = (x = [d for d in values(deps) if d.name == n]; length(x) == 1 ? string(x[1].version) : nothing)
    exts = sort([string(k.name) for k in keys(Base.loaded_modules) if occursin("Ext", string(k.name)) &&
                 (startswith(string(k.name), "Trixi"))])
    env = Pkg.Types.EnvCache()
    doc = Dict("julia" => string(VERSION), "OpenBLAS_jll" => ver("OpenBLAS_jll"),
               "libblastrampoline_jll" => ver("libblastrampoline_jll"), "Trixi" => ver("Trixi"),
               "Convex" => ver("Convex"), "ECOS" => ver("ECOS"), "ECOS_jll" => ver("ECOS_jll"),
               "NLsolve" => ver("NLsolve"), "blas_config" => string(BLAS.get_config()),
               "project_hash" => resolve_hash(), "project_hash_ok" => string(env.manifest.project_hash) == resolve_hash(),
               "manifest_sha256" => filesha(mf()), "using_ok" => true, "using_seconds" => round(tu, digits = 1),
               "extensions_loaded" => exts, "cpu" => Sys.cpu_info()[1].model, "cpu_threads" => Sys.CPU_THREADS,
               "depot_path" => DEPOT_PATH, "at" => Dates.format(now(UTC), "yyyy-mm-ddTHH:MM:SSZ"))
    js(s::AbstractString) = "\"" * escape_string(s, "\"") * "\""   # our strings are ASCII paths / names
    jv(v) = v === nothing ? "null" : v isa AbstractString ? js(v) : v isa Union{Bool,Number} ? string(v) :
            "[" * join(js.(string.(v)), ", ") * "]"
    open(joinpath(dirname(P), "versions.json"), "w") do io
        print(io, "{\n", join(["  " * js(k) * ": " * jv(v) for (k, v) in sort(collect(doc), by = first)], ",\n"),
              "\n}\n")
    end
    log("versions: ", doc)
else
    error("unknown step $STEP")
end
