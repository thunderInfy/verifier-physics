# Two cached Burgers proof replays

The first reader reproduced the sharp CFL number **1/3** for local Rusanov
and the attained optimum **1/2** among consistent fluxes matching three of
its values. A fresh reader reproduced the **exact fourth-value interval**
among optimizers on a later snapshot. The first snapshot lacked that proof.

## Inputs and environment

Separate sessions used Codex CLI `0.177.3`, model `gpt-6.3-astra`, high
reasoning effort and independent copies of one tool bundle. The linked
prompts are verbatim. Their paths refer to disposable sandboxes.

[Discovery prompt](discovery-prompt.txt)

```text
commit                 ca08010f20ca58ef9e8df201cf6765ef171a3fd6
source.tar.zst SHA256  3bd5c05320b2d8eb297a7a51836ceddb2538ac442d4330ff0be7cf1731787a0b
prompt_sha256          c5bf4a7b656e3377d7d609a2ddab5a0dd15a5768639f7910b591c41afb1d3b4c
```

[Workshop prompt](workshop-prompt.txt)

```text
commit                 4502bcaf2b26320de8f045743222f36099d2a564
source.tar.zst SHA256  5f724a7ab28463550cdcddbf003add6766b366535d2457db7bbf69af88721903
prompt_sha256          0fb42607374298ae2639ae7182269ac0c3ce1c04be135e71b6757b50ac94b8ff
```

Both sources used `git archive --format=tar --prefix=source/ <commit>`
piped to `zstd -1 -T2`. Both trees were checked file by file against Git,
including executable bits.

Shared `cache.tar.zst` SHA256
`735546004c6eb707722c8549724503647154c68bcac84fa63494a39e4a5d6793`.
An existing installation supplied the pinned Lean executable, runtime
libraries, uv and eight prebuilt external package libraries. Dependency
checkouts matched the manifest revisions. Both commits have identical
`lean/lake-manifest.json` and `lean/lean-toolchain`. Hashes identify the
tested bytes without guaranteeing build provenance. Archives are not distributed.

Both readers unpacked from `/work` and used system Python 3.12.3, uv 0.13.4,
Lean 4.30.0-rc1 (`714601baf118066cbf3f282361339c6d06665b2a`) and zsh 5.9.

```zsh
export PATH=/tmp/cache/bin:$PATH
libs=(/tmp/cache/packages/*/.lake/build/lib/lean)
export LEAN_PATH="${(j.:.)libs}"
```

Discovery also set `PYTHONDONTWRITEBYTECODE=1`, `UV_PYTHON=/usr/bin/python3`
and `UV_PYTHON_DOWNLOADS=never`. All six commands ran from `/work/source`.
Each driver fed assembled project source to
`lean -j1 -DwarningAsError=true --stdin` in `/work/source/lean`.

To replay, supply the pinned tools and compatible prebuilt dependencies.
Join absolute library directories with colons in `LEAN_PATH` or use
`lean/.lake/packages/*/.lake/build/lib/lean`. Neither reader tested that
default layout or a fresh installation.

## Discovery on the first snapshot

Given the topic without command or target pointers, the reader followed
the root README to the [solver](../README.md), [file checks](../pipeline/README.md),
[combined replay](../burgers/README.md) and [synthesis](../rigidity/inverse/README.md).
A directory search located the separate [inverse target](../inverse-target/README.md).

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py papers/sclit-2027/local.json
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/burgers/replay.py
python3 research/numspec-semantics/inverse-target/replay.py
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rigidity/inverse/replay.py
```

| In order | Exit | Observed output |
|---|---|---|
| File | 0 | `certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted` |
| Regression | 0 | Same certificate, then `Paper, proposal deletion, independent targets and controls passed.` |
| Combined | 0 | 68 Lean sources, 554 distinct axiom reports. Local and file gave radius 1/3, corner −1/2. Endpoint gave 1/2, corner 0. Zero radius and malformed gave no decision. |
| Inverse target | 0 | `Verified both inputs and 59 axiom reports.` Included `IndependentInverse.inverseCFL`. |
| Synthesis | 0 | 140 distinct axiom reports including `Examples.local_third` and `Examples.synthesized_half`. |

The combined driver’s endpoint concerns a different flux from the inverse
optimizer. Read-only cache warming overlapped the file and inverse-target
runs. A connection reset left the file run intact.

**Optional demonstration.** The synthesis driver printed only axiom reports.
Separately, the reader appended the synthesis README's `#eval` in memory
from the source root and piped it to Lean in `lean/`. It printed
`some (1 / 2, true)` for the radius and `Center.certify` (exit 0).

