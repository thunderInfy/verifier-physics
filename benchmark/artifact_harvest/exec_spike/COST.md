EXPLORATORY: execution-extraction spike, cost on this VM (2 CPUs, 7 GB RAM). Not a round-2 result.

All figures from `/usr/bin/time -v` (wall clock, maximum resident set size of the timed process tree's largest
process) unless marked. Installs ran with the network on; precompiles and adapters ran inside bubblewrap without it.
Julia packages resolved by Pkg at install time (2026-12-03), not at each record's commit date.

## Python

| step | wall | peak RSS | disk |
|---|---|---|---|
| `uv venv --python 3.12` | 0.16 s | 20 MB | |
| `uv pip install pgcore scooby numpy>=2.4.0 setuptools matplotlib scipy` (wheels, no build) | 2.06 s | 55 MB | venv 332 MB |
| anuga_core build at the commit (`uv pip install` of the archive, meson-python) | 3.50 s, failed | 54 MB | archive 77 MB |
| adapter pyGIMLi (sandbox) | 1.19 s | 71 MB | |
| adapter moose (sandbox) | 0.50 s | 36 MB | |
| adapter anuga_core (sandbox, import attempt only) | 0.16 s | 17 MB | |

The anuga build failed at configure: meson.build:9 needs a C++ compiler and the VM has none (gcc only, no g++).
Installing one needs root; not attempted.

## Julia

Official binary 1.13.4 (latest stable in versions.json on 2026-12-03), sha256 checked:
download 1.74 s (288 MB tarball), extract 12.31 s, installed tree 1.1 GB.

| environment | install (Pkg develop + instantiate) | precompile (sandbox) | precompile peak RSS | depot after precompile |
|---|---|---|---|---|
| RootedTrees.jl | 5:45.47, peak 1.69 GB (first run: General registry download + 24 packages) | 0:42.00 (24 packages) | 0.44 GB | 157 MB |
| + StaticArrays, SHA (adapter needs) | 0:10.75, 0.61 GB | 0:27.88 (2 more) | 0.44 GB | 167 MB |
| ClimaTimeSteppers.jl | 0:09.05, 0.60 GB | 4:50.00 (29 new, 65 total) | 1.16 GB | 255 MB |
| XCALibre.jl | 0:17.44, 0.61 GB | 3:00.01 (90 new, 150 total) | 0.71 GB | 430 MB |

No precompile came near the 5 GB / 60 min stop rule (a watchdog sampled the summed RSS every 3 s; its sampled peaks
were 0.39, 0.40 and 0.51 GB, below the per-process `time -v` figure because of the 3 s sampling).

| adapter run (sandbox) | wall | peak RSS |
|---|---|---|
| RootedTrees.jl (11 artifacts) | 5.87 s | 0.36 GB |
| ClimaTimeSteppers.jl (3) | 7.65 s | 0.39 GB |
| XCALibre.jl (9) | 4.65 s | 0.50 GB |

## Disk (all under /tmp/w0644, scratch, not committed)

| item | size |
|---|---|
| Julia install | 1.1 GB |
| Julia tarball + versions.json | 290 MB |
| Julia depot (registry, 3 environments' packages and compile caches) | 430 MB |
| Python venv | 332 MB |
| source archives at the pinned commits (6 repositories) | 416 MB |
| anuga build copy | 77 MB |

Total about 2.6 GB. Wall clock for the whole spike is dominated by the first Julia install (registry) and the two
larger precompiles: about 15 minutes of machine time in all.
