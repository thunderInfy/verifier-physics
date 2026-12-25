# From the text of the C file to the program (link 7a)

Links 1 to 6 are theorems about a Lean program, a list of assignments (`Prog`). Link 7 says that the C file does what
that program does. It was only tested, because the printer `physverify/kernel_c.py` was trusted. It now has two parts:

- **7a, the text reads back as the program: PROVED, given our reader.** The reader is `lean/CReader.lean`, 188 lines with
  its comments. For these two files the printer is no longer trusted. The reader is.
- **7b, the compiler and the hardware do what the reader says: TESTED.** No theorem here covers it.

The reader is our definition of what this small subset of C means. We did not derive it from the C standard.

## What is proved

`source` is the whole text of the generated file: 800 characters for the harmonic oscillator (`oscillator.json`), 3999
for the quartic one (`quartic.json`).

```lean
theorem reads_back : readStep 2 2 source = some (midpointProg)          -- CReader.Harmonic
theorem reads_back : readStep 2 3 source = some (quarticProg 18)        -- CReader.Quartic

theorem text_to_bound :                                                 -- the harmonic one: 2 2 and its energy
    (∃ P, readStep 2 3 source = some P) ∧
    ∀ P, readStep 2 3 source = some P → Link6 P (/- the energy, as an expression -/)
```

`Link6 P H` is the statement of link 6, unchanged: the energy bound for every rounded run of `P`, and from every start a
rounded run exists. The second half matters, since a bound on "every run" says nothing if there is none.

The proofs use `propext`, `Classical.choice` and `Quot.sound`, nothing else. Lean's kernel evaluates the reader on the
whole text (`decide +kernel`).

## What the reader accepts

One comment, the fixed prelude, one line of declarations, assignments, a closing brace, a newline. Everything else gives
`none`, and nothing is skipped. The reasons for the less obvious rules:

- **Characters.** Only printable ASCII and newline, no backslash and no `??`, also inside the comment. A backslash at the
  end of a line, or the trigraph `??/`, joins the next line to a comment.
- **Variables.** `z[k]` is variable `k`, `par[i]` is `n + i`, and temporaries follow in the order of their first
  assignment. Indices out of range are refused.
- **Temporaries.** Declared once, in the order of first assignment, all assigned, names of at most 63 characters (what
  C99 promises to tell apart). Reading one before it is assigned is refused: in C its value is indeterminate, while the
  Lean environment gives it a value.
- **Parentheses.** Each operation has its own. `a + b + c` is refused, so the reader has no precedence rules.
- **Literals.** Only `(p.0 / d.0)` or `(-p.0 / d.0)`, whole numbers below `2^53`, lowest terms. Both are doubles, so C
  does one rounded division of two exact numbers. `REval` gives `.lit (p/d)` that meaning, so the rounding proof already
  counts a constant like 1/10 that is no double. A Lean rational is always in lowest terms: `(2.0 / 4.0)` would be read
  as another numerator and denominator, so it is refused. So is every other number (`0.5`, `1`, `1e-3`, `1.0f`).
- **Powers.** `kp_ipow(e, k)` with `0 ≤ k < 2^31`. `sqrt` and negative exponents, which the printer can print, are
  refused, because `REval` has no rule for them.

`kp_ipow` against `RPow` in `Rounded.lean`, for `n ≥ 0`:

| C | `RPow` |
|---|---|
| `double r = 1.0;` | exponent 0 gives 1, with no rounding |
| `int m = n < 0 ? -n : n;` | `m` is `n` |
| `for (int i = 0; i < m; i++) r = r * x;` | exponent `n+1` rounds `r * x`, with `r` the result for `n`; the first product `1 * x` is counted too |
| `return n < 0 ? 1.0 / r : r;` | the result is `r` |

This table is an argument, not a theorem. The prelude is compared character for character, so only this loop passes.

## The bytes

The script writes `step.c`, reads it back from disk, and puts those bytes in the Lean file. Lean writes the bytes of its
own `source` to a file, and they are compared with `step.c`. Before calling `cc`, the script reads the literal out of the
Lean file with a separate decoder and compares it with the `step.c` it is about to compile. One different character in
either file, in the comment or a newline at the end included, stops it with a nonzero exit.

## What must fail

65 changed texts, each made from one of the two real files. Each has its own Lean theorem that succeeds, so a timeout or a
syntax error cannot pass for a rejection. The full list is in `lean/check_c_reader.json`.