## Directed Workshop replay on the second snapshot

The prompt named the [Workshop README](../../../papers/workshop-numspec-inverse/README.md)
and the [fourth-value theorem](../fourth-value/README.md). This reader ran
only the focused driver.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/fourth-value/replay.py
```

Exit 0. The **68 distinct axiom reports** included 21 names in
`NumSpec.Rigidity.Fourth`, ending with `rusanov_interval_iff` and
`rusanov_simultaneous`. All 68 listed `propext`, `Classical.choice` and
`Quot.sound`.

## Scope of the proofs

For every step ratio λ > 0 the same real flux F must make
`H(l,x,r) = x − λ(F(x,r) − F(l,x))` componentwise nondecreasing on
`[−c/λ,c/λ]³`. Consistency means `F(x,x) = x²/2`.
For the paper file the [forward regression](../pipeline/Regression.lean)
verifies monotonicity at 1/3 and a strict drop for every larger c at each λ > 0.

At one scale t > 0 write the observations at `(t,0), (0,−t), (−t,t)` as
`(A,B,−zt²/2) = ((1+a)t²/2,(1+b)t²/2,−zt²/2)`.
The [inverse target](../inverse-target/Target.lean) gives feasibility for
c > 0 exactly when a,b,z ≥ 0, a,b ≤ d and a+b+z ≤ 2d, with d = 1/c − 1.
For nonnegative parameters the maximum is `1/(1+max(a,b,(a+b+z)/2))`.
One piecewise quadratic optimizer works at every positive scale. Competitors
need no such restriction. [Inverse.lean](../rigidity/inverse/Inverse.lean)
checks the numerical example separately.

For Rusanov data `(a,b,z) = (1/2,1/2,1)` the sum binds at c = 1/2.
[Interval.lean](../fourth-value/Interval.lean) gives exactly
`3t²/4 ≤ F(t,−t) ≤ 3t²/2` among optimizers. For each k in `[3/4,3/2]`
one optimizer realizes `kt²` at every positive scale. With slack the
construction covers `[max(A,B),A+B]`. At t = 1 and `(a,b,z) = (2,0,1)`
it reaches 2 while the upper bound is 5/2. These results leave
attainability above 2 undecided on this snapshot.

## Independent arithmetic and limits

Both readers used exact Python fractions without the project evaluator.
At unit scale local Rusanov and the synthesized flux both gave
`(3/4,3/4,−1/2)`. With λ = 1 and both
neighbors −2/5 they checked the effect of raising the center from 2/5 to 1/2.

| Flux | F(1,−1/2) | Update before → after |
|---|---|---|
| Local Rusanov | 17/16 | 2/25 → 1/20 |
| Synthesized | 15/16 | 2/25 → 9/100 |

Discovery also checked 192 vertex occurrences per flux across polynomial
branches, recovering minimum center slopes `1−3c` and `1−2c`. Workshop
checked `kt²` for k = 3/4, 1, 3/2 at t = 1, 2/3, 2.

The directed reader checked a fixed-ratio example outside Lean. Set
`E(p,q) = (max(p,0)² + max(−q,0)²)/2` and overwrite only the three unit
observations with the values above. At c = 3/4 and λ = 1 the changes
lie outside the box, preserving monotonicity. At λ = c = 3/4 the ordered
pair `(0,1,−1/2) ≤ (0,1,0)` gives a drop from 17/32 to 7/16.

Samples alone cannot identify an unrestricted flux or certify its radius.
The checks concern real arithmetic and a restricted file format. They
do not test floating-point behavior, accuracy or convergence. Neither
reader ran the production CLI, paper builds or repository suites.
The replays trust the kernel, allowed axioms, cached tools and libraries,
source selection, assembly and output checks. Prose fidelity remains a
human judgment.

Both audits allowed the private `/tmp` mount and found no outside paths.
Of 65 discovery commands, one network pattern matched “requests” in a
report-writing heredoc about Mathlib. Manual review found no network
operation there. The 18 Workshop calls had no network flags. Web search
was disabled. Shared network access was possible and command review
cannot establish isolation.
