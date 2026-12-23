# Set A: 50 fluxes written by two model authors

The preregistered run (`benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`), done once, on 2026-12-23. The tool,
judge, generator and third reader are those of the frozen commit 92f44e8b02090fe0551cce28d4ca24882ab9cc3a: `git diff` from it
to the commit we ran on is empty for them.

**What set A shows, and what it does not.** The tool answered 17 of 50 strings. These 17 are 7 distinct functions, the same 7
for both authors. The third reader takes 19 of the 50 strings, and 16 of these 19 are equal, as functions, to a string we used
in development (tested at 55 states). Of the 7 answered functions, 6 were in development; the seventh is Tadmor's
entropy-conservative flux with local Lax-Friedrichs dissipation. So set A shows that the tool reads other people's spelling of
textbook fluxes. It says little about new functions. Set B (`../run-1/`) has new functions, but we wrote its generator.

`A.json` holds the 25 entries of `author-claude.json`, then the 25 of `author-codex.json`, each with the added key `author`.
All 200 strings (name, source, flux, note) are equal to the originals. It was committed before the judge ran.

    uv run python tools/sharp_bound.py build --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/judge.py run S/A.json --set A --out S/A --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/judge.py summary S/A.json --set A --out S/A
    uv run python S/coverage_by_function.py

S is this folder, PACKAGES a `.lake/packages` directory with a built Mathlib. The judge started at 19:04:45 UTC and had ended
by 19:07:33. Restarts: none. A second `summary` gave the same file. Load (`uptime`, 1, 5 and 15 minutes; 4 shared CPUs):
2.22, 2.09, 2.84 at the start, 2.35, 2.16, 2.79 at string 26, 1.67, 1.98, 2.68 at the end.

## Result

Headline, as printed:

    NO CONTRADICTION FOUND
    crashes and unusable answers of the command: 0
    crashes of exact Python: 0 questions, 0 strings
    50 of 50 strings judged

17 strings are certified, 11 with R > 0 and 6 with R = 0. None is "inconsistent", so condition 5 did not arise. 33 have no answer.

| prediction about A | number | |
|---|---|---|
| P1: no FAIL | 0 contradictions in 50 strings | held |
| P2: 25 to 50% answered | 17 of 50, 34% | held |
| P2: largest refusal group is a name other than uL, uR | 31 of 33 | held |
| P3: names only uL, uR, functions only abs, max, min: 50 to 80% answered | 17 of 18, 94% | **failed** (above the range) |
| P4: at least 2 distinct functions with R = 0 | 3, from 6 strings | held |
| P5: at least one string is not the flux its author named | 0 of 50; both blind readers said yes to all 50 | **failed** (none found) |
| P8: R > 0, both halves by exact Python in 60 to 90% | 11 of 11, 100% | **failed** (above the range) |
| P9: no timeout; median under 20 s | 0 of 50; median 3.5 s, largest 10.6 s | held |
| P10: no crash of the tool or of exact Python | 0 in 50 strings | held |

Three predictions failed: P3, P5 and P8.

We counted each number again from the raw records with separate code, except P5, which is not in them. There was no difference
from the summary.

## Is each string the flux its author named? (P5)

Two clean-room readers, one of each model family, got name, source, flux and note of each string. They did not get the author
or the tool's answer. Both said "yes" to all 50. We had predicted at least one mismatch, so P5 failed.

The result is "two readers found no mismatch". It is not "the names are verified":

- The readers used what they know and calculation. No source was opened.
- They are of the same two model families as the authors, so they may share the authors' errors.
- We planted no wrong formula, so we do not know how well they would find one.
- Both said yes to both strings named GFORCE, and these are different functions. Number 19 of `A.json` (counting from 1) takes
  a prescribed Courant number, `cfl`. Number 43 takes the local one, `lam` times the larger of |uL| and |uR|. So "yes" means "a
  flux that goes by this name", not "the one in the cited paper".
- For four strings the yes of reader 1 depends on the version meant (ids of `naming/entries.json`):
  - 5, Roe with a local Lax-Friedrichs fix: versions differ where uL*uR = 0. The author's note says which one is written.
  - 12, MUSTA: papers count the stages differently. The note says one predictor stage.
  - 30, GFORCE with the local Courant number: "an accepted version that fits the note".
  - 42, Roe with the Harten-Hyman fix: other fixes carry this name too. The note says the first variant.