| Refused by the reader (48) | Read as another program, so the theorem is false (17) |
|---|---|
| parentheses dropped | `(a * b) * c` or `a + (b * c)` regrouped |
| `0.5`, `1e-3`, `1.0f`, `(1 / 2)`, `(2.0 / 4.0)`, `-0.0`, `2^53`, a leading zero, a denominator 0 | a constant off by one in its last digit, its sign, `*` to `/`, `-` to `+`, an exponent, a negation |
| `float`, a cast, `sin`, `sqrt`, `?:`, `+=`, a loop, a write to `par[0]`, a negative exponent | two assignments swapped, the final writes to `z[0]` and `z[1]` swapped |
| `#pragma`, `#define`, a second function, `r = x * r` or `r = r + x` in `kp_ipow` | `z[0]` and `z[1]` exchanged, `par[0]` and `par[1]` exchanged |
| a temporary read before it is assigned, undeclared, declared twice, never assigned | one iteration fewer, one more, a statement missing |
| `z[2]` for `n = 2`, `par[2]` for `m = 2` | an extra `z[0] = z[0]` |
| text after the last brace, one newline more or fewer, a tab, a carriage return | an extra sum in the last statement |
| a second comment, `??/` or a backslash in the comment, a non-ASCII character | |

Some programs in the right column compute the same numbers, such as the one with `z[0] = z[0]`. They are rejected because
they are not the same program, which is what the theorem is about.

## What is tested

The same bytes, compiled with gcc 13.3.0 and `-O2 -std=c99 -ffp-contract=off`, agree bit for bit with
`kernel.run_float` for 1000 steps from
each of 4 starts, for both files.

## What is trusted

- The reader, and `REval` / `RExec` as the meaning of a program.
- The compiler and its flags: `double` arithmetic is not done in a wider format (`FLT_EVAL_METHOD` 0), nothing is fused
  or reordered, and no `-ffast-math`.
- The hardware and its mode: round to nearest, subnormal numbers kept.
- **The caller.** The reader does not see `main.c`, which includes `step.c`. The caller must pass two arrays that do not
  overlap (`restrict`), with at least `n` and `m` doubles, in this order: `q, p`, and `h, w` or `h, lam, w`.
  Ours does.
- `<math.h>`, which is included but not used by these files: that it does not redefine a name they use.
- Lean's kernel with the three axioms above, and the script that compares the bytes.

The model has no overflow, infinity or NaN. That no operation overflows is a conclusion of link 6, on the ranges
stated there. It does not tell `0.0` from `-0.0` either.

## Cost

| Lean file | time | peak memory |
|---|---|---|
| `QuarticStep.lean`, exists already | 61 s | 3.7 GB |
| `QuarticRounding.lean`, exists already | 316 s | 4.0 GB |
| the reader | 9 s | 2.8 GB |
| helpers of the proofs | 8 s | 2.8 GB |
| harmonic: `reads_back`, link 6, `text_to_bound` | 13 s | 2.9 GB |
| 55 changed texts, harmonic | 60 s | 4.4 GB |
| quartic: `reads_back`, link 6, `text_to_bound` | 34 s | 3.9 GB |
| 10 changed texts, quartic | 58 s | 4.3 GB |

In all 9 minutes, one Lean process at a time, on a shared machine with 4 processors.

The kernel is slow at `String.toList` on a long literal (over 10 s for 800 characters). So a small tactic in
`CReaderProof.lean` writes out the list of characters, the kernel checks that the literal is that list, and the reader
runs on the list. That file is not trusted: the kernel checks what it produces, and the theorem is about the string.

Run it with `uv run python research/lagrangian-to-code/lean/check_c_reader.py`. The tests without Lean are in
`tests/test_c_reader.py`.

## Prior work

This is much less than what exists in Coq, where the meaning of C is a formal semantics for a large part of the language,
and the compiler can be covered as well.

- Sandrine Blazy and Xavier Leroy, "Mechanized Semantics for the Clight Subset of the C Language", Journal of Automated
  Reasoning 43(3), 2009, doi:10.1007/s10817-009-9148-3. A formal semantics in Coq for a large subset of C. Clight is the
  source language of the CompCert compiler.
- Xavier Leroy, "Formal verification of a realistic compiler", Communications of the ACM, July 2009,
  doi:10.1145/1538788.1538814. CompCert, with a Coq proof that compilation preserves the meaning. That is the part which
  is only tested here.
- Jacques-Henri Jourdan, François Pottier and Xavier Leroy, "Validating LR(1) Parsers", ESOP 2012, pages 397–416,
  doi:10.1007/978-3-642-28869-2_20. A parser checked in Coq, applied to C99.
- Andrew W. Appel, "Verified Software Toolchain", ESOP 2011, LNCS 6602, pages 1–17. A program logic for C, proved sound
  for CompCert's semantics.
- Andrew W. Appel and Ariel E. Kellison, "VCFloat2: Floating-Point Error Analysis in Coq", CPP 2024, pages 14–29,
  doi:10.1145/3636501.3636953. Rounding-error bounds for functional models, with C programs connected to the models
  through VST. The paper says that the first VCFloat took expressions from C programs parsed by CompCert's front end.
