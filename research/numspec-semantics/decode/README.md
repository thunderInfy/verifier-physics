# Decode the numerical flux from file bytes

[Decode.lean](Decode.lean) supplies the executable
`NumSpec.Decode.decode : List ℕ → Option (Bool × Text.Tree .expr)`.
The input is the entire file. The flag records whether the proposed 1/2
is present. Both layouts keep the named claim and end in LF.

* `layout_true` identifies `layout true word` with [File.layout](../file/File.lean)
  for every word. `withoutProposal word` is `layout false word`, with the
  three-line claims block replaced by `  "claims": {}`. The two ranges
  are disjoint even for unrestricted words (`disjoint`).
* `extract` drops the fixed header length and takes codes while `File.safe`
  holds. These are printable ASCII excluding quote and backslash. The first
  unsafe code must begin an exact footer. Comparing the full lists of naturals
  also checks the skipped header and rejects non-bytes before parsing.
  After parsing, the decoder compares the original slice with the spelling
  codes of the returned tree.
* `decode_iff` characterizes `decode bytes = some (flag, t)`. Writing
  `w = t.spell.map Char.toNat`, the conditions are `bytes = layout flag w`,
  `w.all File.safe = true` and `Text.parse t.spell = some t`.
  This covers successful parses only. It implies no general grammar
  completeness or uniqueness of derivations.
* `delete_layout` proves the byte operation `deleteProposal` replaces the
  footer while preserving the entire word. Use `decode_delete h` with
  `h : decode bytes = some (true, t)` to get
  `decode (deleteProposal bytes) = some (false, t)`. The operation assumes
  the submitted layout and should be used after checking the flag.

[Submitted.result](Paper.lean.in) gives a single tree for both the
[paper file](../../../papers/sclit-2027/local.json) and its bound-free copy.
It compiles to `Paper.localFlux`. [Text.Tree.correct](../text/Grammar.lean)
identifies its direct real meaning with evaluation of that flux at every
pair of states.

## Replay

From the repository root with the [pinned Lean](../../../lean/lean-toolchain)
and prebuilt dependencies, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/decode/check_decode.py
```

[The driver](check_decode.py) uses an external `LEAN_PATH` if supplied,
otherwise the package build directories under `lean/.lake/packages`.
Use absolute paths since Lean runs from `lean/`. One binary read supplies
only a list of decimal naturals. The driver concatenates the checker,
grammar, parser, the portion of File.lean through `safe`, and these decoder
sources into one module. It runs `lean -j1 -DwarningAsError=true --stdin`
and checks the exact axiom reports. Only `propext`, `Classical.choice` and
`Quot.sound` occur. Both flags and the [rejection cases](Controls.lean)
are checked by `decide +kernel`.

Trust the file selection, binary I/O, source assembly and byte transport,
execution of the pinned toolchain, its kernel and dependencies, and the
chosen layouts and arithmetic semantics. Python does no JSON or expression
parsing. The result covers neither general JSON nor correspondence with
an external parser. It establishes no solver, discovery or CFL result.
