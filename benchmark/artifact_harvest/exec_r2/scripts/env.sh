# Route (b) round 2 toolchain: shared paths and pins (sourced by the other scripts; run them with bash).
# Scratch root (never committed). Every install step runs with network; every adapter and precompile runs under
# bubblewrap without network (sb.sh).
ROOT=/tmp/w0708
CLONES=/tmp/harvest/clones
R2=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
JULIA_VERSION=1.13.4
JULIA_URL=https://julialang-s3.julialang.org/bin/linux/x64/1.13/julia-1.13.4-linux-x86_64.tar.gz
JULIA_SHA256=cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130
PY_PACKAGES="pgcore==1.6.0 scooby==0.12.1 numpy==2.5.5 setuptools==84.2.1 matplotlib==3.11.2 scipy==1.18.1"
# repository dir name : commit (the round-1 adjudicated records' commits)
SOURCES="gimli-org__pyGIMLi:70fbea8fa9422657524123203b232416d6af2627
idaholab__moose:3ecc5d2d590b53bdb3087a2c599fed762e918e66:test/tests/time_integrators/explicit_ssp_runge_kutta
GeoscienceAustralia__anuga_core:2eb1c9b8731cb3a9999128c81de49762d22be3e0
SciML__RootedTrees.jl:0242c75c60cfa055015d81006060893b8a78bde9
CliMA__ClimaTimeSteppers.jl:70702b2133e965d9c78f4d082e8b16a039b4efe1
mberto79__XCALibre.jl:e22f1a32f6fcf8812041c7fd0b5d740a855e6c45"
