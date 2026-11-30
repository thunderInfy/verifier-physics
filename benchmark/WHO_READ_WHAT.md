# Who collected, read and scored the benchmarks

Added 2026-11-29, after the fact. It is true of every set below since the set was made. The files of the sets
were not changed to say it: several of them are generated, frozen or pinned by a hash, so the statement is made
here once, for all of them.

## The statement

Every collector, every reader (A1, A2; R1 and R2 in the reading-policy preregistration, whose files are named
`a1` and `a2`), every author or reviser of a reading policy, every translator and every scorer in the benchmarks
under `benchmark/` was an automated language-model session: one run of a language model, started fresh with a
written brief. All sessions were of one family of models. No human specialist read the sentences, checked a
reading, or checked an expected answer.

"Blind" in these files means: the session was given the sentences with the answers removed (the `stripped`
files), and its brief told it which other files not to open. Nothing but that instruction stopped it. No file in
this repository records a barrier, and the slips listed in the sets' own files (collected below) show that the
instruction was not always kept.

"We", "the team" and "ours" in the sets' files (as in "we wrote the readings", "a counterexample that we worked
out ourselves", "our own check") mean sessions of the same kind working to the team's briefs, usually with the
checker's code in view. They do not mean that a person did the work.

What follows from this:

- Agreement between two readers of one model family overstates the agreement of independent readers. The two can
  share a misreading.
- An expected answer is what one session concluded from the literature, with a citation or an argument. No one
  independent checked the citations.
- The model family may have seen the published sources in training. No brief can exclude that. "Clean" in the
  sets' files means only that the source was not read while the checker was built.

One human act is recorded in the benchmarks: `outside/notes/tecno04-transcription.md` says that "a human team
member who had not seen the item" read how one sign is printed on one page of one source. That is a check of a
transcription. It is not a formal reading and not an expected answer.

## Per set: which roles were separate, and what each could see

"Not recorded" means that no file of this repository says it. The briefs themselves are not in the repository;
the files only refer to them.

### `scheme-claims/` (the benchmark we wrote)

| role | what the repository records |
|---|---|
| sentences, readings, expected values | written by us (sessions, as above) with the checker's code in view; not blind, and no file claims blindness. Which session, and what it had open: not recorded |
| runner (`physverify/schemes/bench.py`) | added in the same commit as the sentences and expected values (`59b277d`), whose message records a first score ("14 match, 19 gaps, 0 wrong") and a port from an earlier commit that is on no branch. Whether the session that wrote the expected values also wrote the runner: not recorded |
| order of events | not recorded. No commit holds the expected values without the runner and a first score, so commit order does not show that the expected values were fixed before the checker ran on them. There is no freeze |
| independent check of the citations | none |

### `outside/`, development half

| role | what the repository records |
|---|---|
| collectors | "did not look at our checker, its benchmark, tests, Lean code or papers" (`README.md`). An instruction; how many collectors, and any enforcement: not recorded. "Expected values changed during review before the freeze" (`COVERAGE.md`): the reviewer is not recorded, and by the statement above it was a session |
| readers | "we": not blind. They read every expected value and justification (`DEV_RESULTS.md`), saw the collector's property tag, and wrote the specs with access to the checker. Separate from the collectors (the collectors did not see the checker). Separate from the sessions that changed the checker for these items: not recorded |
| scorer (`run_dev.py`) | author not recorded |
| order | sources and sampling rule `aefbe47`; items, split and freeze `47cc03d`; first readings, runner and stored verdicts `93b591c` |

### `outside/`, held-out half

