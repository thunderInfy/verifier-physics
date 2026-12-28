# Checking the Burgers theorems with a second kernel

Lean's kernel has checked every theorem listed in `../lean_files.json`. Here we give the 13 names of the group
`milestone-burgers` (10 theorems and 3 definitions) to a second kernel, nanoda, a separate program written in Rust.
The exporter writes each name, with everything it depends on, Mathlib and Lean's library included, to
a text file, and nanoda checks every declaration in that file.

**Result, 2026-12-28: all 13 names accepted.** Each name with its outcome is in `results.json`.

| Export | Names | Size | Declarations | Export: time, peak memory | Check: time, peak memory |
|---|---|---|---|---|---|
| `burgers-jump` | 10 | 309.1 MB | 47,263 | 115.9 s, 3.48 GB | 179.8 s, 0.35 GB |
| `burgers-spec` | 3 | 57.3 MB | 12,984 | 17.4 s, 2.42 GB | 38.2 s, 0.63 GB |

The machine has 4 CPUs (AMD EPYC 7B12) and 16.8 GB of memory, and was busy with other work, which probably made this slower. With
compiling our files the group took 15.5 minutes. That is all we can say about a GitHub runner: we have not tried one,
and we have no numbers for the other groups. Exporter and checker each had a limit of 10 GiB on address space, which is
what a program reserves and not the memory it uses; the table gives the memory used.

**Controls.** All 10 ended as expected. Accepted: a small true theorem, and the export of `spec_godunov_H2_to_H6`.
Rejected: `False` and `2 + 2 = 5`, both added without Lean's kernel; a proof with `sorry`; a proof with `native_decide`;
and that same export with the proof replaced by another theorem's. A name that does not exist gives an error. Too little
memory and too little time give "ran out", not "accepted".

**Not run:** `roe-lower`, `spec-files`, `one-step-schemes` and `second-order`. We stopped after this group on purpose.

## What this shows

For these 13 names, a bug in Lean's kernel alone did not let a false proof through. We still trust:
- the exporter, to write what Lean compiled;
- nanoda, with its parser and its built-in arithmetic on `Nat` and handling of `String`;
- the Rust compiler;
- the axioms `propext`, `Classical.choice` and `Quot.sound`. Nanoda refuses any other.

It does not show that a statement or its hypotheses are the right ones, or that the model matches PyClaw's code. A
second kernel cannot see an empty or wrong statement. We ran this ourselves, so it is not an outside reproduction.

## Run it again

You need Lean (through elan) and Rust; we used rustc 1.101.0. In a folder `TOOLS` outside the repository:

    git clone https://github.com/leanprover/lean4export
    git -C lean4export checkout fb517af7d71065b28c256348afdf764308acc369    # tag v4.30.0-rc1
    (cd lean4export && lake build)
    git clone https://github.com/ammkrn/nanoda_lib
    git -C nanoda_lib checkout 7aa17cf6d5aca6a298db935f5a317076db2d1e25     # version 0.4.33
    (cd nanoda_lib && cargo build --release --locked)

Then, from the root of this repository, with `WORK` a folder with about 1 GB free:

    (cd lean && lake exe cache get)
    R=papers/exact-step-limits/replay
    T="--exporter TOOLS/lean4export/.lake/build/bin/lean4export --checker TOOLS/nanoda_lib/target/release/nanoda_bin"
    uv run python $R/replay.py $T --work WORK --controls --out $R/results.json
    uv run python $R/replay.py $T --work WORK --group milestone-burgers --out $R/results.json

Both end with exit code 0 only if everything came out as above. The hashes of our two programs and of the exports are in
`results.json`. The hash of the checker can differ from build to build; it did between two of ours.
