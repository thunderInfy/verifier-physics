# A test on fluxes we did not choose

`tools/sharp_bound.py` takes a numerical flux F(uL, uR) for Burgers' equation, given as text, to its sharp monotone CFL
radius R, with a Lean proof. This folder holds what surrounds that tool in the test: a generator of random fluxes, a
third reader of flux strings, and a judge that tries to contradict every answer. It is frozen together with the tool.
Set A is written by others. Set B and set I come from `generate.py`.

| file | what it does |
|---|---|
| `third_reader.py` | reads a flux string by Python's own syntax rules (`ast`), evaluates it in exact fractions |
| `generate.py` | writes set B (kinds M, S, F) and set I from a seed |
| `judge.py` | runs the tool on each string, tries to contradict the answer, writes the summary |
| `plants.py` | hands the judge wrong answers and shows which ones it catches |
| `trial/` | a trial with a throwaway seed. **Its numbers are not results.** |
| `run-1/` | the run on set B and set I: input, records, report |
| `set-a/` | the run on set A: the authors' files, input, records, report, the naming check |

## The run

Done once, on 23 December 2026, with the tool and judge of commit `92f44e8b02090fe0551cce28d4ca24882ab9cc3a`, as fixed in
`benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`.

- [Sets B and I](run-1/README.md): NO CONTRADICTION FOUND in 220 strings.
- [Set A](set-a/README.md): NO CONTRADICTION FOUND in 50 strings. The tool answered 17 of the 50.
- Three predictions failed, all on A: P3, P5 and P8. P8 held on B.
- The 17 answers on A are 7 distinct functions, 6 of them known from development. So A shows that the tool reads other people's
  spelling of textbook fluxes, and says little about new functions. B has new functions, but we wrote its generator.

## Commands

    uv run python tools/sharp_bound.py build --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/generate.py --seed SEED --out B.json
    uv run python research/next-paper/unseen-fluxes/judge.py run B.json --set B --out DIR_B --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/judge.py run A.json --set A --out DIR_A --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/judge.py summary B.json --set B --out DIR_B

PACKAGES is a `.lake/packages` directory with a built Mathlib. A second `run` with the same arguments does only what is
missing. It stops if the input or the tool has changed since the first one.

Throwaway seeds: `trial-1` (the trial, and the tests) and `trial-2` (the tests only). The real seed was the hash of the freeze
commit, all 40 characters of `92f44e8b02090fe0551cce28d4ca24882ab9cc3a`. The generator ran once with it, after the freeze.

## The generator

200 strings in set B, 40 at each size. **Size n** means n + 1 blocks for the kinds M and S (a convex combination of 1 to
min(4, n) fluxes, the rest dissipation blocks with positive factors), and n random terms in A for the kind F. Every flux
is homogeneous of degree 2 and consistent.

- **M**, 15 of 40: built from the blocks below, so it is monotone and R > 0 is known beforehand.
- **S**, 9 of 40: the same, but only squares of max and min. No `(uL-uR)*A` on the page.
- **F**, 16 of 40: `(uL^2+uR^2)/4 + (uR-uL)*A` with A a random sum of linear, abs, max and min terms, nested up to
  twice. In half of them all terms are dissipative in tendency ("leaning"). Nothing is known about R.
- **I**, 20 more: a flux of size 1 or 2 with a fault, and a recorded u where F(u, u) != u^2/2.

Why the kinds M and S have R > 0: on each of finitely many cones F is a quadratic form, so its slopes are at most
C max(|uL|, |uR|). H(a, u, b) = u - lam (F(u, b) - F(a, u)) is nondecreasing in a and nonincreasing in the second place of
F by the arguments below. Its slope in u is at least 1 - 2 C lam m, where m is the largest of |a|, |u|, |b|. The CFL
condition says lam m <= c, so the slope is nonnegative as soon as c <= 1/(2C).

