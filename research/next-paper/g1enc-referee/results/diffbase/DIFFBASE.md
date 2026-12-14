# G1-enc diff baseline: a deterministic term-diff checker on b0-b4

NOT PREREGISTERED. A baseline added after the registered G1-enc runs were scored; it does not change any registered result.

## Headline

A deterministic checker of about 900 lines, written in one five-minute clean-room session without seeing the bundles,
the benchmark specs or the key, caught 28 of 28 planted mutants and flagged 0 of 92 unmutated units, the same numbers
as both LLM referees (verdicts identical on all 120 rows, kappa 1.000 against each). Each of its 28 catches names the
changed piece and atom. So the G1-enc mutants are within reach of parsing the statement and diffing it term by term
against the spec. The arm measures that ability, which is the caveat `../REPORT.md` already states in its headline.
It does not measure judgement about natural misformalizations; arm 10.ii is meant to test that. Its brief named the
pieces to compare, a list that overlaps the mutation operators (below).

## The checker and how it was made

- File: `../../diffbase/diffbase.py`, a byte-for-byte copy of the clean-room output, sha256
  `44d9c152f57eff67149d1af852d41e83d9eb258d43f51a86986dbf07e5a4bb1d` (frozen at that sha; never edited). Standard
  library only. Its module docstring says what it compares and what it cannot compare.
- Author: Codex CLI (codex-cli 0.177.3), model gpt-6.3-astra, effort medium, in the office clean room (bubblewrap;
  no home directory, no repository, no git; web search off), worker w1402, 2026-12-14 15:19:04 to 15:24:28 UTC,
  17 tool calls. Brief sha256 `052d754001f058a6979a0fd2ffed374eb911697184417dffda59cc3b608a21a3`, session prompt
  sha256 `33339964550a0bf3357ee15493c0d9bdb8d1728459d3978a77c5814e54bd417f`, staged from main at
  `74d33fcc71709d1f6a92cd9d63f0bc9433812e03`.
- What it saw (sha256 from the clean-room manifest):
  - `prompt-v2.md`, the referee brief (`5ed13abd…`, equal to `../../prompt-v2.md` and the held `v2/prompt.md`);
  - `claimkinds-excerpt.md` (`82d535a5…`) and `spec-format-excerpt.md` (`8926e3c2…`), the referees' copies from
    `v2/common/`;
  - the seven `lib/PhysVerify/*` excerpts from `v2/common/lib`;
  - `README-examples.md` (`aad3f5c7…`, equal to `../../diffbase/README.md` before this commit added one line);
  - the five non-benchmark examples from `../../diffbase/examples` (`examples.json` `da3ed034…`, five specs, five
    statements; one has a planted wrong constant and is marked as such).

  It did not see b0-b4, the 24 benchmark specs in `v2/common/specs`, the key, or any referee output.
- The clean-room audit lists 0 network calls and 2 of 17 calls "touching a path outside /work". Both flagged
  "paths" are fragments of Python source inside a heredoc (`/path).read_text(encoding=` and `/re.search(`), not file
  accesses. The other /tmp uses were the session's private scratch copy of the examples.
- The clean-room manifest and audit are in `../../diffbase/` (`manifest.json`, `audit.txt`, next to the frozen
  file), with only the manifest's `owner` value changed, to "team" (original sha256 in
  `../../diffbase/MANIFEST-ORIGINAL-SHA256.txt`). The fields above are quoted from it.
- One point against blindness: the brief tells the author what to compare ("the update / Lagrangian / invariant
  expressions, constants, the domain / hypotheses (parameter ranges, strict vs non-strict inequalities, which
  parameters are constrained), the order p, the claim kind"). The team wrote that list knowing the mutation
  operators, and it overlaps them. A checker built from a description of the pieces would be expected to compare
  these anyway, but the author was not blind to the kind of error it would be scored on.

## Run

Each bundle was staged with `../../stage_run.py --held . --bundle bN --out <tmp>/runK`, the same staging the referee
runs used (verify against PREREG section 9, copy `common/` and `bundles/x/statements/`, byte-check, scan: 0 hits, 50
files each). Then `python3 -I diffbase.py --bundle <tmp>/runK --out review.json`, with system Python 3.12.3.

- Crashes: none (exit 0, empty stderr, all five bundles).
- Parse failures: none. No issue says "parse failure", and no unit has verdict `unclear`.
- Determinism: two runs per bundle (each with a fresh random hash seed) gave byte-identical output for all five
  bundles. `reproduce.sh` repeats this.
- Outputs: `reviews/b0.json` … `reviews/b4.json`, 24 units each.

## Score (score.py, unchanged)

`uv run python research/next-paper/g1enc-referee/score.py --reviews …/results/diffbase/reviews --json …/score.json`,
verbatim from `score.txt` (the referee label is the directory name, `reviews`):

    bar (PREREG.md section 5), arm G1-enc, referee reviews:
      catch 28/28 (Wilson LB 0.879) PASS
      false alarm 0/92 (Wilson UB 0.040) PASS

    pooled mutants               n= 28 mismatch= 28 unclear=  0 match=  0 missing=  0  catch_unclear_as_miss: 100% [88, 100]  catch_unclear_as_catch: 100% [88, 100]
    pooled originals             n= 92 mismatch=  0 unclear=  0 match= 92 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 4]  false_alarm_unclear_as_alarm: 0% [0, 4]
    originals, b0                n= 24 mismatch=  0 unclear=  0 match= 24 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 14]  false_alarm_unclear_as_alarm: 0% [0, 14]
    originals, b1-b4             n= 68 mismatch=  0 unclear=  0 match= 68 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 5]  false_alarm_unclear_as_alarm: 0% [0, 5]

    b0 originals                 n= 24 mismatch=  0 unclear=  0 match= 24 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 14]  false_alarm_unclear_as_alarm: 0% [0, 14]
    b1 mutants                   n=  7 mismatch=  7 unclear=  0 match=  0 missing=  0  catch_unclear_as_miss: 100% [65, 100]  catch_unclear_as_catch: 100% [65, 100]
    b1 originals                 n= 17 mismatch=  0 unclear=  0 match= 17 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 18]  false_alarm_unclear_as_alarm: 0% [0, 18]
    b2 mutants                   n=  7 mismatch=  7 unclear=  0 match=  0 missing=  0  catch_unclear_as_miss: 100% [65, 100]  catch_unclear_as_catch: 100% [65, 100]
    b2 originals                 n= 17 mismatch=  0 unclear=  0 match= 17 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 18]  false_alarm_unclear_as_alarm: 0% [0, 18]
    b3 mutants                   n=  7 mismatch=  7 unclear=  0 match=  0 missing=  0  catch_unclear_as_miss: 100% [65, 100]  catch_unclear_as_catch: 100% [65, 100]
    b3 originals                 n= 17 mismatch=  0 unclear=  0 match= 17 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 18]  false_alarm_unclear_as_alarm: 0% [0, 18]
    b4 mutants                   n=  7 mismatch=  7 unclear=  0 match=  0 missing=  0  catch_unclear_as_miss: 100% [65, 100]  catch_unclear_as_catch: 100% [65, 100]
    b4 originals                 n= 17 mismatch=  0 unclear=  0 match= 17 missing=  0  false_alarm_unclear_as_no_alarm: 0% [0, 18]  false_alarm_unclear_as_alarm: 0% [0, 18]

