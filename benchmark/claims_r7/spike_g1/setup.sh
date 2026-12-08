#!/bin/bash
# w0933 G1 spike: scratch Julia (same pinned tarball as the probe env) + Trixi source at the pinned commit.
set -u
S=/tmp/w0933_g1
cd "$S" || exit 1
if [ ! -x "$S/julia/bin/julia" ]; then
  curl -sSL -o "$S/dl/julia.tar.gz" https://julialang-s3.julialang.org/bin/linux/x64/1.13/julia-1.13.4-linux-x86_64.tar.gz || exit 1
  echo "cf1658f13b91facccd57d41464d7125a0e48a1d24f49062d71532d04d4ec4130  $S/dl/julia.tar.gz" | sha256sum -c || exit 1
  tar -xzf "$S/dl/julia.tar.gz" -C "$S/julia" --strip-components=1 || exit 1
fi
"$S/julia/bin/julia" --version
if [ ! -e "$S/src/Trixi/Project.toml" ]; then
  git --git-dir=/tmp/harvest/clones/trixi-framework__Trixi.jl/.git archive bf8b8f74d37311527e0cd5a83a212543689bb077 -o "$S/dl/trixi.tar" || exit 1
  tar -xf "$S/dl/trixi.tar" -C "$S/src/Trixi" || exit 1
fi
grep -n '^version' "$S/src/Trixi/Project.toml"
echo setup ok
