# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Download the official Julia binary into /tmp/w0644/julia (network on); timed.
set -e
mkdir -p /tmp/w0644/dl
cd /tmp/w0644/dl
curl -sSL -o versions.json https://julialang-s3.julialang.org/bin/versions.json
python3 -I /tmp/w0644/jl_version.py versions.json > jl.txt
cat jl.txt
URL=$(sed -n 2p jl.txt | cut -d' ' -f1)
SHA=$(sed -n 2p jl.txt | cut -d' ' -f2)
t0=$(date +%s.%N)
curl -sSL -o julia.tar.gz "$URL"
t1=$(date +%s.%N)
echo "$SHA  julia.tar.gz" | sha256sum -c
rm -rf /tmp/w0644/julia && mkdir -p /tmp/w0644/julia
tar -xzf julia.tar.gz -C /tmp/w0644/julia --strip-components=1
t2=$(date +%s.%N)
echo "download_s $(echo "$t1 - $t0" | bc) extract_s $(echo "$t2 - $t1" | bc)"
du -sh julia.tar.gz /tmp/w0644/julia
/tmp/w0644/julia/bin/julia --version
