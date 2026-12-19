# Rusanov rescaling and the first failing prefix

[Rescaling.lean](Rescaling.lean) multiplies every state by a positive rational
`t` and divides the step ratio by `t`. The [local flux](../Checker.lean)
scales by `t²`, so each update and the drop `H(u) - H(v)` scale by `t`.
The transformation preserves the sign of the ratio, every CFL product,
componentwise order and the strict drop test. Thus `check_rescale` preserves
the Boolean result for every rational bound and witness, including
nonpositive bounds or step ratios.

At proposal `1/2`, both files pass the physical check. Doubling the states
of the first witness gives the second witness. Its updates are `-1/6` and
`-2/9`, with drop `1/18`.

| File | Witness depth | First-prefix decision | Calls |
| --- | ---: | --- | ---: |
| [half.json](../rational-check/half.json) | 12 | true | 31 |
| [late.json](../rational-roundtrip/late.json) | 24 | false | 14 |

The kernel checks that the 53 late bytes including LF equal
`certificateBytes 24 lateWitness`. The [first-prefix check](../rational-certificate/Certificate.lean)
requires the least failing prefix. The [half-file proof](../rational-roundtrip/Roundtrip.lean)
already gives 12, so uniqueness rules out 24. `rescaling_file_comparison`
proves both physical checks and both file decisions. It proves 31 calls
for the first file and leaves the second count existential. These examples
give no general law for depth or file policy under rescaling.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of the [prebuilt packages](../../../lean/lake-manifest.json) for the
[pinned Lean](../../../lean/lean-toolchain) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-rescaling/replay.py
```

[Replay](replay.py) extends the [round trip](../rational-roundtrip/replay.py)
once and checks 62 kernel examples, 359 ordered axiom reports and 181
evaluations with `lean -j1 -DwarningAsError=true --stdin`. External file I/O
and Python's transfer of literal bytes to Lean lists are trusted.
`#eval` gives 14 calls on the late file, `none` without its LF and a passing
physical check with drop `1/12` for factor 3.
