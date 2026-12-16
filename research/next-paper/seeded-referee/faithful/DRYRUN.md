# Faithful-item rules: dry run, applicability only

This is a dry run of `rewrite.py` on the bases we have before signing, and it is NOT the faithful items. Those are
built after the base writer run, from the bases eligible then (PREREG.md sections 7, 9 and 15), and each rewrite is
proved in Lean at that point. Here nothing was proved and no Lean ran. The only numbers below are per-family counts of
bases with at least one site.

Input: the 17 arm S writer texts that the first probe's labels make usable (PREREG.md section 2; `../probe/plant.py`
`writer_bases()`, eligible ones: 10 from pilot 1, 7 from pilot 2). Command: `uv run python
research/next-paper/seeded-referee/faithful/rewrite.py --dryrun`.

| family | bases with a usable site | bases with any site |
|---|---|---|
| F1 | 1 | 2 |
| F2 | 6 | 6 |
| F3 | 17 | 17 |
| F4 | 17 | 17 |
| F5 | 8 | 8 |
| F6 | 9 | 9 |
| any family | 17 | |

"Usable" means before any proof: the site is not claim-invisible, its rewrite changes at least 3 tokens and has a
well-formed text (RULES.md sections 2 and 3). "Any site" also counts the sites that fail those tests. F1's second base
is pilot 2 w10, where every absolute-value form sits in the entropy-fix term multiplied by `(u - u)`, so all of them are
claim-invisible.

**Is 50 reachable at about 65 bases?** Probably, if the proofs go through. F3 (`F3-add`: every base whose statement
begins with a quantifier, under its `¬` if it has one) and F4 (`F4-abstract`: every base with a typed binder used in a
real-valued subterm) had a usable site on all 17 bases. If the base writer run's texts look like arm S's, nearly every
eligible base will have a family. Round 1 of the selection (RULES.md section 4) gives one rewrite to each base with a
family until 50, so about 50 bases with a family are enough without round 2, and about 65 are expected (PREREG.md
section 8). A failed proof is replaced by the next usable site in the fixed order (RULES.md section 6). Most bases have
several sites, so the 50 should be reached unless one family's proof route fails across the board. That cannot be
known before the Lean runs.

The families will not be balanced: F1 had a usable site on 1 base of 17 and F2 on 6 (the limiter schemes), while F3 and
F4 apply almost everywhere. The selection takes the least-used family on each base, so F1 and F2 are used wherever they
occur, but where they are absent the other families fill the places. Nothing here was tuned to these counts.