| role | what the repository records |
|---|---|
| collectors | the same collection and freeze as the development half |
| readers A1 (77 items), A2 (24) | given `heldout_stripped.jsonl` only (expected values, justifications, property tags and notes dropped; `HELDOUT_PIN.md`, `strip_heldout.py`). A list of files not to open: not recorded. Enforcement: none recorded. A1 and A2 as two separate sessions: implied by the two readings commits and "independent reading" in a commit subject, not stated in a file |
| scorer (phase B) | distinct from the readers (`HELDOUT_RESULTS.md`: the scorer maps A2's `spec_needed` to a spec). What it had seen of the expected values before scoring: not recorded |
| slips | both readers opened `FROZEN.md`, which holds aggregate tallies of the held-out expected values and property tags; A1's readings reuse development specs written with access to the checker (`HELDOUT_RESULTS.md`) |
| order | freeze `47cc03d`; checker pinned at `b2cafbe` before any reading; one scored run, `909197c` |

### `outside_v2/`

| role | what the repository records |
|---|---|
| collector | "did not open the checker code, the tests, v1's items or results, or any notes" (`README.md`); the topic list was written by the team after it had seen the gaps of the first set. Enforcement: not recorded |
| re-derivation of 20 expected values after the freeze (phase A0) | who, and whether separate from the collector: not recorded. Some were "run with a short NumPy script (not kept in the repo)" (`ERRATA.md`) |
| readers A1 (95 items), A2 (22) | given `stripped.jsonl` only; told not to open `items.jsonl`, `ERRATA.md`, `STANDING.md`, `standing_conditions.jsonl` (`V2_PIN.md`, `STANDING.md`). Enforcement: none recorded. A1 and A2 as separate sessions, and separate from the collector: not recorded in words |
| translator and scorer | one role, "not one of the blind readers" (`TRANSLATION.md`). Before translating it had seen no verdict and not the per-item expected values; it had read `ERRATA.md` in full, an aggregate tally of the expected values, and the first 1500 characters of `items.jsonl` |
| slips | A1 opened three development spec files and listed the directory; A2 used a development spec and saw an aggregate tally in a `git log`; the scorer's reads above (`V2_RESULTS.md`) |
| order | freeze `63337e1`; translation `7c6cd15`; first checker run `c82603b` |

### `outside_v3/`

| role | what the repository records |
|---|---|
| collector | "without opening the checker's code, tests, earlier benchmark items, results or notes" (`FROZEN.md`); the topic list was written by the team after the results of the first two sets. Enforcement: not recorded |
| readers A1 (69 items), A2 (12) | given `stripped.jsonl` only; told not to open `items.jsonl`, `ERRATA.md`, `FROZEN.md`, `README.md`, `SOURCES.md`, `skipped.jsonl`, `known_false.jsonl` (`V3_PIN.md`). Enforcement: none recorded. That the readers were sessions running side by side shows in one slip line ("other sessions' command lines, including the A2 brief") |
| translator and scorer | "not one of the blind readers" (`TRANSLATION.md`). It ran no checker before the translation commit and did not open `items.jsonl` during translation; its brief named three facts about the expected values. It made the narrowing-rule judgement after the translation commit with `items.jsonl` open, before any checker run |
| the session that built the two class kinds after the freeze | told that a freeze existed; one of its logs showed the freeze commit's message and file names, no item text (`V3_PIN.md`, `V3_RESULTS.md`, which says "people"; it was a session) |
| slips | the list in `V3_RESULTS.md` ("Blindness slips"): A2's search printed lines of earlier results and readings files and A2 opened the source of the second set's scorer; A1 searched a development readings file; a process listing printed other sessions' command lines; the setup job printed the start of one item and the source list |
| order | freeze `52bcced`; translation `2d23f7c` (recorded in the verdict files by its hash before a rebase, `0a6f383`); first checker run `f6d8136` |

### `outside_v4/` (frozen; not read, not scored)

| role | what the repository records |
|---|---|
| collector | expected values "fixed before any checker was run on them" (`README.md`). Unlike the second and third sets, its files carry no sentence that the collector did not open the checker; what it was told not to open is not recorded |
| readers, scorer | none yet |
| exposure | the reading-policy author's start-up status showed five commit subjects of this collection (topics of three sources, the size of the set), and a directory listing showed test file names (`READING_POLICY_PREREG.md`) |

### `policy_dev/` and `READING_POLICY*.md` (the reading policy)

| role | what the repository records |
|---|---|
| policy author | wrote the policy from the two development sets and "did not re-read them into readings files"; what it had been told and shown is listed in the preregistration, section 6. Stated to be a session ("the session's start-up status") |
| readers, round 1 (`a1`, `a2`) | "Each reader is a fresh session"; "sessions of the same language model family" (`AGREEMENT_NOTES.md`). Each was to see the policy, `stripped_all.jsonl` and the validator and nothing else. Not enforced: their scratch files lay in one shared temporary directory, and "we cannot check this from the repository". What they were in fact shown is in the dated section at the end of `AGREEMENT_NOTES.md` (computed outside the repository) |
| scorer, round 1 (`compare.py`) | the script was committed before the readings. Who ran it, and whether that session was separate from the readers and the author: not recorded |
| reviser (after round 1) | read both round-1 readings of every disagreeing item; same model family (preregistration, section 9.6). Whether it was the session of the original author: not recorded |
| round 2 | the rules are in the preregistration, section 9; this note says nothing of its readers or score |

## Wording in the sets' files that this note corrects

These lines stay as they are, because their files are generated, frozen, pinned, or data that the paper's numbers
are tied to. Read them with the statement above.

| file | wording | what it was |
|---|---|---|
| `outside_v3/V3_RESULTS.md` (generated) | the class kinds were built "by people who knew a freeze existed" | by a session whose brief said so |
| `outside/COVERAGE.md` | "Expected values changed during review before the freeze" | a review by a session; no specialist |
| `outside/HELDOUT_RESULTS.md` (generated), `outside/ERRATA_PROPOSED.md` | "a hand calculation", "By hand", credited to reader A2 | a calculation written out by the session A2, without the checker |
| `outside/HELDOUT_RESULTS.md` (generated) | "the hand-edited one" (a spec) | edited by a session |
| `outside_v2/POSTHOC_NARROWING.md` | "We also annotated the quantifiers by hand" | annotated by a session of ours that had the frozen verdicts in view |
| `policy_dev/REVISION_NOTES.md`, `policy_dev/README.md` | "hand replay", "by hand" | the reviser (a session) read the item and applied the rule; the files say that this is not a blind reading |
| `scheme-claims/GAPS.md` | "Rewritten by hand as max(a, -b)^2/2" | rewritten by us (a session) |
| `outside/README.md`, `outside_v2/README.md`, `outside/DEV_RESULTS.md` | "a counterexample that we worked out ourselves", "our own check", "We re-read the printed formula" | sessions of ours |
| `READING_POLICY.md` (pinned) | "a reader (a person or a model)" | a rule about any reader; it stays. Every reader so far was a model session |

Three lines of `outside/notes/tecno04-transcription.md` say that a person re-read a page and that "a human team
member" made a blind reading of it. We have left them as written: they are the one place where the repository
records a human act, and this note cannot confirm or correct them.

## What this note rests on

The statement at the top is ours, made by the team that started the sessions; a reader of the repository cannot
check it from the files, apart from the lines quoted above that already speak of sessions and briefs. The table
rows are read from the files named in them, on 2026-11-29. The session records are not in the repository.

Where a file says which files of the outside sets a session named and which item ids it saw (section 11 of
`READING_POLICY_PREREG.md`), the lines were made from the session's log with `tools/session_scan.py` (added
2026-11-30; before that, with three scratch scripts that it replaces). The logs are not in the repository and
will not be, so only someone who holds them can re-make those lines. The tool prints counts and log line numbers;
it never prints an item id, a source id or item text of `outside_v4/`. It cannot see a paraphrase, item text
quoted without its id, or anything a program run by the session read without printing.