Files: `naming-reader-claude.json` is reader 1, `naming-reader-codex.json` is reader 2. `naming/` holds the brief the readers got,
their input `entries.json`, the key from its ids to the authors' files, and two scripts:

    uv run python S/naming/make_entries.py S/author-claude.json S/author-codex.json S/naming/entries.json S/naming/key.json
    uv run python S/naming/check_readings.py S/naming-reader-claude.json

The first writes `entries.json` and `key.json` again, the same bytes. The second checks the form of a reading and counts its answers.

## Coverage

Answered means certified or inconsistent. The last column is from `coverage_by_function.py`: only strings the third reader
takes count, and strings with equal values at 55 states are one function.

| author | all strings | only uL, uR | also only abs, max, min | distinct functions | not taken by the third reader |
|---|---|---|---|---|---|
| claude | 8 of 25 | 8 of 10 | 8 of 9 | 7 of 9 | 15 of 25 |
| codex | 9 of 25 | 9 of 9 | 9 of 9 | 7 of 7 | 16 of 25 |
| both | 17 of 50 | 17 of 19 | 17 of 18 | 7 of 9 | 31 of 50 |

The 7 answered functions are the same for both authors. Of the 19 strings the third reader takes, 16 repeat, as functions, one
of the 42 strings used in development; 1 repeats one as a string.

## Certified bounds

R > 0: 11 strings, 5 with R = 1/3 and 6 with R = 1. Besides Lean:

| half | exact Python | pair search | nobody |
|---|---|---|---|
| (a) monotone at R | 11 | cannot show it | 0 |
| (b) a decreasing pair just above R | 11, all at 101/100 R | not needed | 0 |

R = 0, apart: 6 strings, 3 distinct functions. Exact Python shows a decreasing pair at 1/100 for all 6.

The three readings agree at all 55 states for all 17 certified strings.

## Strings without an answer

| group, first match | strings |
|---|---|
| uses a name other than uL, uR | 31 |
| uses a function other than abs, max, min | 1 (`sqrt`, claude) |
| divides by an expression with uL or uR | 1 (claude) |
| constant our Lean reader does not take | 0 |
| solver does not support this form | 0 |
| other | 0 |

In the judge's rule `if` counts as a name. By the tool's own reason, the 31 are: `if` 16, `lam` 13, `alpha` 1, `cfl` 1.

## Post hoc, after the results were known: the strings with `if`, as functions

Would the tool answer much more if it read `if`? We compared the 16 strings with `if`, and number 22 of `A.json` (all numbers
count from 1), with the development strings: exact fractions, 49 pairs of small integers and 2,000 random pairs, each with a
random delta > 0. Of the 42 development strings, 27 use no name but uL, uR and delta; only these were compared. Equality is
tested, not proved. Script `refused_as_functions.py`, output `refused_as_functions.txt`.

| the 16 strings with `if` | strings | numbers |
|---|---|---|
| equal a development function | 11 | Godunov 4, 5, 11, 26, 32; Engquist-Osher 48; Roe without a fix 10, 30; HLL 21, 44, 47 |
| have a free parameter delta | 2 | Roe with Harten's fix 12, 33 |
| new | 3 | 13, 45; 14 |

- Number 22, which has no `if`, is the same HLL function. It has no value at uL = uR = 0, where it is 0/0.
- The two strings with delta equal a development string with the same delta.
- The 3 new strings are 2 functions. Numbers 13 (Roe with the Harten-Hyman fix) and 45 (HLLE) are one function. It can be written
  without `if`: (uL^2+uR^2)/4 - max(|uL+uR|/2, (uR-uL)/2)*(uR-uL)/2.
- The other is number 14, Roe with a local Lax-Friedrichs fix. It is discontinuous where uL*uR = 0: at uL = 1 it is 0.500000 for
  uR = 1e-6 and 0.750000 for uR = 0.
- If the tool read `if` and nothing else changed, 7 of the 16 would still be refused: 2 for the name delta, and 5 because they
  divide by an expression in the states (21, 44, 45, 47, 48; number 48 also uses `minmod`).

So reading `if` would be a convenience for the user. It would add at most two functions here. We give no R for these strings: none
was certified. Set A is development data from now on. A later version of the tool needs fresh fluxes.

## Disclosures

- A model's list is what a model recalls, not a survey of the literature.
- Each author session had a copy of its own brief as a file, though the brief says no files are given.
- One of us saw one formula of one author while checking the session log, before the judge ran. Nothing was changed.
