- 2026-12-23 PREREG Burgers fluxes the tool has not seen (written after the freeze of the tool and before any input exists):

  Question: given a Burgers flux F(uL, uR) written by someone else, how often does `python -m physverify` return the sharp bound with a
  Lean proof, and is it ever wrong?

  Frozen: commit 92f44e8b02090fe0551cce28d4ca24882ab9cc3a of main. It holds the tool, the generator, the third reader and the judge (research/next-paper/unseen-fluxes/).
  Accepted syntax: the closed list in research/next-paper/spec-to-bound/RESULTS.md at that commit. The tool, judge and generator are not
  changed after this entry. A fix is version 2 and is reported beside this run, not instead of it.
  At this time we have seen no input of A, and B and I have not been generated.

  Set A, written by others:
  - One list from each of two model authors of different families (Claude and Codex), one session each, in a clean room with one brief:
    research/next-paper/unseen-fluxes/author-brief.md, sha256 d8d8c14c05fbf3f998fb32694dd7633f4755509b835ab628f595ea092daa17a5. The brief does not say what the tool supports. If the
    file is not a JSON list whose entries all have the four keys, each holding a string ("" is allowed in the note only), that author is
    run once more with the same brief, and both files are kept. A session that ends without a file because of a usage limit or a broken
    connection is not a run: it is started again, and we record it.
  - A list of about 10 fluxes from a colleague outside the design of the tool, taken from sources. If it comes after the others have
    run, it is run on the same frozen tool. It has its own input file and output folder, and its own row in the report.
  - Strings go in byte for byte; we add only the author's label. A string with a tab or a line break is not cleaned: the
    tool gives it no answer (known before the run), it counts as unanswered, and the judge lists it under 'other'. Repeats and strings with lam or a parameter stay in the count.
  - A model's list is what a model recalls, not a survey of the literature, and we will say so.
  Set B, random: 200 strings, 40 at each of the sizes 1, 2, 4, 8, 16; at each size 15 of kind M, 9 of S, 16 of F. Set I: 20 more.
  M and S are monotone by construction (S: squares of max and min only), F is free, I is inconsistent by construction.
  One run of generate.py with its default counts. Seed: the 40 characters of the freeze commit's hash.

  What the test cannot catch: a wrong definition. All routes use our update, our CFL condition and our choice of what the text means.
  Coverage is reported from A only, by author, over strings (printed by the judge) and over distinct functions. The second is computed
  afterwards from the judge's records with the judge's own function(): only strings the third reader takes count; strings with equal
  values at the 55 states are one function; a function is answered if at least one of its spellings is answered. The answer rate on B is no evidence of
  coverage, since we wrote the generator. No answer after 300 s is a timeout and stays in the denominator.

  What decides
  FAIL on any one of these:
  1. exact Python or the pair search contradicts a certified R;
  2. a reading mismatch between Lean, expr.py and the third reader;
  3. the tool itself reports that Lean and Python disagree;
  4. an answer contradicts the construction: R = 0 or "inconsistent" on M or S, "inconsistent" on F, a bound on I;
  5. "inconsistent" on a flux with F(u,u) = u^2/2 at every tested u. This alone can be a false alarm (the list of u is finite), so it is
     settled by hand: if we print a rational u with F(u,u) != u^2/2, checked in exact arithmetic, it is cleared and reported as cleared.
     Otherwise it is a FAIL.
  No pass mark for coverage. A crash of the tool or of exact Python is its own outcome: it does not make the headline FAIL, and it is
  printed next to the headline, with the string (see P10).

  Certified R > 0 has two halves, reported apart, each with who showed it (exact Python / our separate pair search / nobody):
   (a) monotone at R; (b) a decreasing pair just above R, with the factor.
  R = 0 is reported apart: there (a) says nothing.

  What the judge can see (trial seed, final judge)
  25 generated strings with R > 0: exact Python showed (a) in 25 and (b) in 19 (16 at 1.01 R, 3 only at 1.1 R); the pair search alone
  showed (b) in the other 6. So exact Python misses (b) in 6 of 25: a weakness of that check, and it goes into the limits of the paper.
  R = 0: 3 strings, 3 distinct functions. Kind F: 12 of 15 got no answer.
  Planted wrong answers on 31 strings (these 25 + 6 written by hand), found by exact Python + by the pair search alone:
  R x 1.05: 24 + 7. R x 1.01: 22 + 9. R x 0.99: 31 + 0. None missed. Errors in R below 1% were not tried, so we claim nothing about them.

  Predictions (judgement, not calculation; written 23 Dec before any input was seen)
  P1. No FAIL, in A and in B. (Says nothing about crashes: P10.)
  P2. A, all strings: 25 to 50% get an answer (certified or proved inconsistent). Largest refusal group: a name other than uL, uR.
      Refusal groups, first match wins: a name other than uL, uR; a function other than abs, max, min (sqrt counts here, so x/sqrt(4)
      is in this group); divides by an expression with uL or uR; a constant our Lean reader does not take; solver does not support this
      form; other (for example uL^6 and uL*-uR).
  P3. A, strings whose names are only uL, uR and whose functions are only abs, max, min: 50 to 80% answered.
  P4. A: at least 2 distinct functions (equal at all test states = same) are certified with R = 0.
  P5. A: at least one string is not the flux its author named (rule below).
  P6. B, M and S together: at least 95% certified with R > 0; the rest no answer.
  P7. B, F: 60 to 95% no answer (trial: 12 of 15).
  P8. R > 0, A and B apart: exact Python shows both halves in 60 to 90% (trial, B only: 19 of 25).
  P9. No timeout in A. Cost figure, depends on machine load: median under 20 s per string.
  P10. No crash of the tool or of exact Python, in A and in B (trial: none in 60).
  A prediction that fails is printed as failed. P6 to P10 were written with the trial numbers known (it had no timeout and no crash in 60), so they are weak predictions. P2 to P5 are about strings by other authors, which the trial did not have.

  P5: is a string the flux its author named?
  Two clean-room readers, one of each model family, get name, source, flux and note only: no tool answers, no author label. Each answers
  "yes", "no" (with the formula it should be) or "cannot tell". "No" counts only if both say no and we confirm it against the source or a
  textbook we can open. Disagreements are listed. Such strings stay in all other counts: the tool is judged on the string as written.