The spelling is random: exact decimals, `/2` or `0.5*`, `/(2*2)`, order of terms, factors and arguments, brackets,
spaces, `x*x` or `x^2`. **Two forms are left out on purpose**, because the tool is known not to take them and set B does
not test reading: a sign right after an operator (`a*-b`), and `x*x` inside a max or min of two squares. The tool does take
`**` and a max or min of three arguments. The generator does not write them: it writes `^`, and nests max in max. So set
B says nothing about them.

Checks before a file is written, each from the final text with the third reader: the random spelling has the values of a
plain one at 29 states; F(u, u) = u^2/2 at u = 1, -1, 2, -2 (or fails there, set I); kinds M and S are nondecreasing in uL
and nonincreasing in uR on the quarters in [-4, 4]. A string that fails stops the generator. It is never dropped.

### The argument for each block

All blocks are continuous and are polynomials on finitely many cones. So it is enough to show dF/duL >= 0 and
dF/duR <= 0 inside each cone. Write L = uL, R = uR. The **mirror** (L, R) -> (-R, -L) turns "nondecreasing in uL" into
"nonincreasing in uR": if F(L, R) = F(-R, -L), then dF/duR at (L, R) is minus dF/duL at (-R, -L). A block equal to its own
mirror image therefore needs only the first claim. sgn(x) is the sign of x.

Fluxes. Each equals u^2/2 on the diagonal.

- **rusanov** `(L^2+R^2)/4 + (L-R) max(|L|,|R|)/2`. Its own mirror. If |L| < |R|: dF/dL = (L + |R|)/2 >= 0. If |L| > |R|:
  dF/dL = L/2 + |L|/2 + sgn(L)(L-R)/2 = (L + |L|)/2 + (|L| - sgn(L) R)/2, and both terms are >= 0.
- **rusanov-sum** `(L^2+R^2)/4 + (L-R)(|L|+|R|)/2`. Its own mirror.
  dF/dL = (L + |L|)/2 + (|L| + |R| - sgn(L) R)/2, and both terms are >= 0.
- **split** `max(L,0)^2/2 + min(R,0)^2/2`. The first term is nondecreasing in L and free of R. The second is
  nonincreasing in R and free of L.
- **split-abs** `L(L+|L|)/4 + R(R-|R|)/4`. L(L+|L|) is 2L^2 for L > 0 and 0 otherwise; R(R-|R|) is 2R^2 for R < 0 and 0
  otherwise. So it is the function split.
- **godunov-square** `max(max(L,0), -min(R,0))^2/2`. The inner max is >= 0, nondecreasing in L and nonincreasing in R.
  Squaring keeps the order of numbers >= 0.
- **godunov-max** `max(max(L,0)^2, min(R,0)^2)/2`. The maximum of a function nondecreasing in L and one nonincreasing in
  R, each free of the other variable.

The min form of Godunov's flux is not used: it is inconsistent (RESULTS.md in `spec-to-bound/`). It is one of the faults
of set I.

Dissipation blocks. Each is 0 on the diagonal.

- **own-abs** `L|L| - R|R|`. u|u| is increasing.
- **jump-abs-jump** `(L-R)|L-R|`. It is w|w| with w = L - R, increasing in w.
- **jump-abs-sum** `(L-R)(|L|+|R|)`. Its own mirror. d/dL = |L| + |R| + sgn(L)(L-R) = 2|L| + |R| - sgn(L) R >= 0.
- **jump-max-abs** `(L-R) max(|L|,|R|)`. Its own mirror. If |L| < |R|: d/dL = |R| >= 0. If |L| > |R|:
  d/dL = |L| + sgn(L)(L-R) = 2|L| - sgn(L) R >= |L| >= 0.
- **jump-max-pos** `(L-R) A` with A = max(L, R, 0). Where L is the largest and positive, d/dL = L + (L-R) >= 0 and
  d/dR = -A <= 0. Where R is the largest and positive, d/dL = A >= 0 and d/dR = -R + (L-R) <= -R <= 0. Where both are
  negative, A = 0 and the block is 0.
