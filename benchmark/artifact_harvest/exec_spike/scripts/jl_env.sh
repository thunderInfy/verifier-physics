# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Install step (network on): environment /tmp/w0644/env-<name> that develops the archived package at its commit.
# usage: jl_env.sh <name> <srcdir> [extra package names...]
NAME=$1; SRC=$2; shift 2
EXTRA="$*"
export JULIA_DEPOT_PATH=/tmp/w0644/depot
export JULIA_PKG_PRECOMPILE_AUTO=0
mkdir -p /tmp/w0644/env-$NAME
du -sb /tmp/w0644/depot 2>/dev/null | cut -f1 > /tmp/w0644/env-$NAME.depot_before
cat > /tmp/w0644/env-$NAME.jl <<EOF
using Pkg
Pkg.develop(path="$SRC")
for p in split("$EXTRA")
    Pkg.add(String(p))
end
Pkg.instantiate()
Pkg.status()
EOF
/usr/bin/time -v -o /tmp/w0644/time_env_$NAME.txt /tmp/w0644/julia/bin/julia --startup-file=no --project=/tmp/w0644/env-$NAME /tmp/w0644/env-$NAME.jl
echo "env exit $?"
du -sb /tmp/w0644/depot | cut -f1 > /tmp/w0644/env-$NAME.depot_after
grep -E "Elapsed|Maximum resident" /tmp/w0644/time_env_$NAME.txt
