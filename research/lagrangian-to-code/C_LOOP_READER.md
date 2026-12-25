# C with loops, read back as the program of the chain (link 7a for n particles)

`chainProg n D J` (`lean/ChainProgram.lean`) is one step of a chain of `n` particles with `J` rounds of the iteration, as a
list of assignments. `physverify/chain_c.py` prints that step as C with loops, one file for each pair `(n, J)`. Here Lean
reads the whole text of such a file and finds `chainProg n D J`.

- **7a, the text reads back as the program: PROVED, given our reader**, for the files listed below.
- **7b, the compiler and the hardware do what the reader says: TESTED.** No theorem here covers it.

The reader is `lean/CLoopReader.lean`, 220 lines with its comments (147 without them and without blank lines). It uses the
characters, numbers, literals, operators and the fixed first part of `lean/CReader.lean`, so those are trusted too. Both are
our definition of what a small subset of C means. We did not derive it from the C standard.

`physverify/pipeline_chain.py` uses this reader: it writes `step.c`, and Lean reads those bytes in the file that also has the
theorem of link 6 ([CHAIN_LINKS.md](CHAIN_LINKS.md)). The files and the record below are those of `check_c_loop_reader.py`.

## What is proved

The reader has two parts. `parse` turns the text into a small tree in which the loops are kept. `unroll` says what a tree
means, as a list of assignments. `readLoops nz m source` is one after the other, and both are trusted.

```lean
theorem unroll_chainTree {n : ℕ} (hn : 1 ≤ n) (D : Expr) (J : ℕ) :
    unroll (chainTree n D J) = chainProg n D J

theorem reads_back : readLoops 64 1 source = some (chainProg 32 sexticD 20)      -- one for each file

theorem readLoops_defined {nz m : ℕ} {source : String} {P : Prog} (h : readLoops nz m source = some P) :
    Defined (· < nz + m) P
```

The first holds for every `n ≥ 1`, every `D` and every `J`. The last (`lean/CLoopReaderDefined.lean`) holds for every text: if
the reader returns a program, no assignment of it reads a variable that has no value yet. `Defined` says that on the list of
assignments. NOT proved: that each index is inside the array it names. The tree has variable numbers and no arrays, so it
cannot say that; it is a comparison in the reader, and one has to read it there.

For one file the kernel runs `parse` on the characters (`decide +kernel`) and compares the result with `chainTree n D J`. It
never unrolls a loop, so the cost does not grow with the number of statements: `chainProg 1024 sexticD 20` has 86 057 of them, and its text is 1432 characters long.

`D` is `sexticD` or `quarticD` in the files we checked. In a file, `n` and `J` are numbers in the text.

## What the reader accepts

One comment, the fixed first part, one line that declares the local arrays, statements, a closing brace, a newline.
Everything else gives `none`, and nothing is skipped.

- **Loops over particles.** `for (int i = A; i < B; i++)` and exactly one assignment on the same line, with numbers
  `A ≤ B < 2^31`. No `<=`, no other step, no other type or name of the counter, no braces. An empty loop is allowed: with
  `n = 1` there is no inner spring.
- **The loop over rounds.** `for (int j = 0; j < J; j++) {` with `1 ≤ J < 2^31`, not nested, at least one statement in it. `j`
  cannot be used in it.
- **Indices.** A number, and in a loop also `i`, `i + k`, `i - k` with `k ≥ 1`. `i + 0` and `i+1` without spaces are refused,
  so that each index has one spelling.
- **Bounds.** Each index is checked for the whole range of the loop: `0 ≤ A - k`, and `B + k` at most the size of the array.
- **No read of a cell without a value.** In C such a value is indeterminate, while a Lean program would find some number
  there. The reader keeps one number per array: how many cells, from the first on, have a value. A statement may only read
  below it, and may only write without leaving a gap above it. A loop may only read what had a value before the loop.
  At the end every array must be full.
- **One pass over the rounds is enough.** That number never gets smaller. So a statement accepted in the first round is
  accepted in each later one. And as `J ≥ 1`, the values after one round hold after the loop. `readLoops_defined`
  covers this.