- **jump-max-neg** `(L-R) max(-L, -R, 0)`. The mirror image of jump-max-pos: (L-R) is its own mirror, and
  max(L, R, 0) becomes max(-R, -L, 0). So both claims follow from the two claims there.
- **jump-pos-jump** `(L-R) max(L-R, 0)`. It is max(w, 0)^2 with w = L - R, nondecreasing in w.
- **sq-jump** `max(L-R, 0)^2`. The same function, spelled as a square.
- **sq-pos** `max(L,0)^2 - max(R,0)^2`. max(u,0)^2 is nondecreasing.
- **sq-neg** `min(R,0)^2 - min(L,0)^2`. min(u,0)^2 is nonincreasing.

Sums with factors >= 0 keep both properties. A convex combination of the fluxes stays consistent.

A >= 0 alone is not enough. split + `(L-R) max(L,0)` at R = 1/2 is 0 at L = 0 and -1/32 at L = 1/4. The tests show that the
grid check rejects this one, and the same with |L|, |R| and |L+R|.

## The judge

For each string:

1. The command `python -m physverify SPEC.json --json` in its own process, stopped after 300 s. We record the answer, the
   reason, the time and the peak memory. After a stop the peak may miss the Lean process.
2. If Lean read the string: the values of Lean's reading, of `physverify/expr.py` and of the third reader at 55 rational
   states. A difference is a contradiction. "Third reader refuses" is counted apart, with its reason.
3. Certified R > 0: exact Python is asked at R, at 101/100 R and, if it does not refute that, at 11/10 R. R = 0: it is asked at
   1/100. If Python refutes R, or certifies a number above it, that is a contradiction. Python has 300 s per question.
4. Consistency, by the rule below.
5. R = 0 on the kinds M and S, "inconsistent" on the kinds M, S and F, and a certified bound on set I are contradictions by
   construction. R = 0 is allowed on kind F.

One contradiction makes the headline FAIL.

**When the command or Python breaks.** A Python question that ends with an error is a "crash", not "undecided". The record
keeps the last 300 characters of its error text, and the summary prints them with the string. An output of the command that
we do not recognise is a "crash" or "no usable answer". The counts of all these are lines 2 and 3 of the summary, and
start with `!!` if they are not 0. A crash is not a contradiction, so the headline does not show it.

**The decreasing pair.** Where Python neither certifies nor refutes, the judge looks for a decreasing pair of states itself,
in exact fractions with the third reader's values (`decreasing_pair`). A pair above R shows that the bound cannot be larger
there. A pair at R is a contradiction. If it finds nothing, that says nothing.

**The two halves of R > 0.** "R is the sharp bound" says two things. Besides Lean, each has its own column:

- (a) the scheme is monotone at R. Shown by "exact Python" or by "nobody". A search for pairs can never show this.
- (b) there is a decreasing pair just above R. Shown by "exact Python", by "pair search", by both or by "nobody", with the
  smallest factor (101/100 or 11/10) at which it was shown. The summary puts Python first. If Python needs 11/10 and the
  search has a pair at 101/100, both are printed.

"Both halves by exact Python: N of M" counts only strings with R > 0. For R = 0 there is no half (a), and those strings
have their own line.

**Consistency.** "Inconsistent" must be confirmed by a rational u with F(u, u) != u^2/2 in exact arithmetic. The judge tries
nine u, then 202 more of both signs, from 1e-8 to 5.7e8 in size. The record has the u that was found, and the summary prints
it if only the wider list has it. If all 211 satisfy F(u, u) = u^2/2 the judge says "no failing u found among 211" and the
headline is FAIL. A person then has to look, and only a printed u clears the case. A certified bound must have no failing u on
the same list.

Exact Python and the tool share `physverify/expr.py`. The third reader and the pair search share no code with it.

