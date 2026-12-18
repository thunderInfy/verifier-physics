# From the paper flux spelling to real arithmetic

[check.py](check.py) reads [local.json](../../../papers/sclit-2027/local.json).
Lean parses the entire decoded `scheme.numerical_flux` field and proves that
the resulting `NumSpec.Flux` is definitionally equal to `Paper.localFlux`.
The concrete expression evaluates at every real pair to the independent
[formula](../../next-paper/independent-target/full/target.lean).

## Replay

From the repository root in Bash, point `packages` at the absolute path of
a populated Mathlib cache for the pinned toolchain. No build is needed.

```bash
packages="${packages:-$PWD/lean/.lake/packages}"
printf -v paths '%s:' "$packages"/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
uv run --offline --no-project --no-cache python -B research/numspec-semantics/text/check.py
uv run --offline --no-project --no-cache python -B -O research/numspec-semantics/text/test_text.py -v
```

Each replay uses `lean -j1 -DwarningAsError=true --stdin` from `lean/`.
The input concatenates [Checker.lean](../Checker.lean), a noncomputable
section, the unchanged independent target, [Bridge.lean](../Bridge.lean),
[Grammar.lean](Grammar.lean), [Parser.lean](Parser.lean),
[Controls.lean](Controls.lean) and [Local.lean.in](Local.lean.in) with
the numeric list filled in. The driver checks the exit status and the new
`#print axioms` reports. Only `propext`, `Classical.choice` and `Quot.sound`
occur. Both `parse_spell` and `Local.accepted` use only `propext`.
On one replay with Lean 4.30.0-rc1 and a populated cache, the paper
check including the controls took 20.6 seconds and 2.03 GiB peak RSS.

## Concrete language

The start symbol is E. Quoted strings are literal ASCII characters. There
is no whitespace, implicit multiplication, unary sign or numeric atom.

```text
E ::= T | E "+" T | E "-" T
T ::= P | T "*" P | T "/" D
P ::= A | A "^2"
A ::= "uL" | "uR" | "(" E ")" | "abs(" E ")" | "max(" E "," E ")"
D ::= "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
```

Here is why the grammar is unambiguous. Matching parentheses
fix the nested regions. The last depth-zero `+` or `-` must split E
because T has neither at depth zero. Without such a split the expression
is a T, whose last depth-zero `*` or `/` similarly fixes its split. A
slash requires one positive digit on its right. In the absence of a
depth-zero product or division, the term is a P. The sole
optional depth-zero suffix `^2` distinguishes the two P productions. Atom
prefixes distinguish all five cases, and the two max arguments have a
unique comma at the argument depth. Recurse on the shorter parts. Thus
chains associate left even when the two operators at one level alternate.
Parse uniqueness and completeness have no formal proof here.

## Using the result

All new Lean names below are relative to `NumSpec.Text`. For arbitrary
inputs append just Grammar and Parser to Checker. Given
`h : translate raw = some f`, use

```lean
obtain ⟨t, hparse, hspell, hcompile, heval⟩ := NumSpec.Text.sound h
```

* `t : Tree .expr` is a derivation by construction. Its index enforces
  precedence and its `Digit` subtype enforces the divisor range.
  `parse raw = some t` and `t.spell = raw`. The parser bounds nesting and
  operator chains by character counts, rejects leftovers and checks the
  reconstructed spelling. Even a bug in advancing through the input must
  pass that final equality.
* `t.compile = f` and `∀ p q : ℝ, NumSpec.eval p q f = Tree.meaning p q t`.
  `Tree.correct` proves this evaluation equality by induction, including
  the step from real division to multiplication by a cast rational
  reciprocal. A certificate theorem can take this same `f`. Unfolding
  `NumSpec.H` and rewriting both evaluations with `heval` then gives
  the update in concrete arithmetic.
* For the paper, `Local.exact_codes` pins the original spelling before
  conversion to characters. `Local.spelling` checks the full derivation.
  `Local.translated : translate Local.raw = some Local.flux` supplies
  the computed output. Only after computing it do we compare it with
  `Paper.localFlux` in `Local.tree_eq` by reflexivity. `Local.independent`
  combines `Tree.correct`, that tree equality and `Paper.flux_eq` to prove
  `Tree.meaning p q Local.derivation = IndependentTargetFull.F p q`.

## Boundary and controls

Trust the fixed Lean sources and definitions, kernel, pinned libraries
and reported axioms. The link from file bytes to the list of numbers
depends on file selection and I/O, UTF-8 and JSON decoding, shape and
duplicate-key checks, ASCII serialization and process invocation.
The driver checks every other field against the original object. JSON
escapes with the same decoded value are indistinguishable. Only unsigned
decimal byte values separated by fixed commas and spaces enter the list.
No external tokenizer, expression tree or proof is supplied.

This fragment follows the relevant precedence of
[expr.py](../../../physverify/expr.py). It interprets abs and max directly
over the reals. There is no equivalence proof for the Python parser or
its piecewise expansions, no general NumSpec front end and no proof of
the PDE or claim interpretation, certificate validity or sharpness.
Resource limits can prevent replay on larger inputs.

Controls check nested functions, different divisors, slots, operators,
left association, explicit regrouping and refusal of malformed input
including trailing characters. [test_text.py](test_text.py) checks the
actual driver slots, duplicate keys, shape changes, source isolation
and missing reports. It also replays a version wrapped in an extra pair
of parentheses. This preserves the compiled tree and must fail in Lean
at the exact character-code binding.