- **Writes.** In a loop, the cell that is written must move with `i`. `par` cannot be written.
- **Variables.** `z[k]` is variable `k`, `par[k]` is `nz + k`, then come the local arrays in the order of their declaration.
  Names begin with `t_`.
- **Expressions.** Those of `CReader.lean` without `kp_ipow`, which the chain does not use: each operation in its own
  parentheses, and constants only as `(p.0 / d.0)`.

In the tree, a loop is stored with its counter moved to start at 0, and each variable carries one more bit: whether it moves
with the loop.

## What must fail

93 changed texts, each made from the file for `n = 32`, `J = 20`, sextic. Each has its own Lean theorem that succeeds
(`none`, or a program that is not `chainProg 32 sexticD 20`), so a timeout or a syntax error cannot pass for a rejection. The
full list is in `lean/check_c_loop_reader.json`.

| Refused by the reader (73) | Read as another program (20) |
|---|---|
| a bound one too large: the start of `t_m`, `t_y`, `t_s`, `t_d`, `t_m` in a round, both final loops | a bound one too large: `t_r` |
| a bound one too small: `t_r`, the start of `t_m`, `t_y`, `t_s`, `t_d` | a bound one too small: `t_m` in a round, both final loops |
| `t_r` or `t_s` started at 0, `t_s` at 2, `t_y` at 1, the rounds at 1 | the final loop of `z[i]` started at 1 |
| `J = 0`, `J = 2^31` | one round more, one round fewer |
| `<=` (also with the same cells), `i += 1`, `i += 2`, a counter `float`, `unsigned` or `k`, a start above the bound | |
| two statements in one loop, a loop in a loop, rounds in rounds, rounds without a statement, `break`, `#pragma` | |
| `t_d[i + 2]`, `t_d[i+1]`, `t_d[i + 0]`, `t_d[i - 1]`, `t_d[2 * i]`, `j` in an index, `i` outside a loop, `i` as a value | `t_d[i + 1]` to `t_d[i]` |
| a loop that writes one cell 32 times, `z[64]`, `par[1]`, a write to `par[0]` | |
| each array one cell shorter, and one cell longer | |
| an array declared twice, not declared, not used, `float`, `static` | two arrays exchanged in the declaration |
| `t_d` before `t_s`, `t_m` before `t_y` in a round | the two final loops exchanged |
| the start of `t_m`, `t_s[0]` or `t_s[32]` missing | the final loop of `z[i]` missing, twice, or inside the rounds |
| text after the last brace, no last brace | a minus missing at the end of a stretch, a sign, a constant, 1/2 as a quotient of 1 and 2, `t_r` and `t_s` exchanged in `D` |

Six of the 20 on the right gave the same bits as the original when we compiled and ran them (one start, 20 steps; a test made
once by hand, not part of the script):

- the `t_r` loop with bound 33: it reads `z[32]`, which exists, and the next statement overwrites the cell;
- two arrays exchanged in the declaration (two texts): only the variable numbers change;
- the two final loops exchanged: neither reads what the other writes;
- 1/2 written as `((1.0 / 1.0) / (2.0 / 1.0))`: the same double, but a quotient of two literals where the program has one;
- `t_r` and `t_s` exchanged in `D`, which is symmetric in them; that rounding kept the bits is only what this test saw.

They are not the same program, which is what the theorem is about. The other 14 gave other numbers.

## What is tested

Texts from the same printer, compiled with `cc (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0` and
`-O2 -std=c99 -ffp-contract=off`, give the bits of the assignment list of `chainProg` run in Python doubles, for every value
after every step. Lean reads each of these files too, except `chainProg 3 quarticD 20`, which is only tested.

| Program | Starts | Steps each | Doubles compared |
|---|---|---|---|
| `chainProg 1 sexticD 20` | 4 | 1000 | 8000 |
| `chainProg 2 sexticD 20` | 4 | 1000 | 16000 |
| `chainProg 3 sexticD 20` | 4 | 1000 | 24000 |
| `chainProg 3 quarticD 20` | 4 | 1000 | 24000 |
| `chainProg 32 sexticD 20` | 2 | 1000 | 128000 |
| `chainProg 32 sexticD 35` | 2 | 1000 | 128000 |
| `chainProg 32 quarticD 20` | 2 | 1000 | 128000 |
| `chainProg 1024 sexticD 20` | 1 | 10 | 20480 |

