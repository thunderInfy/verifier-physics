# Round 3 harvest environments (AMENDMENT D (iv)-(v): the environment summary, before the scored run)

Written by `harvest.py env-status benchmark/stepmap/out/harvest_env` from the markers and logs that
`benchmark/stepmap/install_harvest_envs.sh` left under `/tmp/w0708/h3` (installed outside the sandbox, before the
run). Every repository of the harvest set has a `done.` or a `failed.` marker, so the installer was not run again
for this summary. `status.json` is the file the run reads; `install.log` is the installer's summary log (passes 1-4,
with the hand-removed markers and the two logged installer fixes); `logs/` holds each repository's log, the Python
freeze lists and the Julia manifests (version lists only). In every repository the checked-out commit equals the
record commit of `population_archives.json`.

16 OK, 2 FAILED. A FAILED repository gives UNKNOWN 'environment' for all its maps (the run checks the environment
before the adapter).

| repository | status | maps in the harvest set | reason |
|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | OK | 35 | |
| FiniteVolumeTransportPhenomena/JFVTool.jl | OK | 26 | |
| GeoscienceAustralia/anuga_core | OK | 37 | |
| SciML/FiniteVolumeMethod.jl | OK | 1 | |
| SciML/RootedTrees.jl | OK | 1 | |
| WIAS-PDELib/VoronoiFVM.jl | OK | 20 | |
| code-saturne/code_saturne | OK | 19 | |
| gimli-org/pyGIMLi | OK | 26 | |
| idaholab/moose | OK | 17 | |
| mberto79/XCALibre.jl | OK | 21 | |
| mdolab/adflow | FAILED | 7 | the import check fails: `libmpi.so.40: cannot open shared object file` (no MPI library on this machine; not chased) |
| simpeg/discretize | OK | 2 | |
| simpeg/simpeg | OK | 18 | OK on pass 4, after the logged installer fix (setuptools_scm pretend version only for the discretize build step) |
| sintefmath/Jutul.jl | OK | 59 | |
| stfc/PSyclone | OK | 20 | |
| trixi-framework/Trixi.jl | OK | 80 | |
| usnistgov/fipy | OK | 2 | |
| vavrines/Kinetic.jl | FAILED | 1 | the build of its dependency FiniteMesh runs a system `pip3 install meshio scipy --user --break-system-packages`, and this machine has no system pip3 (`logs/vavrines__Kinetic.jl.log` line 1013; status.json's reason is the log's last line, a stack frame) |

The 8 maps of the two FAILED repositories have no adapter in the manifest either (adflow: 7 'not a step map';
Kinetic.jl: 1 'needs mesh/domain/solver set-up'), so the FAILED environments change no map that would have been
called; the run reports them under 'environment', as D (v) says.

Installer fixes, all logged in install.log and committed before the run: pass 2 ran the fixed script after a pass 1
that ran the unfixed one by mistake (every Python repository failed at once on an existing venv; markers removed,
logs kept as `*.aborted.log` under /tmp); simpeg and Kinetic.jl (commit "stepmap install_harvest_envs.sh: two fixes
to our installer" on this branch's history).