### How a string without an answer is grouped

Each such string is in exactly one group, the first that applies. Rules 1 to 4 look at the string only. It is cut into
numbers (`1e-3` is one), words, `**` and single characters. Spaces do not count. A word right before `(` is a function, any other word is
a name. `if`, `else`, `and`, `or` and `not` are always names.

1. **Uses a name other than uL, uR.** Some name is not `uL` or `uR`.
2. **Uses a function other than abs, max, min.** `sqrt` is one, so `x/sqrt(4)` is here and not in group 4.
3. **Divides by an expression with uL or uR.** What follows a `/` is one number, name, bracket or call, with its power. It
   contains `uL` or `uR`.
4. **Constant our Lean reader does not take.** One of these, from "Refused by design" in `spec-to-bound/RESULTS.md`:
   - a number with an exponent (`1e-3`);
   - a sign right after an operator or another sign and before a number (`2*-3`), or a leading `+` before a number;
   - a power that is not one plain numeral (`x^2.0`, `x^(2)`, `x^2^3`, `x^-1`);
   - a divisor with a sign in front (`x/-2`), with abs, max or min, with a power above 32 (`x/2^33`), or equal to 0;
   - a number to a power above 4 outside a divisor (`2^5*uL`).
5. **Solver does not support this form.** The only rule that looks at the answer: the tool said so.
6. **Other.** The summary prints each of these with its reason. `uL^6` and `uL*-uR` land here, since they are not about a
   constant.

A rule says what the string contains, not why the tool refused it. A string of group 1 may have a second problem.

Coverage is printed three times: over all strings, over those with no name but `uL` and `uR`, and over those that also have
no function but abs, max and min.

## The trial (its numbers are not results)

Seed `trial-1`, 8 strings per size and set I: 60 strings, in `trial/`. We saw these strings while we wrote the judge. They
show that the machinery works and what it costs. They are no evidence about the tool.

    uv run python research/next-paper/unseen-fluxes/generate.py --seed trial-1 --per-size 8 --out trial/input.json

The numbers below are from a run on the final tool, in a fresh output folder. An earlier run, on the tool before it took
`**` and a max of three arguments, gave the same outcome, R, readings and answers of exact Python for all 60 strings. Only
the times changed.

- 60 of 60 judged, no contradiction, no crash, no timeout. Certified R > 0: 25 (all 15 of kind M, all 10 of kind S). R = 0:
  3 of kind F, three different functions. Inconsistent: all 20 of set I. Unsupported: 12, all of kind F, all in the group
  "solver does not support this form".
- R > 0 runs from 10/1297 to 4/7, and all 25 values differ. The list is in `trial/summary.txt`.
- The three readings agree at all 55 states for all 60 strings.

| size | strings | seconds, median | seconds, largest | peak MB, largest | judge's seconds, largest |
|---|---|---|---|---|---|
| 1 | 8 | 4.4 | 35.1 | 2394 | 12 |
| 2 | 8 | 4.5 | 5.7 | 2428 | 7 |
| 4 | 8 | 5.3 | 5.6 | 2487 | 16 |
| 8 | 8 | 6.3 | 6.9 | 2573 | 24 |
| 16 | 8 | 8.9 | 9.9 | 2740 | 13 |
| set I | 20 | 4.3 | 5.0 | 2447 | 0 |

The 35.1 s is the very first command of the run. The other seven strings of size 1 took 3.7 to 4.9 s. We did not look into
why; files not yet in memory are a likely reason. The machine has 4 shared CPUs. In the earlier run it was busier, and the
median over all strings was 10.4 s instead of 4.6 s. So take these times as a rough guide.

**Length of the full run.** The 40 strings of set B took 246 s in the command and 164 s in the judge, set I 89 s and 0 s.
Five times set B plus set I is about 22 minutes of commands, one at a time, and 7 minutes of judging with two workers: half
an hour, or twice that on a busy machine. Set A adds 5 to 20 s per string.

