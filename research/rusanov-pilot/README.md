# Rusanov CFL pilot

## Replay both routes

From the repository root with Python 3.11+, sh, Elan, the pinned Lean
toolchain and prebuilt packages, run

```sh
python3 -I -B -S research/rusanov-pilot/compare.py
```

Use absolute library directories on `LEAN_PATH` or leave it unset to use
`lean/.lake/packages/*/.lake/build/lib/lean`. The direct script also uses
`mktemp`, `diff` and either `sha256sum` or `shasum`. No Lake build is needed.

[compare.py](compare.py) checks the SHA-256 of [the manifest](upstream.sha256),
all 36 files and both routes before importing project code from a fresh
temporary copy. It checks the UTF-8 hash of `source(raw, True)` before pilot
additions and compares the two Lean version reports with the toolchain pin.
Separate Lean processes check the exact types and axiom reports. The
certificate driver checks the target occurs once in the assembly and
appends the identical pilot fragment from [Goals.lean](Goals.lean).

## What matches

Both routes share the problem, real definitions, Lean and Mathlib. The
statements, answer 1/3, direct strategy and fixed pair were known in advance.
`Step λ c` means componentwise monotonicity of the update on the CFL box.

| Shared conclusion | Direct proof | [Certificate proof](CERTIFICATE.md) | Falsification control |
| --- | --- | --- | --- |
| Positive — Step λ (1/3) for every λ > 0 | Center bound with factor 3 | Specialize Sharp at equality | The pair contradicts the stronger endpoint 1/2. |
| Sharp — for c ≥ 0 and each λ > 0, Step λ c iff c ≤ 1/3 | Bound and explicit violating family | The pipeline computes 1/3 from the flux in [local.json](../../papers/sclit-2027/local.json) and transfers its certified bound to H. | Positive at 1/3 rules out a sharp cutoff at 1/4. |
| Pair — ordered in-box inputs with a strict drop at λ = 1, c = 1/2 | Rational evaluation | Transport acceptance of the supplied witness | Freezing speed at 2/5 gives 2/25 then 7/50, losing the drop. |

The file's proposal 1/2 is refuted. Deleting it preserves the certificate.
Pair checks one supplied witness separately from failure for every c > 1/3
and λ > 0. The historical [IndependentTargetFull bridge](../next-paper/independent-target/full/RusanovFull.lean)
imports two generated proofs and rescales a violation from some λ. It
provides no direct baseline or replay of both fixed-step bridge directions.

## Exact Python illustration

From the checked display `z=(1,-1,1), l=(0,-1,0), r=(0,0,0)`, use **supplied**
t = 1/5. For each end e = l, r, scale (1−t)z + te by c/λ = 1/2.
The resulting u = (2/5,−1/2,2/5), v = (2/5,−2/5,2/5) give H values
−1/20 and −2/25. S(a,b,d) = (−d,−b,−a) reverses order. Since
F(−q,−p) = F(p,q), H(Su) = −H(u). Swapping to (Sv,Su) gives the exact
Pair inputs and outputs 2/25 and 1/20.

Python checks these instances and the speed change with fractions outside
Lean. It neither selects t nor proves a universal identity. The 1/4
exclusion follows mathematically from Lean's Positive and 1/4 < 1/3.
Run `python3 -B -S research/rusanov-pilot/test_compare.py` for offline
tamper and control tests.

Only `propext`, `Classical.choice` and `Quot.sound` are allowed. Trust
includes source selection, scripts, I/O, output rendering, installed tools,
compiled libraries and the Lean kernel. Hashes check bytes against pins.
They cannot authenticate authorship, tools or compiled dependencies.

## Isolated replay

For the certificate alone, run from the repository root

```sh
python3 -B -S research/rusanov-pilot/certificate.py
```

### Direct proof

`Goals.lean` freezes the original target bytes in a noncomputable section
and appends the supplied propositions. It imports only Mathlib's real
number basics. Keep this file fixed for independent proofs.

`Direct.lean` proves the three propositions for this known case using the
supplied strategy and Mathlib. It splits the flux comparison at the fixed
state and bounds the center increment by cancellation and the Lipschitz
bound on the speed. For every positive λ and c > 1/3, the proof of
`sharp` uses a family with centers (3c + 1)/(6λ) and c/λ. The separate
`pair` proof evaluates the prescribed centers 2/5 and 1/2 at λ = 1 exactly.

From `lean/`, with the pinned toolchain installed in Elan and `LEAN_PATH`
containing the compiled Mathlib and dependency directories, run

```sh
sh ../research/rusanov-pilot/replay.sh
```

The script checks the toolchain pin and both source hashes, compiles the
frozen goals in a temporary directory, then checks the exact theorem types
and axiom reports. It runs Lean directly and removes the temporary files.
