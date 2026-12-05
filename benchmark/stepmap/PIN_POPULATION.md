# Round 3 population (s13.2): pin candidate

Candidate for the team's PREREG line; this file does not edit `benchmark/ARTIFACT_PREREG.md`. Written after one run of
the committed script and before any probe, layer 1 or layer 2 run on a listed map (no adapter was written or opened
for any of them).

## Files

- `benchmark/stepmap/population.py` sha256 `533fff765ef440a8433ee9b1e57c3a2aee54609908f0a9aaf0b15e514760176e`: the script; its docstring (R1 to R12) is the rule text.
- `benchmark/stepmap/population_jl.jl` sha256 `03479fc2501adecfdebab16b333c0d12dbaa65d6e7dd810046070f8948e34c56`: the Julia side (Julia's own parser, Base only; decides nothing).
- `benchmark/stepmap/population_archives.json` sha256 `8bdf992dd89d6813d51902c852c5d9872a8d7de371a1d60c0bc9a5cf903fccff`: the input pin, one tree sha256 per repository (R1).
- `benchmark/stepmap/population.json` sha256 `955ce5165b10f762caf8d379fe907dd3786b6d2d120b70e90d42ca90ce3e762f`: the output of one run.
- `benchmark/stepmap/population.md` sha256 `99e8633b5a32baaea7f99d54895d0db81c6f43f6fde2cc2b607039bbfd05e9a5`: its summary, written by the same run.

Other inputs, by sha256 in `population.json` `inputs`: `benchmark/artifact_harvest/source_list.json`,
`benchmark/artifact_harvest/grep_rule.json`; Python 3.12 (ast), Julia 1.13.4 (the route (b) install).

Command: `uv run python benchmark/stepmap/population.py --clones /tmp/harvest/clones --julia /tmp/w0708/julia/bin/julia --out benchmark/stepmap/population.json`.
`tests/test_stepmap_population.py` checks these hashes, the counts and the fields, and reruns the script when the clones
and Julia are present (the rerun gave the same bytes as the committed output).

## What the population is

A candidate is a public Python or Julia function (method, functor) in one of the 30 repositories of
`source_list.json` at its record commit, whose name or stepper type matches STEP_NAME, STEPPER_TYPE or the grep rule's
T pattern, and whose body shows a right-hand side by call structure: it calls one of its parameters (F-argument),
calls `p.f(...)`-like attributes of a parameter (F-object), of `self` (F-instance) or of a local name (F-local),
passes a parameter to a definition that has such evidence (F-delegate, repository-wide fixpoint), or takes a
parameter named like a right-hand side (F-signature). The patterns are in `population.json` under `patterns`.
C, C++, CUDA and Fortran definitions are found by line regexes on the name only and listed as excluded.

Repositories added by the grep rule: none. `grep_rule.json` (v1) searches the tracked files of the `source_list.json`
repositories and has no step that adds a repository (R2).

## Counts (from `population.json` `counts`)

| | count |
|---|---|
| candidates | 3528 |
| in scope | 1365 (Python 566, Julia 799) |
| excluded, primary reason: compiled language (C 1672, C++ 154, CUDA 1, Fortran 252) | 2079 |
| excluded, primary reason: needs network or GPU | 38 |
| excluded, primary reason: API cannot take a user f | 17 |
| excluded, primary reason: arithmetic in a compiled extension (15 Cython definitions, 14 Python bodies calling compiled names) | 29 |
| excluded, primary reason: source does not parse | 0 (13 Python files do not parse, none holds a NAME match) |
| not public (listed apart: 148 underscore names, 2 underscore classes, 17 nested) | 167 |
| contract of the 1365 in scope: state / increment / undeclared | 0 / 0 / 1365 |

Per repository: `population.md`. Adapter kind of the in-scope candidates: delegate 1123, argument 141, local 40,
signature 30, object 19, instance 7, global-julia 5.

The two maps used by the 13.5 soundness runs are found by the rules and are in scope: pyGIMLi
`RungeKutta.step` (F-instance, `self.solver.explicitRHS`) and moose `SSPRK.solveStep` (F-argument, `f`).

## Read before use

- No contract is declared by any docstring in the words of the patterns (R10). Under s13.3 the contract is declared
  per map before probing; for these maps it must be declared from the code by a person (e.g. `return self.u`) and
  recorded before the probe, or the map is probed under both contracts with the choice stated. The script does not
  read code for the contract (R12 d).
- Over-inclusion is large: 1123 of the 1365 in-scope candidates qualify only through F-delegate, which takes in much
  solver and assembly plumbing (XCALibre.jl, Jutul.jl, code_saturne's Python GUI). The probe rejects or marks these
  UNKNOWN; the brief asked for over-inclusion rather than silent exclusion.
- The compiled-language count is a count of regex definition lines whose name matches, not of step maps (R12 c).
- Erratum in `population.md` (generated, left as produced): its last line says the 190 unread files are "larger than
  the grep rule's limit"; all 190 are symbolic links (`population.json` `skipped_files`, reason "symbolic link").
- Development runs (disclosed): two runs of earlier versions of the script on the same inputs, outputs not kept, were
  made while writing it. Changed after the first: tracked files read with ls-tree/cat-file instead of git archive
  (export-ignore dropped files); a leading UTF-8 byte-order mark is removed (two pyGIMLi files did not parse);
  F-local extended to attributes of local names and F-delegate added, because Trixi.jl's 3Sstar and PERK2/3/4
  `step!` were missed. STEP_NAME, STEPPER_TYPE, RHS_ATTR, RHS_PARAM and the contract patterns were not changed after
  any run. The second development run's output equals the committed one except for the script's sha256 (only the
  docstring changed in between).
- `benchmark/artifact_harvest/exec_r2/scripts/install.sh` (route (b)) builds sources with `git archive`, which honours
  export-ignore; this script does not use those trees. Whether any route (b) source lost files that way was not
  checked here.
