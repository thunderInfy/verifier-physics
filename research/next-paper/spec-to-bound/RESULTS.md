# From a Burgers spec's bytes to its sharp monotone CFL radius

## Baseline, recorded before any code in this folder was written

A crude probe looked at the distinct Burgers `numerical_flux` strings in the repo's specs, broken twins included. It
found 17. A script rewrote each string by hand-chosen identities into the fixed file layout that
`research/numspec-semantics/pipeline` accepts, and the verified solver was run on the rewritten text. The identities were
tested at 200 points each, not proved.

| outcome of the old route | strings | which |
|---|---|---|
| certified | 4 | Rusanov (1/3), Engquist-Osher (1), Godunov in square form (1), the broken twin of BA-09 (0) |
| `unsupported` by the solver | 2 | Godunov in max form, and its broken twin |
| not rewritten by the script | 11 | 5 divide by something that is not a numeral, 6 are wave-propagation rows |

One file took 84 to 247 s, because the whole proof source is sent to Lean on every call.

These 17 strings are the **development set**: we knew them, and these outcomes, before writing the reader below. They
cannot be counted as unseen inputs later.