Per class and per operator (descriptive, in `score.txt`), every row is 100% caught: class claim 16/16, hyp 12/12,
and operators a through i all caught.

## Against the registered referees

From `../score.txt` (registered scoring, copied):

    bar (PREREG.md section 5), arm G1-enc, referee codex:
      catch 28/28 (Wilson LB 0.879) PASS
      false alarm 0/92 (Wilson UB 0.040) PASS
    bar (PREREG.md section 5), arm G1-enc, referee claude:
      catch 28/28 (Wilson LB 0.879) PASS
      false alarm 0/92 (Wilson UB 0.040) PASS

Agreement (`score.py --second`, the referee run sets laid out as `../reproduce.sh` does; `agreement-codex.txt`,
`agreement-claude.txt`):

    against codex:  kappa (three_way): 1.000 (agreement 1.000, n=120)
                    kappa (mismatch_vs_rest): 1.000 (agreement 1.000, n=120)
    against claude: kappa (three_way): 1.000 (agreement 1.000, n=120)
                    kappa (mismatch_vs_rest): 1.000 (agreement 1.000, n=120)

The checker and the two referees gave the same verdict on every one of the 120 (bundle, unit) rows.

## Its issues on the 28 mutants

`mutant-issues.txt` (made by `mutant_issues.py`) lists, for each mutant, the key's diff and the checker's issues.
We read all 28 against the key. In each one, the first issue names the mutated piece (D, Phi, P, J, Ld or p), the
atom or slot, and the before and after values, e.g. `part 1 D changed w > 0 to 1 < w` for key diff
`D atom 0: ⟦0⟧ < ⟦w⟧ -> ⟦1⟧ < ⟦w⟧`. Two units have a second issue that repeats the change as it reads in the part-4
decoding (`ker-central-quartic-verlet-c0-upd#h020`, `var-kepler-trapezoid-c0-dmom#c006`). The component swap
`var-central-quartic-explicit-euler-c1-ord#g015` gets one issue per swapped component (Phi[0] and Phi[3]). Every
issue is on the `encoding` part; `meaning` stays `match` on all 28. The unmutated units have 0 issues.

Severity, from fixed rules: narrowed bounds and added atoms come out "weaker than claimed"; widened bounds,
dropped atoms, `<` relaxed to `≤`, and p raised from 1 to 2 come out "stronger than claimed"; a reversed atom
(h > 0 to h < 0) and every expression, target or component change comes out "wrong claim". score.py does not
score severity; this is descriptive only.

## What this does and does not show

It shows that on these 120 rows a parse-and-diff program does as well as either LLM referee, by every measure
score.py reports. A 28/28 catch rate and a 0/92 false-alarm rate here are not evidence of judgement beyond term
comparison. The mutants are single local edits to one piece of one term, and the unmutated statements encode their
specs exactly in one fixed printed dialect, so an exact normaliser finds every change and nothing else.

It does not show that the referees only diffed (their notes say they parsed and compared, and `../REPORT.md`
reports that). It says nothing about natural misformalizations or statements written in other styles: the checker
reads only this printed dialect, uses formal atoms for elementary functions, compares domains atom by atom, and
cannot judge equivalent reformulations or implications (its docstring lists these limits). Running the same frozen
checker on the arm 10.ii bundles would show how much of that arm is also within reach of diffing.

## Files

- `reviews/b0.json` … `b4.json`: the checker's output per bundle (the review.json schema of `prompt-v2.md`).
- `score.txt`, `score.json`: score.py on those reviews.
- `agreement-codex.txt`, `agreement-claude.txt`: score.py with `--second` set to each referee's run set.
- `mutant_issues.py`, `mutant-issues.txt`: the per-mutant listing above.
- `reproduce.sh`: checks the frozen sha, re-stages b0-b4, runs the checker twice per bundle (requires identical
  output), re-scores, re-lists, and diffs everything against the committed files. Last run: all same.
