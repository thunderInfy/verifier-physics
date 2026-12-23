# Fluxes the tool had not seen

Everything so far ran on fluxes we knew while building the tool. Two questions remain. How often does the tool answer
when someone else writes the flux, and is an answer ever wrong?

We froze the tool and its judge at one commit, and wrote down the inputs, the failure rules and ten predictions before
any input existed. The run was done once. There were three sets of flux strings for Burgers' equation.

- **Set A, 50 strings.** Two language models of different families each listed 25 fluxes from the literature. They were
  not told which forms the tool accepts. This is what two models recall, not a survey of the literature.
- **Set B, 200 strings.** A random generator of ours, seeded with the hash of the frozen commit. 120 are monotone by
  construction, so their bound is positive, but its value is not known beforehand. Nothing is known about the other 80.
- **Set I, 20 strings.** Generated with a fault, so that F(u, u) = u^2/2 fails somewhere.

The judge tries to contradict each answer by routes outside Lean: a check in exact rational arithmetic, a separate
search for a pair of states where the update decreases, and a third reader of the string.

| set | strings | bound R > 0 | R = 0 | inconsistent | no answer | contradicted |
|---|---|---|---|---|---|---|
| A | 50 | 11 | 6 | 0 | 33 | 0 |
| B | 200 | 120 | 14 | 0 | 66 | 0 |
| I | 20 | 0 | 0 | 20 | 0 | 0 |

**No answer was contradicted.** The tool gave 171 answers. Each of the 151 bounds comes with a Lean proof, and R = 0
means that no positive CFL number makes the scheme monotone. The tool never crashed or timed out. On set A the median
time was 3.5 s and the largest 10.6 s.

**Coverage is narrow.** On set A the tool answered 17 of 50 strings, and those 17 are only 7 distinct functions, the
same 7 for both authors. Six were already among our development fluxes. The seventh is Tadmor's entropy-conservative
flux with local Lax-Friedrichs dissipation. So set A shows that the tool reads other people's spelling of textbook
fluxes. It says little about new functions. Set B has new functions, but we wrote its generator, so its answer rate says
nothing about coverage.

Of the 33 refused strings, 16 use `if` and 14 others use the ratio dt/dx inside the flux. The second kind matters more:
it includes Lax-Friedrichs, the simplest monotone scheme, which the tool cannot treat. Of the 18 strings that use only
the two states and abs, max and min, it answered 17.

**Three of the ten predictions failed**, all on set A.

- We expected 50 to 80% of the strings in the plain syntax to be answered. It was 17 of 18.
- We expected the exact rational check alone to confirm both halves of a positive bound in 60 to 90% of cases. It did in
  11 of 11. On set B the same prediction held: 89 of 120.
- We expected at least one string that is not the flux its author named. Two model readers, who saw no tool output,
  found none. This does not verify the names. They opened no source, they come from the same model families as the
  authors, and we planted no error to measure how well they would find one. Both also accepted two different functions
  under the name GFORCE.

**What the judge can miss.** A positive bound makes two claims: the scheme is monotone at R, and it fails just above R.
The exact check confirmed the first for all 131 positive bounds. For the second, it found the failure at 1% above R for
72 of them, and only at 10% above for 28 more. For those 28 and the remaining 31, the evidence at 1% is a pair of states
found by the separate search. So all 131 have a failing pair at 1% above R. For the 20 bounds R = 0, the exact check
shows a failure at CFL number 1/100. That R is 0, and not some smaller positive number, rests on the Lean proof alone.

Before the freeze we tested the judge on 31 trial strings, with R made 5% too high, 1% too high and 1% too low. It
caught every one. Smaller errors were not tried. A wrong definition is out of reach: every route uses our update, our
CFL condition and our reading of the text.

**Why not just test?** Uniform random tests are weakest just above a sharp bound. Take Rusanov's flux, with bound 1/3,
at a CFL number 1% larger. The scheme fails there. But if the left, middle and right states are drawn uniformly from the
allowed range, only about 1.5 triples in a million lie where raising the middle state lowers the result. A test with
60,000 triples would usually find nothing. A search that samples close to the ends of the range finds the failure
quickly, but one has to know to look there. Our pair search is a test of this kind, and it settled the 59 cases that the
exact check left open at 1%. What no such search can do is show that nothing fails at R itself.

## Where the numbers come from

- The table, times and predictions: `research/next-paper/unseen-fluxes/run-1/README.md` (sets B and I) and
  `research/next-paper/unseen-fluxes/set-a/README.md` (set A).
- The 14 strings with dt/dx: those in `research/next-paper/unseen-fluxes/set-a/A.json` that contain `lam`. The report of
  set A says 13, because it counts by the first reason the tool gave. Counting from 1, number 19 of `A.json`
  (GFORCE) contains `lam` too, but there that reason was `cfl`.
- The frozen commit and the rules: `benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`.
- The planted errors on 31 trial strings: the same preregistration.
- The 1.5 in a million: a hand calculation done after the run. It is not part of the frozen test. The argument is in the
  docstring of `research/next-paper/draft/uniform_sampling.py`, which also counts failing triples in random samples. Its
  output:

      share of failing triples, by hand: 1.456e-06
      expected in 20,000,000 triples: 29.1
      seed 0: 32 failing triples
      seed 1: 32 failing triples
      seed 2: 31 failing triples

- A third list of about 10 fluxes, from a colleague, has not been run yet. It will get its own row.