`check_c_loop_reader.py` writes that list from the definition of `chainProg`, not from the C, and Lean's own print of
`chainProg` is the same list for `n = 1, 2, 3` (`J = 2`, both slopes) and for `n = 32`, `J = 20`, sextic. A build with
`-fsanitize=address,undefined` ran without an error and gave the same bits
(`chainProg 1 sexticD 20` 50 steps, `chainProg 32 sexticD 20` 50 steps, `chainProg 1024 sexticD 20` 5 steps).

## What is trusted

- `parse` and `unroll` in `CLoopReader.lean`, what they use from `CReader.lean`, and `REval` / `RExec` as the meaning of a
  program.
- The compiler and its flags, the hardware and its rounding mode, `<math.h>`, and the caller, as in `C_READER.md`. The caller
  passes two arrays that do not overlap, with `2 n` doubles (`q`, then `p`) and one (`h`).
- The stack: the local arrays take `8 (5 n + 3)` bytes, 41 kB for `n = 1024`. Nothing here checks that this fits.
- Lean's kernel with `propext`, `Classical.choice` and `Quot.sound`, and the script that compares the bytes.

`CLoopReaderProof.lean`, `CLoopReaderDefined.lean` and the printer are not trusted. The printer had a mistake that only Lean
found: it wrote 1/2 as that quotient. The compiled C gave the right bits, and Lean refused the equality with `chainProg`.

## Cost

One run of `check_c_loop_reader.py`, one Lean process at a time, on a shared machine with 4 processors. Each time includes the
start of Lean and its imports.

| Lean run | Time | Peak memory |
|---|---|---|
| `CReader.lean` | 6.3 s | 2.80 GB |
| `CReaderProof.lean` | 8.2 s | 2.81 GB |
| `StepBoundEval.lean` | 17.8 s | 2.87 GB |
| `StepBoundIterate.lean` | 17.5 s | 2.86 GB |
| `ChainProgram.lean` | 12.2 s | 2.88 GB |
| `CLoopReader.lean` | 6.7 s | 2.82 GB |
| `CLoopReaderProof.lean` | 8.0 s | 2.85 GB |
| `CLoopReaderDefined.lean` | 13.1 s | 2.88 GB |
| the file for `n = 1`, `J = 20`, sextic | 10.4 s | 2.90 GB |
| the file for `n = 2`, `J = 20`, sextic | 8.8 s | 2.90 GB |
| the file for `n = 3`, `J = 20`, sextic | 8.9 s | 2.90 GB |
| the file for `n = 32`, `J = 20`, sextic | 9.7 s | 2.88 GB |
| the file for `n = 1024`, `J = 20`, sextic | 9.2 s | 2.89 GB |
| the file for `n = 32`, `J = 35`, sextic | 7.7 s | 2.90 GB |
| the file for `n = 32`, `J = 20`, quartic | 7.9 s | 2.89 GB |
| changed texts 1 to 24 | 70.5 s | 3.33 GB |
| changed texts 25 to 48 | 31.5 s | 3.07 GB |
| changed texts 49 to 72 | 34.1 s | 2.96 GB |
| changed texts 73 to 93 | 72.8 s | 3.35 GB |

The machine was shared, so the times move from run to run. Other jobs were running during this
one. In an earlier run, without the file for `n = 3`, each of the other six took 4.5 to 4.8 s. In another, `n = 1` took 213 s and
`n = 2` took 17 s while other jobs were running, and the other four 4.7 to 4.9 s. We see no dependence on `n` or `J`, and the peak
memory is about the same for all seven.

Run it with `uv run python research/lagrangian-to-code/lean/check_c_loop_reader.py`. The tests without Lean are in
`tests/test_c_loop_reader.py`.