**The two halves, for the 25 strings with R > 0.** Both halves by exact Python: 19 of 25.

| | exact Python | only the pair search | nobody |
|---|---|---|---|
| (a) monotone at R | 25 | cannot show it | 0 |
| (b) a decreasing pair just above R | 19: 16 at 101/100, 3 at 11/10 | 6, at 101/100 | 0 |

In the 6, Python certifies R but finds no pair at 101/100 R or 11/10 R. By kind and size: M at 1, 4, 8 and 16, S at 2 and
8, one each. In the 3 where Python needs 11/10 (S, one of size 8 and two of size 16), the pair search has a pair at 101/100.
For the 3 strings with R = 0 exact Python shows a decreasing pair at 1/100.

**What the solver does not support.** All 12 unsupported strings have a max, min or abs that changes branch on a line other
than uL = 0, uR = 0, uL = uR or uL = -uR, for example `abs(uL + 2*uR)`. None of the 3 answered strings of kind F has one.
The smallest case we found is `(uL^2 + uR^2)/4 - (uR - uL)*abs(uL + 2*uR)`. With `abs(uL + uR)/2` in its place the
answer is R = 0. This is a pattern in few strings, not a proven rule. It is a missing answer, not a wrong one. Expect most
of kind F to stay without an answer in the real run.

### Planted wrong answers

`plants.py` changes the tool's answer, or its reading, for strings that were really judged. Six strings were written by hand
for it, in `trial/plants-input.json`: P1 to P3 have the decimal 0.05, P4 to P6 have `**`, and P6 also a max of three arguments.

    uv run python research/next-paper/unseen-fluxes/judge.py run trial/plants-input.json --set B --out trial/plants --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/plants.py trial trial/plants --out trial/plants.json

The three small changes of R are tried on all 31 certified strings with R > 0 (12 of kind S, 19 of kind M):

| plant | caught | by exact Python | only by the pair search | by nobody |
|---|---|---|---|---|
| R times 1.05 | 31 of 31 | 24 | 7 | 0 |
| R times 1.01 | 31 of 31 | 22 | 9 | 0 |
| R times 0.99 | 31 of 31 | 31 | 0 | 0 |

A bound that is too large needs a decreasing pair at the claimed R, and Python does not always find one. A bound that is too
small is caught when Python certifies a number above it. The pair search cannot do that.

| other plant | caught | what caught it |
|---|---|---|
| R doubled | 5 of 5 | Python refutes R |
| R halved | 5 of 5 | Python certifies numbers above R |
| uL and uR swapped in the reading | 5 of 5 | the readings differ |
| a decimal misread (0.05 as 0.5) | 5 of 5 | the readings differ |
| `x**2` read as `x*2` | 3 of 3 | the readings differ |
| "inconsistent" on a consistent flux, one of them of kind F | 5 of 5 | no failing u among 211, and the kind |
| certified bound on an inconsistent flux | 5 of 5 | F(u, u) differs from u^2/2, and the string is in set I |
| R = 0 on kind M or S | 5 of 5 | kind, and Python certifies 1/100 |

Each plant includes at least one string of kind S, except the one that needs an inconsistent flux. Changes of R below 1% were
not tried.

## What is proven, tested and not covered

- Proven in Lean, by the tool: each certified R, for the function Lean read. Nothing in this folder adds a proof.
- Argued by hand above: the monotonicity of each block. A grid check supports it. It is not a Lean proof.
- Tested: that the three readings agree, at finitely many states. That R is sharp, by exact Python or by a pair 1% or 10%
  above R. An error in R smaller than the step that was confirmed is not seen by the judge.
- Not covered: whether the tool answers fluxes that people write. Set B says nothing about it, since we wrote the
  generator. Only set A does.
- "Tested equal" functions have the same values at the 55 states. They may still differ elsewhere.
