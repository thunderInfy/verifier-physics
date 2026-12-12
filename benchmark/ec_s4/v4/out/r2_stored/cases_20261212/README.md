# Round 2, stored: case files

The 7004 round-2 cases (r2A 3326, r2B 1975, r2C 1703; 14008 files, `<set>/<id>/{case.jl,helpers.jl}`; 12,371,426
bytes of content, about 88 MB on disk as small files) are not committed. What is committed: the generator
(`benchmark/ec_s4/v4/r2_stored.py`, which calls `benchmark/ec_s4/review_r2/` unchanged), the seeds (GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C,
truth SEED 7243), and `MANIFEST.json`: for every case its id, group, seed flux, operators, description, truth label,
seeds, and the path, sha256 and size of each file, with the sha256 of every generator file.

Generation is deterministic (three generations byte-identical), so the files are reproduced byte for byte by

    uv run python benchmark/ec_s4/v4/r2_stored_materialise.py

which regenerates every case into this directory, checks every file against `MANIFEST.json` and exits non-zero on
any difference, missing file or extra file. `r2_stored_run.py run` and `r2_stored_j0.py run` refuse until it has
run; the report phases and the committed results need only `MANIFEST.json`.
